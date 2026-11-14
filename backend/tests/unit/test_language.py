# Ported from V2 tests/test_derive_language.py at v2-final (4b243bb) in S-08 (R-25): its 15 test items adapted to
# §2's binary rule (owner, 2026-10-29): 14 keep their input and expected value, the bilingual title now expects None
# (neither script reaches 70% and no college or department is given); the docstring, comments, imports and
# annotations follow V3. The tests after them are new. S-11 moved the share into settings ([extraction], R-23; S7 of
# [DOC r9]): every test runs with the committed value through `partial`, the V2 items' bodies unchanged.
"""Unit tests for libtool/extraction/language.py: §2's binary language rule.

derive_language decides a record's language in code (R-18): the main title's script decides when it holds at least
70% of the title's Arabic and Latin letters (digits, spaces, punctuation and other scripts are not counted);
otherwise college and department together decide; otherwise the language stays None and the reviewer picks. It never
returns V2's "mixed".
"""

from functools import partial
from pathlib import Path

import pytest

from libtool.extraction.language import LanguageResult
from libtool.extraction.language import derive_language as derive_with_share
from libtool.settings import load_settings

SHARE = load_settings(
    Path(__file__).resolve().parents[2] / "settings.toml", None, {}
).extraction.language_deciding_share
derive_language = partial(derive_with_share, deciding_share=SHARE)


@pytest.mark.parametrize(
    "title,expected",
    [
        # Pure Arabic title → "arabic".
        ("إدارة تمويل الأنشطة الطلابية بجامعة الملك خالد", "arabic"),
        ("العنوان", "arabic"),
        # Pure English title → "english".
        ("Machine Learning for Arabic Text", "english"),
        ("Title", "english"),
        # A bilingual title where neither script reaches 70%: nothing decides here (V2 said "mixed").
        ("Machine Learning التعلم الآلي", None),
        # A mostly-English title with a single stray Arabic letter → still "english".
        ("Machine Learning for Arabic Text ا", "english"),
        # A mostly-Arabic title with a single stray Latin letter → still "arabic".
        ("إدارة تمويل الأنشطة الطلابية X", "arabic"),
        # Digits/markers are ignored: an Arabic title with Arabic-Indic digits/year.
        ("العنوان ١٤٤٣هـ", "arabic"),
        # An English title with Western digits stays "english".
        ("Deep Learning 2024", "english"),
    ],
)
def test_language_derived_from_title_script(title: str, expected: str | None) -> None:
    assert derive_language(title).language == expected


@pytest.mark.parametrize(
    "title",
    [
        None,  # missing title
        "",  # empty
        "   ",  # whitespace only
        "123",  # Western digits only
        "٢٠٢٤",  # Arabic-Indic digits only (no letters)
        "-- 12.3 --",  # punctuation + digits, no letters
    ],
)
def test_no_letters_returns_none(title: str | None) -> None:
    # No script letters to judge and no college or department → None, for the reviewer to pick (step 3).
    assert derive_language(title).language is None


# ---------------------------------------------------------------------------
# New in S-08: §2's three steps, the 70% edge, the conflict, and no "mixed"
# ---------------------------------------------------------------------------
def test_the_title_decides_first_and_wins_over_college_and_department() -> None:
    assert derive_language("Deep Learning 2024", "كلية علوم الحاسب", "قسم علوم الحاسب") == LanguageResult(
        "english", 1, True
    )
    assert derive_language("العنوان", "College of Science", None) == LanguageResult("arabic", 1, True)
    assert derive_language("العنوان", "كلية العلوم", None) == LanguageResult("arabic", 1, False)


def test_college_and_department_decide_when_the_title_does_not() -> None:
    assert derive_language("123", "كلية العلوم", "قسم الأحياء") == LanguageResult("arabic", 2, False)
    assert derive_language(None, "College of Science", None) == LanguageResult("english", 2, False)
    # V2's "mixed" title: college and department settle it.
    assert derive_language("Machine Learning التعلم الآلي", "كلية علوم الحاسب", None) == LanguageResult(
        "arabic", 2, False
    )


def test_nothing_decides_and_the_reviewer_picks() -> None:
    assert derive_language(None) == LanguageResult(None, 3, False)
    # Neither the title nor "College كلية" (7 Latin and 4 Arabic letters, 64%) reaches 70%.
    assert derive_language("Machine Learning التعلم الآلي", "College كلية", None) == LanguageResult(None, 3, False)


def test_exactly_70_percent_decides_and_just_below_does_not() -> None:
    assert SHARE == 0.70
    assert derive_language("ب" * 7 + " " + "x" * 3).language == "arabic"
    assert derive_language("x" * 7 + " " + "ب" * 3).language == "english"
    assert derive_language("ب" * 69 + " " + "x" * 31) == LanguageResult(None, 3, False)
    assert derive_language("ب" * 69 + " " + "x" * 31, "College of Science").step == 2


def test_only_arabic_and_latin_letters_count() -> None:
    # Arabic-Indic digits, Western digits, punctuation and Hebrew letters are not counted: three Latin letters decide.
    assert derive_language("abc ١٢٣ 456 — שלום!").language == "english"
    # As in V2, tatweel (U+0640, a letter to str.isalpha) counts as Arabic: 9 of 10 letters.
    assert derive_language("x" + "ـ" * 9).language == "arabic"


def test_a_conflict_needs_both_sides_to_decide_and_differ() -> None:
    assert derive_language("Deep Learning", "كلية العلوم", "قسم الفيزياء").conflict is True
    assert derive_language("Deep Learning", "College of Science", None).conflict is False
    assert derive_language("Deep Learning", None, None).conflict is False
    assert derive_language("Deep Learning", "College كلية", None).conflict is False


@pytest.mark.parametrize(
    "fields",
    [
        ("Machine Learning التعلم الآلي", None, None),
        ("Machine Learning التعلم الآلي", "College كلية", "قسم Department"),
        ("عنوان Title", "كلية College", None),
        ("", "", ""),
        ("١٢٣", None, "Department قسم"),
    ],
)
def test_mixed_is_never_returned(fields: tuple[str | None, str | None, str | None]) -> None:
    assert derive_language(*fields).language in ("arabic", "english", None)
