"""Worker configuration for preparing and publishing an offline preview."""

import json
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from urllib.parse import urlsplit

from contexts.raster.adapters.geo_0701_cache_aoi_gateway import HttpTileFetcher
from contexts.raster.domain.geo_0701_cache_aoi import AoiCacheError, validate_cache_tenant


class PreviewNotConfiguredError(Exception):
    """The worker cannot run offline previews with its current configuration."""

    def __init__(self) -> None:
        super().__init__("preview worker is not configured")


@dataclass(frozen=True)
class PreviewSource:
    url_template: str = field(repr=False)
    provider_policy_id: str | None


@dataclass(frozen=True)
class PreviewConfig:
    mosaic_root: Path = field(repr=False)
    artifact_root: Path = field(repr=False)
    sources: Mapping[str, PreviewSource] = field(repr=False)
    owner_exception_source_ids: frozenset[str] = field(repr=False)


def _root(value: str) -> Path:
    path = Path(value)
    if not value.strip() or "\x00" in value or ".." in path.parts:
        raise ValueError
    return path


def load_preview_config(environ: Mapping[str, str]) -> PreviewConfig:
    """Read the AOI cache configuration and the worker's artifact destination."""
    try:
        mosaic_root = _root(environ["GEO_MOSAIC_ROOT"])
        artifact_root = _root(environ["GEO_JOB_ARTIFACT_ROOT"])
        raw = json.loads(environ["GEO_AOI_CACHE_SOURCES"])
        owners = json.loads(environ.get("GEO_AOI_CACHE_OWNER_EXCEPTION_SOURCES", "[]"))
        if not isinstance(raw, dict) or not raw or not isinstance(owners, list):
            raise ValueError
        if not all(isinstance(source_id, str) for source_id in owners):
            raise ValueError

        sources = {}
        for source_id, entry in raw.items():
            validate_cache_tenant(source_id)  # Cache tenant and source IDs share the same grammar.
            if not isinstance(entry, dict):
                raise ValueError
            url = entry["url_template"]
            policy_id = entry.get("provider_policy_id")
            if not isinstance(url, str) or (
                policy_id is not None and (not isinstance(policy_id, str) or not policy_id.strip())
            ):
                raise ValueError
            # Construction validates the same template accepted by the cache route without I/O.
            HttpTileFetcher(url, {urlsplit(url).hostname or ""})
            sources[source_id] = PreviewSource(url, policy_id)
    except (KeyError, ValueError, AoiCacheError, RecursionError):
        raise PreviewNotConfiguredError() from None

    return PreviewConfig(mosaic_root, artifact_root, MappingProxyType(sources), frozenset(owners))
