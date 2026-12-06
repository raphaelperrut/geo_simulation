"""Decode cached PNG/JPEG tiles to RGB in memory. Alpha is discarded."""

import warnings

import numpy as np
from rasterio.enums import ColorInterp  # type: ignore[import-untyped]
from rasterio.errors import NotGeoreferencedWarning  # type: ignore[import-untyped]
from rasterio.io import MemoryFile  # type: ignore[import-untyped]

from contexts.raster.application.geo_0601_criar_tileaddress_e_tilepyramid import TILE_SIZE
from contexts.raster.domain.geospatial_reference import InvalidTileError


class RasterioTileDecoder:
    def decode(self, content: bytes) -> bytes:
        if content.startswith(b"\x89PNG\r\n\x1a\n"):
            driver = "PNG"
        elif content.startswith(b"\xff\xd8\xff"):
            driver = "JPEG"
        else:
            raise InvalidTileError("cached tile is neither PNG nor JPEG")

        try:
            with MemoryFile(content) as memory, warnings.catch_warnings():
                # XYZ georeferencing comes from the tile address.
                warnings.simplefilter("ignore", NotGeoreferencedWarning)
                with memory.open(driver=driver) as tile:
                    if (
                        tile.driver != driver
                        or (tile.width, tile.height) != (TILE_SIZE, TILE_SIZE)
                        or tile.count not in (1, 2, 3, 4)
                        or any(dtype != "uint8" for dtype in tile.dtypes)
                    ):
                        raise InvalidTileError("cached tile has invalid dimensions or sample type")
                    if tile.colorinterp[0] == ColorInterp.palette:
                        palette = np.zeros((256, 3), dtype=np.uint8)
                        for index, rgba in tile.colormap(1).items():
                            palette[index] = rgba[:3]
                        return palette[np.asarray(tile.read(1))].tobytes()
                    if tile.count <= 2:
                        return np.repeat(tile.read(1)[..., None], 3, axis=2).tobytes()
                    return np.asarray(tile.read((1, 2, 3))).transpose(1, 2, 0).tobytes()
        except InvalidTileError:
            raise
        except Exception:
            raise InvalidTileError("cached tile could not be decoded") from None
