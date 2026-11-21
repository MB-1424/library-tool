"""
evals/ds_v2/__main__.py — the ds@v2 kit's commands (CLAUDE_V3 §9 S-12), in backend/, on the owner's Mac, never CI:

  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 prepare   writes the new eval/local/ds-v2/ (round 1)
  .venv/bin/python -X warn_default_encoding -m evals.ds_v2 check     checks both sessions' drafts and guard logs

Rounds 2 and 3 add compare, sample, serve and write. Every line printed is a count, a path or a file name, never a
value (R-10). Settings come from the committed settings.toml alone: backend/.env is never read (R-11), since nothing
here needs the key or calls a provider (R-19).
"""

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from evals.ds_v2.drafts import check
from evals.ds_v2.prepare import PrepareError, prepare, summary
from libtool.settings import load_settings

BACKEND = Path(__file__).resolve().parents[2]
REPO = BACKEND.parent


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evals.ds_v2", description="The S-12 kit that makes ds@v2.")
    commands = parser.add_subparsers(dest="command", required=True)
    prepare_parser = commands.add_parser("prepare", help="write eval/local/ds-v2/ for the two drafting sessions")
    check_parser = commands.add_parser("check", help="check both sessions' drafts and guard logs")
    for sub in (prepare_parser, check_parser):
        sub.add_argument("--local", type=Path, default=REPO / "eval" / "local" / "ds-v2", help=argparse.SUPPRESS)
        sub.add_argument("--repo", type=Path, default=REPO, help=argparse.SUPPRESS)
    prepare_parser.add_argument("--dataset", type=Path, default=REPO / "eval", help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    if args.command == "prepare":
        images = load_settings(BACKEND / "settings.toml", None, {}).images
        python = Path(sys.executable).absolute()
        try:
            prepared = prepare(args.dataset, args.local, repo=args.repo, python=python, settings=images)
        except PrepareError as error:
            print(f"prepare: refused: {error}")
            return 1
        for line in summary(prepared, args.local):
            print(line)
        return 0
    result = check(args.local, args.repo)
    for line in result.lines:
        print(line)
    for problem in result.problems:
        print(f"problem: {problem}")
    print("check: PASS" if not result.problems else f"check: FAIL, {len(result.problems)} problems")
    return 0 if not result.problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
