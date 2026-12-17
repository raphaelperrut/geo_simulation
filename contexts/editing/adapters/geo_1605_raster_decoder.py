"""GEO-1605 rasterio ``MemoryFile`` decoder (adapter side of the output image validator).

Only rasterio types live here; the application validator sees plain tuples. Exception text from
rasterio is never propagated (it may leak paths/structure): callers get a bare ``ValueError``.
"""

from rasterio.io import MemoryFile  # type: ignore[import-untyped]


class RasterioOutputDecoder:
    """Implements the ``OutputDecoder`` port of the validator."""

    def header(self, data: bytes) -> tuple[int, int, int]:
        """Return ``(width, height, bands)`` from the header only (no pixel allocation)."""
        try:
            with MemoryFile(data) as memory, memory.open() as dataset:
                return int(dataset.width), int(dataset.height), int(dataset.count)
        except Exception:  # noqa: BLE001 - never propagate rasterio messages
            raise ValueError("undecodable") from None

    def decode_shape(self, data: bytes) -> tuple[int, int, int]:
        """Fully decode and return ``(bands, height, width)``; call only after the header check."""
        try:
            with MemoryFile(data) as memory, memory.open() as dataset:
                shape = dataset.read().shape
                return int(shape[0]), int(shape[1]), int(shape[2])
        except Exception:  # noqa: BLE001 - never propagate rasterio messages
            raise ValueError("undecodable") from None
