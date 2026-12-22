"""
evals/rescore.py — a stored run scored again, without a call (CLAUDE_V3 §3.1 and §3.5; the S-12 spec's Harness item:
AC-12; S-14's AC-4), in backend/, on the Mac that keeps the run's raw/ folder (R-10):

  .venv/bin/python -X warn_default_encoding -m evals.rescore --run <run id> --dataset ds@v2

for S-37's run on ds@v2, for a metric's new version, for ds@v2.1 after S-15's adjudication. The stored run.json and
raw/results.jsonl are read, never written; the scores go to a new folder, <step>-rescore-<UTC time>, as run.json,
scores.json and report.md, numbers only. Refused, naming what differs, never a value: a photo the run sent that is not
the dataset's (ds@v2's by its manifest), results that are not the record's one to one, a run an abort ended (§3.4:
nothing from it is scored).

An output is scored by the rules as they stand now (R-18): the stored parts composed again, each stored page's flags
and outcome set again and the abstract composed from them, so a later field contract or flag rule is scored on the
same calls. How many executions that changes is printed and kept (none while the rules are the run's own).
"""

import argparse
import dataclasses
import hashlib
import json
import re
import sys
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from pydantic import TypeAdapter, ValidationError

from evals.dataset import DatasetError, load_dataset
from evals.named import SETUPS
from evals.references import DS_V1, DS_V2, Reference
from evals.run import BACKEND, REPO, Guard, write_records
from evals.runner import ARM, Execution, ItemRun, calls_of
from evals.scoring import METRICS
from libtool.extraction.compose import compose_abstract, compose_metadata
from libtool.extraction.flags import is_suspect, page_flags
from libtool.extraction.language import Language
from libtool.extraction.service import AbstractOutcome, ComponentOutcome, ItemResult, PageOutcome, ResultCode
from libtool.extraction.settings import ExtractionSettings, FlagSettings
from libtool.settings import load_settings

_RESULT = TypeAdapter(ItemResult)
_SETUPS = SETUPS | {ARM.name: ARM}
_SAME = ("item", "setup", "variant", "repeat", "repeated")  # what a results line and its execution's record share
_NOT_COMPOSED: tuple[ComponentOutcome, ...] = ("failed", "suspect")  # an abstract's outcome by its worst page


class RescoreError(ValueError):
    """The stored run is not one that can be scored again; names a line or a photo, never a value."""


def rescore(
    runs: Path,
    root: Path,
    run_id: str,
    dataset: str,
    extraction: ExtractionSettings,
    *,
    step: str = "S-12",
    emit: Callable[[str], None] = print,
) -> Path:
    """The new folder; raises RescoreError or DatasetError before it exists."""
    source = runs / run_id
    if not (source / "run.json").is_file() or not (source / "raw" / "results.jsonl").is_file():
        raise RescoreError(f"{run_id}: no run.json with raw/results.jsonl here")
    record = {"runs": 1} | json.loads((source / "run.json").read_text(encoding="utf-8"))  # S-04's names no runs
    if str(record["stopped"] or "").startswith("abort"):
        raise RescoreError(f"{run_id}: an abort ended it, so nothing from it is scored (§3.4)")
    stored = stored_executions(source, record)
    loaded = load_dataset(root, dataset, record["items"])
    _check_photos(stored, loaded.photo_sha256)
    executions = [recomposed(e, loaded.references[e.item_run.item], extraction) for e in stored]
    pairs = list(zip(executions, stored, strict=True))
    changed = sum(now.result != before.result for now, before in pairs)
    abstracts = sum(now.result.abstract != before.result.abstract for now, before in pairs)
    started = datetime.now(UTC)
    name = f"{step.lower().replace('-', '')}-rescore-{started:%Y%m%dT%H%M%SZ}"
    facts = {
        "run_id": name,
        "step": step,
        "plan_kind": "rescore",
        "runs": record["runs"],
        "dataset": dataset,
        "metrics": METRICS,
        "started_utc": started.isoformat(),
        "source_run": run_id,
        "source_dataset": record["dataset"],
        "source_sha256": {
            path: hashlib.sha256((source / path).read_bytes()).hexdigest() for path in ("run.json", "raw/results.jsonl")
        },
        "recomposed_differently": changed,
        "abstracts_changed": abstracts,
        "seed": record["seed"],
        "items": record["items"],
        "max_tokens": record["max_tokens"],
        "spent_micro_usd": 0,
        "stopped": record["stopped"],
        "prompts": record["prompts"],
        "references": {item: reference.sha256 for item, reference in loaded.references.items()},
        "photos": record["photos"],
    }
    guard = Guard("", emit)  # no key is loaded here; the search for anything shaped like one stays (R-11)
    folder = runs / name
    folder.mkdir()
    several = record["runs"] > 1
    for line in write_records(folder, facts, executions, loaded.references, extraction, guard, several=several):
        guard.line(line)
    guard.line(
        f"rescore {name}: {len(executions)} stored executions of {run_id} on {dataset}, no call made; composed or "
        f"flagged otherwise than the run stored them: {changed} (abstract {abstracts}, metadata {changed - abstracts})"
    )
    return folder


def stored_executions(source: Path, record: dict[str, Any]) -> list[Execution]:
    """raw/results.jsonl as the runner's executions, each line checked against its execution's record and rebuilt
    exactly: what it holds, written out again, is the line. A run without repeats' numbers (S-04's) is run 1."""
    executions = []
    with (source / "raw" / "results.jsonl").open(encoding="utf-8") as lines:
        entries = [{"repeat": 1} | json.loads(line) for line in lines]
    recorded = [{"repeat": 1} | facts for facts in record["executions"]]
    if len(entries) != len(recorded):
        raise RescoreError(f"{len(entries)} results for {len(recorded)} recorded executions")
    for number, (entry, facts) in enumerate(zip(entries, recorded, strict=True), start=1):
        if any(entry[key] != facts[key] for key in _SAME):
            raise RescoreError(f"result {number} is not the execution the record names there")
        result = _rebuilt(entry["result"])
        if result is None:
            raise RescoreError(f"result {number} does not read back as it was stored")
        run = ItemRun(entry["item"], _SETUPS[entry["setup"]], entry["variant"], entry["repeat"])
        executions.append(Execution(run, result, facts["verdict"], entry["repeated"], facts["seconds"]))
    return executions


def _rebuilt(stored: Any) -> ItemResult | None:
    """The result as the service returned it; None for one that does not read back as it was stored."""
    try:
        result = _RESULT.validate_python(stored)
    except ValidationError:  # its own text would quote the stored values (R-10)
        return None
    return result if _reads_back(stored, json.loads(json.dumps(dataclasses.asdict(result)))) else None


def _reads_back(stored: Any, again: Any) -> bool:
    """`again` is what was stored, with nothing beside it but fields newer than the run, each empty."""
    if isinstance(stored, dict) and isinstance(again, dict):
        return stored.keys() <= again.keys() and all(
            _reads_back(stored[key], value) if key in stored else value is None for key, value in again.items()
        )
    if isinstance(stored, list) and isinstance(again, list):
        return len(stored) == len(again) and all(map(_reads_back, stored, again, strict=True))
    return bool(stored == again)


def _check_photos(executions: Sequence[Execution], photo_sha256: Any) -> None:
    known: dict[str, set[str]] = {}
    for name, sha256 in photo_sha256.items():
        known.setdefault(name.split("/")[0], set()).add(sha256)
    other = {
        f"{execution.item_run.item}: a {image.role} photo that is not the dataset's"
        for execution in executions
        for call in calls_of(execution.result)
        for image in call.images
        if image.source_sha256 not in known.get(execution.item_run.item, set())
    }
    if other:
        raise RescoreError("; ".join(sorted(other)))


def recomposed(execution: Execution, reference: Reference, extraction: ExtractionSettings) -> Execution:
    """The execution with its result by the current rules, applied to the stored outputs as service.py applies them to
    a call's (tested equal to its result). The abstract is composed in the language the runner passed in, the
    reference's. The verdict stays: §3.4 reads it from the calls alone."""
    metadata, abstract = execution.result.metadata, execution.result.abstract
    if metadata is not None and metadata.parts is not None:
        metadata = dataclasses.replace(metadata, result=compose_metadata(metadata.parts, extraction=extraction))
    if abstract is not None:
        abstract = _abstract(abstract, reference.template, extraction)
    return dataclasses.replace(execution, result=ItemResult(metadata, abstract))


def _abstract(stored: AbstractOutcome, language: Language | None, extraction: ExtractionSettings) -> AbstractOutcome:
    pages = tuple(_flagged(page, extraction.flags) for page in stored.pages)
    outcomes = {page.outcome for page in pages}
    for outcome in _NOT_COMPOSED:
        if outcome in outcomes:
            return AbstractOutcome(outcome, pages, None)
    clean = {page.index: page.page for page in pages if page.page is not None}
    return AbstractOutcome("ok", pages, compose_abstract(clean, language, extraction=extraction))


def _flagged(page: PageOutcome, rules: FlagSettings) -> PageOutcome:
    """The page with its flags and outcome set again; a failed call read nothing to flag."""
    if page.page is None:
        return page
    flags = tuple(page_flags(page.index, page.page, rules=rules))
    if is_suspect(flags):
        return dataclasses.replace(page, outcome="suspect", code=ResultCode.OUTPUT_SUSPECT, flags=flags)
    return dataclasses.replace(page, outcome="ok", code=None, flags=flags)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evals.rescore", description="Score a stored run without a call.")
    parser.add_argument("--run", required=True, help="the stored run's id, a folder of eval/runs/")
    parser.add_argument("--dataset", choices=(DS_V1, DS_V2), default=DS_V2)
    parser.add_argument("--step", default="S-12", help="the step the new run's id names")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"S-\d{2}", args.step) or not re.fullmatch(r"[\w-]+", args.run):
        parser.error("--step is a step such as S-12, --run a run's id")
    extraction = load_settings(BACKEND / "settings.toml", None, {}).extraction  # the committed file alone (R-11)
    try:
        rescore(REPO / "eval" / "runs", REPO / "eval", args.run, args.dataset, extraction, step=args.step)
    except (RescoreError, DatasetError) as error:
        print(f"rescore: refused: {error}; nothing written")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
