"""The scorers (evals/scoring.py; CLAUDE_V3 §3.2 and §3.4; the S-04 spec's AC-1 to AC-3, S-12's AC-11, S-14's AC-1), on
synthetic text only (R-10): field_strict and field_lenient with each fold, the list join, null truths and edits; the
critical errors; the page scorers (the joined page, abstract_acc, pooled accuracy, longest_deletion_run, word_recall)
and §3.4's catastrophic checks; edit_burden; tashkeel never counted on either side (rule (c) of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r31]) while the alef forms fold and the hamza on waw and yeh stays (decision 3 (a) of
[DOC r32], confirmed as decision 2 of [DOC r49]); punctuation spacing never counted either (decision 1 of [DOC r49]),
nor which decimal mark stands between two digits (decision 3 of [DOC r51])."""

import random
import re
import unicodedata
from pathlib import Path

import pytest

from evals.abstract_metric import PUNCTUATION_MARKS, abstract_cer_accuracy, normalize_basic
from evals.scoring import (
    METRICS,
    FieldScore,
    Value,
    distance,
    edit_burden,
    label_errors,
    lenient_operand,
    longest_deletion_run,
    page_operand,
    plain_operand,
    pooled_accuracy,
    score_field,
    score_page,
    strict_operand,
    word_recall,
    word_tokens,
    wrong_year_digits,
)
from libtool.domain.edit_distance import levenshtein
from libtool.extraction.flags import metadata_flags
from libtool.extraction.tashkeel import TASHKEEL
from libtool.extraction.validators import validate_metadata
from libtool.settings import load_settings

RULES = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction.flags
SHARE = 0.70  # §2's language share, as the runner passes it from settings
DECIMAL_MARKS = (",", "\u060c", "\u066b")  # the comma, the Arabic comma, the Arabic decimal separator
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


# --- Punctuation spacing never counts (decision 1 of [DOC r49]); spaces between words, and at a dash or slash, do -----


@pytest.mark.parametrize("mark", list(PUNCTUATION_MARKS))
def test_a_space_beside_a_punctuation_mark_is_not_scored(mark: str) -> None:
    assert unicodedata.category(mark).startswith("P")  # so field_lenient@v1, which reads it as a space, never changed
    spaced = [f"alpha {mark} beta gamma", f"alpha{mark} beta gamma", f"alpha {mark}beta gamma"]
    for reference in spaced:
        for actual in (*spaced, f"alpha{mark}beta gamma"):
            field = score_field("title", reference, actual, scored=True)
            assert (field.strict, field.edits) == (True, 0)
            page = score_page(reference, actual, looped=False, deciding_share=SHARE)
            assert (page.accuracy, page.edits, page.deletion_run, page.word_recall) == (1.0, 0, 0, 1.0)


def test_the_marks_are_the_owners_list_and_nothing_else_is_ignored() -> None:
    assert set(".\u060c,\u061b;:\u061f?!") < set(PUNCTUATION_MARKS)
    assert all(mark in PUNCTUATION_MARKS for mark in "\"'\u00ab\u00bb\u201c\u201d\u2018\u2019()[]{}\ufd3e\ufd3f")
    assert len(set(PUNCTUATION_MARKS)) == len(PUNCTUATION_MARKS) == 31
    for reference, actual in (
        ("alpha beta", "alphabeta"),  # a space between words
        ("alpha - beta", "alpha-beta"),  # a dash, not on the list
        ("1445 / 2024", "1445/2024"),  # a slash, not on the list
        ("alpha, beta", "alpha beta"),  # the mark itself still counts
    ):
        assert score_field("title", reference, actual, scored=True).edits > 0
        assert score_page(reference, actual, looped=False, deciding_share=SHARE).edits > 0


def test_dropping_the_space_at_a_mark_joins_no_words() -> None:
    assert word_tokens("alpha,beta gamma(delta)epsilon") == ["alpha,", "beta", "gamma(", "delta)", "epsilon"]
    assert word_tokens("alpha beta") == ["alpha", "beta"] and word_tokens("") == []
    line = [f"{word}," for word in WORDS]
    spaced, tight = " ".join(line).replace(",", " , "), " ".join(line)
    dropped = " ".join(line[:5] + line[13:])  # eight words left out, each with its comma
    assert score_page(spaced, dropped, looped=False, deciding_share=SHARE).deletion_run == 8
    assert score_page(tight, dropped, looped=False, deciding_share=SHARE).deletion_run == 8


def test_field_lenient_keeps_its_version_since_no_value_of_it_changes() -> None:
    # It reads every punctuation mark as a space already, so its operand is the same with or without the two rules: a
    # copy of the text whose marks are spaces from the start gives neither rule anything to change, for any text.
    rng = random.Random(49)  # noqa: S311 - a seeded test, nothing secret
    alphabet = [
        *PUNCTUATION_MARKS,
        *DECIMAL_MARKS * 4,
        "\u066c",
        *"    ab\u0627\u0647\u0640\u2013-/A",
        *"12\u0661\u0662" * 4,
    ]
    decimals = 0
    for _ in range(4_000):
        text = "".join(rng.choices(alphabet, k=24))
        spaced = "".join(" " if unicodedata.category(c).startswith("P") else c for c in normalize_basic(text))
        assert lenient_operand(text) == lenient_operand(spaced)
        decimals += re.search(rf"\d[{''.join(DECIMAL_MARKS)}]\d", text) is not None
    assert decimals > 500  # the decimal marks' rule had something to fold in many of them


# --- Which decimal mark never counts (decision 3 of [DOC r51]); only between two digits ------------------------------


@pytest.mark.parametrize(("one", "two"), [("3", "4"), ("\u0663", "\u0664"), ("\u06f3", "\u06f4"), ("3", "\u0664")])
def test_the_three_decimal_marks_are_one_between_two_digits(one: str, two: str) -> None:
    for reference in DECIMAL_MARKS:
        for actual in DECIMAL_MARKS:
            texts = f"mean {one}{reference}{two} of", f"mean {one}{actual}{two} of"
            field = score_field("title", *texts, scored=True)
            assert (field.strict, field.lenient, field.edits) == (True, True, 0)
            page = score_page(*texts, looped=False, deciding_share=SHARE)
            assert (page.accuracy, page.edits, page.deletion_run, page.word_recall) == (1.0, 0, 0, 1.0)
            burden = edit_burden({"abstract": texts[0]}, {"abstract": texts[1]})
            assert (burden.total, burden.total_plain) == (0, 0)


def test_a_list_of_numbers_spaced_on_one_side_only_reads_the_same() -> None:
    # Folded before the punctuation spacing goes, "1, 2" would keep its comma and "1\u060c2" would not.
    lists = ["1, 2, 3", "1,2,3", "1\u060c 2\u060c 3", "1\u060c2\u060c3", "1 , 2 \u060c3"]
    for reference in lists:
        for actual in lists:
            assert score_field("title", reference, actual, scored=True).edits == 0
            assert score_page(reference, actual, looped=False, deciding_share=SHARE).word_recall == 1.0


@pytest.mark.parametrize(
    ("reference", "actual"),
    [
        ("alpha, beta", "alpha\u060c beta"),  # between two letters
        ("3, beta", "3\u060c beta"),  # beside one letter, on either side
        ("alpha, 3", "alpha\u060c 3"),
        ("alpha 3,", "alpha 3\u060c"),  # at the end
        ("3,4", "3.4"),  # a full stop
        ("3,400", "3\u066c400"),  # the thousands separator
        ("3,4", "34"),  # the mark itself still counts
        ("3,4", "3,5"),
    ],
)
def test_a_mark_beside_a_letter_and_any_other_mark_still_count(reference: str, actual: str) -> None:
    assert score_field("title", reference, actual, scored=True).edits == 1
    assert score_page(reference, actual, looped=False, deciding_share=SHARE).edits == 1
    assert edit_burden({"title": reference}, {"title": actual}).total_plain == 1


def test_the_metrics_names_carry_their_versions() -> None:
    assert METRICS == {
        "field_strict": "field_strict@v3",
        "field_lenient": "field_lenient@v1",
        "abstract_acc": "abstract_acc@v3",
        "longest_deletion_run": "longest_deletion_run@v3",
        "word_recall": "word_recall@v3",
        "edit_burden": "edit_burden@v3",
    }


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
        ("1445هـــ / 2024م", "1445هـ / 2024م", False),  # strokes after the Hijri marker, no digit (item10's kind)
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


def test_the_faster_distance_and_accuracy_are_the_ported_ones_on_every_pair() -> None:
    draw = random.Random(20261222)  # noqa: S311 - synthetic pairs, nothing secret
    pairs = [("", ""), ("a", ""), ("", "a"), ("aa", "aaa"), ("aba", "a"), ("ab", "ba")]
    for _ in range(400):
        text = "".join(draw.choices("ab c.", k=draw.randrange(14)))
        cut, more = draw.randrange(len(text) + 1), "".join(draw.choices("ab c.", k=draw.randrange(4)))
        pairs += [(text, text[:cut] + more + text[cut + draw.randrange(3) :]), (text, text[::-1])]
    for one, other in pairs:
        assert distance(one, other) == levenshtein(one, other), (one, other)
        page = score_page(one, other, looped=False, deciding_share=SHARE)
        assert page.accuracy == abstract_cer_accuracy(one, other), (one, other)


# --- edit_burden (S-12's AC-11): the eight fields, metadata and abstract apart, and without L1 ------------------------


def test_edit_burden_sums_the_eight_fields_metadata_and_abstract_apart() -> None:
    reference: dict[str, Value] = {
        "title": "Alpha: beta",
        "author": "أحمد",  # an alef-seated hamza: folded by L1, counted without it
        "supervisors": ("Gamma Delta", "Epsilon"),
        "year": "2024",
        "college": None,
        "department": "Zeta",
        "language": "english",  # derived, never typed: not in the burden
        "abstract": "one two three.\n\nfour five",
        "keywords": "one; two",
    }
    output = reference | {
        "title": "Alpha : beta",  # punctuation spacing: never scored
        "author": "احمد",
        "supervisors": ["Gamma Delta", "Epsilom"],  # 1
        "year": None,  # 4 typed
        "college": "Eta",  # 3 deleted
        "language": "arabic",
        "abstract": "one two three. four fave",  # 1; the page break is whitespace
        "keywords": None,  # 7 typed: the space after ";" is not scored
    }
    burden = edit_burden(reference, output)
    assert (burden.metadata, burden.abstract, burden.total) == (8, 8, 16)
    assert (burden.metadata_plain, burden.abstract_plain, burden.total_plain) == (9, 8, 17)
    assert edit_burden(reference, reference).total_plain == 0


def test_edit_burden_of_one_component_leaves_the_other_part_zero() -> None:
    abstract = {"abstract": "alpha beta", "keywords": None}
    burden = edit_burden(abstract, {})  # the call failed: every character typed
    assert (burden.metadata, burden.abstract, burden.total) == (0, 10, 10)


def test_the_plain_operand_ignores_tashkeel_and_spacing_but_keeps_every_letter_form() -> None:
    assert plain_operand(_vocalized(ARABIC)) == plain_operand(ARABIC)
    assert plain_operand("أ") == plain_operand(unicodedata.normalize("NFD", "أ")) != plain_operand("ا")
    assert plain_operand("Alpha ,\n beta") == "Alpha,beta" and plain_operand(None) == ""
