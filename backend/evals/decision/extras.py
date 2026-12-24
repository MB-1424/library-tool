"""
evals/decision/extras.py — what S-15 reports and never decides by (the S-15 spec, definition 18 and "Reported, deciding
nothing"): the subtitle left inside the main title, what a finalist gets wrong in 2 or more of its 3 runs, each page's
edits, and the abstract's readings where the two drafts differed, so that the burden can take either draft's.

The spans come from the kit's own comparison and decisions (evals/ds_v2/, gitignored, on the Mac that made ds@v2); their
texts stay in memory. What is returned to be printed is counts, field names and page names, never a value (R-10).
"""

import itertools
import json
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

from evals.dataset import reference_path
from evals.decision.parts import Key, Side
from evals.decision.readings import Reading
from evals.ds_v2 import SESSIONS
from evals.ds_v2.compare import JSON, load_comparison
from evals.ds_v2.decisions import DECISIONS_NAME, State, read_decisions
from evals.ds_v2.sample import load_sample
from evals.references import Reference
from evals.scoring import strict_operand

MOST_SPANS = 10  # of one abstract, still told apart once normalized: 2 to this power readings


def subtitles(root: Path, dataset: str, items: Sequence[str]) -> dict[str, str]:
    """The printed subtitle of each item that has one, from the references that load_dataset has checked."""
    found = {}
    for item in items:
        raw = json.loads((root / reference_path(item, dataset)).read_text(encoding="utf-8"))
        if raw["title_subtitle"]:
            found[item] = raw["title_subtitle"]
    return found


def either_readings(
    local: Path, references: Mapping[str, Reference]
) -> tuple[dict[str, tuple[str, ...]], dict[str, int]]:
    """Per item whose abstract holds spans on which the drafts differed, that abstract as edit_burden compares it in
    every mix of the two drafts' readings, the decided one among them; and how many spans of each page are still told
    apart once normalized. A page that no longer reads as the dataset has it keeps its decided reading alone."""
    comparison, sha256 = load_comparison(local)
    decisions, _ = read_decisions(local / DECISIONS_NAME)
    state = State(comparison, sha256, decisions, load_sample(local).pages)
    mixes: dict[str, tuple[str, ...]] = {}
    counts: dict[str, int] = {}
    for page in comparison["pages"]:
        item, photo = page["id"].split("/")
        spans = [state.units[segment["span"]] for segment in page["segments"] if "span" in segment]
        reference = references.get(item)
        if not spans or reference is None or reference.abstract is None:
            continue
        if next(known.lang for known in reference.pages if known.photo == photo) not in (reference.language, None):
            continue  # the other language's page: no setup reads it
        whole, decided = strict_operand(reference.abstract), strict_operand(_text(state, page, {}))
        apart = []
        for unit in spans:
            values = [option["value"] for option in unit["options"] if option["id"] in SESSIONS]
            if len({strict_operand(_text(state, page, {unit["id"]: value})) for value in values}) > 1:
                apart.append((unit["id"], values))
        if decided not in whole or len(apart) > MOST_SPANS:
            continue
        counts[page["id"]] = len(apart)
        if apart:
            ids = [name for name, _ in apart]
            texts = [
                _text(state, page, dict(zip(ids, mix, strict=True)))
                for mix in itertools.product(*(v for _, v in apart))
            ]
            mixes[item] = tuple(dict.fromkeys([whole, *(whole.replace(decided, strict_operand(t)) for t in texts)]))
    return mixes, counts


def title_parts(side: Side, read: Mapping[Key, Reading], printed: Iterable[str]) -> tuple[int, int]:
    """title_parts@v1: of the item-runs on the items with a subtitle, those that leave it inside `title_main`."""
    items = set(printed)
    runs = [reading for (name, item, _), reading in read.items() if name == side.name and item in items]
    return sum(reading.subtitle_in_main for reading in runs), len(runs)


def wrong_twice(side: Side, read: Mapping[Key, Reading]) -> list[tuple[str, str, int, int]]:
    """Each item and field wrong in 2 or more of the setup's runs: how often strictly, and leniently."""
    runs: dict[tuple[str, str], list[tuple[bool, bool]]] = {}
    for (name, item, _), reading in sorted(read.items()):
        if name == side.name:
            for field, right in reading.fields.items():
                runs.setdefault((item, field), []).append(right)
    counts = [
        (item, field, sum(not strict for _, strict in found), sum(not lenient for lenient, _ in found))
        for (item, field), found in runs.items()
    ]
    return [count for count in counts if count[2] >= 2]


def page_edits(side: Side, read: Mapping[Key, Reading]) -> dict[str, list[int]]:
    """Each page's edits, run by run."""
    edits: dict[str, list[int]] = {}
    for (name, _, _), reading in sorted(read.items()):
        for page in reading.pages if name == side.name else ():
            edits.setdefault(page.page, []).append(page.edits)
    return edits


def _text(state: State, page: JSON, instead: Mapping[str, str]) -> str:
    """The page's text as the kit joins it (`State.page_parts`), with these spans read otherwise."""
    words = [
        segment["equal"]
        if "equal" in segment
        else instead.get(segment["span"], state.value(state.units[segment["span"]])[1])
        for segment in page["segments"]
    ]
    return " ".join(word for word in words if word)
