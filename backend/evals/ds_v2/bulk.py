"""
evals/ds_v2/bulk.py — the bulk acceptance (CLAUDE_V3 §9 S-12, "Bulk acceptance"; the owner's decision of 2026-12-14,
CLAUDE_V3_HISTORY_2026Q4.md [DOC r47]). Its candidates are the metadata units where D-F and D-O give the same value and
ds@v1's difference is the only reason the unit is open; never a forced unit (I-05), item13's title, a unit on a sample
page, a header, keywords or a word span. Class A holds those whose difference field-contract@v1 alone explains, so that
ds@v1 is wrong by a named rule; the page accepts them in one confirmed step, each a normal decision marked with its
rule. Class B is everything else: a letter, word, digit or name that differs in content, or a value one side lacks;
the owner decides each on the review table (review.py). The sample reads abstract pages only, so for the metadata
ds@v1's disagreement is the guard against an error both drafts share: a rule explains a difference only where every
letter and digit of the agreed value is ds@v1's too, and in doubt the unit is B.

The rules, each in code (R-18):
- year-marker: the same years in the same order with the same calendar letters; only a marker's printed form differs,
  its tatweel or the one space before it (§2's year row: "each with its calendar marker as printed"; year.py).
- tatweel: equal once tatweel is removed (§2's tashkeel rule (a): tatweel is never touched, kept as printed; ds@v1
  types none).
- title-separator: the titles differ only between the main title and the subtitle, by no letter or digit (§2's title
  row: the separator exactly as printed, one space where nothing is printed between them, Q3 of [DOC r28]).
- parallel-title: ds@v1's title is the agreed title with the parallel title beside it (§2: never entered).
Applied before the comparison, so no open unit can show them: tashkeel and whitespace runs (the agreement rule of
round 2), labels, titles, ranks and degree suffixes in names and the year's composition from a full date (S-04's
reference side, evals/references.py); and a college or department printed in two forms goes to the owner by round 2's
forms rule whatever ds@v1 says, so the template language's form never makes a ds@v1-only unit. Nothing here prints a
value (R-10).
"""

import hashlib
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, replace

from evals.ds_v2.compare import DS_V1, JSON
from evals.ds_v2.decisions import DRAFTS_CHOICE, Decision, DecisionError, State
from libtool.extraction.year import compose_year, printed_years

RULES = ("year-marker", "tatweel", "title-separator", "parallel-title")
EXCLUDED = frozenset({"item13/title"})  # the owner's whatever the sources say (I-05), as are the forced units
TATWEEL = "\u0640"


@dataclass(frozen=True)
class Classified:
    unit: str
    rule: str | None  # the rule that explains ds@v1's difference: class A; None: class B


def candidate(unit: JSON, sample: Sequence[str]) -> bool:
    """A metadata unit open only because ds@v1 differs from the value both drafts give (so neither forced nor a
    disagreement of the drafts or of a draft's forms), not excluded, not on a sample page."""
    return (
        unit["kind"] == "metadata"
        and unit["reasons"] == [DS_V1]
        and unit["id"] not in EXCLUDED
        and unit.get("page") not in sample
    )


def classify(state: State) -> list[Classified]:
    """Every candidate in the comparison's order, with the rule that explains it, if one does."""
    return [
        Classified(unit["id"], explain(unit)) for unit in state.comparison["units"] if candidate(unit, state.sample)
    ]


def explain(unit: JSON) -> str | None:
    """The rule of field-contract@v1 that alone explains ds@v1's difference from the drafts' value; None for B."""
    shown, field = unit["shown"], unit["field"]
    agreed = shown["fable"]["composed"] if field == "title" else shown["fable"]["value"]
    v1 = shown[DS_V1]["value"]
    if agreed is None or v1 is None or agreed == v1:  # a value one side lacks: what is printed, not a rule
        return None
    if field == "year":
        return "year-marker" if _same_years(agreed, v1) else None
    if _without_tatweel(agreed) == _without_tatweel(v1):
        return "tatweel"
    if field == "title":
        parts = shown["fable"]["value"]
        main, subtitle, parallel = parts["title_main"], parts["title_subtitle"], parts["title_parallel"]
        if main and subtitle and _between(agreed, main, subtitle) and _between(v1, main, subtitle):
            return "title-separator"
        if parallel and (_between(v1, agreed, parallel) or _between(v1, parallel, agreed)):
            return "parallel-title"
    return None


def open_class_a(state: State) -> list[Classified]:
    """Class A's units that no decision has closed yet: what the bulk acceptance would save."""
    return [found for found in classify(state) if found.rule and state.is_open(state.units[found.unit])]


def basis(found: Sequence[Classified]) -> str:
    """The SHA-256 of the units and rules a confirmation showed, so a confirmation of another set saves nothing."""
    return hashlib.sha256("".join(f"{c.unit} {c.rule}\n" for c in found).encode("utf-8")).hexdigest()


def bulk_decisions(state: State, shown: str, time: str) -> list[Decision]:
    """One decision per open class-A unit, the drafts' value, marked with its rule; refused unless `shown` is the
    basis of what is open now."""
    found = open_class_a(state)
    if not found:
        raise DecisionError("no unit is left for the bulk acceptance")
    if shown != basis(found):
        raise DecisionError("the units to accept changed since they were shown: open the page again")
    return [replace(state.decide(c.unit, DRAFTS_CHOICE, {}, time), bulk=c.rule) for c in found]


def summary(state: State) -> list[str]:
    """The classification as counts and unit ids only (R-10)."""
    found = classify(state)
    a, b = [c for c in found if c.rule], [c for c in found if not c.rule]
    by_rule = Counter(c.rule for c in a)
    lines = [
        f"candidates {len(found)}: metadata units both drafts give the same value, ds@v1's difference the only "
        "reason they are open (none forced, not item13's title)"
    ]
    for rule in RULES:
        ids = ", ".join(c.unit for c in a if c.rule == rule)
        lines.append(f"class A, {rule}: {by_rule[rule]}" + (f" ({ids})" if ids else ""))
    lines.append(f"class A {len(a)}, open {_open(state, a)}; class B {len(b)}, open {_open(state, b)}")
    lines.append(f"class B: {', '.join(c.unit for c in b) or 'none'}")
    lines.append(f"units open in all: {len(state.open_units())}, the sample's full reads included")
    return lines


def _open(state: State, found: Sequence[Classified]) -> int:
    return sum(1 for c in found if state.is_open(state.units[c.unit]))


def _same_years(agreed: str, v1: str) -> bool:
    """Both years as year.py composes them, with the same digits and calendar letters in the same order."""
    if compose_year(agreed) != agreed or compose_year(v1) != v1:
        return False
    mine, theirs = printed_years(agreed), printed_years(v1)
    return len(mine) == len(theirs) and all(
        a.digits == b.digits and _letters(a.marker) == _letters(b.marker) for a, b in zip(mine, theirs, strict=True)
    )


def _letters(marker: str) -> str:
    return marker.replace(TATWEEL, "").replace(" ", "")


def _without_tatweel(value: object) -> object:
    if isinstance(value, list):
        return [_without_tatweel(entry) for entry in value]
    return value.replace(TATWEEL, "") if isinstance(value, str) else value


def _between(text: str, first: str, last: str) -> bool:
    """`text` is `first`, then nothing but spaces and punctuation, then `last`."""
    if len(text) < len(first) + len(last) or not text.startswith(first) or not text.endswith(last):
        return False
    return not any(char.isalnum() for char in text[len(first) : len(text) - len(last)])
