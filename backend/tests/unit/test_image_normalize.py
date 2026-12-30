"""The per-slot pipeline (S-09 AC-4, and AC-5's place in it): Claude's size for each slot, never enlarging; an RGB JPEG
with no metadata within 10 MB in base64; a thumbnail of about 480 px; the same bytes for the same input; any breach of
these is a bug; the crop box, when there is one, is what gets sized.

The images are synthetic pages made here (R-10); the settings are the committed [images] table. The sizing tests turn
the crop off, since their full-frame pages of evenly spaced bars can be cropped to the printed block (test_image_crop).
"""

import dataclasses
import io
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from libtool.images import normalize
from libtool.images.crop import CropFallback, Side
from libtool.images.decode import DecodedImage, decode_image
from libtool.images.errors import ImageError, ImageErrorCode, ImageInvariantError
from libtool.images.normalize import ImageRole, metadata_segments, normalize_image
from libtool.images.sizing import fits, resized_size
from libtool.settings import SlotTarget, load_settings

COMMITTED = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).images
SETTINGS = COMMITTED.model_copy(update={"crop": COMMITTED.crop.model_copy(update={"enabled": False})})
JFIF_INFO = {"jfif", "jfif_version", "jfif_unit", "jfif_density"}  # what Pillow reads from the JFIF header alone


def _page(width: int, height: int) -> Image.Image:
    """A synthetic page: dark bars like lines of text on white."""
    image = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(image)
    for top in range(height // 10, height - height // 10, max(height // 40, 2)):
        draw.rectangle((width // 10, top, width - width // 10, top + max(height // 100, 1)), fill=(20, 20, 20))
    return image


def _encode(image: Image.Image, fmt: str = "JPEG", **params: object) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, fmt, **params)
    return buffer.getvalue()


def _tagged_exif() -> bytes:
    exif = Image.Exif()
    exif[0x010F] = "Synthetic camera"  # Make
    exif.get_ifd(0x8825)[1] = "N"  # GPS: latitude reference
    return exif.tobytes()


def test_a_9_16_photo_is_sized_to_claudes_cap() -> None:
    result = normalize_image(_encode(_page(1800, 3200)), ImageRole.TITLE_PAGE, SETTINGS)
    assert (result.image.width, result.image.height, result.visual_tokens) == (1449, 2576, 4784)
    assert (result.thumbnail.width, result.thumbnail.height) == (270, 480)
    assert (result.source_format, result.source_width, result.source_height) == ("JPEG", 1800, 3200)
    assert 0 <= result.decode_ms <= result.total_ms


@pytest.mark.parametrize(("size", "thumbnail"), [((640, 480), (480, 360)), ((300, 200), (300, 200))])
def test_smaller_images_are_never_enlarged(size: tuple[int, int], thumbnail: tuple[int, int]) -> None:
    result = normalize_image(_encode(_page(*size)), ImageRole.COVER, SETTINGS)
    assert (result.image.width, result.image.height) == size
    assert (result.thumbnail.width, result.thumbnail.height) == thumbnail


def test_each_slot_uses_its_own_target() -> None:
    targets = {
        ImageRole.TITLE_PAGE: SlotTarget(max_edge_px=2576, max_visual_tokens=4784),
        ImageRole.COVER: SlotTarget(max_edge_px=1568, max_visual_tokens=1568),
        ImageRole.ABSTRACT_PAGE: SlotTarget(max_edge_px=2000, max_visual_tokens=3000),
    }
    settings = SETTINGS.model_copy(update={role.value: target for role, target in targets.items()})
    data = _encode(_page(1800, 3200))
    sizes = set()
    for role, target in targets.items():
        result = normalize_image(data, role, settings)
        size = (result.image.width, result.image.height)
        assert size == resized_size(1800, 3200, target.max_edge_px, target.max_visual_tokens)
        assert fits(*size, target.max_edge_px, target.max_visual_tokens)
        sizes.add(size)
    assert len(sizes) == 3


def test_the_jpegs_are_rgb_without_metadata_and_within_10_mb() -> None:
    source = _encode(_page(1800, 3200), exif=_tagged_exif(), icc_profile=b"synthetic", xmp=b"<x/>", comment=b"x")
    assert set(metadata_segments(source)) == {"APP1", "APP2", "COM"}  # EXIF and XMP, ICC, the comment
    result = normalize_image(source, ImageRole.ABSTRACT_PAGE, SETTINGS)
    for jpeg in (result.image.jpeg, result.thumbnail.jpeg):
        assert metadata_segments(jpeg) == []
        for signature in (b"Exif\x00\x00", b"ICC_PROFILE\x00", b"http://ns.adobe.com/xap/1.0/", b"Synthetic camera"):
            assert signature not in jpeg
        with Image.open(io.BytesIO(jpeg)) as reopened:
            assert (reopened.format, reopened.mode) == ("JPEG", "RGB")
            assert set(reopened.info) <= JFIF_INFO
    assert 4 * ((len(result.image.jpeg) + 2) // 3) <= 10_000_000


@pytest.mark.parametrize(("fmt", "size"), [("JPEG", (1800, 3200)), ("HEIF", (900, 1600))])
def test_the_same_input_gives_the_same_bytes(fmt: str, size: tuple[int, int]) -> None:
    data = _encode(_page(*size), fmt, quality=90)
    first, second = (normalize_image(data, ImageRole.TITLE_PAGE, SETTINGS) for _ in range(2))
    assert first.image.jpeg == second.image.jpeg
    assert first.thumbnail.jpeg == second.thumbnail.jpeg


def test_a_refused_upload_keeps_its_code() -> None:
    with pytest.raises(ImageError) as caught:
        normalize_image(_encode(_page(40, 30), "GIF"), ImageRole.COVER, SETTINGS)
    assert caught.value.code is ImageErrorCode.UNSUPPORTED_TYPE


def test_a_size_outside_the_target_is_a_bug(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(normalize, "resized_size", lambda width, height, *_: (width, height))
    with pytest.raises(ImageInvariantError, match="outside the slot's target"):
        normalize_image(_encode(_page(1800, 3200)), ImageRole.TITLE_PAGE, SETTINGS)


def test_a_non_rgb_image_at_the_encoder_is_a_bug(monkeypatch: pytest.MonkeyPatch) -> None:
    def grey(data: bytes, max_pixels: int) -> DecodedImage:
        decoded = decode_image(data, max_pixels)
        return dataclasses.replace(decoded, image=decoded.image.convert("L"))

    monkeypatch.setattr(normalize, "decode_image", grey)
    with pytest.raises(ImageInvariantError, match="reached the JPEG encoder"):
        normalize_image(_encode(_page(640, 480)), ImageRole.COVER, SETTINGS)


def test_metadata_in_the_output_is_a_bug(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(normalize, "_encode_jpeg", lambda img, quality: _encode(img, quality=quality, comment=b"x"))
    with pytest.raises(ImageInvariantError, match="carries metadata segments COM"):
        normalize_image(_encode(_page(640, 480)), ImageRole.COVER, SETTINGS)


def test_the_configured_quality_is_used() -> None:
    data = _encode(_page(1800, 3200))
    low, high = (SETTINGS.model_copy(update={"jpeg_quality": quality}) for quality in (50, 95))
    low_jpeg = normalize_image(data, ImageRole.TITLE_PAGE, low).image.jpeg
    assert len(low_jpeg) < len(normalize_image(data, ImageRole.TITLE_PAGE, high).image.jpeg)


def test_a_jpeg_above_the_base64_limit_is_a_bug(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(normalize, "CLAUDE_MAX_BASE64_BYTES", 100)
    with pytest.raises(ImageInvariantError, match="in base64, above 100"):
        normalize_image(_encode(_page(640, 480)), ImageRole.COVER, SETTINGS)


def _dark_page_on_a_table() -> Image.Image:
    photo = Image.new("RGB", (900, 1600), (214, 208, 196))
    draw = ImageDraw.Draw(photo)
    draw.rectangle((120, 250, 780, 1350), fill=(38, 44, 70))
    for top in range(380, 1220, 84):
        draw.rectangle((200, top, 700, top + 20), fill=(205, 172, 92))
    return photo


def test_a_cropped_page_is_what_gets_sized_and_recorded() -> None:
    result = normalize_image(_encode(_dark_page_on_a_table(), quality=95), ImageRole.COVER, COMMITTED)
    assert result.crop.box is not None and result.crop.fallback is None
    assert result.crop.cropped == tuple(Side)  # the result records each side's outcome: all four cut here
    left, top, right, bottom = result.crop.box
    assert left < 120 and top < 250 and right > 780 and bottom > 1350
    assert (result.image.width, result.image.height) == resized_size(right - left, bottom - top, 2576, 4784)
    assert (result.source_width, result.source_height) == (900, 1600)
    scale = 480 / result.image.height  # the thumbnail shows the same page, never the whole photo (I-74)
    assert (result.thumbnail.width, result.thumbnail.height) == (round(result.image.width * scale), 480)


def test_with_the_crop_off_the_whole_photo_is_sized() -> None:
    result = normalize_image(_encode(_dark_page_on_a_table(), quality=95), ImageRole.COVER, SETTINGS)
    assert (result.crop.box, result.crop.fallback) == (None, CropFallback.OFF)
    assert (result.image.width, result.image.height) == (900, 1600)
