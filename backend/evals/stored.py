"""
evals/stored.py — a paid run as its raw/ folder keeps it, and going on from one that stopped (CLAUDE_V3 §3.4 and §3.5;
S-14's round 2, decision 3 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r53]): no finished call is paid for twice.

raw/results.jsonl takes each execution as it ends, on the disk before the next call, and raw/plan.json, written before
the first call, says whose plan it is. So whatever ends a run, its cap, an abort, an outage or a crash, the same command
finds what it finished by the plan id and goes on from there in a new folder, which holds the carried executions too;
the stopped run's own files are never changed. Called again are only a call that aborted and, after a crash, the one
item-run that was under way; that one counts at its worst in what the step's runs can have cost (evals/costs.py).

raw/ is gitignored (R-10) and stays on the Mac that ran it, so only that Mac can go on. A blind run's files are sealed
there, its record beside them (evals/blind.py), and are read here as any other's. What is raised or printed names runs
and result numbers, never a value.
"""

import dataclasses
import json
import math
import os
import sys
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter, ValidationError

from evals.blind import RECORD_NAME, opened
from evals.costs import STEP_CAPS_MICRO_USD
from evals.named import setup_named
from evals.runner import Execution, ItemRun, calls_of, verdict
from libtool.extraction.service import ItemResult

if sys.platform != "win32":
    import fcntl

PLAN_NAME, RESULTS_NAME = "plan.json", "results.jsonl"
_RESULT = TypeAdapter(ItemResult)


class StoredError(ValueError):
    """A stored run that cannot be read or gone on from, or another one still going."""


@dataclass(frozen=True)
class Earlier:
    """One paid run of a step: its plan, what stopped it (None once it finished its plan) and the most it can have cost
    by itself."""

    run_id: str
    plan_id: str
    stopped: str | None
    charged_micro_usd: int


@dataclass(frozen=True)
class Standing:
    """Where a plan stands: the run that finished it, or the stopped one to go on from with the executions kept of it;
    the step's stopped runs of other plans; the most the step's paid runs can have cost so far, and what this one may:
    its own cap, or less when the step's has less left."""

    finished_by: str | None
    continues: str | None
    done: tuple[Execution, ...]
    others: tuple[str, ...]
    before_micro_usd: int
    cap_micro_usd: int

    @property
    def finished(self) -> int:
        """How many of the plan's item-runs are finished: the first ones of its order."""
        return sum(execution.last for execution in self.done)


@contextmanager
def alone(runs: Path, *, paying: bool = True) -> Iterator[None]:
    """Holds the runs' folder while a plan is paid for, or only looked up, which dry runs may do side by side: a run
    still going has no record yet and would look stopped, and a second command would pay for its calls again. The OS
    lets go when the process ends, however it ends. Paid runs are the owner's Mac's (R-19); Windows has no such lock on
    a folder."""
    if sys.platform == "win32" or not runs.is_dir():
        yield
        return
    descriptor = os.open(runs, os.O_RDONLY)
    try:
        try:
            fcntl.flock(descriptor, (fcntl.LOCK_EX if paying else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        except BlockingIOError:
            raise StoredError("another run is still going") from None
        yield
    finally:
        os.close(descriptor)


def standing(runs: Path, step: str, plan_id: str, order: Sequence[ItemRun], cap_micro_usd: int) -> Standing:
    found = earlier_runs(runs, step)
    before = sum(run.charged_micro_usd for run in found)
    left = STEP_CAPS_MICRO_USD.get(step, before + cap_micro_usd) - before
    mine = [run for run in found if run.plan_id == plan_id]
    others = tuple(run.run_id for run in found if run.plan_id != plan_id and run.stopped is not None)
    finished = next((run.run_id for run in mine if run.stopped is None), None)
    stopped = [] if finished else [(run.run_id, kept(runs / run.run_id, order)) for run in mine]
    # Each run that goes on holds all it was given, so the one with the most executions holds every finished one.
    continues, done = max(stopped, key=lambda run: len(run[1]), default=(None, ()))
    return Standing(finished, continues, done, others, before, max(0, min(cap_micro_usd, left)))


def standing_lines(
    where: Standing, step: str, item_runs: int, left_micro_usd: int, *, hidden: bool = False
) -> list[str]:
    """What the dry run and the paid run print of it; `left_micro_usd` is what the calls still to make should cost. Of a
    hidden plan whole dollars alone, so that no difference between two runs tells its setups (evals/blind.py)."""
    cap = STEP_CAPS_MICRO_USD.get(step)
    lines = [f"{run}: stopped, and its plan is another, so this one pays for all its own calls" for run in where.others]
    if cap is not None:
        before, stops = f"${where.before_micro_usd / 1e6:.2f}", f"${where.cap_micro_usd / 1e6:.2f}"
        if hidden:
            before, stops = f"at most ${math.ceil(where.before_micro_usd / 1e6)}", "the rest"
        lines.append(
            f"step cap ${cap / 1e6:.2f} for {step}'s paid runs together: {before} of it can be spent already, so this "
            f"run stops at {stops}"
        )
    if where.finished_by is not None:
        lines.append(f"{where.finished_by} finished this plan: nothing is left to call; another --seed is another run")
    elif where.continues is not None and hidden:
        lines.append(f"goes on from {where.continues}: what it finished is not called again")
    elif where.continues is not None:
        lines.append(
            f"goes on from {where.continues}: {where.finished} of the {item_runs} item-runs are finished and are not "
            f"called again; the {item_runs - where.finished} left are expected to cost ${left_micro_usd / 1e6:.2f}"
        )
    return lines


def earlier_runs(runs: Path, step: str) -> list[Earlier]:
    """The step's paid runs in the order they started. One that ended without its record, a crash, is known by its
    raw/plan.json; the item-run it may have died in counts at its worst."""
    found = []
    for folder in sorted(path for path in runs.glob("*") if path.is_dir()):
        record, plan = record_of(folder), _json(folder / "raw" / PLAN_NAME)
        if record.get("step") == step and "plan_id" in record:  # a rescore and a baseline have no plan
            cost = record.get("charged_micro_usd", record["spent_micro_usd"])
            found.append(Earlier(folder.name, record["plan_id"], record["stopped"], cost))
        elif not record and plan.get("step") == step:
            own = sum(run.charged_micro_usd for run in read_executions(folder) if run.carried_from is None)
            found.append(Earlier(folder.name, plan["plan_id"], "crash", own + plan["worst_item_run_micro_usd"]))
    return found


def record_of(folder: Path) -> dict[str, Any]:
    """The run's record: run.json, or a blind run's before it is scored; empty when the run has none."""
    return _json(folder / "run.json") or _json(folder / "raw" / RECORD_NAME)


def kept(folder: Path, order: Sequence[ItemRun]) -> tuple[Execution, ...]:
    """What a later run keeps of a stopped one: every execution but a call that aborted, each checked to be the next of
    the plan's order and to have sent its setup's prompt as it stands, and each marked with the run that made it."""
    executions = [execution for execution in read_executions(folder) if execution.verdict != "abort"]
    position, repeated = 0, False
    for number, execution in enumerate(executions, start=1):
        if position == len(order) or (execution.item_run, execution.repeated) != (order[position], repeated):
            raise StoredError(f"{folder.name}: result {number} is not the plan's next item-run")
        prompt = execution.item_run.setup.prompt.sha256
        if any(call.prompt_sha256 != prompt for call in calls_of(execution.result)):
            raise StoredError(f"{folder.name}: result {number} was called with another prompt")
        position, repeated = position + execution.last, not execution.last
    return tuple(dataclasses.replace(e, carried_from=e.carried_from or folder.name) for e in executions)


def result_line(execution: Execution) -> str:
    """The execution as raw/results.jsonl keeps it, values included."""
    run = execution.item_run
    entry = {
        "item": run.item,
        "setup": run.setup.name,
        "variant": run.variant,
        "repeat": run.repeat,
        "repeated": execution.repeated,
        "seconds": execution.seconds,
        "charged_micro_usd": execution.charged_micro_usd,
        "carried_from": execution.carried_from,
        "result": dataclasses.asdict(execution.result),
    }
    return json.dumps(entry, ensure_ascii=False) + "\n"


def read_executions(folder: Path) -> list[Execution]:
    """The executions a run stored, each rebuilt exactly; a last line that a crash cut short is no execution."""
    try:
        with (folder / "raw" / RESULTS_NAME).open(encoding="utf-8") as handle:
            lines = list(handle)
    except FileNotFoundError:
        raise StoredError(f"{folder.name}: its raw/{RESULTS_NAME} is not here, so nothing can go on from it") from None
    if lines and not lines[-1].endswith("\n"):
        lines.pop()
    executions = []
    for number, line in enumerate(lines, start=1):
        try:
            entry = json.loads(opened(line))
            result, setup = rebuilt(entry["result"]), setup_named(entry["setup"])
            run = (entry["item"], entry["variant"], entry["repeat"], entry["repeated"])
            numbers = (entry["seconds"], entry["charged_micro_usd"], entry["carried_from"])
        except KeyError, ValueError:  # its own text could quote the line (R-10)
            result = setup = None
        if result is None or setup is None:
            raise StoredError(f"{folder.name}: result {number} does not read back as it was stored")
        item, variant, repeat, repeated = run
        item_run = ItemRun(item, setup, variant, repeat)
        executions.append(Execution(item_run, result, verdict(result)[0], repeated, *numbers))
    return executions


def rebuilt(stored: Any) -> ItemResult | None:
    """The result as the service returned it; None for one that does not read back as it was stored."""
    try:
        result = _RESULT.validate_python(stored)
    except ValidationError:  # its own text would quote the stored values (R-10)
        return None
    return result if _reads_back(stored, json.loads(json.dumps(dataclasses.asdict(result)))) else None


def _reads_back(stored: Any, again: Any) -> bool:
    """`again` is what was stored, with nothing beside it but fields newer than the run, each empty."""
    if isinstance(stored, dict) and isinstance(again, dict):
        return stored.keys() <= again.keys() and all(
            _reads_back(stored[key], value) if key in stored else value is None for key, value in again.items()
        )
    if isinstance(stored, list) and isinstance(again, list):
        return len(stored) == len(again) and all(map(_reads_back, stored, again, strict=True))
    return bool(stored == again)


def _json(path: Path) -> dict[str, Any]:
    """The file's object; empty when there is none, or when a crash cut it short."""
    try:
        found = json.loads(opened(path.read_text(encoding="utf-8")))
    except OSError, ValueError:
        return {}
    return found if isinstance(found, dict) else {}
