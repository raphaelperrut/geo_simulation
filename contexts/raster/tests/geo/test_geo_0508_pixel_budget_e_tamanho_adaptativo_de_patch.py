"""Numeric oracle for AC-GEO-0508-FR-01 and the composite write guard."""

import json
import math
from dataclasses import replace
from pathlib import Path

import pytest

from contexts.raster.application.geo_0505_escrita_de_geotiff_composto import (
    IncompatiblePatchError,
    validate_patch_values,
)
from contexts.raster.application.geo_0507_estimativa_de_resolucao_nativa import (
    ResolutionAssessment,
    estimate_native_resolution,
)
from contexts.raster.application.geo_0508_pixel_budget_e_tamanho_adaptativo_de_patch import (
    MAX_ASPECT_RATIO,
    MAX_PATCH_ALIGNMENT,
    MAX_PATCH_SAMPLES,
    MIN_ASPECT_RATIO,
    PatchPlan,
    plan_patch,
)
from contexts.raster.domain.geospatial_reference import (
    GridSpec,
    InvalidOverviewLevelError,
    InvalidPatchAlignmentError,
    InvalidPatchAspectRatioError,
    InvalidPatchHeadroomError,
    InvalidPixelBudgetError,
    InvalidResolutionError,
    RasterDataset,
    TilePyramid,
)

pytestmark = pytest.mark.geo

GRID = GridSpec("EPSG:32723", (2.0, 0.0, 0.0, 0.0, -2.0, 0.0), 4096, 4096, False)
DATASET = RasterDataset(GRID, TilePyramid(()), "NONE", "NONE", "AREA", "NONE", "NONE")


def _resolution(grid: GridSpec, requested: float = 2.0) -> ResolutionAssessment:
    return estimate_native_resolution(grid, requested, lambda _: (2.0, 2.0, False))


def test_numeric_manifest() -> None:
    path = Path(__file__).resolve().parents[4] / "tests/fixtures/geo/geo-0508/manifest.json"
    fixture = json.loads(path.read_text(encoding="utf-8"))
    assert fixture["issue_id"] == "GEO-0508"
    assert fixture["fixture_type"] == "GEO_NUMERIC_FIXTURE"
    assert fixture["files_on_disk"] == []
    grid = replace(GRID, width=fixture["grid"][0], height=fixture["grid"][1])
    dataset = replace(DATASET, grid=grid, pyramid=TilePyramid(tuple(fixture["factors"])))
    overview_sizes = tuple(tuple(size) for size in fixture["overview_sizes"])

    for case in fixture["cases"]:
        result = plan_patch(
            dataset,
            _resolution(grid, case["requested_resolution"]),
            overview_sizes,
            **case["inputs"],
        )
        assert result == PatchPlan(**case["expected"])
        assert result.width * result.height <= result.usable_pixels
        assert result.width * result.height * case["inputs"]["bands"] <= MAX_PATCH_SAMPLES
        assert result.width % case["inputs"]["alignment"] == 0
        assert result.height % case["inputs"]["alignment"] == 0


def test_uses_actual_overview_dimensions() -> None:
    grid = replace(GRID, width=101, height=103)
    dataset = replace(DATASET, grid=grid, pyramid=TilePyramid((2,)))
    # An odd raster has an actual overview pixel size slightly below 4 m.
    resolution = _resolution(grid, 3.97)
    assert (
        plan_patch(dataset, resolution, ((51, 52),), pixel_limit=100, aspect_ratio=1).overview_level
        == 0
    )


def test_tight_grid_preserves_aspect_ratio() -> None:
    grid = replace(GRID, width=64, height=512)
    result = plan_patch(
        replace(DATASET, grid=grid),
        _resolution(grid),
        (),
        pixel_limit=4096,
        aspect_ratio=4,
        alignment=8,
    )
    assert result == PatchPlan(64, 16, None, 1, 4096)


@pytest.mark.parametrize(
    ("ratio", "shape"), [(MAX_ASPECT_RATIO, (4096, 1)), (MIN_ASPECT_RATIO, (1, 4096))]
)
def test_symmetric_aspect_ratio_limits(ratio: float, shape: tuple[int, int]) -> None:
    result = plan_patch(DATASET, _resolution(GRID), (), pixel_limit=4096, aspect_ratio=ratio)
    assert (result.width, result.height) == shape


def test_exact_sample_and_alignment_caps() -> None:
    result = plan_patch(
        DATASET,
        _resolution(GRID),
        (),
        pixel_limit=MAX_PATCH_SAMPLES,
        aspect_ratio=1,
        alignment=MAX_PATCH_ALIGNMENT,
    )
    assert result == PatchPlan(4096, 4096, None, 1, MAX_PATCH_SAMPLES)


@pytest.mark.parametrize("limit", [0, -1, True, 1.5, MAX_PATCH_SAMPLES + 1, 2**31, 10**500])
def test_invalid_pixel_budget(limit: int) -> None:
    with pytest.raises(InvalidPixelBudgetError):
        plan_patch(DATASET, _resolution(GRID), (), pixel_limit=limit, aspect_ratio=1)


def test_budget_accounts_for_bands_before_sizing() -> None:
    with pytest.raises(InvalidPixelBudgetError):
        plan_patch(
            DATASET,
            _resolution(GRID),
            (),
            pixel_limit=MAX_PATCH_SAMPLES // 2 + 1,
            aspect_ratio=1,
            bands=2,
        )


@pytest.mark.parametrize("bands", [0, -1, 65, True])
def test_invalid_band_count(bands: int) -> None:
    with pytest.raises(InvalidPixelBudgetError):
        plan_patch(DATASET, _resolution(GRID), (), pixel_limit=10, aspect_ratio=1, bands=bands)


@pytest.mark.parametrize("ratio", [0, -1, True, math.nan, math.inf, 1e-300, 4097])
def test_invalid_aspect_ratio(ratio: float) -> None:
    with pytest.raises(InvalidPatchAspectRatioError):
        plan_patch(DATASET, _resolution(GRID), (), pixel_limit=16, aspect_ratio=ratio)


@pytest.mark.parametrize("headroom", [-0.1, 1, 1.1, True, math.nan, math.inf])
def test_invalid_headroom(headroom: float) -> None:
    with pytest.raises(InvalidPatchHeadroomError):
        plan_patch(
            DATASET, _resolution(GRID), (), pixel_limit=16, aspect_ratio=1, headroom=headroom
        )


def test_headroom_can_leave_no_aligned_patch() -> None:
    with pytest.raises(InvalidPixelBudgetError):
        plan_patch(
            DATASET,
            _resolution(GRID),
            (),
            pixel_limit=64,
            aspect_ratio=1,
            alignment=8,
            headroom=0.01,
        )


@pytest.mark.parametrize("alignment", [0, -1, True, 3, MAX_PATCH_ALIGNMENT + 1])
def test_invalid_alignment(alignment: int) -> None:
    with pytest.raises(InvalidPatchAlignmentError):
        plan_patch(
            DATASET,
            _resolution(GRID),
            (),
            pixel_limit=100,
            aspect_ratio=1,
            alignment=alignment,
        )


def test_selected_grid_misalignment_is_not_hidden_by_base_level() -> None:
    dataset = replace(DATASET, pyramid=TilePyramid((3,)))
    with pytest.raises(InvalidPatchAlignmentError):
        plan_patch(
            dataset,
            _resolution(GRID, 6),
            ((1366, 1366),),
            pixel_limit=100,
            aspect_ratio=1,
            alignment=4,
        )


@pytest.mark.parametrize("sizes", [(), ((0, 2048),), ((4097, 2048),), ((4096, 4096),)])
def test_invalid_overview_metadata(sizes: tuple[tuple[int, int], ...]) -> None:
    dataset = replace(DATASET, pyramid=TilePyramid((2,)))
    with pytest.raises(InvalidOverviewLevelError):
        plan_patch(dataset, _resolution(GRID, 4), sizes, pixel_limit=100, aspect_ratio=1)


@pytest.mark.parametrize("native", [0.0, -1.0, math.nan, math.inf])
def test_invalid_native_resolution(native: float) -> None:
    bad = replace(_resolution(GRID), native_resolution=native)
    with pytest.raises(InvalidResolutionError, match="resolution must be positive and finite"):
        plan_patch(DATASET, bad, (), pixel_limit=100, aspect_ratio=1)


def test_finer_than_native_resolution_is_rejected() -> None:
    with pytest.raises(InvalidResolutionError, match="requested resolution exceeds native detail"):
        plan_patch(DATASET, _resolution(GRID, 1), (), pixel_limit=100, aspect_ratio=1)


@pytest.mark.parametrize(
    ("dtype", "value", "nodata"),
    [
        ("uint8", -1, None),
        ("uint8", 256, None),
        ("uint16", 70000.0, None),
        ("uint16", math.nan, math.nan),
        ("float32", 4e38, None),
        ("float32", math.nan, None),
        ("float32", math.nan, 0.0),
        ("float32", math.inf, math.nan),
        ("float32", -math.inf, math.nan),
        ("float64", math.nan, None),
        ("float64", math.inf, None),
        ("float32", -math.inf, None),
    ],
)
def test_composite_rejects_invalid_samples(dtype: str, value: float, nodata: float | None) -> None:
    with pytest.raises(
        IncompatiblePatchError, match="patch samples must be finite and fit the dtype"
    ):
        validate_patch_values((((value,),),), dtype, nodata)


def test_composite_accepts_dtype_limits() -> None:
    validate_patch_values((((0.0, 255.0),),), "uint8")
    validate_patch_values((((65535.0,),),), "uint16")
    validate_patch_values((((-3.4028234663852886e38, 3.4028234663852886e38),),), "float32")


def test_composite_accepts_nan_as_float_nodata() -> None:
    validate_patch_values((((math.nan,),),), "float32", math.nan)
