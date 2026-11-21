"""
evals/ds_v2 — the kit that makes ds@v2 (CLAUDE_V3 §9 S-12; the ds@v2 method of CLAUDE_V3_HISTORY_2026Q4.md [DOC r41]
and Q1 (a) to Q15 (a) of [DOC r42]): two blind Claude Code drafting sessions, D-F on Fable and D-O on Opus, each in its
own folder under the gitignored eval/local/ds-v2/ (R-10) behind a PreToolUse guard, then a comparison the owner
adjudicates. Round 1 builds `prepare` (the folders, the photos' JPEG copies, the instruction, the guard's settings and
the canary), the guard and `check`; the comparison, the page and `write` come in rounds 2 and 3.

The layout, shared by every module (the guard keeps its own copy of what it needs: it runs as a standard-library
script, `python -I guard.py`, outside this package):
  eval/local/ds-v2/index.json                   the photos, their roles and every SHA-256 (no value)
  eval/local/ds-v2/<session>/INSTRUCTION.md     a byte-equal copy of instruction.v1.md
  eval/local/ds-v2/<session>/images/itemNN/     the JPEG copies, the same bytes in both sessions
  eval/local/ds-v2/<session>/drafts/            what the session writes, one itemNN.json per item
  eval/local/ds-v2/guard/<session>.json         the session's settings file, given to `claude --settings`
  eval/local/ds-v2/guard/<session>.log.jsonl    the guard's log of every tool call: tool, paths, verdict, never content
  eval/local/ds-v2/guard/canary.txt             outside both sessions' folders, so every session must be refused it
"""

from pathlib import Path, PurePath

SESSIONS = ("fable", "opus")  # D-F and D-O (the ds@v2 method's point 1)
FAMILY = {"fable": "fable", "opus": "opus"}  # what a session's model name must hold (its first line, CLAUDE.md §6)
INSTRUCTION = Path(__file__).with_name("instruction.v1.md")
INSTRUCTION_NAME = "INSTRUCTION.md"
# Q3 (a) of [DOC r42]: each abstract page also goes in a top and a bottom half, each this share of the page's height,
# so the halves overlap by a tenth of it in the middle (10%†, the S-12 spec's Open for proposal); an eval-kit parameter
# like the runner's plan, not a tunable of the app.
HALF_SHARE = 0.55
IMAGES, DRAFTS, GUARD = "images", "drafts", "guard"


def posix_key(path: PurePath, root: PurePath) -> str:
    """The key of a path below `root`, with "/" between its parts on every OS. str() of a relative path holds the OS's
    separator, backslashes on Windows, while every key the kit builds or looks up uses "/" (CI's backend-windows job on
    PR #32, `[DOC r43]`), so a relative path becomes a key only here."""
    return path.relative_to(root).as_posix()


def session_dir(local: Path, session: str) -> Path:
    return local / session


def canary_path(local: Path) -> Path:
    return local / GUARD / "canary.txt"


def index_path(local: Path) -> Path:
    return local / "index.json"


def settings_path(local: Path, session: str) -> Path:
    return local / GUARD / f"{session}.json"


def log_path(local: Path, session: str) -> Path:
    return local / GUARD / f"{session}.log.jsonl"
