"""Sniffing by content (S-09 AC-2): the first bytes decide, never a name or MIME type; everything else is refused.

The samples are synthetic and made here (R-10); a HEIC sample comes from pillow-heif's own encoder.
"""

import hashlib
import io
from collections.abc import Callable

import pillow_heif
import pytest
from PIL import Image

from libtool.images.errors import ImageError, ImageErrorCode
from libtool.images.sniff import SourceFormat, sniff_format


def _encode(fmt: str, **params: object) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (32, 24), (255, 0, 0)).save(buffer, fmt, **params)
    return buffer.getvalue()


def _heic() -> bytes:
    buffer = io.BytesIO()
    pillow_heif.from_pillow(Image.new("RGB", (32, 24), (255, 0, 0))).save(buffer, quality=50)
    return buffer.getvalue()


def _ftyp(major: bytes, *compatible: bytes, size: int | None = None) -> bytes:
    """A leading ISO-BMFF ftyp box (major brand, minor version 0, compatible brands), then filler bytes."""
    body = major + bytes(4) + b"".join(compatible)
    return (size or 8 + len(body)).to_bytes(4, "big") + b"ftyp" + body + bytes(64)


ACCEPTED: dict[str, tuple[Callable[[], bytes], SourceFormat]] = {
    "JPEG": (lambda: _encode("JPEG"), SourceFormat.JPEG),
    "MPO": (lambda: _encode("MPO", save_all=True, append_images=[Image.new("RGB", (32, 24))]), SourceFormat.JPEG),
    "PNG": (lambda: _encode("PNG"), SourceFormat.PNG),
    "WEBP": (lambda: _encode("WEBP"), SourceFormat.WEBP),
    "HEIC": (_heic, SourceFormat.HEIF),
    "mif1 major, heic compatible": (lambda: _ftyp(b"mif1", b"mif1", b"heic"), SourceFormat.HEIF),
    "heix major": (lambda: _ftyp(b"heix", b"mif1"), SourceFormat.HEIF),
}

REFUSED: dict[str, Callable[[], bytes]] = {
    "GIF": lambda: _encode("GIF"),
    "animated GIF": lambda: _encode("GIF", save_all=True, append_images=[Image.new("RGB", (32, 24))]),
    "TIFF": lambda: _encode("TIFF"),
    "BMP": lambda: _encode("BMP"),
    "AVIF": lambda: _ftyp(b"avif", b"avif", b"mif1", b"miaf"),
    "AVIF under a mif1 major brand": lambda: _ftyp(b"mif1", b"mif1", b"avif", b"miaf"),
    "AVIF major brand naming heic": lambda: _ftyp(b"avif", b"heic"),
    "MP4": lambda: _ftyp(b"isom", b"isom", b"heic"),
    "ftyp larger than the file": lambda: _ftyp(b"heic", b"mif1", size=4096),
    "random bytes": lambda: hashlib.shake_256(b"S-09 random bytes").digest(4096),
    "empty": lambda: b"",
}


@pytest.mark.parametrize("name", list(ACCEPTED))
def test_accepted_by_content(name: str) -> None:
    make, expected = ACCEPTED[name]
    assert sniff_format(make()) is expected


@pytest.mark.parametrize("name", list(REFUSED))
def test_everything_else_is_unsupported(name: str) -> None:
    with pytest.raises(ImageError) as caught:
        sniff_format(REFUSED[name]())
    assert caught.value.code is ImageErrorCode.UNSUPPORTED_TYPE
