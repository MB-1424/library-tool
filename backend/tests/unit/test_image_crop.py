"""The page crop (S-09 AC-5): synthetic scenes made here (R-10), each cropped with its margin or kept whole with its
reason; no box ever cuts drawn text; the crop setting off keeps every photo whole."""

import hashlib
from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image, ImageChops, ImageDraw

from libtool.images.crop import CropFallback, decide_crop
from libtool.settings import load_settings

CROP = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).images.crop
W, H = 900, 1600  # a 9:16 phone photo, portrait
INK, GOLD, NAVY, PAPER = (30, 30, 30), (205, 172, 92), (38, 44, 70), (247, 246, 242)
Box = tuple[int, int, int, int]
Scene = tuple[Image.Image, Box | None, list[Box]]  # the photo, the page drawn, the text drawn


def _surface(colour: tuple[int, int, int] = (214, 208, 196)) -> Image.Image:
    """A table under room light: a gentle gradient of 15 levels and fixed noise of 3."""
    gradient = Image.linear_gradient("L").resize((W, H)).point(lambda value: value // 16)
    noise_bytes = hashlib.shake_256(b"surface").digest(W * H)
    noise = Image.frombytes("L", (W, H), noise_bytes).point(lambda value: value // 64)
    shade = ImageChops.add(gradient, noise)
    return ImageChops.subtract(Image.new("RGB", (W, H), colour), Image.merge("RGB", (shade, shade, shade)))


def _lines(draw: ImageDraw.ImageDraw, box: Box, colour: tuple[int, ...], rows: int) -> list[Box]:
    """Bars of uneven length like lines of text, inside `box`; returns each bar's box."""
    left, top, right, bottom = box
    step, drawn = (bottom - top) // rows, []
    for row in range(rows):
        bar = (
            left,
            top + row * step + step // 3,
            right - (row % 3) * (right - left) // 8,
            top + row * step + step // 2,
        )
        draw.rectangle(bar, fill=colour)
        drawn.append(bar)
    return drawn


def _dark_page() -> Scene:
    photo, page = _surface(), (120, 250, 780, 1350)
    draw = ImageDraw.Draw(photo)
    draw.rectangle(page, fill=NAVY)
    return photo, page, _lines(draw, (200, 380, 700, 1220), GOLD, 10)


def _white_page_with_a_shadowed_edge() -> Scene:
    photo, page = _surface((226, 222, 214)), (110, 230, 790, 1370)
    draw = ImageDraw.Draw(photo)
    for step in range(14):  # a soft shadow along the right and bottom edges
        level = 188 + 2 * step
        draw.rectangle((124, 244, 804 - step, 1384 - step), fill=(level, level - 3, level - 8))
    draw.rectangle(page, fill=PAPER)
    return photo, page, _lines(draw, (190, 330, 710, 1270), INK, 14)


def _tilted_page() -> Scene:
    photo, layer = _surface(), Image.new("RGBA", (660, 1100), (*NAVY, 255))
    _lines(ImageDraw.Draw(layer), (80, 130, 580, 970), (*GOLD, 255), 10)
    turned = layer.rotate(6, expand=True, resample=Image.Resampling.BICUBIC)
    photo.paste(turned, ((W - turned.width) // 2, (H - turned.height) // 2), turned)
    return photo, None, []


def _facing_pages() -> Scene:
    photo = _surface()
    draw = ImageDraw.Draw(photo)
    draw.rectangle((0, 260, 860, 1340), fill=PAPER)  # the facing page runs off the left border
    draw.rectangle((292, 260, 300, 1340), fill=(150, 146, 140))  # the gutter
    text = _lines(draw, (360, 360, 800, 1260), INK, 14) + _lines(draw, (30, 360, 250, 1260), INK, 14)
    return photo, None, text


def _full_frame_page() -> Scene:
    photo = Image.new("RGB", (W, H), PAPER)
    return photo, None, _lines(ImageDraw.Draw(photo), (90, 160, 810, 1440), INK, 20)


def _aligned_lines() -> Scene:
    # Thick lines with wide gaps: their aligned left ends cover over half the height in all, but never as one unbroken
    # edge, so they are not a page edge.
    photo = Image.new("RGB", (W, H), PAPER)
    draw, drawn = ImageDraw.Draw(photo), []
    for row, top in enumerate(range(40, 1560, 90)):
        bar = (90, top, 810 - (row % 3) * 90, top + 50)
        draw.rectangle(bar, fill=INK)
        drawn.append(bar)
    return photo, None, drawn


def _text_at_the_edge() -> Scene:
    photo = _surface()
    draw = ImageDraw.Draw(photo)
    draw.rectangle((150, 250, W, 1350), fill=PAPER)  # the page and its lines run off the right border
    return photo, None, _lines(draw, (230, 350, W, 1250), INK, 14)


def _no_page() -> Scene:
    return _surface(), None, []


def _wide_page() -> Scene:
    photo = _surface()
    ImageDraw.Draw(photo).rectangle((10, 395, 890, 1205), fill=NAVY)
    return photo, None, []


def _page_nearly_filling_the_frame() -> Scene:
    photo = _surface()
    ImageDraw.Draw(photo).rectangle((12, 16, 888, 1584), fill=NAVY)
    return photo, None, []


CROPPED: dict[str, Callable[[], Scene]] = {
    "dark page on a light surface": _dark_page,
    "white page with a shadowed edge": _white_page_with_a_shadowed_edge,
}
KEPT_WHOLE: dict[str, tuple[Callable[[], Scene], CropFallback, str]] = {
    "tilted page": (_tilted_page, CropFallback.TILTED, "6 degrees"),
    "facing pages": (_facing_pages, CropFallback.CONTENT_OUTSIDE, "outside the box"),
    "full-frame page": (_full_frame_page, CropFallback.NO_EDGE, "left"),
    "aligned lines, not an edge": (_aligned_lines, CropFallback.NO_EDGE, "none on the left, right"),
    "text at the edge": (_text_at_the_edge, CropFallback.NO_EDGE, "right"),
    "no page": (_no_page, CropFallback.NO_EDGE, "left, right, top, bottom"),
    "wide page": (_wide_page, CropFallback.ASPECT, "1.03"),
    "page nearly filling the frame": (_page_nearly_filling_the_frame, CropFallback.AREA, "0.97"),
}


def _keeps(box: Box | None, drawn: list[Box]) -> bool:
    if box is None:
        return True
    return all(box[0] <= x0 and box[1] <= y0 and box[2] >= x1 and box[3] >= y1 for x0, y0, x1, y1 in drawn)


@pytest.mark.parametrize("name", list(CROPPED))
def test_a_page_with_four_clear_edges_is_cropped_with_its_margin(name: str) -> None:
    photo, page, text = CROPPED[name]()
    assert page is not None
    decision = decide_crop(photo, CROP)
    assert decision.box is not None and decision.fallback is None, decision.detail
    left, top, right, bottom = decision.box
    margin_x, margin_y = CROP.margin * (page[2] - page[0]), CROP.margin * (page[3] - page[1])
    # The page and its margin on every side, and not much more: the widened edge bands add about five analysis
    # pixels (about 20 px here) on each side, so that a slightly tilted page still fits.
    assert left <= page[0] - margin_x and top <= page[1] - margin_y
    assert right >= page[2] + margin_x and bottom >= page[3] + margin_y
    assert (right - left) * (bottom - top) <= 1.35 * (page[2] - page[0]) * (page[3] - page[1])
    assert _keeps(decision.box, text)


@pytest.mark.parametrize("name", list(KEPT_WHOLE))
def test_an_unsure_crop_keeps_the_whole_photo_with_its_reason(name: str) -> None:
    make, fallback, detail = KEPT_WHOLE[name]
    decision = decide_crop(make()[0], CROP)
    assert (decision.box, decision.fallback) == (None, fallback)
    assert detail in decision.detail


def test_a_dense_page_filling_the_frame_keeps_every_line() -> None:
    # Evenly spaced lines on a page that fills the frame can read as the page: the box then keeps the printed block and
    # its margin; either way no line is cut.
    photo = Image.new("RGB", (W, H), PAPER)
    text = _lines(ImageDraw.Draw(photo), (90, 160, 810, 1440), INK, 40)
    assert _keeps(decide_crop(photo, CROP).box, text)


@pytest.mark.parametrize("make", [*CROPPED.values(), *(scene for scene, _, _ in KEPT_WHOLE.values())])
def test_no_box_cuts_drawn_text_and_the_decision_repeats(make: Callable[[], Scene]) -> None:
    photo, _, text = make()
    decision = decide_crop(photo, CROP)
    assert _keeps(decision.box, text)
    assert decide_crop(photo, CROP) == decision


def test_the_crop_setting_off_keeps_every_photo_whole() -> None:
    off = CROP.model_copy(update={"enabled": False})
    decision = decide_crop(_dark_page()[0], off)
    assert (decision.box, decision.fallback) == (None, CropFallback.OFF)
