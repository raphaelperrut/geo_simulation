"""Private lifetime and exclusive file creation for temporary mask exports."""

import os
import shutil
import stat
import tempfile
from collections.abc import Iterator
from contextlib import contextmanager
from io import BufferedRandom
from pathlib import Path
from types import TracebackType
from typing import Self

from contexts.editing.domain.geo_0704_export_errors import ExportWriteError


class MaskExportSession:
    """Own all temporary files until the context exits, including on exceptions."""

    def __init__(self) -> None:
        self._active = False
        self._directory: Path | None = None
        self._identity: tuple[int, int] | None = None

    def __enter__(self) -> Self:
        if self._active:
            raise ExportWriteError("mask export session is already active")
        self._active = True
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self._active = False
        try:
            if self._directory is not None:
                self._check_directory()
                shutil.rmtree(self._directory)
        except (OSError, ExportWriteError):
            raise ExportWriteError("temporary mask directory could not be removed") from None
        finally:
            self._directory = None
            self._identity = None

    def _check_directory(self) -> None:
        if self._directory is None:
            raise ExportWriteError("temporary mask directory is missing")
        info = self._directory.lstat()
        if not stat.S_ISDIR(info.st_mode) or (info.st_dev, info.st_ino) != self._identity:
            raise ExportWriteError("temporary mask directory was replaced")

    @contextmanager
    def _new_file(self, suffix: str) -> Iterator[tuple[Path, BufferedRandom]]:
        if not self._active:
            raise ExportWriteError("mask export requires an active session")
        if self._directory is None:
            self._directory = Path(tempfile.mkdtemp(prefix="editing-mask-"))
            info = self._directory.lstat()
            self._identity = (info.st_dev, info.st_ino)
            self._directory.chmod(0o700)
        self._check_directory()
        fd, name = tempfile.mkstemp(dir=self._directory, suffix=suffix)
        path = Path(name)
        try:
            with open(fd, "w+b") as stream:
                os.fchmod(stream.fileno(), 0o600)
                yield path, stream
                self._check_directory()
                written = os.fstat(stream.fileno())
                reopened = path.lstat()
                if not stat.S_ISREG(reopened.st_mode) or (
                    reopened.st_dev,
                    reopened.st_ino,
                ) != (written.st_dev, written.st_ino):
                    raise ExportWriteError("temporary mask file was replaced")
        except BaseException:
            self._check_directory()
            path.unlink(missing_ok=True)
            raise
