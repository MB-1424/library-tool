"""Synthetic parts and readings for S-15's rules (evals/decision/): 15 items, 3 of them books, two models with one setup
a component each unless a test adds more, everything right until the test says otherwise. Numbers made up, no value and
no run (R-10). pytest puts tests/ on sys.path for conftest.py, so the tests import this module by name."""

import dataclasses
from collections.abc import Mapping, Sequence
from fractions import Fraction
from typing import Any

from evals.decision.choice import Entry
from evals.decision.gates import Bars, entry_of, judge
from evals.decision.parts import Key, Measured, Pairing, Part, Side
from evals.decision.readings import PageRun, Reading
from evals.references import METADATA_FIELDS

ITEMS = tuple(f"item{number:02d}" for number in range(1, 16))
BOOKS = ITEMS[12:]
TWO_PAGES = ("item05", "item12")
ARABIC = ("item01", "item02", "item03", "item04", "item09", "item10")
CHARACTERS = 1_000  # of each page
PAGES = {
    item: [f"{item}/abstract{number}.jpg" for number in ((1, 2) if item in TWO_PAGES else (1,))] for item in ITEMS[:12]
}
# As V2's own: 13 pages, 6 of them Arabic, without 07's, and 12 items. 39,000 characters in 39 page-runs, 18,000 Arabic.
BARS = Bars(
    pages=frozenset(page for item, pages in PAGES.items() if item != "item07" for page in pages),
    items=frozenset(set(ITEMS) - {"item03", "item07", "item12"}),
    accuracy=Fraction(94, 100),
    arabic=Fraction(91, 100),
    fields=Fraction(4, 5),
)
M_X, M_Y = Side("metadata x", "metadata", "x", 0), Side("metadata y", "metadata", "y", 0)
A_X, A_Y = Side("abstract x", "abstract", "x", 0), Side("abstract y", "abstract", "y", 0)
X, Y, MIXED = Pairing(M_X, A_X), Pairing(M_Y, A_Y), Pairing(M_X, A_Y)


def clean(side: Side, item: str) -> Reading:
    pages = PAGES[item] if side.component == "abstract" else []
    fields = METADATA_FIELDS if side.component == "metadata" else ("keywords",)
    return Reading(
        burden=0,
        either=0,
        values="the same",
        fields=dict.fromkeys(fields, (True, True)),
        events=frozenset(),
        pages=tuple(PageRun(page, item in ARABIC, 0, CHARACTERS, ()) for page in pages),
        subtitle_in_main=False,
    )


class World:
    def __init__(self, *sides: Side) -> None:
        self.first = self.parts(sides or (M_X, M_Y, A_X, A_Y))
        self.second: dict[Key, Part] = {}
        self.crashed: set[tuple[str, int]] = set()
        self.replaced: set[str] = set()
        self.readings = {key: clean(part.side, part.item) for key, part in self.first.items()}

    @staticmethod
    def parts(sides: Sequence[Side]) -> dict[Key, Part]:
        return {
            (side.name, item, run): Part(side, item, run, "ok", True, 10.0, 1_000)
            for side in sides
            for item in (ITEMS if side.component == "metadata" else ITEMS[:12])
            for run in (1, 2, 3)
        }

    def part(self, side: Side, item: str, run: int, *, second: bool = False, **changes: Any) -> None:
        """A part otherwise; one that is lost has no reading, one that failed reads as nothing right."""
        parts, key = self.second if second else self.first, (side.name, item, run)
        parts[key] = dataclasses.replace(parts[key], **changes)
        if second:
            return
        if parts[key].state == "lost":
            self.readings.pop(key, None)
        elif parts[key].state == "failed":
            wrong = dict.fromkeys(self.readings[key].fields, (False, False))
            self.readings[key] = dataclasses.replace(self.readings[key], values=None, fields=wrong)

    def reads(self, side: Side, item: str, run: int, **changes: Any) -> None:
        key = (side.name, item, run)
        self.readings[key] = dataclasses.replace(self.readings[key], **changes)

    def page(self, side: Side, page: str, run: int, *, edits: int = 0, broken: tuple[str, ...] = ()) -> None:
        key = (side.name, page.split("/")[0], run)
        pages = tuple(
            dataclasses.replace(found, edits=edits, broken=broken) if found.page == page else found
            for found in self.readings[key].pages
        )
        self.reads(side, key[1], run, pages=pages)

    def measured_again(self, *sides: Side) -> None:
        self.second |= self.parts(sides)

    @property
    def found(self) -> Measured:
        return Measured(self.first, self.second, frozenset(self.crashed), frozenset(self.replaced))

    def gates(self, pairing: Pairing = X, bars: Bars = BARS) -> Mapping[str, bool]:
        return {gate.name: gate.passed for gate in judge(pairing, self.found, self.readings, bars)}

    def entry(self, pairing: Pairing = X) -> Entry:
        return entry_of(pairing, all(self.gates(pairing).values()), self.found, self.readings)
