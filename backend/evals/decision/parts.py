"""
evals/decision/parts.py — a plan's executions as the rules read them before any output is scored (the S-15 spec,
definitions 1, 3, 4, 5 and 11): each part of an item-run by its outcome, its seconds and its cost, the 30 pairings, and
the two gates that need no score, G-R and G-L. evals/followups.py decides by them alone what is run once more.
"""

import statistics
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Literal

from evals.runner import Execution, Setup
from libtool.extraction.service import Component

RUNS = 3  # a setup's runs of each item (§3.4)
MOST_FAILED = 1  # G-R: item-runs of a pairing's 45
MOST_SECONDS = 120.0  # G-L: the p95 of an item's time
MOST_LOST = 2  # definition 5: a setup's item-runs
# Which three runs of an item an ItemRun's `repeat` says it is one of: the plan's own 1 to 3; the second measurement's
# 4 to 6 (definition 4); 7 to 9 of a setup run again whole, which stand in the place of its first (definition 5).
FIRST, SECOND, AGAIN = range(3)
EFFORTS = ("low", "medium", "high")

State = Literal["ok", "failed", "lost"]
Key = tuple[str, str, int]  # a setup's name, an item and a run, 1 to 3


@dataclass(frozen=True, order=True)
class Side:
    """A setup as the rules know it: its name, or a random code in its place (a masked run), its component, its model
    and its effort's place among low, medium and high."""

    name: str
    component: Component
    model: str
    effort: int


@dataclass(frozen=True)
class Part:
    side: Side
    item: str
    run: int
    state: State
    typed: bool
    seconds: float
    cost_micro_usd: int


@dataclass(frozen=True)
class Measured:
    """The first three runs of every setup, the second measurement's of those that needed one, the setups that an
    exception nothing handled stopped, by the three runs it came in, and those whose first runs were replaced."""

    first: Mapping[Key, Part]
    second: Mapping[Key, Part]
    crashed: frozenset[tuple[str, int]] = frozenset()
    replaced: frozenset[str] = frozenset()


@dataclass(frozen=True)
class Pairing:
    metadata: Side
    abstract: Side

    @property
    def sides(self) -> tuple[Side, Side]:
        return self.metadata, self.abstract

    @property
    def one_model(self) -> bool:
        return self.metadata.model == self.abstract.model


def state_of(execution: Execution) -> State:
    """Definitions 3 and 5: lost to the network or Anthropic's servers; failed when its metadata call or any of its
    pages did through the model, a suspect page included; otherwise ok, an all-null output too: that is no failure to
    answer, and every other measure counts it."""
    if execution.verdict != "scored":
        return "lost"
    found = [part.outcome for part in (execution.result.metadata, execution.result.abstract) if part is not None]
    return "ok" if all(outcome == "ok" for outcome in found) else "failed"


def side_of(setup: Setup) -> Side:
    return Side(setup.name, setup.component, setup.model, EFFORTS.index(setup.effort))


def block_of(repeat: int) -> tuple[int, int]:
    """Which three runs, and which of them, 1 to 3."""
    block, run = divmod(repeat - 1, RUNS)
    return block, run + 1


def feeds(execution: Execution, replaced: bool) -> bool:
    """Whether it is one of the runs behind every measure but the second measurement's two gates (definition 4): its
    setup's first three, or those that `replaced` them; a lost item-run is none."""
    block, _ = block_of(execution.item_run.repeat)
    return execution.last and execution.verdict == "scored" and block == (AGAIN if replaced else FIRST)


def measured(
    executions: Iterable[Execution],
    crashed: Iterable[tuple[str, int]] = (),
    sides: Mapping[str, Side] | None = None,
) -> Measured:
    """`crashed` names a setup and the `repeat` that an exception stopped; `sides` the codes of a masked run."""
    blocks: tuple[dict[Key, Part], ...] = ({}, {}, {})
    for execution in executions:
        if not execution.last:
            continue
        setup = execution.item_run.setup
        side = side_of(setup) if sides is None else sides[setup.name]
        block, run = block_of(execution.item_run.repeat)
        key = (side.name, execution.item_run.item, run)
        if key in blocks[block]:
            raise ValueError(f"{execution.item_run.item} run {execution.item_run.repeat} of a setup is stored twice")
        blocks[block][key] = Part(
            side,
            execution.item_run.item,
            run,
            state_of(execution),
            _typed(execution),
            execution.seconds,
            execution.result.cost_micro_usd,
        )
    replaced = frozenset(name for name, _, _ in blocks[AGAIN])
    first = blocks[FIRST] | blocks[AGAIN]  # a finished plan runs a setup again whole: none of its first runs is left
    stopped = {(name, block_of(repeat)[0]) for name, repeat in crashed}
    return Measured(first, blocks[SECOND], frozenset(stopped), replaced)


def pairings(first: Mapping[Key, Part]) -> list[Pairing]:
    """Definition 1: every metadata setup with every abstract setup, in the names' order."""
    sides = sorted({part.side for part in first.values()})
    abstracts = [side for side in sides if side.component == "abstract"]
    return [Pairing(side, other) for side in sides if side.component == "metadata" for other in abstracts]


def item_runs(pairing: Pairing, first: Mapping[Key, Part]) -> dict[tuple[str, int], tuple[Part, ...]]:
    """Run k of the one with run k of the other: the metadata's part, and the abstract's where the item prints one."""
    joined: dict[tuple[str, int], tuple[Part, ...]] = {}
    for (name, item, run), part in sorted(first.items(), key=lambda entry: entry[0]):
        if name == pairing.metadata.name:
            other = first.get((pairing.abstract.name, item, run))
            joined[item, run] = (part,) if other is None else (part, other)
    return joined


def item_seconds(parts: Sequence[Part]) -> float | None:
    """Definition 11: the longer of its parts' times; none for an item-run with a lost part."""
    return None if any(part.state == "lost" for part in parts) else max(part.seconds for part in parts)


def p95(times: Sequence[float]) -> float | None:
    """Interpolated between the two nearest values."""
    if len(times) < 2:
        return times[0] if times else None
    return statistics.quantiles(times, n=20, method="inclusive")[-1]


@dataclass(frozen=True)
class Gate:
    name: str
    passed: bool
    numbers: str


def reliability(pairing: Pairing, runs: Mapping[Key, Part], crashed: Iterable[str] = ()) -> Gate:
    """G-R (definition 3): at most 1 of 45 item-runs failed through the model; no failure without a code and no
    exception that nothing handled."""
    parts = [part for joined in item_runs(pairing, runs).values() for part in joined]
    failed = len({(part.item, part.run) for part in parts if part.state == "failed"})
    untyped = sum(part.state == "failed" and not part.typed for part in parts)
    stopped = len({side.name for side in pairing.sides} & set(crashed))
    numbers = f"{failed} failed" + (f", {untyped} untyped" if untyped else "") + (", an exception" if stopped else "")
    return Gate("G-R", failed <= MOST_FAILED and not untyped and not stopped, numbers)


def latency(pairing: Pairing, runs: Mapping[Key, Part]) -> Gate:
    """G-L (definition 11): the item time's p95 at most 120 s."""
    times = [found for parts in item_runs(pairing, runs).values() if (found := item_seconds(parts)) is not None]
    most = p95(times)
    return Gate("G-L", most is not None and most <= MOST_SECONDS, "no time" if most is None else f"{most:.1f} s")


def remeasured(gate: Literal["G-R", "G-L"], pairing: Pairing, found: Measured) -> tuple[Gate, Gate | None]:
    """The gate on the first three runs and, for a pairing that fails it and has a second measurement, on that one: the
    new runs of the setups that have them, the other setup keeping its first (definition 4)."""

    def judged(block: int, runs: Mapping[Key, Part]) -> Gate:
        blocks = (FIRST, AGAIN) if block == FIRST else (SECOND,)
        crashed = [name for name, stopped in found.crashed if stopped in blocks]
        return reliability(pairing, runs, crashed) if gate == "G-R" else latency(pairing, runs)

    first = judged(FIRST, found.first)
    again = {name for name, _, _ in found.second} & {side.name for side in pairing.sides}
    if first.passed or not again:
        return first, None
    kept = {key: part for key, part in found.first.items() if key[0] not in again}
    return first, judged(SECOND, kept | dict(found.second))


def lost(runs: Mapping[Key, Part]) -> Counter[Side]:
    """How many item-runs each setup lost, of those that lost any."""
    return Counter(part.side for part in runs.values() if part.state == "lost")


def _typed(execution: Execution) -> bool:
    """Whether every failure in it carries its code."""
    metadata, abstract = execution.result.metadata, execution.result.abstract
    parts = [] if metadata is None else [(metadata.outcome, metadata.code)]
    parts += [] if abstract is None else [(page.outcome, page.code) for page in abstract.pages]
    return all(code is not None for outcome, code in parts if outcome != "ok")
