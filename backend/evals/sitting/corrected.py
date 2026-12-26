"""
evals/sitting/corrected.py — ds@v2.1 from the owner's sitting (CLAUDE_V3 §3.1; the S-15 spec, AC-8): ds@v2's references
with the values the owner chose otherwise, composed again by S-11's own functions under the same checks as ds@v2
(evals/ds_v2/contract.py), into eval/ds-v2.1/ with a manifest that names ds@v2's by SHA-256. Made only when a value
changes; ds@v2's files are read and never written; the same answers always give the same bytes, so that the scoring can
hold the folder against them. Refused, by item, field or page and never by value (R-10): a chosen reading the field
contract cannot hold as it is, and an item without a change that composes otherwise than ds@v2 has it.
"""

import hashlib
import json
import re
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from evals.dataset import FIELD_CONTRACT, MANIFEST_KIND, MANIFESTS, REFERENCES, reference_path, sha256_of
from evals.ds_v2.compare import JSON, TITLE_PARTS
from evals.ds_v2.contract import compose_fields, compose_pages, file_bytes, values_of
from evals.references import DS_V2, DS_V2_1
from evals.scoring import distance
from evals.sitting import SittingError
from evals.words import Difference, Wording
from libtool.extraction.compose import compose_title
from libtool.extraction.settings import ExtractionSettings

_JOINT = re.compile(r"[\W_]+")


@dataclass
class Changes:
    """What the answers change in ds@v2: field values by item and field, None for "not printed"; words by page
    ("itemNN/<photo>"); and for the provenance the card and the time of each."""

    fields: dict[tuple[str, str], str | None] = field(default_factory=dict)
    words: dict[str, list[Difference]] = field(default_factory=dict)
    provenance: dict[str, dict[str, JSON]] = field(default_factory=dict)

    @property
    def items(self) -> list[str]:
        return sorted({item for item, _ in self.fields} | {page.split("/")[0] for page in self.words})


def compose_corrected(
    root: Path,
    changes: Changes,
    made_from: Mapping[str, Any],
    decisions: Mapping[str, Any],
    extraction: ExtractionSettings,
) -> dict[str, bytes]:
    """Each file's bytes by its path below eval/, the manifest last; empty when nothing changes."""
    if not changes.items:
        return {}
    path = root / MANIFESTS[DS_V2]
    before = json.loads(path.read_text(encoding="utf-8"))
    files: dict[str, bytes] = {}
    problems: list[str] = []
    for item in sorted(Path(name).parts[1] for name in before["references"]):
        raw = json.loads((root / reference_path(item)).read_text(encoding="utf-8"))
        made, found = _reference(raw, item, changes, extraction)
        problems += found
        files[reference_path(item, DS_V2_1)] = file_bytes(made)
    if problems:
        raise SittingError("; ".join(problems))
    corrects = {"dataset": DS_V2, "manifest_sha256": sha256_of(path)}
    units = [f"{item}/{place}" for item in changes.items for place in changes.provenance[item]]
    manifest = {
        "kind": MANIFEST_KIND,
        "dataset": DS_V2_1,
        "field_contract": FIELD_CONTRACT,
        "corrects": corrects | {"units": units, "items": changes.items},
        "photos": before["photos"],
        "references": {name: hashlib.sha256(data).hexdigest() for name, data in files.items()},
        "made_from": dict(made_from),
        "decisions": dict(decisions),
    }
    return files | {MANIFESTS[DS_V2_1]: file_bytes(manifest)}


def _reference(raw: JSON, item: str, changes: Changes, extraction: ExtractionSettings) -> tuple[JSON, list[str]]:
    """The item's reference with its changes, and what keeps it from being one."""
    own = {name: value for (owner, name), value in changes.fields.items() if owner == item}
    decided: JSON = {"title": {part: raw[part] for part in TITLE_PARTS}}
    decided |= {name: raw[name] for name in ("author", "supervisors", "year", "college", "department", "language")}
    problems = []
    for name, value in own.items():
        if name == "title":
            parts = divided(value, decided["title"])
            if parts is None:
                problems.append(f"{item}/title: the chosen reading cannot be divided as ds@v2 divides the title")
            decided["title"] = parts or decided["title"]
        else:
            decided[name] = (value or "").split("\n") if name == "supervisors" else value
    fields, found, flags = compose_fields(item, decided, extraction)
    sources = []
    for page in raw["abstract_pages"]:
        parts = {part: page[part] for part in ("header", "text", "keywords")}
        sources.append((page["photo"], Wording(parts).changed(changes.words.get(f"{item}/{page['photo']}", ()))))
    pages, more = compose_pages(item, sources, fields["language"], extraction)
    problems += [text for text, breaks in (*found, *flags, *more) if breaks]
    problems += [
        f"{item}/{name}: the field contract does not hold the chosen reading as it is"
        for name, value in own.items()
        if (("\n".join(fields[name]) or None) if name == "supervisors" else fields[name]) != value
    ]
    made = {"dataset": DS_V2_1, "field_contract": FIELD_CONTRACT, "item": item} | fields | pages
    if item not in changes.items and values_of(made) != values_of(raw):
        problems.append(f"{item}: composes otherwise than {DS_V2}'s reference without a change")
    return made | {"provenance": raw["provenance"] | changes.provenance.get(item, {})}, problems


def divided(chosen: str | None, now: Mapping[str, str | None]) -> dict[str, str | None] | None:
    """A chosen title in the parts that are nearest to the reference's own, cut only at a space or a mark, never inside
    a word; None when no such cut gives the title back. Without a printed subtitle it is all main title; a reading does
    not say where its parts are, so the owner's report names each title divided here."""
    parts = dict.fromkeys(TITLE_PARTS, None) | {"title_parallel": now["title_parallel"]}
    if chosen is None or now["title_subtitle"] is None:
        return parts | {"title_main": chosen}
    cuts: list[tuple[int, dict[str, str | None]]] = []
    for joint in _JOINT.finditer(chosen):
        for start in range(joint.start(), joint.end()):
            for end in range(start + 1, joint.end() + 1):
                main, separator, subtitle = chosen[:start], chosen[start:end], chosen[end:]
                if not main or not subtitle or main != main.strip() or subtitle != subtitle.strip():
                    continue
                bare = separator == " " and now["title_separator"] is None
                found = {"title_main": main, "title_separator": None if bare else separator, "title_subtitle": subtitle}
                if compose_title(main, found["title_separator"], subtitle) == chosen:
                    apart = sum(distance(now[part] or " ", text or " ") for part, text in found.items())
                    cuts.append((apart, parts | found))
    return min(cuts, key=lambda cut: cut[0])[1] if cuts else None


def problems_with(root: Path, files: Mapping[str, bytes]) -> list[str]:
    """What eval/ds-v2.1/ holds that the answers do not make, or lacks."""
    folder = root / REFERENCES[DS_V2_1]
    there = {path.relative_to(root).as_posix() for path in folder.rglob("*.json")}
    problems = [f"{name}: missing" for name in files if name not in there]
    problems += [f"{name}: no file that the answers make" for name in sorted(there - set(files))]
    return problems + [
        f"{name}: not what the answers make"
        for name, data in files.items()
        if name in there and (root / name).read_bytes() != data
    ]
