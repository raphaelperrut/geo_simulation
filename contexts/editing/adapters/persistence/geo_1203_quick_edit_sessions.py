"""Private Quick Edit snapshots on the shared local artifact volume."""

import hashlib
import json
import os
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from fcntl import LOCK_EX, flock
from pathlib import Path

from pydantic import BaseModel, ConfigDict

from contexts.editing.application.geo_1203_quick_edit import SessionEntry, session_key


class _Snapshot(BaseModel):
    model_config = ConfigDict(ser_json_bytes="base64", val_json_bytes="base64")

    entry: SessionEntry


class LocalQuickEditSessionStore:
    """Scope keys by tenant and owner; serialize CAS writes across API and worker processes."""

    def __init__(self, artifact_root: Path) -> None:
        self._directory = artifact_root / "quick-edit-sessions"

    @staticmethod
    def _name(key: tuple[str, str, str]) -> str:
        return hashlib.sha256(json.dumps(key).encode()).hexdigest() + ".json"

    @contextmanager
    def _open_directory(self, *, write: bool = False) -> Iterator[int]:
        if write:
            self._directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        fd = os.open(self._directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            if write:
                flock(fd, LOCK_EX)
            yield fd
        finally:
            os.close(fd)

    @staticmethod
    def _read(directory: int, name: str) -> SessionEntry | None:
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=directory)
        except FileNotFoundError:
            return None
        with os.fdopen(fd, "rb") as stream:
            return _Snapshot.model_validate_json(stream.read()).entry

    def get(self, tenant_id: str, principal_id: str, session_id: str) -> SessionEntry | None:
        try:
            with self._open_directory() as directory:
                return self._read(directory, self._name((tenant_id, principal_id, session_id)))
        except FileNotFoundError:
            return None

    def _write(self, name: str, previous: SessionEntry | None, updated: SessionEntry) -> bool:
        content = _Snapshot(entry=updated).model_dump_json()
        with self._open_directory(write=True) as directory:
            if self._read(directory, name) != previous:
                return False
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self._directory, delete=False
            ) as stream:
                temporary = Path(stream.name).name
                try:
                    stream.write(content)
                    stream.flush()
                    os.fsync(stream.fileno())
                    os.replace(temporary, name, src_dir_fd=directory, dst_dir_fd=directory)
                    os.fsync(directory)
                finally:
                    with suppress(FileNotFoundError):
                        os.unlink(temporary, dir_fd=directory)
        return True

    def create(self, entry: SessionEntry) -> None:
        if not self._write(self._name(session_key(entry)), None, entry):
            raise ValueError("session already exists")

    def replace(self, previous: SessionEntry, updated: SessionEntry) -> bool:
        key = session_key(previous)
        if key != session_key(updated):
            raise ValueError("cannot change session ownership")
        return self._write(self._name(key), previous, updated)
