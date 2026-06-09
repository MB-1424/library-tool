"""
core/image_processing.py — Stage 2 of the pipeline: image preprocessing.

Turns a raw phone photo into a clean, base64-encoded JPEG that is ready to send
to the vision model. Phone photos are often rotated, dim, and very large, so
this module:
  1. Fixes orientation from the EXIF tag (phones store rotation there).
  2. Caps the size so the longest edge is <= config.MAX_IMAGE_EDGE_PX, keeping
     model latency reasonable on the M1.
  3. Improves legibility with adaptive contrast (CLAHE) plus a gentle brightness
     and sharpness lift — this matters a lot for dark, low-contrast covers.
  4. Encodes the result to a base64 JPEG string.

Pillow handles loading, orientation, resizing and encoding. OpenCV is used where
it genuinely helps: CLAHE (Contrast Limited Adaptive Histogram Equalization)
brightens uneven lighting and makes text pop far better than a global contrast
stretch would.

All functions are PURE (no global state) so this logic stays decoupled from the
Streamlit UI and remains reusable if the app is later ported to PySide6.

STATUS: Implemented (build Step 3).
"""

from __future__ import annotations

import base64
import io
from typing import BinaryIO, Union

import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageOps

import config

# Register HEIC/HEIF support so iPhone photos (the common .heic format) and other
# HEIF files open through Pillow. This patches Pillow process-wide, so the app's
# thumbnail previews benefit too. Optional: if the plugin is unavailable, every
# other format (JPG/PNG/WEBP) still works — only HEIC opening is affected.
try:
    from pillow_heif import register_heif_opener

    register_heif_opener()
except Exception:  # pragma: no cover - the plugin is optional
    pass

# A processable input is either raw bytes or a file-like object (e.g. a
# Streamlit UploadedFile, which behaves like BytesIO).
ImageInput = Union[bytes, bytearray, BinaryIO]


class ImageProcessingError(Exception):
    """Raised when an uploaded image cannot be read or processed.

    Carries a clear message so the UI can show the operator what went wrong
    instead of a raw stack trace.
    """


def preprocess_image(image: ImageInput) -> str:
    """Run the full Stage 2 pipeline on one image and return a base64 JPEG.

    Args:
        image: Raw bytes, or a file-like object (e.g. Streamlit's UploadedFile).

    Returns:
        A base64-encoded JPEG string (no data-URL prefix) ready for the model.

    Raises:
        ImageProcessingError: If the input cannot be read or processed.
    """
    try:
        # Read the input into a PIL image.
        raw_bytes = _to_bytes(image)
        img = Image.open(io.BytesIO(raw_bytes))

        # Stage 2 steps, in order: orient -> resize -> enhance -> encode.
        # Orientation is fixed first (on the full image) so EXIF still applies;
        # resizing before enhancement keeps the CLAHE work cheap on the M1.
        img = _correct_orientation(img)
        img = _resize_to_max_edge(img)
        img = _enhance_legibility(img)
        return _encode_base64_jpeg(img)
    except ImageProcessingError:
        raise  # already a clear, intended error — let it through unchanged
    except Exception as exc:
        # Wrap any unexpected failure (corrupt file, decode error, ...) cleanly.
        raise ImageProcessingError(f"Could not process the uploaded image: {exc}") from exc


def _to_bytes(image: ImageInput) -> bytes:
    """Normalize the supported input types down to raw bytes."""
    if isinstance(image, (bytes, bytearray)):
        return bytes(image)
    # Streamlit UploadedFile / BytesIO expose getvalue(); generic streams have read().
    if hasattr(image, "getvalue"):
        return image.getvalue()
    if hasattr(image, "read"):
        return image.read()
    raise ImageProcessingError(
        "Unsupported image input: expected bytes or a file-like object."
    )


def _correct_orientation(img: Image.Image) -> Image.Image:
    """Rotate the image upright using its EXIF orientation tag.

    Phone cameras commonly store the photo sideways with an orientation flag
    rather than rotating the pixels. exif_transpose applies that flag and is a
    no-op for images without EXIF, so it is always safe to call.
    """
    return ImageOps.exif_transpose(img)


def _resize_to_max_edge(
    img: Image.Image, max_edge_px: int = config.MAX_IMAGE_EDGE_PX
) -> Image.Image:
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
    return img.resize(new_size, Image.LANCZOS)


def _enhance_legibility(img: Image.Image) -> Image.Image:
    """Improve contrast and brightness so text is easier for the model to read.

    Applies CLAHE to the lightness channel (adaptive, so it fixes uneven
    lighting without blowing out already-bright areas), then a gentle brightness
    and sharpness lift. Tuned conservatively to help dark covers without
    introducing noise.
    """
    # PIL (RGB) -> OpenCV array, then into LAB so we can enhance only lightness.
    rgb = np.array(img.convert("RGB"))
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    lightness, a_channel, b_channel = cv2.split(lab)

    # CLAHE: local contrast boost. clipLimit caps amplification (avoids noise);
    # the tile grid sets the locality of the equalization.
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    lightness = clahe.apply(lightness)

    # Recombine and convert back to a PIL RGB image.
    enhanced_lab = cv2.merge((lightness, a_channel, b_channel))
    enhanced_rgb = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2RGB)
    out = Image.fromarray(enhanced_rgb)

    # Gentle global finishing touches with Pillow.
    out = ImageEnhance.Brightness(out).enhance(1.05)
    out = ImageEnhance.Sharpness(out).enhance(1.3)
    return out


def _encode_base64_jpeg(img: Image.Image) -> str:
    """Encode a PIL image to a base64 JPEG string (no data-URL prefix)."""
    # JPEG has no alpha channel, so flatten to RGB before saving.
    rgb = img.convert("RGB")
    buffer = io.BytesIO()
    rgb.save(buffer, format="JPEG", quality=90)
    return base64.b64encode(buffer.getvalue()).decode("ascii")
