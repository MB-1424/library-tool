"""
eval/verify_images.py — Part A of the Step 7 eval set: image sanity check.

Before we trust the eval/ folder for measuring extraction accuracy, we must be
sure every image can actually be READ and PREPROCESSED by the real pipeline.
Phone photos in this set are large iPhone captures and some may secretly be HEIC
files that were merely renamed to ".jpg" — those would silently break later.

This script walks every eval/itemNN/ folder and, for each image file:
  1. Detects the TRUE image format (via Pillow + the file's magic bytes), so a
     HEIC-renamed ".jpg" is reported honestly instead of being trusted blindly.
  2. Runs the exact same core.image_processing.preprocess_image() the app uses.
  3. Reports the original size/dimensions and a clear PASS/FAIL per image.

It is pure tooling: it imports core.image_processing but NEVER touches app.py and
writes nothing. Run it from anywhere:  python eval/verify_images.py
"""

from __future__ import annotations

import io
import sys
from pathlib import Path

# Make the project root importable so `import config` / `core...` work no matter
# what directory this script is launched from (it lives one level down in eval/).
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from PIL import Image  # noqa: E402  (after sys.path tweak)

from core.image_processing import ImageProcessingError, preprocess_image  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent

# File extensions we treat as candidate images inside each item folder.
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}


def _detect_true_format(raw: bytes) -> str:
    """Return the real image format, independent of the file extension.

    Tries Pillow first (it reads the actual header). If Pillow cannot identify
    it, falls back to sniffing the ISO-BMFF 'ftyp' brand so a HEIC/HEIF file is
    still recognised even when the plugin is missing. Returns "UNKNOWN" if
    nothing matches.
    """
    try:
        with Image.open(io.BytesIO(raw)) as probe:
            if probe.format:
                return probe.format
    except Exception:
        pass

    # Fallback: ISO base-media files put the major brand right after 'ftyp'.
    if len(raw) >= 12 and raw[4:8] == b"ftyp":
        brand = raw[8:12].decode("ascii", errors="replace")
        return f"HEIF/ISO-BMFF (brand={brand})"

    return "UNKNOWN"


def _original_dimensions(raw: bytes) -> str:
    """Return 'WxH' for the original image, or '?' if it cannot be read."""
    try:
        with Image.open(io.BytesIO(raw)) as probe:
            return f"{probe.width}x{probe.height}"
    except Exception:
        return "?"


def _iter_item_dirs() -> list[Path]:
    """Return the eval/itemNN/ folders, sorted, that actually exist."""
    return sorted(p for p in EVAL_DIR.glob("item*") if p.is_dir())


def main() -> int:
    """Verify every eval image; print a per-image report and a summary.

    Returns a process exit code: 0 if every image passed, 1 otherwise — so this
    can also be used as a quick gate in a script.
    """
    item_dirs = _iter_item_dirs()
    if not item_dirs:
        print(f"No item folders found under {EVAL_DIR}")
        return 1

    total = 0
    failures: list[tuple[Path, str]] = []
    mismatches: list[tuple[Path, str]] = []  # extension vs. true format disagreements

    # Walk each item folder and test every image inside it.
    for item_dir in item_dirs:
        images = sorted(
            p for p in item_dir.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES
        )
        print(f"\n{item_dir.name}/  ({len(images)} image(s))")

        for img_path in images:
            total += 1
            raw = img_path.read_bytes()
            size_kb = len(raw) / 1024
            true_format = _detect_true_format(raw)
            dims = _original_dimensions(raw)

            # Flag a HEIC/HEIF file that is masquerading as a .jpg/.png.
            ext = img_path.suffix.lower().lstrip(".")
            looks_like = true_format.lower()
            is_heif = "heif" in looks_like or true_format in {"HEIC", "HEIF"}
            renamed_note = ""
            if is_heif and ext in {"jpg", "jpeg", "png"}:
                renamed_note = "  ⚠ HEIC renamed to .%s" % ext
                mismatches.append((img_path, true_format))

            # Run the real preprocessing pipeline; this is the actual gate.
            try:
                b64 = preprocess_image(raw)
                ok = bool(b64) and isinstance(b64, str)
                status = "PASS" if ok else "FAIL (empty output)"
                if not ok:
                    failures.append((img_path, "preprocess returned empty output"))
            except ImageProcessingError as exc:
                status = "FAIL"
                failures.append((img_path, str(exc)))
            except Exception as exc:  # defensive: never let one bad file crash the run
                status = "FAIL (unexpected)"
                failures.append((img_path, f"{type(exc).__name__}: {exc}"))

            print(
                f"  [{status:>4}] {img_path.name:<16} "
                f"{dims:>11}  {size_kb:7.0f} KB  fmt={true_format}{renamed_note}"
            )

    # ---- Summary --------------------------------------------------------
    passed = total - len(failures)
    print("\n" + "=" * 64)
    print(f"Checked {total} image(s) across {len(item_dirs)} item folder(s).")
    print(f"  PASS: {passed}")
    print(f"  FAIL: {len(failures)}")

    if mismatches:
        print(f"\nHEIC-renamed-to-.jpg/.png files (opened fine, just noting): {len(mismatches)}")
        for path, fmt in mismatches:
            print(f"  - {path.relative_to(EVAL_DIR)}  (true format: {fmt})")

    if failures:
        print("\nFAILURES (need attention before Part B):")
        for path, reason in failures:
            print(f"  - {path.relative_to(EVAL_DIR)}: {reason}")
        return 1

    print("\nAll images opened and preprocessed cleanly. Ready for Part B.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
