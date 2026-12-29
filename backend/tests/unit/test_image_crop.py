"""The page crop (S-09 AC-5), per side, verified edges: the synthetic scenes of crop_scenes.py (R-10), each side cut at
a verified page edge with its margin or kept at the photo's border with its reason; open books bound on either side; a
cover's board, a textured table or a shadow beyond the edge; printed rules and a white facing page never cut; no box
ever cuts drawn text; a mirrored photo gets the mirrored decision; the crop setting off keeps every photo whole."""

from collections.abc import Callable
from pathlib import Path

import pytest
from crop_scenes import (
    INK,
    PAPER,
    Box,
    H,
    Scene,
    W,
    aligned_lines,
    binding_right,
    cover_above_the_floor,
    cover_with_a_picture,
    dark_page,
    facing_pages,
    full_frame_page,
    lines,
    mirrored,
    no_page,
    open_book,
    page_near_the_border,
    page_nearly_filling_the_frame,
    page_on_a_wooden_table,
    page_on_its_cover_board,
    printed_rules,
    shadow_inside_the_right_edge,
    steeply_tilted_page,
    text_at_the_edge,
    tilted_page,
    white_facing_page,
    white_page_with_a_shadowed_edge,
    wide_page,
)
from PIL import Image, ImageDraw, ImageOps

from libtool.images.crop import CropDecision, CropFallback, Side, SideReason, decide_crop
from libtool.settings import load_settings

CROP = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).images.crop
LEFT, TOP, RIGHT, BOTTOM = Side
NO_EDGE, SAME, TEXTURE = SideReason.NO_EDGE, SideReason.SAME, SideReason.TEXTURE_BEYOND
PAGE_BEYOND, UNVERIFIED, AT_BORDER = SideReason.PAGE_BEYOND, SideReason.UNVERIFIED, SideReason.AT_BORDER


# Each scene: the sides cut, and the reason each other side keeps the photo's border.
Expected = tuple[Callable[[], Scene], set[Side], dict[Side, SideReason]]
SCENES: dict[str, Expected] = {
    "dark page on a light surface": (dark_page, {LEFT, TOP, RIGHT, BOTTOM}, {}),
    # The shadow is cast on the table beyond the page: a different surface outside the edge, so the side is cut.
    "white page with a shadow beyond its edge": (white_page_with_a_shadowed_edge, {LEFT, TOP, RIGHT, BOTTOM}, {}),
    "two clear outer edges, bound on the right": (binding_right, {LEFT, TOP}, {RIGHT: NO_EDGE, BOTTOM: NO_EDGE}),
    "two clear outer edges, bound on the left": (
        mirrored(binding_right),
        {RIGHT, TOP},
        {LEFT: NO_EDGE, BOTTOM: NO_EDGE},
    ),
    "three clear sides": (lambda: open_book(250, 1350), {LEFT, TOP, BOTTOM}, {RIGHT: NO_EDGE}),
    "one clear side": (lambda: open_book(-50, 1650), {LEFT}, {TOP: NO_EDGE, RIGHT: NO_EDGE, BOTTOM: NO_EDGE}),
    "text close to the binding": (
        lambda: open_book(250, 1350, binding=690, bow=150, text="dense lines"),
        {LEFT, TOP, BOTTOM},
        {RIGHT: PAGE_BEYOND},
    ),
    "page on its cover board": (page_on_its_cover_board, {LEFT, TOP, RIGHT, BOTTOM}, {}),
    "page on a wooden table": (page_on_a_wooden_table, {LEFT, TOP, RIGHT, BOTTOM}, {}),
    "page edge near the photo's border": (page_near_the_border, {LEFT, TOP, RIGHT, BOTTOM}, {}),
    "cover above the floor": (cover_above_the_floor, {LEFT, TOP, RIGHT, BOTTOM}, {}),
    "book cover with a large picture": (
        cover_with_a_picture,
        set(),
        {LEFT: UNVERIFIED, TOP: SAME, RIGHT: UNVERIFIED, BOTTOM: UNVERIFIED},
    ),
    # The rules, and the aligned left ends of the lines of print, have paper on both sides.
    "printed rules in a page": (printed_rules, set(), {LEFT: SAME, TOP: SAME, RIGHT: NO_EDGE, BOTTOM: SAME}),
    "white facing page across the gutter": (white_facing_page, {TOP, RIGHT, BOTTOM}, {LEFT: PAGE_BEYOND}),
    # A shadow inside an edge: darkening steeply (over 70 px), it reads as part of the edge, so the paper is measured
    # beyond it and the side is cut at the page's edge, keeping the shadow; darkening gently (over 100 px), it is
    # measured as the band inside the edge, too dark for the page's paper, so that side keeps the border.
    "steep shadow inside the right edge": (lambda: shadow_inside_the_right_edge(14), {LEFT, TOP, RIGHT, BOTTOM}, {}),
    "gentle shadow inside the right edge": (
        lambda: shadow_inside_the_right_edge(20),
        {LEFT, TOP, BOTTOM},
        {RIGHT: UNVERIFIED},
    ),
    "steeply tilted page": (
        steeply_tilted_page,
        set(),
        {LEFT: NO_EDGE, TOP: NO_EDGE, RIGHT: NO_EDGE, BOTTOM: NO_EDGE},
    ),
    "no page": (no_page, set(), {LEFT: NO_EDGE, TOP: NO_EDGE, RIGHT: NO_EDGE, BOTTOM: NO_EDGE}),
    # Round 4's other cases. Facing pages: the gutter lies beyond the outer quarter and the right edge's margin reaches
    # the border, as before. The tilted page (6 degrees): its corner shows as texture beyond the straight part of its
    # top and bottom edges, so they are no longer cut. The full-frame page: its first and last lines of print have paper
    # on both sides, so they are no longer cut. The aligned lines: the thick bars show as texture beyond. Text at the
    # edge, the wide page and the page nearly filling the frame: as before.
    "facing pages": (facing_pages, {TOP, BOTTOM}, {LEFT: NO_EDGE, RIGHT: AT_BORDER}),
    "tilted page": (tilted_page, set(), {LEFT: NO_EDGE, TOP: TEXTURE, RIGHT: NO_EDGE, BOTTOM: TEXTURE}),
    "full-frame page": (full_frame_page, set(), {LEFT: NO_EDGE, TOP: SAME, RIGHT: NO_EDGE, BOTTOM: SAME}),
    "aligned lines, not an edge": (
        aligned_lines,
        set(),
        {LEFT: NO_EDGE, TOP: TEXTURE, RIGHT: NO_EDGE, BOTTOM: TEXTURE},
    ),
    "text at the edge": (text_at_the_edge, {LEFT, TOP, BOTTOM}, {RIGHT: NO_EDGE}),
    "wide page": (wide_page, {TOP, BOTTOM}, {LEFT: AT_BORDER, RIGHT: AT_BORDER}),
    "page nearly filling the frame": (
        page_nearly_filling_the_frame,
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
def test_each_side_is_cut_at_a_verified_edge_or_kept_with_its_reason(name: str) -> None:
    make, cut, kept = SCENES[name]
    decision = decide_crop(make()[0], CROP)
    assert [side.side for side in decision.sides] == [LEFT, TOP, RIGHT, BOTTOM]
    assert set(decision.cropped) == cut, [(side.side, side.reason, side.detail) for side in decision.sides]
    assert {side.side: side.reason for side in decision.sides if side.reason} == kept
    for side in decision.sides:  # the edge that decided a side, and the measures on both sides of it
        assert (side.edge is None) == (side.reason in (NO_EDGE, UNVERIFIED))
        assert (side.inside is None) == (side.edge is None)
        if side.reason is None:
            assert side.inside is not None and side.outside is not None
    if cut:
        assert decision.box is not None and decision.fallback is None
        box = dict(zip(Side, decision.box, strict=True))
        borders = {LEFT: 0, TOP: 0, RIGHT: W, BOTTOM: H}
        assert all((box[side] == borders[side]) == (side not in cut) for side in Side)  # kept sides: the photo's border
    else:
        assert decision.box is None
        assert decision.fallback == WHOLE.get(name, CropFallback.NO_SIDE)


@pytest.mark.parametrize(
    "make", [dark_page, white_page_with_a_shadowed_edge, page_on_its_cover_board, page_on_a_wooden_table]
)
def test_a_page_with_four_verified_edges_is_cut_with_its_margin(make: Callable[[], Scene]) -> None:
    photo, page, text = make()
    assert page is not None
    decision = decide_crop(photo, CROP)
    assert decision.box is not None, decision.detail
    left, top, right, bottom = decision.box
    margin_x, margin_y = CROP.margin * W, CROP.margin * H
    # The page and its margin on every side, and not much more: the widened edge bands add about five analysis pixels
    # (about 20 px here) on each side, so that a slightly tilted page still fits.
    assert left <= page[0] - margin_x and top <= page[1] - margin_y
    assert right >= page[2] + margin_x and bottom >= page[3] + margin_y
    assert (right - left) * (bottom - top) <= 1.4 * (page[2] - page[0]) * (page[3] - page[1])
    assert _keeps(decision.box, text)


def test_each_side_has_the_margin_of_its_own_direction() -> None:
    """A share of the width at the left and the right, of the height at the top and the bottom (I-74)."""
    decision = decide_crop(dark_page()[0], CROP)
    assert decision.box is not None
    for side, line, outwards, length in zip(decision.sides, decision.box, (-1, -1, 1, 1), (W, H, W, H), strict=True):
        assert side.edge is not None
        assert 0 <= outwards * (line - side.edge) - CROP.margin * length < 1, side.detail


def test_a_paper_edge_has_darker_or_more_coloured_surroundings() -> None:
    # The measures behind each cut: the page's paper just inside, the table, the board or the wood just outside.
    for make in (dark_page, page_on_its_cover_board, page_on_a_wooden_table):
        for side in decide_crop(make()[0], CROP).sides:
            assert side.reason is None and side.inside is not None and side.outside is not None
            assert abs(side.inside.light - side.outside.light) >= CROP.min_light_step, (make.__name__, side.detail)
            assert side.inside.texture <= CROP.max_inside_texture
            assert side.outside.texture <= CROP.max_outside_texture


def test_a_page_on_its_board_is_cut_at_the_page_and_not_at_the_board() -> None:
    decision = decide_crop(page_on_its_cover_board()[0], CROP)
    assert decision.box is not None
    # The board's outer edges (at 90, 220, 810, 1380) are passed over; the cut follows the page's edges with the margin.
    assert decision.box[0] > 90 and decision.box[1] > 220 and decision.box[2] < 810 and decision.box[3] < 1380


def test_a_cover_is_cut_at_its_board_and_not_at_the_table_below_it() -> None:
    decision = decide_crop(cover_above_the_floor()[0], CROP)
    assert decision.box is not None
    # The table's edge at 1400 is passed over: the cut follows the cover's bottom edge at 1250, with its margin.
    assert 1250 + CROP.margin * H <= decision.box[3] < 1400


def test_a_dense_page_filling_the_frame_keeps_every_line() -> None:
    photo = Image.new("RGB", (W, H), PAPER)
    text = lines(ImageDraw.Draw(photo), (90, 160, 810, 1440), INK, 40)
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
    decision = decide_crop(dark_page()[0], off)
    assert (decision.box, decision.fallback, decision.sides) == (None, CropFallback.OFF, ())
