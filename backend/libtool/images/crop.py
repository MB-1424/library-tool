"""The page crop (CLAUDE_V3.md 4.4; S-09; D-33 as proposed, per side by the owner's review): Pillow only (Q2 (a)),
axis-aligned and deterministic.

Each side of the photo is decided on its own (`[DOC r15]`): it is cut, widened by the margin, only when a straight page
edge shows on that side and nothing that shows as an edge lies in the strip the cut would remove; any other side keeps
the photo's own border. On an open book the binding side is lifted and curved, so it keeps the border whichever side it
is on, while the clear outer edges are cut. With no side to cut the photo stays whole, with the reason, and every side
records its outcome. Where a page edge is outside the frame, a long line of print can read as the edge: the cut then
keeps that line and its margin, dropping only blank paper. The analysis runs on a small grey copy of the photo, so its
cost does not grow with the photo's size.
"""

import math
from dataclasses import dataclass
from enum import StrEnum

from PIL import Image, ImageChops, ImageFilter

from libtool.settings import CropSettings

# The method's fixed parts, which S-16 may measure: the analysis copy's long edge and smoothing; the band at the border
# that the 3x3 filters leave unfiltered and that the widening reaches; how far an edge may wander across its direction
# (about a degree of tilt over the page) and the gaps it may bridge along it, in analysis pixels; the band next to the
# cut line left out of the strip it removes (as round 3's box check did); the turns, in degrees, tried to tell a tilted
# page (they only name the fallback reason).
ANALYSIS_EDGE = 384
SMOOTHING_RADIUS = 1.0
BORDER = 2
WANDER = 2
GAP = 3
SLACK = 2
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
    CONTENT_BEYOND = "content beyond the edge"
    AT_BORDER = "edge at the photo's border"


class CropFallback(StrEnum):
    """Why the whole photo is sent."""

    OFF = "crop off"
    NO_SIDE = "no side to crop"
    TILTED = "page tilted"


@dataclass(frozen=True, slots=True)
class SideDecision:
    """One side: cut (no reason) or kept at the photo's border for the reason; the detail gives the measured values."""

    side: Side
    reason: SideReason | None
    edge: int | None  # the page edge found on this side, in the upright photo's pixels; None: none found
    beyond: float | None  # the share of the strip the cut would remove that shows edges; None: no strip to check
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


def decide_crop(image: Image.Image, settings: CropSettings) -> CropDecision:
    """Decide each side of an upright RGB photo, or say why the photo stays whole."""
    if not settings.enabled:
        return CropDecision(None, CropFallback.OFF, (), "the crop setting is off")
    return _decide(_analysis_copy(image), image.size, settings)


def _decide(grey: Image.Image, size: tuple[int, int], settings: CropSettings) -> CropDecision:
    width, height = grey.size
    vertical = _edges(grey, _SOBEL_X, settings.min_edge_contrast)
    horizontal = _edges(grey, _SOBEL_Y, settings.min_edge_contrast)
    columns = _widened(vertical, (1, 0)).transpose(Image.Transpose.TRANSPOSE).tobytes()
    rows = _widened(horizontal, (0, 1)).tobytes()
    column_runs, row_runs = round(settings.min_edge_length * height), round(settings.min_edge_length * width)
    found = (
        _outermost(columns, height, range(BORDER, width // 2), column_runs),
        _outermost(rows, width, range(BORDER, height // 2), row_runs),
        _outermost(columns, height, range(width - 1 - BORDER, width // 2, -1), column_runs),
        _outermost(rows, width, range(height - 1 - BORDER, height // 2, -1), row_runs),
    )
    # Scanning in from the border meets the widened edge on its outer side, so the page lies inside these lines; a side
    # without an edge counts from the photo's border. The margin is a share of the page so found.
    scale_x, scale_y = size[0] / width, size[1] / height
    left, top, right, bottom = found
    page = (
        left * scale_x if left >= 0 else 0.0,
        top * scale_y if top >= 0 else 0.0,
        (right + 1) * scale_x if right >= 0 else float(size[0]),
        (bottom + 1) * scale_y if bottom >= 0 else float(size[1]),
    )
    margin_x, margin_y = settings.margin * (page[2] - page[0]), settings.margin * (page[3] - page[1])
    lines = (
        math.floor(page[0] - margin_x),
        math.floor(page[1] - margin_y),
        math.ceil(page[2] + margin_x),
        math.ceil(page[3] + margin_y),
    )
    # The strip each cut would remove, in analysis pixels, short of the band next to its line.
    strips = (
        (BORDER, BORDER, math.floor(lines[0] / scale_x) - SLACK, height - BORDER),
        (BORDER, BORDER, width - BORDER, math.floor(lines[1] / scale_y) - SLACK),
        (math.ceil(lines[2] / scale_x) + SLACK, BORDER, width - BORDER, height - BORDER),
        (BORDER, math.ceil(lines[3] / scale_y) + SLACK, width - BORDER, height - BORDER),
    )
    edges = ImageChops.lighter(vertical, horizontal)
    sides = tuple(
        _side(side, at >= 0, round(page[index]), lines[index], strips[index], edges, settings)
        for index, (side, at) in enumerate(zip(Side, found, strict=True))
    )
    cut = [decision.reason is None for decision in sides]
    if not any(cut):
        if all(at < 0 for at in found):
            tilt = _tilt(vertical, settings.min_edge_length)
            if tilt is not None:
                detail = f"its sides run straight only when turned by {tilt} degrees"
                return CropDecision(None, CropFallback.TILTED, sides, detail)
        return CropDecision(None, CropFallback.NO_SIDE, sides, "no side shows a clear edge with nothing beyond it")
    box = (
        lines[0] if cut[0] else 0,
        lines[1] if cut[1] else 0,
        lines[2] if cut[2] else size[0],
        lines[3] if cut[3] else size[1],
    )
    kept = (box[2] - box[0]) * (box[3] - box[1]) / (size[0] * size[1])
    return CropDecision(box, None, sides, f"kept {kept:.2f} of the photo")


def _side(
    side: Side,
    found: bool,
    edge: int,
    line: int,
    strip: tuple[int, int, int, int],
    edges: Image.Image,
    settings: CropSettings,
) -> SideDecision:
    """One side's outcome: no edge, an edge too near the border to check beyond it, content beyond it, or the cut."""
    if not found:
        detail = f"no unbroken straight edge over {settings.min_edge_length:g} of the side"
        return SideDecision(side, SideReason.NO_EDGE, None, None, detail)
    if strip[2] <= strip[0] or strip[3] <= strip[1]:
        return SideDecision(
            side, SideReason.AT_BORDER, edge, None, f"edge at {edge} px, its margin past the checked border"
        )
    share = edges.crop(strip).histogram()[255] / ((strip[2] - strip[0]) * (strip[3] - strip[1]))
    if share > settings.max_edges_beyond:
        detail = f"edge at {edge} px; edges on {share:.4f} of the strip beyond, above {settings.max_edges_beyond:g}"
        return SideDecision(side, SideReason.CONTENT_BEYOND, edge, share, detail)
    return SideDecision(side, None, edge, share, f"edge at {edge} px, cut at {line} px; edges on {share:.4f} beyond")


def _analysis_copy(image: Image.Image) -> Image.Image:
    """A small, smoothed grey copy: the long edge at most ANALYSIS_EDGE pixels, never enlarged."""
    scale = min(1.0, ANALYSIS_EDGE / max(image.size))
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    grey = image.convert("L")
    if size != grey.size:
        grey = grey.resize(size, Image.Resampling.BOX)
    return grey.filter(ImageFilter.GaussianBlur(SMOOTHING_RADIUS))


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


def _outermost(lines: bytes, length: int, indices: range, run: int) -> int:
    """The first line, scanning in from the photo's border, holding an unbroken edge of at least `run` pixels; -1: none.

    `lines` holds the lines one after another, each `length` pixels long.
    """
    return next((i for i in indices if _longest_run(lines[i * length : (i + 1) * length]) >= run), -1)


def _longest_run(line: bytes) -> int:
    """The longest stretch of edge along a line, bridging gaps of up to GAP pixels (text lines leave wider gaps)."""
    best = current = 0
    pending = GAP + 1
    for value in line:
        if value:
            current = current + pending + 1 if current and pending <= GAP else 1
            pending = 0
            best = max(best, current)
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
