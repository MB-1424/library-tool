"""
evals/ds_v2/transcripts.py — I-59's check (CLAUDE_V3 §7 I-59; the owner, 2026-11-21): each drafting session's transcript
compared with its guard log. The log holds the guard's verdicts, not what ran: without managed settings or a Team or
Enterprise login, a mod can approve a call that a PreToolUse hook blocked (code.claude.com's permissions page,
CLAUDE_V3_HISTORY_2026Q4.md [DOC r45]), so a refused call could still run with its log line saying "refused". This
check catches that, and a call the guard never saw.

The transcript is Claude Code's own record of the session: ~/.claude/projects/<the session folder's real path, each
character but a letter or digit written "-">/<session id>.jsonl, read only. Its format is Claude Code's internal one
(round 2 read its structure, never its content), so anything not found as expected fails the check (it fails closed):
- the conversation's entries (type "user" or "assistant"; the request copies Claude Code also stores are skipped), none
  a subagent's (isSidechain), each in the session's folder (cwd), every assistant message on the session's model family;
- every tool_use with exactly one tool_result;
- every call decided again by guard.decide on its input and working directory, and the multiset of (tool, paths,
  command, command length, verdict) equal to the guard log's lines;
- every call the guard refuses: Claude Code's permission decision a reject by the PreToolUse hook, and a result that is
  an error carrying the guard's refusal, so the call never ran.
Printed: counts, model ids, versions and verdicts, never content (R-10).

The verdict is recorded (decision 4 (b) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r47], owner): Claude Code deletes a
transcript after 30 days, so the first PASS on both sessions writes eval/local/ds-v2/i59.json (gitignored: each
session's guard log's and transcript files' SHA-256, the counts printed, never content), once. From then on `check`
reads that record instead of the transcripts, and passes while each guard log is still the one the record names, so
rounds 3 and 4 need no transcript.
"""

import datetime
import hashlib
import json
import os
import re
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from evals.ds_v2 import FAMILY, SESSIONS, log_path, session_dir
from evals.ds_v2.guard import PREFIX, decide

REFUSAL = f"{PREFIX}: refused"
VERDICT_NAME = "i59.json"
VERDICT_KIND = "I-59 verdict"
CONVERSATION = frozenset({"user", "assistant"})
SYNTHETIC = "<synthetic>"  # Claude Code's own notices in the conversation (an interruption), no model's reply
# permissionDecision's decision, source and reasonCode when the PreToolUse hook blocked the call (2.1.330's form).
HOOK_REJECT = ("reject", "hook", "hook:PreToolUse")

Signature = tuple[str, tuple[str, ...], str | None, int | None, bool]
Decision = tuple[str, str, str, str]  # decision, source, reasonType, reasonCode


def default_projects() -> Path:
    return Path.home() / ".claude" / "projects"


def transcript_dir(projects: Path, folder: Path) -> Path:
    """Where Claude Code keeps the transcripts of sessions started in `folder`."""
    return projects / re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(folder))


@dataclass
class _Seen:
    calls: dict[str, tuple[str, Mapping[str, Any], str | None]] = field(default_factory=dict)
    results: dict[str, list[tuple[bool, bool, Decision | None]]] = field(default_factory=dict)
    models: Counter[str] = field(default_factory=Counter)
    versions: Counter[str] = field(default_factory=Counter)
    problems: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class TranscriptResult:
    problems: tuple[str, ...]
    lines: tuple[str, ...]


def check_transcripts(local: Path, repo: Path, projects: Path) -> TranscriptResult:
    """I-59's check of both sessions: problems (each naming its session) and the counts; the recorded verdict once
    there is one, else the transcripts themselves, whose first PASS on both is recorded."""
    if (local / VERDICT_NAME).exists():
        return recorded_verdict(local)
    problems: list[str] = []
    lines: list[str] = []
    files: dict[str, list[Path]] = {}
    for session in SESSIONS:
        files[session] = transcript_files(projects, session_dir(local, session))
        found, said = _check_session(local, repo, files[session], session)
        problems += [f"{session} transcript: {problem}" for problem in found]
        lines += said
    if not problems:
        lines.append(f"I-59: PASS on both, recorded in eval/local/ds-v2/{_record(local, files, lines)}")
    return TranscriptResult(tuple(problems), tuple(lines))


def transcript_files(projects: Path, root: Path) -> list[Path]:
    folder = transcript_dir(projects, root)
    return sorted(folder.glob("*.jsonl")) if folder.is_dir() else []


def recorded_verdict(local: Path) -> TranscriptResult:
    """The recorded PASS, valid while each session's guard log is the one it names; the transcripts are not read."""
    try:
        record = json.loads((local / VERDICT_NAME).read_text(encoding="utf-8"))
        logs = {session: str(record["sessions"][session]["log_sha256"]) for session in SESSIONS}
        said = [str(line) for line in record["lines"]]
        valid = record["kind"] == VERDICT_KIND and record["verdict"] == "PASS"
    except OSError, ValueError, KeyError, TypeError:
        return TranscriptResult((f"{VERDICT_NAME}: unreadable, so I-59's verdict is unknown",), ())
    problems = [] if valid else [f"{VERDICT_NAME}: not a PASS of I-59"]
    for session in SESSIONS:
        log = log_path(local, session)
        if not log.is_file() or _sha256(log) != logs[session]:
            problems.append(f"{session} transcript: the guard log is not the one I-59's recorded verdict checked")
    head = f"I-59: the verdict recorded {record.get('time')} in eval/local/ds-v2/{VERDICT_NAME}; transcripts not read"
    return TranscriptResult(tuple(problems), (head, *(f"recorded: {line}" for line in said)))


def _record(local: Path, files: Mapping[str, list[Path]], lines: list[str]) -> str:
    """i59.json, written once (a new file only): each guard log's and transcript's SHA-256 and the counts printed."""
    sessions = {
        session: {
            "log_sha256": _sha256(log_path(local, session)),
            "transcripts": [{"file": p.name, "sha256": _sha256(p), "bytes": p.stat().st_size} for p in files[session]],
        }
        for session in SESSIONS
    }
    time = datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
    record = {"kind": VERDICT_KIND, "verdict": "PASS", "time": time, "sessions": sessions, "lines": lines}
    with (local / VERDICT_NAME).open("x", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    return VERDICT_NAME


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _check_session(local: Path, repo: Path, files: list[Path], session: str) -> tuple[list[str], list[str]]:
    root = session_dir(local, session)
    if not files:
        return ["no transcript found, so the guard's verdicts cannot be checked against what ran"], []
    seen = _Seen()
    for path in files:
        _read(path, os.path.realpath(root), FAMILY[session], seen)
    problems = list(seen.problems)
    unanswered = [tool_id for tool_id in seen.calls if len(seen.results.get(tool_id, [])) != 1]
    if unanswered:
        problems.append(f"{len(unanswered)} calls without exactly one result")
    orphans = [tool_id for tool_id in seen.results if tool_id not in seen.calls]
    if orphans:
        problems.append(f"{len(orphans)} results without a call")
    called: Counter[Signature] = Counter()
    refused_ran = refused = 0
    decisions: Counter[str] = Counter()
    for tool_id, (tool, tool_input, cwd) in seen.calls.items():
        verdict = decide({"tool_name": tool, "tool_input": tool_input, "cwd": cwd}, root, repo)
        raw = tool_input.get("command") if tool == "Bash" else None
        length = len(raw) if isinstance(raw, str) and verdict.command is None else None
        called[(tool, verdict.paths, verdict.command, length, verdict.allowed)] += 1
        answers = seen.results.get(tool_id, [])
        is_error, holds_refusal, decision = answers[0] if len(answers) == 1 else (False, False, None)
        decisions[f"{decision[0]} ({decision[2]})" if decision else "none"] += 1
        if verdict.allowed and holds_refusal:
            problems.append(f"a {tool} call the guard allows carries the guard's refusal")
        if not verdict.allowed:
            refused += 1
            hook_blocked = decision is not None and (decision[0], decision[1], decision[3]) == HOOK_REJECT
            if not (is_error and holds_refusal and hook_blocked):
                refused_ran += 1
    if refused_ran:
        problems.append(f"{refused_ran} calls the guard refuses were not blocked by its hook (they may have run)")
    logged, unreadable = _logged(local, session)
    if unreadable:
        problems.append(f"{unreadable} guard-log lines unreadable")
    missing, extra = called - logged, logged - called
    if missing or extra:
        problems.append(
            f"{sum(missing.values())} calls the guard log does not hold, "
            f"{sum(extra.values())} log lines no call matches"
        )
    tools = ", ".join(f"{tool} {n}" for tool, n in sorted(Counter(t for t, _, _ in seen.calls.values()).items()))
    models = ", ".join(f"{model} {n}" for model, n in sorted(seen.models.items()))
    versions = ", ".join(sorted(seen.versions))
    by_decision = ", ".join(f"{key} {n}" for key, n in sorted(decisions.items()))
    lines = [
        f"{session} transcript: {len(files)} file(s), Claude Code {versions or 'unknown'}; assistant messages by "
        f"model: {models or 'none'}; {len(seen.calls)} calls ({tools or 'none'}), "
        f"{sum((called & logged).values())} matched to the guard log's {sum(logged.values())} lines",
        f"{session} transcript: refused {refused}, of which not blocked by the guard's hook {refused_ran}; Claude "
        f"Code's permission decisions: {by_decision}; I-59: {'PASS' if not problems else 'FAIL'}",
    ]
    return problems, lines


def _read(path: Path, folder: str, family: str, seen: _Seen) -> None:
    """The conversation's calls, results, models and versions from one transcript file; never a value kept."""
    with path.open(encoding="utf-8") as handle:
        for number, text in enumerate(handle, start=1):
            try:
                entry = json.loads(text)
            except ValueError:
                seen.problems.append(f"{path.name}: line {number} is not JSON")
                continue
            if not isinstance(entry, dict) or entry.get("type") not in CONVERSATION:
                continue
            if entry.get("isSidechain"):
                seen.problems.append(f"{path.name}: line {number} is a subagent's")
            if entry.get("cwd") != folder:
                seen.problems.append(f"{path.name}: line {number} ran outside the session's folder")
            seen.versions[str(entry.get("version"))] += 1
            message = entry.get("message")
            blocks = message.get("content") if isinstance(message, dict) else None
            if entry["type"] == "assistant" and isinstance(message, dict):
                model = str(message.get("model"))
                seen.models[model] += 1
                if model != SYNTHETIC and family not in model.lower():
                    seen.problems.append(f"{path.name}: line {number} is not on a {family.title()} model")
            for block in blocks if isinstance(blocks, list) else []:
                if not isinstance(block, dict):
                    continue
                if block.get("type") == "tool_use":
                    tool_input = block.get("input")
                    inputs = tool_input if isinstance(tool_input, dict) else {}
                    seen.calls[str(block.get("id"))] = (str(block.get("name")), inputs, entry.get("cwd"))
                elif block.get("type") == "tool_result":
                    holds = REFUSAL in json.dumps(block.get("content"), ensure_ascii=False)
                    answer = (bool(block.get("is_error")), holds, _decision(entry.get("permissionDecision")))
                    seen.results.setdefault(str(block.get("tool_use_id")), []).append(answer)


def _decision(value: object) -> Decision | None:
    """Claude Code's permission decision on a call (decision, source, reasonType, reasonCode); None without one."""
    if not isinstance(value, dict):
        return None
    return (
        str(value.get("decision", "")),
        str(value.get("source", "")),
        str(value.get("reasonType", "")),
        str(value.get("reasonCode", "")),
    )


def _logged(local: Path, session: str) -> tuple[Counter[Signature], int]:
    """The guard log's lines as signatures, and how many lines could not be read."""
    signatures: Counter[Signature] = Counter()
    unreadable = 0
    path = log_path(local, session)
    for text in path.read_text(encoding="utf-8").splitlines() if path.is_file() else []:
        try:
            entry = json.loads(text)
            signature: Signature = (
                str(entry["tool"]),
                tuple(str(p) for p in entry["paths"]),
                entry["command"],
                entry["command_length"],
                entry["verdict"] == "allowed",
            )
        except ValueError, KeyError, TypeError:
            unreadable += 1
            continue
        signatures[signature] += 1
    return signatures, unreadable
