"""
evals/named.py — the plan of named items and setups (the S-12 spec's Harness item: AC-12; CLAUDE_V3 §3.6): S-14's A/B,
S-15's run and, until S-30's script exists, the canary. Its items, setups and runs come from the command line; the rest
is S-04's and S-37's (evals/runner.py, evals/run.py): ds@v2 or ds@v2.1 through its manifest, the seeded order, the dry
run and its plan id, the run cap ($40 for S-15, $10 otherwise: decision 5 (a) of [DOC r52]) and the records, which
S-15's keeps sealed and unscored until the owner's sitting is over (evals/blind.py). A setup is
one of the grids', by its name, and a prompt version after it makes it an arm that sends that version ("metadata sonnet
medium v0-year", S-14's A/B). A metadata setup sends the cover whenever the item has one (C1 (a) and C2 (a) of
[DOC r39]); an abstract setup runs on the items that print an abstract.
"""

import dataclasses
import re
from collections.abc import Mapping, Sequence

from evals.costs import FULL_RUN_CAP_MICRO_USD, RUN_CAP_MICRO_USD
from evals.references import DS_V2, DS_V2_1
from evals.runner import (
    ABSTRACT_SETUPS,
    ALL_ITEMS,
    ARM,
    METADATA_SETUPS,
    PAGES,
    WITH_COVER,
    ItemRun,
    PlanKind,
    PreparedItem,
    Setup,
)

SETUPS = {setup.name: setup for setup in (*METADATA_SETUPS, *ABSTRACT_SETUPS)}
_STORED = SETUPS | {ARM.name: ARM}  # what a stored run can name: S-04's arm too


class PlanError(ValueError):
    """A step, item, setup or number of runs that makes no plan."""


def setup_named(name: str) -> Setup | None:
    """The setup of that name, a prompt version after it included; None when no setup or no prompt file has it."""
    if name in _STORED:
        return _STORED[name]
    base, _, version = name.rpartition(" ")
    if base not in _STORED:
        return None
    setup = dataclasses.replace(_STORED[base], version=version)
    try:
        return setup if setup.prompt.version == version else None
    except OSError, ValueError:  # no such file, or no version's form
        return None


def named_plan(step: str, items: Sequence[str], setups: Sequence[str], runs: int, dataset: str = DS_V2) -> PlanKind:
    """These items on these setups (by `Setup.name`), `runs` times; raises PlanError naming what is wrong."""
    found = {
        name: setup for name in setups if (setup := setup_named(name)) is not None and setup.thinking != "between_tools"
    }
    problems = [] if re.fullmatch(r"S-\d{2}", step) else [f"{step!r} is no step"]  # it names the run's folder
    problems += [f"no item {item!r}" for item in items if item not in ALL_ITEMS]
    problems += [
        f"no setup {name!r} (one of: {', '.join(SETUPS)}; a prompt version may follow it, such as v0)"
        for name in setups
        if name not in found
    ]
    problems += [] if dataset in (DS_V2, DS_V2_1) else [f"{dataset!r} is no dataset of a named plan"]
    problems += [f"{kind} named twice" for kind, names in (("an item", items), ("a setup", setups)) if _twice(names)]
    if not items or not setups or runs < 1:
        problems.append("a plan needs an item, a setup and a run")
    if problems:
        raise PlanError("; ".join(problems))

    def build(prepared: Mapping[str, PreparedItem]) -> list[ItemRun]:
        plan = [
            ItemRun(item, setup, WITH_COVER if setup.component == "metadata" else PAGES, repeat)
            for repeat in range(1, runs + 1)
            for item, ready in prepared.items()
            for setup in found.values()
            if setup.component == "metadata" or ready.pages
        ]
        if not plan:
            raise PlanError("no named item prints an abstract")
        return plan

    given = f' --plan named --step {step} --items {",".join(items)} --setups "{",".join(setups)}" --runs {runs}'
    given += "" if dataset == DS_V2 else f" --dataset {dataset}"
    shown = f"{', '.join(setups)}; the metadata's on the title page and cover"
    cap = FULL_RUN_CAP_MICRO_USD if step == "S-15" else RUN_CAP_MICRO_USD
    return PlanKind("named", step, tuple(items), runs, cap, build, shown, given, dataset, blind=step == "S-15")


def _twice(names: Sequence[str]) -> bool:
    return len(set(names)) < len(names)
