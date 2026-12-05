"""GEO-0701 (lote 4a): value objects and errors of the persistent AOI tile cache.

Pure domain: stdlib only, no network, no disk.
"""

import hashlib
import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Protocol
from urllib.parse import parse_qsl, urlsplit


class TileCoordinate(Protocol):
    """Contrato estrutural de endereco de tile (evita importar a camada application)."""

    @property
    def z(self) -> int: ...

    @property
    def x(self) -> int: ...

    @property
    def y(self) -> int: ...

    def __hash__(self) -> int: ...


MAX_AOI_TILES = 1024
MAX_CONCURRENCY = 4
MAX_RPS = 10
MAX_RETRIES = 3
CACHE_IDLE_TTL = timedelta(days=15)
CONNECT_TIMEOUT_S = 5
READ_TIMEOUT_S = 10
TILE_USER_AGENT = "GeoSimulation/0.1"
MAX_TILE_BYTES = 2 * 1024 * 1024
PRELOAD_DEADLINE_S = 600

CREDENTIAL_QUERY_PARAMS = frozenset(
    {
        "key",
        "token",
        "api_key",
        "apikey",
        "access_token",
        "auth",
        "signature",
        "sig",
        "secret",
        "password",
        "client_id",
        "client_secret",
    }
)

_SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")


class AoiCacheError(Exception):
    """Base of the AOI cache errors."""


class AoiTileFetchError(AoiCacheError):
    """Permanent failure while fetching a tile."""


# Keep the AOI port's import name distinct from the patch error's class definition.
TileFetchError = AoiTileFetchError


class UnsafeDestinationError(TileFetchError):
    """The destination cannot be reached safely."""


class DisallowedHostError(TileFetchError):
    """The host is outside the registered source allowlist."""


class InvalidTileResponseError(TileFetchError):
    """The provider response is not an acceptable tile."""


class InvalidAoiError(AoiCacheError):
    """Invalid AOI request (identifiers, bbox, antimeridian, pole, credentials)."""


class AoiTooLargeError(AoiCacheError):
    """AOI covers more than MAX_AOI_TILES tiles."""


class CacheNotAllowedError(AoiCacheError):
    """Source policy does not allow persisting source pixels."""


class PreloadIncompleteError(AoiCacheError):
    """Partial preload: nothing is released until the manifest is complete."""

    def __init__(self, manifest: "AoiManifest") -> None:
        self.manifest = manifest
        super().__init__(
            f"preload incomplete ({manifest.obtained}/{manifest.expected} tiles); "
            "nothing is released"
        )


def _check_id(name: str, value: object) -> None:
    if not isinstance(value, str) or _SAFE_ID.fullmatch(value) is None or ".." in value:
        raise InvalidAoiError(f"{name} is not a safe identifier")


def validate_cache_tenant(tenant: str) -> None:
    _check_id("tenant", tenant)


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


@dataclass(frozen=True)
class AoiRequest:
    tenant: str
    project: str
    source_id: str
    bbox: tuple[float, float, float, float]
    zoom: int

    def __post_init__(self) -> None:
        validate_cache_tenant(self.tenant)
        _check_id("project", self.project)
        _check_id("source_id", self.source_id)
        if (
            not isinstance(self.bbox, tuple)
            or len(self.bbox) != 4
            or not all(_is_number(v) for v in self.bbox)
        ):
            raise InvalidAoiError("bbox must be a tuple of 4 finite numbers")
        if type(self.zoom) is not int:
            raise InvalidAoiError("zoom must be an integer")


@dataclass(frozen=True)
class TilePlan:
    tiles: tuple[Any, ...]  # tile (hashable, z/x/y)

    def __post_init__(self) -> None:
        object.__setattr__(self, "tiles", tuple(dict.fromkeys(self.tiles)))

    @property
    def count(self) -> int:
        return len(self.tiles)


@dataclass(frozen=True)
class AoiManifest:
    expected: int
    obtained: int
    tile_sha256: Mapping[Any, str]  # chave: tile

    def __post_init__(self) -> None:
        if not 0 <= self.obtained <= self.expected:
            raise InvalidAoiError("obtained must satisfy 0 <= obtained <= expected")
        if len(self.tile_sha256) != self.obtained:
            raise InvalidAoiError("tile_sha256 size must equal obtained")

    @property
    def complete(self) -> bool:
        return self.obtained == self.expected


def url_has_credentials(url: str) -> bool:
    parts = urlsplit(url)
    if parts.username or parts.password:
        return True
    return any(
        name.lower() in CREDENTIAL_QUERY_PARAMS
        for name, _ in parse_qsl(parts.query, keep_blank_values=True)
    )


@dataclass(frozen=True)
class Provenance:
    source_id: str
    url_template: str
    fetched_at_utc: datetime
    provider_policy_id: str | None
    license_text_hash: str | None
    owner_exception: bool

    def __post_init__(self) -> None:
        if self.fetched_at_utc.tzinfo is None or self.fetched_at_utc.utcoffset() is None:
            raise InvalidAoiError("fetched_at_utc must be timezone-aware (UTC)")
        if url_has_credentials(self.url_template):
            raise InvalidAoiError("url_template must not carry credentials")


@dataclass(frozen=True)
class CacheEntry:
    key: str
    created_at: datetime
    last_used_at: datetime

    def expires_at(self) -> datetime:
        return self.last_used_at + CACHE_IDLE_TTL

    def is_expired(self, now: datetime) -> bool:
        return now >= self.expires_at()


def make_cache_key(
    tenant: str, project: str, source_id: str, zoom: int, address: TileCoordinate, url_template: str
) -> str:
    """Build a logical key from validated identifiers and a sanitized URL template."""
    template_hash = hashlib.sha256(url_template.encode()).hexdigest()
    return f"{tenant}/{project}/{source_id}/{zoom}/{address.x}/{address.y}/{template_hash}"
