"""Identify an upload's format from its first bytes, never from its file name or MIME type (§2; K-34, K-143).

iPhone photos are HEIC files often named .jpg, as all 48 eval photos are; the name says nothing about the content.
"""

from enum import StrEnum

from libtool.images.errors import ImageError, ImageErrorCode


class SourceFormat(StrEnum):
    """The accepted formats (§2). JPEG covers MPO, which starts as a JPEG; HEIF means HEVC-coded HEIF (HEIC)."""

    JPEG = "JPEG"
    PNG = "PNG"
    WEBP = "WEBP"
    HEIF = "HEIF"


_JPEG_MAGIC = b"\xff\xd8\xff"
_PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
# ISO/IEC 23008-12 brands of HEVC images and sequences. AVIF's brands (avif, avis) are not among them.
_HEVC_BRANDS = frozenset({b"heic", b"heix", b"heim", b"heis", b"hevc", b"hevx", b"hevm", b"hevs"})
# Codec-neutral structure brands, which AVIF files use too: as a major brand they count only next to an HEVC brand.
# The two sets together are the major brands pillow-heif's plugin opens.
_STRUCTURE_BRANDS = frozenset({b"mif1", b"msf1"})
# A real ftyp box lists a handful of brands; a larger one is not read as HEIF.
_MAX_FTYP_BYTES = 4096


def sniff_format(data: bytes) -> SourceFormat:
    """The format the content shows, or IMAGE_UNSUPPORTED_TYPE (GIF, TIFF, BMP, AVIF and anything else)."""
    if data.startswith(_JPEG_MAGIC):
        return SourceFormat.JPEG
    if data.startswith(_PNG_MAGIC):
        return SourceFormat.PNG
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return SourceFormat.WEBP
    if _is_hevc_heif(data):
        return SourceFormat.HEIF
    raise ImageError(ImageErrorCode.UNSUPPORTED_TYPE, "not a JPEG, PNG, WEBP or HEIC file")


def _is_hevc_heif(data: bytes) -> bool:
    """An ISO-BMFF file whose leading ftyp box has an openable major brand and names an HEVC brand."""
    if data[4:8] != b"ftyp":
        return False
    size = int.from_bytes(data[:4], "big")
    if not 16 <= size <= min(len(data), _MAX_FTYP_BYTES):
        return False
    major = data[8:12]
    compatible = {data[offset : offset + 4] for offset in range(16, size - 3, 4)}
    return major in _HEVC_BRANDS | _STRUCTURE_BRANDS and bool(({major} | compatible) & _HEVC_BRANDS)
