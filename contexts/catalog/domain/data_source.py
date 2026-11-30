"""DataSource aggregate and GeoSpec values (pure domain, stdlib only; FOUND-0062 unification).

The single ProviderPolicy lives in ``provider_policy``; this module depends on it, never the
reverse. Policy decisions are delegated to ``ProviderPolicy.evaluate`` via ``check_policy``.

Eight source kinds are represented (Google Satellite, WMS, WMTS, XYZ, GeoTIFF, COG, MBTiles and
local mosaic). Every source declares CRS/EPSG, affine transform, bounds and nodata; the checks
are deterministic and use the documented tolerance below. Ownership is explicit (Phase A): a
tenant, an organization and an opaque owner principal id are required, with no implicit owner.
Identity is only referenced by that opaque id; nothing here imports another context.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from contexts.catalog.domain.provider_policy import (
    LicenseAttestation,
    ProviderPolicy,
    _require_text,
    _require_uuid7,
)

# Documented tolerance: |a-b| <= max(abs_tol, REL_TOL*max(|a|,|b|)); abs_tol is expressed in
# CRS units (degrees for EPSG:4326, metres for EPSG:3857).
REL_TOL = 1e-9
ABS_TOL = {4326: 1e-9, 3857: 1e-6}
WEB_MERCATOR_HALF_WORLD = 20037508.342789244
TILE_SIZE = 256
MAX_ZOOM = 30
EXTENTS = {
    4326: (-180.0, -90.0, 180.0, 90.0),
    3857: (
        -WEB_MERCATOR_HALF_WORLD,
        -WEB_MERCATOR_HALF_WORLD,
        WEB_MERCATOR_HALF_WORLD,
        WEB_MERCATOR_HALF_WORLD,
    ),
}


class DomainError(ValueError):
    """Base class for Catalog invariant violations."""


class InvalidIdentifierError(DomainError):
    pass


class InvalidGeoSpecError(DomainError):
    pass


class PolicyViolationError(DomainError):
    def __init__(
        self, message: str, *, capability: str = "can_view", decision: str = "DENY"
    ) -> None:
        super().__init__(message)
        self.capability = capability
        self.decision = decision


class CrossTenantAccessError(PermissionError):
    """Raised when a caller or policy touches a record outside its tenant/organization."""


class SourceKind(StrEnum):
    GOOGLE_SATELLITE = "GOOGLE_SATELLITE"
    WMS = "WMS"
    WMTS = "WMTS"
    XYZ = "XYZ"
    GEOTIFF = "GEOTIFF"
    COG = "COG"
    MBTILES = "MBTILES"
    LOCAL_MOSAIC = "LOCAL_MOSAIC"


# Structural per-kind permission (deny-by-default: a kind absent here is never permitted).
# Remote kinds only need viewing; stored file kinds also persist source pixels; a local mosaic
# composes sources into a derived product. ProviderPolicy.evaluate owns every decision.
KIND_CAPABILITIES: dict[SourceKind, tuple[str, ...]] = {
    SourceKind.GOOGLE_SATELLITE: ("can_view",),
    SourceKind.WMS: ("can_view",),
    SourceKind.WMTS: ("can_view",),
    SourceKind.XYZ: ("can_view",),
    SourceKind.GEOTIFF: ("can_view", "can_persist_source_pixels"),
    SourceKind.COG: ("can_view", "can_persist_source_pixels"),
    SourceKind.MBTILES: ("can_view", "can_persist_source_pixels"),
    SourceKind.LOCAL_MOSAIC: ("can_view", "can_persist_source_pixels", "can_create_derivative"),
}
TILE_KINDS = frozenset(
    {SourceKind.GOOGLE_SATELLITE, SourceKind.WMTS, SourceKind.XYZ, SourceKind.MBTILES}
)
RASTER_FILE_KINDS = frozenset({SourceKind.GEOTIFF, SourceKind.COG})


class NoDataMode(StrEnum):
    VALUE = "VALUE"
    NAN = "NAN"
    ALPHA = "ALPHA"


def require_id(name: str, value: object) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise InvalidIdentifierError(f"{name} must be a non-empty string without padding")
    return value


def is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def close(a: float, b: float, epsg: int) -> bool:
    return math.isclose(a, b, rel_tol=REL_TOL, abs_tol=ABS_TOL[epsg])


@dataclass(frozen=True, slots=True)
class Scope:
    """Tenant scope of Catalog entities."""

    tenant_id: str
    organization_id: str

    def __post_init__(self) -> None:
        require_id("tenant_id", self.tenant_id)
        require_id("organization_id", self.organization_id)


@dataclass(frozen=True, slots=True)
class Bounds:
    min_x: float
    min_y: float
    max_x: float
    max_y: float

    def __post_init__(self) -> None:
        values = (self.min_x, self.min_y, self.max_x, self.max_y)
        if not all(is_number(v) and math.isfinite(v) for v in values):
            raise InvalidGeoSpecError("bounds must be finite numbers")
        if self.min_x >= self.max_x or self.min_y >= self.max_y:
            raise InvalidGeoSpecError("bounds must have min < max (non-empty, ordered)")

    def union(self, other: Bounds) -> Bounds:
        return Bounds(
            min(self.min_x, other.min_x),
            min(self.min_y, other.min_y),
            max(self.max_x, other.max_x),
            max(self.max_y, other.max_y),
        )


@dataclass(frozen=True, slots=True)
class Affine:
    """x = a*col + b*row + c ; y = d*col + e*row + f (GDAL order, pixel-is-area)."""

    a: float
    b: float
    c: float
    d: float
    e: float
    f: float

    def __post_init__(self) -> None:
        values = (self.a, self.b, self.c, self.d, self.e, self.f)
        if not all(is_number(v) and math.isfinite(v) for v in values):
            raise InvalidGeoSpecError("transform must contain finite numbers")
        if self.a * self.e - self.b * self.d == 0:
            raise InvalidGeoSpecError("transform is degenerate (determinant is zero)")
        if self.b != 0 or self.d != 0 or self.a <= 0 or self.e >= 0:
            raise InvalidGeoSpecError("only north-up transforms (a>0, e<0, b=d=0) are supported")


@dataclass(frozen=True, slots=True)
class NoData:
    mode: NoDataMode
    value: float | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.mode, NoDataMode):
            raise InvalidGeoSpecError("nodata mode must be a NoDataMode")
        if self.mode is NoDataMode.VALUE:
            if not is_number(self.value) or not math.isfinite(self.value):  # type: ignore[arg-type]
                raise InvalidGeoSpecError("nodata VALUE requires a finite number")
        elif self.value is not None:
            raise InvalidGeoSpecError(f"nodata {self.mode} must not carry a value")


@dataclass(frozen=True, slots=True)
class GeoSpec:
    """CRS/EPSG + transform + bounds + nodata; all four are mandatory for every kind."""

    epsg: int
    transform: Affine
    bounds: Bounds
    nodata: NoData

    def __post_init__(self) -> None:
        if isinstance(self.epsg, bool) or self.epsg not in EXTENTS:
            raise InvalidGeoSpecError(f"unsupported EPSG {self.epsg!r}; supported: 4326, 3857")
        if not isinstance(self.transform, Affine) or not isinstance(self.bounds, Bounds):
            raise InvalidGeoSpecError("transform and bounds are required")
        if not isinstance(self.nodata, NoData):
            raise InvalidGeoSpecError("nodata is required")
        ex = EXTENTS[self.epsg]
        b = self.bounds
        tol = ABS_TOL[self.epsg]
        if (
            b.min_x < ex[0] - tol
            or b.min_y < ex[1] - tol
            or b.max_x > ex[2] + tol
            or b.max_y > ex[3] + tol
        ):
            raise InvalidGeoSpecError(f"bounds outside the EPSG:{self.epsg} extent")

    @property
    def pixel_size(self) -> tuple[float, float]:
        return self.transform.a, -self.transform.e

    def anchored_to_bounds(self) -> bool:
        t, b = self.transform, self.bounds
        return close(t.c, b.min_x, self.epsg) and close(t.f, b.max_y, self.epsg)

    def anchored_to_tile_matrix(self) -> bool:
        if self.epsg != 3857:
            return False
        t, w = self.transform, WEB_MERCATOR_HALF_WORLD
        if not (close(t.c, -w, 3857) and close(t.f, w, 3857)):
            return False
        if not math.isclose(t.a, -t.e, rel_tol=REL_TOL):
            return False
        zoom = round(math.log2(2 * w / (TILE_SIZE * t.a)))
        return 0 <= zoom <= MAX_ZOOM and math.isclose(
            t.a, 2 * w / (TILE_SIZE * 2**zoom), rel_tol=REL_TOL
        )


def validate_spec_for_kind(kind: SourceKind, spec: GeoSpec) -> None:
    """Per-kind deterministic validation; raises InvalidGeoSpecError (blocks the source)."""
    if not isinstance(kind, SourceKind) or not isinstance(spec, GeoSpec):
        raise InvalidGeoSpecError("kind and spec are required")
    if kind in TILE_KINDS:
        if spec.epsg != 3857 or not spec.anchored_to_tile_matrix():
            raise InvalidGeoSpecError(f"{kind} requires EPSG:3857 and a tile-matrix transform")
        if spec.nodata.mode is not NoDataMode.ALPHA:
            raise InvalidGeoSpecError(f"{kind} nodata must be ALPHA (transparent tiles)")
    else:
        if not spec.anchored_to_bounds():
            raise InvalidGeoSpecError(f"{kind} transform origin must match the bounds top-left")
        if kind in RASTER_FILE_KINDS and spec.nodata.mode is NoDataMode.ALPHA:
            raise InvalidGeoSpecError(f"{kind} requires a nodata VALUE or NAN, not ALPHA")
        if kind is SourceKind.WMS and spec.nodata.mode is not NoDataMode.ALPHA:
            raise InvalidGeoSpecError("WMS nodata must be ALPHA (TRANSPARENT=TRUE)")


def build_mosaic_spec(tiles: tuple[GeoSpec, ...]) -> GeoSpec:
    """Local mosaic = set of local tiles/pre-renders, each with its own bounds (premise)."""
    if not tiles:
        raise InvalidGeoSpecError("mosaic needs at least one tile")
    first = tiles[0]
    union = first.bounds
    for tile in tiles:
        validate_spec_for_kind(SourceKind.LOCAL_MOSAIC, tile)
        if tile.epsg != first.epsg:
            raise InvalidGeoSpecError("mosaic tiles must share the same CRS")
        if tile.nodata != first.nodata:
            raise InvalidGeoSpecError("mosaic tiles must share the same nodata")
        for got, want in zip(tile.pixel_size, first.pixel_size, strict=True):
            if not close(got, want, first.epsg):
                raise InvalidGeoSpecError("mosaic tiles must share the same pixel size")
        union = union.union(tile.bounds)
    transform = Affine(first.transform.a, 0.0, union.min_x, 0.0, first.transform.e, union.max_y)
    return GeoSpec(first.epsg, transform, union, first.nodata)


@dataclass(frozen=True, slots=True)
class DataSource:
    """Aggregate root. owner_principal_id is an opaque Identity id (no Identity write).

    ``data_source_id`` (UUIDv7) and ``provider_id`` are the published FOUND-0032/0033 identity;
    ``tenant_id`` is ``scope.tenant_id``.
    """

    scope: Scope
    source_id: str
    owner_principal_id: str
    kind: SourceKind
    location: str
    provider_policy_id: str
    spec: GeoSpec
    data_source_id: UUID
    provider_id: str
    license_text_hash: str | None = None

    def __post_init__(self) -> None:
        require_id("source_id", self.source_id)
        require_id("owner_principal_id", self.owner_principal_id)
        require_id("location", self.location)
        require_id("provider_policy_id", self.provider_policy_id)
        _require_uuid7(self.data_source_id, "data_source_id")
        _require_text(self, "provider_id")
        validate_spec_for_kind(self.kind, self.spec)

    @property
    def tenant_id(self) -> str:
        return self.scope.tenant_id

    def check_policy(
        self,
        policy: ProviderPolicy,
        at: datetime,
        attestation: LicenseAttestation | None = None,
        *,
        authenticated_principal_id: str | None = None,
        authorized_project_id: str | None = None,
        operation_capabilities: tuple[str, ...] = (),
    ) -> None:
        """Require ALLOW for every capability of the kind and the requested operation."""
        if policy.tenant_id != self.scope.tenant_id:
            raise CrossTenantAccessError("policy belongs to another tenant")
        if (policy.provider_policy_id, policy.provider_id) != (
            self.provider_policy_id,
            self.provider_id,
        ):
            raise PolicyViolationError("policy does not belong to this source policy/provider")
        required = KIND_CAPABILITIES.get(self.kind)
        if not required:
            raise PolicyViolationError(f"no permission rule for {self.kind}")
        for capability in dict.fromkeys((*required, *operation_capabilities)):
            decision = policy.evaluate(
                capability,
                at,
                attestation,
                authenticated_principal_id=authenticated_principal_id,
                authorized_project_id=authorized_project_id,
                source_id=self.source_id,
                expected_text_hash=self.license_text_hash,
            )
            if decision != "ALLOW":
                raise PolicyViolationError(
                    f"policy {policy.provider_policy_id} denies {capability} for {self.kind}: "
                    f"{decision}",
                    capability=capability,
                    decision=decision,
                )
