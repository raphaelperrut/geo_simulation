"""DTOs HTTP para cadastro, listagem e leitura da política de fontes do Catalog."""

from pathlib import PurePosixPath
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import UUID7, AfterValidator, AwareDatetime, BaseModel, ConfigDict, Field

from contexts.catalog.domain.data_source import (
    Affine,
    Bounds,
    GeoSpec,
    NoData,
    NoDataMode,
    SourceKind,
    require_id,
)
from contexts.catalog.domain.remote_source import SCHEMES


def _identifier(value: str) -> str:
    return require_id("identifier", value)


def _remote_url(value: str) -> str:
    try:
        url = urlsplit(value)
        _ = url.port  # Valida a porta explícita, quando fornecida.
    except ValueError:
        raise ValueError("URL da fonte inválida") from None
    if (
        url.scheme not in SCHEMES
        or not url.hostname
        or "@" in url.netloc
        or "\\" in value
        or any(char.isspace() or ord(char) < 32 or ord(char) == 127 for char in value)
    ):
        raise ValueError("URL da fonte inválida")
    # Preserva a URL original, inclusive os parâmetros de template XYZ.
    return value


def _local_path(value: str) -> str:
    if (
        not value.strip()
        or value != value.strip()
        or ":" in value.split("/", 1)[0]
        or "\\" in value
        or "\0" in value
        or ".." in PurePosixPath(value).parts
    ):
        raise ValueError("Caminho do mosaico inválido")
    return value


Identifier = Annotated[str, AfterValidator(_identifier)]
GeoNumber = Annotated[float, Field(strict=True, allow_inf_nan=False)]


class NoDataPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    mode: NoDataMode
    value: GeoNumber | None = None


class _DataSourceCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_id: Identifier
    provider_policy_id: Identifier
    epsg: Literal[4326, 3857]
    transform: tuple[GeoNumber, GeoNumber, GeoNumber, GeoNumber, GeoNumber, GeoNumber]
    bounds: tuple[GeoNumber, GeoNumber, GeoNumber, GeoNumber]
    nodata: NoDataPayload

    def to_spec(self) -> GeoSpec:
        return GeoSpec(
            epsg=self.epsg,
            transform=Affine(*self.transform),
            bounds=Bounds(*self.bounds),
            nodata=NoData(self.nodata.mode, self.nodata.value),
        )


class RemoteSourceCreate(_DataSourceCreate):
    """Cadastro remoto com validação sintática. O gateway verifica a rede."""

    kind: Literal[SourceKind.WMS, SourceKind.WMTS, SourceKind.XYZ]
    url: Annotated[str, AfterValidator(_remote_url)]


class LocalMosaicCreate(_DataSourceCreate):
    """Cadastro local. A camada de cadastro verifica o caminho na raiz autorizada."""

    kind: Literal[SourceKind.LOCAL_MOSAIC]
    path: Annotated[str, AfterValidator(_local_path)]


class DataSourceResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    data_source_id: UUID7
    kind: SourceKind
    provider_id: str


class SourcePolicyCapabilities(BaseModel):
    model_config = ConfigDict(extra="forbid")

    can_view: bool
    can_cache_temporarily: bool
    can_persist_source_pixels: bool
    can_use_for_inference: bool
    can_create_derivative: bool
    can_export_composite: bool
    can_export_source_pixels: bool


class SourcePolicyResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider_policy_id: str
    provider_id: str
    policy_version: str
    effective_from: AwareDatetime
    effective_until: AwareDatetime | None
    capabilities: SourcePolicyCapabilities
    maximum_cache_ttl_seconds: int = Field(ge=0)
    required_attestation: bool
    default_decision: Literal["ALLOW", "DENY", "REQUIRE_ATTESTATION"]
