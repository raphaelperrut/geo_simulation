"""GEO-1605@1.10 Output image validator (Editing, application layer; pure).

Rejects a corrupt image, an HTML/JSON error body received as an image, an unexpected
dimension and an empty output. No network I/O, no state, no file written. Encoded outputs
are decoded only through the rasterio ``MemoryFile`` adapter (``RasterioOutputDecoder``),
injected as ``decoder``. The result is a stable code (``OK`` or a refusal code); the refused
content is never echoed, only its size and SHA-256 are exposed (``describe_output``).

Check order (literal, stable for logs and audit):
Raw raster (encoded=False); pixel bytes are arbitrary, so the exact size wins:
1. empty                               -> OUTPUT_EMPTY
2. size == w*h*bands                   -> OK (first byte '<'/'{'/'[' or value 32 is a pixel)
3. otherwise: whitespace only          -> OUTPUT_EMPTY, text/HTML/JSON -> OUTPUT_NOT_IMAGE,
   else                                -> OUTPUT_DIMENSION_MISMATCH
Encoded (encoded=True):
1. empty or whitespace only            -> OUTPUT_EMPTY
2. text/error body                     -> OUTPUT_NOT_IMAGE
3. PNG/JPEG/TIFF signature             -> OUTPUT_CORRUPT / OUTPUT_DIMENSION_MISMATCH,
   unknown signature                   -> OUTPUT_NOT_IMAGE
A single-value (all black/white) image is legitimate and is NOT refused.
"""

import hashlib
from typing import Protocol

OUTPUT_OK = "OK"
OUTPUT_EMPTY = "OUTPUT_EMPTY"
OUTPUT_NOT_IMAGE = "OUTPUT_NOT_IMAGE"
OUTPUT_CORRUPT = "OUTPUT_CORRUPT"
OUTPUT_DIMENSION_MISMATCH = "OUTPUT_DIMENSION_MISMATCH"
REFUSAL_CODES = (OUTPUT_EMPTY, OUTPUT_NOT_IMAGE, OUTPUT_CORRUPT, OUTPUT_DIMENSION_MISMATCH)

MAX_PIXEL_SAMPLES = 64 * 1024 * 1024  # width*height*bands ceiling (decompression bomb guard)
ENCODED_SIZE_MARGIN = 64 * 1024  # container overhead allowed above the raw size
TEXT_LEADING_LIMIT = 8  # BOM/whitespace skipped before the first meaningful byte
TEXT_SNIFF_BYTES = 512

_BOMS = (b"\xef\xbb\xbf", b"\xff\xfe", b"\xfe\xff")
_TEXT_STARTS = frozenset(b"<{[")
_PNG = b"\x89PNG\r\n\x1a\n"
_JPEG = b"\xff\xd8\xff"
_TIFF = (b"II*\x00", b"MM\x00*")
_PNG_IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"
_JPEG_EOI = b"\xff\xd9"


def describe_output(data: bytes) -> dict[str, object]:
    """Safe description for logs/errors: size and SHA-256 only, never content."""
    digest = hashlib.sha256()
    digest.update(memoryview(data))
    return {"size": len(data), "sha256": digest.hexdigest()}


def _looks_like_text(view: memoryview) -> bool:
    head = bytes(view[: TEXT_LEADING_LIMIT + 1 + TEXT_SNIFF_BYTES])
    skip = 0
    for bom in _BOMS:
        if head.startswith(bom):
            skip = len(bom)
            break
    while skip < min(len(head), TEXT_LEADING_LIMIT) and head[skip : skip + 1].isspace():
        skip += 1
    if skip < len(head) and head[skip] in _TEXT_STARTS:
        return True
    lowered = head[:TEXT_SNIFF_BYTES].lower()
    return b"<html" in lowered or b"<!doctype" in lowered


class OutputDecoder(Protocol):
    """Decoding port; the rasterio ``MemoryFile`` implementation lives in the adapter layer."""

    def header(self, data: bytes) -> tuple[int, int, int]: ...

    def decode_shape(self, data: bytes) -> tuple[int, int, int]: ...


def _decode_check(decoder: OutputDecoder, data: bytes, width: int, height: int, bands: int) -> str:
    try:
        w, h, count = decoder.header(data)
        if w <= 0 or h <= 0 or count <= 0 or w * h * count > MAX_PIXEL_SAMPLES:
            return OUTPUT_CORRUPT
        if (w, h, count) != (width, height, bands):
            return OUTPUT_DIMENSION_MISMATCH
        if decoder.decode_shape(data) != (bands, height, width):  # bounded: dims validated
            return OUTPUT_CORRUPT
    except Exception:  # noqa: BLE001 - decoder messages may leak paths; map to a code only
        return OUTPUT_CORRUPT
    return OUTPUT_OK


def validate_output_image(
    data: bytes,
    width: int,
    height: int,
    bands: int,
    *,
    encoded: bool,
    decoder: OutputDecoder | None = None,
) -> str:
    """Return ``OK`` or a stable refusal code. Pure: no I/O, no state, no content in results."""
    if (
        type(width) is not int
        or type(height) is not int
        or type(bands) is not int
        or width < 0
        or height < 0
        or bands < 0
    ):
        raise ValueError("width, height and bands must be non-negative integers")
    expected = width * height * bands
    if expected > MAX_PIXEL_SAMPLES:
        raise ValueError("expected dimensions exceed the supported maximum")
    view = memoryview(data)
    if len(view) == 0:
        return OUTPUT_EMPTY
    if not encoded and len(view) == expected:
        return OUTPUT_OK
    if bytes(view[:4096]).isspace() and bytes(view).isspace():
        return OUTPUT_EMPTY
    if _looks_like_text(view):
        return OUTPUT_NOT_IMAGE
    if not encoded:
        return OUTPUT_DIMENSION_MISMATCH
    head = bytes(view[:8])
    if not (head.startswith(_PNG) or head.startswith(_JPEG) or head[:4] in _TIFF):
        return OUTPUT_NOT_IMAGE
    if len(view) > expected + ENCODED_SIZE_MARGIN:
        return OUTPUT_CORRUPT
    # GDAL tolerates truncated PNG/JPEG streams (partial read + warning): require the terminator.
    if head.startswith(_PNG) and bytes(view[-12:]) != _PNG_IEND:
        return OUTPUT_CORRUPT
    if head.startswith(_JPEG) and bytes(view[-2:]) != _JPEG_EOI:
        return OUTPUT_CORRUPT
    if decoder is None:
        raise ValueError("an OutputDecoder is required for encoded outputs")
    return _decode_check(decoder, bytes(data), width, height, bands)
