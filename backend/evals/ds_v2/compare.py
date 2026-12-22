"""
evals/ds_v2/compare.py — `compare` (CLAUDE_V3 §9 S-12 round 2: AC-6; the ds@v2 method's point 2 of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r41]; Q4 (a) of [DOC r42]): the two drafts compared unit by unit and, for the metadata
only, ds@v1 after S-04's reference side as a third source, never for a page (E1 of [DOC r40]; K-74).

The agreement rule (the spec's "Agreement"): every available source equal after NFC, §2's tashkeel set removed and each
whitespace run made one space, the ends trimmed (a title separator's ends kept); nothing else is folded, so a hamza or
alef form, ى or ي, ة or ه, a digit script, punctuation, tatweel, letter case or a space inside a name is a difference.
null equals null, a null against a value differs, lists go entry by entry, and a draft that prints more than one form of
college or department differs too (the owner, 2026-11-21: "a field where a draft gives more than one value counts as a
disagreement"). An agreed unit is stored as the rule writes it.

Units: per item the title (its four parts together; against ds@v1 the composed title), author, supervisors, year,
college, department and language, every composed one by S-11's own functions (R-18); per abstract page its header, its
keywords, each differing word span of its text (Q4 (a)) with a few words around it, and the page itself, which the owner
may read in full (the sample's 3 pages must be). Forced to the owner whatever the sources say (I-05): item07's college
and department, item13's title, item14's year. The comparison goes to the gitignored eval/local/ds-v2/comparison.json
(R-10); `summary` gives counts only.

A tatweel is compared as it was read: field-contract@v2 ([DOC r50]) drops it from the reference `write` composes, not
from what the sources gave, so the same drafts still make the comparison that the owner's decisions rest on.
"""

import difflib
import hashlib
import json
import re
import unicodedata
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evals.ds_v2 import DRAFTS, SESSIONS, index_path, session_dir, set_sha256
from evals.references import load_reference
from libtool.extraction.compose import choose_form, compose_metadata, compose_title
from libtool.extraction.settings import ExtractionSettings
from libtool.extraction.tashkeel import strip_tashkeel
from libtool.extraction.validators import CleanMetadata, validate_metadata

JSON = dict[str, Any]
KIND = "ds@v2 comparison"
VERSION = 1
DS_V1 = "ds-v1"
COMPARISON_NAME = "comparison.json"
RULE = "NFC; §2's tashkeel set removed; each whitespace run one space; the ends trimmed (a title separator's kept)"
METADATA_FIELDS = ("title", "author", "supervisors", "year", "college", "department", "language")
TITLE_PARTS = ("title_main", "title_separator", "title_subtitle", "title_parallel")
FORMS = {"college": "college_forms", "department": "department_forms"}
# The key of the draft's `sources` that names each field's photo (INSTRUCTION.md v1); the language follows the title.
PHOTO_KEY = {
    "title": "title",
    "author": "author",
    "supervisors": "supervisors",
    "year": "date",
    "college": "college",
    "department": "department",
    "language": "title",
}
FORCED = frozenset({("item07", "college"), ("item07", "department"), ("item13", "title"), ("item14", "year")})
CONTEXT_WORDS = 5  # each side of a span (Q4 (a): "shown with a few words around it")
LANGUAGES = ("arabic", "english")
TITLE_PAGE, COVER = "inner.jpg", "cover.jpg"
_WHITESPACE = re.compile(r"\s+")


def agreement_form(text: str | None, *, keep_ends: bool = False) -> str | None:
    """A text as the agreement rule writes it: NFC, without §2's tashkeel, each whitespace run one space, the ends
    trimmed unless kept (a title separator's); None for None or for a text that leaves nothing."""
    if text is None:
        return None
    plain = unicodedata.normalize("NFC", strip_tashkeel(unicodedata.normalize("NFC", text)))
    spaced = _WHITESPACE.sub(" ", plain)
    result = spaced if keep_ends else spaced.strip()
    return result or None


def words(text: str | None) -> list[str]:
    """A text's words after the agreement rule, so a span never differs by tashkeel or whitespace alone."""
    form = agreement_form(text)
    return form.split(" ") if form else []


@dataclass(frozen=True)
class Draft:
    """One session's draft of one item (INSTRUCTION.md v1's format, which `check` has validated)."""

    session: str
    item: str
    sha256: str
    metadata: CleanMetadata
    sources: Mapping[str, str | None]
    pages: Mapping[str, Mapping[str, str | None]]


def load_draft(local: Path, session: str, item: str) -> Draft:
    data = (session_dir(local, session) / DRAFTS / f"{item}.json").read_bytes()
    raw = json.loads(data.decode("utf-8"))
    pages = {page["photo"]: page for page in raw["pages"]}
    metadata = validate_metadata(raw["metadata"])  # S-11's own shaping: trimmed, blank as null, lists cleaned
    return Draft(session, item, hashlib.sha256(data).hexdigest(), metadata, raw["sources"], pages)


def draft_values(draft: Draft, extraction: ExtractionSettings) -> JSON:
    """The draft's metadata units as the rule writes them, every composed field by S-11's own functions, before the
    field contract drops the tatweel that was read."""
    meta = draft.metadata
    composed = compose_metadata(meta, extraction=extraction)

    def form(forms: Sequence[str]) -> str | None:
        return agreement_form(choose_form(forms, composed.language, deciding_share=extraction.language_deciding_share))

    title = {
        "title_main": agreement_form(meta["title_main"]),
        "title_separator": agreement_form(meta["title_separator"], keep_ends=True),
        "title_subtitle": agreement_form(meta["title_subtitle"]),
        "title_parallel": agreement_form(meta["title_parallel"]),
    }
    return {
        "title": title,
        "title_composed": agreement_form(
            compose_title(title["title_main"], title["title_separator"], title["title_subtitle"])
        ),
        "author": agreement_form(meta["author"]),
        "supervisors": _entries(meta["supervisors"], distinct=False),
        "year": agreement_form(composed.year),
        "date_printed": agreement_form(meta["date_printed"]),
        "college": form(meta["college_forms"]),
        "college_forms": _entries(meta["college_forms"], distinct=True),
        "department": form(meta["department_forms"]),
        "department_forms": _entries(meta["department_forms"], distinct=True),
        "language": composed.language,
    }


def reference_values(dataset: Path, item: str) -> tuple[JSON, str]:
    """ds@v1's seven units after S-04's reference side (evals/references.py), and its expected.json's SHA-256."""
    reference = load_reference(dataset / item)
    fields = reference.fields
    supervisor = agreement_form(fields["supervisors"])  # ds@v1 holds one text: one entry, or none
    values = {
        "title_composed": agreement_form(fields["title"]),
        "author": agreement_form(fields["author"]),
        "supervisors": [supervisor] if supervisor is not None else [],
        "year": agreement_form(fields["year"]),
        "college": agreement_form(fields["college"]),
        "department": agreement_form(fields["department"]),
        "language": fields["language"],
    }
    return values, reference.sha256


def metadata_unit(item: str, field: str, drafts: Mapping[str, Draft], values: Mapping[str, JSON], v1: JSON) -> JSON:
    """One metadata unit: its reasons to go to the owner (none when it agrees), its options and what each source
    shows."""
    compared = "title_composed" if field == "title" else field  # ds@v1 has the composed title only
    reasons = [] if values["fable"][field] == values["opus"][field] else ["drafts"]
    if any(v1[compared] != values[session][compared] for session in SESSIONS):
        reasons.append(DS_V1)
    if field in FORMS:
        reasons += [f"forms:{session}" for session in SESSIONS if len(values[session][FORMS[field]]) > 1]
    if (item, field) in FORCED:
        reasons.append("forced")
    options: list[JSON] = [{"id": session, "source": session, "value": values[session][field]} for session in SESSIONS]
    for session in SESSIONS if field in FORMS else ():
        for number, form in enumerate(values[session][FORMS[field]], start=1):
            if form != values[session][field]:
                options.append({"id": f"{session}:{number}", "source": session, "form": number, "value": form})
    if field != "title":  # ds@v1's title has no parts, which ds@v2 stores: a title is picked from a draft or typed
        options.append({"id": DS_V1, "source": DS_V1, "value": v1[compared]})
    if field == "language":  # derived, never transcribed (R-18): the owner picks the template, never types it
        options += [{"id": language, "source": "owner", "value": language} for language in LANGUAGES]
    shown = {session: _shown(field, values[session]) for session in SESSIONS} | {DS_V1: {"value": v1[compared]}}
    photos = [p for p in (TITLE_PAGE, COVER) if any(drafts[s].sources.get(PHOTO_KEY[field]) == p for s in SESSIONS)]
    agree = not set(reasons) - {"forced"}
    return _unit(
        f"{item}/{field}",
        item,
        "metadata",
        field,
        reasons,
        options,
        photos=photos or [TITLE_PAGE, COVER],
        shown=shown,
        agree=agree,
        value=values["fable"][field] if agree else None,
    )


def page_units(item: str, photo: str, drafts: Mapping[str, Draft]) -> tuple[list[JSON], JSON]:
    """A page's units (header, keywords, each differing word span, the page itself) and its segments: the agreed
    words and the spans in order, from which the decided text is composed."""
    page_id = f"{item}/{photo}"
    fable, opus = drafts["fable"].pages[photo], drafts["opus"].pages[photo]
    units = []
    for field in ("header", "keywords"):
        found = {session: agreement_form(drafts[session].pages[photo][field]) for session in SESSIONS}
        options = [{"id": session, "source": session, "value": found[session]} for session in SESSIONS]
        agree = found["fable"] == found["opus"]
        unit = _unit(f"{page_id}/{field}", item, field, field, [] if agree else ["drafts"], options, photos=[photo])
        units.append(unit | {"page": page_id, "agree": agree, "value": found["fable"] if agree else None})
    by_fable, by_opus = words(fable["text"]), words(opus["text"])
    segments: list[JSON] = []
    matcher = difflib.SequenceMatcher(None, by_fable, by_opus, autojunk=False)  # autojunk would drop common words
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            segments.append({"equal": " ".join(by_fable[i1:i2])})
            continue
        unit_id = f"{page_id}/text/{sum(1 for s in segments if 'span' in s) + 1}"
        segments.append({"span": unit_id})
        options = [
            {"id": "fable", "source": "fable", "value": " ".join(by_fable[i1:i2])},
            {"id": "opus", "source": "opus", "value": " ".join(by_opus[j1:j2])},
        ]
        span = _unit(unit_id, item, "span", "text", ["drafts"], options, photos=[photo], page=page_id, agree=False)
        span["before"] = " ".join(by_fable[max(0, i1 - CONTEXT_WORDS) : i1])
        span["after"] = " ".join(by_fable[i2 : i2 + CONTEXT_WORDS])
        span["position"] = round(i1 / len(by_fable), 3) if by_fable else round(j1 / len(by_opus), 3)
        units.append(span)
    units.append(_unit(f"{page_id}/page", item, "page", "page", [], [], photos=[photo], page=page_id, agree=True))
    status = {session: drafts[session].pages[photo]["page_status"] for session in SESSIONS}
    page = {"id": page_id, "item": item, "photo": photo, "page_status": status, "segments": segments}
    return units, page


def build(local: Path, dataset: Path, extraction: ExtractionSettings) -> JSON:
    """The whole comparison, from the drafts, index.json and ds@v1, which it only reads."""
    index = json.loads(index_path(local).read_text(encoding="utf-8"))
    units: list[JSON] = []
    pages: list[JSON] = []
    files: dict[str, dict[str, str]] = {session: {} for session in SESSIONS}
    ds_v1: dict[str, str] = {}
    photos: dict[str, list[JSON]] = {}
    for item in sorted(index["items"]):
        drafts = {session: load_draft(local, session, item) for session in SESSIONS}
        for session in SESSIONS:
            files[session][f"{item}.json"] = drafts[session].sha256
        values = {session: draft_values(drafts[session], extraction) for session in SESSIONS}
        v1, ds_v1[item] = reference_values(dataset, item)
        photos[item] = [_photo(item, photo) for photo in index["items"][item]["photos"]]
        units += [metadata_unit(item, field, drafts, values, v1) for field in METADATA_FIELDS]
        for photo in index["items"][item]["photos"]:
            if photo["role"] == "abstract_page":
                found, page = page_units(item, photo["name"], drafts)
                units += found
                pages.append(page)
    return {
        "kind": KIND,
        "version": VERSION,
        "rule": RULE,
        "forced": sorted(f"{item}/{field}" for item, field in FORCED),
        "drafts": {session: {"sha256": set_sha256(files[session]), "files": files[session]} for session in SESSIONS},
        "ds_v1": ds_v1,
        "photos": photos,
        "units": units,
        "pages": pages,
    }


def write_comparison(local: Path, comparison: JSON) -> str:
    """comparison.json, its bytes the same for the same drafts (sorted keys); returns their SHA-256."""
    data = (json.dumps(comparison, ensure_ascii=False, indent=1, sort_keys=True) + "\n").encode("utf-8")
    (local / COMPARISON_NAME).write_bytes(data)
    return hashlib.sha256(data).hexdigest()


def load_comparison(local: Path) -> tuple[JSON, str]:
    data = (local / COMPARISON_NAME).read_bytes()
    comparison = json.loads(data.decode("utf-8"))
    if not isinstance(comparison, dict) or comparison.get("kind") != KIND or comparison.get("version") != VERSION:
        raise ValueError(f"{COMPARISON_NAME} is not a comparison of version {VERSION}")
    return comparison, hashlib.sha256(data).hexdigest()


def summary(comparison: JSON) -> list[str]:
    """The comparison as counts only (R-10): where the owner's decisions are, by field and by reason."""
    units = comparison["units"]
    meta = [u for u in units if u["kind"] == "metadata"]
    to_decide = [u for u in meta if u["reasons"]]
    by_field = Counter(u["field"] for u in to_decide)
    reasons = Counter(reason.split(":")[0] for u in to_decide for reason in u["reasons"])
    only_v1 = sum(1 for u in to_decide if u["reasons"] == [DS_V1])
    pages = comparison["pages"]
    spans = Counter(u["page"] for u in units if u["kind"] == "span")
    heads = sum(1 for u in units if u["kind"] == "header" and u["reasons"])
    keys = sum(1 for u in units if u["kind"] == "keywords" and u["reasons"])
    statuses = sum(1 for p in pages if len(set(p["page_status"].values())) > 1)
    fields = ", ".join(f"{field} {by_field[field]}" for field in METADATA_FIELDS)
    lines = [
        f"items {len(comparison['photos'])}, pages {len(pages)}; metadata units {len(meta)}: agreed "
        f"{len(meta) - len(to_decide)}, to decide {len(to_decide)} ({fields})",
        f"metadata reasons (a unit may have two): the drafts differ {reasons['drafts']}, ds@v1 differs "
        f"{reasons[DS_V1]} (the only reason on {only_v1}), a draft gives more than one form {reasons['forms']}, "
        f"forced {reasons['forced']}",
        f"pages: headers to decide {heads} of {len(pages)}, keywords {keys} of {len(pages)}; text spans "
        f"{sum(spans.values())} on {len(spans)} pages (at most {max(spans.values(), default=0)} on one); page "
        f"statuses that differ {statuses}",
        f"to decide in all: {len(to_decide) + heads + keys + sum(spans.values())} units, then the sample's 3 pages",
    ]
    return lines


def _unit(
    unit_id: str,
    item: str,
    kind: str,
    field: str,
    reasons: Sequence[str],
    options: Sequence[JSON],
    *,
    photos: Sequence[str],
    agree: bool = False,
    page: str | None = None,
    shown: JSON | None = None,
    value: object = None,
) -> JSON:
    unit: JSON = {"id": unit_id, "item": item, "kind": kind, "field": field, "reasons": list(reasons)}
    unit |= {"options": list(options), "photos": list(photos), "agree": agree, "value": value}
    if page is not None:
        unit["page"] = page
    if shown is not None:
        unit["shown"] = shown
    return unit


def _shown(field: str, values: JSON) -> JSON:
    """What a draft shows beside its value: the title's composed form, the printed date, every printed form."""
    shown: JSON = {"value": values[field]}
    if field == "title":
        shown["composed"] = values["title_composed"]
    elif field == "year":
        shown["date_printed"] = values["date_printed"]
    elif field in FORMS:
        shown["forms"] = values[FORMS[field]]
    return shown


def _entries(values: Sequence[str], *, distinct: bool) -> list[str]:
    """A list's entries as the rule writes them, in printed order, an empty one dropped; a form printed twice (on the
    title page and the cover) is one value, while a name listed twice stays twice for the owner to see."""
    found: list[str] = []
    for value in values:
        form = agreement_form(value)
        if form is not None and not (distinct and form in found):
            found.append(form)
    return found


def _photo(item: str, photo: JSON) -> JSON:
    names = [copy["name"] for copy in photo["copies"]]
    copies = {"whole": photo["name"]} | {
        part: name for part in ("top", "bottom") for name in names if name.endswith(f"-{part}.jpg")
    }
    return {"name": photo["name"], "role": photo["role"], "path": f"eval/{item}/{photo['name']}", "copies": copies}
