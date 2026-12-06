"""Local filesystem implementation of the GEO-0701 AOI tile cache."""

import errno
import hashlib
import json
import os
import re
import shutil
import stat
import tempfile
import threading
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager, suppress
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import BinaryIO

from contexts.raster.application.geo_0701_cache_aoi import Clock, TileCacheStore
from contexts.raster.domain.geo_0701_cache_aoi import (
    CacheEntry,
    InvalidAoiError,
    validate_cache_tenant,
)
from contexts.raster.domain.geospatial_reference import InvalidTileError

_CACHE_DIR = "aoi-cache"
_DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
_SHARD = re.compile(r"[0-9a-f]{2}")
_DIGEST = re.compile(r"[0-9a-f]{64}")
_EPOCH = datetime(1970, 1, 1, tzinfo=UTC)


def _digest(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def _tenant(key: str) -> str:
    tenant, separator, _ = key.partition("/")
    if not separator:
        raise InvalidAoiError("cache key must start with a tenant and a slash")
    validate_cache_tenant(tenant)
    return tenant


@contextmanager
def _directory(parent: int, name: str, *, create: bool = False) -> Iterator[int]:
    if create:
        with suppress(FileExistsError):
            os.mkdir(name, mode=0o700, dir_fd=parent)
    try:
        fd = os.open(name, _DIR_FLAGS, dir_fd=parent)
    except OSError as exc:
        if exc.errno in (errno.ELOOP, errno.ENOTDIR):
            raise NotADirectoryError(f"cache requires a real directory: {name}") from exc
        raise
    try:
        yield fd
    finally:
        os.close(fd)


@contextmanager
def _open_entry(folder: int, name: str) -> Iterator[BinaryIO | None]:
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
    except FileNotFoundError:
        yield None
        return
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise OSError(f"cache entry must be a regular file: {name}")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            yield stream
    finally:
        os.close(fd)


def _read_entry(stream: BinaryIO, tenant: str, name: str) -> tuple[CacheEntry, bytes] | None:
    try:
        header = json.loads(stream.readline())
        if not isinstance(header, list) or len(header) != 3:
            return None
        key, created, digest = header
        if not isinstance(key, str) or not isinstance(created, str):
            return None
        if _tenant(key) != tenant or _digest(key) != name:
            return None
        created_at = datetime.fromisoformat(created)
        if created_at.utcoffset() is None:
            return None
    except (ValueError, InvalidAoiError):
        return None
    content = stream.read()
    if hashlib.sha256(content).hexdigest() != digest:
        return None
    used_ns = os.fstat(stream.fileno()).st_mtime_ns
    last_used_at = _EPOCH + timedelta(microseconds=used_ns // 1_000)
    return CacheEntry(key, created_at, last_used_at), content


def _set_last_used(fd: int, when: datetime) -> None:
    if when.utcoffset() is None:
        raise ValueError("cache timestamps must be timezone-aware")
    elapsed = when - _EPOCH
    micros = (elapsed.days * 86_400 + elapsed.seconds) * 1_000_000 + elapsed.microseconds
    os.utime(fd, ns=(os.fstat(fd).st_atime_ns, micros * 1_000))


def _publish(folder: int, name: str, key: str, content: bytes, now: datetime) -> bool:
    # mkstemp needs a pathname. The Linux descriptor path anchors it in the opened shard.
    fd, path = tempfile.mkstemp(prefix=".tile-", dir=f"/proc/self/fd/{folder}")
    temporary = os.path.basename(path)
    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), 0o600)
            header = json.dumps([key, now.isoformat(), hashlib.sha256(content).hexdigest()])
            stream.write(header.encode() + b"\n")
            stream.write(content)
            stream.flush()
            _set_last_used(stream.fileno(), now)
            os.fsync(stream.fileno())
        try:
            os.link(temporary, name, src_dir_fd=folder, dst_dir_fd=folder, follow_symlinks=False)
        except FileExistsError:
            return False
        return True
    finally:
        os.unlink(temporary, dir_fd=folder)


def _entry_names(cache: int) -> Iterator[tuple[int, str]]:
    for first in _shards(cache):
        with _directory(cache, first) as upper:
            for second in _shards(upper):
                with _directory(upper, second) as folder:
                    for name in sorted(os.listdir(folder)):
                        if _DIGEST.fullmatch(name) and name.startswith(first + second):
                            yield folder, name


def _shards(parent: int) -> list[str]:
    with os.scandir(parent) as entries:
        return sorted(
            entry.name
            for entry in entries
            if _SHARD.fullmatch(entry.name) and entry.is_dir(follow_symlinks=False)
        )


class DiskTileCacheStore(TileCacheStore):
    """Immutable tiles with creation time in the header and last use in file mtime."""

    # Coordinate validation and removal across store instances in this process.
    _lock = threading.Lock()

    def __init__(self, root: str | os.PathLike[str], clock: Clock) -> None:
        if not os.fspath(root):
            raise ValueError("GEO_MOSAIC_ROOT must be an existing directory")
        self._root = Path(root).absolute()
        if ".." in self._root.parts:
            raise ValueError("GEO_MOSAIC_ROOT must not contain parent traversal")
        self._clock = clock
        try:
            with self._root_directory():
                pass
        except OSError as exc:
            raise ValueError(
                "GEO_MOSAIC_ROOT must be an existing directory without symlinks"
            ) from exc

    @contextmanager
    def _root_directory(self) -> Iterator[int]:
        with ExitStack() as stack:
            root = os.open("/", _DIR_FLAGS)
            stack.callback(os.close, root)
            for part in self._root.parts[1:]:
                root = stack.enter_context(_directory(root, part))
            yield root

    @contextmanager
    def _shard(self, tenant: str, name: str, *, create: bool = False) -> Iterator[int | None]:
        with self._root_directory() as root, ExitStack() as stack:
            try:
                owner = stack.enter_context(_directory(root, tenant, create=create))
                cache = stack.enter_context(_directory(owner, _CACHE_DIR, create=create))
                upper = stack.enter_context(_directory(cache, name[:2], create=create))
                folder = stack.enter_context(_directory(upper, name[2:4], create=create))
            except FileNotFoundError:
                if create:
                    raise
                yield None
                return
            yield folder

    def put_tile(self, key: str, content: bytes) -> None:
        tenant, name = _tenant(key), _digest(key)
        with self._lock, self._shard(tenant, name, create=True) as folder:
            assert folder is not None
            now = self._clock.now()
            while not _publish(folder, name, key, content, now):
                with _open_entry(folder, name) as stream:
                    if stream is None:
                        continue
                    entry = _read_entry(stream, tenant, name)
                if entry is None:
                    os.unlink(name, dir_fd=folder)
                    continue
                if entry[1] != content:
                    raise FileExistsError("immutable cache entry already exists")
                return

    def get_tile(self, key: str, *, require_integrity: bool = False) -> bytes | None:
        """Strict reads distinguish a damaged entry from an absent or expired one."""
        tenant, name = _tenant(key), _digest(key)
        with self._lock, self._shard(tenant, name) as folder:
            if folder is None:
                return None
            with _open_entry(folder, name) as stream:
                if stream is None:
                    return None
                entry = _read_entry(stream, tenant, name)
                if entry is None and require_integrity:
                    raise InvalidTileError("cached tile failed integrity validation")
                if entry is not None and not entry[0].is_expired(self._clock.now()):
                    return entry[1]
                os.unlink(name, dir_fd=folder)
        return None

    def touch(self, key: str, *, at: datetime | None = None) -> None:
        tenant, name = _tenant(key), _digest(key)
        with self._lock, self._shard(tenant, name) as folder:
            if folder is None:
                return
            with _open_entry(folder, name) as stream:
                if stream is None:
                    return
                entry = _read_entry(stream, tenant, name)
                if entry is None:
                    os.unlink(name, dir_fd=folder)
                    return
                now = self._clock.now() if at is None else at
                metadata, _ = entry
                if metadata.last_used_at < now and not metadata.is_expired(now):
                    _set_last_used(stream.fileno(), now)

    def list_expired(self, now: datetime) -> tuple[str, ...]:
        expired: list[str] = []
        with self._lock, self._root_directory() as root:
            for tenant in sorted(os.listdir(root)):
                try:
                    validate_cache_tenant(tenant)
                except InvalidAoiError:
                    continue
                mode = os.stat(tenant, dir_fd=root, follow_symlinks=False).st_mode
                if not stat.S_ISDIR(mode):
                    continue
                with _directory(root, tenant) as owner, ExitStack() as stack:
                    try:
                        cache = stack.enter_context(_directory(owner, _CACHE_DIR))
                    except FileNotFoundError:
                        continue
                    for folder, name in _entry_names(cache):
                        with _open_entry(folder, name) as stream:
                            if stream is None:
                                continue
                            entry = _read_entry(stream, tenant, name)
                            if entry is None:
                                os.unlink(name, dir_fd=folder)
                            elif entry[0].is_expired(now):
                                expired.append(entry[0].key)
        return tuple(expired)

    def delete(self, key: str) -> None:
        tenant, name = _tenant(key), _digest(key)
        with self._lock, self._shard(tenant, name) as folder:
            if folder is None:
                return
            with _open_entry(folder, name) as stream:
                if stream is not None:
                    os.unlink(name, dir_fd=folder)

    def delete_tenant(self, tenant: str) -> int:
        validate_cache_tenant(tenant)
        with self._lock, self._root_directory() as root, ExitStack() as stack:
            try:
                owner = stack.enter_context(_directory(root, tenant))
                cache = stack.enter_context(_directory(owner, _CACHE_DIR))
            except FileNotFoundError:
                return 0
            count = sum(
                stat.S_ISREG(os.stat(name, dir_fd=folder, follow_symlinks=False).st_mode)
                for folder, name in _entry_names(cache)
            )
            shutil.rmtree(_CACHE_DIR, dir_fd=owner)
            return count
