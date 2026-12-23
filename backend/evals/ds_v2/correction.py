"""
evals/ds_v2/correction.py — what the owner's later decisions change in ds@v2 (CLAUDE_V3 §3.1; the S-14 spec's AC-8):
`write --version ds@v2.1` writes a corrected dataset only when this finds a value that differs, and its manifest then
names ds@v2's by SHA-256 with the units decided otherwise and the items that change.

ds@v2 was written from the first lines of decisions.jsonl, whose number and SHA-256 its manifest keeps, and the file
only grows, so those same lines say what each unit held then. Refused, by file, item or unit and never by value (R-10):
lines that are no longer those, and an item whose reference composes otherwise than ds@v2's although none of its units
changed, since that is another rule at work, not a correction. It reads and never writes.
"""

import hashlib
import json
from collections.abc import Mapping, Sequence
from itertools import islice
from pathlib import Path
from typing import Any

from evals.dataset import MANIFESTS, DatasetError, load_dataset, reference_path, sha256_of
from evals.ds_v2.compare import JSON
from evals.ds_v2.decisions import DECISIONS_NAME, PAGE_PARTS, Decision, State
from evals.references import DS_V2


def corrects(
    local: Path, dataset: Path, state: State, decisions: Sequence[Decision], references: Mapping[str, JSON]
) -> tuple[JSON, list[str]]:
    """The new manifest's `corrects` entry, its `items` empty while ds@v2 stands as it is, and the problems.
    `references` are ds@v2.1's as composed now, `state` and `decisions` what they were composed from."""
    try:
        load_dataset(dataset, DS_V2, tuple(references))  # ds@v2 whole, every file against its manifest
    except DatasetError as error:
        return {}, list(error.problems)
    path = dataset / MANIFESTS[DS_V2]
    manifest = json.loads(path.read_text(encoding="utf-8"))
    count = manifest["decisions"]["lines"]
    with (local / DECISIONS_NAME).open("rb") as handle:
        first = hashlib.sha256(b"".join(islice(handle, count))).hexdigest()
    if first != manifest["made_from"]["decisions_sha256"]:
        return {}, [f"{DECISIONS_NAME}: its first {count} lines are not those {DS_V2} was written from"]
    before = State(state.comparison, state.sha256, decisions[:count], state.sample)
    units = [unit["id"] for unit in state.comparison["units"] if _held(before, unit) != _held(state, unit)]
    items = [
        item
        for item, reference in sorted(references.items())
        if _values(reference) != _values(json.loads((dataset / reference_path(item)).read_text(encoding="utf-8")))
    ]
    changed = {state.units[unit]["item"] for unit in units}
    problems = [
        f"{item}: composes otherwise than {DS_V2}'s reference with no unit decided otherwise"
        for item in items
        if item not in changed
    ]
    return {"dataset": DS_V2, "manifest_sha256": sha256_of(path), "units": units, "items": items}, problems


def _held(state: State, unit: JSON) -> Any:
    """What the unit gave the reference: a decided or agreed value, or a page's own text when it was corrected whole."""
    if unit["kind"] != "page":
        return state.value(unit)[1]
    decision = state.current.get(unit["id"])
    if decision is None or decision.choice != "corrected":
        return None
    return {part: decision.value[part] for part in PAGE_PARTS}


def _values(reference: Mapping[str, Any]) -> JSON:
    """A reference without what is always new: its dataset's name and where its values came from."""
    return {key: value for key, value in reference.items() if key not in ("dataset", "provenance")}
