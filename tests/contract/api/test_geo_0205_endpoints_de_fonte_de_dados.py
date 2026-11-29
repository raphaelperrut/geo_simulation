"""Contrato dos DTOs de cadastro de fontes do Catalog (GEO-0205)."""

import pytest
from pydantic import ValidationError

from apps.api.schemas.geo_0205_endpoints_de_fonte_de_dados import (
    LocalMosaicCreate,
    RemoteSourceCreate,
)

pytestmark = pytest.mark.contract_api

SOURCE_METADATA = {
    "provider_id": "example-provider",
    "provider_policy_id": "example-policy",
    "epsg": 3857,
    "transform": [1, 0, 0, 0, -1, 256],
    "bounds": [0, 0, 256, 256],
    "nodata": {"mode": "ALPHA"},
}

WMS_PAYLOAD = {**SOURCE_METADATA, "kind": "WMS", "url": "https://maps.example.com/wms"}
MOSAIC_PAYLOAD = {**SOURCE_METADATA, "kind": "LOCAL_MOSAIC", "path": "imagery/mosaic.tif"}


@pytest.mark.parametrize(
    ("kind", "url"),
    [
        ("WMS", "https://maps.example.com/wms?service=WMS"),
        ("WMTS", "http://tiles.example.com/wmts"),
        ("XYZ", "https://tiles.example.com/{z}/{x}/{y}.png"),
    ],
)
def test_remote_registration_preserves_kind_and_url(kind: str, url: str) -> None:
    source = RemoteSourceCreate.model_validate({**SOURCE_METADATA, "kind": kind, "url": url})

    assert source.kind == kind
    assert source.url == url


def test_local_mosaic_registration_accepts_relative_path() -> None:
    source = LocalMosaicCreate.model_validate(MOSAIC_PAYLOAD)

    assert source.kind == "LOCAL_MOSAIC"
    assert source.path == "imagery/mosaic.tif"


@pytest.mark.parametrize(
    ("schema", "payload", "wrong_kind"),
    [
        (RemoteSourceCreate, WMS_PAYLOAD, "LOCAL_MOSAIC"),
        (LocalMosaicCreate, MOSAIC_PAYLOAD, "WMS"),
    ],
)
def test_registration_rejects_kind_from_other_schema(
    schema: type[RemoteSourceCreate | LocalMosaicCreate],
    payload: dict[str, object],
    wrong_kind: str,
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        schema.model_validate({**payload, "kind": wrong_kind})

    assert [(error["loc"], error["type"]) for error in exc_info.value.errors()] == [
        (("kind",), "literal_error")
    ]


@pytest.mark.parametrize("kind", ["WMS", "WMTS", "XYZ"])
@pytest.mark.parametrize(
    "url",
    [
        "file:///imagery/mosaic.tif",
        "gopher://maps.example.com/wms",
        "https://user@maps.example.com/wms",
        "imagery/mosaic.tif",
    ],
)
def test_remote_registration_rejects_invalid_url(kind: str, url: str) -> None:
    with pytest.raises(ValidationError) as exc_info:
        RemoteSourceCreate.model_validate({**SOURCE_METADATA, "kind": kind, "url": url})

    assert [(error["loc"], error["type"]) for error in exc_info.value.errors()] == [
        (("url",), "value_error")
    ]


@pytest.mark.parametrize(
    ("schema", "kind", "wrong_location", "required_location"),
    [
        (RemoteSourceCreate, "WMS", "path", "url"),
        (LocalMosaicCreate, "LOCAL_MOSAIC", "url", "path"),
    ],
)
def test_registration_requires_location_field_for_kind(
    schema: type[RemoteSourceCreate | LocalMosaicCreate],
    kind: str,
    wrong_location: str,
    required_location: str,
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        schema.model_validate({**SOURCE_METADATA, "kind": kind, wrong_location: "unused"})

    assert {(error["loc"], error["type"]) for error in exc_info.value.errors()} == {
        ((required_location,), "missing"),
        ((wrong_location,), "extra_forbidden"),
    }


@pytest.mark.parametrize(
    ("schema", "payload"), [(RemoteSourceCreate, WMS_PAYLOAD), (LocalMosaicCreate, MOSAIC_PAYLOAD)]
)
@pytest.mark.parametrize(
    "field", ["tenant_id", "organization_id", "created_at", "owner", "license_text_hash"]
)
def test_registration_rejects_server_fields(
    schema: type[RemoteSourceCreate | LocalMosaicCreate], payload: dict[str, object], field: str
) -> None:
    with pytest.raises(ValidationError) as exc_info:
        schema.model_validate({**payload, field: "client-value"})

    assert [(error["loc"], error["type"]) for error in exc_info.value.errors()] == [
        ((field,), "extra_forbidden")
    ]
