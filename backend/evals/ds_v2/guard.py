"""
evals/ds_v2/guard.py — the drafting sessions' PreToolUse guard (CLAUDE_V3 §9 S-12, "Blindness"; Q2 (a) of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r42]). Claude Code runs it before every tool call of a drafting session (the hook that
`prepare` writes into eval/local/ds-v2/guard/<session>.json, given to `claude --settings`), the call as JSON on stdin.
code.claude.com's hooks page (read 2026-11-21): the input carries `tool_name`, `tool_input` and `cwd`; exit code 2
blocks the call and stderr is the reason the model sees; any other exit code, or a hook that fails to start or times
out, lets the call go ahead unless the hook sets `onFailure: "block"`. So every failure here exits 2, and `prepare`
sets `onFailure: "block"`.

A session may read only its own folder and the three binding docs, which hold no value (R-10; HISTORY does: its ledger
row K-73), write only its drafts/, run only two read-only git commands (R-03), and nothing else: every other path,
command and tool is refused. Each call is logged as one JSON line with its tool, the resolved paths and the verdict,
never content: neither the text a Write carries nor a refused command, kept by its length only. Standard library only,
since Claude Code runs it as `python -I guard.py`, outside the package; `check` (drafts.py) imports `permitted` to
re-check every allowed call in the log.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import TextIO

ALLOWED_DOCS = ("CLAUDE.md", "CLAUDE_V3.md", "CLAUDE_V3_BUILT.md")
ALLOWED_COMMANDS = ("git branch --show-current", "git status --short")
DRAFTS = "drafts"
FREE_TOOLS = frozenset({"TodoWrite"})  # the session's own task list: no file and no command
WRITE_TOOLS = frozenset({"Write", "Edit", "MultiEdit"})
PREFIX = "S-12 guard"


@dataclass(frozen=True)
class Verdict:
    """The guard's answer for one call: the resolved paths it saw and, for an allowed Bash call only, the command."""

    allowed: bool
    reason: str
    paths: tuple[str, ...] = ()
    command: str | None = None


def decide(event: Mapping[str, object], root: Path, repo: Path) -> Verdict:
    """The verdict on one PreToolUse call of the session whose folder is `root`, in the repository `repo`."""
    tool, tool_input = event.get("tool_name"), event.get("tool_input")
    if not isinstance(tool, str) or not isinstance(tool_input, Mapping):
        return Verdict(False, "the call carries no tool name or no tool input")
    cwd = _text(event.get("cwd")) or str(root)
    if tool == "Bash":
        command = _text(tool_input.get("command"))
        if command is not None and command.strip() in ALLOWED_COMMANDS:
            return Verdict(True, "an allowed git command", command=command.strip())
        return Verdict(False, "Bash runs only `git branch --show-current` and `git status --short` here")
    if tool in FREE_TOOLS:
        return Verdict(True, "the task list")
    key = {"Read": "file_path", "Glob": "path", "Grep": "path"}.get(tool, "file_path" if tool in WRITE_TOOLS else "")
    if not key:
        return Verdict(False, f"{tool} is not a tool a drafting session uses")
    raw = _text(tool_input.get(key))
    if raw is None and tool in {"Glob", "Grep"}:
        raw = cwd  # both search the working directory when no path is given
    if raw is None:
        return Verdict(False, f"{tool} without a {key}")
    path = _resolve(raw, cwd)
    for pattern_key in ("pattern", "glob") if tool == "Glob" else ("glob",) if tool == "Grep" else ():
        pattern = tool_input.get(pattern_key)
        if pattern is not None and (not isinstance(pattern, str) or _escapes(pattern)):
            return Verdict(False, f"{tool}'s {pattern_key} reaches outside this session's folder", (str(path),))
    if not permitted(tool, (str(path),), None, root, repo):
        where = "drafts/" if tool in WRITE_TOOLS else "this session's folder and the three docs"
        return Verdict(False, f"{tool} of {path}: outside {where}", (str(path),))
    return Verdict(True, "inside the session's set", (str(path),))


def permitted(tool: str, paths: Sequence[str], command: str | None, root: Path, repo: Path) -> bool:
    """Whether a call with these resolved paths and command stays inside the session's set (also run on the log)."""
    root, docs = _real(root), {_real(repo / doc) for doc in ALLOWED_DOCS}
    resolved = [Path(path) for path in paths]
    if tool == "Bash":
        return not resolved and command is not None and command.strip() in ALLOWED_COMMANDS
    if tool in FREE_TOOLS:
        return not resolved and command is None
    if not resolved or command is not None:
        return False
    if tool == "Read":
        return all(_inside(path, root) or path in docs for path in resolved)
    if tool == "Glob":
        return all(_inside(path, root) for path in resolved)
    if tool == "Grep":
        return all(_inside(path, root) or path in docs for path in resolved)
    if tool in WRITE_TOOLS:
        return all(_inside(path, root / DRAFTS) and path != root / DRAFTS for path in resolved)
    return False


def main(argv: Sequence[str] | None = None, stdin: TextIO | None = None, stderr: TextIO | None = None) -> int:
    """Read one call from stdin, decide, log; 0 lets it go ahead, 2 blocks it. Any failure blocks (fails closed)."""
    err = stderr if stderr is not None else sys.stderr
    try:
        args = _parser().parse_args(argv)
        root, repo = Path(args.root), Path(args.repo)
        event = json.loads((stdin if stdin is not None else sys.stdin).read())
        if isinstance(event, Mapping):
            verdict = decide(event, root, repo)
        else:
            verdict, event = Verdict(False, "the call is not a JSON object"), {}
        _log(Path(args.log), root.name, event, verdict)
    except BaseException:  # fails closed: no error, not even a bad argument or a full disk, lets a call through
        err.write(f"{PREFIX}: refused: the guard could not decide or log this call\n")
        return 2
    if verdict.allowed:
        return 0
    err.write(f"{PREFIX}: refused: {verdict.reason}\n")
    return 2


def _log(log: Path, session: str, event: Mapping[str, object], verdict: Verdict) -> None:
    """One JSON line per call: never the content of a value, a Write's text or a refused command (R-10)."""
    tool = event.get("tool_name")
    tool_input = event.get("tool_input")
    raw = tool_input.get("command") if isinstance(tool_input, Mapping) and tool == "Bash" else None
    entry = {
        "time": datetime.datetime.now(datetime.UTC).isoformat(timespec="milliseconds").replace("+00:00", "Z"),
        "session": session,
        "tool": tool if isinstance(tool, str) else None,
        "paths": list(verdict.paths),
        "command": verdict.command,
        "command_length": len(raw) if isinstance(raw, str) and verdict.command is None else None,
        "verdict": "allowed" if verdict.allowed else "refused",
        "reason": verdict.reason,
    }
    with log.open("a", encoding="utf-8") as handle:  # the guard folder must exist: a missing one fails closed
        handle.write(json.dumps(entry, ensure_ascii=True) + "\n")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="guard.py", description="The S-12 drafting sessions' PreToolUse guard.")
    parser.add_argument("--root", required=True, help="the session's folder")
    parser.add_argument("--repo", required=True, help="the repository root (for the three binding docs)")
    parser.add_argument("--log", required=True, help="the log file, one JSON line per call")
    return parser


def _text(value: object) -> str | None:
    return value if isinstance(value, str) and value.strip() else None


def _resolve(raw: str, cwd: str) -> Path:
    """The path a tool would open: relative to the session's working directory, with every symlink and `..` resolved."""
    path = Path(raw)
    return _real(path if path.is_absolute() else Path(cwd) / path)


def _real(path: Path) -> Path:
    return Path(os.path.realpath(path))


def _inside(path: Path, base: Path) -> bool:
    base = _real(base)
    return path == base or base in path.parents


def _escapes(pattern: str) -> bool:
    """A glob pattern that could reach past the searched folder, read the POSIX way and the Windows way alike, whatever
    the OS: absolute (a root, a drive or a UNC share: a Windows path has an anchor), from home, or climbing with `..`.
    A drive pattern such as "C:/x" or a climb written with backslashes passed the earlier test (`[DOC r43]`)."""
    posix, windows = PurePosixPath(pattern), PureWindowsPath(pattern)
    return (
        pattern.startswith("~")
        or posix.is_absolute()
        or bool(windows.anchor)
        or ".." in posix.parts
        or ".." in windows.parts
    )


if __name__ == "__main__":
    raise SystemExit(main())
