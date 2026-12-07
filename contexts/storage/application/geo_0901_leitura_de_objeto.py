"""GEO-0901 (lote 5e-2): bounded, integrity-checked read of a stored object.

``ObjectReadPort`` is a separate protocol from ``ObjectStorePort`` (which stays untouched):
only the local-disk adapter implements it. ``max_bytes`` is a hard ceiling: an object above it
is refused with ``ObjectTooLargeError`` without reading it whole.
"""

from typing import Protocol
from uuid import UUID

from contexts.storage.application.ports import IntegrityError


class ObjectTooLargeError(IntegrityError):
    """The stored object is larger than the caller's ``max_bytes`` (size divergence)."""


class ObjectReadPort(Protocol):
    def read_object(self, tenant_id: UUID, storage_uri: str, max_bytes: int) -> bytes:
        """Return the verified bytes of the object.

        Raises ``ObjectNotFoundError`` (absent, foreign or unreachable), ``ObjectTooLargeError``
        (above ``max_bytes``) and ``IntegrityError`` (sha256/size differ from the sidecar).
        """
        ...
