"""Structural validation and golden execution for the FOUND-0030 primitives contract.

The shared v1 schema is reused by $ref; semantics are re-checked on top of the
structural validation. A missing rule is a blocker. No runtime, storage or workflow.
"""

import json
from pathlib import Path
from typing import Any

from contexts.raster.adapters.geospatial_reference import EXPLICIT_FIELDS, load_registry
from contexts.raster.domain.geospatial_reference import GridSpec
from contexts.raster.domain.screen_map_raster_pixel import (
    AffineTransform,
    PixelGrid,
    ScreenViewport,
    TransformChain,
)

PUBLIC = Path(__file__).resolve().parents[1] / "contracts-public"
CONTRACT_NAME = "found_0030_definir_primitives_telamaparasterpixel.json"


def load_contract() -> dict[str, Any]:
    contract: dict[str, Any] = json.loads((PUBLIC / CONTRACT_NAME).read_text())
    return contract


def chain_from_record(record: dict[str, Any]) -> TransformChain:
    """Build the single transform chain declared by a record (nothing inferred)."""
    ref, screen, view = record["reference"], record["screen"], record["map"]
    viewport = ScreenViewport(
        screen["width_px"], screen["height_px"], tuple(view["center"]), view["resolution"]
    )
    grid = PixelGrid(
        ref["crs"],
        AffineTransform.from_sequence(ref["transform"]),
        ref["width"],
        ref["height"],
        record["pixel"]["semantics"],
    )
    return TransformChain.build(viewport, grid)


def _close(actual: tuple[float, float], expected: list[float], tol: float, what: str) -> None:
    if any(abs(a - e) > tol for a, e in zip(actual, expected, strict=True)):
        raise ValueError(f"golden mismatch ({what}): {actual} != {expected}")


def validate_primitives_record(record: dict[str, Any]) -> None:
    """Validate against the public contract, then enforce semantics and goldens."""
    from jsonschema import Draft202012Validator  # type: ignore[import-untyped]

    Draft202012Validator(load_contract(), registry=load_registry()).validate(record)
    ref = record["reference"]
    missing = [f for f in EXPLICIT_FIELDS if f not in ref]
    if missing:
        raise ValueError("explicit rule missing (publication blocker): " + ", ".join(missing))
    if ref["crs"] == record["map"]["display_crs"]:
        raise ValueError("EPSG:3857 is a display CRS, not an analysis/storage CRS")
    if record["pixel"]["semantics"] != ref["grid_alignment"]:
        raise ValueError("pixel semantics must equal reference.grid_alignment")
    GridSpec(ref["crs"], tuple(ref["transform"]), ref["width"], ref["height"], ref["rotated_grid"])
    a, _b, c, _d, e, f = ref["transform"]
    x0, x1 = sorted((c, c + a * ref["width"]))
    y0, y1 = sorted((f, f + e * ref["height"]))
    if not ref["rotated_grid"] and [x0, y0, x1, y1] != [float(v) for v in ref["bounds"]]:
        raise ValueError("bounds must match transform, width and height")
    if not ref["rotated_grid"] and [abs(a), abs(e)] != [float(v) for v in ref["resolution"]]:
        raise ValueError("resolution must match transform")
    if ref["nodata_policy"] == "PER_BAND" and len(ref.get("nodata_values", [])) != len(
        ref["bands"]
    ):
        raise ValueError("PER_BAND nodata requires one value per band")
    chain = chain_from_record(record)
    for case in record["golden_tests"]:
        tol = case["tolerance"]
        screen = tuple(case["screen"])
        _close(chain.viewport.screen_to_map(screen), case["map"], tol["map"], "map")
        _close(chain.screen_to_crs(screen), case["crs"], tol["crs"], "crs")
        _close(chain.screen_to_raster(screen), case["raster"], tol["raster"], "raster")
        pixel = chain.screen_to_pixel(screen)
        if list(pixel) != case["pixel"] or chain.grid.contains(pixel) != case["in_grid"]:
            raise ValueError(f"golden mismatch (pixel): {pixel} in {case['name']}")
