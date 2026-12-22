"""
evals/named.py — the plan of named items and setups (the S-12 spec's Harness item: AC-12; CLAUDE_V3 §3.6): S-14's
iterations and, until S-30's script exists, the canary. Its items, setups and runs come from the command line; the rest
is S-04's and S-37's (evals/runner.py, evals/run.py): ds@v2 through its manifest, the seeded order, the dry run and its
plan id, the run cap and the records. A metadata setup sends the cover whenever the item has one (C1 (a) and C2 (a) of
[DOC r39]); an abstract setup runs on the items that print an abstract.
"""

import re
from collections.abc import Mapping, Sequence

from evals.references import DS_V2
from evals.runner import (
    ABSTRACT_SETUPS,
    ALL_ITEMS,
    METADATA_SETUPS,
    PAGES,
    RUN_CAP_MICRO_USD,
    WITH_COVER,
    ItemRun,
    PlanKind,
    PreparedItem,
)

SETUPS = {setup.name: setup for setup in (*METADATA_SETUPS, *ABSTRACT_SETUPS)}


class PlanError(ValueError):
    """A step, item, setup or number of runs that makes no plan."""


def named_plan(step: str, items: Sequence[str], setups: Sequence[str], runs: int) -> PlanKind:
    """These items on these setups (by `Setup.name`), `runs` times; raises PlanError naming what is wrong."""
    problems = [] if re.fullmatch(r"S-\d{2}", step) else [f"{step!r} is no step"]  # it names the run's folder
    problems += [f"no item {item!r}" for item in items if item not in ALL_ITEMS]
    problems += [f"no setup {name!r} (one of: {', '.join(SETUPS)})" for name in setups if name not in SETUPS]
    problems += [f"{kind} named twice" for kind, names in (("an item", items), ("a setup", setups)) if _twice(names)]
    if not items or not setups or runs < 1:
        problems.append("a plan needs an item, a setup and a run")
    if problems:
        raise PlanError("; ".join(problems))

    def build(prepared: Mapping[str, PreparedItem]) -> list[ItemRun]:
        plan = [
            ItemRun(item, SETUPS[name], WITH_COVER if SETUPS[name].component == "metadata" else PAGES, repeat)
            for repeat in range(1, runs + 1)
            for item, ready in prepared.items()
            for name in setups
            if SETUPS[name].component == "metadata" or ready.pages
        ]
        if not plan:
            raise PlanError("no named item prints an abstract")
        return plan

    given = f' --plan named --step {step} --items {",".join(items)} --setups "{",".join(setups)}" --runs {runs}'
    shown = f"{', '.join(setups)}; the metadata's on the title page and cover"
    return PlanKind("named", step, tuple(items), runs, RUN_CAP_MICRO_USD, build, shown, given, DS_V2)


def _twice(names: Sequence[str]) -> bool:
    return len(set(names)) < len(names)
