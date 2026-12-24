"""
evals/decision/readings.py — what each part's output scores (the S-15 spec, definitions 6 to 10, 12, 13 and 18), from
the scores every report is made of (evals/report.py), never on a ruler of its own: the characters to fix, the fields
right, the events that can fail a setup, the pages, and a digest of the eight values, by which three runs agree or do
not. An event that the owner judged not to be one (definition 16) is left out here, so no gate and no step ever sees it.
Numbers, names and digests only, never a value (R-10).
"""

import dataclasses
import hashlib
import json
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass

from evals.decision.parts import AGAIN, FIRST, Key, Measured, Side, block_of, side_of, state_of
from evals.item_scores import output_values
from evals.references import METADATA_FIELDS, Reference
from evals.report import score_execution
from evals.runner import Execution
from evals.scoring import ABSTRACT_BURDEN, METADATA_BURDEN, distance, score_field, strict_operand
from libtool.extraction.flags import FlagName, is_suspect
from libtool.extraction.service import AbstractOutcome, ComponentOutcome, ItemResult, PageOutcome
from libtool.extraction.settings import ExtractionSettings

TITLE_PARTS = "title_parts@v1"  # definition 18's count, reported only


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
    """A dataset as the readings need it: the references, the printed subtitles, and each abstract's readings where the
    drafts differed (evals/decision/extras.py)."""

    references: Mapping[str, Reference]
    subtitles: Mapping[str, str]
    either: Mapping[str, tuple[str, ...]]


def judged(execution: Execution, reference: Reference, cleared: Collection[Event]) -> Execution:
    """The execution without the loop flags the owner judged wrong: such a page is no failure of the model."""
    abstract = execution.result.abstract
    wrong = {event.where for event in _own(execution, cleared) if event.kind == "looped"}
    if abstract is None or not wrong:
        return execution

    def page_of(page: PageOutcome) -> PageOutcome:
        if photo_of(page, reference) not in wrong:
            return page
        flags = tuple(flag for flag in page.flags if flag.name is not FlagName.ABSTRACT_REPETITION)
        still = is_suspect(flags)
        return dataclasses.replace(
            page, outcome="suspect" if still else "ok", code=page.code if still else None, flags=flags
        )

    pages = tuple(page_of(page) for page in abstract.pages)
    outcomes = {page.outcome for page in pages}
    outcome: ComponentOutcome = "failed" if "failed" in outcomes else "suspect" if "suspect" in outcomes else "ok"
    result = ItemResult(execution.result.metadata, AbstractOutcome(outcome, pages, abstract.result))
    return dataclasses.replace(execution, result=result)


def photo_of(page: PageOutcome, reference: Reference) -> str:
    (image,) = page.call.images  # one photo a call
    found = next(known.photo for known in reference.pages if known.sha256 == image.source_sha256)
    return f"{reference.item}/{found}"


def read(execution: Execution, truth: Truth, extraction: ExtractionSettings, cleared: Collection[Event]) -> Reading:
    reference, result = truth.references[execution.item_run.item], execution.result
    score = score_execution(execution, reference, extraction=extraction)
    values = output_values(result, reference, extraction)
    failed = state_of(execution) == "failed"
    not_one = {(event.kind, event.where) for event in _own(execution, cleared)}
    fields = {field.field: (field.lenient, field.strict) for field in score.fields}
    invented = {field.field for field in score.fields if field.scored and field.invented}
    either, subtitle = score.burden or 0, False
    if result.metadata is not None:
        fields = fields or dict.fromkeys(METADATA_FIELDS, (False, False))  # nothing of a failed call is right
        printed, parts = truth.subtitles.get(reference.item), result.metadata.parts
        if printed and parts is not None and not parts["title_subtitle"]:
            subtitle = strict_operand(printed) in strict_operand(parts["title_main"])
    if result.abstract is not None:
        keywords = score_field("keywords", reference.keywords, values.get("keywords"), scored=False)
        fields["keywords"] = (keywords.lenient and not failed, keywords.strict and not failed)
        invented |= {"keywords"} if score.keywords_invented else set()
        if reference.item in truth.either:
            output = strict_operand(values.get("abstract"))
            either = keywords.edits + min(distance(text, output) for text in truth.either[reference.item])
    events = {"invented"} if any(("invented", name) not in not_one for name in invented) else set()
    events |= {"wrong_year"} if score.wrong_year and ("wrong_year", "year") not in not_one else set()
    events |= {"label"} if score.labels else set()
    pages = []
    for page, scored in zip(result.abstract.pages if result.abstract is not None else (), score.pages, strict=True):
        name = photo_of(page, reference)
        language = next(known.lang for known in reference.pages if name.endswith(f"/{known.photo}"))
        broken = tuple(kind for kind in scored.catastrophic if (kind, name) not in not_one)
        pages.append(PageRun(name, language == "arabic", scored.edits, scored.reference_chars, broken))
    names = METADATA_BURDEN if result.metadata is not None else ABSTRACT_BURDEN
    digest = hashlib.sha256(json.dumps([strict_operand(values.get(name)) for name in names]).encode("utf-8"))
    return Reading(
        score.burden or 0,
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
        block, number = block_of(run.repeat)
        if execution.last and execution.verdict == "scored" and block == (AGAIN if name in found.replaced else FIRST):
            read_of[name, run.item, number] = read(execution, truth, extraction, cleared)
    return read_of


def _own(execution: Execution, cleared: Collection[Event]) -> Sequence[Event]:
    run = execution.item_run
    return [e for e in cleared if (e.setup, e.item, e.repeat) == (run.setup.name, run.item, run.repeat)]
