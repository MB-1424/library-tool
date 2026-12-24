"""
evals/runner.py — S-04's runner (CLAUDE_V3 §3.4 and §3.5; the S-04 spec as Q1 to Q14 of CLAUDE_V3_HISTORY_2026Q4.md
[DOC r33] fixed it), which S-37's full plan reuses (the S-37 spec; Q1 to Q10 of [DOC r37]): a pre-registered plan as
item-runs in a seeded random order, with its expected cost and ceiling, run through the S-11 extraction service and the
S-10 adapter alone (R-22, R-24) under §3.4's accounting and its run cap ($10 for the smoke, $40 for the full run). The
full plan is every setup of both grids on all 15 items, 3 runs, the repeats interleaved in the one order.

A setup is a model with its effort and thinking for one component (D-31, amended by Q4 (a)), and in S-14's A/B with
the prompt version it sends: a metadata item-run sends the title page with the cover, or the title page alone (the
metadata comparison, Q6 (a)); an abstract item-run sends the item's template-language pages (Q7 (a)) with ds@v1's
language passed in, as a reviewer's choice would. A billing, quota or configuration 4xx aborts the run; an
infrastructure outcome repeats the item-run once (§3.4), and two item-runs in a row lost to one stop the run, since what
fails them would lose every item-run after them. No item-run starts whose worst case (every allowed attempt at its cap)
could take what the run can have cost (evals/costs.py) past the cap. A run that stopped is continued from its finished
item-runs (evals/stored.py), which are never called again.

Nothing here prints, logs or writes a value: `execution_facts` and `photo_facts` hold numbers, codes, flag names and
ids by prefix and length; the values stay in each ItemResult, which evals/run.py writes to raw/ alone (R-10).
"""

import asyncio
import hashlib
import json
import random
import time
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from evals.costs import FULL_RUN_CAP_MICRO_USD, RUN_CAP_MICRO_USD, Costs, call_costs, charged, total
from evals.dataset import load_dataset
from evals.references import DS_V1, Reference
from libtool.extraction.prompts import Prompt, PromptName, load_prompt
from libtool.extraction.service import CallRecord, Component, ExtractionService, ItemImages, ItemResult
from libtool.extraction.settings import ComponentSettings, ExtractionSettings
from libtool.images.normalize import ImageRole, NormalizedImage, normalize_image_async
from libtool.provider.adapter import Adapter
from libtool.provider.types import Code, Effort, Thinking
from libtool.settings import ImageSettings, PriceTable, Settings

SONNET, OPUS = "claude-sonnet-5-5", "claude-opus-5-5"
MAX_TOKENS = 16_000  # both call types during evaluation (decision 20 of [DOC r4]; §4.5)
RUNS = 3  # S-37's full run (§3.4; the S-37 spec's Plan)
SMOKE_ITEMS = ("item04", "item06", "item11", "item15")  # Q2 (a) and Q3 (a): item15 is the book
ALL_ITEMS = tuple(f"item{number:02d}" for number in range(1, 16))  # the dev set, ds@v1 (§3.1)
WITH_COVER, TITLE_PAGE_ALONE, PAGES = "title page and cover", "title page alone", "abstract pages"
PROMPT_FILES: Mapping[Component, PromptName] = {"metadata": "metadata", "abstract": "abstract_page"}
# §3.4's accounting by the call's last code: these abort the run; these are infrastructure, the item-run repeated once;
# a 429 is infrastructure with a retry-after and aborts without one; every other code is the model's.
ABORT = frozenset(
    {Code.PROVIDER_QUOTA_EXHAUSTED, Code.PROVIDER_AUTH, Code.PROVIDER_MODEL_UNAVAILABLE, Code.PROVIDER_REQUEST_REJECTED}
)
INFRASTRUCTURE = frozenset(
    {Code.PROVIDER_TIMEOUT, Code.PROVIDER_UNREACHABLE, Code.PROVIDER_OVERLOADED, Code.PROVIDER_SERVER_ERROR}
)


@dataclass(frozen=True)
class Setup:
    """One component's model, effort and thinking mode (D-31), and the prompt version it sends when its plan names one
    (an arm of S-14's A/B); otherwise the current one."""

    component: Component
    model: str
    effort: Effort
    thinking: Thinking = "adaptive"
    version: str | None = None

    @property
    def name(self) -> str:
        arm = " between_tools" if self.thinking == "between_tools" else ""
        version = f" {self.version}" if self.version else ""
        return f"{self.component} {self.model.split('-')[1]} {self.effort}{arm}{version}"

    @property
    def prompt(self) -> Prompt:
        return load_prompt(PROMPT_FILES[self.component], self.version)


_METADATA_GRID: tuple[tuple[str, Effort], ...] = (
    (SONNET, "low"),
    (SONNET, "medium"),
    (SONNET, "high"),
    (OPUS, "low"),
    (OPUS, "medium"),
)
METADATA_SETUPS = tuple(Setup("metadata", model, effort) for model, effort in _METADATA_GRID)
_EFFORTS: tuple[Effort, ...] = ("low", "medium", "high")
ABSTRACT_SETUPS = tuple(Setup("abstract", model, effort) for model in (SONNET, OPUS) for effort in _EFFORTS)
ARM = Setup("abstract", SONNET, "medium", "between_tools")  # outside the grids (decision 11; Q5 (a))


@dataclass(frozen=True)
class ItemRun:
    """One item, one setup, one variant (the metadata comparison or the pages), and which of the runs it is."""

    item: str
    setup: Setup
    variant: str
    repeat: int = 1


@dataclass(frozen=True)
class PreparedItem:
    """One item's reference and photos, normalized once (S-09) so every setup reads the same bytes."""

    reference: Reference
    title_page: NormalizedImage | None
    cover: NormalizedImage | None
    pages: tuple[NormalizedImage, ...]

    def images(self, variant: str) -> ItemImages:
        if variant == WITH_COVER:
            return ItemImages(self.title_page, self.cover, {})
        if variant == TITLE_PAGE_ALONE:
            return ItemImages(self.title_page, None, {})
        return ItemImages(self.title_page, self.cover, dict(enumerate(self.pages)))

    def calls(self, variant: str) -> int:
        return len(self.pages) if variant == PAGES else 1

    def all_images(self) -> list[NormalizedImage]:
        return [image for image in (self.title_page, self.cover, *self.pages) if image is not None]

    def sent(self, variant: str) -> list[NormalizedImage]:
        """The images an item-run of the variant sends."""
        if variant == PAGES:
            return list(self.pages)
        images = [self.title_page, self.cover if variant == WITH_COVER else None]
        return [image for image in images if image is not None]


async def prepare(
    dataset: Path, items: Sequence[str], settings: ImageSettings, name: str = DS_V1
) -> dict[str, PreparedItem]:
    """Each item's reference and its photos by role, from the dataset of that name (evals/dataset.py: a ds@v2 that is
    not whole raises DatasetError), normalized with the committed [images] settings (crop on, D-33)."""

    async def normalized(path: Path, role: ImageRole) -> NormalizedImage:
        return await normalize_image_async(await asyncio.to_thread(path.read_bytes), role, settings)

    loaded = await asyncio.to_thread(load_dataset, dataset, name, items)
    prepared = {}
    for item in items:
        photos = loaded.photos[item]
        title = await normalized(photos.title_page, ImageRole.TITLE_PAGE) if photos.title_page else None
        cover = await normalized(photos.cover, ImageRole.COVER) if photos.cover else None
        pages = tuple([await normalized(page, ImageRole.ABSTRACT_PAGE) for page in photos.abstract_pages])
        prepared[item] = PreparedItem(loaded.references[item], title, cover, pages)
    return prepared


def smoke_plan(prepared: Mapping[str, PreparedItem]) -> list[ItemRun]:
    """Every metadata setup on both variants for every item; every abstract setup and the arm where pages exist."""
    plan = []
    for item, ready in prepared.items():
        for setup in METADATA_SETUPS:
            plan += [ItemRun(item, setup, WITH_COVER), ItemRun(item, setup, TITLE_PAGE_ALONE)]
        if ready.pages:
            plan += [ItemRun(item, setup, PAGES) for setup in (*ABSTRACT_SETUPS, ARM)]
    return plan


def full_plan(prepared: Mapping[str, PreparedItem], runs: int = RUNS) -> list[ItemRun]:
    """S-37's plan (the S-37 spec's Plan): each run, every metadata setup on both variants for every item and every
    abstract setup where pages exist, without the arm (AC-9 decision (b) of [DOC r36]). The metadata comparison needs
    both photos of every item; one missing is a false premise, so the plan refuses it."""
    missing = [item for item, ready in prepared.items() if ready.title_page is None or ready.cover is None]
    if missing:
        raise ValueError(f"the full plan needs a title page and a cover on every item: {', '.join(missing)}")
    plan = []
    for repeat in range(1, runs + 1):
        for item, ready in prepared.items():
            for setup in METADATA_SETUPS:
                plan += [ItemRun(item, setup, WITH_COVER, repeat), ItemRun(item, setup, TITLE_PAGE_ALONE, repeat)]
            if ready.pages:
                plan += [ItemRun(item, setup, PAGES, repeat) for setup in ABSTRACT_SETUPS]
    return plan


@dataclass(frozen=True)
class PlanKind:
    """A pre-registered plan: the step it serves, its items, runs, run cap and how it is built from prepared items; its
    setups as the dry run prints them, the arguments that name it to evals/run.py, and its dataset. A `blind` one stores
    its outputs sealed and is not scored (evals/blind.py), a `hidden` one does not say which setups it runs."""

    name: str
    step: str
    items: tuple[str, ...]
    runs: int
    cap_micro_usd: int
    build: Callable[[Mapping[str, PreparedItem]], list[ItemRun]]
    setups: str
    arguments: str = ""
    dataset: str = DS_V1
    blind: bool = False
    hidden: bool = False


_GRIDS = (
    f"metadata {len(METADATA_SETUPS)}, each on the title page and cover and on the title page alone; "
    f"abstract {len(ABSTRACT_SETUPS)}"
)
SMOKE = PlanKind("smoke", "S-04", SMOKE_ITEMS, 1, RUN_CAP_MICRO_USD, smoke_plan, f"{_GRIDS} and the arm ({ARM.name})")
FULL = PlanKind("full", "S-37", ALL_ITEMS, RUNS, FULL_RUN_CAP_MICRO_USD, full_plan, f"{_GRIDS}, no arm", " --plan full")


def ordered(plan: Sequence[ItemRun], seed: int) -> list[ItemRun]:
    """The item-runs interleaved in a random order the seed repeats (§3.4), the repeats among them."""
    shuffled = list(plan)
    random.Random(seed).shuffle(shuffled)  # noqa: S311 - a recorded seed for the order (§3.4), nothing secret
    return shuffled


def item_run_calls(run: ItemRun, prepared: Mapping[str, PreparedItem], prices: PriceTable) -> list[Costs]:
    """Each call's costs, in the order `calls_of` gives the calls of its result."""
    ready, setup, prompt = prepared[run.item], run.setup, run.setup.prompt
    calls = [[page] for page in ready.pages] if run.variant == PAGES else [ready.sent(run.variant)]
    tokens = [sum(image.visual_tokens for image in images) for images in calls]
    return [call_costs(prices, setup.component, setup.model, prompt, count, MAX_TOKENS) for count in tokens]


def item_run_costs(run: ItemRun, prepared: Mapping[str, PreparedItem], prices: PriceTable) -> Costs:
    return total(item_run_calls(run, prepared, prices))


def plan_costs(order: Sequence[ItemRun], prepared: Mapping[str, PreparedItem], prices: PriceTable) -> Costs:
    return total([item_run_costs(run, prepared, prices) for run in order])


def plan_id(order: Sequence[ItemRun], seed: int, prepared: Mapping[str, PreparedItem], prices: PriceTable) -> str:
    """A short digest of what a confirmed run would do: the seed, the order, the references and the image bytes. A
    plan of one run keeps S-04's form, so the smoke's id stays as it was; one of several names each item-run's run; one
    whose setups name a prompt version holds each setup's model and prompt too, by version and SHA-256."""
    several = any(run.repeat != 1 for run in order)
    canonical: dict[str, object] = {
        "seed": seed,
        "max_tokens": MAX_TOKENS,
        "prices": prices.verified.isoformat(),
        "order": [[run.item, run.setup.name, run.variant, *([run.repeat] if several else [])] for run in order],
        "references": {item: ready.reference.sha256 for item, ready in prepared.items()},
        "images": {item: [_sha256(i.image.jpeg) for i in ready.all_images()] for item, ready in prepared.items()},
    }
    if any(run.setup.version for run in order):
        setups = {run.setup.name: run.setup for run in order}
        canonical["arms"] = {name: [s.model, s.prompt.version, s.prompt.sha256] for name, s in setups.items()}
    return hashlib.sha256(json.dumps(canonical, sort_keys=True).encode("utf-8")).hexdigest()[:12]


def extraction_for(base: ExtractionSettings, setup: Setup) -> ExtractionSettings:
    """The committed [extraction] settings with the setup's component on its model, effort, thinking and cap."""
    component = ComponentSettings(
        model=setup.model, effort=setup.effort, thinking=setup.thinking, max_tokens=MAX_TOKENS
    )
    return base.model_copy(update={setup.component: component})


@dataclass(frozen=True)
class Execution:
    """One execution of an item-run: its result, §3.4's verdict (scored, infrastructure or abort), whether it was the
    repeat after an infrastructure outcome, its wall clock, the most it can have cost, and the run that made its calls
    when a later run carries it on."""

    item_run: ItemRun
    result: ItemResult
    verdict: str
    repeated: bool
    seconds: float
    charged_micro_usd: int = 0
    carried_from: str | None = None

    @property
    def last(self) -> bool:
        """Whether its item-run is finished: scored, or lost to infrastructure after its one repeat."""
        return self.verdict == "scored" or (self.verdict == "infrastructure" and self.repeated)


@dataclass
class RunOutcome:
    """The executions, those carried from an earlier run first; the two sums are this run's own."""

    executions: list[Execution] = field(default_factory=list)
    stopped: str | None = None  # "cap", "abort <code>" or "infrastructure"
    spent_micro_usd: int = 0  # as the API reported it
    charged_micro_usd: int = 0  # the most it can be: what the cap counts


def calls_of(result: ItemResult) -> list[CallRecord]:
    calls = [result.metadata.call] if result.metadata is not None else []
    return calls + ([page.call for page in result.abstract.pages] if result.abstract is not None else [])


def verdict(result: ItemResult) -> tuple[str, Code | None]:
    """§3.4's accounting of an execution: abort before infrastructure before scored, with the code that decided."""
    classes = [_call_class(call) for call in calls_of(result)]
    for kind in ("abort", "infrastructure"):
        codes = [code for cls, code in classes if cls == kind]
        if codes:
            return kind, codes[0]
    return "scored", None


async def execute(
    order: Sequence[ItemRun],
    prepared: Mapping[str, PreparedItem],
    adapter: Adapter,
    settings: Settings,
    *,
    cap_micro_usd: int,
    emit: Callable[[str], None],
    record: Callable[[Execution], None] | None = None,
    done: Sequence[Execution] = (),
) -> RunOutcome:
    """The item-runs in order, one at a time (the service runs an item-run's calls together); `record` keeps each
    execution as it ends (evals/run.py's raw file), and `emit` prints a line without a value. `done` holds the first
    executions of this order, made by an earlier run: their item-runs are not called again, and one that still waits for
    its repeat gets that alone."""
    outcome = RunOutcome(list(done))
    services: dict[Setup, ExtractionService] = {}
    several = any(run.repeat != 1 for run in order)
    finished, lost_in_a_row = sum(execution.last for execution in done), 0
    waiting = bool(done) and not done[-1].last
    for number, run in enumerate(order[finished:], finished + 1):
        ready = prepared[run.item]
        ceilings = [cost.ceiling for cost in item_run_calls(run, prepared, settings.provider.prices)]
        if run.setup not in services:
            prompt = {f"{run.setup.component}_prompt": run.setup.prompt}  # the service's own keyword for it
            services[run.setup] = ExtractionService(adapter, extraction_for(settings.extraction, run.setup), **prompt)
        for repeated in (True,) if waiting else (False, True):
            waiting = False
            if outcome.charged_micro_usd + 2 * sum(ceilings) > cap_micro_usd:
                outcome.stopped = "cap"
                return outcome
            started = time.monotonic()
            language = ready.reference.template if run.setup.component == "abstract" else None
            result = await services[run.setup].extract(
                ready.images(run.variant), components=(run.setup.component,), language=language
            )
            seconds = time.monotonic() - started
            most = charged(calls_of(result), ceilings)
            outcome.spent_micro_usd += result.cost_micro_usd
            outcome.charged_micro_usd += most
            kind, code = verdict(result)
            execution = Execution(run, result, kind, repeated, seconds, most)
            outcome.executions.append(execution)
            if record is not None:
                record(execution)
            again = " (repeat)" if repeated else ""
            which = f" run {run.repeat}" if several else ""
            emit(
                f"{number}/{len(order)} {run.item} {run.setup.name} ({run.variant}){which}{again}: {kind}"
                f"{f' {code}' if code else ''}, {_component_outcome(result)}, {seconds:.1f} s, "
                f"${result.cost_micro_usd / 1e6:.4f}, spent {spent_line(outcome)}"
            )
            if kind == "abort":
                outcome.stopped = f"abort {code}"
                return outcome
            if kind != "infrastructure":
                break
        lost_in_a_row = lost_in_a_row + 1 if kind == "infrastructure" else 0
        if lost_in_a_row == 2 and number < len(order):
            outcome.stopped = "infrastructure"
            return outcome
    return outcome


def spent_line(outcome: RunOutcome) -> str:
    """The run's own spend as printed, with the most it can be where an attempt reported no cost."""
    most = f" (at most ${outcome.charged_micro_usd / 1e6:.4f})"
    return f"${outcome.spent_micro_usd / 1e6:.4f}{most if outcome.charged_micro_usd > outcome.spent_micro_usd else ''}"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _call_class(call: CallRecord) -> tuple[str, Code | None]:
    if not call.attempts:
        return "model", None
    last = call.attempts[-1].classification
    if last.code is Code.PROVIDER_RATE_LIMITED:
        return ("infrastructure" if last.retry_after_s is not None else "abort"), last.code
    if last.code in ABORT:
        return "abort", last.code
    if last.code in INFRASTRUCTURE:
        return "infrastructure", last.code
    return "model", last.code


def _component_outcome(result: ItemResult) -> str:
    if result.metadata is not None:
        return f"metadata {result.metadata.outcome}" + (f" {result.metadata.code}" if result.metadata.code else "")
    if result.abstract is not None:
        codes = [str(page.code) for page in result.abstract.pages if page.code]
        return f"abstract {result.abstract.outcome}" + (f" {' '.join(codes)}" if codes else "")
    return "no component"
