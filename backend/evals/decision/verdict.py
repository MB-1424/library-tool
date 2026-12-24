"""
evals/decision/verdict.py — everything S-15's rules say of the stored runs on one dataset (CLAUDE_V3 §3.4; the S-15
spec, definitions 1 to 18): the gates of every pairing, the pick by the rule, by r55's order and by r19's rule, the pick
with either draft's reading and with each item left out, and the finalists. No call, no file, nothing printed.
"""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass

from evals.baseline import Baseline
from evals.decision.choice import RULE, RULE_R19, RULE_R55, Choice, Entry, Rule, aligned, decide
from evals.decision.gates import Bars, bars_of, entry_of, judge
from evals.decision.parts import Gate, Key, Measured, Pairing, Side, measured, pairings
from evals.decision.readings import Event, Reading, Truth, judged, readings
from evals.runner import Execution
from libtool.extraction.settings import ExtractionSettings


@dataclass(frozen=True)
class Verdict:
    dataset: str
    bars: Bars
    bars_r19: Bars
    found: Measured
    read: Mapping[Key, Reading]
    gates: Mapping[Pairing, tuple[Gate, ...]]
    entries: tuple[Entry, ...]
    choice: Choice
    r55: Choice
    r19: Choice
    either: Choice
    left_out: Mapping[str, Choice]
    finalists: tuple[Entry, ...]


def weigh(
    dataset: str,
    executions: Sequence[Execution],
    truth: Truth,
    v2: Baseline,
    extraction: ExtractionSettings,
    *,
    cleared: Collection[Event] = frozenset(),
    crashed: Collection[tuple[str, int]] = (),
    sides: Mapping[str, Side] | None = None,
) -> Verdict:
    """`cleared` holds the events the owner judged not to be one, `sides` the random codes of a masked run."""
    kept = [judged(execution, truth.references[execution.item_run.item], cleared) for execution in executions]
    found = measured(kept, crashed, sides)
    read = readings(kept, found, truth, extraction, cleared, sides)
    bars, bars_r19 = bars_of(v2, truth.references), bars_of(v2, truth.references, every_page=True)
    return conclude(dataset, found, read, bars, bars_r19)


def conclude(dataset: str, found: Measured, read: Mapping[Key, Reading], bars: Bars, bars_r19: Bars) -> Verdict:
    """The same from the parts and their readings alone."""
    pairs = pairings(found.first)
    gates = {pairing: judge(pairing, found, read, bars) for pairing in pairs}

    def entries_by(gated: Mapping[Pairing, tuple[Gate, ...]]) -> tuple[Entry, ...]:
        return tuple(aligned([entry_of(p, all(gate.passed for gate in gated[p]), found, read) for p in pairs]))

    entries = entries_by(gates)
    choice = decide(entries, RULE)
    items = list(dict.fromkeys(item for entry in entries for item in entry.rows))
    return Verdict(
        dataset=dataset,
        bars=bars,
        bars_r19=bars_r19,
        found=found,
        read=read,
        gates=gates,
        entries=entries,
        choice=choice,
        r55=decide(entries, RULE_R55),
        r19=decide(entries_by({pair: judge(pair, found, read, bars_r19) for pair in pairs}), RULE_R19),
        either=decide([entry.with_either_reading() for entry in entries], RULE),
        left_out={out: decide([entry.without(out) for entry in entries], RULE) for out in items},
        finalists=_finalists(entries, choice, RULE),
    )


def _finalists(entries: Sequence[Entry], choice: Choice, rule: Rule) -> tuple[Entry, ...]:
    """The pick, or what a tie left, and the best one-model pairing of each model that is not among them."""
    found = list(choice.left)
    for model in sorted({entry.pairing.metadata.model for entry in entries}):
        own = [entry for entry in entries if entry.pairing.one_model and entry.pairing.metadata.model == model]
        if not any(entry.pairing.one_model and entry.pairing.metadata.model == model for entry in found):
            found += decide(own, rule).left
    return tuple(found)
