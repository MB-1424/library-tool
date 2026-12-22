"""
evals/stats.py — S-37's statistics (CLAUDE_V3 §3.2 and §3.4; the S-37 spec's Statistics, Marking, Thinking and
References items, with Q2 (a), Q4 (a) and Q8 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r37]) over the runs of a plan:

- each item's edit burden, the mean of its counted repeats (evals/report.py's `burden`: S-04's on ds@v1,
  edit_burden@v2 on ds@v2, there also without L1 and beside the derived language, which no pool counts);
- for each pair of setups of a component (for metadata, within one variant) and for each metadata setup's two variants
  (the cover comparison), the paired per-item differences of that burden and §3.4's noise margin, max(2 x their
  standard error, 5% of the lower burden);
- the marks (Q4 (a): a setup another of its component beats strictly on every S-04 measure and by more than the margin)
  and the ties (the setups within every margin of each other);
- each run summarized on its own, the per-field agreement across an item's repeats and the abstract's spread;
- output tokens by effort with the thinking the API reported, and each reference defect counted.

Indicative only: no gate and no model choice (D-31); only the owner drops a setup or chooses the cover. An item's
values are compared across its repeats in memory (`stability`); what leaves is counts and names, never a value (R-10).
"""

import itertools
import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from evals.references import REFERENCE_DEFECTS
from evals.report import CallStat, ExecutionScore, Summary, strictly_better, summarize
from evals.runner import TITLE_PAGE_ALONE, WITH_COVER, Execution

FLOOR_SHARE = 0.05  # §3.4: the margin is at least 5% of the lower burden
STABILITY_FIELDS = ("title", "author", "supervisors", "year", "college", "department", "language")


@dataclass(frozen=True)
class Margin:
    """Two setups of one group (or, in the cover comparison, one setup's two variants) compared item by item on the
    edit burden: the items both have, each mean burden, the mean paired difference (first minus second), its
    standard error and §3.4's noise margin; `variant` is the setups' own, empty in the cover comparison."""

    group: str
    first: str
    second: str
    items: int
    first_burden: float
    second_burden: float
    difference: float
    standard_error: float
    margin: float
    variant: str = ""

    @property
    def lower(self) -> str | None:
        """The one lower in burden by more than the margin; None within it, a tie."""
        if abs(self.difference) <= self.margin:
            return None
        return self.first if self.difference < 0 else self.second


def paired(
    group: str,
    first: str,
    second: str,
    first_items: Mapping[str, float],
    second_items: Mapping[str, float],
    *,
    variant: str = "",
) -> Margin:
    """`first` against `second` on the items both have; with fewer than two items the standard error is 0, so the 5%
    floor alone makes the margin."""
    common = sorted(set(first_items) & set(second_items))
    differences = [first_items[item] - second_items[item] for item in common]
    a = statistics.fmean(first_items[item] for item in common) if common else 0.0
    b = statistics.fmean(second_items[item] for item in common) if common else 0.0
    mean = statistics.fmean(differences) if differences else 0.0
    error = statistics.stdev(differences) / math.sqrt(len(differences)) if len(differences) > 1 else 0.0
    margin = max(2 * error, FLOOR_SHARE * min(a, b))
    return Margin(group, first, second, len(common), a, b, mean, error, margin, variant)


def item_burdens(scores: Sequence[ExecutionScore], *, plain: bool = False) -> dict[tuple[str, str], dict[str, float]]:
    """Per setup and variant, each item's mean edit burden over its counted repeats (an execution §3.4 does not score
    has none); `plain` is ds@v2's without L1."""
    found: dict[tuple[str, str], dict[str, list[int]]] = {}
    for score in scores:
        burden = score.burden_plain if plain else score.burden
        if burden is not None:
            found.setdefault((score.setup, score.variant), {}).setdefault(score.item, []).append(burden)
    return {
        key: {item: statistics.fmean(values) for item, values in sorted(items.items())}
        for key, items in sorted(found.items())
    }


@dataclass(frozen=True)
class SetupBurden:
    """One setup and variant on ds@v2: its items, the mean over them of edit_burden@v2 with and without L1, and the
    field-runs whose derived language is right, of those scored (a metadata setup's only)."""

    setup: str
    variant: str
    items: int
    burden: float
    plain: float
    language: tuple[int, int]


def setup_burdens(scores: Sequence[ExecutionScore]) -> list[SetupBurden]:
    counted, plain = item_burdens(scores), item_burdens(scores, plain=True)
    lines = []
    for (setup, variant), items in plain.items():
        runs = [score for score in scores if (score.setup, score.variant) == (setup, variant)]
        languages = [field.lenient for score in runs for field in score.fields if field.field == "language"]
        means = (statistics.fmean(counted[(setup, variant)].values()), statistics.fmean(items.values()))
        lines.append(SetupBurden(setup, variant, len(items), *means, (sum(languages), len(languages))))
    return lines


def setup_margins(scores: Sequence[ExecutionScore]) -> list[Margin]:
    """Every pair of setups of a component, for metadata within one variant, names sorted within a group; the
    `between_tools` arm sits outside the grids, as in S-04's marking."""
    burdens = item_burdens(scores)
    components = {(score.setup, score.variant): score.component for score in scores}
    groups: dict[str, list[tuple[str, str]]] = {}
    for setup, variant in burdens:
        if setup.endswith("between_tools"):
            continue
        component = components[(setup, variant)]
        groups.setdefault(f"metadata · {variant}" if component == "metadata" else component, []).append(
            (setup, variant)
        )
    return [
        paired(group, first[0], second[0], burdens[first], burdens[second], variant=first[1])
        for group, keys in sorted(groups.items())
        for first, second in itertools.combinations(sorted(keys), 2)
    ]


def cover_margins(scores: Sequence[ExecutionScore]) -> list[Margin]:
    """Each metadata setup with the cover against the title page alone (the metadata comparison, owner, 2026-10-29)."""
    burdens = item_burdens(scores)
    setups = sorted(
        setup for setup, variant in burdens if variant == WITH_COVER and (setup, TITLE_PAGE_ALONE) in burdens
    )
    return [
        paired(
            f"cover · {setup}",
            WITH_COVER,
            TITLE_PAGE_ALONE,
            burdens[(setup, WITH_COVER)],
            burdens[(setup, TITLE_PAGE_ALONE)],
        )
        for setup in setups
    ]


def marks(summaries: Sequence[Summary], margins: Sequence[Margin]) -> dict[str, list[str]]:
    """Q4 (a) of [DOC r37]: each setup another setup of its component (for metadata, within the same variant) beats
    strictly on every S-04 measure and in edit burden by more than the margin, with those that do; a metadata setup
    is named with its variant. Only the owner drops a setup."""
    by_key = {(summary.setup, summary.variant): summary for summary in summaries}
    found: dict[str, list[str]] = {}
    for margin in margins:
        winner = margin.lower
        if winner is None or not margin.variant:
            continue
        loser = margin.second if winner == margin.first else margin.first
        win, lose = by_key.get((winner, margin.variant)), by_key.get((loser, margin.variant))
        if win is not None and lose is not None and strictly_better(win, lose):
            name = f"{loser} ({margin.variant})" if lose.component == "metadata" else loser
            found.setdefault(name, []).append(winner)
    return {name: sorted(winners) for name, winners in sorted(found.items())}


def tie_groups(margins: Sequence[Margin]) -> list[tuple[str, tuple[str, ...]]]:
    """Per group, each largest set of setups whose every pair ties (within its margin), names sorted."""
    by_group: dict[str, list[Margin]] = {}
    for margin in margins:
        if margin.variant:
            by_group.setdefault(margin.group, []).append(margin)
    groups: list[tuple[str, tuple[str, ...]]] = []
    for group, pairs in sorted(by_group.items()):
        names = sorted({margin.first for margin in pairs} | {margin.second for margin in pairs})
        tied = {frozenset((margin.first, margin.second)) for margin in pairs if margin.lower is None}
        cliques = [
            chosen
            for size in range(len(names), 1, -1)
            for chosen in itertools.combinations(names, size)
            if all(frozenset(pair) in tied for pair in itertools.combinations(chosen, 2))
        ]
        groups += [(group, clique) for clique in sorted(cliques) if not any(set(clique) < set(c) for c in cliques)]
    return groups


def per_run(scores: Sequence[ExecutionScore]) -> list[tuple[int, list[Summary]]]:
    """Each run summarized on its own (evals/report.py's `summarize`), in run order."""
    return [
        (repeat, summarize([s for s in scores if s.repeat == repeat])) for repeat in sorted({s.repeat for s in scores})
    ]


@dataclass(frozen=True)
class Stability:
    """One setup, variant and field: the items whose counted repeats all gave the same value, of those with two or
    more (§3.2's per-field agreement across repeats)."""

    setup: str
    variant: str
    field: str
    agreeing: int
    items: int


def stability(executions: Sequence[Execution]) -> list[Stability]:
    """The per-field agreement across each item's scored repeats; the values are compared here and never kept."""
    rows: dict[tuple[str, str, str], list[tuple[object, ...]]] = {}
    for execution in executions:
        metadata = execution.result.metadata
        if execution.verdict != "scored" or metadata is None or metadata.result is None:
            continue
        found, run = metadata.result, execution.item_run
        values = (
            found.title,
            found.author,
            found.supervisors,
            found.year,
            found.college,
            found.department,
            found.language,
        )
        rows.setdefault((run.setup.name, run.variant, run.item), []).append(values)
    counts: dict[tuple[str, str, str], tuple[int, int]] = {}
    for (setup, variant, _), repeats in sorted(rows.items()):
        if len(repeats) < 2:
            continue
        for index, name in enumerate(STABILITY_FIELDS):
            agreeing, items = counts.get((setup, variant, name), (0, 0))
            same = len({repeat[index] for repeat in repeats}) == 1
            counts[(setup, variant, name)] = (agreeing + same, items + 1)
    return [Stability(s, v, f, agreeing, items) for (s, v, f), (agreeing, items) in sorted(counts.items())]


@dataclass(frozen=True)
class Spread:
    """One abstract setup's items with two or more scored page-runs: the widest and the mean range of their
    abstract_acc across the repeats (§3.2's per-item abstract spread)."""

    setup: str
    items: int
    widest: float
    mean: float


def abstract_spread(scores: Sequence[ExecutionScore]) -> list[Spread]:
    accuracy: dict[tuple[str, str], list[float]] = {}
    for score in scores:
        for page in score.pages:
            if page.accuracy is not None:
                accuracy.setdefault((score.setup, score.item), []).append(page.accuracy)
    ranges: dict[str, list[float]] = {}
    for (setup, _), values in sorted(accuracy.items()):
        if len(values) > 1:
            ranges.setdefault(setup, []).append(max(values) - min(values))
    return [Spread(setup, len(found), max(found), statistics.fmean(found)) for setup, found in sorted(ranges.items())]


@dataclass(frozen=True)
class Thinking:
    """One setup's calls of one kind at one effort: output tokens (thinking included), the calls whose attempts
    reported the API's thinking tokens and their sum, and the calls whose thinking blocks were counted and how many of
    them held one (Q2 (a) of [DOC r37]); what the counts show, no more."""

    setup: str
    kind: str
    effort: str
    calls: int
    output_mean: float
    output_min: int
    output_max: int
    reported: int
    thinking_tokens: int
    blocks_known: int
    with_blocks: int


def thinking(scores: Sequence[ExecutionScore]) -> list[Thinking]:
    calls: dict[tuple[str, str, str], list[CallStat]] = {}
    for score in scores:
        for call in score.calls:
            calls.setdefault((score.setup, call.kind, call.effort or "—"), []).append(call)
    lines = []
    for (setup, kind, effort), found in sorted(calls.items()):
        outputs = [call.output_tokens for call in found]
        reported = [call.thinking_tokens for call in found if call.thinking_tokens is not None]
        known = [call.thinking_blocks for call in found if call.thinking_blocks is not None]
        lines.append(
            Thinking(
                setup=setup,
                kind=kind,
                effort=effort,
                calls=len(found),
                output_mean=statistics.fmean(outputs),
                output_min=min(outputs),
                output_max=max(outputs),
                reported=len(reported),
                thinking_tokens=sum(reported),
                blocks_known=len(known),
                with_blocks=sum(1 for blocks in known if blocks > 0),
            )
        )
    return lines


@dataclass(frozen=True)
class Defect:
    """One ds@v1 reference defect (evals/references.py): its kind, its field-runs, and how many outputs equal the
    defective reference, strictly and leniently; reported only, never pooled (AC-9 of [DOC r36])."""

    item: str
    field: str
    reason: str
    field_runs: int
    strict: int
    lenient: int


def defects(scores: Sequence[ExecutionScore]) -> list[Defect]:
    counts: dict[tuple[str, str], tuple[int, int, int]] = {}
    for score in scores:
        for field in score.fields:
            key = (score.item, field.field)
            if not field.scored and key in REFERENCE_DEFECTS:
                runs, strict, lenient = counts.get(key, (0, 0, 0))
                counts[key] = (runs + 1, strict + field.strict, lenient + field.lenient)
    return [
        Defect(item, name, REFERENCE_DEFECTS[(item, name)], runs, strict, lenient)
        for (item, name), (runs, strict, lenient) in sorted(counts.items())
    ]


@dataclass(frozen=True)
class Stats:
    """Every statistic the S-37 report renders (evals/render.py)."""

    per_run: list[tuple[int, list[Summary]]]
    stability: list[Stability]
    spread: list[Spread]
    margins: list[Margin]
    cover: list[Margin]
    marks: dict[str, list[str]]
    ties: list[tuple[str, tuple[str, ...]]]
    thinking: list[Thinking]
    defects: list[Defect]


def build(scores: Sequence[ExecutionScore], executions: Sequence[Execution], summaries: Sequence[Summary]) -> Stats:
    margins = setup_margins(scores)
    return Stats(
        per_run=per_run(scores),
        stability=stability(executions),
        spread=abstract_spread(scores),
        margins=margins,
        cover=cover_margins(scores),
        marks=marks(summaries, margins),
        ties=tie_groups(margins),
        thinking=thinking(scores),
        defects=defects(scores),
    )
