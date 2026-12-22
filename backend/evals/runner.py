"""
evals/runner.py — S-04's runner (CLAUDE_V3 §3.4 and §3.5; the S-04 spec as Q1 to Q14 of CLAUDE_V3_HISTORY_2026Q4.md
[DOC r33] fixed it), which S-37's full plan reuses (the S-37 spec; Q1 to Q10 of [DOC r37]): a pre-registered plan as
item-runs in a seeded random order, with its expected cost and ceiling, run through the S-11 extraction service and the
S-10 adapter alone (R-22, R-24) under §3.4's accounting and its run cap ($10 for the smoke, $40 for the full run). The
full plan is every setup of both grids on all 15 items, 3 runs, the repeats interleaved in the one order.

A setup is a model with its effort and thinking for one component (D-31, amended by Q4 (a)): a metadata item-run
sends the title page with the cover, or the title page alone (the metadata comparison, Q6 (a)); an abstract item-run
sends the item's template-language pages (Q7 (a)) with ds@v1's language passed in, as a reviewer's choice would. A
billing, quota or configuration 4xx aborts the run; an infrastructure outcome repeats the item-run once (§3.4). No
item-run starts whose worst case (every allowed attempt at its cap) could take the spend past the cap.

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

from evals.dataset import load_dataset
from evals.references import DS_V1, Reference
from libtool.extraction.service import CallRecord, Component, ExtractionService, ItemImages, ItemResult
from libtool.extraction.settings import ComponentSettings, ExtractionSettings
from libtool.images.normalize import ImageRole, NormalizedImage, normalize_image_async
from libtool.provider.adapter import Adapter
from libtool.provider.pricing import cost_micro_usd
from libtool.provider.types import Code, Effort, Thinking
from libtool.settings import ImageSettings, PriceTable, Settings

SONNET, OPUS = "claude-sonnet-5-5", "claude-opus-5-5"
MAX_TOKENS = 16_000  # both call types during evaluation (decision 20 of [DOC r4]; §4.5)
RUN_CAP_MICRO_USD = 10_000_000  # $10 (Q10 (a) of [DOC r33])
FULL_RUN_CAP_MICRO_USD = 40_000_000  # $40 (Q5 (a) of [DOC r37])
RUNS = 3  # S-37's full run (§3.4; the S-37 spec's Plan)
SMOKE_ITEMS = ("item04", "item06", "item11", "item15")  # Q2 (a) and Q3 (a): item15 is the book
ALL_ITEMS = tuple(f"item{number:02d}" for number in range(1, 16))  # the dev set, ds@v1 (§3.1)
WITH_COVER, TITLE_PAGE_ALONE, PAGES = "title page and cover", "title page alone", "abstract pages"
# For the estimate only, never a result: the S-11 smoke's input beside its images (`[DOC r30]`: a metadata call 12,287
# tokens with 9,512 of images, a page call 6,226 with 4,779), and the output per call, thinking included, as the S-04
# smoke measured it at every effort (`[DOC r35]`, `[DOC r36]`: 149 to 298 tokens a metadata call, 481 to 1,243 a page),
# rounded up from its highest.
METADATA_TEXT_TOKENS, PAGE_TEXT_TOKENS = 2_775, 1_447
EXPECTED_OUTPUT_TOKENS = {"metadata": 300, "abstract": 1_250}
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
    """One component's model, effort and thinking mode (D-31)."""

    component: Component
    model: str
    effort: Effort
    thinking: Thinking = "adaptive"

    @property
    def name(self) -> str:
        arm = " between_tools" if self.thinking == "between_tools" else ""
        return f"{self.component} {self.model.split('-')[1]} {self.effort}{arm}"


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
    setups as the dry run prints them, the arguments that name it to evals/run.py, and its dataset."""

    name: str
    step: str
    items: tuple[str, ...]
    runs: int
    cap_micro_usd: int
    build: Callable[[Mapping[str, PreparedItem]], list[ItemRun]]
    setups: str
    arguments: str = ""
    dataset: str = DS_V1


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


@dataclass(frozen=True)
class Costs:
    """In micro-USD: the expected cost, and the ceiling with every call at its `max_tokens`, one attempt each."""

    expected: int
    ceiling: int


def item_run_costs(run: ItemRun, prepared: Mapping[str, PreparedItem], prices: PriceTable) -> Costs:
    ready = prepared[run.item]
    if run.variant == PAGES:
        inputs = [page.visual_tokens + PAGE_TEXT_TOKENS for page in ready.pages]
    else:
        inputs = [sum(image.visual_tokens for image in ready.sent(run.variant)) + METADATA_TEXT_TOKENS]
    setup = run.setup
    expected = EXPECTED_OUTPUT_TOKENS[setup.component]

    def cost(input_tokens: int, output_tokens: int) -> int:
        return cost_micro_usd(
            prices,
            setup.model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
            inference_geo="global",
        )

    return Costs(sum(cost(tokens, expected) for tokens in inputs), sum(cost(tokens, MAX_TOKENS) for tokens in inputs))


def plan_costs(order: Sequence[ItemRun], prepared: Mapping[str, PreparedItem], prices: PriceTable) -> Costs:
    costs = [item_run_costs(run, prepared, prices) for run in order]
    return Costs(sum(cost.expected for cost in costs), sum(cost.ceiling for cost in costs))


def plan_id(order: Sequence[ItemRun], seed: int, prepared: Mapping[str, PreparedItem], prices: PriceTable) -> str:
    """A short digest of what a confirmed run would do: the seed, the order, the references and the image bytes. A
    plan of one run keeps S-04's form, so the smoke's id stays as it was; one of several names each item-run's run."""
    several = any(run.repeat != 1 for run in order)
    canonical = {
        "seed": seed,
        "max_tokens": MAX_TOKENS,
        "prices": prices.verified.isoformat(),
        "order": [[run.item, run.setup.name, run.variant, *([run.repeat] if several else [])] for run in order],
        "references": {item: ready.reference.sha256 for item, ready in prepared.items()},
        "images": {item: [_sha256(i.image.jpeg) for i in ready.all_images()] for item, ready in prepared.items()},
    }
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
    repeat after an infrastructure outcome, and its wall clock."""

    item_run: ItemRun
    result: ItemResult
    verdict: str
    repeated: bool
    seconds: float


@dataclass
class RunOutcome:
    executions: list[Execution] = field(default_factory=list)
    stopped: str | None = None  # "cap", or "abort <code>"
    spent_micro_usd: int = 0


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
) -> RunOutcome:
    """The item-runs in order, one at a time (the service runs an item-run's calls together); `record` keeps each
    execution as it ends (evals/run.py's raw file), and `emit` prints a line without a value."""
    outcome = RunOutcome()
    services: dict[Setup, ExtractionService] = {}
    several = any(run.repeat != 1 for run in order)
    for number, run in enumerate(order, 1):
        ready = prepared[run.item]
        worst = 2 * item_run_costs(run, prepared, settings.provider.prices).ceiling
        if run.setup not in services:
            services[run.setup] = ExtractionService(adapter, extraction_for(settings.extraction, run.setup))
        for repeated in (False, True):
            if outcome.spent_micro_usd + worst > cap_micro_usd:
                outcome.stopped = "cap"
                return outcome
            started = time.monotonic()
            language = ready.reference.template if run.setup.component == "abstract" else None
            result = await services[run.setup].extract(
                ready.images(run.variant), components=(run.setup.component,), language=language
            )
            seconds = time.monotonic() - started
            outcome.spent_micro_usd += result.cost_micro_usd
            kind, code = verdict(result)
            execution = Execution(run, result, kind, repeated, seconds)
            outcome.executions.append(execution)
            if record is not None:
                record(execution)
            again = " (repeat)" if repeated else ""
            which = f" run {run.repeat}" if several else ""
            emit(
                f"{number}/{len(order)} {run.item} {run.setup.name} ({run.variant}){which}{again}: {kind}"
                f"{f' {code}' if code else ''}, {_component_outcome(result)}, {seconds:.1f} s, "
                f"${result.cost_micro_usd / 1e6:.4f}, spent ${outcome.spent_micro_usd / 1e6:.4f}"
            )
            if kind == "abort":
                outcome.stopped = f"abort {code}"
                return outcome
            if kind != "infrastructure":
                break
    return outcome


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
