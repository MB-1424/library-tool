"""
eval/generate_drafts.py — Part B of Step 7: first-draft ground-truth JSON.

Runs the REAL extraction pipeline over each eval/itemNN/ folder and writes the
model's output to eval/itemNN/expected.json. This is a DRAFT to be reviewed and
hand-corrected by a human — the model's output is NOT treated as ground truth.
Saving it just makes correcting faster than writing each record from scratch.

Behaviour notes:
  - Images are sent in the order from eval_common.gather_images: cover, inner,
    then abstracts. Items with no abstract (item13–15) send only cover + inner.
  - Each draft is written immediately after its item finishes, so a long run
    that is interrupted still keeps every completed draft.
  - By default an existing expected.json is NOT overwritten (so we never clobber
    your manual corrections). Pass --force to regenerate everything.
  - Only the 8 canonical schema fields (config.EXPECTED_FIELDS) are written, in
    schema order. The UI-only `year_converted` flag is reported on screen but is
    kept OUT of the file so expected.json stays a clean ground-truth template.

This is tooling only — it never imports or runs app.py.
Usage:
    python eval/generate_drafts.py            # generate missing drafts
    python eval/generate_drafts.py --force    # regenerate all drafts
    python eval/generate_drafts.py --only item07 item13
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Make the project root importable so `import config` resolves. (The eval/ dir
# itself is already on sys.path because this script is run directly from there,
# so `import eval_common` works without any extra path tweak.)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import config  # noqa: E402
from eval_common import iter_item_dirs, run_item_draft, warm_up_model  # noqa: E402

DRAFT_FILENAME = "expected.json"


def _schema_only(result: dict) -> dict:
    """Keep just the 8 canonical schema fields, in schema order.

    Drops the UI-only `year_converted` flag and any stray keys so the draft file
    is a clean template of exactly the fields a human grades.
    """
    return {key: result.get(key) for key in config.EXPECTED_FIELDS}


def _write_draft(item_dir: Path, data: dict) -> Path:
    """Write the draft JSON with Arabic kept human-readable (ensure_ascii=False)."""
    out_path = item_dir / DRAFT_FILENAME
    out_path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return out_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate draft expected.json for each eval item.")
    parser.add_argument(
        "--force", action="store_true",
        help="Overwrite existing expected.json files (otherwise they are skipped).",
    )
    parser.add_argument(
        "--only", nargs="+", metavar="ITEM",
        help="Only process these item folder names (e.g. --only item13 item14).",
    )
    parser.add_argument(
        "--structured", action="store_true",
        help="Ask Ollama for constrained JSON output (response_format) — reliably "
             "fixes items the defensive parser/repair cannot. DRAFT-ONLY; the real "
             "pipeline (core/extraction.py, run_eval.py) is unaffected.",
    )
    args = parser.parse_args(argv)

    item_dirs = iter_item_dirs()
    if args.only:
        wanted = set(args.only)
        item_dirs = [d for d in item_dirs if d.name in wanted]
    if not item_dirs:
        print("No matching item folders found.")
        return 1

    mode = "structured JSON output" if args.structured else "default decoding"
    print(f"Generating drafts for {len(item_dirs)} item(s) "
          f"using model '{config.MODEL_NAME}' ({mode}).", flush=True)

    # Prime the model so the first item runs warm (avoids a cold-start timeout).
    warm_secs = warm_up_model()
    if warm_secs:
        print(f"Model warmed up in {warm_secs:.0f}s.\n", flush=True)
    else:
        print("Warm-up skipped/failed (first item may pay a cold start).\n", flush=True)

    generated = 0
    skipped = 0
    salvaged_items: list[str] = []
    failures: list[tuple[str, str]] = []

    # Process each item sequentially; write its draft as soon as it finishes.
    for item_dir in item_dirs:
        out_path = item_dir / DRAFT_FILENAME

        # Respect existing (possibly hand-corrected) drafts unless --force.
        if out_path.exists() and not args.force:
            print(f"[skip ] {item_dir.name}: {DRAFT_FILENAME} already exists "
                  f"(use --force to overwrite).", flush=True)
            skipped += 1
            continue

        print(f"[run  ] {item_dir.name}: extracting…", flush=True)
        try:
            # Draft path: one model call, normal parse first, orphan-quote repair
            # only as a fallback. `salvaged` is True when the repair was needed.
            run, salvaged = run_item_draft(item_dir, structured=args.structured)
        except Exception as exc:  # one bad item must not abort the batch
            print(f"[FAIL ] {item_dir.name}: {type(exc).__name__}: {exc}", flush=True)
            failures.append((item_dir.name, f"{type(exc).__name__}: {exc}"))
            continue

        draft = _schema_only(run.result)
        _write_draft(item_dir, draft)
        generated += 1
        if salvaged:
            salvaged_items.append(item_dir.name)

        # Per-item progress line: which images were sent, latency, whether the
        # JSON had to be salvaged, and a note if the year was auto-converted.
        salvage_note = " [SALVAGED: repaired malformed model JSON]" if salvaged else ""
        year_note = " [year converted from Gregorian]" if run.result.get("year_converted") else ""
        print(
            f"[ok   ] {item_dir.name}: wrote {DRAFT_FILENAME} "
            f"({run.image_summary}, {run.total_seconds:.0f}s total: "
            f"{run.preprocess_seconds:.0f}s prep + {run.extract_seconds:.0f}s model)"
            f"{salvage_note}{year_note}",
            flush=True,
        )

    # ---- Summary --------------------------------------------------------
    print("\n" + "=" * 64)
    print(f"Generated: {generated}   Skipped: {skipped}   "
          f"Salvaged: {len(salvaged_items)}   Failed: {len(failures)}")
    if salvaged_items:
        print("\nSalvaged (model JSON was malformed and repaired — review these "
              "extra carefully):")
        for name in salvaged_items:
            print(f"  - {name}")
    if failures:
        print("\nFailures:")
        for name, reason in failures:
            print(f"  - {name}: {reason}")
        return 1
    print("\nDrafts ready for manual review/correction.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
