"""Typed image refusals with the stable upload codes of CLAUDE_V3.md 4.12; libtool/api/errors.py adds the statuses."""

from enum import StrEnum


class ImageErrorCode(StrEnum):
    UNSUPPORTED_TYPE = "IMAGE_UNSUPPORTED_TYPE"
    UNREADABLE = "IMAGE_UNREADABLE"
    TOO_MANY_PIXELS = "IMAGE_TOO_MANY_PIXELS"
    DECODE_TIMEOUT = "IMAGE_DECODE_TIMEOUT"
    DECODER_STUCK = "IMAGE_DECODER_STUCK"  # not the photo's fault: so many hang that no further one is begun


class ImageError(Exception):
    """A refused image: a stable code and a safe English detail that never quotes the file's content (D-23)."""

    def __init__(self, code: ImageErrorCode, detail: str) -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}")


class ImageInvariantError(Exception):
    """A normalized image broke a limit the pipeline guarantees (4.4): a bug, so INTERNAL (4.12), not an ImageError."""
