"""The compositions (S-11 AC-4; CLAUDE_V3 §2, §4.4): the title from its parts (Q3 of [DOC r28]: one space where the
title page breaks the line with nothing printed, a printed separator kept exactly), the year from the printed date (Q6:
the year numbers with their markers), college and department in the template's script, §2's language (moved here from
the validator in S-11), and the abstract and keywords from the template-language pages. Synthetic values only (R-10)."""

import itertools
from pathlib import Path

import pytest

from libtool.extraction.compose import AbstractResult, compose_abstract, compose_metadata, compose_title
from libtool.extraction.flags import Flag, FlagName
from libtool.extraction.validators import CleanPage, validate_metadata, validate_page
from libtool.extraction.year import compose_year
from libtool.settings import load_settings

EXTRACTION = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction
EN_DASH = "\u2013"
ARABIC_PAGE = "نص المستخلص التجريبي باللغة العربية في سطور متتابعة"
ENGLISH_PAGE = "The synthetic abstract text in English on its own page"


@pytest.mark.parametrize(
    ("main", "separator", "subtitle", "title"),
    [
        ("Main Title", ": ", "A Subtitle", "Main Title: A Subtitle"),  # a colon on one line (07)
        ("Main Title", ":\n", "A Subtitle", "Main Title: A Subtitle"),  # a colon, then the subtitle's own line
        ("Main Title", None, "(A Subtitle)", "Main Title (A Subtitle)"),  # parentheses, own line (02, 03, 15)
        ("Main Title", None, '"A Subtitle"', 'Main Title "A Subtitle"'),  # quotation marks, own line (10)
        ("عنوان رئيس", None, "«عنوان فرعي»", "عنوان رئيس «عنوان فرعي»"),
        ("Main Title", None, "A Subtitle", "Main Title A Subtitle"),  # a line break alone (01, 04, 14): one space
        ("Main Title", f" {EN_DASH} ", "A Subtitle", f"Main Title {EN_DASH} A Subtitle"),  # a printed dash, kept
        ("Main Title", ":", "A Subtitle", "Main Title:A Subtitle"),  # exactly as printed: no space added
        (
            "Line one of a long\ntitle wrapped\nover three lines",
            None,
            None,
            "Line one of a long title wrapped over three lines",
        ),
        ("عنوان رئيس\nعلى سطرين", None, "(عنوان فرعي)", "عنوان رئيس على سطرين (عنوان فرعي)"),
        ("Main Title", None, None, "Main Title"),  # no subtitle
        ("Main Title", ": ", None, "Main Title"),  # a separator with no subtitle joins nothing
        (None, ": ", "A Subtitle", None),  # no main title, no title: the parts stay in the result
    ],
)
def test_the_title_composition(
    main: str | None, separator: str | None, subtitle: str | None, title: str | None
) -> None:
    assert compose_title(main, separator, subtitle) == title


@pytest.mark.parametrize(
    ("printed", "year"),
    [
        ("1445هـ / 2024م", "1445هـ / 2024م"),  # the owner's example
        ("١٤٤٥هـ - ٢٠٢٤م", "١٤٤٥هـ / ٢٠٢٤م"),  # Arabic-Indic digits kept, the two joined with " / "
        ("1445 هـ الموافق 2024 م", "1445 هـ / 2024 م"),  # each marker as printed, its space included
        ("15 شعبان 1445هـ", "1445هـ"),  # a day and a month dropped
        ("2024 مايو", "2024"),  # a month after the year: its first letter is not the marker
        ("May 2022", "2022"),
        ("15/05/2022", "2022"),
        ("2022", "2022"),
        ("1445 AH / 2024 AD", "1445 AH / 2024 AD"),
        # Every mark printed after the year is kept (decision 3 of [DOC r65]; I-68), as it came.
        ("1445H - 2024G", "1445H / 2024G"),
        ("2024 G.", "2024 G."),
        ("1445 هجري - 2024 ميلادي", "1445 هجري / 2024 ميلادي"),
        ("سنة 1445 هجرية، 2024 ميلادية", "1445 هجرية / 2024 ميلادية"),
        ("1445 هجريه", "1445 هجريه"),
        ("1445\u00a0هـ / 2024\u202fم", "1445\u00a0هـ / 2024\u202fم"),  # a no-break space, a narrow one
        ("1445\u200fهـ", "1445\u200fهـ"),  # a direction mark, which nobody sees
        ("2024\u200e \u200fم", "2024\u200e \u200fم"),
        ("1445 هجرته", "1445"),  # words that only begin like a mark
        ("2024 ميلاديات", "2024"),
        ("2024 Graduation", "2024"),
        ("2024\u00a0مايو", "2024"),
        ("2024\u200fمايو", "2024"),
        ("هـ1445", "1445"),  # a mark printed before the digits is none of theirs (§2)
        ("الثاني", None),
        ("22", None),
        (None, None),
    ],
)
def test_the_year_composition(printed: str | None, year: str | None) -> None:
    assert compose_year(printed) == year


def test_a_metadata_result() -> None:
    clean = validate_metadata(
        {
            "title_main": "Deep Learning for\nSynthetic Data",
            "title_separator": ": ",
            "title_subtitle": "A Case Study",
            "title_parallel": "التعلم العميق للبيانات التجريبية",
            "author": "Example Name",
            "supervisors": ["Name One", "Name Two"],
            "date_printed": "15 Shaban 1445 AH / 25 February 2024 AD",
            "college_forms": ["كلية الحاسب", "College of Computing"],
            "department_forms": ["Department of Testing"],
        }
    )
    result = compose_metadata(clean, extraction=EXTRACTION)
    # Never the parallel title (§2); the template is English, so the English form of the college.
    assert result.title == "Deep Learning for Synthetic Data: A Case Study"
    assert (result.author, result.supervisors) == ("Example Name", ("Name One", "Name Two"))
    assert result.year == "1445 AH / 2024 AD"
    assert (result.college, result.department) == ("College of Computing", "Department of Testing")
    assert (result.language, result.language_step, result.flags) == ("english", 1, ())


def test_the_language_follows_section_2() -> None:
    # Moved from the validator's tests in S-11: the title decides first; college and department only when it does not.
    def language(values: dict[str, object]) -> tuple[str | None, int]:
        result = compose_metadata(validate_metadata(values), extraction=EXTRACTION)
        return result.language, result.language_step

    assert language({"title_main": "Deep Learning", "college_forms": ["College of Science"]}) == ("english", 1)
    assert language({"title_main": "١٤٤٣", "college_forms": ["كلية العلوم"]}) == ("arabic", 2)
    assert language({"title_main": "١٤٤٣"}) == (None, 3)
    # V2's model language is never read (K-60).
    assert language({"title_main": "١٤٤٣", "language": "arabic"}) == (None, 3)


def test_college_and_department_take_the_template_language() -> None:
    # Both printed in both languages (07's cover): 20 Arabic and 35 Latin letters decide nothing, so no conflict.
    forms = {
        "college_forms": ["كلية العلوم", "College of Science"],
        "department_forms": ["قسم الفيزياء", "Department of Physics"],
    }
    arabic = compose_metadata(validate_metadata({"title_main": "عنوان تجريبي"} | forms), extraction=EXTRACTION)
    english = compose_metadata(validate_metadata({"title_main": "A Synthetic Title"} | forms), extraction=EXTRACTION)
    assert (arabic.college, arabic.department) == ("كلية العلوم", "قسم الفيزياء")
    assert (english.college, english.department) == ("College of Science", "Department of Physics")
    assert arabic.flags == english.flags == ()
    # No language decided: the first printed form.
    undecided = compose_metadata(validate_metadata({"title_main": "١٤٤٣"} | forms), extraction=EXTRACTION)
    assert (undecided.language, undecided.college) == (None, "كلية العلوم")


def test_a_form_printed_only_in_the_other_language_is_kept_and_flagged() -> None:
    # As printed, never translated (R-17); the title decides and the conflict is flagged for the reviewer (§2).
    only = compose_metadata(
        validate_metadata({"title_main": "A Synthetic Title", "college_forms": ["كلية العلوم"]}), extraction=EXTRACTION
    )
    assert (only.language, only.college) == ("english", "كلية العلوم")
    assert only.flags == (Flag(FlagName.LANGUAGE_CONFLICT, "language"),)


def test_a_name_in_the_other_language_is_flagged() -> None:
    values = {"title_main": "عنوان تجريبي", "author": "Example Name", "supervisors": ["اسم تجريبي", "Other Name"]}
    flags = compose_metadata(validate_metadata(values), extraction=EXTRACTION).flags
    assert Flag(FlagName.OTHER_LANGUAGE, "author") in flags
    assert Flag(FlagName.OTHER_LANGUAGE, "supervisors") in flags


def _pages(*pages: tuple[int, str | None, str | None]) -> dict[int, CleanPage]:
    return {
        index: validate_page({"page_status": "transcribed", "header": None, "text": text, "keywords": keywords})
        for index, text, keywords in pages
    }


def test_the_abstract_comes_from_the_template_language_pages() -> None:
    pages = _pages((1, ENGLISH_PAGE, "learning, data"), (0, ARABIC_PAGE, "تعلم، بيانات"))
    arabic = compose_abstract(pages, "arabic", extraction=EXTRACTION)
    assert arabic == AbstractResult(
        ARABIC_PAGE, "تعلم، بيانات", (0,), (1,), (Flag(FlagName.OTHER_LANGUAGE, "abstract", 1),)
    )
    english = compose_abstract(pages, "english", extraction=EXTRACTION)
    assert english is not None
    assert (english.abstract, english.keywords, english.left_out) == (ENGLISH_PAGE, "learning, data", (0,))


def test_a_page_in_two_languages_is_entered_whatever_the_template() -> None:
    # Decision 1 of [DOC r30]: code cannot split it, so it is never left out; page_flags flags it and the reviewer
    # removes the other language's part. With 20% Arabic letters English decides the page, yet it holds both.
    both = " ".join([f"word{i}" for i in range(80)] + [f"كلمة{i}" for i in range(20)])
    for language in ("arabic", "english"):
        assert compose_abstract(_pages((0, both, None)), language, extraction=EXTRACTION) == AbstractResult(
            both, None, (0,), (), ()
        )
    # Below the share a page still goes by the script that decides it.
    mostly = " ".join([f"word{i}" for i in range(95)] + [f"كلمة{i}" for i in range(5)])
    left = compose_abstract(_pages((0, mostly, None)), "arabic", extraction=EXTRACTION)
    assert left == AbstractResult(None, None, (), (0,), (Flag(FlagName.OTHER_LANGUAGE, "abstract", 0),))


def test_two_pages_join_in_page_order_and_keywords_come_from_where_they_are_printed() -> None:
    second = "تتمة النص التجريبي في الصفحة الثانية"
    result = compose_abstract(
        _pages((1, second, "كلمة، أخرى"), (0, ARABIC_PAGE, None)), "arabic", extraction=EXTRACTION
    )
    assert result == AbstractResult(ARABIC_PAGE + "\n\n" + second, "كلمة، أخرى", (0, 1), (), ())


def test_without_a_language_the_abstract_waits_for_the_reviewer() -> None:
    assert compose_abstract(_pages((0, ARABIC_PAGE, None)), None, extraction=EXTRACTION) is None


def test_an_empty_page_enters_nothing_and_no_page_gives_no_abstract() -> None:
    assert compose_abstract(_pages((0, None, None)), "arabic", extraction=EXTRACTION) == AbstractResult(
        None, None, (), (), ()
    )
    assert compose_abstract({}, "english", extraction=EXTRACTION) == AbstractResult(None, None, (), (), ())


KEYWORDS = "تعلم، بيانات"
MISSING = (Flag(FlagName.ABSTRACT_EMPTY, "abstract"),)


@pytest.mark.parametrize(
    ("pages", "expected"),
    [
        (((0, None, KEYWORDS), (1, ARABIC_PAGE, None)), AbstractResult(ARABIC_PAGE, KEYWORDS, (0, 1), (), ())),
        (((0, ARABIC_PAGE, None), (1, None, KEYWORDS)), AbstractResult(ARABIC_PAGE, KEYWORDS, (0, 1), (), ())),
        (
            ((0, ARABIC_PAGE, "أولى"), (1, None, KEYWORDS)),
            AbstractResult(ARABIC_PAGE, f"أولى\n{KEYWORDS}", (0, 1), (), ()),
        ),
        (((0, None, KEYWORDS),), AbstractResult(None, KEYWORDS, (0,), (), MISSING)),
        (((0, None, KEYWORDS), (1, None, "أخرى")), AbstractResult(None, f"{KEYWORDS}\nأخرى", (0, 1), (), MISSING)),
        (
            ((0, ARABIC_PAGE, None), (1, None, "learning, data")),
            AbstractResult(ARABIC_PAGE, None, (0,), (1,), (Flag(FlagName.OTHER_LANGUAGE, "abstract", 1),)),
        ),
    ],
    ids=["as page 1", "as page 2", "after other keywords", "alone", "two of them", "in the other language"],
)
def test_a_page_with_keywords_alone_gives_its_keywords(
    pages: tuple[tuple[int, str | None, str | None], ...], expected: AbstractResult
) -> None:
    # Decision 4 of [DOC r65] (I-70): it is a page like any other, so §2's rule on the template's language holds for it
    # too; and where no page has a text, the abstract is missing and says so.
    assert compose_abstract(_pages(*pages), "arabic", extraction=EXTRACTION) == expected


def _vocalized(plain: str) -> str:
    """`plain` as a page might print it: a diacritic after every Arabic letter (not tatweel), cycling through the
    tashkeel set; item04's title page prints some on its title, college and department (synthetic text only, R-10)."""
    marks = itertools.cycle(
        [chr(code) for code in (0x064E, 0x0650, 0x064F, 0x0652, 0x0651, 0x064B, 0x064C, 0x064D, 0x0670)]
    )
    return "".join(
        char + next(marks) if 0x0621 <= ord(char) <= 0x064A and ord(char) != 0x0640 else char for char in plain
    )


@pytest.mark.parametrize(
    ("key", "plain"),
    [
        ("title_main", "دراسة تجريبية في تصنيف المكتبات"),
        ("title_subtitle", "(نموذج تجريبي)"),
        ("author", "اسم الطالب التجريبي"),
        ("supervisors", ["اسم المشرف الأول", "اسم المشرف الثاني"]),
        ("date_printed", "١٤٤٥هـ / ٢٠٢٤م"),
        ("college_forms", ["كلية العلوم التجريبية"]),
        ("department_forms", ["قسم الفحص التجريبي"]),
    ],
)
def test_tashkeel_leaves_each_catalogued_field(key: str, plain: str | list[str]) -> None:
    # The tashkeel rule (a) of [DOC r31]: a model that copies the print's tashkeel and one that leaves it out give the
    # same record fields (R-18); the parts keep what the model returned.
    printed = [_vocalized(value) for value in plain] if isinstance(plain, list) else _vocalized(plain)
    base: dict[str, object] = {"title_main": "عنوان تجريبي", "title_subtitle": "(فرعي)"}
    copied, omitted = validate_metadata(base | {key: printed}), validate_metadata(base | {key: plain})
    assert dict(copied)[key] == printed
    composed = compose_metadata(copied, extraction=EXTRACTION)
    assert composed == compose_metadata(omitted, extraction=EXTRACTION)
    assert composed != compose_metadata(validate_metadata(base), extraction=EXTRACTION)  # the field took part


def test_the_abstract_and_keywords_keep_their_tashkeel() -> None:
    # The tashkeel rule (b) of [DOC r31]: with or without tashkeel, both stay as the model returned them.
    text, keywords = _vocalized(ARABIC_PAGE), _vocalized("تعلم، بيانات")
    assert compose_abstract(_pages((0, text, keywords)), "arabic", extraction=EXTRACTION) == AbstractResult(
        text, keywords, (0,), (), ()
    )


@pytest.mark.parametrize(
    ("key", "printed", "field", "typed"),
    [
        ("title_main", "دراس\u0640ة تجريبي\u0640\u0640ة", "title", "دراسة تجريبية (فرعي)"),
        ("title_subtitle", "(فرع\u0640ي)", "title", "عنوان تجريبي (فرعي)"),
        ("title_subtitle", "(من 505ه\u0640 إلى 1445ه\u0640)", "title", "عنوان تجريبي (من 505ه\u0640 إلى 1445ه\u0640)"),
        ("title_separator", " \u0640 ", "title", "عنوان تجريبي (فرعي)"),  # a dash read as a tatweel: one space
        ("title_separator", "\u0640", "title", "عنوان تجريبي (فرعي)"),
        ("title_separator", ": \u0640 ", "title", "عنوان تجريبي: (فرعي)"),
        ("author", "محم\u0640د الاسم", "author", "محمد الاسم"),
        ("author", "ه\u0640 الاسم", "author", "ه الاسم"),  # a Hijri marker's tatweel stays in a title only
        ("supervisors", ["المش\u0640رف الأول", "\u0640"], "supervisors", ("المشرف الأول",)),  # nothing left: no name
        ("college_forms", ["كلي\u0640ة العلوم"], "college", "كلية العلوم"),
        ("department_forms", ["قس\u0640م الفحص"], "department", "قسم الفحص"),
        ("date_printed", "1445ه\u0640 / 2024م", "year", "1445ه\u0640 / 2024م"),  # the year keeps its marker as printed
    ],
)
def test_tatweel_leaves_the_five_text_fields_but_not_a_hijri_marker(
    key: str, printed: str | list[str], field: str, typed: str | tuple[str, ...]
) -> None:
    # field-contract@v2 (the owner, 2026-12-22, [DOC r50]): code removes it as it composes the fields (R-18), the marker
    # keeping its own; the parts keep what the model returned, which the language and the flags read.
    parts = validate_metadata({"title_main": "عنوان تجريبي", "title_subtitle": "(فرعي)"} | {key: printed})
    composed = compose_metadata(parts, extraction=EXTRACTION)
    assert dict(parts)[key] == printed
    assert getattr(composed, field) == typed


def test_tatweel_and_tashkeel_leave_a_title_together() -> None:
    # A decorated title page prints both on one word: the tatweel sits behind the letter's vowel sign.
    printed = "عُ\u0640ن\u0640ْوانٌ 1445هَ\u0640"
    composed = compose_metadata(validate_metadata({"title_main": printed}), extraction=EXTRACTION)
    assert composed.title == "عنوان 1445ه\u0640"


def test_the_abstract_and_keywords_keep_their_tatweel() -> None:
    text, keywords = ARABIC_PAGE.replace("نص", "ن\u0640ص"), "تع\u0640لم، بيانات"
    assert compose_abstract(_pages((0, text, keywords)), "arabic", extraction=EXTRACTION) == AbstractResult(
        text, keywords, (0,), (), ()
    )


def test_keywords_in_the_other_language_are_flagged() -> None:
    result = compose_abstract(_pages((0, ARABIC_PAGE, "learning, data")), "arabic", extraction=EXTRACTION)
    assert result is not None
    assert result.keywords == "learning, data"  # entered as printed, never translated (R-17)
    assert Flag(FlagName.OTHER_LANGUAGE, "keywords") in result.flags
