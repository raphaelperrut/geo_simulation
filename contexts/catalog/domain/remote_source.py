"""Catalog-owned immutable Remote Source values; the shared schema owns validation.

Construct only after validating the record against the shared remote-source schema and
authorizing the caller. These value objects never fetch URLs: the Remote Source Gateway
is the only egress and is not implemented here. ``ProviderPolicy`` is referenced by ID.
"""

from dataclasses import dataclass
from urllib.parse import urlsplit
from uuid import UUID

from contexts.catalog.domain.data_source import DataSource
from contexts.catalog.domain.provider_policy import (
    LicenseAttestation,
    ProviderPolicy,
    _require_text,
    _require_uuid7,
)

__all__ = [
    "ARTIFACT_TYPE",
    "MAXIMUM_REDIRECTS",
    "MEDIA_TYPE",
    "SCHEMES",
    "SOURCE_TYPES",
    "DataSource",
    "LicenseAttestation",
    "NetworkControls",
    "ProviderPolicy",
    "RemoteSource",
    "SourceDescriptor",
]

SOURCE_TYPES = frozenset({"WMS", "WMTS", "XYZ", "COG_HTTP"})
SCHEMES = frozenset({"http", "https"})
MAXIMUM_REDIRECTS = 5
MAXIMUM_TIMEOUT_SECONDS = 120
ARTIFACT_TYPE = "REMOTE_SOURCE"
MEDIA_TYPE = "application/vnd.geosaas.remote-source+json"


def _require_int(value: object, field: str, minimum: int, maximum: int | None = None) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{field} must be an integer >= {minimum}")
    if maximum is not None and value > maximum:
        raise ValueError(f"{field} must be <= {maximum}")


@dataclass(frozen=True)
class NetworkControls:
    """SSRF controls the gateway must enforce; the four guards are never disabled."""

    block_private_ip: bool
    block_loopback: bool
    dns_rebinding_protection: bool
    revalidate_redirects: bool
    sanitize_headers: bool
    maximum_redirects: int
    timeout_seconds: int
    maximum_response_bytes: int
    allowed_schemes: frozenset[str]
    egress_proxy_required: bool = True

    def __post_init__(self) -> None:
        for name in (
            "block_private_ip",
            "block_loopback",
            "dns_rebinding_protection",
            "revalidate_redirects",
            "sanitize_headers",
        ):
            if getattr(self, name) is not True:
                raise ValueError(f"{name} must be true")
        _require_int(self.maximum_redirects, "maximum_redirects", 0, MAXIMUM_REDIRECTS)
        _require_int(self.timeout_seconds, "timeout_seconds", 1, MAXIMUM_TIMEOUT_SECONDS)
        _require_int(self.maximum_response_bytes, "maximum_response_bytes", 1)
        if not self.allowed_schemes or not self.allowed_schemes <= SCHEMES:
            raise ValueError("allowed_schemes must be a non-empty subset of http/https")
        if not isinstance(self.egress_proxy_required, bool):
            raise ValueError("egress_proxy_required must be boolean")


@dataclass(frozen=True)
class SourceDescriptor:
    """Type and location of a remote source; the URL is parsed, never requested."""

    url: str
    source_type: str

    def __post_init__(self) -> None:
        _require_text(self, "url")
        if urlsplit(self.url).scheme not in SCHEMES or not urlsplit(self.url).netloc:
            raise ValueError("url must be absolute http(s)")
        if self.source_type not in SOURCE_TYPES:
            raise ValueError("unsupported source_type")


@dataclass(frozen=True)
class RemoteSource:
    """Governed remote source bound to a Provider Policy snapshot by ID."""

    artifact_id: UUID
    remote_source_id: str
    tenant_id: str
    organization_id: str
    descriptor: SourceDescriptor
    provider_policy_id: str
    policy_snapshot_id: str
    network_controls: NetworkControls
    project_id: str | None = None

    def __post_init__(self) -> None:
        _require_uuid7(self.artifact_id, "artifact_id")
        _require_text(
            self,
            "remote_source_id",
            "tenant_id",
            "organization_id",
            "provider_policy_id",
            "policy_snapshot_id",
        )
        if self.project_id is not None and not self.project_id.strip():
            raise ValueError("project_id must not be blank")
        if urlsplit(self.descriptor.url).scheme not in self.network_controls.allowed_schemes:
            raise ValueError("url scheme not allowed by network_controls")

    def require_scope(self, tenant_id: str | None) -> None:
        """Scope equality is necessary; callers must separately authorize the principal."""
        if tenant_id != self.tenant_id:
            raise ValueError("cross-scope Remote Source binding")
