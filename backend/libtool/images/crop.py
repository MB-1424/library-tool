"""The page crop (CLAUDE_V3.md 4.4; S-09; D-33 as proposed): Pillow only (Q2 (a)), axis-aligned and deterministic.

It returns a box around the page, widened by the margin, only when it is sure: a straight page edge on every side, a
page-like area and aspect, and no edge outside the box. Otherwise the photo stays whole and the reason is recorded, so
the crop never cuts anything printed that shows as an edge. When a page fills the frame, a dense block of evenly
spaced lines can read as the page and the box keeps that printed block and its margin, dropping only blank paper.
The analysis runs on a small grey copy of the photo, so its cost does not grow with the photo's size.
"""

import math
from dataclasses import dataclass
from enum import StrEnum

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from libtool.settings import CropSettings

# The method's fixed parts, which S-16 may measure: the analysis copy's long edge and smoothing; the band at the border
# that the 3x3 filters leave unfiltered and that the widening reaches; how far an edge may wander across its direction
# (about a degree of tilt over the page) and the gaps it may bridge along it, in analysis pixels; the turns, in degrees,
# tried to tell a tilted page (they only name the fallback reason).
ANALYSIS_EDGE = 384
SMOOTHING_RADIUS = 1.0
BORDER = 2
WANDER = 2
GAP = 3
TILT_DEGREES = tuple(sorted((d for d in range(-10, 11) if d), key=abs))
_SOBEL_X = (-1, 0, 1, -2, 0, 2, -1, 0, 1)  # responds to vertical edges
_SOBEL_Y = (-1, -2, -1, 0, 0, 0, 1, 2, 1)  # responds to horizontal edges


class CropFallback(StrEnum):
    """Why the photo stays whole."""

    OFF = "crop off"
    NO_EDGE = "no page edge"
    TILTED = "page tilted"
    AREA = "page area out of bounds"
    ASPECT = "page aspect out of bounds"
    CONTENT_OUTSIDE = "content outside the page"


@dataclass(frozen=True, slots=True)
class CropDecision:
    """The box to crop to, or the reason the photo stays whole; the detail names the side or the measured value."""

    box: tuple[int, int, int, int] | None  # left, top, right, bottom in the upright photo's pixels
    fallback: CropFallback | None
    detail: str


def decide_crop(image: Image.Image, settings: CropSettings) -> CropDecision:
    """Find the page in an upright RGB photo, or say why the photo stays whole."""
    if not settings.enabled:
        return CropDecision(None, CropFallback.OFF, "the crop setting is off")
    grey = _analysis_copy(image)
    width, height = grey.size
    vertical = _edges(grey, _SOBEL_X, settings.min_edge_contrast)
    horizontal = _edges(grey, _SOBEL_Y, settings.min_edge_contrast)
    columns = _widened(vertical, (1, 0)).transpose(Image.Transpose.TRANSPOSE).tobytes()
    rows = _widened(horizontal, (0, 1)).tobytes()
    column_runs, row_runs = round(settings.min_edge_length * height), round(settings.min_edge_length * width)
    found = {
        "left": _outermost(columns, height, range(BORDER, width // 2), column_runs),
        "right": _outermost(columns, height, range(width - 1 - BORDER, width // 2, -1), column_runs),
        "top": _outermost(rows, width, range(BORDER, height // 2), row_runs),
        "bottom": _outermost(rows, width, range(height - 1 - BORDER, height // 2, -1), row_runs),
    }
    missing = [side for side, at in found.items() if at < 0]
    if missing:
        tilt = _tilt(vertical, settings.min_edge_length)
        if tilt is not None:
            return CropDecision(None, CropFallback.TILTED, f"its sides run straight only when turned by {tilt} degrees")
        return CropDecision(None, CropFallback.NO_EDGE, f"none on the {', '.join(missing)}")
    left, right, top, bottom = found["left"], found["right"], found["top"], found["bottom"]
    # Scanning in from the border meets the widened edge on its outer side, so the page lies inside these lines.
    scale_x, scale_y = image.width / width, image.height / height
    page = (left * scale_x, top * scale_y, (right + 1) * scale_x, (bottom + 1) * scale_y)
    page_width, page_height = page[2] - page[0], page[3] - page[1]
    area = page_width * page_height / (image.width * image.height)
    if not settings.min_area <= area <= settings.max_area:
        bounds = f"{settings.min_area:g} to {settings.max_area:g}"
        return CropDecision(None, CropFallback.AREA, f"{area:.2f} of the photo, outside {bounds}")
    aspect = page_width / page_height
    if not settings.min_aspect <= aspect <= settings.max_aspect:
        bounds = f"{settings.min_aspect:g} to {settings.max_aspect:g}"
        return CropDecision(None, CropFallback.ASPECT, f"width over height {aspect:.2f}, outside {bounds}")
    margin_x, margin_y = settings.margin * page_width, settings.margin * page_height
    box = (
        max(0, math.floor(page[0] - margin_x)),
        max(0, math.floor(page[1] - margin_y)),
        min(image.width, math.ceil(page[2] + margin_x)),
        min(image.height, math.ceil(page[3] + margin_y)),
    )
    outside = _outside_share(vertical, horizontal, box, (scale_x, scale_y))
    if outside > settings.max_outside_edges:
        detail = f"edges on {outside:.4f} of the area outside the box, above {settings.max_outside_edges:g}"
        return CropDecision(None, CropFallback.CONTENT_OUTSIDE, detail)
    return CropDecision(box, None, f"page {area:.2f} of the photo, width over height {aspect:.2f}")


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


def _outside_share(
    vertical: Image.Image, horizontal: Image.Image, box: tuple[int, int, int, int], scale: tuple[float, float]
) -> float:
    """The share of the analysis copy outside the box, and two pixels beyond it, that shows edges."""
    edges = ImageChops.lighter(vertical, horizontal)
    width, height = edges.size
    left = max(BORDER, math.floor(box[0] / scale[0]) - 2)
    top = max(BORDER, math.floor(box[1] / scale[1]) - 2)
    right = min(width - BORDER, math.ceil(box[2] / scale[0]) + 2)
    bottom = min(height - BORDER, math.ceil(box[3] / scale[1]) + 2)
    ImageDraw.Draw(edges).rectangle((left, top, right - 1, bottom - 1), fill=0)
    outside_area = (width - 2 * BORDER) * (height - 2 * BORDER) - (right - left) * (bottom - top)
    return edges.histogram()[255] / outside_area if outside_area > 0 else 0.0
