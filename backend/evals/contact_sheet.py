"""The D-33 contact sheet (S-09 AC-9): one HTML page in the gitignored eval/local/ that shows, for every eval photo, the
original with its crop box and cut sides drawn (or the reason it stayed whole), each side's outcome, the exact JPEG that
would be sent to Claude and its thumbnail, grouped by item, with the numbers beside them. Everything it writes derives
from the real photos, so it stays on this Mac: never in git, a fixture, a log or a doc (R-10). It opens in any browser,
without a server.
"""

import html
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw

from libtool.images.crop import Side
from libtool.images.normalize import NormalizedImage

PREVIEW_EDGE = 900  # the original's preview: long edge in pixels
RED, ORANGE = (230, 0, 0), (255, 150, 0)
STYLE = """
body { font: 14px -apple-system, "Segoe UI", sans-serif; margin: 24px; color: #222; }
h2 { margin-top: 40px; border-bottom: 2px solid #ccc; }
.photo { display: flex; gap: 24px; align-items: flex-start; margin: 24px 0; padding-bottom: 24px;
  border-bottom: 1px solid #eee; }
.numbers { border-collapse: collapse; min-width: 300px; }
.numbers td { padding: 2px 8px; border-bottom: 1px solid #eee; vertical-align: top; }
.numbers td:first-child { color: #666; white-space: nowrap; }
figure { margin: 0; text-align: center; }
figure img { max-height: 560px; border: 1px solid #ccc; }
figcaption { color: #555; margin-top: 4px; max-width: 360px; }
.whole { color: #8a5300; font-weight: 600; }
.cropped { color: #0a6b2a; font-weight: 600; }
.failed { color: #b00020; font-weight: 600; }
.legend span { font-weight: 600; }
"""


@dataclass(frozen=True, slots=True)
class Entry:
    """One photo on the sheet: its name (itemNN/file.jpg), role, result, check problems and image files."""

    name: str
    role: str
    result: NormalizedImage
    problems: list[str]
    files: tuple[str, str, str]  # the original's preview, the sent JPEG, the thumbnail: paths beside the page


def write_images(folder: Path, stem: str, original: Image.Image, result: NormalizedImage) -> tuple[str, str, str]:
    """Write the original's preview with the crop drawn, and the exact sent JPEG and thumbnail bytes.

    The box sent is a thin red frame and each cut side a thick red line along it; the edge that kept a side at the
    border (its reason in the table) is an orange line across the photo.
    """
    scale = PREVIEW_EDGE / max(original.size)
    size = (round(original.width * scale), round(original.height * scale))
    preview = original.resize(size, Image.Resampling.LANCZOS, reducing_gap=2.0)
    draw = ImageDraw.Draw(preview)
    for side in result.crop.sides:
        if side.reason is not None and side.edge is not None:
            at = round(side.edge * scale)
            vertical = side.side in (Side.LEFT, Side.RIGHT)
            draw.line((at, 0, at, size[1]) if vertical else (0, at, size[0], at), fill=ORANGE, width=3)
    if result.crop.box is not None:
        left, top, right, bottom = (round(value * scale) for value in result.crop.box)
        draw.rectangle((left, top, right - 1, bottom - 1), outline=RED, width=2)
        lines = {Side.LEFT: (left, top, left, bottom), Side.TOP: (left, top, right, top)}
        lines |= {Side.RIGHT: (right - 1, top, right - 1, bottom), Side.BOTTOM: (left, bottom - 1, right, bottom - 1)}
        for cut in result.crop.cropped:
            draw.line(lines[cut], fill=RED, width=10)
    names = (f"{stem}_original.jpg", f"{stem}_sent.jpg", f"{stem}_thumbnail.jpg")
    preview.save(folder / names[0], "JPEG", quality=85)
    (folder / names[1]).write_bytes(result.image.jpeg)
    (folder / names[2]).write_bytes(result.thumbnail.jpeg)
    return (f"{folder.name}/{names[0]}", f"{folder.name}/{names[1]}", f"{folder.name}/{names[2]}")


def write_html(path: Path, entries: list[Entry], summary: list[str]) -> None:
    """Write the page: the summary lines first, then each item's photos."""
    parts = [
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">',
        f"<title>S-09 contact sheet</title><style>{STYLE}</style></head><body>",
        "<h1>S-09 contact sheet: what Claude would receive</h1>",
        "<p>Local only: every image here comes from the eval photos (R-10). Click an image to open it at full size."
        "</p>",
        '<p class="legend">Each side is decided on its own: it is cut only at a verified page edge (the page\'s own'
        ' surface just inside, a different surface just outside). <span style="color:#e60000">Thick red line</span>:'
        " a side cut, at that edge plus the margin. Thin red frame: the box sent to Claude; a side without a thick"
        ' line keeps the photo\'s own border. <span style="color:#e69500">Orange line</span>: the edge that kept a'
        " side, for the reason in its table, with the measures just inside and outside it. No red: the photo is sent"
        " whole, for the reason shown.</p>",
        "<ul>" + "".join(f"<li>{html.escape(line)}</li>" for line in summary) + "</ul>",
    ]
    item = None
    for entry in entries:
        if entry.name.split("/")[0] != item:
            item = entry.name.split("/")[0]
            parts.append(f"<h2>{html.escape(item)}</h2>")
        parts.append(_photo(entry))
    parts.append("</body></html>\n")
    path.write_text("\n".join(parts), encoding="utf-8")


def _photo(entry: Entry) -> str:
    result, crop = entry.result, entry.result.crop
    if crop.box is None:
        reason = html.escape(str(crop.fallback))
        crop_text = f'<span class="whole">whole photo: {reason}</span> ({html.escape(crop.detail)})'
    else:
        left, top, right, bottom = crop.box
        cut = html.escape(", ".join(crop.cropped))
        crop_text = f'<span class="cropped">cut on the {cut}</span>: {right - left}x{bottom - top} at ({left}, {top}); '
        crop_text += html.escape(crop.detail)
    sides = "<br>".join(
        f"{html.escape(side.side)}: "
        + (
            '<span class="cropped">cut</span>'
            if side.reason is None
            else f'<span class="whole">{html.escape(side.reason)}</span>'
        )
        + f" ({html.escape(side.detail)})"
        for side in crop.sides
    )
    check = "; ".join(entry.problems)
    rows = [
        ("role", html.escape(entry.role)),
        ("original", f"{result.source_width}x{result.source_height}, {result.source_bytes:,} bytes"),
        ("crop", crop_text),
        ("sides", sides or "none decided (the crop is off)"),
        ("sent", f"{result.image.width}x{result.image.height}, {result.visual_tokens:,} visual tokens"),
        ("JPEG", f"{len(result.image.jpeg):,} bytes ({4 * ((len(result.image.jpeg) + 2) // 3):,} in base64)"),
        ("thumbnail", f"{result.thumbnail.width}x{result.thumbnail.height}, {len(result.thumbnail.jpeg):,} bytes"),
        ("time", f"decode {result.decode_ms:.0f} ms, total {result.total_ms:.0f} ms"),
        ("check", f'<span class="failed">{html.escape(check)}</span>' if check else "ok"),
    ]
    table = "".join(f"<tr><td>{label}</td><td>{value}</td></tr>" for label, value in rows)
    original, sent, thumbnail = (html.escape(file) for file in entry.files)
    caption = "original, the crop drawn in red" if crop.box is not None else "original: sent whole"
    return (
        f'<div class="photo"><div><h3>{html.escape(entry.name)}</h3><table class="numbers">{table}</table></div>'
        f'<figure><a href="{original}"><img src="{original}" loading="lazy" alt="original"></a>'
        f"<figcaption>{caption}</figcaption></figure>"
        f'<figure><a href="{sent}"><img src="{sent}" loading="lazy" alt="sent"></a>'
        f"<figcaption>the exact JPEG sent, {result.image.width}x{result.image.height}</figcaption></figure>"
        f'<figure><img src="{thumbnail}" loading="lazy" alt="thumbnail">'
        "<figcaption>thumbnail</figcaption></figure></div>"
    )
