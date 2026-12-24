"""
evals/sitting/cards.py — a place or an event as the owner is shown it (the S-15 spec, definition 16), and apart from it
what the answers mean, which is never shown, printed or written.

Two readings that the scorers do not tell apart are one here, and so are two that look alike: a stretch stroke with no
letter beside it is shown as a hyphen, and a reading chosen with it is stored with a real hyphen (the owner, decision 4
of CLAUDE_V3_HISTORY_2026Q4.md [DOC r57]); the scoring keeps the exact characters. The readings stand in an order drawn
from the plan's seed, the place and the texts alone, so it can be drawn again and says nothing of who read what.
"""

import dataclasses
import hashlib
import json
import re
from collections import Counter
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Any, Literal, NamedTuple

from evals.decision.readings import PAGE_EVENTS, Event
from evals.ds_v2.compare import agreement_form
from evals.scoring import Value, strict_operand
from evals.words import Difference

Kind = Literal["field", "words", "looped", "translated", "summarised"]
YES, NO, NEITHER, UNSURE = "yes", "no", "neither", "cannot tell"
HIDDEN = "[…]"  # in the words around a place: another place, asked on a card of its own
_STROKE = re.compile(r"(?<![^\W\d_])\u0640+(?![^\W\d_])")


@dataclass(frozen=True)
class Card:
    """All that the page gets: its code, where it stands and its photos ("itemNN/<name>"); of a place the readings, None
    for a value that is not printed, the words before and after it and whether it stands in the page's lower half; of
    an event what the reading did. `either` marks item01's spans, where "cannot tell" accepts every reading shown."""

    code: str
    kind: Kind
    item: str
    photos: tuple[str, ...]
    where: str
    readings: tuple[str | None, ...] = ()
    before: str = ""
    after: str = ""
    lower: bool = False
    either: bool = False
    passage: str = ""
    copies: int = 0
    script: str = ""
    words: int = 0

    @property
    def answers(self) -> tuple[str, ...]:
        """What may be answered, as the save log writes it; "yes": the event is an error of the reading."""
        if self.kind in PAGE_EVENTS:
            return YES, NO, UNSURE
        return *(chosen(number) for number in range(len(self.readings))), NEITHER, UNSURE


@dataclass(frozen=True)
class Case:
    """A card with what its answers mean: of a place which reading is ds@v2's own and, of words, what each one changes
    on the page; of an event the runs that it came in."""

    card: Card
    own: int | None = None
    changes: tuple[tuple[Difference, ...], ...] = ()
    events: tuple[Event, ...] = ()


class Reading(NamedTuple):
    text: str | None
    changes: tuple[Difference, ...] = ()


def chosen(number: int) -> str:
    return f"reading {number + 1}"


def looked(text: str) -> str:
    """The text as it is shown and, once chosen, stored."""
    return _STROKE.sub("-", text)


def shown(value: Value) -> str | None:
    """A field's value the same way, a list one entry a line; None for one that holds nothing."""
    lines = value.split("\n") if isinstance(value, str) else value or ()
    return "\n".join(line for one in lines if (line := agreement_form(looked(one)))) or None


def told_apart(own: Reading, others: Iterable[Reading]) -> tuple[Reading, ...]:
    """The readings that differ, ds@v2's own first; of several that look alike its own, else the most frequent form."""
    groups: dict[str, Counter[Reading]] = {}
    for one in others:
        groups.setdefault(strict_operand(one.text), Counter())[one] += 1
    groups.pop(strict_operand(own.text), None)
    kept = [
        min(forms, key=lambda one: (-forms[one], one.text or "", repr(one.changes)))
        for _, forms in sorted(groups.items())
    ]
    return own, *kept


def place_case(card: Card, key: str, readings: Sequence[Reading], seed: int) -> Case:
    """The place's card with its readings, ds@v2's own first in `readings`, in the order drawn."""

    def drawn(one: Reading) -> str:
        return hashlib.sha256(json.dumps([seed, key, one.text]).encode("utf-8")).hexdigest()

    ordered = sorted(readings, key=drawn)
    changes = tuple(one.changes for one in ordered)
    return Case(
        dataclasses.replace(card, readings=tuple(one.text for one in ordered)), ordered.index(readings[0]), changes
    )


def card_facts(card: Card) -> dict[str, Any]:
    return dataclasses.asdict(card)


def card_of(facts: dict[str, Any]) -> Card:
    values: dict[str, Any] = {name: tuple(value) if isinstance(value, list) else value for name, value in facts.items()}
    return Card(**values)
