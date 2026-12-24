"""
evals/followups.py — what must be run once more between S-15's run and the owner's sitting (the S-15 spec, definitions 4
and 5; approved in advance within the step's $40: Q4 (a) of [DOC r55]), in backend/:

  .venv/bin/python -X warn_default_encoding -m evals.run --plan follow-up --step S-15 --seed <n> [--confirm <plan id>]

First a setup that lost more than 2 item-runs, run again whole in the place of its first three runs; then, for every
pairing that fails G-R or G-L, its setups with a failure or an item over 120 s, 3 more runs each. Whether a pairing
fails on this alone is known only from the scores, so every one that fails it counts. The stored runs are read for
outcomes and times alone: no output is compared with a reference. What is printed says how many setups, never which, and
leaves out the plan's item-runs, calls and cost, which would tell.
"""

import json
import math
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from evals.blind import CRASH_NAME, opened
from evals.costs import STEP_CAPS_MICRO_USD
from evals.decision.parts import (
    AGAIN,
    MOST_LOST,
    MOST_SECONDS,
    RUNS,
    SECOND,
    Measured,
    item_runs,
    lost,
    measured,
    pairings,
    remeasured,
)
from evals.runner import PAGES, WITH_COVER, Execution, ItemRun, PlanKind, PreparedItem
from evals.stored import StoredError, earlier_runs, read_executions, record_of

NAMES = {AGAIN: "again", SECOND: "second"}  # the plan's kind, which its run id holds


@dataclass(frozen=True)
class Stored:
    """A step's finished runs, its plan's own and those that followed it, as one set of executions."""

    run_ids: tuple[str, ...]
    executions: tuple[Execution, ...]
    crashed: tuple[tuple[str, int], ...]  # the setup and the `repeat` that an exception nothing handled stopped
    parts: Measured
    items: tuple[str, ...]
    dataset: str


def stored(runs: Path, step: str) -> Stored:
    """Raises StoredError for a step without a finished run, or with two that hold the same item-runs."""
    found = earlier_runs(runs, step)
    finished = tuple(run.run_id for run in found if run.stopped is None)
    if not finished:
        raise StoredError(f"{step} has no finished run")
    executions = tuple(execution for name in finished for execution in read_executions(runs / name))
    traces = [path for run in found if (path := runs / run.run_id / "raw" / CRASH_NAME).is_file()]
    crashes = [json.loads(opened(path.read_text(encoding="utf-8"))) for path in traces]
    crashed = tuple((crash["setup"], crash["repeat"]) for crash in crashes)
    try:
        parts = measured(executions, crashed)
    except ValueError as error:
        raise StoredError(f"{', '.join(finished)}: {error}") from None
    record = record_of(runs / finished[0])
    return Stored(finished, executions, crashed, parts, tuple(record["items"]), record["dataset"])


def owed(found: Measured) -> tuple[int, frozenset[str]] | None:
    """Which three runs are still to be made and the setups to make them on; None when nothing is owed. Raises
    StoredError where the rules hold no answer: a setup that lost more than 2 item-runs of its new runs too."""
    short = {side.name for side, count in lost(found.first).items() if count > MOST_LOST}
    if short & found.replaced or any(count > MOST_LOST for count in lost(found.second).values()):
        raise StoredError(f"a setup run once more lost more than {MOST_LOST} item-runs too: the owner decides")
    if short:
        return AGAIN, frozenset(short)
    needed: set[str] = set()
    for pairing in pairings(found.first):
        parts = [part for joined in item_runs(pairing, found.first).values() for part in joined]
        if not remeasured("G-R", pairing, found)[0].passed:
            stopped = {name for name, block in found.crashed if block != SECOND}
            needed |= {part.side.name for part in parts if part.state == "failed" or part.side.name in stopped}
        if not remeasured("G-L", pairing, found)[0].passed:
            needed |= {part.side.name for part in parts if part.state != "lost" and part.seconds > MOST_SECONDS}
    needed -= {name for name, _, _ in found.second}
    return (SECOND, frozenset(needed)) if needed else None


def follow_up(runs: Path, step: str) -> PlanKind | None:
    """The plan of the runs still owed; None when the sitting can begin."""
    found = stored(runs, step)
    due = owed(found.parts)
    if due is None:
        return None
    block, names = due
    setups = {run.setup.name: run.setup for execution in found.executions if (run := execution.item_run)}
    cost: dict[str, int] = {}
    for (name, _, _), part in found.parts.first.items():
        cost[name] = cost.get(name, 0) + part.cost_micro_usd

    def build(prepared: Mapping[str, PreparedItem]) -> list[ItemRun]:
        return [
            ItemRun(item, setups[name], WITH_COVER if setups[name].component == "metadata" else PAGES, repeat)
            for repeat in range(block * RUNS + 1, (block + 1) * RUNS + 1)
            for item, ready in prepared.items()
            for name in sorted(names)
            if setups[name].component == "metadata" or ready.pages
        ]

    shown = (
        f"{len(names)}, {RUNS} runs each (which ones is told after the sitting); each costs under "
        f"${math.ceil(max(cost.values()) / 1e6)}, as the dearest did in {found.run_ids[0]}"
    )
    cap, arguments = STEP_CAPS_MICRO_USD[step], f" --plan follow-up --step {step}"
    return PlanKind(
        NAMES[block], step, found.items, RUNS, cap, build, shown, arguments, found.dataset, blind=True, hidden=True
    )


def next_line(runs: Path, step: str, seed: int) -> str:
    """What comes after a finished blind run: the runs still owed, or the sitting."""
    try:
        due = owed(stored(runs, step).parts)
    except StoredError as error:
        return f"before the sitting: {error}"
    if due is None:
        return (
            "nothing more is to be run: the owner's blind sitting comes next; its page: .venv/bin/python -X "
            f"warn_default_encoding -m evals.sitting serve --step {step}"
        )
    return (
        f"to be run once more before the sitting: {len(due[1])} setup{'s' if len(due[1]) > 1 else ''} (definition "
        f"{5 if due[0] == AGAIN else 4}); its dry run: .venv/bin/python -X warn_default_encoding -m evals.run --plan "
        f"follow-up --step {step} --seed {seed}"
    )
