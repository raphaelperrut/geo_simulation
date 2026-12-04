"""GEO-0701 (lote 4a): AOI preload use cases over injected ports (no network, no disk)."""

import hashlib
import threading
from collections.abc import Mapping
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Protocol
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import (
    MAX_TILE_ZOOM,
    TileAddress,
    TileMatrixSet,
)
from contexts.raster.application.geo_0602_extrair_patch_de_fontes_tileadas import (
    SourcePolicyPort,
)
from contexts.raster.domain.geo_0701_cache_aoi import (
    CREDENTIAL_QUERY_PARAMS,
    MAX_AOI_TILES,
    MAX_CONCURRENCY,
    MAX_RETRIES,
    MAX_RPS,
    AoiManifest,
    AoiRequest,
    AoiTooLargeError,
    CacheNotAllowedError,
    InvalidAoiError,
    PreloadIncompleteError,
    Provenance,
    TilePlan,
    make_cache_key,
)
from contexts.raster.domain.geospatial_reference import (
    TileAddressError,
    TileLimitExceededError,
)

_REQUIRED_CAPABILITY = "can_persist_source_pixels"
_RETRY_BASE_DELAY = 0.1


class TransientFetchError(Exception):
    """Transient provider error (network/5xx); eligible for retry."""


class TileFetcher(Protocol):
    def fetch_tile(self, address: TileAddress) -> bytes: ...


class TileCacheStore(Protocol):
    def put_tile(self, key: str, content: bytes) -> None: ...
    def get_tile(self, key: str) -> bytes | None: ...
    def touch(self, key: str, *, at: datetime | None = None) -> None: ...
    def list_expired(self, now: datetime) -> tuple[str, ...]: ...
    def delete(self, key: str) -> None: ...
    def delete_tenant(self, tenant: str) -> int: ...


class Clock(Protocol):
    def now(self) -> datetime: ...


class Sleeper(Protocol):
    def sleep(self, seconds: float) -> None: ...


def plan_aoi_tiles(request: AoiRequest, *, matrix: TileMatrixSet | None = None) -> TilePlan:
    """Plan the tiles of an AOI; the limit is enforced before any fetch."""
    tms = matrix or TileMatrixSet(0, MAX_TILE_ZOOM, max_tiles=MAX_AOI_TILES)
    try:
        tiles = tms.tiles_for_bbox(*request.bbox, request.zoom)
    except TileLimitExceededError as exc:  # subclass of TileAddressError: keep first
        raise AoiTooLargeError(str(exc)) from exc
    except TileAddressError as exc:
        raise InvalidAoiError(str(exc)) from exc
    if len(tiles) > MAX_AOI_TILES:
        raise AoiTooLargeError(f"AOI covers {len(tiles)} tiles, limit is {MAX_AOI_TILES}")
    return TilePlan(tiles)


@dataclass(frozen=True)
class CacheDecision:
    allowed: bool
    provider_policy_id: str | None
    license_text_hash: str | None
    owner_exception: bool


def decide_cache_allowed(
    *,
    source_id: str,
    provider_policy_id: str | None,
    at: datetime,
    owner_exception_source_ids: frozenset[str],
    catalog: SourcePolicyPort,
    decision_context: Mapping[str, object] | None = None,
) -> CacheDecision:
    """Fail-closed cache permission; owner exceptions come from server configuration."""
    raw_hash = (decision_context or {}).get("expected_text_hash")
    license_text_hash = raw_hash if isinstance(raw_hash, str) else None
    if source_id in owner_exception_source_ids:
        return CacheDecision(True, provider_policy_id, license_text_hash, owner_exception=True)
    try:
        decision = catalog.decide(
            provider_policy_id, _REQUIRED_CAPABILITY, at, **dict(decision_context or {})
        )
    except Exception:
        decision = "DENY"
    if decision != "ALLOW":
        raise CacheNotAllowedError(
            f"source {source_id!r} does not allow persisting pixels (decision={decision})"
        )
    return CacheDecision(True, provider_policy_id, license_text_hash, owner_exception=False)


@dataclass(frozen=True)
class PreloadResult:
    manifest: AoiManifest
    provenance: Provenance


def _tile_key(request: AoiRequest, address: TileAddress, template: str) -> str:
    return make_cache_key(
        request.tenant, request.project, request.source_id, request.zoom, address, template
    )


class _RateLimiter:
    """Sliding 1s window: at most max_rps fetch starts per second."""

    def __init__(self, max_rps: int, clock: Clock, sleeper: Sleeper) -> None:
        self._max_rps = max_rps
        self._clock = clock
        self._sleeper = sleeper
        self._starts: list[float] = []
        self._lock = threading.Lock()

    def acquire(self) -> None:
        with self._lock:
            now = self._clock.now().timestamp()
            if len(self._starts) >= self._max_rps:
                oldest = self._starts[-self._max_rps]
                wait = oldest + 1.0 - now
                if wait > 0:
                    self._sleeper.sleep(wait)
                    now = self._clock.now().timestamp()
            self._starts.append(now)
            del self._starts[: -self._max_rps]


def _fetch_with_retry(
    fetcher: TileFetcher, address: TileAddress, limiter: _RateLimiter, sleeper: Sleeper
) -> bytes:
    for attempt in range(1 + MAX_RETRIES):
        limiter.acquire()
        try:
            return fetcher.fetch_tile(address)
        except TransientFetchError:
            if attempt == MAX_RETRIES:
                raise
            sleeper.sleep(_RETRY_BASE_DELAY * 2**attempt)
    raise AssertionError("unreachable")  # pragma: no cover


def preload_aoi(
    request: AoiRequest,
    *,
    fetcher: TileFetcher,
    store: TileCacheStore,
    clock: Clock,
    sleeper: Sleeper,
    url_template: str,
    decision: CacheDecision,
    deadline_s: float | None = None,
) -> PreloadResult:
    if not decision.allowed:
        raise CacheNotAllowedError("cache not allowed by source policy")
    plan = plan_aoi_tiles(request)
    sanitized_template = sanitize_url_template(url_template)
    fetched_at = clock.now()
    deadline = None if deadline_s is None else fetched_at + timedelta(seconds=deadline_s)
    obtained: dict[TileAddress, str] = {}
    missing: list[tuple[TileAddress, str]] = []
    for address in plan.tiles:
        key = _tile_key(request, address, sanitized_template)
        content = store.get_tile(key)
        if content is None:
            missing.append((address, key))
        else:
            store.touch(key)
            obtained[address] = hashlib.sha256(content).hexdigest()

    limiter = _RateLimiter(MAX_RPS, clock, sleeper)
    lock = threading.Lock()

    def work(item: tuple[TileAddress, str]) -> None:
        address, key = item
        if deadline is not None and clock.now() >= deadline:
            return  # total deadline reached: the tile stays missing (incomplete preload)
        try:
            content = _fetch_with_retry(fetcher, address, limiter, sleeper)
            digest = hashlib.sha256(content).hexdigest()
            store.put_tile(key, content)
        except Exception:
            return  # tile stays missing; the others continue
        with lock:
            obtained[address] = digest

    if missing:
        with ThreadPoolExecutor(max_workers=MAX_CONCURRENCY) as pool:
            list(pool.map(work, missing))

    ordered = {a: obtained[a] for a in plan.tiles if a in obtained}
    manifest = AoiManifest(expected=plan.count, obtained=len(ordered), tile_sha256=ordered)
    if not manifest.complete:
        raise PreloadIncompleteError(manifest)
    provenance = Provenance(
        source_id=request.source_id,
        url_template=sanitized_template,
        fetched_at_utc=fetched_at,
        provider_policy_id=decision.provider_policy_id,
        license_text_hash=decision.license_text_hash,
        owner_exception=decision.owner_exception,
    )
    return PreloadResult(manifest, provenance)


def touch_aoi(request: AoiRequest, url_template: str, store: TileCacheStore, clock: Clock) -> None:
    """Refresh the cached tiles of the AOI using one observation of the clock."""
    sanitized_template = sanitize_url_template(url_template)
    now = clock.now()
    for address in plan_aoi_tiles(request).tiles:
        store.touch(_tile_key(request, address, sanitized_template), at=now)


def sanitize_url_template(url: str) -> str:
    """Drop userinfo and credential query params; keep the {z}/{x}/{y} path."""
    parts = urlsplit(url)
    netloc = parts.netloc
    if "@" in netloc:
        host = parts.hostname or ""
        if ":" in host:
            host = f"[{host}]"
        netloc = host if parts.port is None else f"{host}:{parts.port}"
    query = urlencode(
        [
            (k, v)
            for k, v in parse_qsl(parts.query, keep_blank_values=True)
            if k.lower() not in CREDENTIAL_QUERY_PARAMS
        ],
        safe="{}",
    )
    return urlunsplit((parts.scheme, netloc, parts.path, query, parts.fragment))


def expire_idle_entries(now: datetime, store: TileCacheStore) -> int:
    expired = store.list_expired(now)
    for key in expired:
        store.delete(key)
    return len(expired)


def clear_tenant_cache(tenant: str, store: TileCacheStore) -> int:
    return store.delete_tenant(tenant)
