"""The page crop (S-09 AC-5), per side: synthetic scenes made here (R-10), each side cut with its margin or kept at the
photo's border with its reason; open books bound on either side; no box ever cuts drawn text; a mirrored photo gets the
mirrored decision; the crop setting off keeps every photo whole."""

import hashlib
import math
from collections.abc import Callable
from pathlib import Path

import pytest
from PIL import Image, ImageChops, ImageDraw, ImageOps

from libtool.images.crop import CropDecision, CropFallback, Side, SideReason, decide_crop
from libtool.settings import load_settings

CROP = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).images.crop
W, H = 900, 1600  # a 9:16 phone photo, portrait
INK, GOLD, NAVY, PAPER, COVER = (30, 30, 30), (205, 172, 92), (38, 44, 70), (247, 246, 242), (92, 34, 30)
Box = tuple[int, int, int, int]
Scene = tuple[Image.Image, Box | None, list[Box]]  # the photo, the page drawn (when straight), the text drawn
LEFT, TOP, RIGHT, BOTTOM = Side
NO_EDGE, BEYOND, AT_BORDER = SideReason.NO_EDGE, SideReason.CONTENT_BEYOND, SideReason.AT_BORDER


def _surface(colour: tuple[int, int, int] = (214, 208, 196)) -> Image.Image:
    """A table under room light: a gentle gradient of 15 levels and fixed noise of 3."""
    gradient = Image.linear_gradient("L").resize((W, H)).point(lambda value: value // 16)
    noise_bytes = hashlib.shake_256(b"surface").digest(W * H)
    noise = Image.frombytes("L", (W, H), noise_bytes).point(lambda value: value // 64)
    shade = ImageChops.add(gradient, noise)
    return ImageChops.subtract(Image.new("RGB", (W, H), colour), Image.merge("RGB", (shade, shade, shade)))


def _lines(
    draw: ImageDraw.ImageDraw, box: Box, colour: tuple[int, ...], rows: int, *, flush: str = "left"
) -> list[Box]:
    """Bars of uneven length like lines of text, inside `box`, flush left or right; returns each bar's box."""
    left, top, right, bottom = box
    step, drawn = (bottom - top) // rows, []
    for row in range(rows):
        short = (row % 3) * (right - left) // 8
        y0, y1 = top + row * step + step // 3, top + row * step + step // 2
        bar = (left, y0, right - short, y1) if flush == "left" else (left + short, y0, right, y1)
        draw.rectangle(bar, fill=colour)
        drawn.append(bar)
    return drawn


def _mirrored(make: Callable[[], Scene]) -> Callable[[], Scene]:
    """The scene flipped left to right, with its boxes."""

    def flip(box: Box) -> Box:
        return W - box[2], box[1], W - box[0], box[3]

    def scene() -> Scene:
        photo, page, text = make()
        return ImageOps.mirror(photo), flip(page) if page else None, [flip(bar) for bar in text]

    return scene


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


def _open_book(top: int, bottom: int, *, text: str = "short lines") -> Scene:
    """An open book bound on the right, as an Arabic thesis is: the outer (left) edge at x = 120 is straight; the
    binding side is lifted, so the page's edge there bows out by 200 px, the paper shaded towards it, and the lifted
    cover runs on beyond the frame. The top and bottom edges are straight where they are in the frame (`top`, `bottom`).
    """
    photo = _surface()
    draw = ImageDraw.Draw(photo)
    rows = range(max(top, 0), min(bottom, H) + 1, 4)
    bow = [(600 + 200 * math.sin(math.pi * (y - top) / (bottom - top)), y) for y in rows]
    draw.rectangle((600, max(top, 0), W, min(bottom, H)), fill=COVER)
    draw.polygon([(120, max(top, 0)), *bow, (120, min(bottom, H))], fill=PAPER)
    for step in range(16):  # the paper darkens gently towards the binding (2 levels per 5 px: no edge of its own)
        level = 247 - 2 * step
        draw.polygon([(x - 80 + 5 * step, y) for x, y in bow] + bow[::-1], fill=(level, level - 1, level - 5))
    first, last = max(top, 0) + 100, min(bottom, H) - 100
    if text == "short lines":  # narrower than half the photo, so no line reads as a page edge
        return photo, None, _lines(draw, (180, first, 560, last), INK, 14)
    # Dense lines flush right that end 10 px from where the binding is nearest: their right ends read as an edge, with
    # the lifted binding beyond it.
    return photo, None, _lines(draw, (170, first, 590, last), INK, 40, flush="right")


def _steeply_tilted_page() -> Scene:
    photo, layer = _surface(), Image.new("RGBA", (600, 1000), (*NAVY, 255))
    turned = layer.rotate(9, expand=True, resample=Image.Resampling.BICUBIC)
    photo.paste(turned, ((W - turned.width) // 2, (H - turned.height) // 2), turned)
    return photo, None, []


def _tilted_page() -> Scene:
    photo, layer = _surface(), Image.new("RGBA", (660, 1100), (*NAVY, 255))
    _lines(ImageDraw.Draw(layer), (80, 130, 580, 970), (*GOLD, 255), 10)
    turned = layer.rotate(6, expand=True, resample=Image.Resampling.BICUBIC)
    corner = ((W - turned.width) // 2, (H - turned.height) // 2)
    photo.paste(turned, corner, turned)
    return photo, None, [(*corner, corner[0] + turned.width, corner[1] + turned.height)]  # its corners touch this box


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


def _binding_right() -> Scene:
    return _open_book(250, 1700)  # in the frame: the outer edge and the top


# Each scene: the sides cut, and the reason each other side keeps the photo's border.
Expected = tuple[Callable[[], Scene], set[Side], dict[Side, SideReason]]
SCENES: dict[str, Expected] = {
    "dark page on a light surface": (_dark_page, {LEFT, TOP, RIGHT, BOTTOM}, {}),
    "white page with a shadowed edge": (_white_page_with_a_shadowed_edge, {LEFT, TOP, RIGHT, BOTTOM}, {}),
    "two clear outer edges, bound on the right": (_binding_right, {LEFT, TOP}, {RIGHT: NO_EDGE, BOTTOM: NO_EDGE}),
    "two clear outer edges, bound on the left": (
        _mirrored(_binding_right),
        {RIGHT, TOP},
        {LEFT: NO_EDGE, BOTTOM: NO_EDGE},
    ),
    "three clear sides": (lambda: _open_book(250, 1350), {LEFT, TOP, BOTTOM}, {RIGHT: NO_EDGE}),
    "one clear side": (lambda: _open_book(-50, 1650), {LEFT}, {TOP: NO_EDGE, RIGHT: NO_EDGE, BOTTOM: NO_EDGE}),
    "text close to the binding": (
        lambda: _open_book(250, 1350, text="dense lines"),
        {LEFT, TOP, BOTTOM},
        {RIGHT: BEYOND},
    ),
    "steeply tilted page": (
        _steeply_tilted_page,
        set(),
        {LEFT: NO_EDGE, TOP: NO_EDGE, RIGHT: NO_EDGE, BOTTOM: NO_EDGE},
    ),
    "no page": (_no_page, set(), {LEFT: NO_EDGE, TOP: NO_EDGE, RIGHT: NO_EDGE, BOTTOM: NO_EDGE}),
    # Round 3's other cases, all kept whole then. Facing pages: the facing page's print lies beyond the gutter, and the
    # right edge is too near the photo's border to cut; the tilted page (6 degrees): its top and bottom edges read
    # straight within the widened bands and are cut, its corners inside the margin; the full-frame page: its first and
    # last lines read as edges with blank paper beyond; the aligned lines still lack an edge on the left and right; text
    # at the edge and the wide page: their clear sides are cut; the page nearly filling the frame: its edges are too
    # near the photo's border for a cut.
    "facing pages": (_facing_pages, {TOP, BOTTOM}, {LEFT: BEYOND, RIGHT: AT_BORDER}),
    "tilted page": (_tilted_page, {TOP, BOTTOM}, {LEFT: NO_EDGE, RIGHT: NO_EDGE}),
    "full-frame page": (_full_frame_page, {TOP, BOTTOM}, {LEFT: NO_EDGE, RIGHT: NO_EDGE}),
    "aligned lines, not an edge": (
        _aligned_lines,
        set(),
        {LEFT: NO_EDGE, TOP: AT_BORDER, RIGHT: NO_EDGE, BOTTOM: AT_BORDER},
    ),
    "text at the edge": (_text_at_the_edge, {LEFT, TOP, BOTTOM}, {RIGHT: NO_EDGE}),
    "wide page": (_wide_page, {TOP, BOTTOM}, {LEFT: AT_BORDER, RIGHT: AT_BORDER}),
    "page nearly filling the frame": (
        _page_nearly_filling_the_frame,
        set(),
        {LEFT: AT_BORDER, TOP: AT_BORDER, RIGHT: AT_BORDER, BOTTOM: AT_BORDER},
    ),
}
WHOLE = {"steeply tilted page": CropFallback.TILTED}  # any other scene with no side cut: no side to crop


def _keeps(box: Box | None, drawn: list[Box]) -> bool:
    if box is None:
        return True
    return all(box[0] <= x0 and box[1] <= y0 and box[2] >= x1 and box[3] >= y1 for x0, y0, x1, y1 in drawn)


@pytest.mark.parametrize("name", list(SCENES))
def test_each_side_is_cut_or_kept_at_the_border_with_its_reason(name: str) -> None:
    make, cut, kept = SCENES[name]
    decision = decide_crop(make()[0], CROP)
    assert [side.side for side in decision.sides] == [LEFT, TOP, RIGHT, BOTTOM]
    assert set(decision.cropped) == cut, [(side.side, side.reason, side.detail) for side in decision.sides]
    assert {side.side: side.reason for side in decision.sides if side.reason} == kept
    for (
        side
    ) in decision.sides:  # a side with no edge reports none; a strip is measured unless the edge is at the border
        assert (side.edge is None) == (side.reason is NO_EDGE)
        assert (side.beyond is None) == (side.reason in (NO_EDGE, AT_BORDER))
        assert side.beyond is None or (side.beyond > CROP.max_edges_beyond) == (side.reason is BEYOND)
    if cut:
        assert decision.box is not None and decision.fallback is None
        box = dict(zip(Side, decision.box, strict=True))
        borders = {LEFT: 0, TOP: 0, RIGHT: W, BOTTOM: H}
        assert all((box[side] == borders[side]) == (side not in cut) for side in Side)  # kept sides: the photo's border
    else:
        assert decision.box is None
        assert decision.fallback == WHOLE.get(name, CropFallback.NO_SIDE)


@pytest.mark.parametrize("make", [_dark_page, _white_page_with_a_shadowed_edge])
def test_a_page_with_four_clear_edges_is_cut_with_its_margin(make: Callable[[], Scene]) -> None:
    photo, page, text = make()
    assert page is not None
    decision = decide_crop(photo, CROP)
    assert decision.box is not None, decision.detail
    left, top, right, bottom = decision.box
    margin_x, margin_y = CROP.margin * (page[2] - page[0]), CROP.margin * (page[3] - page[1])
    # The page and its margin on every side, and not much more: the widened edge bands add about five analysis
    # pixels (about 20 px here) on each side, so that a slightly tilted page still fits.
    assert left <= page[0] - margin_x and top <= page[1] - margin_y
    assert right >= page[2] + margin_x and bottom >= page[3] + margin_y
    assert (right - left) * (bottom - top) <= 1.35 * (page[2] - page[0]) * (page[3] - page[1])
    assert _keeps(decision.box, text)


def test_a_cut_side_of_an_open_book_keeps_its_margin_beyond_the_edge() -> None:
    decision = decide_crop(_open_book(250, 1350)[0], CROP)
    assert decision.box is not None
    # The page found spans x 120 to the photo's right border (the binding side has no edge) and y 250 to 1350.
    assert decision.box[0] <= 120 - CROP.margin * (W - 120)
    assert decision.box[1] <= 250 - CROP.margin * 1100 and decision.box[3] >= 1350 + CROP.margin * 1100


def test_a_dense_page_filling_the_frame_keeps_every_line() -> None:
    # Evenly spaced lines on a page that fills the frame can read as the page: the box then keeps the printed block and
    # its margin; either way no line is cut.
    photo = Image.new("RGB", (W, H), PAPER)
    text = _lines(ImageDraw.Draw(photo), (90, 160, 810, 1440), INK, 40)
    assert _keeps(decide_crop(photo, CROP).box, text)


@pytest.mark.parametrize("name", list(SCENES))
def test_no_box_cuts_drawn_text_and_the_decision_repeats(name: str) -> None:
    photo, _, text = SCENES[name][0]()
    decision = decide_crop(photo, CROP)
    assert _keeps(decision.box, text)
    assert decide_crop(photo, CROP) == decision


@pytest.mark.parametrize("name", list(SCENES))
def test_a_mirrored_photo_gets_the_mirrored_decision(name: str) -> None:
    # The rule treats left and right alike, so a book bound on either side is cut the same way.
    photo = SCENES[name][0]()[0]
    decision, mirrored = decide_crop(photo, CROP), decide_crop(ImageOps.mirror(photo), CROP)
    assert _outcome(decision, flipped=True) == _outcome(mirrored)


def _outcome(decision: CropDecision, *, flipped: bool = False) -> tuple[object, ...]:
    """The box, fallback and each side's reason; flipped: as they would read on the mirrored photo."""
    swap = {LEFT: RIGHT, RIGHT: LEFT} if flipped else {}
    box = decision.box
    if box is not None and flipped:
        box = (W - box[2], box[1], W - box[0], box[3])
    return box, decision.fallback, sorted((swap.get(side.side, side.side), str(side.reason)) for side in decision.sides)


def test_the_crop_setting_off_keeps_every_photo_whole() -> None:
    off = CROP.model_copy(update={"enabled": False})
    decision = decide_crop(_dark_page()[0], off)
    assert (decision.box, decision.fallback, decision.sides) == (None, CropFallback.OFF, ())
