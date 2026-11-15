"""The S-04 scorers (evals/scoring.py; CLAUDE_V3 §3.2 and §3.4; the S-04 spec's AC-1 to AC-3), on synthetic text only
(R-10): field_strict@v1 and field_lenient@v1 with each fold, the list join, null truths and edits; the critical errors;
the page scorers (the joined page, abstract_acc@v1, pooled accuracy, longest_deletion_run@v1, word_recall@v1) and §3.4's
catastrophic checks; tashkeel never counted on either side (the tashkeel rule (c) of CLAUDE_V3_HISTORY_2026Q4.md
[DOC r31]) while the alef forms fold and the hamza on waw and yeh stays (decision 3 (a) of [DOC r32])."""

from pathlib import Path

import pytest

from evals.abstract_metric import abstract_cer_accuracy
from evals.scoring import (
    FieldScore,
    PageScore,
    edit_burden,
    label_errors,
    lenient_operand,
    longest_deletion_run,
    page_operand,
    pooled_accuracy,
    score_field,
    score_page,
    strict_operand,
    word_recall,
    wrong_year_digits,
)
from libtool.extraction.flags import metadata_flags
from libtool.extraction.tashkeel import TASHKEEL
from libtool.extraction.validators import validate_metadata
from libtool.settings import load_settings

RULES = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction.flags
SHARE = 0.70  # §2's language share, as the runner passes it from settings
# Synthetic Arabic words (not names): «نص» text, «تجريبي» trial, «مكتبة» library, «جامعة» university.
ARABIC = "نص تجريبي عن مكتبة جامعة"
WORDS = [f"word{n}" for n in range(20)]


def _vocalized(text: str) -> str:
    """`text` with every mark of §2's tashkeel set after its first letter, as a vocalized print could carry them."""
    return text[0] + "".join(map(chr, TASHKEEL)) + text[1:]


# --- AC-1: tashkeel never counts; the alef fold and the waw and yeh hamza stay -----------------------------------


def test_tashkeel_scores_equal_on_every_scorer() -> None:
    vocalized = _vocalized(ARABIC)
    assert vocalized != ARABIC
    assert strict_operand(vocalized) == strict_operand(ARABIC)
    assert lenient_operand(vocalized) == lenient_operand(ARABIC)
    field = score_field("title", ARABIC, vocalized, scored=True)
    assert (field.strict, field.lenient, field.edits) == (True, True, 0)
    page = score_page(ARABIC, vocalized, looped=False, deciding_share=SHARE)
    assert (page.accuracy, page.edits, page.deletion_run, page.word_recall, page.catastrophic) == (1.0, 0, 0, 1.0, ())


def test_alef_forms_fold_and_waw_and_yeh_hamza_stay() -> None:
    assert strict_operand("أنشطة إدارة آفاق") == strict_operand("انشطة ادارة افاق")
    assert strict_operand("مسؤول") != strict_operand("مسوول")
    assert strict_operand("قائمة") != strict_operand("قايمة")


# --- AC-2: the field scorers --------------------------------------------------------------------------------------


def test_strict_operand_joins_a_list_in_printed_order_and_collapses_whitespace() -> None:
    assert strict_operand(["Alpha  Beta", "Gamma\nDelta"]) == "Alpha Beta Gamma Delta"
    assert strict_operand("  Alpha \t Beta\n") == "Alpha Beta"
    assert strict_operand(None) == strict_operand([]) == ""
    assert score_field("supervisors", "Alpha Beta Gamma Delta", ["Alpha Beta", "Gamma Delta"], scored=True).strict
    assert not score_field("supervisors", "Alpha Beta Gamma Delta", ["Gamma Delta", "Alpha Beta"], scored=True).strict


@pytest.mark.parametrize(
    ("reference", "actual"),
    [
        ("1445هـ", "1445ه"),  # tatweel
        ("Part one \u2013 part two", "Part one - part two"),  # a dash form
        ("١٤٤٥", "1445"),  # Arabic-Indic digits
        ("۲۰۲۴", "2024"),  # Extended Arabic-Indic digits
        ("Title: Subtitle", "Title Subtitle"),  # punctuation
        ("1445هـ - 2024م", "1445هـ / 2024م"),  # ds@v1's dash against §2's slash
        ("نص، تجريبي", "نص تجريبي"),
        ("ALPHA Beta", "alpha beta"),  # letter case
    ],
)
def test_each_lenient_fold_matches_where_strict_does_not(reference: str, actual: str) -> None:
    score = score_field("year", reference, actual, scored=True)
    assert not score.strict
    assert score.lenient


def test_lenient_still_tells_different_words_apart() -> None:
    assert not score_field("title", "Alpha Beta", "Alpha Gamma", scored=True).lenient
    assert not score_field("year", "1445", "1446", scored=True).lenient


@pytest.mark.parametrize(
    ("reference", "actual", "strict", "invented", "missed"),
    [
        (None, None, True, False, False),
        (None, [], True, False, False),
        ([], None, True, False, False),
        (None, "Alpha", False, True, False),
        (None, ["Alpha"], False, True, False),
        ("Alpha", None, False, False, True),
        ("Alpha", [], False, False, True),
        ("Alpha", "Alpha", True, False, False),
    ],
)
def test_null_truths(
    reference: str | list[str] | None, actual: str | list[str] | None, strict: bool, invented: bool, missed: bool
) -> None:
    score = score_field("college", reference, actual, scored=True)
    assert (score.strict, score.invented, score.missed) == (strict, invented, missed)


def test_edits_and_reference_length_are_counted_on_the_strict_operands() -> None:
    score = score_field("author", "Alpha  Beta", "Alpha Bets", scored=False)
    assert score == FieldScore("author", False, False, False, 1, 10, False, False)
    assert score_field("author", "Alpha", None, scored=True).edits == 5


@pytest.mark.parametrize(
    ("reference", "actual", "wrong"),
    [
        ("١٤٤٥هـ / ٢٠٢٤م", "1445هـ / 2024م", False),
        ("2024م / 1445هـ", "1445هـ / 2024م", False),  # the same years in another order
        ("1445هـ / 2024م", "1445هـ / 2023م", True),
        ("2024", "2025", True),
        ("2024", None, False),  # missed, not wrong digits
        (None, "2024", False),  # invented, not wrong digits
        ("2024", "no year", False),
    ],
)
def test_wrong_year_digits(reference: str | None, actual: str | None, wrong: bool) -> None:
    assert wrong_year_digits(reference, actual) is wrong


def test_a_label_or_rank_in_a_value_is_a_critical_error_through_flags() -> None:
    labelled = validate_metadata(
        {
            "title_main": "Title",
            "author": "Dr. Alpha Beta",
            "supervisors": ["Gamma Delta"],
            "college_forms": ["Prepared by"],
        }
    )
    assert label_errors(metadata_flags(labelled, rules=RULES)) == {"author", "college"}
    clean = validate_metadata({"title_main": "Title", "author": "Alpha Beta", "supervisors": ["Gamma Delta"]})
    assert label_errors(metadata_flags(clean, rules=RULES)) == frozenset()


# --- AC-3: the page scorers and §3.4's catastrophic checks ---------------------------------------------------------


def test_a_page_is_its_header_text_and_keywords_top_to_bottom() -> None:
    assert page_operand("Head", "Body text", "one, two") == "Head\nBody text\none, two"
    assert page_operand(None, "Body text", None) == "Body text"
    assert page_operand(None, None, None) == ""


def test_page_accuracy_is_abstract_cer_accuracy_and_edits_count_the_normalized_text() -> None:
    reference, output = "alpha beta gamma delta", "alpha beta gamma delte"
    score = score_page(reference, output, looped=False, deciding_share=SHARE)
    assert score.accuracy == abstract_cer_accuracy(reference, output)
    assert (score.edits, score.reference_chars) == (1, 22)
    assert score_page(None, None, looped=False, deciding_share=SHARE).accuracy is None


def test_pooled_accuracy_is_total_edits_over_total_reference_characters() -> None:
    pages = [
        score_page("a" * 10, "a" * 9 + "b", looped=False, deciding_share=SHARE),
        score_page("c" * 30, "c" * 27 + "ddd", looped=False, deciding_share=SHARE),
    ]
    assert pooled_accuracy(pages) == pytest.approx(1 - 4 / 40)
    assert pooled_accuracy([]) is None


def test_longest_deletion_run_finds_a_dropped_line() -> None:
    dropped = WORDS[:5] + WORDS[13:]  # eight consecutive words left out
    assert longest_deletion_run(WORDS, dropped) == 8
    substituted = [*WORDS[:5], "other", *WORDS[6:]]
    assert longest_deletion_run(WORDS, substituted) == 0
    assert longest_deletion_run(WORDS, WORDS[:5] + WORDS[7:] + ["added"]) == 2
    assert longest_deletion_run(WORDS, []) == 20
    assert longest_deletion_run([], WORDS) == 0


def test_word_recall_is_the_share_of_reference_words_found_as_a_multiset() -> None:
    assert word_recall(["a", "b", "b", "c"], ["b", "a", "x"]) == 0.5
    assert word_recall(["a"], ["a", "a"]) == 1.0
    assert word_recall([], ["a"]) is None


def _checks(reference: str | None, output: str | None, *, looped: bool = False) -> tuple[str, ...]:
    return score_page(reference, output, looped=looped, deciding_share=SHARE).catastrophic


def test_catastrophic_checks_fire_on_their_case_and_not_on_a_clean_page() -> None:
    page = " ".join(WORDS)
    assert _checks(page, page) == ()
    assert _checks(page, None) == ("empty", "below_half", "deletion_run")
    assert "below_half" in _checks("alpha beta gamma delta", "omega psi chi phi")
    assert "deletion_run" in _checks(page, " ".join(WORDS[:5] + WORDS[13:]))
    assert "translated" in _checks(ARABIC, "a text about a university library")
    assert "summarised" in _checks(page, " ".join(WORDS[:8]))
    assert _checks(page, page, looped=True) == ("looped",)


def test_edit_burden_sums_the_scored_fields_and_the_pages_apart() -> None:
    fields = [
        score_field("title", "Alpha", "Alphx", scored=True),
        score_field("college", "Beta", "Gamma", scored=False),  # reported only: not in the burden
    ]
    pages: list[PageScore] = [score_page("abcd", "abce", looped=False, deciding_share=SHARE)]
    assert edit_burden(fields, pages) == (1, 1)
