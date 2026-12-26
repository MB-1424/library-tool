"""
evals/ds_v2/contract.py — an item's reference under field-contract@v2 and what the contract says of it (CLAUDE_V3 §2
and §3.1), composed by S-11's own functions (R-18) from values the owner stands behind: ds@v2's from the decided
comparison (write.py), S-15's ds@v2.1 from ds@v2's own and the sitting's answers (evals/sitting/corrected.py). A finding
names an item, a field, a page or a flag, never a value (R-10).
"""

import json
from collections.abc import Iterable, Mapping
from typing import Any

from evals.ds_v2.compare import JSON, TITLE_PARTS, agreement_form
from libtool.extraction.compose import compose_abstract, compose_metadata
from libtool.extraction.flags import Flag, FlagName, holds_two_languages, page_flags
from libtool.extraction.language import deciding_script
from libtool.extraction.settings import ExtractionSettings
from libtool.extraction.tatweel import strip_tatweel
from libtool.extraction.validators import CleanPage, validate_metadata, validate_page

# The flags that name a break of field-contract@v2 (a label, title or rank in a value; nothing at all); any other is a
# signal for a reviewer and only counted.
BREAKS = frozenset({FlagName.LABEL_LEAK, FlagName.ALL_NULL_METADATA})
Finding = tuple[str, bool]  # a unit or page with what was found on it, and whether it breaks the contract


def compose_fields(
    item: str, decided: Mapping[str, Any], extraction: ExtractionSettings
) -> tuple[JSON, list[Finding], list[Finding]]:
    """The item's metadata fields, S-11's compositions of the decided values, the title by its parts; what
    field-contract@v2 (§2) says of them: a value §2 would compose differently, another language than §2 derives, two
    languages in one value; and their flags."""
    title = {part: agreement_form(decided["title"][part], keep_ends=part == "title_separator") for part in TITLE_PARTS}
    plain: JSON = {field: agreement_form(decided[field]) for field in ("author", "year", "college", "department")}
    plain["supervisors"] = [name for name in map(agreement_form, decided["supervisors"]) if name is not None]
    forms = {f"{field}_forms": [plain[field]] if plain[field] else [] for field in ("college", "department")}
    clean = validate_metadata(title | forms | plain | {"date_printed": plain["year"]})
    found = compose_metadata(clean, extraction=extraction)
    fields: JSON = title | {
        "title": found.title,
        "author": found.author,
        "supervisors": list(found.supervisors),
        "year": found.year,
        "college": found.college,
        "department": found.department,
        "language": decided["language"],
    }
    findings = [
        (f"{item}/{name}: §2 composes another value", True)
        for name, value in plain.items()
        if fields[name] != ruled(name, value)
    ]
    if found.language not in (None, decided["language"]):
        findings.append((f"{item}/language: not the language §2 derives", True))
    for name in ("author", "supervisors", "college", "department"):
        values = fields[name] if name == "supervisors" else [fields[name] or ""]
        if any(holds_two_languages(value, rules=extraction.flags) for value in values):
            findings.append((f"{item}/{name}: two languages in one value", True))
    return fields, findings, [_flagged(f"{item}/{flag.field}", flag) for flag in found.flags]


def compose_pages(
    item: str, sources: Iterable[tuple[str, Mapping[str, str | None]]], language: Any, extraction: ExtractionSettings
) -> tuple[JSON, list[Finding]]:
    """Every photographed page's reference in name order, each photo's name with its header, text and keywords, and the
    abstract and keywords S-11 composes from those in the template's language."""
    pages: list[JSON] = []
    clean: dict[int, CleanPage] = {}
    findings: list[Finding] = []
    for index, (photo, source) in enumerate(sources):
        parts = {part: agreement_form(source[part]) for part in ("header", "text", "keywords")}
        clean[index] = validate_page(parts | {"page_status": "transcribed" if parts["text"] else "no_text"})
        script = deciding_script(
            parts["text"] or parts["header"] or "", deciding_share=extraction.language_deciding_share
        )
        pages.append({"photo": photo, "index": index, "lang": script} | parts)
        flags = page_flags(index, clean[index], rules=extraction.flags)
        findings += [_flagged(f"{item}/{photo}", flag) for flag in flags]
    composed = compose_abstract(clean, language, extraction=extraction)
    abstract = composed.abstract if composed is not None else None
    if pages and abstract is None:
        findings.append((f"{item}/abstract: no page in the template's language", True))
    keywords = composed.keywords if composed is not None else None
    return {"abstract": abstract, "keywords": keywords, "abstract_pages": pages}, findings


def values_of(reference: Mapping[str, Any]) -> JSON:
    """A reference without what is always new: its dataset's name and where its values came from."""
    return {key: value for key, value in reference.items() if key not in ("dataset", "provenance")}


def file_bytes(value: Mapping[str, Any]) -> bytes:
    """A dataset's file as it is written."""
    return (json.dumps(value, ensure_ascii=False, indent=1) + "\n").encode("utf-8")


def ruled(field: str, value: Any) -> Any:
    """A value as §2's tatweel rule leaves it, its ends trimmed again; the year and the language keep theirs."""
    if isinstance(value, list):
        return [name for name in (ruled(field, name) for name in value) if name is not None]
    if value is None or field in ("year", "language"):
        return value
    return agreement_form(strip_tatweel(value, keep_hijri_marker=field == "title"))


def _flagged(where: str, flag: Flag) -> Finding:
    return f"{where}: {flag.name.value}", flag.name in BREAKS
