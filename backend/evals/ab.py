"""
evals/ab.py — one rule of the metadata prompt tested against the prompt without it (S-14's year rule: AC-10; decision 1
(a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r52]): both versions on the same setups, items and runs, in one random order,
and a verdict that was fixed before the run and that this code alone reaches.

For each setup and each of the seven metadata fields, the item-runs that have the field right are counted, on
field_strict and on field_lenient; a null truth counts like any other, and so does the language, which code derives from
the title. The rule is dropped when any count is lower with it, on either model; a tie keeps it. The year counts on
field_lenient alone: item10 prints several strokes after its Hijri marker, of which the models write one, so its strict
score is chance. An item-run that the model failed has no field right. One that infrastructure took, its repeat
included, leaves both versions, by name; more than MOST_LOST of one version's on one setup leave no verdict.

Numbers, fields, setups and item numbers only, never a value (R-10).
"""

import dataclasses
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass

from evals.named import setup_named
from evals.references import METADATA_FIELDS
from evals.report import ExecutionScore

LENIENT_ONLY = frozenset({"year"})
MOST_LOST = 2


@dataclass(frozen=True)
class FieldCount:
    """One field on one setup: the item-runs that count, and those with the field right without the rule and with it."""

    setup: str
    field: str
    runs: int
    strict: tuple[int, int]
    lenient: tuple[int, int]

    @property
    def lower(self) -> tuple[str, ...]:
        """The rulers on which the rule lowers the count, the year's strict one aside."""
        rulers = {"strict": self.strict, "lenient": self.lenient}
        if self.field in LENIENT_ONLY:
            del rulers["strict"]
        return tuple(name for name, (without, with_rule) in rulers.items() if with_rule < without)


@dataclass(frozen=True)
class Miss:
    """One item's field not right in some of a version's item-runs on one setup."""

    setup: str
    version: str
    item: str
    field: str
    strict: int
    lenient: int


@dataclass(frozen=True)
class Trial:
    """The two versions, their counts, what they miss, the item-runs lost to infrastructure, and whether the rule is
    kept: None when too many were lost for a verdict."""

    without: str
    with_rule: str
    counts: tuple[FieldCount, ...]
    missed: tuple[Miss, ...]
    lost: tuple[str, ...]
    kept: bool | None


def compare_versions(scores: Sequence[ExecutionScore]) -> Trial | None:
    """The trial in these scores; None unless they are two versions of the metadata prompt, one named after the other
    ("v0-year", "v0"), each on the same setups and item-runs."""
    arms: dict[tuple[str, str], dict[tuple[str, int], ExecutionScore]] = {}
    for score in scores:
        setup = setup_named(score.setup)
        if score.component == "metadata" and setup is not None and setup.version is not None:
            base = dataclasses.replace(setup, version=None).name
            arms.setdefault((base, setup.version), {})[(score.item, score.repeat)] = (
                score  # a repeat's execution counts
            )
    versions = sorted({version for _, version in arms}, key=len)
    if len(versions) != 2 or not versions[1].startswith(f"{versions[0]}-"):
        return None
    counts: list[FieldCount] = []
    missed: list[Miss] = []
    lost: list[str] = []
    most_lost = 0
    for base in sorted({base for base, _ in arms}):
        pair = [arms.get((base, version), {}) for version in versions]
        if pair[0].keys() != pair[1].keys():
            return None
        gone = [sorted(run for run, score in arm.items() if score.verdict != "scored") for arm in pair]
        lost += [
            f"{item} {base} {version} run {repeat}"
            for version, runs in zip(versions, gone, strict=True)
            for item, repeat in runs
        ]
        most_lost = max(most_lost, *map(len, gone))
        left = [run for run in pair[0] if run not in gone[0] and run not in gone[1]]
        for field in METADATA_FIELDS:
            right = [[_right(arm[run], field) for run in left] for arm in pair]
            strict, lenient = ([sum(both[ruler] for both in arm) for arm in right] for ruler in (0, 1))
            counts.append(FieldCount(base, field, len(left), (strict[0], strict[1]), (lenient[0], lenient[1])))
        for version, arm in zip(versions, pair, strict=True):
            missed += _missed(base, version, {run: arm[run] for run in left})
    kept = None if most_lost > MOST_LOST else not any(count.lower for count in counts)
    return Trial(versions[0], versions[1], tuple(counts), tuple(missed), tuple(lost), kept)


def _right(score: ExecutionScore, field: str) -> tuple[bool, bool]:
    """Whether the field is right, strict and lenient; never in an item-run that the model failed."""
    return next(((found.strict, found.lenient) for found in score.fields if found.field == field), (False, False))


def _missed(base: str, version: str, arm: dict[tuple[str, int], ExecutionScore]) -> list[Miss]:
    strict: Counter[tuple[str, str]] = Counter()
    lenient: Counter[tuple[str, str]] = Counter()
    for (item, _), score in arm.items():
        for field in METADATA_FIELDS:
            right = _right(score, field)
            strict[(item, field)] += not right[0]
            lenient[(item, field)] += not right[1]
    return [
        Miss(base, version, item, field, strict[(item, field)], lenient[(item, field)])
        for item, field in sorted(strict)
        if strict[(item, field)] or lenient[(item, field)]
    ]
