"""GEO-0102 adapters: tenant-isolated in-memory repository and real offline format parsers.

GeoTIFF/COG are parsed from the TIFF byte structure, MBTiles through sqlite3 and the WMS/WMTS
capabilities through an XML parser; nothing here touches the network (remote servers are not
deterministic, so WMS/WMTS are fed with offline capabilities documents).
"""

from __future__ import annotations

import math
import sqlite3
import struct
import xml.etree.ElementTree as ET  # noqa: S405 - offline, test/fixture documents only
from pathlib import Path

from contexts.catalog.application.geo_0102_modelar_datasource_e_providerpolicy import (
    NotFoundError,
)
from contexts.catalog.domain.data_source import (
    TILE_SIZE,
    WEB_MERCATOR_HALF_WORLD,
    Affine,
    Bounds,
    CrossTenantAccessError,
    DataSource,
    GeoSpec,
    InvalidGeoSpecError,
    NoData,
    NoDataMode,
    Scope,
)
from contexts.catalog.domain.provider_policy import ProviderPolicy

MAX_LAT = 85.0511287798066
OGC_PIXEL_SIZE = 0.00028


class InMemoryCatalogRepository:
    """Records are keyed by id; any other tenant/organization is denied."""

    def __init__(self) -> None:
        self._policies: dict[str, ProviderPolicy] = {}
        self._sources: dict[str, DataSource] = {}

    @staticmethod
    def _check(caller: Scope, existing: ProviderPolicy | DataSource | None) -> None:
        # Policies are tenant-scoped (public contract); sources are tenant + organization scoped.
        if isinstance(existing, DataSource):
            allowed = existing.scope == caller
        else:
            allowed = existing is None or existing.tenant_id == caller.tenant_id
        if not allowed:
            raise CrossTenantAccessError("record belongs to another tenant or organization")

    def save_policy(self, caller: Scope, policy: ProviderPolicy) -> None:
        if policy.tenant_id != caller.tenant_id:
            raise CrossTenantAccessError("caller tenant differs from policy tenant")
        self._check(caller, self._policies.get(policy.provider_policy_id))
        self._policies[policy.provider_policy_id] = policy

    def get_policy(self, caller: Scope, policy_id: str) -> ProviderPolicy:
        existing = self._policies.get(policy_id)
        self._check(caller, existing)
        if existing is None:
            raise NotFoundError(policy_id)
        return existing

    def save_source(self, caller: Scope, source: DataSource) -> None:
        if source.scope != caller:
            raise CrossTenantAccessError("caller scope differs from source scope")
        self._check(caller, self._sources.get(source.source_id))
        self._sources[source.source_id] = source

    def get_source(self, caller: Scope, source_id: str) -> DataSource:
        existing = self._sources.get(source_id)
        self._check(caller, existing)
        if existing is None:
            raise NotFoundError(source_id)
        return existing


# ---------------------------------------------------------------- coordinates / tile matrix


def lonlat_to_mercator(lon: float, lat: float) -> tuple[float, float]:
    lat = max(-MAX_LAT, min(MAX_LAT, lat))
    x = WEB_MERCATOR_HALF_WORLD * lon / 180.0
    y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * WEB_MERCATOR_HALF_WORLD / math.pi
    return x, y


def mercator_bounds(west: float, south: float, east: float, north: float) -> Bounds:
    min_x, min_y = lonlat_to_mercator(west, south)
    max_x, max_y = lonlat_to_mercator(east, north)
    return Bounds(min_x, min_y, max_x, max_y)


def tile_matrix_transform(zoom: int) -> Affine:
    if isinstance(zoom, bool) or not isinstance(zoom, int) or not 0 <= zoom <= 30:
        raise InvalidGeoSpecError("zoom must be an integer within [0, 30]")
    res = 2 * WEB_MERCATOR_HALF_WORLD / (TILE_SIZE * 2**zoom)
    return Affine(res, 0.0, -WEB_MERCATOR_HALF_WORLD, 0.0, -res, WEB_MERCATOR_HALF_WORLD)


def tile_spec(zoom: int, bounds_lonlat: tuple[float, float, float, float]) -> GeoSpec:
    """Spec for Google Satellite / XYZ tile pyramids at a zoom (alpha = transparent tiles)."""
    return GeoSpec(
        3857,
        tile_matrix_transform(zoom),
        mercator_bounds(*bounds_lonlat),
        NoData(NoDataMode.ALPHA),
    )


# ------------------------------------------------------------------------------- GeoTIFF/COG

_TYPES = {1: ("B", 1), 2: ("c", 1), 3: ("H", 2), 4: ("I", 4), 12: ("d", 8)}
TAG_WIDTH, TAG_HEIGHT, TAG_SUBFILE, TAG_TILE_WIDTH = 256, 257, 254, 322
TAG_PIXEL_SCALE, TAG_TIEPOINT, TAG_GEOKEYS, TAG_NODATA = 33550, 33922, 34735, 42113
TAG_TRANSFORMATION = 34264


def _read_ifds(data: bytes) -> list[dict[int, tuple[object, ...]]]:
    if len(data) < 8 or data[:2] not in (b"II", b"MM"):
        raise InvalidGeoSpecError("not a TIFF file")
    end = "<" if data[:2] == b"II" else ">"
    if struct.unpack_from(end + "H", data, 2)[0] != 42:
        raise InvalidGeoSpecError("unsupported TIFF (BigTIFF is not supported)")
    offset = struct.unpack_from(end + "I", data, 4)[0]
    ifds: list[dict[int, tuple[object, ...]]] = []
    try:
        while offset and len(ifds) < 64:
            count = struct.unpack_from(end + "H", data, offset)[0]
            tags: dict[int, tuple[object, ...]] = {}
            for i in range(count):
                base = offset + 2 + 12 * i
                tag, typ, n = struct.unpack_from(end + "HHI", data, base)
                if typ not in _TYPES:
                    continue
                code, size = _TYPES[typ]
                where = (
                    base + 8 if size * n <= 4 else struct.unpack_from(end + "I", data, base + 8)[0]
                )
                if typ == 2:
                    tags[tag] = (data[where : where + n],)
                else:
                    tags[tag] = struct.unpack_from(end + f"{n}{code}", data, where)
            ifds.append(tags)
            offset = struct.unpack_from(end + "I", data, offset + 2 + 12 * count)[0]
    except struct.error as exc:
        raise InvalidGeoSpecError(f"corrupt TIFF structure: {exc}") from exc
    if not ifds:
        raise InvalidGeoSpecError("TIFF has no IFD")
    return ifds


def _parse_nodata(raw: bytes) -> NoData:
    text = raw.split(b"\x00")[0].decode("ascii", "replace").strip()
    if text.lower() == "nan":
        return NoData(NoDataMode.NAN)
    try:
        value = float(text)
    except ValueError as exc:
        raise InvalidGeoSpecError(f"unparseable GDAL_NODATA {text!r}") from exc
    if not math.isfinite(value):
        raise InvalidGeoSpecError("GDAL_NODATA must be finite or nan")
    return NoData(NoDataMode.VALUE, value)


def parse_geotiff(data: bytes) -> tuple[GeoSpec, bool]:
    """Return (spec, is_cog). Missing CRS, transform or nodata blocks the source."""
    ifds = _read_ifds(data)
    tags = ifds[0]
    for required, label in ((TAG_WIDTH, "width"), (TAG_HEIGHT, "height")):
        if required not in tags:
            raise InvalidGeoSpecError(f"TIFF {label} missing")
    width, height = int(tags[TAG_WIDTH][0]), int(tags[TAG_HEIGHT][0])  # type: ignore[call-overload]
    if width <= 0 or height <= 0:
        raise InvalidGeoSpecError("TIFF dimensions must be positive")
    if TAG_TRANSFORMATION in tags:
        raise InvalidGeoSpecError("ModelTransformation is not supported; use tiepoint+scale")
    if TAG_PIXEL_SCALE not in tags or TAG_TIEPOINT not in tags:
        raise InvalidGeoSpecError("GeoTIFF transform (pixel scale + tiepoint) missing")
    sx, sy = float(tags[TAG_PIXEL_SCALE][0]), float(tags[TAG_PIXEL_SCALE][1])  # type: ignore[arg-type]
    i, j, _k, x, y, _z = (float(v) for v in tags[TAG_TIEPOINT][:6])  # type: ignore[arg-type]
    keys = tags.get(TAG_GEOKEYS)
    if not keys:
        raise InvalidGeoSpecError("GeoKeyDirectory (CRS) missing")
    epsg = 0
    for n in range(int(keys[3])):  # type: ignore[call-overload]
        key, loc, _cnt, val = keys[4 + 4 * n : 8 + 4 * n]
        if key == 1025 and loc == 0 and val == 2:
            raise InvalidGeoSpecError("PixelIsPoint rasters are not supported")
        if key in (2048, 3072) and loc == 0:
            epsg = int(val)  # type: ignore[call-overload]
    if not epsg:
        raise InvalidGeoSpecError("EPSG code missing in GeoKeyDirectory")
    if TAG_NODATA not in tags:
        raise InvalidGeoSpecError("GDAL_NODATA missing")
    transform = Affine(sx, 0.0, x - i * sx, 0.0, -sy, y + j * sy)
    bounds = Bounds(
        transform.c,
        transform.f - height * sy,
        transform.c + width * sx,
        transform.f,
    )
    spec = GeoSpec(epsg, transform, bounds, _parse_nodata(tags[TAG_NODATA][0]))  # type: ignore[arg-type]
    overview = any(int(t.get(TAG_SUBFILE, (0,))[0]) & 1 for t in ifds[1:])  # type: ignore[call-overload]
    return spec, TAG_TILE_WIDTH in tags and overview


# ----------------------------------------------------------------------------------- MBTiles


def parse_mbtiles(path: Path) -> GeoSpec:
    """Read bounds/zoom from the real MBTiles metadata table (tiles are alpha-capable)."""
    uri = f"file:{path}?mode=ro"
    try:
        with sqlite3.connect(uri, uri=True) as db:
            meta = dict(db.execute("SELECT name, value FROM metadata"))
    except sqlite3.Error as exc:
        raise InvalidGeoSpecError(f"invalid MBTiles: {exc}") from exc
    try:
        west, south, east, north = (float(v) for v in meta["bounds"].split(","))
        zoom = int(meta["maxzoom"])
    except (KeyError, ValueError) as exc:
        raise InvalidGeoSpecError("MBTiles metadata needs bounds and maxzoom") from exc
    return tile_spec(zoom, (west, south, east, north))


# ----------------------------------------------------------------- WMS / WMTS (offline XML)


def _text(root: ET.Element, path: str) -> str:
    node = root.find(path)
    if node is None or node.text is None:
        raise InvalidGeoSpecError(f"capabilities element {path} missing")
    return node.text.strip()


def parse_wms_capabilities(xml: str, width: int, height: int) -> GeoSpec:
    """Offline WMS 1.3.0 capabilities; the grid is the declared GetMap size (width x height)."""
    ns = "{http://www.opengis.net/wms}"
    if width <= 0 or height <= 0:
        raise InvalidGeoSpecError("WMS GetMap size must be positive")
    root = ET.fromstring(xml)  # noqa: S314 - offline fixture document
    box = root.find(f".//{ns}Layer/{ns}EX_GeographicBoundingBox")
    if box is None:
        raise InvalidGeoSpecError("WMS EX_GeographicBoundingBox missing")
    west, east, south, north = (
        float(_text(box, f"{ns}{n}"))
        for n in (
            "westBoundLongitude",
            "eastBoundLongitude",
            "southBoundLatitude",
            "northBoundLatitude",
        )
    )
    bounds = Bounds(west, south, east, north)
    transform = Affine((east - west) / width, 0.0, west, 0.0, -(north - south) / height, north)
    return GeoSpec(4326, transform, bounds, NoData(NoDataMode.ALPHA))


def parse_wmts_capabilities(xml: str, matrix_id: str) -> GeoSpec:
    """Offline WMTS capabilities: TileMatrix scale/top-left plus the WGS84 layer bounds."""
    wmts, ows = "{http://www.opengis.net/wmts/1.0}", "{http://www.opengis.net/ows/1.1}"
    root = ET.fromstring(xml)  # noqa: S314 - offline fixture document
    crs = _text(root, f".//{wmts}TileMatrixSet/{ows}SupportedCRS")
    if not crs.endswith("3857"):
        raise InvalidGeoSpecError("only EPSG:3857 tile matrix sets are supported")
    for matrix in root.iter(f"{wmts}TileMatrix"):
        if _text(matrix, f"{ows}Identifier") == matrix_id:
            scale = float(_text(matrix, f"{wmts}ScaleDenominator"))
            left, top = (float(v) for v in _text(matrix, f"{wmts}TopLeftCorner").split())
            res = scale * OGC_PIXEL_SIZE
            lower = _text(root, f".//{ows}WGS84BoundingBox/{ows}LowerCorner").split()
            upper = _text(root, f".//{ows}WGS84BoundingBox/{ows}UpperCorner").split()
            return GeoSpec(
                3857,
                Affine(res, 0.0, left, 0.0, -res, top),
                mercator_bounds(float(lower[0]), float(lower[1]), float(upper[0]), float(upper[1])),
                NoData(NoDataMode.ALPHA),
            )
    raise InvalidGeoSpecError(f"TileMatrix {matrix_id} not found")
