"""
evals/decision/__main__.py — S-15's scoring command (CLAUDE_V3 §3.4; the S-15 spec, AC-1, AC-5 and AC-11), in backend/,
on the Mac that keeps the runs' raw/ folders; it makes no call and needs no key:

  .venv/bin/python -X warn_default_encoding -m evals.decision --step S-15
  .venv/bin/python -X warn_default_encoding -m evals.decision --masked <run id>

The first scores a step's finished blind runs once the owner's sitting is over, and refuses before that without opening
one stored output (evals/sitting/settle.py). It writes run.json, scores.json and report.md into each run's folder, as
any run has them, and the decision into a new <step>-decision-<UTC time>. What decides is ds@v2 as the sitting leaves
it, for every setup and for V2 alike; whenever that is not plain ds@v2, ds@v2's own results stand beside it. The second
takes the whole decision through a run that was scored long ago, its setups and models under random codes, and prints
counts alone: it tests the code on real outputs and says nothing of which setup did what. Numbers, setup names and item
numbers only (R-10).
"""

import argparse
import dataclasses
import hashlib
import json
import re
import secrets
import sys
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

from evals.baseline import Baseline, score_v2
from evals.dataset import DatasetError, load_dataset
from evals.decision.extras import either_readings, either_way, subtitles
from evals.decision.parts import Side, side_of
from evals.decision.readings import TITLE_PARTS, Sitting, Truth
from evals.decision.report import decision_report, name_of
from evals.decision.verdict import Verdict, weigh
from evals.ds_v2.spans import draft_spans
from evals.followups import owed, stored
from evals.records import Guard
from evals.references import DS_V2, Reference
from evals.rescore import RescoreError, recomposed, stored_executions
from evals.run import BACKEND, REPO, write_records
from evals.runner import TITLE_PAGE_ALONE
from evals.scoring import METADATA_BURDEN, METRICS
from evals.sitting import SittingError
from evals.sitting.settle import settled
from evals.stored import RESULTS_NAME, StoredError, read_executions, record_of
from libtool.extraction.settings import ExtractionSettings
from libtool.settings import load_settings


class DecisionError(ValueError):
    """What keeps the runs from being scored; names a run or a step, never a value."""


def score(
    runs: Path,
    root: Path,
    step: str,
    extraction: ExtractionSettings,
    sitting: Sitting,
    *,
    emit: Callable[[str], None] = print,
) -> Path:
    """The decision's new folder; `sitting` is what evals/sitting/settle.py gives once every card has an answer."""
    found = stored(runs, step)
    if owed(found.parts) is not None:
        raise DecisionError(f"{step} has runs still to be made (definitions 4 and 5): --plan follow-up")
    plain = Sitting(DS_V2, sitting.cleared)
    truths = {one.label: _truth(root, found.items, one) for one in (sitting, plain)}  # the one that decides first
    verdicts = [
        weigh(
            name,
            found.executions,
            truth,
            _v2(root, truth, extraction),
            extraction,
            cleared=sitting.cleared,
            crashed=found.crashed,
        )
        for name, truth in truths.items()
    ]
    guard = Guard("", emit)  # no key is loaded here; the search for anything shaped like one stays (R-11)
    for name in found.run_ids:
        if not (runs / name / "run.json").exists():  # written once: a later scoring leaves a run's record as it is
            record, own = record_of(runs / name), read_executions(runs / name)
            write_records(runs / name, record, own, truths[DS_V2].references, extraction, guard, several=True)
    started = datetime.now(UTC)
    run_id = f"{step.lower().replace('-', '')}-decision-{started:%Y%m%dT%H%M%SZ}"
    facts = {
        "run_id": run_id,
        "step": step,
        "plan_kind": "decision",
        "datasets": list(truths),
        "metrics": METRICS | {"title_parts": TITLE_PARTS},
        "started_utc": started.isoformat(),
        "source_runs": {name: _sha256(runs / name / "raw" / RESULTS_NAME) for name in found.run_ids},
        "references": {name: {i: r.sha256 for i, r in truth.references.items()} for name, truth in truths.items()},
        "cleared": [dataclasses.asdict(event) for event in sorted(sitting.cleared, key=repr)],
        "sitting": dict(sitting.made_from),
    }
    printed = {name: truth.subtitles for name, truth in truths.items()}
    lines = decision_report(verdicts, printed, found.run_ids, sitting.lines)
    folder = runs / run_id
    folder.mkdir()
    guard.write(folder / "run.json", json.dumps(facts, ensure_ascii=False, indent=1) + "\n")
    guard.write(folder / "scores.json", json.dumps([_numbers(verdict) for verdict in verdicts], indent=1) + "\n")
    guard.write(folder / "report.md", "\n".join(lines) + "\n")
    for line in lines:
        guard.line(line)
    return folder


def masked(
    runs: Path, root: Path, run_id: str, extraction: ExtractionSettings, *, emit: Callable[[str], None] = print
) -> None:
    """The whole decision on a run scored before, its cover variant and pages alone, under random codes: counts only."""
    source = runs / run_id
    record = record_of(source) if (source / "run.json").is_file() else {}
    if not record or record["stopped"]:
        raise DecisionError(f"{run_id}: not a finished run with a run.json, so not one that was scored before")
    truth = _truth(root, record["items"], Sitting(DS_V2))
    executions = [
        recomposed(execution, truth.references[execution.item_run.item], extraction)
        for execution in stored_executions(source, record)
        if execution.item_run.variant != TITLE_PAGE_ALONE
    ]
    setups = {execution.item_run.setup for execution in executions}
    models = {setup.model: secrets.token_hex(4) for setup in setups}
    codes = {
        setup.name: dataclasses.replace(side_of(setup), name=secrets.token_hex(4), model=models[setup.model])
        for setup in setups
    }
    verdict = weigh(DS_V2, executions, truth, _v2(root, truth, extraction), extraction, sides=codes)
    report = decision_report([verdict], {DS_V2: truth.subtitles}, [run_id])
    for line in _counts(verdict, codes, run_id, len(report)):
        emit(line)


def _counts(verdict: Verdict, codes: Mapping[str, Side], run_id: str, report: int) -> list[str]:
    read, parts = list(verdict.read.values()), list(verdict.found.first.values())
    typed = [reading.fields[name] for reading in read if "title" in reading.fields for name in METADATA_BURDEN]
    language = [reading.fields["language"] for reading in read if "language" in reading.fields]
    pages = [page for reading in read for page in reading.pages]
    states = [part.state for part in parts]
    return [
        f"{run_id} on {verdict.dataset}, {len(codes)} setups under random codes: {len(parts)} item-runs, "
        f"{len(verdict.entries)} pairings; no call, and nothing here names a setup",
        f"fields: {len(typed)} field-runs, lenient {sum(lenient for lenient, _ in typed)}, strict "
        f"{sum(strict for _, strict in typed)}; language {sum(lenient for lenient, _ in language)} of {len(language)}; "
        f"edits {sum(reading.burden for reading in read if not reading.pages)}",
        f"pages: {len(pages)} page-runs, edits {sum(page.edits for page in pages)}, broken "
        f"{sum(bool(page.broken) for page in pages)}",
        f"item-runs of a setup with a wrong year, an invented value or a label: {sum(bool(r.events) for r in read)}; "
        f"failed {states.count('failed')}, lost {states.count('lost')}",
        f"the decision ran to its end: {sum(entry.passed for entry in verdict.entries)} pairings pass their gates, "
        f"{report} report lines were made and none is printed",
    ]


def _truth(root: Path, items: Sequence[str], sitting: Sitting) -> Truth:
    before = load_dataset(root, DS_V2, items).references  # the words that spans and changes are told by
    references = load_dataset(root, sitting.dataset, items).references
    spans = draft_spans(root / "local" / "ds-v2", before)
    drafts = either_way({page: tuple(own.values()) for page, own in spans.items()}, references, before, sitting.made)
    accepted = either_way(sitting.accepted, references, before, sitting.made)
    return Truth(references, subtitles(root, sitting.dataset, items), either_readings(drafts), accepted)


def _v2(root: Path, truth: Truth, extraction: ExtractionSettings) -> Baseline:
    """V2 on the same references; where the sitting accepts more than one reading, on the one nearest to V2's pages."""

    def score(references: Mapping[str, Reference]) -> Baseline:
        return score_v2(outputs, references, deciding_share=extraction.language_deciding_share)

    items = truth.references
    outputs = {i: json.loads((root / i / "actual" / "ocr.json").read_text(encoding="utf-8")) for i in items}
    nearest = {
        item: min(ways, key=lambda way: sum(page.score.edits for page in score({way.item: way}).pages))
        for item, ways in truth.accepted.items()
    }
    return score({**items, **nearest})


def _numbers(verdict: Verdict) -> dict[str, object]:
    """The verdict as scores.json keeps it."""
    choices = {"pick": verdict.choice, "r55": verdict.r55, "r19": verdict.r19, "either": verdict.either}
    return {
        "dataset": verdict.dataset,
        "picks": {name: [name_of(entry.pairing) for entry in choice.left] for name, choice in choices.items()},
        "left_out": {
            item: [name_of(entry.pairing) for entry in choice.left] for item, choice in verdict.left_out.items()
        },
        "pairings": [
            {
                "pairing": name_of(entry.pairing),
                "passes": entry.passed,
                "gates": {gate.name: [gate.passed, gate.numbers] for gate in verdict.gates[entry.pairing]},
                "burden": float(entry.burden),
                "critical": entry.critical,
                "stable": entry.stable,
                "p50_s": entry.p50,
                "cost_micro_usd": float(entry.cost),
                "items": {
                    item: [float(row.burden), float(row.either), row.critical, row.agrees]
                    for item, row in entry.rows.items()
                },
            }
            for entry in verdict.entries
        ],
    }


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evals.decision", description="Score S-15's runs and choose.")
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--step", help="the step whose finished blind runs are scored, S-15")
    which.add_argument("--masked", help="a run scored before, taken through the decision under random codes")
    args = parser.parse_args(argv)
    if not re.fullmatch(r"S-\d{2}", args.step or "S-15") or not re.fullmatch(r"[\w-]+", args.masked or "run"):
        parser.error("--step is a step such as S-15, --masked a run's id")
    extraction = load_settings(BACKEND / "settings.toml", None, {}).extraction  # the committed file alone (R-11)
    root = REPO / "eval"
    try:
        if args.masked:
            masked(root / "runs", root, args.masked, extraction)
        else:
            sitting = settled(root / "runs", root, args.step, extraction)
            score(root / "runs", root, args.step, extraction, sitting)
    except (DecisionError, SittingError, StoredError, RescoreError, DatasetError) as error:
        print(f"decision: refused: {error}; nothing written")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
