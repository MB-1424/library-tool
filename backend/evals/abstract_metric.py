# Ported from V2 eval/abstract_metric.py at v2-final (4b243bb) in S-08 (R-25). Unchanged except this header, V3 file
# names, a multiplication sign written as "x" (ruff's ambiguous-Unicode rule allows only the flagged Arabic
# characters), and levenshtein and cer_accuracy, which moved unchanged to libtool/domain/edit_distance.py (imported
# below) so that S-23's correction telemetry can use them without eval tooling (MF-15). The docstrings keep V2's
# run_eval: V3 has no runner yet (S-04, S-12) and keeps no difflib number (NC-20). The normalizers stay scoring-only
# (R-17). Changed in S-04 round 1 (the tashkeel rule (c) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r31]: tashkeel is never an
# accuracy criterion, owner, 2026-11-14): Layer 1 drops shadda like every other combining mark, the docstrings and
# comments say so, and V2's _SHADDA constant is gone; the alef fold and the kept waw and yeh hamza are unchanged
# (decision 3 (a) of [DOC r32]). Changed in S-12 round 3 (decision 1 of [DOC r49], owner, 2026-12-22): the operand drops
# the spaces beside a punctuation mark (drop_punctuation_spacing), which made the metric abstract_acc@v2. Changed in
# S-14 round 1 (decision 3 of [DOC r51], owner, 2026-12-22): a decimal mark between two digits reads as a comma
# (fold_decimal_marks), which makes it abstract_acc@v3.
"""
evals/abstract_metric.py — the abstract-scoring metric (V2 Step 21 follow-up).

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
    scoring is OFFLINE eval tooling over 15 items x ~2.6k chars (a few seconds, run
    once per eval and dwarfed by model-call time), so raw speed does not bind; owning
    it means zero new pinned dependency (CLAUDE_V1.md §9) and transparent, tested
    correctness. If it ever becomes a real bottleneck, swap rapidfuzz in behind
    `cer_accuracy` without changing any caller.

NORMALISATION — a deliberate 3-layer design, applied identically to BOTH operands:
    Layer 1 (`strip_combining_marks`): NFD → drop combining marks → NFC. Folds ONLY
        alef-seated hamza/madda (أ إ آ → ا — a trivial spelling variant, base stays
        alef) and removes every harakah and shadda (tashkeel is never an accuracy
        criterion, V3's tashkeel rule (c)), but KEEPS waw/ya-seated hamza (ؤ ئ), where
        the base glyph itself changes so an OCR confusion (ؤ↔و, ئ↔ي) is a real
        recognition error. NFC ALONE folds none of these — أ/إ/آ are single
        precomposed codepoints, so nothing is strippable until NFD decomposes.
    Layer 2 (`fold_arabic_letters`): ى → ي and ة → ه, the two most common visually-
        trivial Arabic OCR confusions a cataloguer would not fix. Scoring-only.
    Layer 3 (deliberately NOT done): no article-ال stripping, no heavier folding —
        those would hide REAL recognition errors.

Everything here is a pure function of its inputs: no I/O, no model, no global state.
"""

from __future__ import annotations

import re
import unicodedata

from libtool.domain.edit_distance import cer_accuracy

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


# The marks whose spacing is never scored (decision 1 of [DOC r49]): the full stop, the commas, semicolons, colon and
# question marks of both scripts, the exclamation mark, quotes and brackets. A dash or a slash is not one of them.
PUNCTUATION_MARKS = (
    ".\u060c,\u061b;:\u061f?!"
    "\"'\u00ab\u00bb\u2018\u2019\u201a\u201b\u201c\u201d\u201e\u201f\u2039\u203a"
    "()[]{}\ufd3e\ufd3f"
)
_SPACED_MARK = re.compile(rf"\s*([{re.escape(PUNCTUATION_MARKS)}])\s*")
# The comma, the Arabic comma and the Arabic decimal separator between two digits of any script (decision 3 of
# [DOC r51]); a full stop and the thousands separator (U+066C) are none of them.
_DECIMAL_MARK = re.compile(r"(?<=\d)[,\u060c\u066b](?=\d)")


def strip_combining_marks(text: str) -> str:
    """Layer 1: Unicode-normalise and drop combining marks, with one exception.

    Decomposes to NFD (so precomposed hamza/madda letters split into a base letter +
    a combining mark), decides mark-by-mark whether to keep it, then recomposes to NFC.

    KEPT:
      * a hamza/madda mark whose base is NOT alef — i.e. WAW/YA-seated hamza (ؤ ئ),
        where the base glyph itself changes, so an OCR confusion (ؤ↔و, ئ↔ي) is a REAL
        recognition error, kept as a scoring difference everywhere (metadata AND
        abstract). NFC recomposes the kept mark back to ؤ/ئ.
    DROPPED:
      * every harakah (fatha, kasra, tanwin, sukun, ...) and shadda: tashkeel is never
        an accuracy criterion (V3's tashkeel rule (c)), so a transcription that copies
        the print's tashkeel and one that leaves it out score the same;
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
        # Keep a hamza/madda mark on a non-alef base (ؤ ئ). Drop everything else:
        # harakāt, shadda, and alef-seated hamza/madda (folds to bare alef).
        if ch in _HAMZA_MARKS and prev_base != _ALEF:
            kept.append(ch)
    return unicodedata.normalize("NFC", "".join(kept))


def fold_arabic_letters(text: str) -> str:
    """Layer 2: fold ى→ي and ة→ه — trivial confusions, not recognition errors.

    Deliberately NARROW (Layer 3): it does NOT strip the article ال and does no heavier
    orthographic folding, because those would mask real OCR mistakes. This affects
    the SCORING operand only; the stored abstract keeps the raw model/OCR output for
    the human reviewer.
    """
    if not text:
        return text
    return text.translate(_LAYER2_TABLE)


def collapse_ws(text: str | None) -> str:
    """Collapse internal whitespace runs to single spaces and trim.

    Shared by run_eval (imported there as `_collapse_ws`) so pure spacing/newline
    differences — very common in long transcriptions — never depress a score.
    """
    return re.sub(r"\s+", " ", text or "").strip()


def drop_punctuation_spacing(text: str) -> str:
    """`text` without the whitespace directly before or after a mark of PUNCTUATION_MARKS (decision 1 of [DOC r49]):
    print sets it loosely, so it is never scored; a space between two words stays."""
    return _SPACED_MARK.sub(r"\1", text)


def fold_decimal_marks(text: str) -> str:
    """`text` with each decimal mark between two digits read as a comma (decision 3 of [DOC r51]). Applied once
    punctuation spacing is dropped: before that, a list of numbers spaced on one side only would still differ."""
    return _DECIMAL_MARK.sub(",", text)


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
    """The 3-layer abstract-scoring operand: Layer 1 → collapse whitespace → drop punctuation spacing → fold the
    decimal marks → Layer 2.

    Applied identically to `expected` and `actual` before CER, so the metric measures
    recognition quality rather than rendering trivia. Reuses `normalize_basic`
    (Layer 1) and `collapse_ws` — it does not re-implement (fork) either.
    """
    return fold_arabic_letters(fold_decimal_marks(drop_punctuation_spacing(collapse_ws(normalize_basic(value)))))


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
