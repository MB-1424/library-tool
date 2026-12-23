"""
evals/references.py — ds@v1 as S-04 reads it (CLAUDE_V3 §3.1; the S-04 spec; Q7 (a) and Q8 (a) of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r33]): an item's photos by role with the abstract pages a librarian would upload (the
template language's only), its references, the fields S-04 reports only, and the reference side: read-only rules,
scoring only (R-17), that bring a ds@v1 reference to field-contract@v1 where a rule can, each counted per item.
field-contract@v2's tatweel rule needs none here: ds@v1 holds no tatweel in the five fields it covers ([DOC r50]).

eval/ is never written (I-05): every file is opened for reading, as UTF-8 (R-27). A rule's count tells the report where
it changed a reference. `Reference` is also ds@v2's shape (S-12): repaired by a person, so no rule applies, with every
photographed page's own reference; evals/dataset.py reads it through the manifest. Nothing here prints or logs a value
(R-10).
"""

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from evals.scoring import METADATA_BURDEN
from libtool.extraction.flags import KEYWORDS_LABELS, is_label_word, match_word
from libtool.extraction.language import Language
from libtool.extraction.tashkeel import strip_tashkeel
from libtool.extraction.year import compose_year

DS_V1, DS_V2 = "ds@v1", "ds@v2"
DS_V2_1 = "ds@v2.1"  # ds@v2 with corrected values, written only when there is one (S-14's AC-8)
# The record fields S-04 compares with ds@v1 (the field contract's names; ds@v1 calls `supervisors` "supervisor").
METADATA_FIELDS = ("title", "author", "supervisors", "year", "college", "department", "language")
# ds@v1's defects that no rule repairs, each with its kind (never a value, R-10): these fields are reported only, each
# field-run counted as a reference defect, never pooled (Q8 (a); §3.1; AC-9 of [DOC r36], owner, 2026-11-16, which found
# every metadata miss of the S-04 smoke a reference defect; I-05 repairs them in ds@v2).
REFERENCE_DEFECTS: Mapping[tuple[str, str], str] = {
    ("item01", "college"): "the reference names another college",
    ("item04", "author"): "a space printed inside the name is missing",
    ("item04", "title"): "a colon the title page does not print",
    ("item04", "year"): "the Hijri marker without its printed tatweel form",
    ("item06", "supervisors"): "two names in one text",
    ("item07", "year"): "null, although the title page prints one",
    ("item09", "supervisors"): "two names in one text",
    ("item15", "college"): "a book that prints no college",
    ("item15", "department"): "a book that prints no department",
    ("item15", "year"): "spaces and a marker form the title page does not print",
}
REPORTED_ONLY: Mapping[str, frozenset[str]] = {
    item: frozenset(field for (owner, field) in REFERENCE_DEFECTS if owner == item)
    for item in sorted({item for item, _ in REFERENCE_DEFECTS})
}
# The items whose abstract page prints keywords (§3.1, the photo survey of [DOC r27]); ds@v1 has no keywords
# reference, so keywords are reported only, and an output on any other item counts as invented.
KEYWORDS_PRINTED = frozenset({"item01", "item02", "item09", "item10"})
# The photos by role: inner.jpg is the title page on all 15 items ([DOC r11]); abstract1.jpg and abstract2.jpg are the
# thesis's own abstract pages; where abstractEN.jpg exists the thesis prints both languages and abstract1.jpg holds the
# Arabic page (`[S-05 FINDINGS]` VC-19, VC-35).
TITLE_PAGE = "inner.jpg"
COVER = "cover.jpg"
OWN_PAGES = ("abstract1.jpg", "abstract2.jpg")
ENGLISH_PAGE = "abstractEN.jpg"
# What may be left at either end of a name once a label word goes ("Alpha Beta, MSc" → "Alpha Beta,").
_NAME_ENDS = " ,;:\u060c\u061b-\u2013\u2014"


@dataclass(frozen=True)
class ItemPhotos:
    """One item's photos by role (§2; NC-07): the abstract pages in page order, the template language's only."""

    title_page: Path | None
    cover: Path | None
    abstract_pages: tuple[Path, ...]


@dataclass(frozen=True)
class PageReference:
    """One photographed abstract page of ds@v2 (§3.1): its photo by name and SHA-256, its place among the item's pages,
    its language, and what it prints."""

    photo: str
    sha256: str
    index: int
    lang: str | None
    header: str | None
    text: str | None
    keywords: str | None


@dataclass(frozen=True)
class Reference:
    """One item's reference: `fields` holds METADATA_FIELDS (the supervisors joined by a newline, as §3.2 scores a list)
    and `sha256` is expected.json's. On ds@v1, after the reference side: `abstract` is the template-language page or
    pages whole, as one line, `rules` counts each rule's changes, and there are no `pages`. On ds@v2: `abstract` and
    `keywords` are field-contract@v2's fields, and `pages` holds every photographed page."""

    item: str
    sha256: str
    language: str | None
    fields: Mapping[str, str | None]
    abstract: str | None
    rules: Mapping[str, int]
    dataset: str = DS_V1
    keywords: str | None = None
    pages: tuple[PageReference, ...] = ()

    def scores(self, field: str) -> bool:
        """Whether the field is pooled: on ds@v1 by `scored`; on ds@v2 the six fields a librarian types, the language,
        which code derives, reported apart (the S-12 spec's pre-registration)."""
        return scored(self.item, field) if self.dataset == DS_V1 else field in METADATA_BURDEN

    @property
    def template(self) -> Language | None:
        """The language as the extraction takes it, passed in as a reviewer's choice would be."""
        return "arabic" if self.language == "arabic" else "english" if self.language == "english" else None

    @property
    def prints_keywords(self) -> bool:
        """Whether the template-language pages print keywords, so that an output on another item is invented."""
        return keywords_expected(self.item) if self.dataset == DS_V1 else self.keywords is not None


def item_photos(item_dir: Path, language: str | None) -> ItemPhotos:
    """The photos a librarian would upload for the item (Q7 (a)): the title page, the cover and the abstract pages in
    the template's language; a two-language thesis needs its `language` to pick its page."""

    def present(name: str) -> Path | None:
        path = item_dir / name
        return path if path.is_file() else None

    own = tuple(path for path in map(present, OWN_PAGES) if path is not None)
    english = present(ENGLISH_PAGE)
    if english is None:
        pages = own
    elif language == "english":
        pages = (english,)
    elif language == "arabic":
        pages = own[:1]
    else:
        raise ValueError(f"{item_dir.name} prints its abstract in two languages: its language picks the page")
    return ItemPhotos(present(TITLE_PAGE), present(COVER), pages)


def load_reference(item_dir: Path) -> Reference:
    """The item's expected.json, read once as UTF-8 bytes (its SHA-256 over them), with the reference side applied."""
    data = (item_dir / "expected.json").read_bytes()
    raw = json.loads(data.decode("utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"{item_dir.name}: expected.json holds no object")
    author, author_labels = strip_name_labels(_text(raw, "author"))
    supervisors, supervisor_labels = strip_name_labels(_text(raw, "supervisor"))
    year, year_composed = compose_reference_year(raw.get("year"))
    abstract, keywords_label = strip_keywords_label(_text(raw, "abstract"))
    fields = {
        "title": _text(raw, "title"),
        "author": author,
        "supervisors": supervisors,
        "year": year,
        "college": _text(raw, "college"),
        "department": _text(raw, "department"),
        "language": _text(raw, "language"),
    }
    rules = {
        "author_labels": author_labels,
        "supervisor_labels": supervisor_labels,
        "year_composed": int(year_composed),
        "keywords_label": keywords_label,
    }
    return Reference(item_dir.name, hashlib.sha256(data).hexdigest(), fields["language"], fields, abstract, rules)


def scored(item: str, field: str) -> bool:
    """Whether S-04 pools the field for the item (Q8 (a)): a record field with a ds@v1 reference and no defect that no
    rule repairs; the rest is reported only."""
    return field in METADATA_FIELDS and field not in REPORTED_ONLY.get(item, frozenset())


def keywords_expected(item: str) -> bool:
    """Whether the item's abstract page prints keywords (§3.1's survey), so that an output elsewhere is invented."""
    return item in KEYWORDS_PRINTED


def strip_name_labels(text: str | None) -> tuple[str | None, int]:
    """A name reference without the labels, academic titles, ranks and degree suffixes that field-contract@v1 leaves
    out of names (§2), read by flags.py's own word lists, which label_leak uses; the separators left at either end
    trimmed; and how many words went. ds@v1 keeps a rank in every thesis supervisor reference (K-22) and in some author
    references."""
    if text is None:
        return None, 0
    tokens = text.split()
    kept = [token for token in tokens if not is_label_word(token)]
    if len(kept) == len(tokens):
        return text, 0
    return " ".join(kept).strip(_NAME_ENDS) or None, len(tokens) - len(kept)


def compose_reference_year(value: object) -> tuple[str | None, bool]:
    """A year reference as §2 composes the year, by year.py's own rule (R-18), tashkeel dropped first as compose.py
    drops it: ds@v1 joins two calendars with a dash and stores three years as numbers (a number is read as its digits).
    A reference without a 4-digit year is kept as it is. Returns the reference and whether the rule changed it."""
    if value is None:
        return None, False
    if isinstance(value, bool) or not isinstance(value, str | int):
        raise ValueError("a year reference is a string, a number or null")
    text = str(value)
    composed = compose_year(strip_tashkeel(text))
    if composed is None:
        return text, isinstance(value, int)
    return composed, composed != text or isinstance(value, int)


def strip_keywords_label(text: str | None) -> tuple[str | None, int]:
    """A page reference without the keywords' own label, which field-contract@v1 keeps out of the keywords (§2; Q12 of
    [DOC r28]) while ds@v1's whole-page references hold it: the first run of words that matches one of flags.py's
    labels, as label_leak matches them, goes with the punctuation those words carry; the count is 0 or 1."""
    if text is None:
        return None, 0
    tokens = text.split()
    words = [match_word(token) for token in tokens]
    for start in range(len(tokens)):
        for label in KEYWORDS_LABELS:
            if tuple(words[start : start + len(label)]) == label:
                return " ".join(tokens[:start] + tokens[start + len(label) :]), 1
    return text, 0


def _text(raw: Mapping[str, object], key: str) -> str | None:
    """A text reference, or None; ds@v1 holds only strings, numbers (`year`) and nulls."""
    value = raw.get(key)
    if value is None or isinstance(value, str):
        return value
    raise ValueError(f"the reference's {key} is not a string")
