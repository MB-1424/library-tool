"""
eval/run_eval.py — Part C of Step 7: score the REAL pipeline against ground truth.

Runs the CURRENT, UNMODIFIED extraction pipeline (core.image_processing +
core.extraction.extract_fields) over each eval/itemNN/ folder and scores the
result against the hand-corrected eval/itemNN/expected.json:

  - title, author, supervisor, college, department, year, language
        → exact match after trimming whitespace.
  - abstract
        → character-level similarity ratio (difflib); anything below 80% is
          flagged for manual review (minor OCR-level differences are expected).

It then reports:
  - per-field accuracy across all 15 items (and, separately, across only the
    items whose JSON parsed, so field quality isn't masked by parse failures),
  - the overall JSON-parse success rate (the real pipeline still fails on long
    abstracts pre-Step-8 — see eval/eval_common.py salvage notes),
  - total latency per item.

IMPORTANT — this is the REAL pipeline, measured honestly:
  - It calls core.extraction.extract_fields directly (default decoding). It does
    NOT use the draft-only salvage / structured-output paths from generate_drafts.
  - It does NOT modify core/extraction.py and does NOT import or depend on app.py.

Usage:
    python eval/run_eval.py                 # score all items that have expected.json
    python eval/run_eval.py --only item01 item05
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import time
from pathlib import Path
from statistics import fmean

# Project root + eval helpers. (eval_common adds the project root to sys.path.)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import config  # noqa: E402
from core.extraction import ExtractionError, extract_fields  # noqa: E402  (REAL pipeline)
from core.image_processing import preprocess_image  # noqa: E402
from eval_common import gather_images, iter_item_dirs, warm_up_model  # noqa: E402

EXPECTED_FILENAME = "expected.json"

# Fields compared by exact string match (after trimming whitespace).
EXACT_FIELDS = ("title", "author", "supervisor", "college", "department", "year", "language")

# Short labels for the compact per-item line.
FIELD_LABELS = {
    "title": "ttl", "author": "auth", "supervisor": "supv", "college": "coll",
    "department": "dept", "year": "year", "language": "lang",
}

# Below this similarity ratio the abstract is flagged for manual review.
ABSTRACT_FLAG_THRESHOLD = 0.80


# ---------------------------------------------------------------------------
# Comparison helpers (pure functions)
# ---------------------------------------------------------------------------
def _norm(value: object) -> str:
    """Normalise any field value to a trimmed string ('' for None).

    The pipeline may return ints (year) or None; the ground truth may hold
    strings, ints, or None. Stringifying + trimming both sides lets us compare
    them uniformly with the requested exact-match rule.
    """
    if value is None:
        return ""
    return str(value).strip()


def _collapse_ws(text: str) -> str:
    """Collapse internal whitespace runs to single spaces and trim.

    Used only for the abstract similarity so that pure spacing/newline
    differences (very common in long transcriptions) don't depress the score.
    """
    return re.sub(r"\s+", " ", text).strip()


def _exact_match(expected: object, actual: object) -> bool:
    """Exact equality of the two values after trimming whitespace."""
    return _norm(expected) == _norm(actual)


def _abstract_similarity(expected: object, actual: object) -> float | None:
    """Character-level similarity ratio in [0, 1], or None when BOTH are empty.

    None signals a 'correct-empty' case (the item legitimately has no abstract
    and the model also returned none) — that is not a transcription-quality
    measurement, so it is reported separately rather than averaged in.
    """
    expected_text = _collapse_ws(_norm(expected))
    actual_text = _collapse_ws(_norm(actual))
    if not expected_text and not actual_text:
        return None
    if not expected_text or not actual_text:
        return 0.0
    return difflib.SequenceMatcher(None, expected_text, actual_text).ratio()


# ---------------------------------------------------------------------------
# Per-item run + scoring
# ---------------------------------------------------------------------------
def _load_expected(item_dir: Path) -> dict:
    """Read and parse an item's hand-corrected ground-truth expected.json."""
    return json.loads((item_dir / EXPECTED_FILENAME).read_text(encoding="utf-8"))


def _run_pipeline(item_dir: Path) -> tuple[dict | None, str | None, list[Path], float, float]:
    """Run the UNMODIFIED real pipeline on one item, timed, catching failures.

    Returns (result | None, error | None, image_paths, preprocess_s, model_s).
    On an ExtractionError (e.g. the model's invalid JSON), result is None and the
    error's first line is captured — the item still contributes timing and counts
    as a parse failure rather than aborting the run.
    """
    image_paths = gather_images(item_dir)

    # Stage 2: preprocess (timed).
    t0 = time.perf_counter()
    images_b64 = [preprocess_image(path.read_bytes()) for path in image_paths]
    t1 = time.perf_counter()

    # Stage 3: the real extraction call (timed). Catch its clean failure.
    try:
        result = extract_fields(images_b64)
        error = None
    except ExtractionError as exc:
        result = None
        error = str(exc).splitlines()[0]  # keep the report tidy
    t2 = time.perf_counter()

    return result, error, image_paths, t1 - t0, t2 - t1


def _score_item(item_dir: Path) -> dict:
    """Run + score one item; return a record used by the report builder."""
    expected = _load_expected(item_dir)
    result, error, image_paths, prep_s, model_s = _run_pipeline(item_dir)
    parsed = result is not None

    # Exact-field results (a failed parse can never match — all False).
    field_matches = {
        field: parsed and _exact_match(expected.get(field), result.get(field))
        for field in EXACT_FIELDS
    }
    # Case-insensitive language check, reported alongside the strict one because
    # the ground truth uses mixed casing ('arabic' vs 'English').
    language_ci = parsed and (
        _norm(expected.get("language")).lower() == _norm(result.get("language")).lower()
    )

    # Abstract similarity (None when both sides are legitimately empty).
    abstract_sim = _abstract_similarity(
        expected.get("abstract"), result.get("abstract") if result else None
    )

    return {
        "item": item_dir.name,
        "expected": expected,
        "result": result,
        "error": error,
        "parsed": parsed,
        "prep_s": prep_s,
        "model_s": model_s,
        "total_s": prep_s + model_s,
        "field_matches": field_matches,
        "language_ci": language_ci,
        "abstract_sim": abstract_sim,
    }


# ---------------------------------------------------------------------------
# Report
# ---------------------------------------------------------------------------
def _pct(numerator: float, denominator: float) -> str:
    """Format a fraction as a percentage string, guarding division by zero."""
    return f"{(numerator / denominator * 100):5.1f}%" if denominator else "  n/a"


def _print_report(rows: list[dict]) -> None:
    """Print the full per-item + aggregate accuracy/latency report."""
    n_total = len(rows)
    parsed_rows = [r for r in rows if r["parsed"]]
    n_parsed = len(parsed_rows)

    # ---- Per-item results ----------------------------------------------
    print("\n" + "=" * 78)
    print("PER-ITEM RESULTS")
    print("=" * 78)
    for r in rows:
        if not r["parsed"]:
            print(f"{r['item']:7} PARSE-FAIL  {r['total_s']:5.0f}s   "
                  f"(extraction failed: {r['error']})")
            continue
        # Compact field tick line.
        ticks = " ".join(
            f"{FIELD_LABELS[f]}{'✓' if r['field_matches'][f] else '✗'}"
            for f in EXACT_FIELDS
        )
        sim = r["abstract_sim"]
        if sim is None:
            abs_str = "abstract: empty✓"  # correctly had no abstract
        else:
            flag = "  ⚠FLAG" if sim < ABSTRACT_FLAG_THRESHOLD else ""
            abs_str = f"abstract {sim * 100:5.1f}%{flag}"
        print(f"{r['item']:7} PARSE-OK    {r['total_s']:5.0f}s   {ticks}   {abs_str}")

    # ---- JSON-parse success rate ---------------------------------------
    print("\n" + "=" * 78)
    print("JSON-PARSE SUCCESS RATE (real pipeline, default decoding)")
    print("=" * 78)
    print(f"  Parsed OK: {n_parsed}/{n_total}  ({_pct(n_parsed, n_total).strip()})")
    failed = [r for r in rows if not r["parsed"]]
    if failed:
        print(f"  Failed   : {len(failed)}/{n_total}")
        for r in failed:
            print(f"    - {r['item']}: {r['error']}")
    print("  Note: this run is non-deterministic; the failing subset varies "
          "run-to-run.\n  Structured output (Step 8) is the intended fix.")

    # ---- Per-field accuracy --------------------------------------------
    print("\n" + "=" * 78)
    print("PER-FIELD ACCURACY  (exact match after trimming whitespace)")
    print("=" * 78)
    print(f"  {'field':12} {'parsed-only':>16} {'overall /'+str(n_total):>16}")
    print(f"  {'-' * 12} {'-' * 16:>16} {'-' * 16:>16}")
    for field in EXACT_FIELDS:
        matches = sum(1 for r in rows if r["field_matches"][field])
        # 'parsed-only' divides by parsed items (field quality); 'overall' divides
        # by all items, so a total parse failure counts as a miss on every field.
        print(f"  {field:12} {f'{matches}/{n_parsed} ({_pct(matches, n_parsed).strip()})':>16} "
              f"{f'{matches}/{n_total} ({_pct(matches, n_total).strip()})':>16}")
    # Language: also show the case-insensitive figure (ground truth casing varies).
    lang_ci = sum(1 for r in rows if r["language_ci"])
    print(f"  {'language(ci)':12} {f'{lang_ci}/{n_parsed} ({_pct(lang_ci, n_parsed).strip()})':>16} "
          f"{f'{lang_ci}/{n_total} ({_pct(lang_ci, n_total).strip()})':>16}")

    # ---- Abstract similarity -------------------------------------------
    print("\n" + "=" * 78)
    print(f"ABSTRACT SIMILARITY  (flag threshold {int(ABSTRACT_FLAG_THRESHOLD * 100)}%)")
    print("=" * 78)
    # Items that actually have a ground-truth abstract (transcription quality).
    with_abs = [r for r in rows if _norm(r["expected"].get("abstract"))]
    if with_abs:
        sims = [(r["abstract_sim"] or 0.0) for r in with_abs]  # failed/empty → 0.0
        print(f"  Items with a ground-truth abstract: {len(with_abs)}")
        print(f"  Mean similarity: {fmean(sims) * 100:.1f}%   "
              f"(min {min(sims) * 100:.1f}%, max {max(sims) * 100:.1f}%)")
        flagged = [r for r in with_abs if (r["abstract_sim"] or 0.0) < ABSTRACT_FLAG_THRESHOLD]
        print(f"  Flagged below {int(ABSTRACT_FLAG_THRESHOLD * 100)}% "
              f"(manual review): {len(flagged)}")
        for r in flagged:
            why = "parse failed" if not r["parsed"] else f"{(r['abstract_sim'] or 0.0) * 100:.1f}%"
            print(f"    - {r['item']}: {why}")
    # Items that legitimately have NO abstract (item13–15): did the model agree?
    no_abs = [r for r in rows if not _norm(r["expected"].get("abstract"))]
    if no_abs:
        print(f"\n  Items with NO ground-truth abstract: {len(no_abs)}")
        for r in no_abs:
            if not r["parsed"]:
                verdict = "parse failed"
            elif r["abstract_sim"] is None:
                verdict = "model also returned empty ✓"
            else:
                verdict = "model invented an abstract ✗"
            print(f"    - {r['item']}: {verdict}")

    # ---- Latency --------------------------------------------------------
    print("\n" + "=" * 78)
    print("LATENCY (per item, warm model)")
    print("=" * 78)
    for r in rows:
        print(f"  {r['item']:7} total {r['total_s']:5.0f}s   "
              f"(prep {r['prep_s']:4.1f}s + model {r['model_s']:5.0f}s)"
              f"{'' if r['parsed'] else '   [parse-fail]'}")
    totals = [r["total_s"] for r in rows]
    print(f"\n  Total wall-time (sum): {sum(totals):.0f}s")
    print(f"  Mean per item: {fmean(totals):.0f}s   "
          f"(min {min(totals):.0f}s, max {max(totals):.0f}s)")
    print("=" * 78)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Score the real extraction pipeline against expected.json.")
    parser.add_argument(
        "--only", nargs="+", metavar="ITEM",
        help="Only score these item folder names (e.g. --only item01 item05).",
    )
    args = parser.parse_args(argv)

    # Collect items that have a ground-truth file to score against.
    item_dirs = iter_item_dirs()
    if args.only:
        wanted = set(args.only)
        item_dirs = [d for d in item_dirs if d.name in wanted]
    item_dirs = [d for d in item_dirs if (d / EXPECTED_FILENAME).exists()]
    if not item_dirs:
        print("No items with expected.json found to score.")
        return 1

    print(f"Scoring the REAL pipeline (model '{config.MODEL_NAME}', default decoding) "
          f"on {len(item_dirs)} item(s).", flush=True)

    # Warm the model so the first item runs warm (avoids a cold-start timeout).
    warm_secs = warm_up_model()
    print(f"Model warmed up in {warm_secs:.0f}s.\n" if warm_secs
          else "Warm-up skipped/failed (first item may pay a cold start).\n", flush=True)

    # Run + score each item, printing a progress line as we go.
    rows: list[dict] = []
    for item_dir in item_dirs:
        print(f"[run ] {item_dir.name}…", flush=True)
        row = _score_item(item_dir)
        rows.append(row)
        status = "OK  " if row["parsed"] else "FAIL"
        print(f"[{status}] {item_dir.name}: {row['total_s']:.0f}s", flush=True)

    _print_report(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
