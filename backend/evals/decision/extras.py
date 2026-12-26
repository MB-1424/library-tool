"""
evals/decision/extras.py — what S-15 reports and never decides by (the S-15 spec, definition 18 and "Reported, deciding
nothing"): the subtitle left inside the main title, what a finalist gets wrong in 2 or more of its 3 runs, each page's
edits, and the abstract's readings where the two drafts differed, so that the burden can take either draft's; those
texts stay in memory. What is returned to be printed is counts, field names and page names, never a value (R-10).
"""

import json
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path

from evals.dataset import reference_path
from evals.decision.parts import Key, Side
from evals.decision.readings import Reading
from evals.ds_v2.spans import variants
from evals.references import Reference
from evals.scoring import strict_operand
from evals.words import Alternatives, Difference


def subtitles(root: Path, dataset: str, items: Sequence[str]) -> dict[str, str]:
    """The printed subtitle of each item that has one, from the references that load_dataset has checked."""
    found = {}
    for item in items:
        raw = json.loads((root / reference_path(item, dataset)).read_text(encoding="utf-8"))
        if raw["title_subtitle"]:
            found[item] = raw["title_subtitle"]
    return found


def either_way(
    stretches: Mapping[str, Sequence[Alternatives]],
    references: Mapping[str, Reference],
    before: Mapping[str, Reference],
    made: Mapping[str, Sequence[Difference]],
) -> dict[str, tuple[Reference, ...]]:
    """Per item with a page that holds stretches of words read in more ways than one, its reference in every mix of
    them, the dataset's own first. `before` is ds@v2, whose words the stretches are told by, and `made` the changes
    that make the dataset of it, none for ds@v2 itself."""
    found: dict[str, tuple[Reference, ...]] = {}
    for page_id, own in stretches.items():
        item, photo = page_id.split("/")
        (page,) = [known for known in before[item].pages if known.photo == photo]
        ways = found.get(item, (references[item],))
        found[item] = tuple(mix for way in ways for mix in variants(way, page, made.get(page_id, ()), own))
    return found


def either_readings(ways: Mapping[str, Sequence[Reference]]) -> dict[str, tuple[str, ...]]:
    """Each such item's abstract as edit_burden compares it, in every mix."""
    return {item: tuple(dict.fromkeys(strict_operand(way.abstract) for way in found)) for item, found in ways.items()}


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
