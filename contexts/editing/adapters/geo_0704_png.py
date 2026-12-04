"""Encode an 8-bit grayscale mask PNG using the standard library."""

import hashlib
import struct
import zlib
from typing import BinaryIO

from contexts.editing.adapters.geo_0704_temp_session import MaskExportSession
from contexts.editing.application.geo_0704_export_de_mascara import ExportedMask
from contexts.editing.domain.geo_0701_selecao_e_mascara import Mask
from contexts.editing.domain.geo_0704_export_errors import ExportWriteError

_SIGNATURE = b"\x89PNG\r\n\x1a\n"
_GRAYSCALE = bytes.maketrans(b"\x00\x01", b"\x00\xff")


def _chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(
        ">I", zlib.crc32(kind + payload)
    )


def _write_png(stream: BinaryIO, mask: Mask, header: bytes) -> None:
    stream.write(header)
    compressor = zlib.compressobj()
    for start in range(0, len(mask.data), mask.width):
        row = mask.data[start : start + mask.width].translate(_GRAYSCALE)
        compressed = compressor.compress(b"\x00" + row)
        if compressed:
            stream.write(_chunk(b"IDAT", compressed))
    stream.write(_chunk(b"IDAT", compressor.flush()))
    stream.write(_chunk(b"IEND", b""))


class StdlibMaskPngWriter:
    def __init__(self, session: MaskExportSession) -> None:
        self._session = session

    def write_png(self, mask: Mask) -> ExportedMask:
        ihdr = struct.pack(">IIBBBBB", mask.width, mask.height, 8, 0, 0, 0, 0)
        header = _SIGNATURE + _chunk(b"IHDR", ihdr)
        with self._session._new_file(".png") as (path, stream):
            _write_png(stream, mask, header)
            size = stream.tell()
            stream.seek(0)
            if stream.read(len(header)) != header:
                raise ExportWriteError("mask PNG readback did not match its header")
            stream.seek(0)
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        return ExportedMask(path, "png", mask.width, mask.height, size, digest)
