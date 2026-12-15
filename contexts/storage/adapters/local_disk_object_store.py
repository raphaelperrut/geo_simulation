"""GEO-0903: local-disk adapter for ``ObjectStorePort`` (MinIO/S3 stays with GEO-1603).

Observable behaviour mirrors ``S3ObjectStore`` (limits, magic-byte sniffing, quarantine,
server-side sha256, idempotency, compare-and-set promotion, never overwrite). Differences:

* Signed reads are available only with an explicitly configured runtime key.
* ``encryption_profile`` is ``"none-local-disk"``: confidentiality relies on 0700/0600 modes.
* The storage URI uses the ``artifact://`` scheme (accepted by ``Artifact.storage_uri``).

Layout under ``root``: ``<tenant_id>/staging|objects/<token>`` plus ``<token>.meta`` sidecar
(unreachable through the key policy). Directories are 0700, files 0600. Every path component is
opened relative to a directory descriptor with ``O_NOFOLLOW``, so a symlink anywhere below the
root is refused and no key can escape the tenant directory. Writes go to a temporary file,
``fsync`` and ``os.link`` (which never overwrites); the temporary is always removed.
"""

import contextlib
import hmac
import json
import os
import re
import stat
from collections.abc import Callable
from pathlib import Path
from time import time
from urllib.parse import urlencode
from uuid import UUID

from contexts.storage.adapters.s3_adapter import (
    METADATA_KEYS,
    SSE_BY_CLASSIFICATION,
    StorageLimits,
    _check_zip,
    metadata_hash,
    sha256_hex,
    sniff_media_type,
)
from contexts.storage.application.geo_0901_leitura_de_objeto import ObjectTooLargeError
from contexts.storage.application.ports import (
    IntegrityError,
    ObjectConflictError,
    ObjectNotFoundError,
    ObjectStoreError,
    QuarantineRejectedError,
    StagedObject,
    StoredObjectInfo,
)
from contexts.storage.domain.object_key_policy import (
    InvalidObjectKeyError,
    build_uri,
    new_object_key,
    parse_uri,
    promoted_key,
    sanitize_metadata,
    validate_object_key,
)

LOCAL_SCHEME = "artifact"
LOCAL_ENCRYPTION_PROFILE = "none-local-disk"
_META_SUFFIX = ".meta"
_DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_DIR_MODE = 0o700
_FILE_MODE = 0o600


def _open_dir(parent_fd: int, name: str, *, create: bool) -> int:
    """Open a child directory by descriptor, refusing symlinks; optionally create it 0700."""
    try:
        try:
            return os.open(name, _DIR_FLAGS, dir_fd=parent_fd)
        except FileNotFoundError:
            if not create:
                raise
            with contextlib.suppress(FileExistsError):
                os.mkdir(name, _DIR_MODE, dir_fd=parent_fd)
            fd = os.open(name, _DIR_FLAGS, dir_fd=parent_fd)
            os.fchmod(fd, _DIR_MODE)
            return fd
    except FileNotFoundError:
        raise
    except OSError as exc:  # ELOOP/ENOTDIR: symlink or foreign file in the way
        raise ObjectStoreError("unsafe storage path refused") from exc


def _write_new(dir_fd: int, name: str, payload: bytes) -> None:
    """Write temp + fsync + link; never overwrites ``name``; temp removed even on error."""
    tmp = f".tmp-{name}"
    fd = os.open(
        tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, _FILE_MODE, dir_fd=dir_fd
    )
    try:
        try:
            view = memoryview(payload)
            while view:
                view = view[os.write(fd, view) :]
            os.fchmod(fd, _FILE_MODE)
            os.fsync(fd)
        finally:
            os.close(fd)
        os.link(tmp, name, src_dir_fd=dir_fd, dst_dir_fd=dir_fd, follow_symlinks=False)
    finally:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(tmp, dir_fd=dir_fd)


def _read(dir_fd: int, name: str) -> bytes:
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=dir_fd)
    except FileNotFoundError:
        raise
    except OSError as exc:
        raise ObjectStoreError("unsafe storage path refused") from exc
    try:
        chunks: list[bytes] = []
        while chunk := os.read(fd, 1 << 20):
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _unlink(dir_fd: int, name: str) -> None:
    with contextlib.suppress(FileNotFoundError):
        os.unlink(name, dir_fd=dir_fd)


class LocalDiskObjectStore:
    def __init__(
        self,
        root: str | Path,
        limits: StorageLimits,
        *,
        bucket: str = "local-artifacts",
        malware_scanner: Callable[[bytes], bool] | None = None,
        signing_key: bytes | None = None,
        reserve: Callable[[str], None] | None = None,
    ) -> None:
        self._root = Path(root)
        self._limits = limits
        self._bucket = bucket
        self._scanner = malware_scanner
        self._signing_key = signing_key
        self._reserve = reserve
        self._idempotent: dict[tuple[UUID, str], StagedObject] = {}
        # Fail fast on an invalid bucket label (same rule the URIs are built with).
        build_uri(LOCAL_SCHEME, bucket, f"00000000-0000-7000-8000-000000000000/objects/{'0' * 32}")

    # -- descriptors -------------------------------------------------------------------------
    def _zone_fd(self, tenant_id: UUID, zone: str, *, create: bool) -> int:
        """Descriptor of ``<root>/<tenant>/<zone>``; every hop is O_NOFOLLOW."""
        try:
            if create:
                self._root.mkdir(parents=True, exist_ok=True, mode=_DIR_MODE)
            root_fd = os.open(self._root, _DIR_FLAGS)
        except FileNotFoundError:
            raise
        except OSError as exc:
            raise ObjectStoreError("unsafe storage root refused") from exc
        try:
            tenant_fd = _open_dir(root_fd, str(tenant_id), create=create)
            try:
                return _open_dir(tenant_fd, zone, create=create)
            finally:
                os.close(tenant_fd)
        finally:
            os.close(root_fd)

    def _classify(self, classification: str) -> None:
        if classification not in SSE_BY_CLASSIFICATION:
            raise ObjectStoreError("invalid classification")

    # -- port --------------------------------------------------------------------------------
    def put_staged(
        self,
        tenant_id: UUID,
        data: bytes,
        *,
        declared_media_type: str,
        classification: str,
        metadata: dict[str, str],
        client_sha256: str | None = None,
        idempotency_key: str | None = None,
    ) -> StagedObject:
        digest = sha256_hex(data)  # server-side; the client checksum is only compared
        cached = self._idempotent.get((tenant_id, idempotency_key)) if idempotency_key else None
        if cached is not None:
            if cached.sha256 != digest:
                raise IntegrityError("idempotency key reused with a different payload")
            return cached
        if client_sha256 is not None and client_sha256 != digest:
            raise IntegrityError("client checksum does not match content")
        sniffed = sniff_media_type(data, declared_media_type)
        if sniffed is None or sniffed != declared_media_type:
            raise QuarantineRejectedError("content does not match declared media type")
        if sniffed not in self._limits.allowed_media_types:
            raise QuarantineRejectedError("media type not allowed")
        limit = self._limits.max_bytes_by_tenant.get(
            tenant_id,
            self._limits.max_bytes_by_media_type.get(sniffed, self._limits.default_max_bytes),
        )
        if len(data) > limit:
            raise QuarantineRejectedError("size limit exceeded")
        if sniffed == "application/zip":
            _check_zip(data, self._limits)
        if self._scanner is not None and not self._scanner(data):
            raise QuarantineRejectedError("malware scan rejected content")
        self._classify(classification)
        clean = sanitize_metadata(metadata, METADATA_KEYS)
        key = new_object_key(tenant_id, "staging")
        if self._reserve is not None:
            self._reserve(build_uri(LOCAL_SCHEME, self._bucket, key))
        token = key.rsplit("/", 1)[1]
        sidecar = json.dumps(
            {
                "sha256": digest,
                "media_type": sniffed,
                "classification": classification,
                "metadata": clean,
            },
            sort_keys=True,
        ).encode()
        try:
            zone_fd = self._zone_fd(tenant_id, "staging", create=True)
        except OSError as exc:
            raise ObjectStoreError("object store failure") from exc
        try:
            try:
                _write_new(zone_fd, token, data)
                try:
                    _write_new(zone_fd, token + _META_SUFFIX, sidecar)
                except BaseException:
                    _unlink(zone_fd, token)
                    raise
            except FileExistsError as exc:
                raise ObjectConflictError("object already exists") from exc
            except ObjectStoreError:
                raise
            except OSError as exc:
                raise ObjectStoreError("object store failure") from exc
        finally:
            os.close(zone_fd)
        staged = StagedObject(
            tenant_id, key, digest, len(data), sniffed, metadata_hash(clean), classification
        )
        if idempotency_key is not None:
            if len(self._idempotent) >= self._limits.max_idempotency_entries:
                self._idempotent.pop(next(iter(self._idempotent)))
            self._idempotent[(tenant_id, idempotency_key)] = staged
        return staged

    def promote(self, staged: StagedObject, *, expected_sha256: str) -> str:
        validate_object_key(staged.key, staged.tenant_id)
        if staged.sha256 != expected_sha256:
            raise IntegrityError("expected hash differs from staged hash")
        final = promoted_key(staged.key, staged.tenant_id)
        uri = build_uri(LOCAL_SCHEME, self._bucket, final)
        if self._reserve is not None:
            self._reserve(uri)
        src_name = staged.key.rsplit("/", 1)[1]
        dst_token = final.rsplit("/", 1)[1]
        try:
            src_fd = self._zone_fd(staged.tenant_id, "staging", create=False)
        except FileNotFoundError as exc:
            raise ObjectNotFoundError("object not found") from exc
        except OSError as exc:
            raise ObjectStoreError("object store failure") from exc
        dst_fd = -1
        linked: list[str] = []
        try:
            try:
                data = _read(src_fd, src_name)
                sidecar = _read(src_fd, src_name + _META_SUFFIX)
                if sha256_hex(data) != expected_sha256:
                    raise IntegrityError("stored hash differs from expected hash")
                if json.loads(sidecar).get("sha256") != expected_sha256:
                    raise IntegrityError("stored hash differs from expected hash")
                dst_fd = self._zone_fd(staged.tenant_id, "objects", create=True)
                # Compare-and-set: os.link fails if the target exists, never overwriting.
                for name, payload in ((dst_token, data), (dst_token + _META_SUFFIX, sidecar)):
                    _write_new(dst_fd, name, payload)
                    linked.append(name)
                _unlink(src_fd, src_name)
                _unlink(src_fd, src_name + _META_SUFFIX)
            except BaseException:
                if dst_fd >= 0:
                    for name in linked:
                        _unlink(dst_fd, name)
                raise
        except FileNotFoundError as exc:
            raise ObjectNotFoundError("object not found") from exc
        except FileExistsError as exc:
            raise ObjectConflictError("object already exists") from exc
        except ObjectStoreError:
            raise
        except ValueError as exc:
            raise ObjectStoreError("corrupt object metadata") from exc
        except OSError as exc:
            raise ObjectStoreError("object store failure") from exc
        finally:
            os.close(src_fd)
            if dst_fd >= 0:
                os.close(dst_fd)
        return uri

    def _locate(self, tenant_id: UUID, storage_uri: str) -> tuple[str, str]:
        """Return (zone, token); no observable difference between missing and foreign."""
        try:
            scheme, bucket, key = parse_uri(storage_uri, tenant_id)
        except InvalidObjectKeyError as exc:
            raise ObjectNotFoundError("object not found") from exc
        if scheme != LOCAL_SCHEME or bucket != self._bucket:
            raise ObjectNotFoundError("object not found")
        _, zone, token = key.split("/")
        return zone, token

    def get_signed_url(self, tenant_id: UUID, storage_uri: str, ttl_seconds: int) -> str:
        zone, object_id = self._locate(tenant_id, storage_uri)
        if zone != "objects" or ttl_seconds <= 0:
            raise ObjectNotFoundError("object not found")
        expires = int(time()) + ttl_seconds
        signature = self._sign(tenant_id, storage_uri, expires)
        signed_value = f"{object_id}.{expires}.{signature}"
        query = urlencode({"token": signed_value})
        return f"/api/v1/overlay-tile-content?{query}"

    def _sign(self, tenant_id: UUID, storage_uri: str, expires: int) -> str:
        if not self._signing_key:
            raise ObjectStoreError("signed URLs are not supported without a runtime key")
        message = f"tile-v1\n{tenant_id}\n{storage_uri}\n{expires}".encode()
        return hmac.digest(self._signing_key, message, "sha256").hex()

    def resolve_signed_uri(self, tenant_id: UUID, token: str) -> str:
        match = re.fullmatch(r"([0-9a-f]{32})\.([1-9][0-9]{0,11})\.([0-9a-f]{64})", token)
        if match is None or not self._signing_key:
            raise ObjectNotFoundError("object not found")
        object_id, expiry, signature = match.groups()
        expires = int(expiry)
        uri = build_uri(LOCAL_SCHEME, self._bucket, f"{tenant_id}/objects/{object_id}")
        expected = self._sign(tenant_id, uri, expires)
        if not hmac.compare_digest(expected, signature) or expires <= time():
            raise ObjectNotFoundError("object not found")
        return uri

    def head(self, tenant_id: UUID, storage_uri: str) -> StoredObjectInfo:
        zone, token = self._locate(tenant_id, storage_uri)
        try:
            zone_fd = self._zone_fd(tenant_id, zone, create=False)
        except FileNotFoundError as exc:
            raise ObjectNotFoundError("object not found") from exc
        except OSError as exc:
            raise ObjectStoreError("object store failure") from exc
        try:
            try:
                sidecar = json.loads(_read(zone_fd, token + _META_SUFFIX))
                fd = os.open(token, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=zone_fd)
                try:
                    size = os.fstat(fd).st_size
                finally:
                    os.close(fd)
            except FileNotFoundError as exc:
                raise ObjectNotFoundError("object not found") from exc
            except ObjectStoreError:
                raise
            except ValueError as exc:
                raise ObjectStoreError("corrupt object metadata") from exc
            except OSError as exc:
                raise ObjectStoreError("object store failure") from exc
        finally:
            os.close(zone_fd)
        return StoredObjectInfo(
            key=f"{tenant_id}/{zone}/{token}",
            sha256=str(sidecar.get("sha256", "")),
            size_bytes=size,
            media_type=str(sidecar.get("media_type", "")),
            metadata_hash=metadata_hash(dict(sidecar.get("metadata", {}))),
            encryption_profile=LOCAL_ENCRYPTION_PROFILE,
        )

    def read_object(self, tenant_id: UUID, storage_uri: str, max_bytes: int) -> bytes:
        """``ObjectReadPort``: bounded read inside the tenant directory, verified against sha256.

        Every hop is ``O_NOFOLLOW``; the size is taken from the open descriptor and at most
        ``max_bytes + 1`` bytes are read. Bytes are returned only after the hash matches.
        """
        if max_bytes < 0:
            raise ObjectStoreError("invalid read limit")
        zone, token = self._locate(tenant_id, storage_uri)
        if zone != "objects":
            raise ObjectNotFoundError("object not found")
        try:
            zone_fd = self._zone_fd(tenant_id, zone, create=False)
        except FileNotFoundError as exc:
            raise ObjectNotFoundError("object not found") from exc
        except OSError as exc:
            raise ObjectStoreError("object store failure") from exc
        try:
            try:
                sidecar = json.loads(_read(zone_fd, token + _META_SUFFIX))
                expected = str(sidecar.get("sha256", "")) if isinstance(sidecar, dict) else ""
                fd = os.open(token, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=zone_fd)
                try:
                    status = os.fstat(fd)
                    if not stat.S_ISREG(status.st_mode):
                        raise ObjectStoreError("unsafe storage path refused")
                    if status.st_size > max_bytes:
                        raise ObjectTooLargeError("object exceeds the read limit")
                    chunks: list[bytes] = []
                    remaining = max_bytes + 1
                    while remaining > 0 and (chunk := os.read(fd, min(1 << 20, remaining))):
                        chunks.append(chunk)
                        remaining -= len(chunk)
                finally:
                    os.close(fd)
            except FileNotFoundError as exc:
                raise ObjectNotFoundError("object not found") from exc
            except ObjectStoreError:
                raise
            except ValueError as exc:
                raise ObjectStoreError("corrupt object metadata") from exc
            except OSError as exc:
                raise ObjectStoreError("object store failure") from exc
        finally:
            os.close(zone_fd)
        data = b"".join(chunks)
        if len(data) > max_bytes:
            raise ObjectTooLargeError("object exceeds the read limit")
        if len(data) != status.st_size:
            raise IntegrityError("stored size differs from the object")
        if not expected or sha256_hex(data) != expected:
            raise IntegrityError("stored hash differs from the sidecar")
        return data

    def delete(self, tenant_id: UUID, storage_uri: str) -> None:
        """Like S3 delete: removes the addressed object (idempotent when already absent)."""
        zone, token = self._locate(tenant_id, storage_uri)
        try:
            zone_fd = self._zone_fd(tenant_id, zone, create=False)
        except FileNotFoundError:
            return
        except OSError as exc:
            raise ObjectStoreError("object store failure") from exc
        try:
            for name in (token, token + _META_SUFFIX):
                _unlink(zone_fd, name)
                _unlink(zone_fd, f".tmp-{name}")
        except OSError as exc:
            raise ObjectStoreError("object store failure") from exc
        finally:
            os.close(zone_fd)
