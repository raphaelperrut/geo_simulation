"""AOI tile cache endpoints (GEO-0701, lote 4d): background preload, status and tenant purge.

Cacheable sources come only from server configuration (GEO_AOI_CACHE_SOURCES and
GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES); the client never sends a URL and the tenant always
comes from the authentication context. Unconfigured bindings answer 503 (no fallback).
Preload status lives in process memory: it is lost on restart and repeating the POST resumes
only the missing tiles (the disk store already holds the rest).
"""

import json
import os
import threading
import time
from collections.abc import Callable, Mapping
from contextlib import suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Annotated, NoReturn
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException

from apps.api.dependencies import Principal, get_principal, get_tenant
from apps.api.schemas.geo_0701_cache_aoi import (
    CACHE_CLEAR_RESPONSES,
    PRELOAD_CREATE_RESPONSES,
    PRELOAD_STATUS_RESPONSES,
    CacheCleared,
    PreloadAccepted,
    PreloadRequestBody,
    PreloadStatus,
    ProvenanceOut,
)
from contexts.catalog.domain.source_policy_catalog import SourcePolicyCatalog
from contexts.raster.adapters.geo_0701_cache_aoi_gateway import HttpTileFetcher
from contexts.raster.adapters.geo_0701_cache_aoi_store import DiskTileCacheStore
from contexts.raster.application.geo_0602_extrair_patch_de_fontes_tileadas import (
    SourcePolicyPort,
)
from contexts.raster.application.geo_0701_cache_aoi import (
    Clock,
    Sleeper,
    TileCacheStore,
    TileFetcher,
    clear_tenant_cache,
    decide_cache_allowed,
    expire_idle_entries,
    plan_aoi_tiles,
    preload_aoi,
)
from contexts.raster.domain.geo_0701_cache_aoi import (
    PRELOAD_DEADLINE_S,
    AoiCacheError,
    AoiRequest,
    AoiTooLargeError,
    CacheNotAllowedError,
    InvalidAoiError,
    PreloadIncompleteError,
)

router = APIRouter(tags=["aoi-cache"])
_MAX_JOBS = 1000


@dataclass(frozen=True)
class CacheSource:
    url_template: str
    provider_policy_id: str | None


class SystemClock:
    def now(self) -> datetime:
        return datetime.now(UTC)


class SystemSleeper:
    def sleep(self, seconds: float) -> None:
        time.sleep(seconds)


def _spawn_thread(task: Callable[[], None]) -> None:
    threading.Thread(target=task, daemon=True, name="aoi-cache-preload").start()


@dataclass
class PreloadJob:
    preload_id: str
    tenant: str
    project: str
    expected: int
    status: str = "running"
    obtained: int = 0
    provenance: ProvenanceOut | None = None


class AoiCacheService:
    """Owns the in-memory preload registry; every collaborator is injectable."""

    def __init__(
        self,
        *,
        store: TileCacheStore,
        sources: Mapping[str, CacheSource],
        fetchers: Mapping[str, TileFetcher],
        owner_exception_source_ids: frozenset[str],
        catalog: SourcePolicyPort,
        clock: Clock,
        sleeper: Sleeper,
        spawn: Callable[[Callable[[], None]], None] = _spawn_thread,
    ) -> None:
        self.store = store
        self._sources = dict(sources)
        self._fetchers = dict(fetchers)
        self._owner_exceptions = owner_exception_source_ids
        self._catalog = catalog
        self._clock = clock
        self._sleeper = sleeper
        self._spawn = spawn
        self._lock = threading.Lock()
        self._jobs: dict[str, PreloadJob] = {}

    def expire_idle(self) -> int:
        return expire_idle_entries(self._clock.now(), self.store)

    def start(self, tenant: str, project: str, body: PreloadRequestBody) -> PreloadJob:
        source = self._sources.get(body.source_id)
        if source is None or body.source_id not in self._fetchers:
            raise CacheNotAllowedError("source is not configured for caching")
        request = AoiRequest(tenant, project, body.source_id, body.bbox, body.zoom)
        plan = plan_aoi_tiles(request)
        decision = decide_cache_allowed(
            source_id=body.source_id,
            provider_policy_id=source.provider_policy_id,
            at=self._clock.now(),
            owner_exception_source_ids=self._owner_exceptions,
            catalog=self._catalog,
        )
        job = PreloadJob(uuid4().hex, tenant, project, plan.count)
        with self._lock:
            if any(j.tenant == tenant and j.status == "running" for j in self._jobs.values()):
                raise _ActivePreloadError
            if len(self._jobs) >= _MAX_JOBS:
                for old in [k for k, j in self._jobs.items() if j.status != "running"][:100]:
                    del self._jobs[old]
            self._jobs[job.preload_id] = job

        def run() -> None:
            try:
                self.expire_idle()
                result = preload_aoi(
                    request,
                    fetcher=self._fetchers[body.source_id],
                    store=self.store,
                    clock=self._clock,
                    sleeper=self._sleeper,
                    url_template=source.url_template,
                    decision=decision,
                    deadline_s=PRELOAD_DEADLINE_S,
                )
            except PreloadIncompleteError as exc:
                job.obtained, job.status = exc.manifest.obtained, "incomplete"
            except Exception:
                job.status = "incomplete"
            else:
                prov = result.provenance
                job.obtained = result.manifest.obtained
                job.provenance = ProvenanceOut(
                    source_id=prov.source_id,
                    url_template=prov.url_template,
                    fetched_at_utc=prov.fetched_at_utc.isoformat(),
                    provider_policy_id=prov.provider_policy_id,
                    license_text_hash=prov.license_text_hash,
                    owner_exception=prov.owner_exception,
                )
                job.status = "complete"

        try:
            self._spawn(run)
        except Exception:
            job.status = "incomplete"
            raise
        return job

    def get(self, tenant: str, project: str, preload_id: str) -> PreloadJob | None:
        with self._lock:
            job = self._jobs.get(preload_id)
        if job is None or job.tenant != tenant or job.project != project:
            return None
        return job


class _ActivePreloadError(Exception):
    """The tenant already has an active preload."""


def _unavailable() -> NoReturn:
    raise HTTPException(status_code=503)


def _load_sources() -> dict[str, CacheSource]:
    try:
        raw = json.loads(os.environ.get("GEO_AOI_CACHE_SOURCES", "{}"))
        sources = {
            str(source_id): CacheSource(str(cfg["url_template"]), cfg.get("provider_policy_id"))
            for source_id, cfg in raw.items()
        }
    except (ValueError, TypeError, KeyError, AttributeError):
        _unavailable()
    return sources


def _build_service() -> AoiCacheService:
    root = os.environ.get("GEO_MOSAIC_ROOT")
    if not root:
        _unavailable()
    sources = _load_sources()
    if not sources:
        _unavailable()
    try:
        owner = json.loads(os.environ.get("GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES", "[]"))
        if not isinstance(owner, list) or not all(isinstance(s, str) for s in owner):
            raise ValueError
        clock = SystemClock()
        fetchers: dict[str, TileFetcher] = {}
        for source_id, source in sources.items():
            host = urlsplit(source.url_template).hostname or ""
            fetchers[source_id] = HttpTileFetcher(source.url_template, {host})
        return AoiCacheService(
            store=DiskTileCacheStore(root, clock),
            sources=sources,
            fetchers=fetchers,
            owner_exception_source_ids=frozenset(owner),
            catalog=SourcePolicyCatalog.default(),
            clock=clock,
            sleeper=SystemSleeper(),
        )
    except (ValueError, OSError, AoiCacheError):
        _unavailable()


_service: AoiCacheService | None = None
_service_lock = threading.Lock()


def get_aoi_cache_service() -> AoiCacheService:
    """Binding point: built once from server configuration; 503 when unconfigured."""
    global _service
    with _service_lock:
        if _service is None:
            _service = _build_service()
            _service.expire_idle()  # on API startup (first use) and on each preload
        return _service


def expire_on_startup() -> None:
    """Best-effort expiry when the API starts; an unconfigured cache is simply skipped."""
    with suppress(HTTPException):
        get_aoi_cache_service()


Service = Annotated[AoiCacheService, Depends(get_aoi_cache_service)]


def _tenant(
    tenant: Annotated[str, Depends(get_tenant)],
    _principal: Annotated[Principal, Depends(get_principal)],
) -> str:
    return tenant


Tenant = Annotated[str, Depends(_tenant)]


def _status(job: PreloadJob) -> PreloadStatus:
    return PreloadStatus(
        preload_id=job.preload_id,
        status=job.status,  # type: ignore[arg-type]
        expected=job.expected,
        obtained=job.obtained,
        provenance=job.provenance if job.status == "complete" else None,
    )


@router.post(
    "/projects/{project_id}/aoi-cache/preloads",
    status_code=202,
    response_model=PreloadAccepted,
    responses=PRELOAD_CREATE_RESPONSES,
)
def create_preload(
    project_id: str, body: PreloadRequestBody, tenant: Tenant, service: Service
) -> PreloadAccepted:
    try:
        job = service.start(tenant, project_id, body)
    except InvalidAoiError:
        raise HTTPException(status_code=400) from None
    except AoiTooLargeError:
        raise HTTPException(status_code=422) from None
    except CacheNotAllowedError:
        raise HTTPException(status_code=403) from None
    except _ActivePreloadError:
        raise HTTPException(status_code=429) from None
    except Exception:
        _unavailable()
    return PreloadAccepted(preload_id=job.preload_id, status="running")


@router.get(
    "/projects/{project_id}/aoi-cache/preloads/{preload_id}",
    response_model=PreloadStatus,
    responses=PRELOAD_STATUS_RESPONSES,
)
def get_preload(
    project_id: str, preload_id: str, tenant: Tenant, service: Service
) -> PreloadStatus:
    job = service.get(tenant, project_id, preload_id)
    if job is None:
        raise HTTPException(status_code=404)
    return _status(job)


@router.delete("/aoi-cache", response_model=CacheCleared, responses=CACHE_CLEAR_RESPONSES)
def clear_cache(tenant: Tenant, service: Service) -> CacheCleared:
    try:
        return CacheCleared(deleted=clear_tenant_cache(tenant, service.store))
    except InvalidAoiError:
        raise HTTPException(status_code=404) from None
    except Exception:
        _unavailable()
