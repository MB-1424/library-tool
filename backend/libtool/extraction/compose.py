"""
libtool/extraction/compose.py — the record's fields composed from what the calls read (CLAUDE_V3 §2, §4.4), in code,
never by the model (R-18), and pure: a value is joined or chosen, never edited (R-17).

- The title (D-14; Q2 (a) and Q3 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r28]): the main title, the separator exactly as
  printed or one space where the subtitle starts on its own line with nothing printed between, then the subtitle; a
  line break inside a part is one space; never the parallel title.
- The year (Q6): year.compose_year.
- The language: §2's rule (derive_language), its step 2 over every printed form of college and department.
- College and department: the first printed form in the template's script, otherwise the first form, as printed.
- The abstract and keywords: the texts and keywords of the pages in the template's script, in page order (a page that
  holds keywords alone goes by theirs; decision 4 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r65]); a page in
  the other script is left out and flagged; a page that holds both scripts is entered whatever the template, since code
  cannot split it, and page_flags flags it (two_languages_on_page) for the reviewer to remove the other language's part
  (decision 1 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r30]); with no language yet they wait for the reviewer's choice (S-28
  calls the same function).
- Tashkeel (the tashkeel rule of CLAUDE_V3_HISTORY_2026Q4.md [DOC r31]): title, author, supervisors, year, college and
  department are composed from copies of the parts without it (tashkeel.py), so the record carries none; the parts,
  the language, the flags, the abstract and the keywords see the text as the model returned it.
- Tatweel (field-contract@v2, CLAUDE_V3_HISTORY_2026Q4.md [DOC r50]): gone from the same copies of title, author,
  supervisors, college and department (tatweel.py), but for a Hijri marker's in a title; year.py keeps the year's.
"""

import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass

from libtool.extraction.flags import Flag, FlagName, holds_two_languages, metadata_flags
from libtool.extraction.language import Language, deciding_script, derive_language
from libtool.extraction.settings import ExtractionSettings
from libtool.extraction.tashkeel import strip_tashkeel
from libtool.extraction.tatweel import strip_tatweel
from libtool.extraction.validators import CleanMetadata, CleanPage
from libtool.extraction.year import compose_year

# A printed line break, with the spaces around it: Midad's one title field takes one space there (Q3).
_LINE_BREAK = re.compile(r"\s*\n\s*")


@dataclass(frozen=True)
class MetadataResult:
    """The metadata component's record fields and flags; the parts it came from stay in the job result."""

    title: str | None
    author: str | None
    supervisors: tuple[str, ...]
    year: str | None
    college: str | None
    department: str | None
    language: Language | None
    language_step: int
    flags: tuple[Flag, ...]


@dataclass(frozen=True)
class AbstractResult:
    """The abstract and keywords from the template-language pages, which pages went in, which were left out, flags."""

    abstract: str | None
    keywords: str | None
    entered: tuple[int, ...]
    left_out: tuple[int, ...]
    flags: tuple[Flag, ...]


def compose_title(main: str | None, separator: str | None, subtitle: str | None) -> str | None:
    """Midad's one title field from its printed parts; None without a main title (its parts stay in the result)."""
    if main is None:
        return None
    if subtitle is None:
        return _one_line(main)
    return _one_line(main) + (" " if separator is None else _one_line(separator)) + _one_line(subtitle)


def choose_form(forms: Sequence[str], language: Language | None, *, deciding_share: float) -> str | None:
    """The first form in the template's script; otherwise the first form, as printed (never translated, R-17)."""
    for form in forms if language is not None else ():
        if deciding_script(form, deciding_share=deciding_share) == language:
            return form
    return forms[0] if forms else None


def compose_metadata(clean: CleanMetadata, *, extraction: ExtractionSettings) -> MetadataResult:
    """The record's metadata fields, without tashkeel and tatweel, the language and every metadata flag."""
    share = extraction.language_deciding_share
    colleges, departments = clean["college_forms"], clean["department_forms"]
    decided = derive_language(
        clean["title_main"], "\n".join(colleges) or None, "\n".join(departments) or None, deciding_share=share
    )
    flags = metadata_flags(clean, rules=extraction.flags)
    if decided.conflict:
        flags.append(Flag(FlagName.LANGUAGE_CONFLICT, "language"))
    if decided.language is not None:
        for field, values in (("author", [clean["author"]]), ("supervisors", clean["supervisors"])):
            if _other_script(values, decided.language, share):
                flags.append(Flag(FlagName.OTHER_LANGUAGE, field))
    separator, date = clean["title_separator"], clean["date_printed"]
    return MetadataResult(
        title=compose_title(
            _catalogued(clean["title_main"], title=True),
            None if separator is None else _stripped(separator, title=True) or None,  # its spaces are printed text
            _catalogued(clean["title_subtitle"], title=True),
        ),
        author=_catalogued(clean["author"]),
        supervisors=tuple(name for name in map(_catalogued, clean["supervisors"]) if name is not None),
        year=compose_year(None if date is None else strip_tashkeel(date)),
        college=_catalogued(choose_form(colleges, decided.language, deciding_share=share)),
        department=_catalogued(choose_form(departments, decided.language, deciding_share=share)),
        language=decided.language,
        language_step=decided.step,
        flags=tuple(flags),
    )


def compose_abstract(
    pages: Mapping[int, CleanPage], language: Language | None, *, extraction: ExtractionSettings
) -> AbstractResult | None:
    """The abstract and keywords from the pages in `language`'s script, by page index; None until a language is
    known. The caller passes the pages whose outcome is ok; a page without text and keywords enters nothing, and where
    no page that entered has a text, the abstract is missing and flagged so (abstract_empty)."""
    if language is None:
        return None
    share = extraction.language_deciding_share
    texts: list[str] = []
    keywords: list[str] = []
    entered: list[int] = []
    left_out: list[int] = []
    flags: list[Flag] = []
    for index in sorted(pages):
        text, printed = pages[index]["text"], pages[index]["keywords"]
        read = text if text is not None else printed
        if read is None:
            continue
        if not holds_two_languages(read, rules=extraction.flags) and _other_script([read], language, share):
            left_out.append(index)
            flags.append(Flag(FlagName.OTHER_LANGUAGE, "abstract", index))
            continue
        entered.append(index)
        if text is not None:
            texts.append(text)
        if printed is not None:
            keywords.append(printed)
    if entered and not texts:
        flags.append(Flag(FlagName.ABSTRACT_EMPTY, "abstract"))
    joined = "\n".join(keywords) or None
    if joined is not None and _other_script([joined], language, share):
        flags.append(Flag(FlagName.OTHER_LANGUAGE, "keywords"))
    return AbstractResult("\n\n".join(texts) or None, joined, tuple(entered), tuple(left_out), tuple(flags))


def _one_line(text: str) -> str:
    return _LINE_BREAK.sub(" ", text)


def _stripped(text: str, *, title: bool) -> str:
    return strip_tatweel(strip_tashkeel(text), keep_hijri_marker=title)


def _catalogued(value: str | None, *, title: bool = False) -> str | None:
    """A part of a catalogued text field as a cataloguer types it, without tashkeel and tatweel, trimmed again; a part
    of nothing else becomes None."""
    return None if value is None else _stripped(value, title=title).strip() or None


def _other_script(values: Iterable[str | None], language: Language, share: float) -> bool:
    """True when a value's deciding script is the other template's; a value without one is never flagged."""
    scripts = (deciding_script(value, deciding_share=share) for value in values if value is not None)
    return any(script is not None and script != language for script in scripts)
