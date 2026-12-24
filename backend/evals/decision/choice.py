"""
evals/decision/choice.py — which pairing is picked (CLAUDE_V3 §3.4; the S-15 spec, definitions 2, 13 to 15 and 17): the
noise margin, the tie-break, the split rule, and beside them the two rules that no longer decide, r55's order and r19's.

Pure: a pairing comes in as its items' numbers (evals/decision/gates.py). Burdens, costs and the margin are compared as
fractions, since "any difference" decides a step and a rounding error must never be one; no step reads a pairing's name
or its place in the list, so their order never changes the pick.
"""

import dataclasses
import math
import statistics
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from evals.decision.parts import Pairing

SHARE = Fraction(1, 20)  # §3.4: the margin is at least 5% of the lower burden
ERRORS = 2  # and at least this many standard errors


@dataclass(frozen=True)
class Row:
    """One item of a pairing over its runs: the mean burden, and the same with either draft's reading allowed; the
    item-runs with a critical error; whether its three runs agree, None with fewer than three; the item times; the mean
    cost in micro-USD."""

    burden: Fraction
    either: Fraction
    critical: int
    agrees: bool | None
    seconds: tuple[float, ...]
    cost: Fraction


@dataclass(frozen=True)
class Entry:
    """A pairing as the choice reads it: whether it passed all four gates, and its items."""

    pairing: Pairing
    passed: bool
    rows: Mapping[str, Row]

    @property
    def burden(self) -> Fraction:
        return _mean([row.burden for row in self.rows.values()])

    @property
    def cost(self) -> Fraction:
        return _mean([row.cost for row in self.rows.values()])

    @property
    def critical(self) -> int:
        return sum(row.critical for row in self.rows.values())

    @property
    def stable(self) -> int:
        return sum(row.agrees is True for row in self.rows.values())

    @property
    def p50(self) -> float:
        times = [second for row in self.rows.values() for second in row.seconds]
        return statistics.median(times) if times else math.inf

    def without(self, item: str) -> Entry:
        """The gates as they stand, on the other items."""
        return dataclasses.replace(self, rows={name: row for name, row in self.rows.items() if name != item})

    def with_either_reading(self) -> Entry:
        rows = {item: dataclasses.replace(row, burden=row.either) for item, row in self.rows.items()}
        return dataclasses.replace(self, rows=rows)


@dataclass(frozen=True)
class Step:
    """A step of the tie-break: the number it reads, lower being better, and how far behind the best one left a pairing
    must be to be dropped; 0 is any difference."""

    name: str
    of: Callable[[Entry], Fraction | float]
    behind: int = 0


@dataclass(frozen=True)
class Rule:
    """A rule that picks one pairing: its steps, the margin's floor in characters an item, whether the selection runs
    among all passing pairings and splits after it (r19's), and the lowest effort an abstract setup may have."""

    name: str
    steps: tuple[Step, ...]
    floor: int = 1
    among_all: bool = False
    lowest_abstract_effort: int = 0


CRITICAL = Step("fewer critical errors", lambda entry: entry.critical, 2)
STABLE = Step("more stable", lambda entry: -entry.stable, 4)
BURDEN = Step("lower burden", lambda entry: entry.burden)
FASTER = Step("faster", lambda entry: entry.p50, 1)
ONE_MODEL = Step("one model", lambda entry: 0 if entry.pairing.one_model else 1)
CHEAPER = Step("lower cost", lambda entry: entry.cost)
EFFORT = Step("lower effort", lambda entry: 10 * entry.pairing.metadata.effort + entry.pairing.abstract.effort)

# The rule that decides (owner, 2026-12-24, r56), r55's order, and r19's, whose steps any difference decided.
RULE = Rule("the rule", (CRITICAL, STABLE, BURDEN, FASTER, CHEAPER, EFFORT))
RULE_R55 = Rule("r55's order", (CRITICAL, STABLE, FASTER, CHEAPER, BURDEN, EFFORT))
_ANY = tuple(dataclasses.replace(step, behind=0) for step in (CRITICAL, STABLE, FASTER))
RULE_R19 = Rule("r19's rule", (*_ANY, ONE_MODEL, CHEAPER), floor=0, among_all=True, lowest_abstract_effort=1)


@dataclass(frozen=True)
class Choice:
    """What a rule leaves: one pairing, its pick; several, a tie no step broke; none, when none passed. `trail` is how
    many stayed in after the margin and after each step."""

    left: tuple[Entry, ...] = ()
    trail: tuple[tuple[str, int], ...] = ()

    @property
    def pick(self) -> Entry | None:
        return self.left[0] if len(self.left) == 1 else None


def decide(entries: Sequence[Entry], rule: Rule) -> Choice:
    """Definition 2, on aligned entries: the one-model pairings that pass, unless a mixed one that passes has a burden
    lower than their lowest by more than the margin; the mixed ones when no one-model pairing passes. r19 selects among
    all, and keeps a mixed pick only if it beats its best one-model pairing by more than the margin."""
    passing = [e for e in entries if e.passed and e.pairing.abstract.effort >= rule.lowest_abstract_effort]
    single = [entry for entry in passing if entry.pairing.one_model]
    if rule.among_all:
        choice, best = choose(passing, rule), choose(single, rule)
        split = choice.pick is not None and not choice.pick.pairing.one_model
        return best if split and not all(beyond(choice.left[0], e, rule.floor) for e in best.left) else choice
    if not single:
        return choose(passing, rule)
    mixed = [entry for entry in passing if not entry.pairing.one_model]
    better = [e for e in mixed if all(beyond(e, best, rule.floor) for best in _lowest(single))]
    return choose(better or single, rule)


def choose(entries: Sequence[Entry], rule: Rule) -> Choice:
    """Definition 15: those within the margin of the lowest burden, then each step drops those too far behind the best
    one left."""
    if not entries:
        return Choice()
    lowest = _lowest(entries)
    left = [e for e in entries if any(not beyond(best, e, rule.floor) for best in lowest)]
    trail = [("within the margin", len(left))]
    for step in rule.steps:
        best = min(step.of(entry) for entry in left)
        left = [entry for entry in left if step.of(entry) == best or step.of(entry) - best < step.behind]
        trail.append((step.name, len(left)))
    return Choice(tuple(left), tuple(trail))


def aligned(entries: Sequence[Entry]) -> list[Entry]:
    """Definition 5: compared on the items every pairing has; stable are counted over those with three runs in each."""
    items = [item for item in (entries[0].rows if entries else ()) if all(item in entry.rows for entry in entries)]
    short = {item for item in items if any(entry.rows[item].agrees is None for entry in entries)}
    rows = [
        {
            item: dataclasses.replace(entry.rows[item], agrees=None) if item in short else entry.rows[item]
            for item in items
        }
        for entry in entries
    ]
    return [dataclasses.replace(entry, rows=row) for entry, row in zip(entries, rows, strict=True)]


def beyond(lower: Entry, higher: Entry, floor: int) -> bool:
    """Whether `lower`'s burden is lower than `higher`'s by more than the margin (definition 14), exactly: the gap past
    the floor and past 5% of the lower burden, its square past that of 2 standard errors."""
    gap, squared_error = _paired(lower, higher)
    least = max(Fraction(floor), SHARE * min(lower.burden, higher.burden))
    return gap > least and gap * gap > ERRORS**2 * squared_error


def margin(one: Entry, other: Entry, floor: int) -> float:
    """The same margin as a number, for the report."""
    _, squared_error = _paired(one, other)
    return max(ERRORS * math.sqrt(squared_error), float(SHARE * min(one.burden, other.burden)), float(floor))


def _paired(lower: Entry, higher: Entry) -> tuple[Fraction, Fraction]:
    """The mean of the paired differences, `higher` minus `lower` item by item, and its standard error squared."""
    differences = [higher.rows[item].burden - row.burden for item, row in lower.rows.items()]
    gap = _mean(differences)
    count = len(differences)
    spread = sum(((difference - gap) ** 2 for difference in differences), Fraction(0))
    return gap, spread / (count - 1) / count if count > 1 else Fraction(0)


def _lowest(entries: Sequence[Entry]) -> list[Entry]:
    least = min(entry.burden for entry in entries)
    return [entry for entry in entries if entry.burden == least]


def _mean(values: Sequence[Fraction]) -> Fraction:
    return sum(values, Fraction(0)) / len(values) if values else Fraction(0)
