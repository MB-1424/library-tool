# Ported from V2 tests/test_abstract_metric.py at v2-final (4b243bb) in S-08 (R-25): its 32 test items unchanged; this
# header, the imports (levenshtein and cer_accuracy now come from libtool/domain/edit_distance.py, and no sys.path
# change is needed), the annotations mypy --strict needs (with three type-ignore[operator] comments where V2 compares a
# result typed float | None), ruff format's layout and V3 file names differ. Changed in S-04 round 1 for the tashkeel
# rule (c) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r31] (tashkeel never counts, so Layer 1 drops shadda too): two tests,
# renamed to what they now pin (test_layer1_strips_harakat_and_shadda, test_layer3_does_not_strip_article), and the
# docstring's Layer-3 line; the other 30 items unchanged.
"""Unit tests for evals/abstract_metric.py — the CER-based abstract metric (Step 21).

Covers the behaviour that motivated replacing difflib:
  - identical strings score a perfect 1.0,
  - a COMPLETE-but-noisy abstract outscores a TRUNCATED one under CER (the ranking
    difflib got backwards because it rewards contiguity),
  - the deliberate 3-layer Arabic normalisation (Layer 1 hamza/diacritic folding via
    NFD, shadda dropped with every other mark, Layer 2 ى/ة folding, and NO Layer-3
    folding of ال),
  - empty / None handling, and
  - CER staying monotonic on a digit/punctuation-heavy string (where difflib went
    non-monotonic).
"""

import difflib  # only to demonstrate the ranking FLIP, never as the metric

import pytest

from evals.abstract_metric import (
    abstract_cer_accuracy,
    collapse_ws,
    fold_arabic_letters,
    normalize_basic,
    normalize_for_scoring,
    strip_combining_marks,
)
from libtool.domain.edit_distance import cer_accuracy, levenshtein

SHADDA = "ّ"
FATHA = "َ"


# ---------------------------------------------------------------------------
# Levenshtein DP (the engine under CER)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "a,b,expected",
    [
        ("kitten", "sitting", 3),  # classic textbook distance
        ("", "", 0),
        ("abc", "", 3),
        ("", "abc", 3),
        ("abc", "abc", 0),
        ("abc", "abd", 1),  # one substitution
        ("abc", "ac", 1),  # one deletion
    ],
)
def test_levenshtein(a: str, b: str, expected: int) -> None:
    assert levenshtein(a, b) == expected
    # Distance is symmetric.
    assert levenshtein(b, a) == expected


# ---------------------------------------------------------------------------
# Identical strings → perfect score
# ---------------------------------------------------------------------------
def test_identical_strings_score_one() -> None:
    text = "إدارة تمويل الأنشطة الطلابية بجامعة الملك خالد تصور مقترح"
    assert cer_accuracy(text, text) == 1.0
    assert abstract_cer_accuracy(text, text) == 1.0


# ---------------------------------------------------------------------------
# The ranking flip: complete-but-noisy MUST outscore a truncation under CER
# ---------------------------------------------------------------------------
def _reference() -> str:
    # A realistic, deterministic Arabic reference of meaningful length.
    return (
        "إدارة تمويل الأنشطة الطلابية بجامعة الملك خالد وهدفت الدراسة إلى تقديم "
        "تصور مقترح لتطوير آليات ومتطلبات ومعوقات إدارة التمويل من وجهة نظر عينة البحث "
    ) * 3


def _truncate(text: str, frac: float) -> str:
    return text[: int(len(text) * frac)]


def _scatter_noise(text: str) -> str:
    # Deterministic OCR-like corruption: drop every 6th char, substitute every 7th.
    out = []
    for i, ch in enumerate(text):
        if i % 6 == 0:
            continue  # deletion
        if i % 7 == 0 and ch.strip():
            out.append("ك" if ch != "ك" else "ط")  # substitution with a real letter
            continue
        out.append(ch)
    return "".join(out)


def test_complete_noisy_outscores_truncation_under_cer() -> None:
    ref = _reference()
    truncated = _truncate(ref, 0.60)  # perfect first 60%, then stops (VLM failure)
    noisy = _scatter_noise(ref)  # full page, scattered errors (OCR failure)

    cer_trunc = abstract_cer_accuracy(ref, truncated)
    cer_noisy = abstract_cer_accuracy(ref, noisy)

    # The whole point of the rebuild: CER ranks the COMPLETE transcription higher.
    assert cer_noisy > cer_trunc  # type: ignore[operator]

    # And the flip is real — legacy difflib ranks them the WRONG way round
    # (the truncation's contiguous prefix scores higher than the noisy-but-complete
    # page). This is exactly why difflib must never drive a decision again.
    d_trunc = difflib.SequenceMatcher(None, ref, truncated).ratio()
    d_noisy = difflib.SequenceMatcher(None, ref, noisy).ratio()
    assert d_trunc > d_noisy


# ---------------------------------------------------------------------------
# Layer 1 — hamza/madda folding, SPLIT by base letter (Step 21 correction)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "text,expected",
    [
        ("أحمد", "احمد"),  # hamza above on alef
        ("الإشراف", "الاشراف"),  # hamza below on alef
        ("آلة", "الة"),  # madda on alef (ة untouched by Layer 1)
    ],
)
def test_layer1_folds_alef_seated_hamza(text: str, expected: str) -> None:
    # Alef-seated hamza/madda is only a small mark on a base that stays alef — a
    # trivial, very common spelling variation — so it folds to a match.
    assert strip_combining_marks(text) == expected


@pytest.mark.parametrize(
    "text",
    [
        "مؤسسة",  # waw-seated hamza ؤ
        "مسؤولية",  # waw-seated hamza ؤ
        "مسؤول",  # waw-seated hamza ؤ
        "رئيس",  # ya-seated hamza ئ
        "بيئة",  # ya-seated hamza ئ
    ],
)
def test_layer1_keeps_waw_ya_seated_hamza(text: str) -> None:
    # The base GLYPH changes (ؤ↔و, ئ↔ي), so a confusion here is a REAL recognition
    # error — Layer 1 must NOT fold it. The word passes through unchanged.
    assert strip_combining_marks(text) == text


@pytest.mark.parametrize(
    "reference,ocr_output",
    [
        ("مؤسسة", "مواسسة"),  # ؤ misread as و + ا
        ("مسؤولية", "مسوولية"),  # ؤ misread as و
        ("رئيس", "ريس"),  # ئ dropped
    ],
)
def test_waw_ya_hamza_confusion_scores_as_error(reference: str, ocr_output: str) -> None:
    # A waw/ya-seated hamza the OCR turned into a plain waw/ya (or dropped) must NOT
    # score a perfect match — this is the title/name error we can least afford to miss.
    assert abstract_cer_accuracy(reference, ocr_output) < 1.0  # type: ignore[operator]


def test_alef_hamza_confusion_still_folds_to_match() -> None:
    # The complementary case: an alef-hamza spelling variation still scores perfect.
    assert abstract_cer_accuracy("أحمد", "احمد") == 1.0
    assert abstract_cer_accuracy("الأنشطة الطلابية", "الانشطة الطلابية") == 1.0


def test_layer1_strips_harakat_and_shadda() -> None:
    # Tashkeel is never an accuracy criterion (the tashkeel rule (c) of [DOC r31]), shadda included → dropped.
    with_shadda = "د" + SHADDA + "رس"
    assert SHADDA not in strip_combining_marks(with_shadda)
    assert strip_combining_marks(with_shadda) == "درس"
    # A fatha (incidental vocalisation) → removed.
    with_fatha = "د" + FATHA + "رس"
    assert FATHA not in strip_combining_marks(with_fatha)
    assert strip_combining_marks(with_fatha) == "درس"


def test_layer1_is_inside_normalize_basic() -> None:
    # normalize_basic is run_eval._norm; it must apply Layer 1 (so أحمد == احمد on
    # metadata exact-match) and turn None into "".
    assert normalize_basic("أحمد") == "احمد"
    assert normalize_basic(None) == ""
    assert normalize_basic("  احمد  ") == "احمد"
    # The alef/waw split holds on METADATA too (Step 21): alef-hamza folds to a match,
    # but waw/ya-hamza stays a real difference — everywhere, not only in the abstract.
    assert normalize_basic("أحمد") == normalize_basic("احمد")  # folds → match
    assert normalize_basic("مسؤولية") != normalize_basic("مسوولية")  # kept → mismatch


# ---------------------------------------------------------------------------
# Layer 2 — ى→ي and ة→ه folding
# ---------------------------------------------------------------------------
@pytest.mark.parametrize(
    "text,expected",
    [
        ("إلى", "إلي"),  # alef maksura → yeh (hamza left to Layer 1)
        ("مدرسة", "مدرسه"),  # teh marbuta → heh
        ("مكتبة كبرى", "مكتبه كبري"),
        ("علي", "علي"),  # already yeh → unchanged
    ],
)
def test_layer2_folds_maksura_and_marbuta(text: str, expected: str) -> None:
    assert fold_arabic_letters(text) == expected


def test_layer2_recovers_maksura_marbuta_confusion_under_cer() -> None:
    # A transcription that ONLY confuses ة/ى should score a perfect CER once Layer 2
    # folds them (the confusion is trivial and a cataloguer would not fix it).
    ref = "المدرسة الكبرى تسعى إلى تنمية القدرة"
    confused = ref.replace("ة", "ه").replace("ى", "ي")
    assert abstract_cer_accuracy(ref, confused) == 1.0


# ---------------------------------------------------------------------------
# Layer 3 — heavier foldings are deliberately NOT applied
# ---------------------------------------------------------------------------
def test_layer3_does_not_strip_article() -> None:
    # The definite article ال is NOT stripped (it carries meaning).
    assert normalize_for_scoring("الكتاب") == "الكتاب"
    # Shadda leaves the full scoring pipeline (Layer 1 drops it with every other mark):
    # a transcription with or without it scores the same (the tashkeel rule (c)).
    assert normalize_for_scoring("د" + SHADDA + "رس") == "درس"
    assert abstract_cer_accuracy("د" + SHADDA + "رس", "درس") == 1.0
    # A real letter-level error (not a trivial ة/ى or hamza case) is NOT hidden:
    # درس vs درص differ by one letter → CER strictly below 1.0.
    assert abstract_cer_accuracy("درس", "درص") < 1.0  # type: ignore[operator]


# ---------------------------------------------------------------------------
# Empty / None handling
# ---------------------------------------------------------------------------
def test_empty_and_none_handling() -> None:
    # Both empty (item legitimately has no abstract, model returned none) → None,
    # so the report keeps it out of the transcription-quality average.
    assert abstract_cer_accuracy(None, None) is None
    assert abstract_cer_accuracy("", "") is None
    assert abstract_cer_accuracy("   ", None) is None
    # One-sided empty → 0.0 (a real miss, either direction).
    assert abstract_cer_accuracy("نص موجود", None) == 0.0
    assert abstract_cer_accuracy(None, "نص مُختلَق") == 0.0
    # cer_accuracy on raw strings mirrors that.
    assert cer_accuracy("abc", "") == 0.0
    assert cer_accuracy("", "") == 1.0


# ---------------------------------------------------------------------------
# Digit / punctuation-heavy string: CER stays sane & monotonic
# (this is where difflib went non-monotonic)
# ---------------------------------------------------------------------------
def test_cer_monotonic_on_digit_punctuation_heavy_string() -> None:
    ref = "التاريخ: ١٤٤٦هـ، الموافق ٢٠٢٥م. (المتوسط ٣٫٤١، الانحراف ١٫٠١، الدلالة ٠٫٠٥)"
    n_ref = normalize_for_scoring(ref)

    # Identical → perfect.
    assert cer_accuracy(n_ref, n_ref) == 1.0

    # One changed digit, then three changed digits: CER must decrease monotonically
    # and stay sane (close to 1 - k/len), not swing around the way difflib did.
    one = normalize_for_scoring(ref.replace("١٤٤٦", "١٤٤٧"))  # 1 digit off
    three = normalize_for_scoring(ref.replace("١٤٤٦", "٧٧٧٧"))  # ~4 digits off
    acc_one = cer_accuracy(n_ref, one)
    acc_three = cer_accuracy(n_ref, three)

    assert 1.0 > acc_one > acc_three > 0.0
    # "Sane" = a handful of edits only costs a handful of points on a ~70-char string.
    assert acc_one > 0.95


# ---------------------------------------------------------------------------
# collapse_ws (shared helper) still behaves
# ---------------------------------------------------------------------------
def test_collapse_ws() -> None:
    assert collapse_ws("  a\n\t b   c ") == "a b c"
    assert collapse_ws(None) == ""
