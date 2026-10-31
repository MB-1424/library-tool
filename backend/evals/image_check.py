"""S-09 AC-7: the eval photos normalized by role, as Claude would receive them; prints sizes, tokens, bytes and times.

Run on the Mac from backend/: `.venv/bin/python -X warn_default_encoding -m evals.image_check`. It reads the real
photos in eval/ and writes nothing; neither pytest nor CI runs it (4.14), and it prints no image content (R-10). Each
photo must decode at the size macOS's sips reports, keep its orientation, and normalize within its slot's target and
10 MB in base64; any other outcome is printed and makes the exit status 1, never special-cased. S-09's round 2 has no
page crop, so every photo is sent whole.
"""

import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

from libtool.images.errors import ImageError, ImageInvariantError
from libtool.images.normalize import CLAUDE_MAX_BASE64_BYTES, ImageRole, NormalizedImage, normalize_image, slot_target
from libtool.images.sizing import fits
from libtool.settings import ImageSettings, load_settings

BACKEND = Path(__file__).resolve().parents[1]
EVAL = BACKEND.parent / "eval"
SIPS = "/usr/bin/sips"  # macOS's own image tool: a decoder independent of Pillow and pillow-heif
ROLES = {"cover.jpg": ImageRole.COVER, "inner.jpg": ImageRole.TITLE_PAGE}  # and abstract*.jpg: abstract pages
COLUMNS = (
    "photo",
    "role",
    "source px",
    "source bytes",
    "crop",
    "sent px",
    "tokens",
    "JPEG bytes",
    "base64 bytes",
    "thumb px",
    "decode ms",
    "total ms",
    "check",
)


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
    return problems


def base64_bytes(result: NormalizedImage) -> int:
    return 4 * ((len(result.image.jpeg) + 2) // 3)


def main() -> int:
    settings = load_settings(BACKEND / "settings.toml", None, {}).images
    rows: list[tuple[str, ...]] = []
    by_role: dict[ImageRole, list[NormalizedImage]] = defaultdict(list)
    failed = 0
    for path in sorted(EVAL.glob("item*/*.jpg")):
        role, name = role_of(path), f"{path.parent.name}/{path.name}"
        try:
            result = normalize_image(path.read_bytes(), role, settings)
        except (ImageError, ImageInvariantError) as error:
            failed += 1
            rows.append((name, role.value, *[""] * (len(COLUMNS) - 3), f"FAILED: {error}"))
            continue
        problems = problems_of(result, sips_size(path), settings)
        failed += bool(problems)
        by_role[role].append(result)
        rows.append(
            (
                name,
                role.value,
                f"{result.source_width}x{result.source_height}",
                f"{result.source_bytes:,}",
                "whole photo",
                f"{result.image.width}x{result.image.height}",
                f"{result.visual_tokens:,}",
                f"{len(result.image.jpeg):,}",
                f"{base64_bytes(result):,}",
                f"{result.thumbnail.width}x{result.thumbnail.height}",
                f"{result.decode_ms:.0f}",
                f"{result.total_ms:.0f}",
                "; ".join(problems) or "ok",
            )
        )
    widths = [max(len(row[i]) for row in (COLUMNS, *rows)) for i in range(len(COLUMNS))]
    for row in (COLUMNS, *rows):
        print("  ".join(cell.ljust(width) for cell, width in zip(row, widths, strict=True)).rstrip())
    print()
    for role in ImageRole:
        results = by_role[role]
        sizes = Counter(f"{r.image.width}x{r.image.height} at {r.visual_tokens:,} tokens" for r in results)
        jpeg = sorted(len(r.image.jpeg) for r in results)
        mean_ms = sum(r.total_ms for r in results) / len(results) if results else 0.0
        print(
            f"{role.value}: {len(results)} photos; sent {dict(sizes)}; JPEG {jpeg[0] if jpeg else 0:,} to "
            f"{jpeg[-1] if jpeg else 0:,} bytes; {mean_ms:.0f} ms each on average"
        )
    print(f"{len(rows)} photos, {len(rows) - failed} within every check, {failed} not")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
