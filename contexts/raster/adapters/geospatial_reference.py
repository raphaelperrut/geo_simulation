"""Structural validation and binding checks for the Geospatial Reference contract.

The shared v1 schema is reused by $ref; ADR-023 semantics are re-checked on top
of the structural validation. No runtime, storage or workflow.
"""

import json
from pathlib import Path
from typing import Any

from contexts.raster.domain.geospatial_reference import (
    GridSpec,
    RasterDataset,
    TilePyramid,
    allowed_methods,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0029_materializar_geospatial_reference_contract.json"
EXPLICIT_FIELDS = (
    "partial_pixel_policy",
    "rotated_grid",
    "antimeridian_strategy",
    "polar_strategy",
    "validation_status",
)
POLAR_LATITUDE = 85.0


def load_registry() -> Any:
    """Registry with the shared reference schema (reused, not redeclared)."""
    from referencing import Registry, Resource

    schema = json.loads((PUBLIC / "schemas" / "geospatial-reference.schema.json").read_text())
    registry: Any = Registry()
    return registry.with_resource(schema["$id"], Resource.from_contents(schema))


def load_contract() -> dict[str, Any]:
    contract: dict[str, Any] = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    return contract


def dataset_from_record(record: dict[str, Any]) -> RasterDataset:
    """Project a schema-valid record into the frozen domain aggregate."""
    ref = record["reference"]
    grid = GridSpec(
        crs=ref["crs"],
        transform=tuple(ref["transform"]),
        width=ref["width"],
        height=ref["height"],
        rotated=ref["rotated_grid"],
    )
    return RasterDataset(
        grid=grid,
        pyramid=TilePyramid(tuple(ref.get("overview_levels", []))),
        nodata_policy=ref["nodata_policy"],
        alpha_policy=ref["alpha_policy"],
        partial_pixel_policy=ref["partial_pixel_policy"],
        antimeridian_strategy=ref["antimeridian_strategy"],
        polar_strategy=ref["polar_strategy"],
    )


def validate_geospatial_record(record: dict[str, Any]) -> None:
    """Validate against the public contract, then enforce ADR-023 semantics."""
    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

    Draft202012Validator(load_contract(), registry=load_registry()).validate(record)
    ref = record["reference"]
    missing = [f for f in EXPLICIT_FIELDS if f not in ref]
    if missing:
        raise ValueError("explicit rule missing (publication blocker): " + ", ".join(missing))
    dataset = dataset_from_record(record)
    grid = dataset.grid
    a, _b, c, _d, e, f = grid.transform
    x0, x1 = sorted((c, c + a * grid.width))
    y0, y1 = sorted((f, f + e * grid.height))
    if not grid.rotated and [x0, y0, x1, y1] != [float(v) for v in ref["bounds"]]:
        raise ValueError("bounds must match transform, width and height")
    if not grid.rotated and [abs(a), abs(e)] != [float(v) for v in ref["resolution"]]:
        raise ValueError("resolution must match transform")
    bands = ref["bands"]
    if ref["nodata_policy"] == "PER_BAND" and len(ref.get("nodata_values", [])) != len(bands):
        raise ValueError("PER_BAND nodata requires one value per band")
    if ref["nodata_policy"] == "VALIDITY_MASK" and not ref.get("validity_mask_artifact_id"):
        raise ValueError("VALIDITY_MASK requires validity_mask_artifact_id")
    if ref["alpha_policy"] != "NONE" and not any(b["role"] == "alpha" for b in bands):
        raise ValueError("alpha policy requires an alpha band")
    if ref["crs"] == "EPSG:4326":
        crosses = x0 < -180 or x1 > 180
        if crosses and dataset.antimeridian_strategy == "NOT_APPLICABLE":
            raise ValueError("antimeridian crossing requires split or wrap")
        if max(abs(y0), abs(y1)) >= POLAR_LATITUDE and dataset.polar_strategy == "NOT_APPLICABLE":
            raise ValueError("polar latitude requires local projected CRS or rejection")
    reproj = record["reprojection"]
    if reproj["method"] not in allowed_methods(reproj["data_kind"]):
        raise ValueError("resampling method not allowed for data kind")
    if record["storage"]["crs_epsg"] != ref["crs"]:
        raise ValueError("storage must preserve the source CRS")
