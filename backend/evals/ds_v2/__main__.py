"""
evals/ds_v2/__main__.py — the ds@v2 kit's commands (CLAUDE_V3 §9 S-12), in backend/, on the owner's Mac, never CI:

  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 prepare   writes the new eval/local/ds-v2/ (round 1)
  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 check     both sessions' drafts and guard logs, and I-59:
                                                                     each session's transcript against its guard log
  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 compare   the comparison, once `check` passes (round 2)
  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 sample    the 3 sample pages, once `check` passes (round 2)
  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 serve     the comparison page on http://127.0.0.1:8765/
  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 classify  the units the bulk acceptance takes (class A, by
                                                                     rule) and those the owner decides (class B)
  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 reopen U  each unit named, open again on the page, by a
                                                                     line added to decisions.jsonl (S-14)
  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 write     ds@v2 from the decisions, once `check` passes and
                                                                     nothing is open (round 3); --dry-run: counts only;
                                                                     --version ds@v2.1: ds@v2 with what the owner
                                                                     decided otherwise since, or nothing (S-14)

Every line printed is a count, an id, a path or a file name, never a value (R-10). Settings come from the committed
settings.toml alone: backend/.env is never read (R-11), since nothing here needs the key or calls a provider (R-19).
"""

import argparse
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from evals.dataset import MANIFESTS, REFERENCES, load_dataset, sha256_of
from evals.ds_v2 import bulk
from evals.ds_v2.compare import build, load_comparison, summary, write_comparison
from evals.ds_v2.decisions import DECISIONS_NAME, DecisionError, State, append_decisions, read_decisions
from evals.ds_v2.drafts import check
from evals.ds_v2.page import serve
from evals.ds_v2.prepare import PrepareError, prepare
from evals.ds_v2.prepare import summary as prepare_summary
from evals.ds_v2.sample import SAMPLE_NAME, SampleError, load_sample, take_sample
from evals.ds_v2.transcripts import check_transcripts, default_projects
from evals.ds_v2.write import compose, write
from evals.local_page import DEFAULT_PORT
from evals.references import DS_V2, DS_V2_1
from libtool.settings import load_settings

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent
COMMANDS = {
    "prepare": "write eval/local/ds-v2/ for the two drafting sessions",
    "check": "check both sessions' drafts, guard logs and transcripts (I-59)",
    "compare": "compare the two drafts (and ds@v1 for the metadata) into eval/local/ds-v2/comparison.json",
    "sample": "draw the 3 pages the owner reads in full",
    "serve": "serve the comparison page on 127.0.0.1",
    "classify": "count the units the bulk acceptance takes and those the owner decides (ids only)",
    "reopen": "open decided units again, each by a line added to decisions.jsonl",
    "write": "write eval/ds-v2/ and eval/manifest.json, or eval/ds-v2.1/, from the decisions, new files only",
}


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evals.ds_v2", description="The S-12 kit that makes ds@v2.")
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in COMMANDS.items():
        sub = commands.add_parser(name, help=text)
        sub.add_argument("--local", type=Path, default=REPO / "eval" / "local" / "ds-v2", help=argparse.SUPPRESS)
        sub.add_argument("--repo", type=Path, default=REPO, help=argparse.SUPPRESS)
        sub.add_argument("--dataset", type=Path, default=REPO / "eval", help=argparse.SUPPRESS)
        sub.add_argument("--projects", type=Path, default=default_projects(), help=argparse.SUPPRESS)
        if name == "serve":
            sub.add_argument("--port", type=int, default=DEFAULT_PORT, help="the port on 127.0.0.1 (8765)")
        if name == "reopen":
            sub.add_argument("units", nargs="+", metavar="unit", help="a unit's id; a full read's is <page>/page")
        if name == "write":
            sub.add_argument("--dry-run", action="store_true", help="the counts and the problems; write nothing")
            sub.add_argument("--version", choices=(DS_V2, DS_V2_1), default=DS_V2, help="ds@v2.1 corrects ds@v2")
    args = parser.parse_args(argv)
    if args.command == "prepare":
        images = load_settings(BACKEND / "settings.toml", None, {}).images
        python = Path(sys.executable).absolute()
        try:
            prepared = prepare(args.dataset, args.local, repo=args.repo, python=python, settings=images)
        except PrepareError as error:
            print(f"prepare: refused: {error}")
            return 1
        for line in prepare_summary(prepared, args.local):
            print(line)
        return 0
    if args.command == "serve":
        return serve(args.local, args.port, sys.stdout)
    if args.command == "classify":
        return _classify(args.local)
    if args.command == "reopen":
        return _reopen(args.local, args.units)
    passed = _check(args)
    if args.command == "check":
        return 0 if passed else 1
    if not passed:
        print(f"{args.command}: refused: `check` must pass first")
        return 1
    if args.command == "sample":
        try:
            sample = take_sample(args.local)
        except SampleError as error:
            print(f"sample: refused: {error}")
            return 1
        print(f"sample: seed {sample.seed[:16]}… (the two drafts' SHA-256); pages {', '.join(sample.pages)}")
        return 0
    return _write(args) if args.command == "write" else _compare(args)


def _check(args: argparse.Namespace) -> bool:
    result = check(args.local, args.repo)
    transcripts = check_transcripts(args.local, args.repo, args.projects)
    for line in (*result.lines, *transcripts.lines):
        print(line)
    problems = (*result.problems, *transcripts.problems)
    for problem in problems:
        print(f"problem: {problem}")
    print("check: PASS" if not problems else f"check: FAIL, {len(problems)} problems")
    return not problems


def _write(args: argparse.Namespace) -> int:
    """The dataset composed and checked whole, then written and read back through its manifest; a dry run, and a ds@v2.1
    that would change nothing, write nothing."""
    if not _compared(args.local):
        print("write: refused: run compare and sample first")
        return 1
    extraction = load_settings(BACKEND / "settings.toml", None, {}).extraction
    composed = compose(args.local, args.dataset, extraction, args.version)
    for line in composed.lines:
        print(f"write: {line}")
    for problem in composed.problems:
        print(f"problem: {problem}")
    if composed.problems:
        print(f"write: refused, {len(composed.problems)} problem(s); nothing written")
        return 1
    if not composed.files:
        print(f"write: {args.version} is not needed: no reference differs from {DS_V2}'s; nothing written")
        return 0
    if args.dry_run:
        print(f"write: dry run, no problem: {len(composed.files)} files would be written; nothing written")
        return 0
    write(composed, args.dataset)
    manifest = MANIFESTS[args.version]
    items = sorted(Path(name).parts[1] for name in composed.files if name != manifest)
    load_dataset(args.dataset, args.version, items)  # as the eval reads it: every file against the manifest
    print(
        f"write: {len(items)} references in eval/{REFERENCES[args.version]}/ and eval/{manifest}, SHA-256 "
        f"{sha256_of(args.dataset / manifest)[:16]}…, read back through it"
    )
    return 0


def _compared(local: Path) -> bool:
    return (local / "comparison.json").is_file() and (local / SAMPLE_NAME).is_file()


def _classify(local: Path) -> int:
    """bulk.py's classes on the comparison and the decisions as they stand; it reads, never writes."""
    if not _compared(local):
        print("classify: refused: run compare and sample first")
        return 1
    comparison, sha256 = load_comparison(local)
    decisions, _ = read_decisions(local / DECISIONS_NAME)
    for line in bulk.summary(State(comparison, sha256, decisions, load_sample(local).pages)):
        print(f"classify: {line}")
    return 0


def _reopen(local: Path, units: Sequence[str]) -> int:
    """Every unit named opens again, or none does; nothing in decisions.jsonl is rewritten. Ids and counts only."""
    if not _compared(local):
        print("reopen: refused: run compare and sample first")
        return 1
    path, sample = local / DECISIONS_NAME, load_sample(local).pages
    comparison, sha256 = load_comparison(local)
    before, _ = read_decisions(path)
    now = datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")  # as the page writes it
    try:
        lines = State(comparison, sha256, before, sample).reopen(units, now)
    except DecisionError as error:
        print(f"reopen: refused: {error}; nothing written")
        return 1
    append_decisions(path, lines)
    after, _ = read_decisions(path)
    still = len(State(comparison, sha256, after, sample).open_units())
    print(f"reopen: {', '.join(units)}")
    print(
        f"reopen: {len(units)} units open again; {len(before)} lines before, {len(after)} now, none rewritten; units "
        f"open in all: {still}"
    )
    return 0


def _compare(args: argparse.Namespace) -> int:
    extraction = load_settings(BACKEND / "settings.toml", None, {}).extraction
    previous = load_comparison(args.local)[1] if (args.local / "comparison.json").is_file() else None
    sha256 = write_comparison(args.local, build(args.local, args.dataset, extraction))
    for line in summary(load_comparison(args.local)[0]):
        print(line)
    decisions, _ = read_decisions(args.local / DECISIONS_NAME)
    stale = sum(1 for decision in decisions if decision.comparison != sha256)
    same = "the same as before" if previous == sha256 else "new" if previous is None else "CHANGED"
    print(
        f"compare: eval/local/ds-v2/comparison.json written, SHA-256 {sha256[:16]}… ({same}); stale decisions {stale}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
