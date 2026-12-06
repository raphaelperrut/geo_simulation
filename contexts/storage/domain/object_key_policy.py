"""FOUND-0025: single source of truth for opaque, tenant-scoped object keys and storage URIs.

Keys are server-generated and never derived from client input. Layout:
``<tenant_id>/<zone>/<128-bit random hex>`` where zone is ``staging`` or ``objects``.
"""

import re
import secrets
from collections.abc import Mapping
from uuid import UUID

ZONES = frozenset({"staging", "objects"})
URI_SCHEMES = frozenset({"s3", "minio", "artifact"})  # "artifact": local-disk adapter (GEO-0903)
_KEY = re.compile(
    r"^(?P<tenant>[0-9a-f]{8}-[0-9a-f]{4}-7[0-9a-f]{3}-[0-9a-f]{4}-[0-9a-f]{12})"
    r"/(?P<zone>staging|objects)/(?P<token>[0-9a-f]{32})$"
)
_BUCKET = re.compile(r"^[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]$")
_META_KEY = re.compile(r"^[a-z][a-z0-9_-]{0,63}$")
_META_VALUE = re.compile(r"^[A-Za-z0-9 ._:/@+=-]{0,256}$")


class InvalidObjectKeyError(ValueError):
    """Raised when a key, URI or metadata violates the approved naming policy."""


def new_object_key(tenant_id: UUID, zone: str = "staging") -> str:
    """Return a fresh unpredictable key under the tenant prefix (random 128 bits)."""
    if tenant_id.version != 7:
        raise InvalidObjectKeyError("tenant_id must be a UUIDv7")
    if zone not in ZONES:
        raise InvalidObjectKeyError("invalid zone")
    return f"{tenant_id}/{zone}/{secrets.token_hex(16)}"


def validate_object_key(key: str, tenant_id: UUID) -> str:
    """Accept only keys of the approved alphabet/shape that belong to tenant_id."""
    match = _KEY.fullmatch(key)  # fullmatch: no traversal, '//' or foreign alphabet possible
    if match is None:
        raise InvalidObjectKeyError("object key outside the approved format")
    if match["tenant"] != str(tenant_id):
        raise InvalidObjectKeyError("object key belongs to another tenant")
    return key


def promoted_key(staging_key: str, tenant_id: UUID) -> str:
    """Final immutable key for a staged object; a new version always gets a distinct key."""
    validate_object_key(staging_key, tenant_id)
    if "/staging/" not in staging_key:
        raise InvalidObjectKeyError("only staging keys can be promoted")
    return new_object_key(tenant_id, "objects")


def build_uri(scheme: str, bucket: str, key: str) -> str:
    """Opaque storage_uri compatible with Artifact.storage_uri (^(s3|minio|artifact)://)."""
    if scheme not in URI_SCHEMES:
        raise InvalidObjectKeyError("invalid URI scheme")
    if not _BUCKET.fullmatch(bucket) or ".." in bucket:
        raise InvalidObjectKeyError("invalid bucket name")
    if _KEY.fullmatch(key) is None:
        raise InvalidObjectKeyError("object key outside the approved format")
    return f"{scheme}://{bucket}/{key}"


def parse_uri(uri: str, tenant_id: UUID) -> tuple[str, str, str]:
    """Return (scheme, bucket, key) after validating tenant ownership of the key."""
    scheme, sep, rest = uri.partition("://")
    bucket, _, key = rest.partition("/")
    if not sep or scheme not in URI_SCHEMES or not _BUCKET.fullmatch(bucket):
        raise InvalidObjectKeyError("invalid storage URI")
    return scheme, bucket, validate_object_key(key, tenant_id)


def sanitize_metadata(
    metadata: Mapping[str, str], allowed_keys: frozenset[str], max_items: int = 16
) -> dict[str, str]:
    """Whitelist keys and constrain values before they are written to the store."""
    if len(metadata) > max_items:
        raise InvalidObjectKeyError("too many metadata entries")
    clean: dict[str, str] = {}
    for name, value in metadata.items():
        if name not in allowed_keys or not _META_KEY.fullmatch(name):
            raise InvalidObjectKeyError(f"metadata key not allowed: {name}")
        if not _META_VALUE.fullmatch(value):
            raise InvalidObjectKeyError(f"metadata value not allowed for {name}")
        clean[name] = value
    return clean
