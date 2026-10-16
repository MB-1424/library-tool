"""
eval/abstract_metric.py — the abstract-scoring metric (V2 Step 21 follow-up).

WHY THIS MODULE EXISTS
    The abstract was scored since Step 7 with `difflib.SequenceMatcher(...).ratio()`.
    That ruler is broken for our purpose in two independent ways:
      1. `autojunk=True` (the default) silently purges any element that recurs in
         >1% of a 200+-element sequence. On a ~2600-char Arabic abstract that is the
         space + ~20 letters (~85% of all characters), so most of the text stops
         being matchable. No warning, no error.
      2. Worse, `.ratio()` rewards CONTIGUITY, not correctness. A truncated abstract
         (a perfect prefix that simply stops — the VLM's failure mode) scores HIGHER
         than a complete transcription with scattered character errors (the OCR's
         failure mode). Measured on item10: 60% truncation ≈ 75% difflib, while a
         complete page with OCR-like noise ≈ 32% difflib — difflib ranks the worse
         output above the better one, biased toward exactly the VLM-vs-OCR comparison
         we use it for. `autojunk=False` does NOT fix this (truncation still wins).

    CER (character error rate, from Levenshtein edit distance) ranks those two cases
    correctly, so it is the PRIMARY abstract metric now. The legacy difflib number is
    kept in run_eval.py, clearly relabelled, for continuity with old records only.

LEVENSHTEIN SOURCE (asked for explicitly)
    A pure-Python two-row DP that we OWN and unit-test — not a C library. Reasoning:
    scoring is OFFLINE eval tooling over 15 items × ~2.6k chars (a few seconds, run
    once per eval and dwarfed by model-call time), so raw speed does not bind; owning
    it means zero new pinned dependency (CLAUDE.md §9) and transparent, tested
    correctness. If it ever becomes a real bottleneck, swap rapidfuzz in behind
    `cer_accuracy` without changing any caller.

NORMALISATION — a deliberate 3-layer design, applied identically to BOTH operands:
    Layer 1 (`strip_combining_marks`): NFD → drop combining marks → NFC. Folds ONLY
        alef-seated hamza/madda (أ إ آ → ا — a trivial spelling variant, base stays
        alef) and removes incidental harakāt, but KEEPS shadda and KEEPS waw/ya-seated
        hamza (ؤ ئ), where the base glyph itself changes so an OCR confusion (ؤ↔و,
        ئ↔ي) is a real recognition error. NFC ALONE folds none of these — أ/إ/آ are
        single precomposed codepoints, so nothing is strippable until NFD decomposes.
    Layer 2 (`fold_arabic_letters`): ى → ي and ة → ه, the two most common visually-
        trivial Arabic OCR confusions a cataloguer would not fix. Scoring-only.
    Layer 3 (deliberately NOT done): no article-ال stripping, no shadda removal, no
        heavier folding — those would hide REAL recognition errors.

Everything here is a pure function of its inputs: no I/O, no model, no global state.
"""

from __future__ import annotations

import re
import unicodedata

# ARABIC SHADDA. Preserved through Layer 1 (it marks gemination — a real phonemic
# distinction, not incidental vocalisation), honouring Layer 3's "do not fold shadda".
_SHADDA = "ّ"

# ARABIC LETTER ALEF (bare carrier), the base under a seated hamza/madda in أ إ آ.
_ALEF = "ا"

# The combining marks NFD exposes under a seated hamza/madda: MADDAH ABOVE (U+0653),
# HAMZA ABOVE (U+0654), HAMZA BELOW (U+0655). Layer 1 treats them by their BASE:
#   - on ALEF (أ إ آ) → DROP the mark, folding to bare alef ا. The base letter stays
#     alef either way; only a small mark disappears — a trivial, extremely common
#     spelling variation many native writers omit, not a recognition error.
#   - on WAW/YA (ؤ ئ) → KEEP the mark (NFC recomposes ؤ/ئ). Here the base GLYPH itself
#     changes (ؤ↔و, ئ↔ي), so an OCR confusion is a REAL character error — kept as a
#     scoring difference everywhere, since it matters most in titles and names.
_HAMZA_MARKS = ("ٓ", "ٔ", "ٕ")

# Layer 2 folds: the two most common visually-trivial Arabic OCR confusions.
# ى (ALEF MAKSURA) → ي (YEH),  ة (TEH MARBUTA) → ه (HEH). Kept narrow on purpose.
_LAYER2_TABLE = str.maketrans({"ى": "ي", "ة": "ه"})


def strip_combining_marks(text: str) -> str:
    """Layer 1: Unicode-normalise and drop combining marks, with two exceptions.

    Decomposes to NFD (so precomposed hamza/madda letters split into a base letter +
    a combining mark), decides mark-by-mark whether to keep it, then recomposes to NFC.

    KEPT:
      * shadda — gemination is a real phonemic distinction (Layer 3 boundary);
      * a hamza/madda mark whose base is NOT alef — i.e. WAW/YA-seated hamza (ؤ ئ),
        where the base glyph itself changes, so an OCR confusion (ؤ↔و, ئ↔ي) is a REAL
        recognition error, kept as a scoring difference everywhere (metadata AND
        abstract). NFC recomposes the kept mark back to ؤ/ئ.
    DROPPED:
      * incidental harakāt (fatha, kasra, tanwin, sukun, ...);
      * ALEF-seated hamza/madda → bare alef (أ إ آ → ا): only a small mark vanishes
        off a base that stays alef — a trivial, extremely common spelling variation,
        not a recognition error.

    NOTE: NFC alone folds NONE of these — أ/إ/آ are single precomposed codepoints, so
    there is nothing to strip until NFD decomposes them.
    """
    if not text:
        return text
    decomposed = unicodedata.normalize("NFD", text)
    kept: list[str] = []
    prev_base = ""  # most recent base (non-combining) character, to seat each mark
    for ch in decomposed:
        if unicodedata.category(ch) != "Mn":
            kept.append(ch)
            prev_base = ch
            continue
        # Keep shadda, and keep a hamza/madda mark on a non-alef base (ؤ ئ). Drop
        # everything else: harakāt, and alef-seated hamza/madda (folds to bare alef).
        if ch == _SHADDA or (ch in _HAMZA_MARKS and prev_base != _ALEF):
            kept.append(ch)
    return unicodedata.normalize("NFC", "".join(kept))


def fold_arabic_letters(text: str) -> str:
    """Layer 2: fold ى→ي and ة→ه — trivial confusions, not recognition errors.

    Deliberately NARROW (Layer 3): it does NOT strip the article ال, does NOT touch
    shadda, and does no heavier orthographic folding, because those would mask real
    OCR mistakes. This affects the SCORING operand only; the stored abstract keeps
    the raw model/OCR output for the human reviewer.
    """
    if not text:
        return text
    return text.translate(_LAYER2_TABLE)


def collapse_ws(text: str) -> str:
    """Collapse internal whitespace runs to single spaces and trim.

    Shared by run_eval (imported there as `_collapse_ws`) so pure spacing/newline
    differences — very common in long transcriptions — never depress a score.
    """
    return re.sub(r"\s+", " ", text or "").strip()


def normalize_basic(value: object) -> str:
    """Normalise any field value to a trimmed string ('' for None) + Layer 1.

    This IS run_eval._norm (imported there): it stringifies, trims, and applies
    Layer 1 (`strip_combining_marks`). Used for BOTH metadata exact-match and the
    abstract operands, so the normalisation is defined in exactly ONE place.

    Because Layer 1 is a deterministic many-to-one fold applied to both sides of a
    comparison, adding it here can only turn a near-miss into a match (e.g. أحمد ==
    احمد) — never the reverse — so it can only make exact-match MORE lenient, in the
    Unicode-correct direction.
    """
    if value is None:
        return ""
    return strip_combining_marks(str(value).strip())


def normalize_for_scoring(value: object) -> str:
    """The 3-layer abstract-scoring operand: Layer 1 → collapse whitespace → Layer 2.

    Applied identically to `expected` and `actual` before CER, so the metric measures
    recognition quality rather than rendering trivia. Reuses `normalize_basic`
    (Layer 1) and `collapse_ws` — it does not re-implement (fork) either.
    """
    return fold_arabic_letters(collapse_ws(normalize_basic(value)))


def levenshtein(a: str, b: str) -> int:
    """Levenshtein edit distance (insert/delete/substitute each cost 1).

    Pure two-row dynamic program (see the module docstring for the source rationale).
    The shorter string drives the inner row to keep memory at O(min(len a, len b));
    edit distance is symmetric, so swapping the operands does not change the result.
    """
    if a == b:
        return 0
    # Keep `b` the shorter string → smaller inner rows.
    if len(a) < len(b):
        a, b = b, a
    lb = len(b)
    if lb == 0:
        return len(a)

    # previous[j] = edit distance between a[:i-1] and b[:j]; rebuilt row by row.
    previous = list(range(lb + 1))
    for i in range(1, len(a) + 1):
        current = [i] + [0] * lb
        ai = a[i - 1]
        for j in range(1, lb + 1):
            cost = 0 if ai == b[j - 1] else 1
            current[j] = min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost)
        previous = current
    return previous[lb]


def cer_accuracy(expected: str, actual: str) -> float:
    """1 - CER on ALREADY-NORMALISED operands, clamped to [0, 1].

    CER = Levenshtein(expected, actual) / len(expected); reported as 1 - CER so 1.0
    reads as "perfect", like every other accuracy number. Clamped because a much-
    longer garbage `actual` can drive raw CER above 1.
    """
    expected = expected or ""
    actual = actual or ""
    if not expected:
        # No reference text: a perfect score only if the actual is also empty.
        return 1.0 if not actual else 0.0
    return max(0.0, min(1.0, 1.0 - levenshtein(expected, actual) / len(expected)))


def abstract_cer_accuracy(expected: object, actual: object) -> float | None:
    """Abstract CER accuracy on the 3-layer operands; None when BOTH are empty.

    Mirrors the legacy `_abstract_similarity` contract exactly: None signals a
    'correct-empty' item (no abstract expected and none produced) so the report can
    keep it out of the transcription-quality average instead of folding in a 1.0.
    A one-sided empty (reference present, actual missing, or vice-versa) scores 0.0.
    """
    exp = normalize_for_scoring(expected)
    act = normalize_for_scoring(actual)
    if not exp and not act:
        return None
    return cer_accuracy(exp, act)
