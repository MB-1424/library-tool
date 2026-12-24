"""
evals/decision/readings.py — what each part's output scores (the S-15 spec, definitions 6 to 10, 12, 13 and 18), from
the scores every report is made of (evals/report.py), never on a ruler of its own: the characters to fix, the fields
right, the events that can fail a setup, the pages, and a digest of the eight values, by which three runs agree or do
not. What the owner's sitting settled (definition 16) is read here: an event judged not to be one is left out, so no
gate and no step ever sees it, and where either reading is accepted each output is scored on the one nearest to it.
Numbers, names and digests only, never a value (R-10).
"""

import dataclasses
import hashlib
import json
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, field

from evals.decision.parts import Key, Measured, Side, block_of, feeds, side_of, state_of
from evals.item_scores import output_values
from evals.references import METADATA_FIELDS, Reference
from evals.report import ExecutionScore, score_execution
from evals.runner import Execution
from evals.scoring import ABSTRACT_BURDEN, METADATA_BURDEN, distance, score_field, strict_operand
from evals.words import Alternatives, Difference
from libtool.extraction.flags import FlagName, is_suspect
from libtool.extraction.service import AbstractOutcome, ComponentOutcome, ItemResult, PageOutcome
from libtool.extraction.settings import ExtractionSettings

TITLE_PARTS = "title_parts@v1"  # definition 18's count, reported only
PAGE_EVENTS = ("looped", "translated", "summarised")  # one such page fails G-A alone (definition 10)


@dataclass(frozen=True)
class Event:
    """Something in one run that could fail a setup alone: a wrong year, an invented value, or a page looped, translated
    or summarised; `where` is the field, or the page as item/photo."""

    setup: str
    item: str
    repeat: int
    kind: str
    where: str


@dataclass(frozen=True)
class Sitting:
    """What the owner's blind sitting settled (definition 16; evals/sitting/): the dataset its answers make, ds@v2 when
    they change no value; the events judged not to be one; by page of ds@v2 the words read otherwise there, and the
    stretches, item01's alone, where every reading shown is accepted; what it rests on, by SHA-256; and what the report
    says of it, ids and counts."""

    dataset: str
    cleared: frozenset[Event] = frozenset()
    made: Mapping[str, Sequence[Difference]] = field(default_factory=dict)
    accepted: Mapping[str, Sequence[Alternatives]] = field(default_factory=dict)
    made_from: Mapping[str, str] = field(default_factory=dict)
    lines: tuple[str, ...] = ()

    @property
    def label(self) -> str:
        """The dataset as the report heads its results, with the number of stretches where either reading counts."""
        places = sum(map(len, self.accepted.values()))
        return self.dataset + (f", either reading accepted at {places} place{'s' * (places > 1)}" if places else "")


@dataclass(frozen=True)
class PageRun:
    page: str
    arabic: bool
    edits: int
    characters: int
    broken: tuple[str, ...]


@dataclass(frozen=True)
class Reading:
    """One part's output against the reference; `either` is its burden where a span on which the two drafts differed may
    read as either of them has it; `values` is None for a failure, which agrees with nothing."""

    burden: int
    either: int
    values: str | None
    fields: Mapping[str, tuple[bool, bool]]  # lenient, strict
    events: frozenset[str]
    pages: tuple[PageRun, ...]
    subtitle_in_main: bool


@dataclass(frozen=True)
class Truth:
    """A dataset as the readings need it: the references, the printed subtitles, each abstract's readings where the
    drafts differed, and the references of an item where the sitting accepts more than one, the dataset's own first
    (evals/decision/extras.py)."""

    references: Mapping[str, Reference]
    subtitles: Mapping[str, str]
    either: Mapping[str, tuple[str, ...]]
    accepted: Mapping[str, tuple[Reference, ...]] = field(default_factory=dict)


def judged(execution: Execution, reference: Reference, cleared: Collection[Event]) -> Execution:
    """The execution without the loop flags the owner judged wrong: such a page is no failure of the model."""
    abstract = execution.result.abstract
    if abstract is None:
        return execution

    def page_of(page: PageOutcome) -> PageOutcome:
        if _event(execution, "looped", photo_of(page, reference)) not in cleared:
            return page
        flags = tuple(flag for flag in page.flags if flag.name is not FlagName.ABSTRACT_REPETITION)
        still = is_suspect(flags)
        return dataclasses.replace(
            page, outcome="suspect" if still else "ok", code=page.code if still else None, flags=flags
        )

    pages = tuple(page_of(page) for page in abstract.pages)
    if pages == abstract.pages:
        return execution
    outcomes = {page.outcome for page in pages}
    outcome: ComponentOutcome = "failed" if "failed" in outcomes else "suspect" if "suspect" in outcomes else "ok"
    result = ItemResult(execution.result.metadata, AbstractOutcome(outcome, pages, abstract.result))
    return dataclasses.replace(execution, result=result)


def photo_of(page: PageOutcome, reference: Reference) -> str:
    (image,) = page.call.images  # one photo a call
    found = next(known.photo for known in reference.pages if known.sha256 == image.source_sha256)
    return f"{reference.item}/{found}"


def events_of(execution: Execution, score: ExecutionScore, reference: Reference) -> list[Event]:
    """All that could fail its setup alone in a run scored on `reference`, before the owner judged any of it."""
    found = [_event(execution, "invented", one.field) for one in score.fields if one.scored and one.invented]
    found += [_event(execution, "invented", "keywords")] if score.keywords_invented else []
    found += [_event(execution, "wrong_year", "year")] if score.wrong_year else []
    abstract = execution.result.abstract
    for page, scored in zip(abstract.pages if abstract is not None else (), score.pages, strict=True):
        kinds = [kind for kind in scored.catastrophic if kind in PAGE_EVENTS]
        found += [_event(execution, kind, photo_of(page, reference)) for kind in kinds]
    return found


def nearest(execution: Execution, truth: Truth, extraction: ExtractionSettings) -> Reference:
    """The item's reference; where the sitting accepts more than one reading, the one with the fewest characters to
    fix in this output, the dataset's own if it is one of those."""
    own = truth.references[execution.item_run.item]
    if own.item not in truth.accepted or execution.result.abstract is None:
        return own
    output = strict_operand(output_values(execution.result, own, extraction).get("abstract"))
    return min(truth.accepted[own.item], key=lambda way: distance(strict_operand(way.abstract), output))


def read(execution: Execution, truth: Truth, extraction: ExtractionSettings, cleared: Collection[Event]) -> Reading:
    reference, result = nearest(execution, truth, extraction), execution.result
    score = score_execution(execution, reference, extraction=extraction)
    values = output_values(result, reference, extraction)
    failed = state_of(execution) == "failed"
    standing = {(one.kind, one.where) for one in events_of(execution, score, reference) if one not in cleared}
    fields = {field.field: (field.lenient, field.strict) for field in score.fields}
    burden, subtitle = score.burden or 0, False
    either = burden
    if result.metadata is not None:
        fields = fields or dict.fromkeys(METADATA_FIELDS, (False, False))  # nothing of a failed call is right
        printed, parts = truth.subtitles.get(reference.item), result.metadata.parts
        if printed and parts is not None and not parts["title_subtitle"]:
            subtitle = strict_operand(printed) in strict_operand(parts["title_main"])
    if result.abstract is not None:
        keywords = score_field("keywords", reference.keywords, values.get("keywords"), scored=False)
        fields["keywords"] = (keywords.lenient and not failed, keywords.strict and not failed)
        output = strict_operand(values.get("abstract"))
        ways = [keywords.edits + distance(text, output) for text in truth.either.get(reference.item, ())]
        either = min([burden, *ways])
    events = {kind for kind, _ in standing if kind not in PAGE_EVENTS} | ({"label"} if score.labels else set())
    pages = []
    for page, scored in zip(result.abstract.pages if result.abstract is not None else (), score.pages, strict=True):
        name = photo_of(page, reference)
        language = next(known.lang for known in reference.pages if name.endswith(f"/{known.photo}"))
        broken = tuple(kind for kind in scored.catastrophic if kind not in PAGE_EVENTS or (kind, name) in standing)
        pages.append(PageRun(name, language == "arabic", scored.edits, scored.reference_chars, broken))
    names = METADATA_BURDEN if result.metadata is not None else ABSTRACT_BURDEN
    digest = hashlib.sha256(json.dumps([strict_operand(values.get(name)) for name in names]).encode("utf-8"))
    return Reading(
        burden,
        either,
        None if failed else digest.hexdigest(),
        fields,
        frozenset(events),
        tuple(pages),
        subtitle,
    )


def readings(
    executions: Iterable[Execution],
    found: Measured,
    truth: Truth,
    extraction: ExtractionSettings,
    cleared: Collection[Event] = frozenset(),
    sides: Mapping[str, Side] | None = None,
) -> dict[Key, Reading]:
    """Of the runs that feed every measure but the second measurement's two gates (definition 4): each setup's first
    three, or those that replaced them; a lost item-run has none."""
    read_of: dict[Key, Reading] = {}
    for execution in executions:
        run = execution.item_run
        name = (side_of(run.setup) if sides is None else sides[run.setup.name]).name
        if feeds(execution, name in found.replaced):
            read_of[name, run.item, block_of(run.repeat)[1]] = read(execution, truth, extraction, cleared)
    return read_of


def _event(execution: Execution, kind: str, where: str) -> Event:
    run = execution.item_run
    return Event(run.setup.name, run.item, run.repeat, kind, where)
