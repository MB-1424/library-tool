"""S-09 AC-7 and AC-9: the eval photos normalized by role, as Claude would receive them, with the D-33 contact sheet.

Run on the Mac from backend/: `.venv/bin/python -X warn_default_encoding -m evals.image_check`. It reads the real photos
in eval/ and writes only into the gitignored eval/local/: the per-photo table (photos.csv) and the contact sheet
(contact_sheet.html with its images in contact_sheet/), all local (R-10). It prints sizes, tokens, bytes, times, the
sides cut and the reason each other side was not (the table adds each side's edge and the measures inside and outside
it), never image content; neither pytest nor CI runs it (4.14). Each photo must decode at the size macOS's sips reports,
keep its orientation, and normalize within its slot's target and 10 MB in base64; any other outcome is printed and makes
the exit status 1, never special-cased.
"""

import csv
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

from evals.contact_sheet import Entry, write_html, write_images
from libtool.images.crop import Side
from libtool.images.decode import decode_image
from libtool.images.errors import ImageError, ImageInvariantError
from libtool.images.normalize import (
    CLAUDE_MAX_BASE64_BYTES,
    ImageRole,
    NormalizedImage,
    normalize_decoded,
    slot_target,
)
from libtool.images.sizing import fits
from libtool.settings import ImageSettings, load_settings

BACKEND = Path(__file__).resolve().parents[1]
EVAL = BACKEND.parent / "eval"
LOCAL = EVAL / "local"  # gitignored (R-10)
SIPS = "/usr/bin/sips"  # macOS's own image tool: a decoder independent of Pillow and pillow-heif
ROLES = {"cover.jpg": ImageRole.COVER, "inner.jpg": ImageRole.TITLE_PAGE}  # and abstract*.jpg: abstract pages
COLUMNS = ("photo", "role", "source px", "source bytes", "sides cut", "sides not cut", "sent px", "tokens",
           "JPEG bytes", "base64 bytes", "thumb px", "decode ms", "total ms", "check")  # fmt: skip


def role_of(path: Path) -> ImageRole:
    if path.name in ROLES:
        return ROLES[path.name]
    if path.name.startswith("abstract"):
        return ImageRole.ABSTRACT_PAGE
    raise ValueError(f"{path.name}: no role for this file name")


def sips_size(path: Path) -> tuple[int, int]:
    """The pixel size sips reports for the file."""
    # A fixed argument list without a shell; the path comes from the glob over eval/.
    completed = subprocess.run(  # noqa: S603
        [SIPS, "-g", "pixelWidth", "-g", "pixelHeight", str(path)], capture_output=True, encoding="utf-8", check=True
    )
    values: dict[str, int] = {}
    for line in completed.stdout.splitlines():
        name, _, value = line.strip().partition(": ")
        if name in ("pixelWidth", "pixelHeight"):
            values[name] = int(value)
    return values["pixelWidth"], values["pixelHeight"]


def problems_of(result: NormalizedImage, sips: tuple[int, int], settings: ImageSettings) -> list[str]:
    """The checks of AC-7, made here on the result, independently of the pipeline's own checks."""
    target = slot_target(settings, result.role)
    problems = []
    if (result.source_width, result.source_height) != sips:
        problems.append(f"decoded {result.source_width}x{result.source_height}, sips {sips[0]}x{sips[1]}")
    if (result.image.width > result.image.height) != (sips[0] > sips[1]):
        problems.append("the orientation changed")
    if not fits(result.image.width, result.image.height, target.max_edge_px, target.max_visual_tokens):
        problems.append("outside the slot's target")
    if base64_bytes(result) > CLAUDE_MAX_BASE64_BYTES:
        problems.append("above 10 MB in base64")
    box = result.crop.box
    if box is not None and not (0 <= box[0] < box[2] <= result.source_width and 0 <= box[1] < box[3] <= sips[1]):
        problems.append("the crop box leaves the photo")
    return problems


def base64_bytes(result: NormalizedImage) -> int:
    return 4 * ((len(result.image.jpeg) + 2) // 3)


def sides_cut(result: NormalizedImage) -> str:
    crop = result.crop
    return " ".join(crop.cropped) if crop.box else f"none ({crop.fallback})"


def sides_not_cut(result: NormalizedImage) -> str:
    """Each side kept at the photo's border, with its reason."""
    return "; ".join(f"{side.side}: {side.reason}" for side in result.crop.sides if side.reason is not None)


def side_cells(result: NormalizedImage) -> list[str]:
    """Per side, for the table: its outcome, the edge that decided it and the measures inside and outside that edge."""
    return [f"{side.reason or 'cut'}: {side.detail}" for side in result.crop.sides] or [""] * len(Side)


def main() -> int:
    settings = load_settings(BACKEND / "settings.toml", None, {}).images
    sheet = LOCAL / "contact_sheet"
    sheet.mkdir(parents=True, exist_ok=True)
    rows: list[tuple[str, ...]] = []
    table: list[list[str]] = []  # the rows with each side's details, for photos.csv
    entries: list[Entry] = []
    by_role: dict[ImageRole, list[NormalizedImage]] = defaultdict(list)
    failed = 0
    for path in sorted(EVAL.glob("item*/*.jpg")):
        role, name = role_of(path), f"{path.parent.name}/{path.name}"
        try:
            started = time.perf_counter()
            decoded = decode_image(path.read_bytes(), settings.max_pixels)
            result = normalize_decoded(decoded, role, settings, decode_ms=(time.perf_counter() - started) * 1000)
        except (ImageError, ImageInvariantError) as error:
            failed += 1
            rows.append((name, role.value, *[""] * (len(COLUMNS) - 3), f"FAILED: {error}"))
            table.append([*rows[-1], *[""] * len(Side)])
            continue
        problems = problems_of(result, sips_size(path), settings)
        failed += bool(problems)
        by_role[role].append(result)
        files = write_images(sheet, f"{path.parent.name}_{path.stem}", decoded.image, result)
        entries.append(Entry(name, role.value, result, problems, files))
        rows.append((
            name, role.value, f"{result.source_width}x{result.source_height}", f"{result.source_bytes:,}",
            sides_cut(result), sides_not_cut(result), f"{result.image.width}x{result.image.height}",
            f"{result.visual_tokens:,}",
            f"{len(result.image.jpeg):,}", f"{base64_bytes(result):,}",
            f"{result.thumbnail.width}x{result.thumbnail.height}", f"{result.decode_ms:.0f}", f"{result.total_ms:.0f}",
            "; ".join(problems) or "ok",
        ))  # fmt: skip
        table.append([*rows[-1], *side_cells(result)])
    widths = [max(len(row[i]) for row in (COLUMNS, *rows)) for i in range(len(COLUMNS))]
    for row in (COLUMNS, *rows):
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths, strict=True)).rstrip())
    print()
    summary = [f"{role.value}: {_counts(by_role[role])}" for role in ImageRole]
    summary.append(f"all roles: {_counts([result for results in by_role.values() for result in results])}")
    summary.append(f"{len(rows)} photos, {len(rows) - failed} within every check, {failed} not")
    print("\n".join(summary))
    with (LOCAL / "photos.csv").open("w", encoding="utf-8", newline="") as written:
        csv.writer(written).writerows([[*COLUMNS, *Side], *table])
    write_html(LOCAL / "contact_sheet.html", entries, summary)
    print(f"\nWritten (gitignored): {LOCAL / 'contact_sheet.html'} and {LOCAL / 'photos.csv'}")
    return 1 if failed else 0


def _counts(results: list[NormalizedImage]) -> str:
    """Photos by the number of sides cut, the sides cut, the reasons for the sides not cut, and the mean time."""
    by_number = Counter(len(result.crop.cropped) for result in results)
    cut = Counter(side for result in results for side in result.crop.cropped)
    sides = {str(side): cut[side] for side in Side}
    reasons = Counter(str(side.reason) for result in results for side in result.crop.sides if side.reason)
    mean_ms = sum(result.total_ms for result in results) / len(results) if results else 0.0
    return (
        f"{len(results)} photos; by sides cut {dict(sorted(by_number.items()))}; cut {sides}; "
        f"not cut {dict(sorted(reasons.items()))}; {mean_ms:.0f} ms average"
    )


if __name__ == "__main__":
    sys.exit(main())
