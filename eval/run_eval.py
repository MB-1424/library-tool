"""
eval/run_eval.py — Part C of Step 7: score the REAL pipeline against ground truth.

Runs the CURRENT, UNMODIFIED extraction pipeline (core.image_processing +
core.extraction.extract_fields) over each eval/itemNN/ folder and scores the
result against the hand-corrected eval/itemNN/expected.json:

  - title, author, supervisor, college, department, year, language
        → exact match after trimming + Layer-1 Unicode normalisation.
  - abstract
        → PRIMARY: CER accuracy (1 - Levenshtein/len) on 3-layer-normalised text;
          below 80% is flagged for manual review. The legacy difflib ratio is shown
          beside it for continuity ONLY — it is broken for this purpose (autojunk +
          contiguity bias); see eval/abstract_metric.py.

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
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean

# Project root + eval helpers. (eval_common adds the project root to sys.path.)
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import config  # noqa: E402
from abstract_metric import (  # noqa: E402  (PRIMARY abstract metric + shared normalisation)
    abstract_cer_accuracy,
    collapse_ws as _collapse_ws,
    normalize_basic as _norm,
)
from core.extraction import ExtractionError, extract_fields  # noqa: E402  (REAL pipeline)
from core.image_processing import preprocess_for_extraction  # noqa: E402
from eval_common import gather_images, iter_item_dirs, warm_up_model  # noqa: E402

EXPECTED_FILENAME = "expected.json"

# Fields compared by exact string match (after trimming whitespace).
EXACT_FIELDS = ("title", "author", "supervisor", "college", "department", "year", "language")

# Short labels for the compact per-item line.
FIELD_LABELS = {
    "title": "ttl", "author": "auth", "supervisor": "supv", "college": "coll",
    "department": "dept", "year": "year", "language": "lang",
}

# Below this CER accuracy the abstract is flagged for manual review. (Before Step 21
# this threshold gated the legacy difflib ratio; it now gates the PRIMARY CER metric.)
ABSTRACT_FLAG_THRESHOLD = 0.80


# ---------------------------------------------------------------------------
# Comparison helpers (pure functions)
# ---------------------------------------------------------------------------
# _norm (Layer-1 normalisation) and _collapse_ws now live in abstract_metric.py and
# are imported at the top of this file, so the abstract CER and these exact-match /
# legacy helpers all share ONE normalisation definition. _norm therefore also applies
# Layer 1 (NFD + drop combining marks except shadda); on metadata that only makes the
# exact-match more Unicode-correct (أحمد == احمد) — it can never turn a match into a
# miss (a deterministic many-to-one fold applied to both sides).


def _exact_match(expected: object, actual: object) -> bool:
    """Exact equality of the two values after trimming + Layer-1 normalisation."""
    return _norm(expected) == _norm(actual)


def _abstract_similarity(expected: object, actual: object) -> float | None:
    """LEGACY difflib similarity — kept for continuity, MUST NOT drive a decision.

    Retained so historical records stay interpretable and every eval can print the
    old number beside the new one. It is BROKEN for this purpose: autojunk purges
    ~85% of a long Arabic abstract's characters, and .ratio() rewards contiguity, so
    it ranks a truncated abstract ABOVE a complete-but-noisy one. The PRIMARY abstract
    metric is CER (abstract_metric.abstract_cer_accuracy). See eval/abstract_metric.py.

    Returns None when BOTH sides are empty (a 'correct-empty' item), mirroring the CER
    helper, so the report keeps it out of the transcription-quality average.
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
    """Run the REAL production pipeline on one item, timed, catching failures.

    Returns (result | None, error | None, image_paths, preprocess_s, model_s).
    On an ExtractionError (e.g. the model's invalid JSON), result is None and the
    error's first line is captured — the item still contributes timing and counts
    as a parse failure rather than aborting the run.
    """
    image_paths = gather_images(item_dir)

    # Stage 2: preprocess (timed) via preprocess_for_extraction — the SAME path app.py
    # ships (V2 Step 21), so eval numbers reflect exactly what production sends. The
    # first two images ([cover, inner]) are the metadata images; the rest are the
    # abstract page(s) — the [cover, inner, abstract...] convention that
    # extraction._METADATA_IMAGE_COUNT (=2) also uses. In ocr mode this gives the
    # abstract 3200px with no CLAHE/sharpen; the metadata images (Call 1) stay
    # byte-identical.
    t0 = time.perf_counter()
    raw_images = [path.read_bytes() for path in image_paths]
    images_b64 = preprocess_for_extraction(raw_images[:2], raw_images[2:])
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


def _save_actual(item_dir: Path, result: dict | None, error: str | None) -> Path:
    """Persist the raw extraction output next to the item.

    This is what turns scoring into a PURE function over saved artifacts — a future
    metric change can be re-scored with --rescore at ZERO GPU cost, instead of losing
    the outputs the way Step 20's abstracts and the resolution sweep were lost.

    Layout: eval/itemNN/actual/<abstract_mode>.json — one file per abstract mode
    (inline / vlm_split / ocr), overwritten on each run of that mode, committed. The
    payload is the FULL result dict (all 7 fields + abstract + flags), so EVERY field
    can be re-scored offline, not just the abstract.
    """
    out_dir = item_dir / "actual"
    out_dir.mkdir(exist_ok=True)
    payload = {
        "item": item_dir.name,
        "abstract_mode": config.ABSTRACT_MODE,
        "model_name": config.MODEL_NAME,
        "saved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "error": error,
        "result": result,
    }
    path = out_dir / f"{config.ABSTRACT_MODE}.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def _load_actual(item_dir: Path) -> tuple[dict | None, str | None]:
    """Load a previously-saved output for the current ABSTRACT_MODE (for --rescore).

    Re-scores saved artifacts WITHOUT calling the model. Raises FileNotFoundError if
    nothing was saved for this mode yet (the caller skips that item).
    """
    path = item_dir / "actual" / f"{config.ABSTRACT_MODE}.json"
    if not path.exists():
        raise FileNotFoundError(
            f"no saved output at {path} — run once WITHOUT --rescore first"
        )
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload.get("result"), payload.get("error")


def _score_result(
    item_dir: Path, result: dict | None, error: str | None, prep_s: float, model_s: float
) -> dict:
    """Score one obtained result (freshly run OR loaded from disk) against truth."""
    expected = _load_expected(item_dir)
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

    actual_abstract = result.get("abstract") if result else None
    # PRIMARY metric: CER accuracy on the 3-layer-normalised operands.
    abstract_cer = abstract_cer_accuracy(expected.get("abstract"), actual_abstract)
    # LEGACY metric: difflib ratio, kept beside it, never decisional.
    abstract_sim = _abstract_similarity(expected.get("abstract"), actual_abstract)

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
        "abstract_cer": abstract_cer,
        "abstract_sim": abstract_sim,
    }


def _score_item(item_dir: Path, rescore: bool = False) -> dict:
    """Obtain one item's result (run the model, or load a saved run) and score it.

    Normal mode runs the REAL pipeline and PERSISTS the raw output (via _save_actual)
    before scoring. --rescore skips the model entirely and scores the saved artifact,
    so re-scoring under a new metric never costs GPU time again.
    """
    if rescore:
        result, error = _load_actual(item_dir)
        prep_s = model_s = 0.0
    else:
        result, error, _image_paths, prep_s, model_s = _run_pipeline(item_dir)
        _save_actual(item_dir, result, error)
    return _score_result(item_dir, result, error, prep_s, model_s)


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
        cer = r["abstract_cer"]
        legacy = r["abstract_sim"]
        if cer is None:
            abs_str = "abstract: empty✓"  # correctly had no abstract
        else:
            flag = "  ⚠FLAG" if cer < ABSTRACT_FLAG_THRESHOLD else ""
            legacy_str = f"{legacy * 100:.1f}%" if legacy is not None else "n/a"
            abs_str = f"abstract CER {cer * 100:5.1f}%{flag}  (legacy difflib {legacy_str})"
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

    # ---- Abstract accuracy (PRIMARY = CER; legacy difflib beside it) ----
    print("\n" + "=" * 78)
    print(f"ABSTRACT ACCURACY  (PRIMARY = CER, flag threshold {int(ABSTRACT_FLAG_THRESHOLD * 100)}%)")
    print("=" * 78)
    # Items that actually have a ground-truth abstract (transcription quality).
    with_abs = [r for r in rows if _norm(r["expected"].get("abstract"))]
    if with_abs:
        cers = [(r["abstract_cer"] or 0.0) for r in with_abs]  # failed/empty → 0.0
        legs = [(r["abstract_sim"] or 0.0) for r in with_abs]
        print(f"  Items with a ground-truth abstract: {len(with_abs)}")
        print(f"  CER accuracy (PRIMARY): mean {fmean(cers) * 100:.1f}%   "
              f"(min {min(cers) * 100:.1f}%, max {max(cers) * 100:.1f}%)")
        print(f"  legacy difflib (do NOT use): mean {fmean(legs) * 100:.1f}%   "
              f"(min {min(legs) * 100:.1f}%, max {max(legs) * 100:.1f}%)")
        flagged = [r for r in with_abs if (r["abstract_cer"] or 0.0) < ABSTRACT_FLAG_THRESHOLD]
        print(f"  Flagged below {int(ABSTRACT_FLAG_THRESHOLD * 100)}% CER "
              f"(manual review): {len(flagged)}")
        for r in flagged:
            why = "parse failed" if not r["parsed"] else f"{(r['abstract_cer'] or 0.0) * 100:.1f}% CER"
            print(f"    - {r['item']}: {why}")
    # Items that legitimately have NO abstract (item13–15): did the model agree?
    no_abs = [r for r in rows if not _norm(r["expected"].get("abstract"))]
    if no_abs:
        print(f"\n  Items with NO ground-truth abstract: {len(no_abs)}")
        for r in no_abs:
            if not r["parsed"]:
                verdict = "parse failed"
            elif r["abstract_cer"] is None:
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
    parser.add_argument(
        "--rescore", action="store_true",
        help="Score saved eval/itemNN/actual/<mode>.json artifacts WITHOUT calling "
             "the model — re-score a metric change at zero GPU cost. Skips warm-up.",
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

    source = (f"SAVED artifacts (--rescore, ABSTRACT_MODE={config.ABSTRACT_MODE})"
              if args.rescore
              else f"the REAL pipeline (model '{config.MODEL_NAME}', ABSTRACT_MODE={config.ABSTRACT_MODE})")
    print(f"Scoring {source} on {len(item_dirs)} item(s).", flush=True)

    # Warm the model so the first item runs warm (avoids a cold-start timeout).
    # Skipped entirely when re-scoring saved artifacts — no model is called.
    if not args.rescore:
        warm_secs = warm_up_model()
        print(f"Model warmed up in {warm_secs:.0f}s.\n" if warm_secs
              else "Warm-up skipped/failed (first item may pay a cold start).\n", flush=True)

    # Run (or load) + score each item, printing a progress line as we go.
    rows: list[dict] = []
    for item_dir in item_dirs:
        print(f"[{'load' if args.rescore else 'run '}] {item_dir.name}…", flush=True)
        try:
            row = _score_item(item_dir, rescore=args.rescore)
        except FileNotFoundError as exc:
            # --rescore with nothing saved yet for this mode: skip, don't abort.
            print(f"[skip] {item_dir.name}: {exc}", flush=True)
            continue
        rows.append(row)
        status = "OK  " if row["parsed"] else "FAIL"
        print(f"[{status}] {item_dir.name}: {row['total_s']:.0f}s", flush=True)

    if not rows:
        print("No items scored.")
        return 1

    _print_report(rows)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
