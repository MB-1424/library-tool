"""
evals/ds_v2/decisions.py — the owner's decisions on the comparison page (CLAUDE_V3 §9 S-12, "The page"; AC-8, AC-9):
eval/local/ds-v2/decisions.jsonl (gitignored, R-10), one JSON line per decision (unit, choice, value, time, the
comparison's SHA-256; a bulk decision also its rule, bulk.py), appended and never rewritten; a unit's last decision on
the current comparison counts, and one on another comparison is stale and never counts. It is the input round 3's
`write` reads, so the owner can stop at any point and go on later. A line whose choice is `reopened` (S-14's `reopen`,
never a form's) opens its unit again: what was decided on it before stays in the file and no longer counts, and the
unit waits for the owner even if it never had to. Also what the decisions make of the comparison:
each unit's value, each page's header, text and keywords (the agreed words with each decided span), and the basis, the
SHA-256 that a full read of a page confirms or corrects, so a later change to one of its spans shows the read as stale.

A source's value comes from the comparison, never from the request ("drafts": the value both drafts give, where
they agree); a typed value is kept as typed but for its line
endings and the whitespace at its ends (a title separator keeps its spaces), §2's compositions being `write`'s
(round 3, R-17). Nothing here prints or logs a value (R-10).
"""

import hashlib
import json
import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evals.ds_v2 import SESSIONS
from evals.ds_v2.compare import JSON, TITLE_PARTS

DECISIONS_NAME = "decisions.jsonl"
PAGE_PARTS = ("header", "text", "keywords")
MAX_TYPED = 20_000  # characters in one typed value
DRAFTS_CHOICE = "drafts"  # the value D-F and D-O both give, on a unit where only ds@v1 differs (bulk.py, review.py)

REOPENED = "reopened"  # the choice of a line that opens its unit again (`reopen`)


class DecisionError(ValueError):
    """A choice the unit does not offer, a missing typed value, a full read of a page that is not ready, or a unit that
    cannot be opened again."""


@dataclass(frozen=True)
class Decision:
    unit: str
    choice: str
    value: Any
    time: str
    comparison: str
    bulk: str | None = None  # the rule a bulk acceptance saved it by (bulk.py); None for a click


def append_decision(path: Path, decision: Decision) -> None:
    append_decisions(path, [decision])


def append_decisions(path: Path, decisions: Sequence[Decision]) -> None:
    """One line each, written at once and flushed to disk before the page moves on, so a decision once shown as saved
    is saved."""
    lines = []
    for decision in decisions:
        record = {
            "unit": decision.unit,
            "choice": decision.choice,
            "value": decision.value,
            "time": decision.time,
            "comparison": decision.comparison,
        }
        if decision.bulk is not None:
            record["bulk"] = decision.bulk
        lines.append(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    with path.open("a", encoding="utf-8") as handle:
        handle.write("".join(lines))
        handle.flush()
        os.fsync(handle.fileno())


def read_decisions(path: Path) -> tuple[list[Decision], int]:
    """Every decision in file order, and how many lines could not be read (shown on the page, refused by `write`)."""
    if not path.is_file():
        return [], 0
    found: list[Decision] = []
    unreadable = 0
    with path.open(encoding="utf-8") as handle:
        lines = list(handle)  # not splitlines, which also cuts at U+2028, a character JSON leaves in a value
    for text in lines:
        try:
            raw = json.loads(text)
            bulk = raw.get("bulk")
            if bulk is not None and not isinstance(bulk, str):
                raise TypeError("a bulk decision names its rule")
            found.append(Decision(raw["unit"], raw["choice"], raw["value"], raw["time"], raw["comparison"], bulk))
        except ValueError, KeyError, TypeError:
            unreadable += 1
    return found, unreadable


def basis_of(parts: Mapping[str, str | None]) -> str:
    """The SHA-256 of a page's header, text and keywords as shown for a full read."""
    return hashlib.sha256(json.dumps(dict(parts), ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()


class State:
    """The comparison with its current decisions: what each unit holds, what each page composes to, what is open."""

    def __init__(self, comparison: JSON, sha256: str, decisions: Sequence[Decision], sample: Sequence[str]) -> None:
        self.comparison = comparison
        self.sha256 = sha256
        self.units: dict[str, JSON] = {unit["id"]: unit for unit in comparison["units"]}
        self.pages: dict[str, JSON] = {page["id"]: page for page in comparison["pages"]}
        self.sample = tuple(sample)
        self.current: dict[str, Decision] = {}
        self.reopened: set[str] = set()
        for decision in decisions:
            if decision.comparison != sha256 or decision.unit not in self.units:
                continue
            if decision.choice == REOPENED:
                self.reopened.add(decision.unit)
                self.current.pop(decision.unit, None)
            else:
                self.current[decision.unit] = decision  # the last one counts
        self.stale = sum(1 for decision in decisions if decision.comparison != sha256)

    def needs(self, unit: JSON) -> bool:
        """Whether the unit waits for the owner: a disagreement, a forced unit, the full read of a sample page, or any
        unit opened again."""
        if unit["id"] in self.reopened:
            return True
        if unit["kind"] == "page":
            return unit["page"] in self.sample
        return bool(unit["reasons"])

    def is_open(self, unit: JSON) -> bool:
        """A unit the owner still has to decide; a full read is open again once its page has changed since."""
        if not self.needs(unit):
            return False
        decision = self.current.get(unit["id"])
        if decision is None:
            return True
        return bool(unit["kind"] == "page" and decision.value.get("basis") != self.basis(unit["page"]))

    def value(self, unit: JSON) -> tuple[bool, Any]:
        """(known, value): the decided value, else the agreed one; not known while a disagreement, or a unit opened
        again, is undecided."""
        decision = self.current.get(unit["id"])
        if decision is not None:
            return True, decision.value
        if unit["agree"] and unit["id"] not in self.reopened:
            return True, unit["value"]
        return False, None

    def page_parts(self, page_id: str) -> tuple[dict[str, str | None], int]:
        """The page's header, text and keywords from its agreed and decided units, and how many are still open."""
        parts: dict[str, str | None] = {}
        still_open = 0
        for field in ("header", "keywords"):
            known, value = self.value(self.units[f"{page_id}/{field}"])
            still_open += not known
            parts[field] = value if known else None
        texts: list[str] = []
        for segment in self.pages[page_id]["segments"]:
            if "equal" in segment:
                texts.append(segment["equal"])
                continue
            known, value = self.value(self.units[segment["span"]])
            still_open += not known
            if known and value:
                texts.append(value)
        parts["text"] = " ".join(texts) or None
        return parts, still_open

    def basis(self, page_id: str) -> str | None:
        parts, still_open = self.page_parts(page_id)
        return None if still_open else basis_of(parts)

    def open_units(self, item: str | None = None) -> list[JSON]:
        return [u for u in self.comparison["units"] if (item is None or u["item"] == item) and self.is_open(u)]

    def next_open(self, after: str) -> JSON | None:
        """The item's next open unit after `after` in page order, else its first open one, else None."""
        item = self.units[after]["item"]
        units: list[JSON] = [u for u in self.comparison["units"] if u["item"] == item]
        position = next(i for i, u in enumerate(units) if u["id"] == after)
        for unit in units[position + 1 :] + units[: position + 1]:
            if self.is_open(unit):
                return unit
        return None

    def decide(self, unit_id: str, choice: str, fields: Mapping[str, str], time: str) -> Decision:
        """The decision a form asks for, its value from the comparison or typed; raises DecisionError otherwise."""
        unit = self.units.get(unit_id)
        if unit is None:
            raise DecisionError("no such unit")
        value = self._page_value(unit, choice, fields) if unit["kind"] == "page" else _value(unit, choice, fields)
        return Decision(unit_id, choice, value, time, self.sha256)

    def reopen(self, unit_ids: Sequence[str], time: str) -> list[Decision]:
        """The lines that open these units again, for the end of the file; raises DecisionError, naming the unit, for
        any that is no unit, named twice or open already."""
        for number, unit_id in enumerate(unit_ids):
            if unit_id not in self.units:
                raise DecisionError(f"{unit_id}: no such unit")
            if unit_id in unit_ids[:number]:
                raise DecisionError(f"{unit_id}: named twice")
            if self.is_open(self.units[unit_id]):
                raise DecisionError(f"{unit_id}: open already")
        return [Decision(unit_id, REOPENED, None, time, self.sha256) for unit_id in unit_ids]

    def _page_value(self, unit: JSON, choice: str, fields: Mapping[str, str]) -> JSON:
        basis = self.basis(unit["page"])
        if basis is None:
            raise DecisionError("decide the page's open units before reading it in full")
        if fields.get("basis") != basis:
            raise DecisionError("the page changed since it was shown: read it again")
        if choice == "confirmed":
            return {"basis": basis}
        if choice == "corrected":
            return {"basis": basis} | {part: _typed(fields.get(part), keep_ends=False) for part in PAGE_PARTS}
        raise DecisionError("a full read is confirmed or corrected")


def drafts_value(unit: JSON) -> tuple[bool, Any]:
    """(agree, value): whether D-F and D-O give the unit the same value, and that value."""
    values = {option["id"]: option["value"] for option in unit["options"] if option["id"] in SESSIONS}
    agree = len(values) == len(SESSIONS) and values[SESSIONS[0]] == values[SESSIONS[1]]
    return agree, values[SESSIONS[0]] if agree else None


def _value(unit: JSON, choice: str, fields: Mapping[str, str]) -> Any:
    if choice == "agreed" and unit["agree"]:
        return unit["value"]
    if choice == DRAFTS_CHOICE:
        agree, value = drafts_value(unit)
        if not agree:
            raise DecisionError("the drafts differ on this unit: choose one of them")
        return value
    for option in unit["options"]:
        if option["id"] == choice:
            return option["value"]
    if unit["field"] == "language":  # derived, never transcribed (R-18): only its options
        raise DecisionError("the language is one of its options")
    if choice == "null":
        return [] if unit["field"] == "supervisors" else "" if unit["kind"] == "span" else None
    if choice != "typed":
        raise DecisionError("the unit offers no such choice")
    if unit["field"] == "title":
        title = {part: _typed(fields.get(part), keep_ends=part == "title_separator") for part in TITLE_PARTS}
        if title["title_main"] is None:
            raise DecisionError("a typed title needs its main title")
        return title
    typed = _typed(fields.get("value"), keep_ends=False)
    if typed is None:
        raise DecisionError("type a value, or choose 'not printed'")
    if unit["field"] == "supervisors":
        return [line.strip() for line in typed.split("\n") if line.strip()]
    return typed


def _typed(text: str | None, *, keep_ends: bool) -> str | None:
    """A typed value as typed, its line endings made "\\n"; blank is None; a separator keeps its spaces."""
    if text is None:
        return None
    if len(text) > MAX_TYPED:
        raise DecisionError(f"a typed value holds at most {MAX_TYPED:,} characters")
    typed = text.replace("\r\n", "\n").replace("\r", "\n")
    if not typed.strip():
        return typed if keep_ends and typed else None
    return typed if keep_ends else typed.strip()
