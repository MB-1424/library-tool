# Ported from V2 tests/test_duplicates.py at v2-final (4b243bb) in S-08 (R-25): its 31 test items unchanged; this
# header, the imports, the annotations mypy --strict needs, ruff format's layout and V3 file names differ. The real rows
# stay as V2 pinned them (R-10's exception for V2's tests).
"""
Unit tests for libtool/records/duplicates.py (V2 Step 11 — duplicate detection).

The load-bearing cases are the ones taken from the project's OWN database, where
records 7 and 8 are records 5 and 6 re-photographed and re-extracted. Record 8's
title differs from record 6's by a single character ("Saudi Arabia" ->
"Saudi Arbia"), which is why a literal string comparison is not enough and why
these strings are pinned here verbatim rather than invented.
"""

from typing import Any

import pytest

from libtool.records import duplicates

# --- verbatim from data/library.db --------------------------------------------
TITLE_5 = "دور القيادة التحويلية في دعم البيئة الاستراتيجية (دراسة تطبيقية على جامعة الملك خالد)"
AUTHOR_5 = "عهود جبران آل مفرج"
# Record 7: the same thesis, extracted again — identical output this time.
TITLE_7, AUTHOR_7 = TITLE_5, AUTHOR_5

TITLE_6 = (
    "الانفراط في السيرة الذاتية في المملكة العربية السعودية\n"
    "دراسة موضوعاتية\n"
    "Alienation in Autobiography in Saudi Arabia\n"
    "A thematic Study"
)
AUTHOR_6 = "أمل بنت محمود بن عبد الله المنتشري"
# Record 8: the same thesis, extracted again — one character lost by the model.
TITLE_8 = TITLE_6.replace("Saudi Arabia", "Saudi Arbia")
AUTHOR_8 = AUTHOR_6

# An unrelated thesis, for the false-positive checks.
TITLE_4 = "تأثير الذكاء الاصطناعي في تحسين فهرسة المكتبات الجامعية"
AUTHOR_4 = "عبد الرحمن محمد الزهراني"


def rec(rid: int, title: str, author: str) -> dict[str, Any]:
    return {"id": rid, "title": title, "author": author}


LIVE_RECORDS = [
    rec(4, TITLE_4, AUTHOR_4),
    rec(5, TITLE_5, AUTHOR_5),
    rec(6, TITLE_6, AUTHOR_6),
]


# ---------------------------------------------------------------------------
# normalize
# ---------------------------------------------------------------------------
def test_normalize_collapses_whitespace_and_newlines() -> None:
    """Bilingual titles arrive with newlines between the halves."""
    assert duplicates.normalize("أ\n ب  \t ج") == "أ ب ج".replace("أ", "ا")


def test_normalize_folds_alef_variants() -> None:
    assert duplicates.normalize("أحمد") == duplicates.normalize("احمد")
    assert duplicates.normalize("إبراهيم") == duplicates.normalize("ابراهيم")
    assert duplicates.normalize("آمال") == duplicates.normalize("امال")


def test_normalize_folds_teh_marbuta_and_alef_maksura() -> None:
    assert duplicates.normalize("دراسة") == duplicates.normalize("دراسه")
    assert duplicates.normalize("مصطفى") == duplicates.normalize("مصطفي")


def test_normalize_strips_diacritics_and_tatweel() -> None:
    assert duplicates.normalize("الذَّاتِيَّة") == duplicates.normalize("الذاتية")
    assert duplicates.normalize("مكـــتبة") == duplicates.normalize("مكتبة")


def test_normalize_unifies_digit_scripts() -> None:
    """A year written in Arabic-Indic or Persian digits is the same year."""
    assert duplicates.normalize("١٤٤٣") == "1443"
    assert duplicates.normalize("۱۴۴۳") == "1443"


def test_normalize_drops_punctuation_but_keeps_word_boundaries() -> None:
    """Punctuation becomes a space, so 'أ.ب' still reads as two tokens."""
    assert duplicates.normalize("(دراسة تطبيقية)") == duplicates.normalize("دراسة تطبيقية")
    assert duplicates.normalize("ا.ب") == "ا ب"


def test_normalize_casefolds_latin() -> None:
    assert duplicates.normalize("A Thematic STUDY") == "a thematic study"


@pytest.mark.parametrize("value", [None, "", "   ", "\n\t"])
def test_normalize_blank_inputs_give_empty_string(value: str | None) -> None:
    assert duplicates.normalize(value) == ""


# ---------------------------------------------------------------------------
# similarity — the numbers the threshold was chosen from
# ---------------------------------------------------------------------------
def test_identical_titles_score_one() -> None:
    assert duplicates.similarity(TITLE_5, TITLE_7) == 1.0


def test_one_character_ocr_difference_stays_near_one() -> None:
    """Records 6 and 8: the case a literal equality check misses."""
    assert duplicates.similarity(TITLE_6, TITLE_8) > 0.99
    assert TITLE_6 != TITLE_8  # ...and they really are different strings


def test_unrelated_titles_score_far_below_the_threshold() -> None:
    """The nearest non-duplicate pair in the live data, with room to spare."""
    assert duplicates.similarity(TITLE_4, TITLE_5) < 0.5


def test_similarity_with_a_blank_side_is_zero() -> None:
    assert duplicates.similarity("", TITLE_5) == 0.0
    assert duplicates.similarity(TITLE_5, None) == 0.0


# ---------------------------------------------------------------------------
# find_duplicates
# ---------------------------------------------------------------------------
def test_finds_the_exact_duplicate() -> None:
    """Record 7 against the log must surface record 5."""
    matches = duplicates.find_duplicates(TITLE_7, AUTHOR_7, LIVE_RECORDS)
    assert [m["id"] for m in matches] == [5]


def test_finds_the_one_character_off_duplicate() -> None:
    """Record 8 against the log must surface record 6 — the whole point of Step 11."""
    matches = duplicates.find_duplicates(TITLE_8, AUTHOR_8, LIVE_RECORDS)
    assert [m["id"] for m in matches] == [6]


def test_unrelated_item_matches_nothing() -> None:
    assert duplicates.find_duplicates(TITLE_4, AUTHOR_4, [rec(5, TITLE_5, AUTHOR_5)]) == []


def test_same_author_different_thesis_is_not_a_duplicate() -> None:
    """Both fields must clear the bar; a shared supervisor-style name is not enough."""
    matches = duplicates.find_duplicates(
        "عنوان مختلف تمامًا عن الرسالة الأخرى في كل شيء", AUTHOR_5, [rec(5, TITLE_5, AUTHOR_5)]
    )
    assert matches == []


def test_same_title_different_author_is_not_a_duplicate() -> None:
    matches = duplicates.find_duplicates(TITLE_5, "اسم مؤلف آخر مختلف", [rec(5, TITLE_5, AUTHOR_5)])
    assert matches == []


@pytest.mark.parametrize(
    "title, author",
    [("", AUTHOR_5), (TITLE_5, ""), (None, None), ("   ", "   ")],
)
def test_a_blank_field_disables_the_check(title: str, author: str) -> None:
    """With one field blank the rule would degrade to a single-field match."""
    assert duplicates.find_duplicates(title, author, LIVE_RECORDS) == []


def test_empty_log_matches_nothing() -> None:
    assert duplicates.find_duplicates(TITLE_5, AUTHOR_5, []) == []


def test_exclude_id_stops_a_record_matching_itself() -> None:
    matches = duplicates.find_duplicates(TITLE_5, AUTHOR_5, LIVE_RECORDS, exclude_id=5)
    assert matches == []


def test_all_copies_are_returned_in_input_order() -> None:
    """Records 1-3 in the live database are three copies of one thesis."""
    log = [rec(3, TITLE_5, AUTHOR_5), rec(2, TITLE_5, AUTHOR_5), rec(1, TITLE_5, AUTHOR_5)]
    assert [m["id"] for m in duplicates.find_duplicates(TITLE_5, AUTHOR_5, log)] == [3, 2, 1]


def test_records_are_returned_untouched() -> None:
    """The caller's display fields must survive the round trip."""
    row = {"id": 5, "title": TITLE_5, "author": AUTHOR_5, "dm": "أمس", "status": "extracted"}
    assert duplicates.find_duplicates(TITLE_5, AUTHOR_5, [row])[0] is row


def test_missing_keys_do_not_raise() -> None:
    """A malformed row must be skipped, not crash the review screen."""
    assert duplicates.find_duplicates(TITLE_5, AUTHOR_5, [{"id": 1}, {}]) == []


def test_threshold_is_honoured() -> None:
    """A pair below the bar is excluded; the same pair with a lower bar is not."""
    log = [rec(5, TITLE_5, AUTHOR_5)]
    half = TITLE_5[: len(TITLE_5) // 2]
    assert duplicates.find_duplicates(half, AUTHOR_5, log) == []
    assert duplicates.find_duplicates(half, AUTHOR_5, log, threshold=0.5) != []


def test_the_fast_path_agrees_with_the_slow_one() -> None:
    """The difflib prefilters are an optimisation; they must not change answers."""
    pairs = [
        (TITLE_5, TITLE_7),
        (TITLE_6, TITLE_8),
        (TITLE_4, TITLE_5),
        (AUTHOR_4, AUTHOR_5),
        (AUTHOR_6, AUTHOR_8),
        (TITLE_5, TITLE_5[:20]),
    ]
    for left, right in pairs:
        left_n, right_n = duplicates.normalize(left), duplicates.normalize(right)
        fast = duplicates._similar_enough(left_n, right_n, duplicates.DUPLICATE_THRESHOLD)
        slow = duplicates.similarity(left, right) >= duplicates.DUPLICATE_THRESHOLD
        assert fast is slow, (left[:30], right[:30])
