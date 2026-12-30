"""The image matrix (S-09 AC-2): decoding with limits, the EXIF orientation, 8-bit RGB and no metadata.

Every image is synthetic and made here (R-10). HEIC is encoded at test time through pillow-heif's Pillow plugin (D-28),
which libtool.images.decode registers when it is imported.
"""

import hashlib
import io
import struct
import zlib
from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image, ImageFile, WebPImagePlugin
from pillow_heif.as_plugin import HeifImageFile

from libtool.images.decode import decode_image
from libtool.images.errors import ImageError, ImageErrorCode

LIMIT = 64_000_000  # the committed max_pixels
RED, GREEN, BLUE, YELLOW, WHITE = (255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 255, 255)


def _encode(image: Image.Image, fmt: str, **params: object) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, fmt, **params)
    return buffer.getvalue()


def _solid(colour: tuple[int, ...], mode: str = "RGB") -> Image.Image:
    return Image.new(mode, (40, 30), colour)


def _pixel(image: Image.Image, x: int = 5, y: int = 5) -> tuple[int, ...]:
    value = image.getpixel((x, y))
    assert isinstance(value, tuple)
    return value


def _near(actual: tuple[int, ...], expected: tuple[int, ...], tolerance: int) -> bool:
    return all(abs(a - e) <= tolerance for a, e in zip(actual, expected, strict=True))


def _refused(data: bytes, max_pixels: int = LIMIT) -> ImageErrorCode:
    with pytest.raises(ImageError) as caught:
        decode_image(data, max_pixels)
    return caught.value.code


def _chunk(kind: bytes, payload: bytes) -> bytes:
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))


def _png(width: int, height: int, bit_depth: int, colour_type: int, rows: bytes) -> bytes:
    """A PNG built by hand: Pillow writes neither 16-bit colour nor a header without the pixel data behind it."""
    header = struct.pack(">IIBBBBB", width, height, bit_depth, colour_type, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", header) + _chunk(b"IDAT", zlib.compress(rows)) + _chunk(b"IEND", b"")


def _exif(orientation: int) -> bytes:
    exif = Image.Exif()
    exif[0x0112] = orientation
    return exif.tobytes()


# Each sample is 40 x 30 = 1,200 pixels and red; the MPO's second frame is blue.
SAMPLES: dict[str, Callable[[], bytes]] = {
    "JPEG": lambda: _encode(_solid(RED), "JPEG", quality=95),
    "MPO": lambda: _encode(_solid(RED), "MPO", save_all=True, append_images=[_solid(BLUE)]),
    "PNG": lambda: _encode(_solid(RED), "PNG"),
    "WEBP": lambda: _encode(_solid(RED), "WEBP", lossless=True),
    "HEIF": lambda: _encode(_solid(RED), "HEIF", quality=90),
}


@pytest.mark.parametrize("fmt", list(SAMPLES))
def test_accepted_by_content(fmt: str) -> None:
    decoded = decode_image(SAMPLES[fmt](), LIMIT)
    assert decoded.source_format == fmt
    assert decoded.image.mode == "RGB"
    assert decoded.image.size == (40, 30)
    assert _near(_pixel(decoded.image), RED, 4)  # for the MPO: frame 0


def test_heic_named_jpg_is_read_by_content(tmp_path: Path) -> None:
    photo = tmp_path / "IMG_0001.jpg"  # as iPhones name HEIC files, and as all 48 eval photos are named
    photo.write_bytes(SAMPLES["HEIF"]())
    assert decode_image(photo.read_bytes(), LIMIT).source_format == "HEIF"


def test_source_facts_are_kept() -> None:
    data = SAMPLES["PNG"]()
    decoded = decode_image(data, LIMIT)
    assert (decoded.source_width, decoded.source_height, decoded.source_bytes) == (40, 30, len(data))
    assert decoded.source_sha256 == hashlib.sha256(data).hexdigest()


UNSUPPORTED: dict[str, Callable[[], bytes]] = {
    "GIF": lambda: _encode(_solid(RED), "GIF"),
    "animated GIF": lambda: _encode(_solid(RED), "GIF", save_all=True, append_images=[_solid(BLUE)]),
    "TIFF": lambda: _encode(_solid(RED), "TIFF"),
    "BMP": lambda: _encode(_solid(RED), "BMP"),
    "AVIF": lambda: b"\x00\x00\x00\x1cftypavif\x00\x00\x00\x00avifmif1miaf" + bytes(64),
    "random bytes": lambda: hashlib.shake_256(b"S-09 random bytes").digest(4096),
    "animated PNG": lambda: _encode(_solid(RED), "PNG", save_all=True, append_images=[_solid(BLUE)]),
    "animated WEBP": lambda: _encode(_solid(RED), "WEBP", save_all=True, append_images=[_solid(BLUE)]),
    "two-image HEIF": lambda: _encode(_solid(RED), "HEIF", save_all=True, append_images=[_solid(BLUE)]),
}


@pytest.mark.parametrize("name", list(UNSUPPORTED))
def test_other_types_and_multi_frame_files_are_unsupported(name: str) -> None:
    assert _refused(UNSUPPORTED[name]()) is ImageErrorCode.UNSUPPORTED_TYPE


def test_truncated_jpeg_is_unreadable() -> None:
    data = _encode(Image.effect_noise((200, 200), 64).convert("RGB"), "JPEG", quality=90)
    assert _refused(data[: len(data) // 2]) is ImageErrorCode.UNREADABLE


@pytest.mark.parametrize("keep", ["half", "the ftyp box only"])
def test_corrupt_heic_is_unreadable(keep: str) -> None:
    data = SAMPLES["HEIF"]()
    assert _refused(data[: len(data) // 2] if keep == "half" else data[:32]) is ImageErrorCode.UNREADABLE


def test_a_signature_followed_by_garbage_is_unreadable() -> None:
    assert _refused(b"\x89PNG\r\n\x1a\n" + bytes(range(200))) is ImageErrorCode.UNREADABLE


@pytest.mark.parametrize("fmt", list(SAMPLES))
def test_pixel_limit_refuses_before_any_pixel_data_is_decoded(fmt: str, monkeypatch: pytest.MonkeyPatch) -> None:
    def no_decoding(self: object) -> None:
        raise AssertionError("pixel data was decoded")

    for opener in (ImageFile.ImageFile, WebPImagePlugin.WebPImageFile, HeifImageFile):
        monkeypatch.setattr(opener, "load", no_decoding)
    assert _refused(SAMPLES[fmt](), max_pixels=1_199) is ImageErrorCode.TOO_MANY_PIXELS


@pytest.mark.parametrize("fmt", list(SAMPLES))
def test_pixel_limit_is_inclusive(fmt: str) -> None:
    assert decode_image(SAMPLES[fmt](), max_pixels=1_200).image.size == (40, 30)


def test_a_header_over_the_limit_is_refused_without_its_pixel_data() -> None:
    # 9,000 x 9,000 = 81 MP: over 64 MP, under Pillow's own line; no pixel data exists, so decoding could not succeed.
    assert _refused(_png(9_000, 9_000, 8, 2, b"")) is ImageErrorCode.TOO_MANY_PIXELS


def test_pillows_own_limits_stay_on() -> None:
    # 200 MP: Pillow refuses at open. 100 MP: Pillow warns; pytest makes the warning an error, mapped the same way ...
    assert _refused(_png(20_000, 10_000, 8, 2, b"")) is ImageErrorCode.TOO_MANY_PIXELS
    assert _refused(_png(10_000, 10_000, 8, 2, b"")) is ImageErrorCode.TOO_MANY_PIXELS
    # ... and where it stays a warning, as in production, the max_pixels check refuses.
    with pytest.warns(Image.DecompressionBombWarning):
        assert _refused(_png(10_000, 10_000, 8, 2, b"")) is ImageErrorCode.TOO_MANY_PIXELS


def test_48_megapixels_are_accepted() -> None:
    # An iPhone 48 MP photo is 8064 x 6048 (48.8 MP), under the 64 MP limit.
    data = _encode(Image.new("RGB", (8064, 6048), (128, 128, 128)), "JPEG", quality=50)
    assert decode_image(data, LIMIT).image.size == (8064, 6048)


@pytest.mark.parametrize(
    ("make", "expected"),
    [
        (lambda: _encode(_solid((0, 255, 255, 0), "CMYK"), "JPEG", quality=95), RED),
        (lambda: _encode(_solid((255, 0, 0, 128), "RGBA"), "PNG"), (255, 127, 127)),
        (lambda: _encode(_solid((0, 128), "LA"), "PNG"), (127, 127, 127)),
        (lambda: _encode(_solid((0, 0, 255, 0), "RGBA"), "WEBP", lossless=True), WHITE),
        (lambda: _encode(_solid((255, 0, 0, 128), "RGBA"), "HEIF", quality=-1), (255, 127, 127)),
    ],
    ids=["CMYK JPEG", "RGBA PNG", "LA PNG", "transparent WEBP", "RGBA HEIF"],
)
def test_colour_and_alpha_become_rgb_on_white(make: Callable[[], bytes], expected: tuple[int, ...]) -> None:
    image = decode_image(make(), LIMIT).image
    assert image.mode == "RGB"
    assert _near(_pixel(image), expected, 4)


def test_palette_transparency_becomes_white() -> None:
    palette = Image.new("P", (2, 1))
    palette.putpalette([*RED, *GREEN])
    palette.putpixel((1, 0), 1)
    image = decode_image(_encode(palette, "PNG", transparency=1), LIMIT).image
    assert [_pixel(image, x, 0) for x in range(2)] == [RED, WHITE]


def test_sixteen_bit_png_keeps_its_high_byte_instead_of_clipping() -> None:
    grey = Image.new("I;16", (4, 1))
    for x, value in enumerate((0, 255, 32_768, 65_535)):
        grey.putpixel((x, 0), value)
    image = decode_image(_encode(grey, "PNG"), LIMIT).image
    assert [_pixel(image, x, 0) for x in range(4)] == [(0, 0, 0), (0, 0, 0), (128, 128, 128), WHITE]
    rows = b"\x00" + struct.pack(">6H", 65_535, 32_768, 0, 255, 256, 32_767)
    colour = decode_image(_png(2, 1, 16, 2, rows), LIMIT).image
    assert [_pixel(colour, x, 0) for x in range(2)] == [(255, 128, 0), (0, 1, 127)]


def test_a_transparent_grey_of_16_bits_makes_no_other_grey_transparent() -> None:
    """The key is a 16-bit value, 200 here; after the scaling to 8 bits another grey has that number (I-74)."""
    grey = Image.new("I;16", (2, 1), 200 * 256)
    data = _encode(grey, "PNG", transparency=200)
    with Image.open(io.BytesIO(data)) as opened:
        assert opened.info["transparency"] == 200
    assert _pixel(decode_image(data, LIMIT).image, 0, 0) == (200, 200, 200)


QUADRANTS = (RED, GREEN, BLUE, YELLOW)  # top left, top right, bottom left, bottom right


def _quadrants() -> Image.Image:
    """80 x 60, red and green above blue and yellow: each of the eight orientations moves them differently."""
    image = Image.new("RGB", (80, 60))
    for index, colour in enumerate(QUADRANTS):
        left, top = 40 * (index % 2), 30 * (index // 2)
        image.paste(colour, (left, top, left + 40, top + 30))
    return image


def _upright(image: Image.Image) -> bool:
    corners = [_pixel(image, x, y) for y in (15, 45) for x in (20, 60)]
    return image.size == (80, 60) and all(_near(c, e, 40) for c, e in zip(corners, QUADRANTS, strict=True))


# EXIF tag 0x0112: how the stored pixels relate to the upright picture, the inverse of what a viewer applies (6: the
# viewer turns the picture 90 degrees clockwise, so it was stored turned 90 degrees counter-clockwise).
STORED_AS = {
    1: None,
    2: Image.Transpose.FLIP_LEFT_RIGHT,
    3: Image.Transpose.ROTATE_180,
    4: Image.Transpose.FLIP_TOP_BOTTOM,
    5: Image.Transpose.TRANSPOSE,
    6: Image.Transpose.ROTATE_90,
    7: Image.Transpose.TRANSVERSE,
    8: Image.Transpose.ROTATE_270,
}


@pytest.mark.parametrize("orientation", list(STORED_AS))
def test_exif_orientations_come_out_upright(orientation: int) -> None:
    method = STORED_AS[orientation]
    stored = _quadrants() if method is None else _quadrants().transpose(method)
    assert _upright(decode_image(_encode(stored, "JPEG", quality=95, exif=_exif(orientation)), LIMIT).image)


def test_a_heif_is_turned_once() -> None:
    # Like an iPhone HEIC, the file carries the turn twice: as a HEIF rotation (irot) and as EXIF orientation 6.
    data = _encode(_quadrants().transpose(Image.Transpose.ROTATE_90), "HEIF", quality=90, exif=_exif(6))
    assert b"irot" in data
    with Image.open(io.BytesIO(data)) as opened:
        assert opened.info["original_orientation"] == 6
    assert _upright(decode_image(data, LIMIT).image)


def test_no_metadata_survives() -> None:
    exif = Image.Exif()
    exif[0x010F] = "Synthetic camera"  # Make
    exif.get_ifd(0x8825)[1] = "N"  # GPS: latitude reference
    sources = {
        "JPEG": _encode(_solid(RED), "JPEG", exif=exif.tobytes(), icc_profile=b"synthetic", xmp=b"<x/>", comment=b"x"),
        "HEIF": _encode(_solid(RED), "HEIF", exif=exif.tobytes(), xmp=b"<x/>"),
    }
    for fmt, data in sources.items():
        with Image.open(io.BytesIO(data)) as source:
            assert source.getexif().get_ifd(0x8825), fmt
            assert {"exif", "xmp"} <= source.info.keys(), fmt
        image = decode_image(data, LIMIT).image
        assert image.info == {}, fmt
        assert len(image.getexif()) == 0, fmt
    with Image.open(io.BytesIO(sources["JPEG"])) as source:
        assert {"icc_profile", "comment"} <= source.info.keys()
