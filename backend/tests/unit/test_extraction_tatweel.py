"""The tatweel rule of field-contract@v2 (S-12 round 4; CLAUDE_V3 §2; the owner, 2026-12-22, [DOC r50]): the stroke that
stretches a word goes wherever it sits, a lone one with the space after it, and nothing else is touched; in a title the
tatweel after a Hijri marker stays, the marker being what year.py reads as one, and no word's own heh is taken for it.
Each text is built from code points or a marked template, so the source shows its tatweel; synthetic only (R-10)."""

import pytest

from libtool.extraction.tatweel import TATWEEL, strip_tatweel
from libtool.extraction.year import compose_year

HEH, HEH_DOACHASHMEE = "\u0647", "\u06be"


def _t(marked: str) -> str:
    """`marked` with a tatweel for each "_", which no text here prints."""
    return marked.replace("_", TATWEEL)


@pytest.mark.parametrize(
    ("printed", "typed"),
    [
        ("مح__مد", "محمد"),  # inside a word, two in a run
        ("_كتاب_", "كتاب"),  # at either end of a word
        ("ع_ب_د الل_ه", "عبد الله"),  # several words; the space inside a name stays (space for space, §2)
        ("Sent_inel", "Sentinel"),
        ("الرياض _ جدة", "الرياض جدة"),  # a lone one, a dash read as a tatweel: one space is left, not two
        ("الرياض __ جدة", "الرياض جدة"),
        (" _ ", " "),  # a title's separator printed so: a space, as where nothing is printed between the parts
        ("_", ""),
        ("كتاب _", "كتاب "),
        ("_ كتاب", "كتاب"),
        ("كتاب _\nجديد", "كتاب جديد"),
        ("", ""),
    ],
)
def test_a_tatweel_goes_wherever_it_sits_in_a_title_and_in_any_other_field(printed: str, typed: str) -> None:
    assert strip_tatweel(_t(printed), keep_hijri_marker=False) == typed
    assert strip_tatweel(_t(printed), keep_hijri_marker=True) == typed


@pytest.mark.parametrize(
    "kept",
    [
        "أحمد إبراهيم آل مؤمن، الهيئة",  # the hamza forms, a comma, a space
        "مُحَمَّد",  # tashkeel is tashkeel.py's
        "على مدرسة ٱلعلم",
        "عبدالرحمن عبد  الرحمن",  # every space, a run of two included
        "١٤٤٥ - 1445 / 2024، (نص) «نص»: \u2013 \u2014",  # digits, punctuation, both dashes
        "Title-Case: Café 2024",
    ],
)
def test_nothing_else_is_touched(kept: str) -> None:
    assert strip_tatweel(kept, keep_hijri_marker=False) == strip_tatweel(kept, keep_hijri_marker=True) == kept


@pytest.mark.parametrize("heh", [HEH, HEH_DOACHASHMEE])
@pytest.mark.parametrize(
    "title",
    [
        "دراسة (1445H_)",  # after a number, a bracket after it
        "دراسة 1445 H_ دراسة",  # after a space
        "المتوفى سنة 505H_",  # a year of three digits, which year.py leaves out of the year field
        "بين ١٣٠٠H_ - ١٤٠٠H_",  # any digit script, twice
        "القرن الخامس H_",  # no number at all: the marker is a word of its own
        "1445H___",  # as many as are printed
        "1445H_/2024م",
    ],
)
def test_the_tatweel_after_a_hijri_marker_stays_in_a_title_only(title: str, heh: str) -> None:
    printed = _t(title.replace("H", heh))
    assert strip_tatweel(printed, keep_hijri_marker=True) == printed
    assert strip_tatweel(printed, keep_hijri_marker=False) == printed.replace(TATWEEL, "")


@pytest.mark.parametrize(
    ("printed", "typed"),
    [
        ("ه_ذا كتاب", "هذا كتاب"),  # a word that begins with a heh
        ("وجه_ آخر", "وجه آخر"),  # a word that ends with one
        ("في_ه_ا", "فيها"),
        ("كت_اب 1445ه_", "كتاب 1445ه_"),  # both in one title: only the marker's stays
    ],
)
def test_the_heh_of_a_word_is_no_hijri_marker(printed: str, typed: str) -> None:
    assert strip_tatweel(_t(printed), keep_hijri_marker=True) == _t(typed)


@pytest.mark.parametrize("date", ["1445ه_ / 2024م", "١٤٤٥ ه__ - ٢٠٢٤م", f"1445{HEH_DOACHASHMEE}_", "15 شعبان 1445ه_"])
def test_a_marker_that_the_year_field_keeps_is_one_a_title_keeps(date: str) -> None:
    """One reading of a Hijri marker for both: what year.py composes passes through a title unchanged."""
    year = compose_year(_t(date))
    assert year is not None and TATWEEL in year
    assert strip_tatweel(year, keep_hijri_marker=True) == year
