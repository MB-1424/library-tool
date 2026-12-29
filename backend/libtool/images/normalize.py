# _resize_to_max_edge and _encode_jpeg are ported from V2 core/image_processing.py (_resize_to_max_edge and
# _encode_base64_jpeg) at v2-final (4b243bb) in S-09 (R-25). Changed: _resize_to_max_edge has no default edge (the
# caller passes the setting, R-23) and makes the thumbnail, while _resize_for_claude makes the same never-enlarging
# LANCZOS call at the size of Claude's rule; _encode_jpeg returns JPEG bytes instead of base64 text, at the configured
# quality instead of 90, and refuses a non-RGB image instead of converting it (the decoder already flattened alpha on
# white); Image.LANCZOS is written Image.Resampling.LANCZOS, the name Pillow 13's type hints declare. The rest of
# this module is new.
"""The per-slot pipeline (CLAUDE_V3.md 4.4; S-09): decode, crop each side to the page where sure, size by Claude's rule,
encode JPEG, make the thumbnail.

`normalize_image` is pure and synchronous like the decoder; `Normalizer` runs it off the event loop (R-32), one photo at
a time and each within the decode timeout (S-20). Every limit the pipeline promises is checked explicitly on its output;
a breach is a bug (ImageInvariantError), never the photo's fault.
"""

import asyncio
import io
import logging
import threading
import time
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from enum import StrEnum

from PIL import Image

from libtool.images.crop import CropDecision, decide_crop
from libtool.images.decode import DecodedImage, decode_image
from libtool.images.errors import ImageError, ImageErrorCode, ImageInvariantError
from libtool.images.sizing import count_image_tokens, fits, resized_size
from libtool.settings import ImageSettings, SlotTarget

logger = logging.getLogger(__name__)

# Claude's per-image limit, 10 MB once base64-encoded (Claude's vision documentation, read 2026-10-31: [DOC r13]),
# counted here as 10,000,000 bytes, the stricter way to count a megabyte.
CLAUDE_MAX_BASE64_BYTES = 10_000_000
# Segments a metadata-free JPEG may hold before its image data: quantization and Huffman tables, the frame header
# (baseline or progressive) and a restart interval, plus APP0 as the JFIF header. Anything else (APP1 EXIF or XMP, APP2
# ICC, APP13 IPTC, COM) can carry metadata.
_PLAIN_SEGMENTS = frozenset({0xDB, 0xC4, 0xC0, 0xC2, 0xDD})
_START_OF_SCAN = 0xDA
# How many photos may hang, each with its thread and its memory, before no further one is begun.
_MOST_HANGING = 2


class ImageRole(StrEnum):
    """The roles of §2; each slot has its own size target (D-33)."""

    TITLE_PAGE = "title_page"
    COVER = "cover"
    ABSTRACT_PAGE = "abstract_page"


@dataclass(frozen=True, slots=True)
class EncodedImage:
    jpeg: bytes
    width: int
    height: int


@dataclass(frozen=True, slots=True)
class NormalizedImage:
    """One upload made ready for Claude: the image part of §8's fingerprint (MF-10)."""

    role: ImageRole
    crop: CropDecision  # the box cut from the upright photo and each side's outcome, or why the photo stayed whole
    image: EncodedImage  # what Claude reads, within the slot's target, so Claude never resizes it
    visual_tokens: int
    thumbnail: EncodedImage
    source_format: str
    source_width: int
    source_height: int
    source_bytes: int
    source_sha256: str
    decode_ms: float
    total_ms: float


def normalize_image(data: bytes, role: ImageRole, settings: ImageSettings) -> NormalizedImage:
    """Make the JPEG Claude reads and its thumbnail from one upload, or raise the decoder's ImageError."""
    started = time.perf_counter()
    decoded = decode_image(data, settings.max_pixels)
    return normalize_decoded(decoded, role, settings, decode_ms=(time.perf_counter() - started) * 1000)


class Normalizer:
    """Photos for Claude, one at a time: a second one at the same time takes about 500 MB more (`[DOC r78]`).

    Each has a thread of its own, which the program's end does not wait for, and `decode_timeout_s` from the moment that
    thread takes it, however long it waited for its turn (I-92). A thread cannot be stopped: a photo that passes its
    time gives its turn away, its thread runs on, and its result is dropped. One Normalizer serves one event loop.
    """

    def __init__(self, settings: ImageSettings) -> None:
        self._settings = settings
        self._turn = asyncio.Lock()  # whoever has waited longest is next
        self._hanging = 0

    async def normalize(self, data: bytes, role: ImageRole) -> NormalizedImage:
        """`normalize_image` when its turn comes, or its ImageError; IMAGE_DECODE_TIMEOUT, or IMAGE_DECODER_STUCK."""
        await self._turn.acquire()
        # A task of its own: when whoever asked goes away, the thread works on, and the turn is taken until it ends.
        photo = asyncio.create_task(self._in_its_turn(data, role))
        photo.add_done_callback(self._end_turn)
        return await asyncio.shield(photo)

    async def _in_its_turn(self, data: bytes, role: ImageRole) -> NormalizedImage:
        if self._hanging >= _MOST_HANGING:
            raise ImageError(ImageErrorCode.DECODER_STUCK, f"{self._hanging} photos hang; restart the program")
        loop = asyncio.get_running_loop()
        taken = asyncio.Event()
        ended: asyncio.Future[NormalizedImage] = loop.create_future()

        def work() -> None:
            _tell(loop, taken.set)
            try:
                result = normalize_image(data, role, self._settings)
            except BaseException as error:
                _tell(loop, ended.set_exception, error)
            else:
                _tell(loop, ended.set_result, result)

        threading.Thread(target=work, name="photo", daemon=True).start()
        await taken.wait()
        await asyncio.wait([ended], timeout=self._settings.decode_timeout_s)
        if ended.done():
            return ended.result()
        self._hanging += 1
        ended.add_done_callback(self._ended_after_all)
        extra = {"role": role.value, "source_bytes": len(data), "timeout_s": self._settings.decode_timeout_s}
        logger.warning("image normalization passed its timeout; its thread runs on", extra=extra)
        detail = f"not normalized within {self._settings.decode_timeout_s:g} s"
        raise ImageError(ImageErrorCode.DECODE_TIMEOUT, detail)

    # Both look at the error, or asyncio would log it as one that nobody asked for.
    def _end_turn(self, photo: asyncio.Task[NormalizedImage]) -> None:
        self._turn.release()
        if not photo.cancelled():
            photo.exception()

    def _ended_after_all(self, ended: asyncio.Future[NormalizedImage]) -> None:
        self._hanging -= 1
        ended.exception()


def _tell[*Ts](loop: asyncio.AbstractEventLoop, action: Callable[[*Ts], object], *arguments: *Ts) -> None:
    with suppress(RuntimeError):  # the loop has ended, and nobody waits for the photo any more
        loop.call_soon_threadsafe(action, *arguments)


async def normalize_image_async(data: bytes, role: ImageRole, settings: ImageSettings) -> NormalizedImage:
    """One photo on its own, for whoever has no others at the same time, as the evaluation."""
    return await Normalizer(settings).normalize(data, role)


def normalize_decoded(
    decoded: DecodedImage, role: ImageRole, settings: ImageSettings, *, decode_ms: float
) -> NormalizedImage:
    """Crop, size, encode and check a decoded upload; `decode_ms` is the decoding time, for the timings."""
    started = time.perf_counter()
    crop = decide_crop(decoded.image, settings.crop)
    source = decoded.image if crop.box is None else decoded.image.crop(crop.box)
    target = slot_target(settings, role)
    sized = _resize_for_claude(source, target)
    small = _resize_to_max_edge(sized, settings.thumbnail_long_edge_px)
    image = EncodedImage(_encode_jpeg(sized, settings.jpeg_quality), sized.width, sized.height)
    thumbnail = EncodedImage(_encode_jpeg(small, settings.jpeg_quality), small.width, small.height)
    _check(image, thumbnail, target, settings.thumbnail_long_edge_px, source.size)
    return NormalizedImage(
        role=role,
        crop=crop,
        image=image,
        visual_tokens=count_image_tokens(image.width, image.height),
        thumbnail=thumbnail,
        source_format=decoded.source_format,
        source_width=decoded.source_width,
        source_height=decoded.source_height,
        source_bytes=decoded.source_bytes,
        source_sha256=decoded.source_sha256,
        decode_ms=decode_ms,
        total_ms=decode_ms + (time.perf_counter() - started) * 1000,
    )


def metadata_segments(jpeg: bytes) -> list[str]:
    """The segments before the image data that can carry metadata (APP1, APP2, COM ...); empty for a clean JPEG."""
    if jpeg[:2] != b"\xff\xd8":
        raise ImageInvariantError("the encoder's output does not start as a JPEG")
    found: list[str] = []
    offset = 2
    while offset + 4 <= len(jpeg) and jpeg[offset] == 0xFF:
        marker = jpeg[offset + 1]
        if marker == _START_OF_SCAN:
            return found
        end = offset + 2 + int.from_bytes(jpeg[offset + 2 : offset + 4], "big")
        jfif = marker == 0xE0 and jpeg[offset + 4 : end].startswith(b"JFIF\x00")
        if not jfif and marker not in _PLAIN_SEGMENTS:
            found.append(f"APP{marker - 0xE0}" if 0xE0 <= marker <= 0xEF else "COM" if marker == 0xFE else hex(marker))
        offset = end
    raise ImageInvariantError("the encoder's output has no scan header")


def slot_target(settings: ImageSettings, role: ImageRole) -> SlotTarget:
    """The size target of the role's slot (D-33): each slot has its own setting."""
    targets = {
        ImageRole.TITLE_PAGE: settings.title_page,
        ImageRole.COVER: settings.cover,
        ImageRole.ABSTRACT_PAGE: settings.abstract_page,
    }
    return targets[role]


def _resize_for_claude(img: Image.Image, target: SlotTarget) -> Image.Image:
    """Shrink the image to the size Claude's rule gives for the slot's target; an image that fits stays untouched."""
    new_size = resized_size(img.width, img.height, target.max_edge_px, target.max_visual_tokens)
    if new_size == img.size:
        return img
    # LANCZOS gives the best downscaling quality for text legibility.
    return img.resize(new_size, Image.Resampling.LANCZOS)


def _resize_to_max_edge(img: Image.Image, max_edge_px: int) -> Image.Image:
    """Shrink the image so its longest edge is at most max_edge_px.

    Only downscales — small images are returned untouched so we never upscale
    and invent detail.
    """
    width, height = img.size
    longest_edge = max(width, height)
    if longest_edge <= max_edge_px:
        return img

    scale = max_edge_px / longest_edge
    new_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    # LANCZOS gives the best downscaling quality for text legibility.
    return img.resize(new_size, Image.Resampling.LANCZOS)


def _encode_jpeg(img: Image.Image, quality: int) -> bytes:
    """Encode an RGB image to JPEG bytes; the image carries no info, so the file carries no metadata."""
    if img.mode != "RGB":
        raise ImageInvariantError(f"a {img.mode} image reached the JPEG encoder; the decoder returns RGB")
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG", quality=quality)
    return buffer.getvalue()


def _check(
    image: EncodedImage, thumbnail: EncodedImage, target: SlotTarget, thumbnail_edge: int, source: tuple[int, int]
) -> None:
    """The limits the pipeline promises (the spec's item 5), checked on its output, never with assert."""
    problems = []
    if not fits(image.width, image.height, target.max_edge_px, target.max_visual_tokens):
        problems.append(f"{image.width}x{image.height} is outside the slot's target, so Claude would resize it")
    if image.width > source[0] or image.height > source[1]:
        problems.append(f"the image grew from {source[0]}x{source[1]} to {image.width}x{image.height}")
    if max(thumbnail.width, thumbnail.height) > thumbnail_edge:
        problems.append(f"the thumbnail is {thumbnail.width}x{thumbnail.height}, above {thumbnail_edge} px")
    base64_bytes = 4 * ((len(image.jpeg) + 2) // 3)
    if base64_bytes > CLAUDE_MAX_BASE64_BYTES:
        problems.append(f"the JPEG is {base64_bytes:,} bytes in base64, above {CLAUDE_MAX_BASE64_BYTES:,}")
    for name, jpeg in (("image", image.jpeg), ("thumbnail", thumbnail.jpeg)):
        segments = metadata_segments(jpeg)
        if segments:
            problems.append(f"the {name} carries metadata segments {', '.join(segments)}")
    if problems:
        raise ImageInvariantError("; ".join(problems))
