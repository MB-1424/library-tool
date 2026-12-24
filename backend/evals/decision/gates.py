"""
evals/decision/gates.py — the bars, the four gates, and each pairing's numbers as the choice reads them (CLAUDE_V3 §3.4;
the S-15 spec, definitions 3, 4, 6 to 11). The bars come from V2's own outputs on the same dataset, by the formula fixed
before the run, so ds@v2.1 sets them again. Every limit is compared as a fraction, unrounded.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from evals.baseline import Baseline
from evals.decision.choice import Entry, Row
from evals.decision.parts import (
    RUNS,
    Gate,
    Key,
    Measured,
    Pairing,
    Part,
    Side,
    item_runs,
    item_seconds,
    remeasured,
)
from evals.decision.readings import PageRun, Reading
from evals.references import Reference
from evals.scoring import METADATA_BURDEN

LEAST_ACCURACY = Fraction(92, 100)  # G-A, whatever V2 had
BELOW_V2 = Fraction(2, 100)  # G-A: the points a setup may lie below V2 (Q1 (a) of [DOC r53])
LEAST_FIELDS = Fraction(4, 5)  # G-M, whatever V2 had
MOST_EVENTS = 1  # G-M: item-runs of 45 with a wrong year, and as many with an invented value
MOST_BROKEN = 3  # G-A: page-runs of three runs that are empty, below half or miss 8 words in a row
NEVER = frozenset({"translated", "summarised", "looped"})


@dataclass(frozen=True)
class Bars:
    """The pages and the items on which a setup is measured beside V2, and what it must reach on them."""

    pages: frozenset[str]
    items: frozenset[str]
    accuracy: Fraction
    arabic: Fraction
    fields: Fraction


def bars_of(v2: Baseline, references: Mapping[str, Reference], *, every_page: bool = False) -> Bars:
    """Definitions 7 and 9: over the pages both read; with `every_page` over all that V2 read, r19's bars."""
    own = {
        f"{item}/{page.photo}"
        for item, reference in references.items()
        for page in reference.pages
        if page.lang in (reference.language, None)
    }
    shared = [page for page in v2.pages if f"{page.item}/{page.photo}" in own]
    read = v2.pages if every_page else shared
    typed = v2.metadata()
    return Bars(
        pages=frozenset(f"{page.item}/{page.photo}" for page in shared),
        items=frozenset(field.item for field in v2.fields),
        accuracy=max(LEAST_ACCURACY, _share([(p.score.edits, p.score.reference_chars) for p in read]) - BELOW_V2),
        arabic=_share([(p.score.edits, p.score.reference_chars) for p in read if p.lang == "arabic"]) - BELOW_V2,
        fields=max(LEAST_FIELDS, Fraction(sum(field.lenient for field in typed), len(typed) or 1)),
    )


def accuracy(side: Side, read: Mapping[Key, Reading], bars: Bars) -> Gate:
    """G-A (definitions 9 and 10), on the abstract setup's first three runs."""
    runs = [page for (name, _, _), reading in read.items() if name == side.name for page in reading.pages]
    shared = [page for page in runs if page.page in bars.pages]
    whole, arabic = _pooled(shared), _pooled([page for page in shared if page.arabic])
    never = sum(bool(NEVER & set(page.broken)) for page in runs)
    counted = [page.page for page in runs if set(page.broken) - NEVER]
    broken = len(counted) <= MOST_BROKEN and len(set(counted)) == len(counted) and not never
    found = sum(bool(page.broken) for page in runs)
    numbers = f"{100 * float(whole):.2f}%, Arabic {100 * float(arabic):.2f}%, broken {found}"
    return Gate("G-A", whole >= bars.accuracy and arabic >= bars.arabic and broken, numbers)


def fields(pairing: Pairing, found: Measured, read: Mapping[Key, Reading], bars: Bars) -> Gate:
    """G-M (definitions 7 and 8): the metadata setup's fields on V2's items, the events on the pairing's item-runs."""
    typed = [
        reading.fields[name][0]
        for (setup, item, _), reading in read.items()
        if setup == pairing.metadata.name and item in bars.items
        for name in METADATA_BURDEN
    ]
    events = [
        frozenset[str]().union(*(reading.events for reading in _readings(parts, read)))
        for parts in item_runs(pairing, found.first).values()
    ]
    wrong, invented = (sum(kind in event for event in events) for kind in ("wrong_year", "invented"))
    enough = Fraction(sum(typed), len(typed) or 1) >= bars.fields
    numbers = f"{sum(typed)} of {len(typed)}, wrong years {wrong}, invented {invented}"
    return Gate("G-M", enough and wrong <= MOST_EVENTS and invented <= MOST_EVENTS, numbers)


def judge(pairing: Pairing, found: Measured, read: Mapping[Key, Reading], bars: Bars) -> tuple[Gate, ...]:
    """The four gates; G-R and G-L by the second measurement where a pairing failed the first and has one."""

    def last(name: str, both: tuple[Gate, Gate | None]) -> Gate:
        first, second = both
        return first if second is None else Gate(name, second.passed, f"{first.numbers}; again {second.numbers}")

    return (
        last("G-R", remeasured("G-R", pairing, found)),
        accuracy(pairing.abstract, read, bars),
        fields(pairing, found, read, bars),
        last("G-L", remeasured("G-L", pairing, found)),
    )


def entry_of(pairing: Pairing, passed: bool, found: Measured, read: Mapping[Key, Reading]) -> Entry:
    """The pairing's numbers by item, over its item-runs that kept both parts (definition 5); a critical error counts
    wherever it is found."""
    by_item: dict[str, list[tuple[Part, ...]]] = {}
    for (item, _), parts in item_runs(pairing, found.first).items():
        by_item.setdefault(item, []).append(parts)
    rows = {}
    for item, runs in by_item.items():
        whole = [parts for parts in runs if all(part.state != "lost" for part in parts)]
        if not whole:
            continue
        outputs = [_readings(parts, read) for parts in whole]
        values = {tuple(reading.values for reading in output) for output in outputs}
        rows[item] = Row(
            burden=Fraction(sum(reading.burden for output in outputs for reading in output), len(whole)),
            either=Fraction(sum(reading.either for output in outputs for reading in output), len(whole)),
            critical=sum(any(reading.events for reading in _readings(parts, read)) for parts in runs),
            agrees=None if len(whole) < RUNS else len(values) == 1 and None not in next(iter(values)),
            seconds=tuple(second for parts in whole if (second := item_seconds(parts)) is not None),
            cost=Fraction(sum(part.cost_micro_usd for parts in whole for part in parts), len(whole)),
        )
    return Entry(pairing, passed, rows)


def _readings(parts: Sequence[Part], read: Mapping[Key, Reading]) -> list[Reading]:
    keys = [(part.side.name, part.item, part.run) for part in parts]
    return [read[key] for key in keys if key in read]


def _pooled(pages: Sequence[PageRun]) -> Fraction:
    return _share([(page.edits, page.characters) for page in pages])


def _share(pages: Sequence[tuple[int, int]]) -> Fraction:
    """abstract_acc pooled: 1 - all edits over all reference characters."""
    characters = sum(count for _, count in pages)
    return 1 - Fraction(sum(edits for edits, _ in pages), characters) if characters else Fraction(1)
