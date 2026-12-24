"""
evals/run.py — the run command of S-04's smoke, S-37's full run and a named plan (the S-04 spec, Q1 to Q14 of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r33]; the S-37 spec, Q1 to Q10 of [DOC r37]; the S-12 and S-14 specs), in backend/:

  .venv/bin/python -X warn_default_encoding -m evals.run [<plan>] --seed <n>                      a dry run
  .venv/bin/python -X warn_default_encoding -m evals.run [<plan>] --seed <n> --confirm <plan id>  the paid run

Without a plan it is S-04's smoke; --plan full is S-37's (every setup of both grids, all 15 items, 3 runs), both on
ds@v1; --plan named --step S-14 --items item01,item04 --setups "metadata sonnet low,abstract sonnet low" [--runs <n>]
runs those on ds@v2 (or on --dataset ds@v2.1), read through its manifest: a photo or reference that differs is named
and nothing is called. A dry run prints the plan, its expected cost, its ceiling and its id, and makes no call; it never
loads backend/.env. A paid run (the owner's Mac, after the §3.4 Console check, never CI; R-19) runs only when --confirm
names the id that the same plan and seed's dry run printed, takes the key from the app's settings (R-11) and stops at
its cap ($10, $40) or when its step's runs together reach theirs (evals/costs.py). It writes eval/runs/<run_id>/ with
run.json, scores.json and report.md (numbers only, committed) and raw/ (gitignored, R-10: the plan, every result with
its values, and the log), each file opened new and never overwritten (§3.5).

A run that stopped, whatever stopped it, is gone on from by the same command, which calls none of its finished calls
again (evals/stored.py), and is scored only then: nothing of a plan is scored before all of it has run, so no one sees
half a comparison. A blind plan, S-15's, is not scored here at all: it prints totals and leaves raw/ alone, sealed
(evals/blind.py), and --plan follow-up --step S-15 makes the runs that its rules still ask for (evals/followups.py).
Every line printed and every file written is searched first for the key and for anything shaped like an `sk-` key; on a
hit the run stops, nothing more is printed or written, and the exit code is 3.
"""

import argparse
import asyncio
import dataclasses
import io
import json
import os
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from importlib import metadata as package_metadata
from pathlib import Path
from typing import Any

import httpx2

from evals.ab import compare_versions
from evals.blind import CRASH_NAME, RECORD_NAME, Totals
from evals.costs import Costs
from evals.dataset import DatasetError
from evals.followups import follow_up, next_line
from evals.named import PlanError, named_plan
from evals.records import Guard, KeyInOutput, execution_facts, photo_facts
from evals.references import DS_V2, Reference
from evals.render import render
from evals.report import beaten, score_execution, summarize, timeout_proposals
from evals.runner import (
    FULL,
    MAX_TOKENS,
    PAGES,
    SMOKE,
    Execution,
    ItemRun,
    PlanKind,
    PreparedItem,
    execute,
    item_run_costs,
    ordered,
    plan_costs,
    plan_id,
    prepare,
    spent_line,
)
from evals.scoring import METRICS
from evals.stats import build
from evals.stored import (
    PLAN_NAME,
    RESULTS_NAME,
    Standing,
    StoredError,
    alone,
    result_line,
    standing,
    standing_lines,
)
from libtool.extraction.settings import ExtractionSettings
from libtool.observability.logs import configure_logging, reset_logging
from libtool.provider.adapter import Adapter
from libtool.provider.client import build_client
from libtool.settings import PriceTable, Settings, SettingsError, load_settings

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent


async def run_plan(
    settings: Settings,
    kind: PlanKind,
    *,
    dataset: Path,
    runs: Path,
    seed: int,
    confirm: str | None,
    items: Sequence[str] | None = None,
    cap_micro_usd: int | None = None,
    transport: httpx2.AsyncBaseTransport | None = None,
    environ: Mapping[str, str] | None = None,
    emit: Callable[[str], None] = print,
) -> int:
    """The dry run, or with the plan's own id in `confirm` the paid run: 0 done, 1 stopped by a cap, an abort or an
    outage, 2 refused (a plan id that does not match, a missing key, a dataset that is not its manifest's, a plan that
    is finished or that another run is on, no money left under the step's cap), 3 stopped by the key search. `items` and
    `cap_micro_usd` default to the plan's own (a test passes fewer items)."""
    key = settings.provider_api_key.get_secret_value() if settings.provider_api_key is not None else ""
    guard = Guard(key, emit, blind=kind.blind)
    cap = kind.cap_micro_usd if cap_micro_usd is None else cap_micro_usd
    try:
        prepared = await prepare(dataset, kind.items if items is None else items, settings.images, kind.dataset)
        order = ordered(kind.build(prepared), seed)
        costs = plan_costs(order, prepared, settings.provider.prices)
        identity = plan_id(order, seed, prepared, settings.provider.prices)
        for line in plan_lines(kind, prepared, order, seed, identity, costs, settings.provider.prices, cap):
            guard.line(line)
        with alone(runs, paying=confirm is not None):
            where = standing(runs, kind.step, identity, order, cap)
            rest = order[where.finished :]
            left = plan_costs(rest, prepared, settings.provider.prices).expected
            for line in standing_lines(where, kind.step, len(order), left, hidden=kind.hidden):
                guard.line(line)
            if where.finished_by is not None:
                return 0 if confirm is None else 2
            if rest and 2 * item_run_costs(rest[0], prepared, settings.provider.prices).ceiling > where.cap_micro_usd:
                guard.line("less is left than the next item-run can cost at its worst: no call made")
                return 0 if confirm is None else 2
            if confirm is None:
                guard.line(
                    "dry run: no call made. After the §3.4 Console check, the paid run is: .venv/bin/python -X "
                    f"warn_default_encoding -m evals.run{kind.arguments} --seed {seed} --confirm {identity}"
                )
                guard.line("if it stops before its end, the same command goes on from what it finished")
                if kind.blind:
                    guard.line("blind: it prints totals only, seals every output in raw/ and scores nothing")
                return 0
            if confirm != identity:
                guard.line(f"--confirm {confirm} does not match this plan's id {identity}: no call made")
                return 2
            return await _paid(
                settings, kind, prepared, order, seed, identity, costs, runs, where, transport, environ, guard
            )
    except (DatasetError, PlanError) as error:  # before the first call: files, items and setups by name, never a value
        guard.line(f"{kind.dataset}: {error}: no call made")
        return 2
    except StoredError as error:  # before the first call too: runs and result numbers, never a value
        guard.line(f"{error}: no call made")
        return 2
    except KeyInOutput:
        emit("key check: FAILED; the run stopped, and nothing more is printed or written")
        return 3


def plan_lines(
    kind: PlanKind,
    prepared: Mapping[str, PreparedItem],
    order: Sequence[ItemRun],
    seed: int,
    identity: str,
    costs: Costs,
    prices: PriceTable,
    cap_micro_usd: int,
) -> list[str]:
    """The plan as the owner reads it before paying: numbers, items, setups and photos, never a value; of a hidden one
    only what does not tell which setups it runs."""
    pages = [run for run in order if run.variant == PAGES]
    page_calls = sum(prepared[run.item].calls(run.variant) for run in pages)
    lines = [f"{kind.step} {kind.name} plan {identity} · {kind.dataset} · seed {seed} · items {', '.join(prepared)}"]
    if kind.hidden:
        return [*lines, f"setups: {kind.setups}", f"run cap ${cap_micro_usd / 1e6:.2f}"]
    lines += [
        f"setups: {kind.setups}; {kind.runs} run{'s' if kind.runs > 1 else ''}; max_tokens {MAX_TOKENS:,}",
        f"item-runs {len(order)}, calls {len(order) - len(pages) + page_calls}: metadata {len(order) - len(pages)}, "
        f"abstract pages {page_calls}, one item-run at a time in the seed's order",
    ]
    for photo in photo_facts(prepared):
        width, height = photo.sent_px
        lines.append(
            f"photo {photo.item} {photo.role}: sent {width}x{height}, {photo.visual_tokens} visual tokens, "
            f"sides cut: {', '.join(photo.sides_cut) or 'none'}, share kept {photo.kept_share}"
        )
    return [
        *lines,
        f"prices: settings.toml's table as verified on {prices.verified} ({prices.source})",
        f"expected cost ${costs.expected / 1e6:.2f} (each call's output as the S-04 smoke measured it, its highest)",
        f"ceiling ${costs.ceiling / 1e6:.2f} with every call at its {MAX_TOKENS:,}-token cap, "
        f"${2 * costs.ceiling / 1e6:.2f} with every allowed second attempt",
        f"run cap ${cap_micro_usd / 1e6:.2f}: no item-run starts whose worst case could take what the run can have "
        "cost past it",
    ]


async def _paid(
    settings: Settings,
    kind: PlanKind,
    prepared: Mapping[str, PreparedItem],
    order: Sequence[ItemRun],
    seed: int,
    identity: str,
    costs: Costs,
    runs: Path,
    where: Standing,
    transport: httpx2.AsyncBaseTransport | None,
    environ: Mapping[str, str] | None,
    guard: Guard,
) -> int:
    started = datetime.now(UTC)
    run_id = f"{kind.step.lower().replace('-', '')}-{kind.name}-{started:%Y%m%dT%H%M%SZ}"
    folder = runs / run_id
    try:
        client = build_client(settings, transport=transport, environ=environ)
    except SettingsError as error:  # each problem names a setting, never a value (R-23)
        guard.line("CONFIG_INVALID: " + "; ".join(error.problems) + ": no call made")
        return 2
    log = io.StringIO()
    totals = Totals(guard.line, order, hidden=kind.hidden) if kind.blind else None
    try:
        (folder / "raw").mkdir(parents=True)  # a new folder per run: an existing one fails here
        configure_logging(settings, stream=log)
        with (folder / "raw" / RESULTS_NAME).open("x", encoding="utf-8") as results:

            def record(execution: Execution) -> None:
                guard.append(results, result_line(execution))
                if totals is not None:
                    totals.add(execution)

            for execution in where.done:
                record(execution)
            worst = 2 * max(item_run_costs(run, prepared, settings.provider.prices).ceiling for run in order)
            begun = {
                "step": kind.step,
                "plan_id": identity,
                "continues": where.continues,
                "worst_item_run_micro_usd": worst,
            }
            guard.write(folder / "raw" / PLAN_NAME, json.dumps(begun, indent=1) + "\n")  # whole before the first call
            adapter = Adapter(settings, client)
            outcome = await execute(
                order,
                prepared,
                adapter,
                settings,
                cap_micro_usd=where.cap_micro_usd,
                emit=guard.line if totals is None else totals.unprinted,
                record=record,
                done=where.done,
            )
    except Exception as error:
        if totals is None or isinstance(error, KeyInOutput):
            raise
        guard.write(folder / "raw" / CRASH_NAME, totals.crash(error))  # its own text could name a setup or a value
        guard.line(f"run {run_id}: stopped by an unexpected {type(error).__name__}; the same command goes on from it")
        return 1
    finally:
        await client.close()
        reset_logging()
    several = kind.runs > 1
    record_facts = {
        "run_id": run_id,
        "step": kind.step,
        "plan_kind": kind.name,
        "runs": kind.runs,
        "dataset": kind.dataset,
        "metrics": METRICS,
        "started_utc": started.isoformat(),
        "finished_utc": datetime.now(UTC).isoformat(),
        "seed": seed,
        "plan_id": identity,
        "items": list(prepared),
        "max_tokens": MAX_TOKENS,
        "cap_micro_usd": where.cap_micro_usd,
        "expected_micro_usd": costs.expected,
        "ceiling_micro_usd": costs.ceiling,
        "spent_micro_usd": outcome.spent_micro_usd,
        "charged_micro_usd": outcome.charged_micro_usd,
        "stopped": outcome.stopped,
        "continues": where.continues,
        "carried": len(where.done),
        "carried_micro_usd": sum(execution.result.cost_micro_usd for execution in where.done),
        "step_before_micro_usd": where.before_micro_usd,
        "prices": {"verified": str(settings.provider.prices.verified), "source": settings.provider.prices.source},
        "sdk": {"anthropic": package_metadata.version("anthropic")},
        "prompts": {f"{p.name}.{p.version}": p.sha256 for p in {run.setup: run.setup.prompt for run in order}.values()},
        "references": {item: ready.reference.sha256 for item, ready in prepared.items()},
        "photos": [dataclasses.asdict(photo) for photo in photo_facts(prepared)],
        "plan": [[run.item, run.setup.name, run.variant, *([run.repeat] if several else [])] for run in order],
        "executions": [execution_facts(execution) for execution in outcome.executions],
    }
    if totals is not None:
        guard.write(folder / "raw" / "log.jsonl", log.getvalue())
        guard.write(folder / "raw" / RECORD_NAME, json.dumps(record_facts, ensure_ascii=False) + "\n")
        totals.ended(run_id, outcome)
        if not outcome.stopped:
            guard.line(next_line(runs, kind.step, seed))
        return 1 if outcome.stopped else 0
    references = {item: ready.reference for item, ready in prepared.items()}
    executions = [] if outcome.stopped else outcome.executions
    report = write_records(folder, record_facts, executions, references, settings.extraction, guard, several=several)
    guard.write(folder / "raw" / "log.jsonl", log.getvalue())
    for line in report:
        guard.line(line)
    guard.line(
        f"run {run_id}: {len(outcome.executions) - len(where.done)} executions, spent {spent_line(outcome)}, stopped: "
        f"{outcome.stopped or 'no'}; records in eval/runs/{run_id}/ (raw/ gitignored)"
    )
    return 1 if outcome.stopped else 0


def write_records(
    folder: Path,
    facts: Mapping[str, Any],
    executions: Sequence[Execution],
    references: Mapping[str, Reference],
    extraction: ExtractionSettings,
    guard: Guard,
    *,
    several: bool,
) -> list[str]:
    """Scores the executions and writes run.json, scores.json and report.md, for a run and for a rescore alike
    (evals/rescore.py); returns the report. A plan of several runs gets S-37's statistics and Q4 (a)'s marks; one run
    keeps S-04's report; one that tests a prompt's version against another gets its verdict (evals/ab.py)."""
    scores = [score_execution(e, references[e.item_run.item], extraction=extraction) for e in executions]
    summaries = summarize(scores)
    stats = build(scores, executions, summaries) if several else None
    marks = stats.marks if stats is not None else beaten(summaries)
    proposals = timeout_proposals(scores, max_tokens=MAX_TOKENS)
    report = render(facts, summaries, marks, proposals, facts["photos"], scores, stats, compare_versions(scores))
    guard.write(folder / "run.json", json.dumps(facts, ensure_ascii=False, indent=1) + "\n")
    guard.write(folder / "scores.json", json.dumps([dataclasses.asdict(score) for score in scores], indent=1) + "\n")
    guard.write(folder / "report.md", "\n".join(report) + "\n")
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m evals.run", description="S-04's smoke, S-37's full run or a named plan: dry, or paid."
    )
    plans = ("smoke", "full", "named", "follow-up")
    parser.add_argument("--plan", choices=plans, default="smoke", help="the smoke by default")
    parser.add_argument("--step", help="a named plan's step, such as S-14, or a follow-up's, S-15")
    parser.add_argument("--items", type=_names, help="a named plan's items, separated by commas")
    parser.add_argument("--setups", type=_names, help="a named plan's setups by name, separated by commas")
    parser.add_argument("--runs", type=int, help="a named plan's runs of each item on each setup (1)")
    parser.add_argument("--dataset", help="a named plan's dataset, ds@v2 (the default) or ds@v2.1")
    parser.add_argument(
        "--seed", type=int, required=True, help="the order's seed (§3.4); a paid run repeats its dry run's"
    )
    parser.add_argument("--confirm", help="the plan id the same seed's dry run printed; without it nothing is called")
    args = parser.parse_args(argv)
    dataset = REPO / "eval"
    kind = FULL if args.plan == "full" else SMOKE
    if args.plan == "follow-up":
        if args.step != "S-15":  # the one step whose rules ask for more runs
            parser.error("--plan follow-up belongs to --step S-15")
        try:
            due = follow_up(dataset / "runs", args.step)
        except StoredError as error:
            parser.error(str(error))
        if due is None:
            print("nothing more is to be run: the owner's blind sitting comes next")
            return 0
        kind = due
    elif args.plan == "named":
        try:
            runs = 1 if args.runs is None else args.runs
            kind = named_plan(args.step or "", args.items or (), args.setups or (), runs, args.dataset or DS_V2)
        except PlanError as error:
            parser.error(str(error))
    elif any(value is not None for value in (args.step, args.items, args.setups, args.runs, args.dataset)):
        parser.error("--step, --items, --setups, --runs and --dataset belong to --plan named")
    env_file = BACKEND / ".env" if args.confirm else None  # a dry run never loads backend/.env (R-11)
    try:
        settings = load_settings(BACKEND / "settings.toml", env_file, os.environ)
    except SettingsError as error:  # each problem names a setting, never a value (R-23)
        print("CONFIG_INVALID:", "; ".join(error.problems))
        return 2
    return asyncio.run(
        run_plan(settings, kind, dataset=dataset, runs=dataset / "runs", seed=args.seed, confirm=args.confirm)
    )


def _names(text: str) -> tuple[str, ...]:
    return tuple(name.strip() for name in text.split(",") if name.strip())


if __name__ == "__main__":
    sys.exit(main())
