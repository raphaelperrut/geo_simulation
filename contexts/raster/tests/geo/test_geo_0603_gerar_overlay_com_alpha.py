"""GEO-0603 acceptance: alpha 0 outside the mask, configurable feather, leak validation."""

import json
from fractions import Fraction
from pathlib import Path

import pytest

from contexts.raster.application.geo_0603_gerar_overlay_com_alpha import (
    MAX_FEATHER_PIXELS,
    generate_alpha_overlay,
    verify_no_alpha_leak,
)
from contexts.raster.domain.geospatial_reference import (
    AlphaLeakError,
    InvalidFeatherError,
    InvalidOverlayMaskError,
    MaskDimensionMismatchError,
    OverlayAlphaError,
)

pytestmark = pytest.mark.geo

MANIFEST = json.loads(
    (Path(__file__).parents[4] / "tests/fixtures/geo/geo-0603/manifest.json").read_text("utf-8")
)
H, W = MANIFEST["height"], MANIFEST["width"]


def _mask(rows: list[str]) -> bytes:
    return bytes(1 if ch == "#" else 0 for row in rows for ch in row)


def _patch(bands: int, h: int = H, w: int = W) -> bytes:
    return bytes((37 * b + 11 * i) % 251 for b in range(bands) for i in range(h * w))


def _expected_alpha(mask: bytes, h: int, w: int, feather: int) -> list[int]:
    """Independent oracle: brute-force L1 distance to the nearest in-image outside pixel."""
    outside = [(r, c) for r in range(h) for c in range(w) if not mask[r * w + c]]
    result = []
    for r in range(h):
        for c in range(w):
            if not mask[r * w + c]:
                result.append(0)
                continue
            d = min((abs(r - a) + abs(c - b) for a, b in outside), default=10**9)
            if d > feather:
                result.append(255)
            else:
                value = Fraction(255 * d, feather + 1)
                result.append(int(value + Fraction(1, 2)))  # round half up
    return result


def _alpha(overlay_rgba: bytes) -> list[int]:
    return [overlay_rgba[i] for i in range(3, len(overlay_rgba), 4)]


ISLAND = _mask(MANIFEST["masks"]["island"])
EDGE = _mask(MANIFEST["masks"]["image_edge"])
EMPTY = bytes(H * W)
FULL = bytes([1]) * (H * W)
MASKS = {"empty": EMPTY, "full": FULL, "island": ISLAND, "image_edge": EDGE}


def test_manifest_is_numeric_fixture() -> None:
    assert MANIFEST["issue_id"] == "GEO-0603"
    assert MANIFEST["fixture_type"] == "GEO_NUMERIC_FIXTURE"
    assert MANIFEST["files_on_disk"] == []
    assert MANIFEST["max_feather_pixels"] == MAX_FEATHER_PIXELS
    assert all(len(row) == W for rows in MANIFEST["masks"].values() for row in rows)


@pytest.mark.parametrize("name", sorted(MASKS))
@pytest.mark.parametrize("feather", MANIFEST["feathers"])
def test_alpha_matches_independent_oracle(name: str, feather: int) -> None:
    mask = MASKS[name]
    out = generate_alpha_overlay(_patch(3), 3, H, W, mask, feather)
    assert _alpha(out.rgba) == _expected_alpha(mask, H, W, feather)
    assert (out.width, out.height, out.feather) == (W, H, feather)
    assert len(out.rgba) == 4 * H * W


@pytest.mark.parametrize("name", sorted(MASKS))
@pytest.mark.parametrize("feather", MANIFEST["feathers"])
def test_alpha_is_exactly_zero_outside_mask(name: str, feather: int) -> None:
    mask = MASKS[name]
    alpha = _alpha(generate_alpha_overlay(_patch(3), 3, H, W, mask, feather).rgba)
    assert all(a == 0 for a, m in zip(alpha, mask, strict=True) if m == 0)
    assert all(a > 0 for a, m in zip(alpha, mask, strict=True) if m == 1)


def test_empty_mask_is_fully_transparent() -> None:
    assert set(_alpha(generate_alpha_overlay(_patch(1), 1, H, W, EMPTY, 3).rgba)) == {0}


def test_full_mask_is_fully_opaque_even_with_feather() -> None:
    assert set(_alpha(generate_alpha_overlay(_patch(1), 1, H, W, FULL, 5).rgba)) == {255}


def test_hard_edge_has_only_0_and_255() -> None:
    alpha = _alpha(generate_alpha_overlay(_patch(3), 3, H, W, ISLAND, 0).rgba)
    assert set(alpha) == {0, 255}


def test_feather_one_island_values() -> None:
    mask = _mask(["....", ".##.", ".##.", "...."])
    alpha = _alpha(generate_alpha_overlay(_patch(1, 4, 4), 1, 4, 4, mask, 1).rgba)
    # every inside pixel touches the outside: depth 1 -> round(255 / 2) = 128
    assert alpha == [0, 0, 0, 0, 0, 128, 128, 0, 0, 128, 128, 0, 0, 0, 0, 0]


def test_image_border_is_not_a_mask_edge() -> None:
    mask = _mask(["###", "###", "..."])
    alpha = _alpha(generate_alpha_overlay(_patch(1, 3, 3), 1, 3, 3, mask, 2).rgba)
    # row 0 sits on the image border (not a mask edge): depth 2 -> round(255 * 2 / 3) = 170
    assert alpha[:3] == [170, 170, 170]
    assert alpha[3:6] == [85, 85, 85]
    assert alpha[6:] == [0, 0, 0]


def test_rgb_channels_come_from_patch_and_gray_is_replicated() -> None:
    rgb = _patch(3, 2, 2)
    out = generate_alpha_overlay(rgb, 3, 2, 2, bytes([1, 1, 1, 1]), 0).rgba
    for i in range(4):
        assert out[4 * i : 4 * i + 3] == bytes([rgb[i], rgb[4 + i], rgb[8 + i]])
    gray = bytes([10, 20, 30, 40])
    out = generate_alpha_overlay(gray, 1, 2, 2, bytes([1, 1, 1, 1]), 0).rgba
    assert out == b"".join(bytes([g, g, g, 255]) for g in gray)


@pytest.mark.parametrize("feather", [-1, MAX_FEATHER_PIXELS + 1, 1.5, "2", None, True])
def test_invalid_feather_rejected(feather: object) -> None:
    with pytest.raises(InvalidFeatherError):
        generate_alpha_overlay(_patch(3), 3, H, W, ISLAND, feather)  # type: ignore[arg-type]


def test_max_feather_is_accepted() -> None:
    out = generate_alpha_overlay(_patch(3), 3, H, W, ISLAND, MAX_FEATHER_PIXELS)
    assert min(a for a, m in zip(_alpha(out.rgba), ISLAND, strict=True) if m) >= 1


def test_mask_dimension_mismatch_rejected() -> None:
    with pytest.raises(MaskDimensionMismatchError):
        generate_alpha_overlay(_patch(3), 3, H, W, ISLAND[:-1], 0)
    with pytest.raises(MaskDimensionMismatchError):
        generate_alpha_overlay(_patch(3), 3, H, W, ISLAND + b"\x00", 0)


@pytest.mark.parametrize(
    ("bands", "h", "w"),
    [(2, H, W), (0, H, W), (3, 0, W), (3, H, 0), (3, -1, W), (3, 100_001, 1), (3, H + 0.5, W)],
)
def test_invalid_shape_rejected(bands: int, h: int, w: int) -> None:
    with pytest.raises(InvalidOverlayMaskError):
        generate_alpha_overlay(_patch(3), bands, h, w, ISLAND, 0)


def test_invalid_mask_values_and_types_rejected() -> None:
    bad = bytearray(ISLAND)
    bad[0] = 2
    with pytest.raises(InvalidOverlayMaskError):
        generate_alpha_overlay(_patch(3), 3, H, W, bytes(bad), 0)
    with pytest.raises(InvalidOverlayMaskError):
        generate_alpha_overlay(_patch(3), 3, H, W, list(ISLAND), 0)  # type: ignore[arg-type]
    with pytest.raises(InvalidOverlayMaskError):
        generate_alpha_overlay(_patch(3)[:-1], 3, H, W, ISLAND, 0)


def test_sample_budget_rejected() -> None:
    with pytest.raises(InvalidOverlayMaskError):
        generate_alpha_overlay(b"", 3, 4097, 4096, b"", 0)


def test_inputs_are_not_modified() -> None:
    patch, mask = bytearray(_patch(3)), bytearray(ISLAND)
    before = (bytes(patch), bytes(mask))
    generate_alpha_overlay(patch, 3, H, W, mask, 2)
    assert (bytes(patch), bytes(mask)) == before


def test_errors_share_domain_base() -> None:
    for err in (
        AlphaLeakError,
        InvalidFeatherError,
        InvalidOverlayMaskError,
        MaskDimensionMismatchError,
    ):
        assert issubclass(err, OverlayAlphaError)


def test_leak_detected_with_tampered_alpha() -> None:
    rgba = bytearray(generate_alpha_overlay(_patch(3), 3, H, W, ISLAND, 1).rgba)
    outside = ISLAND.index(0)
    rgba[4 * outside + 3] = 1
    with pytest.raises(AlphaLeakError):
        verify_no_alpha_leak(rgba, ISLAND, H, W)


def test_leak_detected_with_tampered_mask() -> None:
    rgba = generate_alpha_overlay(_patch(3), 3, H, W, ISLAND, 0).rgba
    shrunk = bytearray(ISLAND)
    shrunk[shrunk.index(1)] = 0
    with pytest.raises(AlphaLeakError):
        verify_no_alpha_leak(rgba, bytes(shrunk), H, W)


def test_verify_accepts_clean_overlay_and_rejects_size_mismatch() -> None:
    rgba = generate_alpha_overlay(_patch(3), 3, H, W, ISLAND, 1).rgba
    verify_no_alpha_leak(rgba, ISLAND, H, W)
    with pytest.raises(MaskDimensionMismatchError):
        verify_no_alpha_leak(rgba[:-4], ISLAND, H, W)
