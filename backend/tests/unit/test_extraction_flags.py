"""The mechanical flags (S-11 AC-3; CLAUDE_V3 §4.4): each fires on its synthetic case and stays off on the clean one,
and none changes a value (R-17). Synthetic names, titles and texts only (R-10). Thresholds come from the committed
[extraction.flags] table."""

from pathlib import Path

import pytest

from libtool.extraction.flags import Flag, FlagName, is_suspect, metadata_flags, page_flags
from libtool.extraction.validators import CleanPage, validate_metadata, validate_page
from libtool.settings import load_settings

RULES = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction.flags
# A page of distinct synthetic words: about 1,000 characters, no repeated run of words, no label.
CLEAN_TEXT = " ".join(f"word{i}" for i in range(120))


def _named(flags: list[Flag]) -> set[tuple[str, str]]:
    return {(flag.name.value, flag.field) for flag in flags}


def _page(**values: object) -> CleanPage:
    return validate_page({"page_status": "transcribed", "header": None, "text": CLEAN_TEXT, "keywords": None} | values)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("author", "د. اسم تجريبي"),
        ("author", "أ.د. اسم تجريبي"),
        ("author", "الأستاذ الدكتور اسم تجريبي"),
        ("author", "إعداد الطالب: اسم تجريبي"),
        ("author", "سعادة اسم تجريبي"),
        ("author", "Dr. Example Name"),
        ("author", "Prof Example Name"),
        ("author", "Example Name, MSc"),  # a degree suffix counts as a title (Q12 of [DOC r28])
        ("author", "Example Name Ph.D."),
        ("author", "Example Name MA"),
        ("author", "Prepared by Example Name"),
        ("supervisors", ["اسم تجريبي", "أ.د/ اسم آخر"]),
        ("supervisors", ["Example Name", "Associate Professor Other Name"]),
        ("title_main", "إعداد"),
        ("title_subtitle", "Prepared by Example Name"),
        ("college_forms", ["إشراف كلية تجريبية"]),
    ],
)
def test_label_leak_fires(field: str, value: object) -> None:
    assert ("label_leak", field) in _named(metadata_flags(validate_metadata({field: value}), rules=RULES))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("author", "اسم تجريبي"),
        ("author", "Example Name"),
        ("author", "Ma Example"),  # a surname, not the degree "MA"
        ("author", "Md Example Name"),
        ("supervisors", ["اسم تجريبي", "اسم آخر"]),
        ("title_main", "دور الإشراف التربوي في التعليم"),  # a topic word, not the label «إشراف»
        ("title_main", "The Student Experience of Doctors"),  # words inside a title are its topic
        ("college_forms", ["كلية العلوم"]),
    ],
)
def test_label_leak_stays_off(field: str, value: object) -> None:
    assert not metadata_flags(validate_metadata({"title_main": "Title", field: value}), rules=RULES)


@pytest.mark.parametrize(
    ("field", "value"),
    [("title_main", "Shalom שלום"), ("author", "Ελένη Example"), ("supervisors", ["Name עברית"])],
)
def test_foreign_script_fires(field: str, value: object) -> None:
    assert ("foreign_script", field) in _named(metadata_flags(validate_metadata({field: value}), rules=RULES))


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("title_main", "عنوان Title"),
        (
            "author",
            "\u02bfAbd al-Ra\u1e25m\u0101n",
        ),  # a romanized name: a modifier letter and Latin Extended Additional
        ("title_main", "Caf\u00e9 \u00c9t\u00e9"),
    ],
)
def test_foreign_script_stays_off(field: str, value: str) -> None:
    assert not metadata_flags(validate_metadata({"title_main": "Title", field: value}), rules=RULES)


@pytest.mark.parametrize(
    ("printed", "flag"),
    [
        ("1445هـ / 2024م", None),
        ("١٤٤٥هـ - ٢٠٢٤م", None),
        ("15 شعبان 1445هـ", None),  # a day and a month are dropped by the composition, never flagged
        ("May 2022", None),
        ("2022", None),
        ("الثاني", "year_no_digits"),
        ("22", "year_implausible"),  # no 4-digit year
        ("1066", "year_implausible"),  # outside both ranges
        ("2023-2024", "year_implausible"),  # two years of one calendar
        ("1445 / 1446هـ", "year_implausible"),
        (None, None),
    ],
)
def test_the_year_flags(printed: str | None, flag: str | None) -> None:
    flags = metadata_flags(validate_metadata({"title_main": "Title", "date_printed": printed}), rules=RULES)
    assert _named(flags) == ({(flag, "year")} if flag else set())


def test_all_null_metadata() -> None:
    assert _named(metadata_flags(validate_metadata({}), rules=RULES)) == {("all_null_metadata", "metadata")}
    # A separator alone is not a value; any value or list entry is.
    assert _named(metadata_flags(validate_metadata({"title_separator": ":"}), rules=RULES)) == {
        ("all_null_metadata", "metadata")
    }
    assert not metadata_flags(validate_metadata({"supervisors": ["Example Name"]}), rules=RULES)


def test_a_clean_page_has_no_flag() -> None:
    assert page_flags(0, _page(), rules=RULES) == []
    assert page_flags(0, _page(keywords="تعلم آلي، بيانات تجريبية"), rules=RULES) == []


@pytest.mark.parametrize(
    ("values", "name", "suspect"),
    [
        ({"page_status": "partly_illegible"}, "page_partly_illegible", False),
        ({"page_status": "no_text", "text": None}, "abstract_empty", True),
        ({"page_status": "no_text"}, "abstract_empty", True),  # no_text wins over any text
        ({"text": "   "}, "abstract_empty", True),
        (
            {"text": CLEAN_TEXT + " " + " ".join(["one two three four five six seven eight"] * 3)},
            "abstract_repetition",
            True,
        ),
        ({"text": "Too short."}, "abstract_length_abnormal", False),
        ({"text": " ".join(f"w{i}" for i in range(2_000))}, "abstract_length_abnormal", False),
        ({"text": "المستخلص " + CLEAN_TEXT}, "label_leak", False),
        ({"text": CLEAN_TEXT + " الكلمات المفتاحية: أ، ب"}, "label_leak", False),
        ({"text": CLEAN_TEXT + " Key words: a, b"}, "label_leak", False),
        ({"text": CLEAN_TEXT + " שלום"}, "foreign_script", False),
    ],
)
def test_each_page_flag_fires(values: dict[str, object], name: str, suspect: bool) -> None:
    flags = page_flags(3, _page(**values), rules=RULES)
    assert (name, "abstract") in _named(flags)
    assert all(flag.page == 3 for flag in flags)
    assert is_suspect(flags) is suspect


def _two_scripts(arabic: int, english: int) -> str:
    """Distinct words of 4 letters each, so the shares are the word counts' (digits are never letters)."""
    return " ".join([f"كلمة{i}" for i in range(arabic)] + [f"word{i}" for i in range(english)])


@pytest.mark.parametrize(
    ("arabic", "english", "fires"),
    [(50, 50, True), (80, 20, True), (90, 10, True), (10, 90, True), (95, 5, False), (100, 0, False), (0, 100, False)],
)
def test_a_page_in_two_languages_is_flagged_by_its_script_counts(arabic: int, english: int, fires: bool) -> None:
    # Decision 1 of [DOC r30]: the smaller script holds at least two_languages_min_share (0.10†) of the text's Arabic
    # and Latin letters; a signal for the reviewer, never a suspect page, since its text must be shown.
    flags = page_flags(2, _page(text=_two_scripts(arabic, english)), rules=RULES)
    assert (Flag(FlagName.TWO_LANGUAGES_ON_PAGE, "abstract", 2) in flags) is fires
    assert not is_suspect(flags)


def test_the_keywords_label_is_flagged_on_the_keywords() -> None:
    flags = page_flags(1, _page(keywords="Keywords: learning, data"), rules=RULES)
    assert _named(flags) == {("label_leak", "keywords")}
    assert Flag(FlagName.LABEL_LEAK, "keywords", 1) in flags


def test_flags_never_change_a_value() -> None:
    clean = validate_metadata({"author": "د. اسم تجريبي", "date_printed": "May 2022"})
    before = dict(clean)
    metadata_flags(clean, rules=RULES)
    assert dict(clean) == before
