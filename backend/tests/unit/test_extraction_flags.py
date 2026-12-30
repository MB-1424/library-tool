"""The mechanical flags (S-11 AC-3; CLAUDE_V3 §4.4): each fires on its synthetic case and stays off on the clean one,
and none changes a value (R-17). Synthetic names, titles and texts only (R-10). Thresholds come from the committed
[extraction.flags] table. S-14 round 1 adds the loop rule of I-56 (copies back to back) and I-54's keywords flag."""

import random
import time
from collections import Counter
from pathlib import Path

import pytest

from libtool.extraction.flags import Flag, FlagName, is_suspect, metadata_flags, page_flags
from libtool.extraction.validators import CleanPage, validate_metadata, validate_page
from libtool.settings import load_settings

RULES = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction.flags
# A page of distinct synthetic words: about 1,000 characters, no repeated run of words, no label.
CLEAN_TEXT = " ".join(f"word{i}" for i in range(120))
PHRASE = "one two three four five six seven eight"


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
        ("author", "د.اسم تجريبي"),  # written onto the name (I-69): the review's forms, and with a vowel sign
        ("author", "د.مُحمد تجريبي"),
        ("author", "د/اسم تجريبي"),
        ("author", "أ.د/اسم تجريبي"),
        ("author", "أ.د.اسم تجريبي"),
        ("author", "م.اسم تجريبي"),
        ("author", "إعداد:اسم تجريبي"),
        ("author", "Dr.Example Name"),
        ("author", "Prof.Dr. Example Name"),
        ("author", "Example Name,PhD"),
        ("author", "Example Name,M.Sc"),
        ("author", "Example Name(MA)"),
        ("supervisors", ["اسم تجريبي", "د.اسم آخر"]),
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
        ("author", "J.M.Example"),  # initials written onto the name (I-69)
        ("author", "M.A.Example"),  # a degree comes after a name, so these are initials too
        ("author", "D.Example"),
        ("author", "م.ع.اسم تجريبي"),
        ("author", "ع.د. اسم تجريبي"),
        ("author", "Example,J."),
        ("supervisors", ["اسم تجريبي", "اسم آخر"]),
        ("title_main", "دور الإشراف التربوي في التعليم"),  # a topic word, not the label «إشراف»
        ("title_main", "The Student Experience of Doctors"),  # words inside a title are its topic
        ("college_forms", ["كلية العلوم"]),
    ],
)
def test_label_leak_stays_off(field: str, value: object) -> None:
    assert not metadata_flags(validate_metadata({"title_main": "Title", field: value}), rules=RULES)


def test_every_title_rank_and_degree_of_the_contract_is_one() -> None:
    # I-74: a rank that fell out of the list was noticed by no test. §2's words, written out here a second time.
    words = """د أ.د الدكتور الدكتورة دكتور دكتورة الأستاذ الأستاذة أستاذ أستاذة سعادة معالي فضيلة المهندس المهندسة م
        Dr Doctor Prof Professor Mr Mrs Ms Miss Eng Sheikh MSc M.Sc PhD Ph.D BSc B.Sc MBA MPhil M.Ed Ed.D
        MA M.A MD M.D BA B.A BS B.S"""
    names = {
        word: metadata_flags(validate_metadata({"author": f"{word} Example"}), rules=RULES) for word in words.split()
    }
    assert [word for word, flags in names.items() if ("label_leak", "author") not in _named(flags)] == []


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
        ({"text": CLEAN_TEXT + f" {PHRASE}" * 3}, "abstract_repetition", True),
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


@pytest.mark.parametrize("status", ["transcribed", "no_text", "partly_illegible"])
def test_a_page_with_keywords_alone_is_good_and_flagged(status: str) -> None:
    # Decision 4 of [DOC r65] (I-70). The prompt tells the model to answer `no_text` there, so every status counts.
    flags = page_flags(1, _page(page_status=status, text=None, keywords="تعلم آلي، بيانات"), rules=RULES)
    partly = [Flag(FlagName.PAGE_PARTLY_ILLEGIBLE, "abstract", 1)] if status == "partly_illegible" else []
    assert flags == [*partly, Flag(FlagName.KEYWORDS_ALONE, "abstract", 1)]
    assert not is_suspect(flags)


def test_the_keywords_of_a_page_without_a_text_are_looked_at_too() -> None:
    flags = page_flags(1, _page(text=None, keywords="Keywords: learning, שלום"), rules=RULES)
    assert _named(flags) == {("keywords_alone", "abstract"), ("label_leak", "keywords"), ("foreign_script", "keywords")}
    # A text that the model calls none stays suspect, with keywords beside it too.
    assert is_suspect(page_flags(1, _page(page_status="no_text", keywords="learning"), rules=RULES))


# --- I-56: a loop is copies of one passage back to back (S-14's AC-2; decision 2 (a) of [DOC r52]) ------------------


def _looped(text: str, **rules: int) -> bool:
    flags = page_flags(0, _page(text=text), rules=RULES.model_copy(update=rules))
    assert is_suspect(flags) is (Flag(FlagName.ABSTRACT_REPETITION, "abstract", 0) in flags)
    return is_suspect(flags)


LOOPS = {
    "a run printed 6 times, other words between": (" ".join(f"{PHRASE} other{n}" for n in range(6)), False),  # item10's
    "two copies": (f"{CLEAN_TEXT} {PHRASE} {PHRASE}", False),
    "three copies": (CLEAN_TEXT + f" {PHRASE}" * 3, True),
    "three copies, then more text": (CLEAN_TEXT + f" {PHRASE}" * 3 + " and the page goes on", True),
    "cut in a fourth copy": (f"{PHRASE} " * 3 + "one two three " + CLEAN_TEXT, True),
    "copies that differ in punctuation": (CLEAN_TEXT + " One two, three four: five six seven eight." * 3, True),
    "one word 23 times": (CLEAN_TEXT + " again" * 23, False),
    "one word 24 times": (CLEAN_TEXT + " again" * 24, True),
    "seven words 3 times, 21 in all": (CLEAN_TEXT + " a b c d e f g" * 3, False),
    "seven words 4 times": (CLEAN_TEXT + " a b c d e f g" * 4, True),
    "twelve words 3 times": (CLEAN_TEXT + " a b c d e f g h i j k l" * 3, True),
    "the whole page twice": (f"{CLEAN_TEXT} {CLEAN_TEXT}", False),
    "the whole page 3 times": (f"{CLEAN_TEXT} {CLEAN_TEXT} {CLEAN_TEXT}", True),
}


@pytest.mark.parametrize(("text", "suspect"), LOOPS.values(), ids=LOOPS)
def test_a_loop_is_three_copies_back_to_back_and_24_words_in_all(text: str, suspect: bool) -> None:
    assert _looped(text) is suspect


def _plainly_looped(words: list[str], size: int, times: int) -> bool:
    """The rule as §4.4 states it, tried on every passage at every place."""
    return any(
        words[start : start + length] * copies == words[start : start + length * copies]
        for length in range(1, len(words) // times + 1)
        for copies in range(times, len(words) // length + 1)
        if length * copies >= size * times
        for start in range(len(words) - length * copies + 1)
    )


def test_the_loop_rule_is_its_plain_definition_on_random_texts() -> None:
    draw = random.Random(56)  # noqa: S311 - synthetic words, nothing secret
    seen: Counter[bool] = Counter()
    for _ in range(3_000):
        size, times = draw.randrange(2, 6), draw.randrange(2, 5)
        words = draw.choices("abc", k=draw.randrange(1, 30))
        if draw.random() < 0.5:  # a planted run of copies, some one word or one copy short
            passage = draw.choices("abc", k=draw.randrange(1, 9))
            words = (words[:10] + passage * draw.randrange(2, 7))[: draw.randrange(20, 70)] + words[10:]
        expected = _plainly_looped(words, size, times)
        assert _looped(" ".join(words), repeat_words=size, repeat_times=times) is expected, (words, size, times)
        seen[expected] += 1
    assert min(seen[True], seen[False]) > 500


def test_a_long_page_without_a_loop_is_read_in_under_a_second() -> None:
    draw = random.Random(8_000)  # noqa: S311 - synthetic words, nothing secret
    text = " ".join(draw.choices("abc", k=8_000))  # three words over and over: a match at every third place

    def seconds() -> float:
        started = time.perf_counter()
        assert not _looped(text)
        return time.perf_counter() - started

    # It runs on the event loop (R-32). Slow code is slow in every try, a busy machine is not (I-91).
    assert min(seconds() for _ in range(5)) < 1.0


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


@pytest.mark.parametrize(
    ("keywords", "fires"),
    [
        (_two_scripts(4, 4), True),
        (_two_scripts(9, 1), True),
        (_two_scripts(1, 9), True),
        (_two_scripts(19, 1), False),
        ("تعلم آلي، بيانات تجريبية", False),
        ("learning; data", False),
        (None, False),
    ],
    ids=["half", "a tenth Latin", "a tenth Arabic", "a twentieth", "Arabic", "English", "none"],
)
def test_keywords_in_two_languages_are_flagged_on_the_keywords(keywords: str | None, fires: bool) -> None:
    # I-54: the text's own share, on the keywords, as their own flag; a signal for the reviewer, never a suspect page.
    flags = page_flags(1, _page(keywords=keywords), rules=RULES)
    assert flags == ([Flag(FlagName.TWO_LANGUAGES_ON_PAGE, "keywords", 1)] if fires else [])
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
