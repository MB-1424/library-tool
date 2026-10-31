"""The page crop (CLAUDE_V3.md 4.4; S-09; D-33 as proposed, per side, verified edges by the owner's review): Pillow
only (Q2 (a)), axis-aligned and deterministic.

Each side of the photo is decided on its own (`[DOC r15]`) by asking whether its straight edge is a real page edge
(`[DOC r16]`): scanning in from the border, each straight edge found is measured on both sides, and the side is cut
at the first one that has the page's own surface just inside (plain, and on a paper page as light as its paper) and a
different surface just outside (on paper: darker or more coloured), whatever lies further out. A line with the same
surface on both sides (a printed rule, a line of text, a white facing page across the gutter), with texture just
outside it (which may be print), or with a page-like surface beyond it is not a page edge: the scan stops there and
the side keeps the photo's own border. Nothing printed is cut: print shows as texture beyond a line or as page on its
far side. With no verified side the photo stays whole, with the reason; every side records its outcome and the
measures behind it. The analysis runs on a small copy of the photo, so its cost does not grow with the photo's size.
"""

import math
from dataclasses import dataclass
from enum import StrEnum

from PIL import Image, ImageChops, ImageFilter, ImageStat

from libtool.settings import CropSettings

# The method's fixed parts, which S-16 may measure: the analysis copy's long edge and smoothing; the band at the border
# that the 3x3 filters leave unfiltered and that the widening reaches; how far an edge may wander across its direction
# (about a degree of tilt over the page) and the gaps it may bridge along it, in analysis pixels; how deep in from the
# border a page edge may lie, as a share of the photo's width or height; the width of the band measured on each side
# of an edge, in analysis pixels; the turns, in degrees, tried to tell a tilted page (they only name the fallback).
ANALYSIS_EDGE = 384
SMOOTHING_RADIUS = 1.0
BORDER = 2
WANDER = 2
GAP = 3
EDGE_DEPTH = 0.25
BAND = 6
TILT_DEGREES = tuple(sorted((d for d in range(-10, 11) if d), key=abs))
_SOBEL_X = (-1, 0, 1, -2, 0, 2, -1, 0, 1)  # responds to vertical edges
_SOBEL_Y = (-1, -2, -1, 0, 0, 0, 1, 2, 1)  # responds to horizontal edges


class Side(StrEnum):
    """A side of the upright photo, in the crop box's order."""

    LEFT = "left"
    TOP = "top"
    RIGHT = "right"
    BOTTOM = "bottom"


class SideReason(StrEnum):
    """Why a side keeps the photo's own border."""

    NO_EDGE = "no clear edge"
    SAME = "same surface on both sides"
    TEXTURE_BEYOND = "texture beyond the edge"
    PAGE_BEYOND = "page-like surface beyond"
    UNVERIFIED = "no verified page edge"
    AT_BORDER = "edge at the photo's border"


class CropFallback(StrEnum):
    """Why the whole photo is sent."""

    OFF = "crop off"
    NO_SIDE = "no side to crop"
    TILTED = "page tilted"


@dataclass(frozen=True, slots=True)
class Band:
    """A band beside an edge: its median grey level and colour (red and blue each minus green) and its texture."""

    light: int
    red: int
    blue: int
    texture: float  # the share of its pixels on an edge

    @property
    def chroma(self) -> int:
        """How coloured the band is: the largest difference between its median channels."""
        return max(abs(self.red), abs(self.blue), abs(self.red - self.blue))

    def __str__(self) -> str:
        return f"light {self.light}, colour {self.red:+d}/{self.blue:+d}, texture {self.texture:.2f}"


@dataclass(frozen=True, slots=True)
class SideDecision:
    """One side: cut (no reason) or kept at the photo's border for the reason, with the edge that decided it."""

    side: Side
    reason: SideReason | None
    edge: int | None  # that edge's outer line, in the upright photo's pixels; None: no edge decided
    inside: Band | None  # just inside that edge (toward the photo's centre)
    outside: Band | None  # just outside it
    detail: str


@dataclass(frozen=True, slots=True)
class CropDecision:
    """The box to crop to, or the reason the photo stays whole; with each side's outcome unless the crop is off."""

    box: tuple[int, int, int, int] | None  # left, top, right, bottom in the upright photo's pixels
    fallback: CropFallback | None
    sides: tuple[SideDecision, ...]  # left, top, right, bottom
    detail: str

    @property
    def cropped(self) -> tuple[Side, ...]:
        """The sides cut, in the box's order."""
        return tuple(decision.side for decision in self.sides if decision.reason is None)


@dataclass(frozen=True, slots=True)
class _Maps:
    """The analysis copy with its edge maps and the page's own surface."""

    rgb: Image.Image
    grey: Image.Image
    edges: Image.Image  # vertical and horizontal edges together
    page: Band  # the photo's middle third


def decide_crop(image: Image.Image, settings: CropSettings) -> CropDecision:
    """Decide each side of an upright RGB photo, or say why the photo stays whole."""
    if not settings.enabled:
        return CropDecision(None, CropFallback.OFF, (), "the crop setting is off")
    return _decide(_analysis_copy(image), image.size, settings)


def _decide(rgb: Image.Image, size: tuple[int, int], settings: CropSettings) -> CropDecision:
    grey = rgb.convert("L")
    width, height = grey.size
    vertical = _edges(grey, _SOBEL_X, settings.min_edge_contrast)
    horizontal = _edges(grey, _SOBEL_Y, settings.min_edge_contrast)
    edges = ImageChops.lighter(vertical, horizontal)
    maps = _Maps(rgb, grey, edges, _page_surface(rgb, grey, edges))
    columns = _widened(vertical, (1, 0)).transpose(Image.Transpose.TRANSPOSE).tobytes()
    rows = _widened(horizontal, (0, 1)).tobytes()
    column_runs, row_runs = round(settings.min_edge_length * height), round(settings.min_edge_length * width)
    depth_x, depth_y = round(EDGE_DEPTH * width), round(EDGE_DEPTH * height)
    scans = (
        (Side.LEFT, columns, height, range(BORDER, width // 2), depth_x, column_runs),
        (Side.TOP, rows, width, range(BORDER, height // 2), depth_y, row_runs),
        (Side.RIGHT, columns, height, range(width - 1 - BORDER, width // 2, -1), depth_x, column_runs),
        (Side.BOTTOM, rows, width, range(height - 1 - BORDER, height // 2, -1), depth_y, row_runs),
    )
    sides, lines = [], []
    for side, side_lines, length, indices, depth, run in scans:
        decision, line = _side(side, _candidates(side_lines, length, indices, depth, run), maps, size, settings)
        sides.append(decision)
        lines.append(line)
    if all(line is None for line in lines):
        if all(decision.reason is SideReason.NO_EDGE for decision in sides):
            tilt = _tilt(vertical, settings.min_edge_length)
            if tilt is not None:
                detail = f"its sides run straight only when turned by {tilt} degrees"
                return CropDecision(None, CropFallback.TILTED, tuple(sides), detail)
        return CropDecision(None, CropFallback.NO_SIDE, tuple(sides), "no side shows a verified page edge")
    left, top, right, bottom = lines
    box = (
        0 if left is None else left,
        0 if top is None else top,
        size[0] if right is None else right,
        size[1] if bottom is None else bottom,
    )
    kept = (box[2] - box[0]) * (box[3] - box[1]) / (size[0] * size[1])
    return CropDecision(box, None, tuple(sides), f"kept {kept:.2f} of the photo")


def _side(
    side: Side,
    candidates: list[tuple[int, int, int, int]],
    maps: _Maps,
    size: tuple[int, int],
    settings: CropSettings,
) -> tuple[SideDecision, int | None]:
    """One side's outcome and its cut line: the first straight edge, scanning in from the border, verified as a page
    edge; the scan stops at the first edge that rules a cut out, and goes on only past an edge with neither the page
    inside nor a page-like surface outside (the far edge of a cover's rim, a book block, a strip of table)."""
    paper = maps.page.light >= settings.min_paper_light
    for outer, inner, start, stop in candidates:
        edge = _photo_position(side, outer, maps.grey.size, size)
        outside, inside = _bands(side, outer, inner, start, stop, maps)
        if outside is None or inside is None:
            return _kept(side, SideReason.AT_BORDER, edge, inside, outside, "no room beyond it to measure"), None
        measures = f"inside {inside}; outside {outside}"
        if outside.texture > settings.max_outside_texture:
            return _kept(side, SideReason.TEXTURE_BEYOND, edge, inside, outside, measures), None
        step, colour = abs(outside.light - inside.light), _colour_distance(outside, inside)
        if step < settings.min_light_step and colour < settings.min_colour_step:
            return _kept(side, SideReason.SAME, edge, inside, outside, measures), None
        if _page_inside(inside, outside, maps.page, paper, settings):
            darker = inside.light - outside.light >= settings.min_light_step
            if paper and not (darker or outside.chroma - inside.chroma >= settings.min_colour_step):
                # Neither darker nor more coloured than the paper: a facing page or a white surface, never cut.
                return _kept(side, SideReason.PAGE_BEYOND, edge, inside, outside, measures), None
            line = _cut_line(side, edge, size, settings.margin)
            if line is None:
                detail = f"its margin reaches the border; {measures}"
                return _kept(side, SideReason.AT_BORDER, edge, inside, outside, detail), None
            detail = f"edge at {edge} px, cut at {line} px; {measures}"
            return SideDecision(side, None, edge, inside, outside, detail), line
        if _page_like(outside, maps.page, paper, settings):
            return _kept(side, SideReason.PAGE_BEYOND, edge, inside, outside, measures), None
    if candidates:
        return _kept(side, SideReason.UNVERIFIED, None, None, None, "none in the outer quarter verified"), None
    detail = f"no unbroken straight edge over {settings.min_edge_length:g} in the outer quarter"
    return _kept(side, SideReason.NO_EDGE, None, None, None, detail), None


def _kept(
    side: Side, reason: SideReason, edge: int | None, inside: Band | None, outside: Band | None, detail: str
) -> SideDecision:
    where = f"edge at {edge} px; " if edge is not None else ""
    return SideDecision(side, reason, edge, inside, outside, where + detail)


def _page_inside(inside: Band, outside: Band, page: Band, paper: bool, settings: CropSettings) -> bool:
    """Whether the band inside an edge is the page's own surface: plain, and on paper as light as the paper (within
    the tolerance); on a cover board, closer to the board than the outside is (its glare can be far lighter)."""
    if inside.texture > settings.max_inside_texture:
        return False
    if paper:
        return inside.light >= page.light - settings.paper_tolerance
    return abs(inside.light - page.light) < abs(outside.light - page.light)


def _page_like(band: Band, page: Band, paper: bool, settings: CropSettings) -> bool:
    """Whether a band beyond an edge looks like the page itself: on paper, about as light as the paper or lighter; on a
    board, the board's own surface."""
    if paper:
        return band.light >= page.light - settings.min_light_step
    close = abs(band.light - page.light) < settings.min_light_step
    return close and _colour_distance(band, page) < settings.min_colour_step


def _colour_distance(first: Band, second: Band) -> int:
    return max(abs(first.red - second.red), abs(first.blue - second.blue))


def _candidates(lines: bytes, length: int, indices: range, depth: int, run: int) -> list[tuple[int, int, int, int]]:
    """The straight edges along a side, from its border inward: each band of consecutive lines holding an unbroken edge
    of at least `run` pixels whose outer line lies within `depth` lines of the photo's border (the band is followed to
    its end beyond that, so it is measured beside it), as (outer line, inner line, start, stop), measured along the
    outer line's run, the line a cut would follow."""
    found: list[tuple[int, int, int, int]] = []
    current: list[int] | None = None
    border = indices.start - BORDER if indices.step > 0 else indices.start + BORDER  # the photo's own edge line
    for index in indices:
        if current is None and abs(index - border) >= depth:
            break
        longest, start = _longest_run(lines[index * length : (index + 1) * length])
        if longest >= run:
            if current is None:
                current = [index, index, start, start + longest]
            else:
                current[1] = index
        elif current is not None:
            found.append((current[0], current[1], current[2], current[3]))
            current = None
    if current is not None:
        found.append((current[0], current[1], current[2], current[3]))
    return found


def _bands(side: Side, outer: int, inner: int, start: int, stop: int, maps: _Maps) -> tuple[Band | None, Band | None]:
    """The bands just outside and just inside an edge, along its run; None where fewer than two lines fit."""
    width, height = maps.grey.size
    limit = width if side in (Side.LEFT, Side.RIGHT) else height
    if side in (Side.LEFT, Side.TOP):
        outside, inside = (max(0, outer - BAND), outer), (inner + 1, min(limit, inner + 1 + BAND))
    else:
        outside, inside = (outer + 1, min(limit, outer + 1 + BAND)), (max(0, inner - BAND), inner)
    measured = []
    for low, high in (outside, inside):
        box = (low, start, high, stop) if side in (Side.LEFT, Side.RIGHT) else (start, low, stop, high)
        measured.append(_measure(maps, box) if box[2] - box[0] >= 2 and box[3] - box[1] >= 2 else None)
    return measured[0], measured[1]


def _measure(maps: _Maps, box: tuple[int, int, int, int]) -> Band:
    light = ImageStat.Stat(maps.grey.crop(box)).median[0]
    red, green, blue = ImageStat.Stat(maps.rgb.crop(box)).median
    texture = maps.edges.crop(box).histogram()[255] / ((box[2] - box[0]) * (box[3] - box[1]))
    return Band(int(light), int(red - green), int(blue - green), texture)


def _page_surface(rgb: Image.Image, grey: Image.Image, edges: Image.Image) -> Band:
    """The page's own surface: the medians of the photo's middle third, which the page fills (its paper, the lines of
    print being the lesser part, or a cover's board)."""
    width, height = grey.size
    box = (width // 3, height // 3, max(width // 3 + 1, 2 * width // 3), max(height // 3 + 1, 2 * height // 3))
    return _measure(_Maps(rgb, grey, edges, Band(0, 0, 0, 0.0)), box)


def _photo_position(side: Side, outer: int, analysis: tuple[int, int], size: tuple[int, int]) -> int:
    """An edge's outer line in the photo's pixels: the page lies inside it."""
    if side is Side.LEFT:
        return round(outer * size[0] / analysis[0])
    if side is Side.TOP:
        return round(outer * size[1] / analysis[1])
    if side is Side.RIGHT:
        return round((outer + 1) * size[0] / analysis[0])
    return round((outer + 1) * size[1] / analysis[1])


def _cut_line(side: Side, edge: int, size: tuple[int, int], margin: float) -> int | None:
    """The edge widened by the margin (a share of the photo's width or height); None when that reaches the border."""
    if side is Side.LEFT:
        line = math.floor(edge - margin * size[0])
        return line if line > 0 else None
    if side is Side.TOP:
        line = math.floor(edge - margin * size[1])
        return line if line > 0 else None
    if side is Side.RIGHT:
        line = math.ceil(edge + margin * size[0])
        return line if line < size[0] else None
    line = math.ceil(edge + margin * size[1])
    return line if line < size[1] else None


def _analysis_copy(image: Image.Image) -> Image.Image:
    """A small, smoothed RGB copy: the long edge at most ANALYSIS_EDGE pixels, never enlarged."""
    scale = min(1.0, ANALYSIS_EDGE / max(image.size))
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    small = image.convert("RGB")
    if size != small.size:
        small = small.resize(size, Image.Resampling.BOX)
    return small.filter(ImageFilter.GaussianBlur(SMOOTHING_RADIUS))


def _edges(grey: Image.Image, kernel: tuple[int, ...], contrast: int) -> Image.Image:
    """Where the grey level steps by at least `contrast` levels across the kernel's direction, widened by a pixel."""
    # Sobel's weights sum to 4 on each side, so dividing by 4 makes a clean step of c levels read about c.
    signed = grey.filter(ImageFilter.Kernel((3, 3), kernel, scale=4, offset=128))
    strength = ImageChops.difference(signed, Image.new("L", grey.size, 128))
    edges = strength.point(lambda value: 255 if value >= contrast else 0).filter(ImageFilter.MaxFilter(3))
    cleared = Image.new("L", grey.size, 0)
    inner = (BORDER, BORDER, grey.width - BORDER, grey.height - BORDER)
    cleared.paste(edges.crop(inner), inner[:2])
    return cleared


def _widened(edges: Image.Image, step: tuple[int, int]) -> Image.Image:
    """The edge map widened by WANDER pixels along `step`, so a slightly tilted edge stays in one band."""
    widened = edges
    for distance in range(1, WANDER + 1):
        for sign in (1, -1):
            # offset() wraps around, but the cleared border band is wider than WANDER, so only zeros wrap.
            shifted = ImageChops.offset(edges, sign * distance * step[0], sign * distance * step[1])
            widened = ImageChops.lighter(widened, shifted)
    return widened


def _longest_run(line: bytes) -> tuple[int, int]:
    """The longest stretch of edge along a line and where it starts, bridging gaps of up to GAP pixels (text lines
    leave wider gaps)."""
    best = (0, 0)
    current = start = 0
    pending = GAP + 1
    for index, value in enumerate(line):
        if value:
            if current and pending <= GAP:
                current += pending + 1
            else:
                current, start = 1, index
            pending = 0
            if current > best[0]:
                best = (current, start)
        else:
            pending += 1
    return best


def _tilt(vertical: Image.Image, length: float) -> int | None:
    """The turn, in degrees, that best shows both sides of the page as long vertical edges; None: not a tilted page."""
    half, best, best_share = vertical.width // 2, None, length
    for degrees in TILT_DEGREES:
        turned = vertical.rotate(degrees, resample=Image.Resampling.NEAREST, fillcolor=0)
        shares = [value / 255 for value in turned.resize((vertical.width, 1), Image.Resampling.BOX).tobytes()]
        share = min(max(shares[BORDER:half]), max(shares[half : vertical.width - BORDER]))
        if share >= best_share:
            best, best_share = abs(degrees), share
    return best
