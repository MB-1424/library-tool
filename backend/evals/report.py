"""
evals/report.py — S-04's report (CLAUDE_V3 §3.2, §3.4 and §3.5; the S-04 spec's Report, Timeout and Crops items): each
execution scored on its ds@v1 reference (evals/scoring.py, evals/references.py), the scores summarized per setup and
component, the setups another setup of their component beats on every measure marked, the attempt timeout proposed per
model and call type, and the whole rendered as Markdown lines.

Indicative only: no gate and no model choice (D-31); only the owner drops a setup (decision 23 of [DOC r4]). What is
rendered is numbers, setup names, item numbers and codes: never an extracted or reference value (R-10). Scored are the
executions §3.4 counts (`scored`); a page whose call failed for the model's reason scores as an empty page-run, one that
failed for the infrastructure's is not scored. The pages of one item-run score as one, joined in page order, since ds@v1
holds the two pages of 05 and 12 as one text (C4 of `[S-05 FINDINGS]`).
"""

import math
import statistics
from collections import Counter
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass

from evals.references import METADATA_FIELDS, Reference, keywords_expected, scored
from evals.runner import PAGES, WITH_COVER, Execution, calls_of
from evals.scoring import (
    FieldScore,
    PageScore,
    label_errors,
    page_operand,
    pooled_accuracy,
    score_field,
    score_page,
    strict_operand,
    wrong_year_digits,
)
from libtool.extraction.flags import FlagName
from libtool.extraction.service import CallRecord
from libtool.provider.types import Outcome

# The proposal's margin over a call that thinks to the cap at the slowest speed measured (†; §4.6), in seconds.
TIMEOUT_MARGIN_S = 30


@dataclass(frozen=True)
class CallStat:
    """One call's numbers: the last attempt's code, its attempts and seconds, the (seconds, output tokens) of each ok
    attempt, its tokens by type and its cost; its effort, and the thinking its attempts reported (the API's thinking
    tokens, and the thinking blocks counted), None where none was reported (Q2 (a) of [DOC r37])."""

    kind: str
    model: str
    code: str | None
    attempts: int
    seconds: float
    pairs: tuple[tuple[float, int], ...]
    input_tokens: int
    output_tokens: int
    cache_creation: int
    cache_read: int
    cost_micro_usd: int
    effort: str | None = None
    thinking_tokens: int | None = None
    thinking_blocks: int | None = None


@dataclass(frozen=True)
class ExecutionScore:
    """One execution's scores and numbers, values left behind; which run it was, and its ds@v1 edit burden (None when
    §3.4 does not score it), which S-37's statistics pair item by item (evals/stats.py)."""

    item: str
    setup: str
    component: str
    variant: str
    model: str
    repeated: bool
    verdict: str
    outcome: str
    code: str | None
    arabic: bool
    fields: tuple[FieldScore, ...]
    wrong_year: bool
    labels: tuple[str, ...]
    pages: tuple[PageScore, ...]
    keywords_invented: bool
    calls: tuple[CallStat, ...]
    seconds: float
    cost_micro_usd: int
    repeat: int = 1
    burden: int | None = None


def score_execution(execution: Execution, reference: Reference, *, deciding_share: float) -> ExecutionScore:
    """The execution against its reference: the record fields of an ok metadata component; the pages of an abstract
    component as one page-run; `deciding_share` is §2's language share (the translated check)."""
    run, result = execution.item_run, execution.result
    fields: tuple[FieldScore, ...] = ()
    pages: tuple[PageScore, ...] = ()
    labels: tuple[str, ...] = ()
    wrong_year = keywords_invented = False
    outcome, code = "none", None
    metadata, abstract = result.metadata, result.abstract
    if metadata is not None:
        outcome, code = metadata.outcome, metadata.code
        found = metadata.result
        if execution.verdict == "scored" and metadata.outcome == "ok" and found is not None:
            values = {
                "title": found.title,
                "author": found.author,
                "supervisors": list(found.supervisors),
                "year": found.year,
                "college": found.college,
                "department": found.department,
                "language": found.language,
            }
            fields = tuple(
                score_field(name, reference.fields[name], value, scored=scored(run.item, name))
                for name, value in values.items()
            )
            wrong_year = scored(run.item, "year") and wrong_year_digits(reference.fields["year"], found.year)
            labels = tuple(sorted(label_errors(found.flags)))
    if abstract is not None:
        outcome = abstract.outcome
        code = next((page.code for page in abstract.pages if page.code), None)
        operands, looped, keywords = [], False, False
        for page in abstract.pages:
            if page.page is not None:  # ok or suspect: the text kept
                operands.append(page_operand(page.page["header"], page.page["text"], page.page["keywords"]))
                looped = looped or any(flag.name is FlagName.ABSTRACT_REPETITION for flag in page.flags)
                keywords = keywords or page.page["keywords"] is not None
            else:  # the model failed it (an infrastructure failure is never `scored`): an empty page-run
                operands.append("")
        if execution.verdict == "scored" and operands:
            joined = "\n".join(operands)
            pages = (score_page(reference.abstract, joined, looped=looped, deciding_share=deciding_share),)
        keywords_invented = keywords and not keywords_expected(run.item)
    return ExecutionScore(
        repeat=run.repeat,
        burden=_burden(execution, reference, fields, pages),
        item=run.item,
        setup=run.setup.name,
        component=run.setup.component,
        variant=run.variant,
        model=run.setup.model,
        repeated=execution.repeated,
        verdict=execution.verdict,
        outcome=outcome,
        code=str(code) if code else None,
        arabic=reference.language == "arabic",
        fields=fields,
        wrong_year=wrong_year,
        labels=labels,
        pages=pages,
        keywords_invented=keywords_invented,
        calls=tuple(_stat(call) for call in calls_of(result)),
        seconds=execution.seconds,
        cost_micro_usd=result.cost_micro_usd,
    )


@dataclass(frozen=True)
class Summary:
    """One setup and variant over its executions: runs, failures by code, the §3.2 metrics with their denominators,
    critical errors, catastrophic page-runs, edits per Arabic page (M7), latency, output speed, cost and tokens."""

    setup: str
    component: str
    variant: str
    runs: int
    repeats: int
    retried_calls: int
    failures: tuple[tuple[str, int], ...]
    field_runs: int
    strict: int
    lenient: int
    critical: int
    edits: int
    per_field: tuple[tuple[str, int, int], ...]
    pooled: float | None
    lowest: float | None
    deletion_run: int
    recall: float | None
    catastrophic: tuple[tuple[str, int], ...]
    catastrophic_runs: int
    arabic_edits: float | None
    keywords_invented: int
    p50: float | None
    p95: float | None
    speed: float | None
    cost_per_run: float | None
    tokens: tuple[int, int, int, int]


def summarize(scores: Sequence[ExecutionScore]) -> list[Summary]:
    groups: dict[tuple[str, str, str], list[ExecutionScore]] = {}
    for score in scores:
        groups.setdefault((score.component, score.setup, score.variant), []).append(score)
    return [_summary(key, group) for key, group in sorted(groups.items())]


Measure = tuple[Callable[[Summary], float | None], bool]  # a summary's number, and whether higher is better
_METADATA: tuple[Measure, ...] = (
    (lambda s: s.lenient / s.field_runs if s.field_runs else None, True),
    (lambda s: s.strict / s.field_runs if s.field_runs else None, True),
    (lambda s: s.critical, False),
    (lambda s: sum(count for _, count in s.failures), False),
    (lambda s: s.p50, False),
    (lambda s: s.cost_per_run, False),
)
_ABSTRACT: tuple[Measure, ...] = (
    (lambda s: s.pooled, True),
    (lambda s: s.catastrophic_runs, False),
    (lambda s: sum(count for _, count in s.failures), False),
    (lambda s: s.deletion_run, False),
    (lambda s: s.p50, False),
    (lambda s: s.cost_per_run, False),
)


def beaten(summaries: Sequence[Summary]) -> dict[str, list[str]]:
    """Each setup that another setup of its component beats on every measure, strictly, with the setups that do: the
    metadata setups on the title page and cover, the abstract grid without the arm (decision 23 of [DOC r4])."""
    marks: dict[str, list[str]] = {}
    for component, measures, variant in (("metadata", _METADATA, WITH_COVER), ("abstract", _ABSTRACT, PAGES)):
        field = [s for s in summaries if s.component == component and s.variant == variant]
        field = [s for s in field if not s.setup.endswith("between_tools")]
        for loser in field:
            winners = [s.setup for s in field if s is not loser and _beats(s, loser, measures)]
            if winners:
                marks[loser.setup] = sorted(winners)
    return marks


@dataclass(frozen=True)
class TimeoutProposal:
    """§4.6's attempt timeout from one model's calls of one kind: the least-squares intercept of seconds against output
    tokens, the slowest seconds per token measured above it, and their sum at `max_tokens` with the margin."""

    model: str
    kind: str
    attempts: int
    intercept_s: float
    slowest_s_per_token: float
    proposed_s: int


def timeout_proposals(scores: Iterable[ExecutionScore], *, max_tokens: int) -> list[TimeoutProposal]:
    pairs: dict[tuple[str, str], list[tuple[float, int]]] = {}
    for score in scores:
        for call in score.calls:
            pairs.setdefault((call.model, call.kind), []).extend(call.pairs)
    proposals = []
    for (model, kind), measured in sorted(pairs.items()):
        tokens = [count for _, count in measured]
        if len(measured) < 2 or len(set(tokens)) < 2:
            continue
        mean_tokens = statistics.fmean(tokens)
        mean_seconds = statistics.fmean(seconds for seconds, _ in measured)
        slope = sum((count - mean_tokens) * (seconds - mean_seconds) for seconds, count in measured) / sum(
            (count - mean_tokens) ** 2 for count in tokens
        )
        intercept = max(0.0, mean_seconds - slope * mean_tokens)
        slowest = max((seconds - intercept) / count for seconds, count in measured)
        proposed = math.ceil((intercept + max_tokens * slowest + TIMEOUT_MARGIN_S) / 10) * 10
        proposals.append(TimeoutProposal(model, kind, len(measured), intercept, slowest, proposed))
    return proposals


def _summary(key: tuple[str, str, str], group: list[ExecutionScore]) -> Summary:
    component, setup, variant = key
    finals = [score for score in group if score.repeated or score.verdict != "infrastructure"]
    failures = Counter(score.code or score.outcome for score in finals if score.outcome != "ok")
    fields = [field for score in finals for field in score.fields if field.scored]
    pages = [page for score in finals for page in score.pages]
    arabic = [page.edits for score in finals if score.arabic for page in score.pages]
    accuracies = [page.accuracy for page in pages if page.accuracy is not None]
    recalls = [page.word_recall for page in pages if page.word_recall is not None]
    calls = [call for score in finals for call in score.calls]
    seconds = sorted(call.seconds for call in calls)
    speeds = [tokens / spent for call in calls for spent, tokens in call.pairs if spent > 0]
    runs = sum(1 for score in group if not score.repeated)
    every_call = [call for score in group for call in score.calls]
    per_field = Counter(field.field for field in fields)
    lenient = Counter(field.field for field in fields if field.lenient)
    names = [name for name in METADATA_FIELDS if name in per_field]
    return Summary(
        setup=setup,
        component=component,
        variant=variant,
        runs=runs,
        repeats=sum(1 for score in group if score.repeated),
        retried_calls=sum(1 for call in every_call if call.attempts > 1),
        failures=tuple(sorted(failures.items())),
        field_runs=len(fields),
        strict=sum(field.strict for field in fields),
        lenient=sum(field.lenient for field in fields),
        critical=sum(field.invented for field in fields)
        + sum(score.wrong_year for score in finals)
        + sum(len(score.labels) for score in finals),
        edits=sum(field.edits for field in fields),
        per_field=tuple((name, lenient[name], per_field[name]) for name in names),
        pooled=pooled_accuracy(pages),
        lowest=min(accuracies) if accuracies else None,
        deletion_run=max((page.deletion_run for page in pages), default=0),
        recall=statistics.fmean(recalls) if recalls else None,
        catastrophic=tuple(sorted(Counter(tag for page in pages for tag in page.catastrophic).items())),
        catastrophic_runs=sum(1 for page in pages if page.catastrophic),
        arabic_edits=statistics.fmean(arabic) if arabic else None,
        keywords_invented=sum(score.keywords_invented for score in finals),
        p50=_percentile(seconds, 0.50),
        p95=_percentile(seconds, 0.95),
        speed=statistics.median(speeds) if speeds else None,
        cost_per_run=sum(score.cost_micro_usd for score in group) / runs if runs else None,
        tokens=(
            sum(call.input_tokens for call in every_call),
            sum(call.output_tokens for call in every_call),
            sum(call.cache_creation for call in every_call),
            sum(call.cache_read for call in every_call),
        ),
    )


def strictly_better(winner: Summary, loser: Summary) -> bool:
    """Whether `winner` beats `loser`, two setups of one component, strictly on every S-04 measure of the component (as
    `beaten` reads them; decision 2 (a) of [DOC r35])."""
    return _beats(winner, loser, _METADATA if winner.component == "metadata" else _ABSTRACT)


def _beats(winner: Summary, loser: Summary, measures: Sequence[Measure]) -> bool:
    for measure, higher in measures:
        a, b = measure(winner), measure(loser)
        if a is None or b is None or (a <= b if higher else a >= b):
            return False
    return True


def _burden(
    execution: Execution, reference: Reference, fields: Sequence[FieldScore], pages: Sequence[PageScore]
) -> int | None:
    """The execution's ds@v1 edit burden (the S-37 spec's Statistics): the scored fields' edits, or, when the model
    failed the metadata call, every scored field typed by hand, as a page the model failed scores as an empty page-run;
    the pages' edits; None when §3.4 does not score the execution."""
    if execution.verdict != "scored":
        return None
    if execution.result.metadata is not None and not fields:
        item = execution.item_run.item
        return sum(len(strict_operand(reference.fields[name])) for name in METADATA_FIELDS if scored(item, name))
    return sum(field.edits for field in fields if field.scored) + sum(page.edits for page in pages)


def _stat(call: CallRecord) -> CallStat:
    attempts = call.attempts
    usages = [attempt.usage for attempt in attempts if attempt.usage is not None]
    pairs = tuple(
        (attempt.duration_s, attempt.usage.output_tokens)
        for attempt in attempts
        if attempt.classification.outcome is Outcome.OK and attempt.usage is not None and attempt.usage.output_tokens
    )
    code = attempts[-1].classification.code if attempts else None
    thinking = [usage.thinking_tokens for usage in usages if usage.thinking_tokens is not None]
    blocks = [attempt.thinking_blocks for attempt in attempts if attempt.thinking_blocks is not None]
    return CallStat(
        kind="metadata" if call.label == "metadata" else "page",
        model=call.model,
        code=str(code) if code else None,
        attempts=len(attempts),
        seconds=sum(attempt.duration_s for attempt in attempts),
        pairs=pairs,
        input_tokens=sum(usage.input_tokens for usage in usages),
        output_tokens=sum(usage.output_tokens for usage in usages),
        cache_creation=sum(usage.cache_creation_input_tokens or 0 for usage in usages),
        cache_read=sum(usage.cache_read_input_tokens or 0 for usage in usages),
        cost_micro_usd=call.cost_micro_usd,
        effort=call.effort,
        thinking_tokens=sum(thinking) if thinking else None,
        thinking_blocks=sum(blocks) if blocks else None,
    )


def _percentile(values: Sequence[float], share: float) -> float | None:
    """The `share` percentile by linear interpolation between the closest ranks."""
    if not values:
        return None
    position = share * (len(values) - 1)
    low, high = math.floor(position), math.ceil(position)
    return values[low] + (values[high] - values[low]) * (position - low)
