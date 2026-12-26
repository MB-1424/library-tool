"""
evals/blind.py — a paid run whose results nobody may see yet (CLAUDE_V3 §3.4; the S-15 spec, AC-1): the owner judges the
references before any score exists (definition 16), so S-15's runs store what came back and stop. Their raw/ holds
sealed files alone, run.json's facts among them (record.json); no run.json, scores.json or report.md exists before the
scoring writes them (evals/decision/). The terminal gets totals: never an item, a setup, an outcome or one call's time.

Sealed means that whoever opens the file reads nothing in it, not that it is secret: a record is one line of compressed
text in base64, which a script opens at once. The key is searched for before a text is sealed (evals/records.py's
Guard), and base64's alphabet has no hyphen, so no sealed line looks like an `sk-` key.
"""

import base64
import json
import time
import traceback
import zlib
from collections.abc import Callable, Sequence

from evals.decision.parts import state_of
from evals.runner import Execution, ItemRun, RunOutcome, calls_of, spent_line

RECORD_NAME, CRASH_NAME = "record.json", "crash.json"
EVERY = 20  # finished item-runs between two lines of progress


def sealed(text: str) -> str:
    return json.dumps(base64.b64encode(zlib.compress(text.encode("utf-8"))).decode("ascii")) + "\n"


def opened(text: str) -> str:
    """What `sealed` was given; any other text as it is, so that one reader reads every run."""
    if not text.startswith('"'):
        return text
    try:
        return zlib.decompress(base64.b64decode(json.loads(text), validate=True)).decode("utf-8")
    except zlib.error:
        raise ValueError("a sealed text that does not open") from None


class Totals:
    """What a blind run prints of its executions, given one by one as they are recorded. A hidden plan gets no number:
    its item-runs, its cost or its time would tell which setups are run once more (definition 4)."""

    def __init__(self, line: Callable[[str], None], order: Sequence[ItemRun], *, hidden: bool) -> None:
        self._line, self._order, self._hidden = line, order, hidden
        self._executions: list[Execution] = []
        self._began = time.monotonic()

    def unprinted(self, _: str) -> None:
        """Where the runner's own lines go: each names an item-run, its setup, its outcome and its seconds."""

    def add(self, execution: Execution) -> None:
        self._executions.append(execution)
        finished = self._finished()
        if execution.last and execution.carried_from is None and finished % EVERY == 0 and not self._hidden:
            own = [found.result.cost_micro_usd for found in self._executions if found.carried_from is None]
            spent = f"${sum(own) / 1e6:.2f} spent in {self._minutes()}"
            self._line(f"{finished} of {len(self._order)} item-runs finished, {spent}")

    def ended(self, run_id: str, outcome: RunOutcome) -> None:
        stopped = f"stopped: {outcome.stopped}; the same command goes on from what it finished"
        lines = [f"run {run_id}: {stopped if outcome.stopped else 'the plan is finished'}"]
        if not self._hidden:
            states = [state_of(execution) for execution in self._executions if execution.last]
            repeats = sum(execution.repeated for execution in self._executions)
            lines.append(
                f"in all: {self._finished()} of {len(self._order)} item-runs, "
                f"{sum(len(calls_of(execution.result)) for execution in self._executions)} calls, {repeats} item-runs "
                f"repeated, {states.count('lost')} lost, {states.count('failed')} failed through the model; this run "
                f"spent {spent_line(outcome)} in {self._minutes()}"
            )
        for text in (*lines, f"nothing is scored: every output is sealed in eval/runs/{run_id}/raw/ (gitignored)"):
            self._line(text)

    def crash(self, error: Exception) -> str:
        """What raw/ keeps of an exception nothing handled: its trace, and the item-run it came under (G-R)."""
        run = self._order[min(self._finished(), len(self._order) - 1)]
        under_way = {"item": run.item, "setup": run.setup.name, "variant": run.variant, "repeat": run.repeat}
        return json.dumps(under_way | {"trace": traceback.format_exception(error)}, ensure_ascii=False) + "\n"

    def _finished(self) -> int:
        return sum(execution.last for execution in self._executions)

    def _minutes(self) -> str:
        return f"{round((time.monotonic() - self._began) / 60)} min"
