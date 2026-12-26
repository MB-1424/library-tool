"""
evals/sitting/search.py — everything that the owner's sitting asks, found in a step's stored runs (the S-15 spec,
definition 16): the places and the events of the runs that feed the measures and the looped pages of a second
measurement, as cards numbered in reading order, item by item, the fields before the pages. The same runs always give
the same cards, so the scoring finds them again and refuses any others (settle.py). Pure: nothing printed or written.
"""

import dataclasses
from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass

from evals.dataset import Dataset
from evals.decision.parts import SECOND, block_of, feeds
from evals.decision.readings import Event, events_of
from evals.references import Reference
from evals.report import score_execution
from evals.runner import Execution
from evals.sitting import SittingError
from evals.sitting.cards import Case
from evals.sitting.events import event_cases
from evals.sitting.places import contested, field_cases, forced, page_cases
from evals.words import Alternatives
from libtool.extraction.settings import ExtractionSettings


@dataclass(frozen=True)
class Found:
    """The cards with what they mean, and how many places are not shown because their readings look alike: those stay
    charged (the owner, decision 4 of [DOC r57])."""

    cases: tuple[Case, ...]
    alike: int


def search(
    executions: Sequence[Execution],
    replaced: Collection[str],
    dataset: Dataset,
    spans: Mapping[str, Mapping[str, Alternatives]],
    again: Sequence[str],
    seed: int,
    extraction: ExtractionSettings,
) -> Found:
    """`dataset` is ds@v2, `spans` its drafts' (evals/ds_v2/spans.py) and `again` the ids of those shown whatever is
    read; `replaced` names the setups whose first runs were run again whole."""
    missing = [unit for unit in again if not any(unit in found for found in spans.values())]
    if missing:
        raise SittingError(f"spans to show again that ds@v2's pages do not hold: {', '.join(missing)}")
    cases: list[Case] = []
    alike = 0
    for item, reference in dataset.references.items():
        own = [run for run in executions if run.item_run.item == item]
        feeding = [run for run in own if feeds(run, run.item_run.setup.name in replaced)]
        held = held_events(feeding, reference, extraction)
        photos = dataset.photos[item]
        metadata = [run for run in feeding if run.item_run.setup.component == "metadata"]
        named = tuple(f"{item}/{path.name}" for path in (photos.title_page, photos.cover) if path is not None)
        found = field_cases(reference, metadata, held, named, seed)
        abstract = [run for run in feeding if run.item_run.setup.component == "abstract"]
        read = {path.name for path in photos.abstract_pages}
        for page in (page for page in reference.pages if page.photo in read):
            shown_again = forced(spans, f"{item}/{page.photo}", again)
            more, same = page_cases(reference, page, abstract, held, shown_again, seed)
            found, alike = found + more, alike + same
        second = [run for run in own if run.last and run.verdict == "scored" and _second(run)]
        held += [found for found in held_events(second, reference, extraction) if found[1].kind == "looped"]
        cases += [*found, *event_cases(reference, held, contested(found), extraction)]
    numbered = [
        dataclasses.replace(case, card=dataclasses.replace(case.card, code=f"{number:02d}"))
        for number, case in enumerate(cases, start=1)
    ]
    return Found(tuple(numbered), alike)


def held_events(
    runs: Sequence[Execution], reference: Reference, extraction: ExtractionSettings
) -> list[tuple[Execution, Event]]:
    """All that could fail a setup alone, each with its run."""
    return [
        (run, event)
        for run in runs
        for event in events_of(run, score_execution(run, reference, extraction=extraction), reference)
    ]


def _second(run: Execution) -> bool:
    return block_of(run.item_run.repeat)[0] == SECOND
