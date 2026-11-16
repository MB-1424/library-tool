"""
evals/run.py — S-04's run command (the S-04 spec; Q1 to Q14 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r33]), in backend/:

  .venv/bin/python -X warn_default_encoding -m evals.run --seed <n>                      a dry run: the plan, no call
  .venv/bin/python -X warn_default_encoding -m evals.run --seed <n> --confirm <plan id>  the paid smoke

A dry run prints the plan, its expected cost, its ceiling and its id, and makes no call; it never loads backend/.env.
The paid smoke (round 3: the owner's Mac, after the §3.4 Console check, never CI; R-19) runs only when --confirm names
the id that the same seed's dry run printed, takes the key from the app's settings (R-11) and stops at the $10 cap. It
writes eval/runs/<run_id>/ with run.json, scores.json and report.md (numbers only, committed) and raw/ (gitignored,
R-10: every result with its values, and the log), each file opened new and never overwritten (§3.5). Every line
printed and every file written is searched first for the key and for anything shaped like an `sk-` key; on a hit the
run stops, nothing more is printed or written, and the exit code is 3.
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

import httpx2

from evals.records import execution_facts, photo_facts
from evals.references import DATASET
from evals.render import render
from evals.report import beaten, score_execution, summarize, timeout_proposals
from evals.runner import (
    ABSTRACT_SETUPS,
    ARM,
    MAX_TOKENS,
    METADATA_SETUPS,
    PAGES,
    RUN_CAP_MICRO_USD,
    SMOKE_ITEMS,
    Costs,
    Execution,
    ItemRun,
    PreparedItem,
    execute,
    ordered,
    plan_costs,
    plan_id,
    prepare,
    smoke_plan,
)
from libtool.extraction.prompts import load_prompt
from libtool.observability.logs import configure_logging, reset_logging
from libtool.provider.adapter import Adapter
from libtool.provider.client import build_client
from libtool.settings import PriceTable, Settings, SettingsError, load_settings
from scripts.live_check import holds_no_key

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent


class KeyInOutput(Exception):
    """A line or file about to leave the run holds the key or something shaped like one."""


class Guard:
    """The key search in front of every printed line and written file (R-11)."""

    def __init__(self, key: str, emit: Callable[[str], None]) -> None:
        self._key, self._emit = key, emit

    def check(self, text: str) -> str:
        if not holds_no_key(text, self._key):
            raise KeyInOutput
        return text

    def line(self, text: str) -> None:
        self._emit(self.check(text))

    def write(self, path: Path, text: str) -> None:
        with path.open("x", encoding="utf-8") as file:  # a run's file is never overwritten (§3.5)
            file.write(self.check(text))


async def smoke(
    settings: Settings,
    *,
    dataset: Path,
    runs: Path,
    seed: int,
    confirm: str | None,
    items: Sequence[str] = SMOKE_ITEMS,
    cap_micro_usd: int = RUN_CAP_MICRO_USD,
    transport: httpx2.AsyncBaseTransport | None = None,
    environ: Mapping[str, str] | None = None,
    emit: Callable[[str], None] = print,
) -> int:
    """The dry run, or with the plan's own id in `confirm` the paid smoke: 0 done, 1 stopped by the cap or an abort, 2
    refused (a plan id that does not match, a missing key), 3 stopped by the key search."""
    key = settings.provider_api_key.get_secret_value() if settings.provider_api_key is not None else ""
    guard = Guard(key, emit)
    try:
        prepared = await prepare(dataset, items, settings.images)
        order = ordered(smoke_plan(prepared), seed)
        costs = plan_costs(order, prepared, settings.provider.prices)
        identity = plan_id(order, seed, prepared, settings.provider.prices)
        for line in plan_lines(prepared, order, seed, identity, costs, settings.provider.prices, cap_micro_usd):
            guard.line(line)
        if confirm is None:
            guard.line(
                "dry run: no call made. After the §3.4 Console check, the paid run is: .venv/bin/python -X "
                f"warn_default_encoding -m evals.run --seed {seed} --confirm {identity}"
            )
            return 0
        if confirm != identity:
            guard.line(f"--confirm {confirm} does not match this plan's id {identity}: no call made")
            return 2
        return await _paid(
            settings, prepared, order, seed, identity, costs, runs, cap_micro_usd, transport, environ, guard
        )
    except KeyInOutput:
        emit("key check: FAILED; the run stopped, and nothing more is printed or written")
        return 3


def plan_lines(
    prepared: Mapping[str, PreparedItem],
    order: Sequence[ItemRun],
    seed: int,
    identity: str,
    costs: Costs,
    prices: PriceTable,
    cap_micro_usd: int,
) -> list[str]:
    """The plan as the owner reads it before paying: numbers, items, setups and photos, never a value."""
    pages = [run for run in order if run.variant == PAGES]
    page_calls = sum(prepared[run.item].calls(run.variant) for run in pages)
    lines = [
        f"S-04 smoke plan {identity} · {DATASET} · seed {seed} · items {', '.join(prepared)}",
        f"setups: metadata {len(METADATA_SETUPS)}, each on the title page and cover and on the title page alone; "
        f"abstract {len(ABSTRACT_SETUPS)} and the arm ({ARM.name}); max_tokens {MAX_TOKENS:,}",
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
        f"expected cost ${costs.expected / 1e6:.2f} (the output per call assumed; measured only at effort low)",
        f"ceiling ${costs.ceiling / 1e6:.2f} with every call at its {MAX_TOKENS:,}-token cap, "
        f"${2 * costs.ceiling / 1e6:.2f} with every allowed second attempt",
        f"run cap ${cap_micro_usd / 1e6:.2f}: no item-run starts whose worst case could take the spend past it",
    ]


async def _paid(
    settings: Settings,
    prepared: Mapping[str, PreparedItem],
    order: Sequence[ItemRun],
    seed: int,
    identity: str,
    costs: Costs,
    runs: Path,
    cap_micro_usd: int,
    transport: httpx2.AsyncBaseTransport | None,
    environ: Mapping[str, str] | None,
    guard: Guard,
) -> int:
    started = datetime.now(UTC)
    run_id = f"s04-smoke-{started:%Y%m%dT%H%M%SZ}"
    folder = runs / run_id
    try:
        client = build_client(settings, transport=transport, environ=environ)
    except SettingsError as error:  # each problem names a setting, never a value (R-23)
        guard.line("CONFIG_INVALID: " + "; ".join(error.problems) + ": no call made")
        return 2
    log = io.StringIO()
    try:
        (folder / "raw").mkdir(parents=True)  # a new folder per run: an existing one fails here
        configure_logging(settings, stream=log)
        with (folder / "raw" / "results.jsonl").open("x", encoding="utf-8") as results:

            def record(execution: Execution) -> None:
                run = execution.item_run
                entry = {
                    "item": run.item,
                    "setup": run.setup.name,
                    "variant": run.variant,
                    "repeated": execution.repeated,
                    "result": dataclasses.asdict(execution.result),
                }
                results.write(guard.check(json.dumps(entry, ensure_ascii=False) + "\n"))
                results.flush()

            adapter = Adapter(settings, client)
            outcome = await execute(
                order, prepared, adapter, settings, cap_micro_usd=cap_micro_usd, emit=guard.line, record=record
            )
    finally:
        await client.close()
        reset_logging()
    aborted = (outcome.stopped or "").startswith("abort")
    photos = [dataclasses.asdict(photo) for photo in photo_facts(prepared)]
    share = settings.extraction.language_deciding_share
    scores = [
        score_execution(execution, prepared[execution.item_run.item].reference, deciding_share=share)
        for execution in ([] if aborted else outcome.executions)
    ]
    record_facts = {
        "run_id": run_id,
        "step": "S-04",
        "dataset": DATASET,
        "started_utc": started.isoformat(),
        "finished_utc": datetime.now(UTC).isoformat(),
        "seed": seed,
        "plan_id": identity,
        "items": list(prepared),
        "max_tokens": MAX_TOKENS,
        "cap_micro_usd": cap_micro_usd,
        "expected_micro_usd": costs.expected,
        "ceiling_micro_usd": costs.ceiling,
        "spent_micro_usd": outcome.spent_micro_usd,
        "stopped": outcome.stopped,
        "prices": {
            "verified": settings.provider.prices.verified.isoformat(),
            "source": settings.provider.prices.source,
        },
        "sdk": {"anthropic": package_metadata.version("anthropic")},
        "prompts": {name: load_prompt(name).sha256 for name in ("metadata", "abstract_page")},
        "references": {item: ready.reference.sha256 for item, ready in prepared.items()},
        "photos": photos,
        "plan": [[run.item, run.setup.name, run.variant] for run in order],
        "executions": [execution_facts(execution) for execution in outcome.executions],
    }
    summaries = summarize(scores)
    proposals = timeout_proposals(scores, max_tokens=MAX_TOKENS)
    report = render(record_facts, summaries, beaten(summaries), proposals, photos, scores)
    guard.write(folder / "run.json", json.dumps(record_facts, ensure_ascii=False, indent=1) + "\n")
    guard.write(folder / "scores.json", json.dumps([dataclasses.asdict(score) for score in scores], indent=1) + "\n")
    guard.write(folder / "report.md", "\n".join(report) + "\n")
    guard.write(folder / "raw" / "log.jsonl", log.getvalue())
    for line in report:
        guard.line(line)
    guard.line(
        f"run {run_id}: {len(outcome.executions)} executions, spent ${outcome.spent_micro_usd / 1e6:.4f}, stopped: "
        f"{outcome.stopped or 'no'}; records in eval/runs/{run_id}/ (raw/ gitignored)"
    )
    return 1 if outcome.stopped else 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evals.run", description="S-04's smoke: a dry run, or a paid run.")
    parser.add_argument(
        "--seed", type=int, required=True, help="the order's seed (§3.4); a paid run repeats its dry run's"
    )
    parser.add_argument("--confirm", help="the plan id the same seed's dry run printed; without it nothing is called")
    args = parser.parse_args(argv)
    env_file = BACKEND / ".env" if args.confirm else None  # a dry run never loads backend/.env (R-11)
    try:
        settings = load_settings(BACKEND / "settings.toml", env_file, os.environ)
    except SettingsError as error:  # each problem names a setting, never a value (R-23)
        print("CONFIG_INVALID:", "; ".join(error.problems))
        return 2
    dataset = REPO / "eval"
    return asyncio.run(smoke(settings, dataset=dataset, runs=dataset / "runs", seed=args.seed, confirm=args.confirm))


if __name__ == "__main__":
    sys.exit(main())
