# _correct_orientation is ported from V2 core/image_processing.py at v2-final (4b243bb) in S-09 (R-25). Changed: it
# turns the image in place, which saves a full-size copy, and returns nothing; its docstring and its call are V2's. The
# rest of this module is new: V2 opened any format Pillow knew, without limits, and dropped alpha unflattened.
"""Decode an upload by content into an upright, 8-bit RGB image without metadata (CLAUDE_V3.md 4.4; S-09).

Pure and synchronous: bytes in, a Pillow image out, or an ImageError; the caller runs it off the event loop (R-32).
The header's pixel count is checked before any pixel data is decoded; Pillow's and libheif's own limits stay on.
"""

import hashlib
import io
import struct
from dataclasses import dataclass

import pillow_heif
from PIL import Image, ImageFile, ImageOps

from libtool.images.errors import ImageError, ImageErrorCode
from libtool.images.sniff import SourceFormat, sniff_format

# Only the primary image is decoded: HEIF's embedded thumbnails, depth and auxiliary images stay unused (S-09).
pillow_heif.register_heif_opener(thumbnails=False, depth_images=False, aux_images=False)

# The one Pillow format each sniffed format may open as; Pillow's JPEG opener also opens MPO.
_PILLOW_FORMAT = {
    SourceFormat.JPEG: "JPEG",
    SourceFormat.PNG: "PNG",
    SourceFormat.WEBP: "WEBP",
    SourceFormat.HEIF: "HEIF",
}
# What Pillow's plugins and pillow-heif raise on malformed data. Only library calls run inside these handlers, so a
# bug of ours still surfaces as itself.
_DECODER_ERRORS = (
    OSError,
    SyntaxError,
    ValueError,
    EOFError,
    RuntimeError,
    IndexError,
    KeyError,
    TypeError,
    ZeroDivisionError,
    struct.error,
)
_SIXTEEN_BIT_GREY = frozenset({"I;16", "I;16B", "I;16L", "I;16N", "I"})
_ALPHA_MODES = frozenset({"RGBA", "LA", "PA", "RGBa", "La"})
_WHITE = (255, 255, 255, 255)


@dataclass(frozen=True, slots=True)
class DecodedImage:
    """An upright RGB image without metadata, and the source facts kept once the original is deleted (4.4)."""

    image: Image.Image
    source_format: str  # Pillow's name: JPEG, MPO, PNG, WEBP or HEIF
    source_width: int  # as decoded, before the EXIF orientation is applied
    source_height: int
    source_bytes: int
    source_sha256: str


def decode_image(data: bytes, max_pixels: int) -> DecodedImage:
    """Decode one upload, or raise ImageError: an unsupported type, too many pixels, or unreadable data."""
    source_format = sniff_format(data)
    with _open(data, source_format) as opened:
        width, height = opened.size
        frames: int = getattr(opened, "n_frames", 1)
        # An MPO's first frame is the picture itself; other multi-frame files are animations or collections (Q5).
        if frames > 1 and opened.format != "MPO":
            raise ImageError(ImageErrorCode.UNSUPPORTED_TYPE, f"{frames} frames; only a single image is accepted")
        if width * height > max_pixels:
            raise ImageError(
                ImageErrorCode.TOO_MANY_PIXELS, f"{width}x{height} is {width * height:,} pixels, above {max_pixels:,}"
            )
        _load_upright(opened)
        image = _to_rgb(opened)
        pillow_format = opened.format or source_format.value
    # convert() copied the source's info; clearing it drops EXIF, GPS, XMP, the ICC profile and any comment (a colour
    # profile is dropped, never applied: Q5).
    image.info.clear()
    return DecodedImage(image, pillow_format, width, height, len(data), hashlib.sha256(data).hexdigest())


def _open(data: bytes, source_format: SourceFormat) -> ImageFile.ImageFile:
    """Open lazily (headers only) as the sniffed format alone, mapping refusals to typed errors."""
    try:
        return Image.open(io.BytesIO(data), formats=[_PILLOW_FORMAT[source_format]])
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as error:
        # Pillow's own limit: twice its MAX_IMAGE_PIXELS, or the limit itself wherever warnings are errors.
        raise ImageError(ImageErrorCode.TOO_MANY_PIXELS, "above Pillow's own pixel limit") from error
    except _DECODER_ERRORS as error:
        raise ImageError(ImageErrorCode.UNREADABLE, f"not a readable {source_format.value} file") from error


def _load_upright(opened: ImageFile.ImageFile) -> None:
    """Decode the pixel data, then apply the EXIF orientation once.

    While decoding, pillow-heif applies a HEIF's own rotation and mirroring (irot, imir) and resets its EXIF tag to 1,
    so a HEIF is never turned twice.
    """
    try:
        opened.load()
        _correct_orientation(opened)
    except _DECODER_ERRORS as error:
        raise ImageError(ImageErrorCode.UNREADABLE, "the image data could not be decoded") from error


def _correct_orientation(img: ImageFile.ImageFile) -> None:
    """Rotate the image upright using its EXIF orientation tag.

    Phone cameras commonly store the photo sideways with an orientation flag
    rather than rotating the pixels. exif_transpose applies that flag and is a
    no-op for images without EXIF, so it is always safe to call.
    """
    ImageOps.exif_transpose(img, in_place=True)


def _to_rgb(image: Image.Image) -> Image.Image:
    """A new 8-bit RGB image, any transparency flattened on white (4.4)."""
    if image.mode in _SIXTEEN_BIT_GREY:
        # convert("RGB") would clip every value above 255 to white; keep the high byte, as Pillow does for 16-bit colour
        # PNGs. A 16-bit transparent key colour cannot follow the scaling (it would match other pixels), so it goes.
        image = image.convert("I").point(lambda value: value * (1 / 256)).convert("L")
        image.info.pop("transparency", None)
    if image.mode in _ALPHA_MODES or "transparency" in image.info:
        rgba = image.convert("RGBA")
        return Image.alpha_composite(Image.new("RGBA", rgba.size, _WHITE), rgba).convert("RGB")
    return image.convert("RGB")
