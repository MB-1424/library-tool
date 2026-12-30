"""
libtool/extraction/flags.py — the mechanical flags of CLAUDE_V3 §4.4: signals for the reviewer, each a rule in code
(R-18), never a change to a value (R-17). Matching normalizes a copy of each word only (tatweel and short vowels
dropped, the alef forms unified, Latin case-folded, punctuation trimmed from its ends). The word lists and
thresholds are the plan's starting points (†; the thresholds in settings' [extraction.flags]), measured from S-04 on.
"""

import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum

from libtool.extraction.language import has_foreign_letters, minority_share
from libtool.extraction.settings import FlagSettings
from libtool.extraction.validators import CleanMetadata, CleanPage
from libtool.extraction.year import printed_years


class FlagName(StrEnum):
    """The §4.4 flags (other_language, which needs the template's language, comes from compose.py)."""

    LABEL_LEAK = "label_leak"
    FOREIGN_SCRIPT = "foreign_script"
    YEAR_NO_DIGITS = "year_no_digits"
    YEAR_IMPLAUSIBLE = "year_implausible"
    ALL_NULL_METADATA = "all_null_metadata"
    LANGUAGE_CONFLICT = "language_conflict"
    OTHER_LANGUAGE = "other_language"
    ABSTRACT_REPETITION = "abstract_repetition"
    ABSTRACT_LENGTH_ABNORMAL = "abstract_length_abnormal"
    PAGE_PARTLY_ILLEGIBLE = "page_partly_illegible"
    ABSTRACT_EMPTY = "abstract_empty"
    KEYWORDS_ALONE = "keywords_alone"
    TWO_LANGUAGES_ON_PAGE = "two_languages_on_page"


@dataclass(frozen=True)
class Flag:
    """A flag on a field (a record field's name, or "metadata", "language", "year"), and on a page when it is one."""

    name: FlagName
    field: str
    page: int | None = None


# A page with one of these is `suspect`: its text stays in the job result and is never shown (4.4; OUTPUT_SUSPECT).
SUSPECT = frozenset({FlagName.ABSTRACT_REPETITION, FlagName.ABSTRACT_EMPTY})

_EDGE_PUNCTUATION = ".,:;!?()[]{}<>\"'/\\|-_*\u00ab\u00bb\u060c\u061b\u061f\u2013\u2014\u2018\u2019\u201c\u201d"
_MARKS = re.compile("[\u0640\u064b-\u0652\u0670]")  # tatweel, the short vowels, shadda, sukun, the dagger alef
_ALEFS = str.maketrans("\u0623\u0625\u0622\u0671", "\u0627\u0627\u0627\u0627")
# Where a title or a degree meets a name (I-69): at a space or one of these marks («د/محمد», "Smith,PhD"), and behind a
# dot when a word of two letters or more follows («د.محمد», "Dr.John"); a dot between single letters joins initials or a
# degree ("J.M.", "Ph.D").
_BETWEEN_WORDS = re.compile("[\\s/,\u060c;\u061b:()]+")
_BEFORE_A_WORD = re.compile(r"(?<=\.)(?=[^\W\d_]{2})")


def _word(token: str) -> str:
    """A word for matching only: punctuation trimmed from its ends, marks dropped, alefs unified, case folded."""
    return _MARKS.sub("", token.strip(_EDGE_PUNCTUATION)).translate(_ALEFS).casefold()


def match_word(token: str) -> str:
    """One token as the flags match it (public for S-04's reference side, evals/references.py; scoring only, R-17)."""
    return _word(token)


def is_label_word(token: str) -> bool:
    """True when one token is a label, academic title, rank or degree suffix, never part of a name (§2): a word
    label_leak finds in an author or supervisor (public for S-04's reference side, which leaves such words out of
    ds@v1's name references; scoring only, R-17)."""
    return _word(token) in _NAME_WORDS or token.strip(_EDGE_PUNCTUATION) in _CAPITAL_DEGREES


def _words(text: str) -> list[str]:
    return [word for word in (_word(token) for token in text.split()) if word]


# Labels, academic titles, ranks and degree suffixes, never part of a name (§2; Q12 of [DOC r28]).
_NAME_WORDS = frozenset(
    _word(word)
    for word in (
        "إعداد", "الطالب", "الطالبة", "الباحث", "الباحثة", "إشراف", "بإشراف", "المشرف", "المشرفة",
        "د", "أ.د", "الدكتور", "الدكتورة", "دكتور", "دكتورة", "الأستاذ", "الأستاذة", "أستاذ", "أستاذة",
        "سعادة", "معالي", "فضيلة", "المهندس", "المهندسة", "م",
        "dr", "doctor", "prof", "professor", "mr", "mrs", "ms", "miss", "eng", "sheikh",
        "student", "researcher", "prepared", "supervised", "supervisor", "co-supervisor", "advisor", "submitted", "by",
        "msc", "m.sc", "phd", "ph.d", "bsc", "b.sc", "mba", "mphil", "m.ed", "ed.d",
    )
)  # fmt: skip
# Degrees written only in capitals, since "Ma", "Md" and "Ba" are names too.
_CAPITAL_DEGREES = frozenset({"MA", "M.A", "MD", "M.D", "BA", "B.A", "BS", "B.S"})
# Labels that never begin or end a title, a college or a department; inside one, such a word is the topic.
_EDGE_LABELS = frozenset(
    _word(word) for word in ("إعداد", "إشراف", "بإشراف", "prepared", "submitted", "supervised", "supervisor")
)
# An abstract's heading, which field-contract@v1 keeps out of the abstract (§2).
_HEADINGS = frozenset(_word(word) for word in ("المستخلص", "الملخص", "ملخص", "مستخلص", "abstract", "summary"))
# The keywords' own label, kept out of both the abstract and the keywords (§2; Q12 of [DOC r28]); public, as words for
# `match_word`, since S-04's reference side removes it from ds@v1's page references (evals/references.py).
KEYWORDS_LABELS = tuple(
    tuple(_words(label)) for label in ("الكلمات المفتاحية", "الكلمات الدالة", "كلمات مفتاحية", "keywords", "key words")
)


def metadata_flags(clean: CleanMetadata, *, rules: FlagSettings) -> list[Flag]:
    """label_leak, foreign_script, the year flags and all_null_metadata for one metadata output."""
    flags: list[Flag] = []
    names = (("author", [clean["author"]]), ("supervisors", clean["supervisors"]))
    edges = (
        ("title_main", [clean["title_main"]]),
        ("title_subtitle", [clean["title_subtitle"]]),
        ("college_forms", clean["college_forms"]),
        ("department_forms", clean["department_forms"]),
    )
    flags += [Flag(FlagName.LABEL_LEAK, field) for field, values in names if any(map(_names_a_label, values))]
    flags += [Flag(FlagName.LABEL_LEAK, field) for field, values in edges if any(map(_edges_a_label, values))]
    texts = (*names, *edges, ("title_parallel", [clean["title_parallel"]]))
    flags += [Flag(FlagName.FOREIGN_SCRIPT, field) for field, values in texts if _foreign(values)]
    year = _year_flag(clean["date_printed"], rules)
    if year is not None:
        flags.append(Flag(year, "year"))
    values: list[object] = [clean[key] for key in ("title_main", "title_subtitle", "title_parallel", "author")]
    values += [clean["date_printed"], clean["supervisors"], clean["college_forms"], clean["department_forms"]]
    if not any(values):  # a separator alone is no value
        flags.append(Flag(FlagName.ALL_NULL_METADATA, "metadata"))
    return flags


def page_flags(index: int, page: CleanPage, *, rules: FlagSettings) -> list[Flag]:
    """The page flags of one abstract output; abstract_repetition and abstract_empty make it suspect (`is_suspect`).
    A page that holds keywords alone is good (decision 4 of [DOC r65]; I-70), whatever status the model gave it."""
    flags: list[Flag] = []
    if page["page_status"] == "partly_illegible":
        flags.append(Flag(FlagName.PAGE_PARTLY_ILLEGIBLE, "abstract", index))
    text, keywords = page["text"], page["keywords"]
    if text is None and keywords is not None:
        flags.append(Flag(FlagName.KEYWORDS_ALONE, "abstract", index))
    elif text is None or page["page_status"] == "no_text":
        flags.append(Flag(FlagName.ABSTRACT_EMPTY, "abstract", index))
        return flags
    else:
        flags += [Flag(name, "abstract", index) for name in _text_flags(text, rules)]
    if keywords is not None and any(_words(keywords)[: len(label)] == list(label) for label in KEYWORDS_LABELS):
        flags.append(Flag(FlagName.LABEL_LEAK, "keywords", index))
    texts = (("abstract", text), ("keywords", keywords))
    flags += [Flag(FlagName.FOREIGN_SCRIPT, field, index) for field, value in texts if _foreign([value])]
    flags += [
        Flag(FlagName.TWO_LANGUAGES_ON_PAGE, field, index)
        for field, value in texts
        if value is not None and holds_two_languages(value, rules=rules)
    ]
    return flags


def _text_flags(text: str, rules: FlagSettings) -> list[FlagName]:
    words, flags = _words(text), []
    if _loops(words, rules.repeat_words, rules.repeat_times):
        flags.append(FlagName.ABSTRACT_REPETITION)
    if not rules.page_min_chars <= len(text) <= rules.page_max_chars:
        flags.append(FlagName.ABSTRACT_LENGTH_ABNORMAL)
    if (words and words[0] in _HEADINGS) or any(_holds(words, label) for label in KEYWORDS_LABELS):
        flags.append(FlagName.LABEL_LEAK)
    return flags


def is_suspect(flags: Iterable[Flag]) -> bool:
    """A page with a repetition or empty flag is suspect (4.4)."""
    return any(flag.name in SUSPECT for flag in flags)


def holds_two_languages(text: str, *, rules: FlagSettings) -> bool:
    """True when the smaller script holds at least `two_languages_min_share` of the text's Arabic and Latin letters: a
    page that prints its abstract in both languages, which code cannot split by page (decision 1 of
    CLAUDE_V3_HISTORY_2026Q4.md [DOC r30]); compose.py enters it whatever the template, and the reviewer removes the
    other language's part. The keywords get the same flag by the same share (I-54), which decides no page. Never
    suspect: its text must be shown."""
    return minority_share(text) >= rules.two_languages_min_share


def _names_a_label(value: str | None) -> bool:
    """A title or a degree in a name, with a space or written onto it. A degree in capitals comes after the name, so
    before one the same letters are initials ("M.A.Smith")."""
    for part in _BETWEEN_WORDS.split(_MARKS.sub("", value or "")):
        if is_label_word(part) or any(_word(piece) in _NAME_WORDS for piece in _BEFORE_A_WORD.split(part)):
            return True
    return False


def _edges_a_label(value: str | None) -> bool:
    words = _words(value or "")
    return bool(words) and (words[0] in _EDGE_LABELS or words[-1] in _EDGE_LABELS)


def _foreign(values: Iterable[str | None]) -> bool:
    return any(value is not None and has_foreign_letters(value) for value in values)


def _holds(words: Sequence[str], phrase: Sequence[str]) -> bool:
    size = len(phrase)
    return any(list(words[start : start + size]) == list(phrase) for start in range(len(words) - size + 1))


def _loops(words: Sequence[str], size: int, times: int) -> bool:
    """True when a passage of any length stands at least `times` times back to back, `size` x `times` words or more in
    all (a loop, K-53): a phrase the page itself prints again with other words between is none (I-56).

    Copies of `length` words stand so where every word but the last copy's is the one `length` places on. A stretch of
    `stretch` such words always covers one of the places looked at first, and the search widens only from those: a page
    without a loop is read quickly at any length, on the event loop (R-32)."""
    for length in range(1, len(words) // times + 1):
        copies = max(times, -(-size * times // length))
        stretch, last = (copies - 1) * length, len(words) - length
        for place in range(stretch - 1, last, stretch):
            if words[place] != words[place + length]:
                continue
            start, end = place, place + 1
            while start > 0 and words[start - 1] == words[start - 1 + length]:
                start -= 1
            while end < last and words[end] == words[end + length]:
                end += 1
            if end - start >= stretch:
                return True
    return False


def _year_flag(date_printed: str | None, rules: FlagSettings) -> FlagName | None:
    """year_no_digits, or year_implausible: no 4-digit year, one outside both ranges, or two of one calendar."""
    if date_printed is None:
        return None
    if not any(char.isdecimal() for char in date_printed):
        return FlagName.YEAR_NO_DIGITS
    years = printed_years(date_printed)
    calendars = [_calendar(year.value, rules) for year in years]
    if not years or None in calendars or len(set(calendars)) < len(calendars):
        return FlagName.YEAR_IMPLAUSIBLE
    return None


def _calendar(value: int, rules: FlagSettings) -> str | None:
    if rules.hijri_years[0] <= value <= rules.hijri_years[1]:
        return "hijri"
    if rules.gregorian_years[0] <= value <= rules.gregorian_years[1]:
        return "gregorian"
    return None
