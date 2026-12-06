import math

import pytest

from contexts.editing.domain.geo_0701_selecao_e_mascara import SelectionCrsTransformError
from workers.pipeline.geo_0901_transformacao_mercator import WebMercatorTransform

pytestmark = [pytest.mark.unit, pytest.mark.geo]


@pytest.mark.parametrize(
    ("lon", "lat", "expected"),
    [
        (0, 0, (0, 0)),
        (180, 0, (20037508.342789244, 0)),
        (0, 85.0511287798066, (0, 20037508.342789244)),
        (0, -85.0511287798066, (0, -20037508.342789244)),
        (-45, 45, (-5009377.085697311, 5621521.486192066)),
    ],
)
def test_epsg_3857_known_points(lon: float, lat: float, expected: tuple[float, float]) -> None:
    assert WebMercatorTransform().to_patch_crs(lon, lat) == pytest.approx(expected, abs=1e-8, rel=0)


@pytest.mark.parametrize(
    ("lon", "lat"),
    [
        (0, math.nextafter(85.0511287798066, math.inf)),
        (0, math.nextafter(-85.0511287798066, -math.inf)),
        (math.nan, 0),
        (0, math.nan),
        (math.inf, 0),
        (0, -math.inf),
        (1e308, 0),
    ],
)
def test_rejects_invalid_coordinates(lon: float, lat: float) -> None:
    with pytest.raises(SelectionCrsTransformError):
        WebMercatorTransform().to_patch_crs(lon, lat)
