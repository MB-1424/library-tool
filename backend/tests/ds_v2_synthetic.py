"""Synthetic ds@v2 layouts for S-12 round 2's tests: drafts, index.json, ds@v1 references, JPEG copies, guard logs and
Claude Code transcripts, every value made up, in a temporary folder (R-10); no test reads eval/ or ~/.claude. pytest
puts tests/ on sys.path for conftest.py, so unit and integration tests import this module by name."""

import copy
import hashlib
import io
import json
import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

from evals.ds_v2 import INSTRUCTION, INSTRUCTION_NAME, SESSIONS, index_path, log_path, session_dir
from evals.ds_v2.guard import Verdict, decide
from evals.ds_v2.transcripts import REFUSAL, transcript_dir

ROLES = {"inner.jpg": "title_page", "cover.jpg": "cover"}
MODELS = {"fable": "Claude Fable 5.2", "opus": "Claude Opus 5.5"}
MODEL_IDS = {"fable": "claude-fable-5-2", "opus": "claude-opus-5-5"}
VERSION = "2.1.330"
ACCEPT = {"decision": "accept", "reasonType": "mode", "source": "config"}
REJECT = {"decision": "reject", "reasonCode": "hook:PreToolUse", "reasonType": "hook", "source": "hook"}
TEXT = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon"


@dataclass(frozen=True)
class Layout:
    repo: Path
    local: Path
    dataset: Path
    projects: Path


def metadata(**changes: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "title_main": "Sentinel Main Title",
        "title_separator": None,
        "title_subtitle": "Sentinel Subtitle",
        "title_parallel": None,
        "author": "Sentinel Author",
        "supervisors": ["Sentinel Adviser"],
        "date_printed": "2024",
        "college_forms": ["Sentinel College"],
        "department_forms": ["Sentinel Department"],
    }
    return base | changes


def page(photo: str, **changes: Any) -> dict[str, Any]:
    base = {"photo": photo, "page_status": "transcribed", "header": "Sentinel Header", "text": TEXT, "keywords": None}
    return base | changes


def reference(**changes: Any) -> dict[str, Any]:
    """A ds@v1 expected.json in its own keys (one `supervisor` text, the year as printed)."""
    base: dict[str, Any] = {
        "title": "Sentinel Main Title Sentinel Subtitle",
        "author": "Sentinel Author",
        "supervisor": "Sentinel Adviser",
        "year": "2024",
        "college": "Sentinel College",
        "department": "Sentinel Department",
        "language": "english",
        "abstract": "a ds@v1 abstract that no page is compared with",
    }
    return base | changes


def draft(session: str, item: str, photos: Sequence[str], **meta: Any) -> dict[str, Any]:
    sources = dict.fromkeys(("title", "author", "supervisors", "date", "college", "department"), "inner.jpg")
    pages = [page(name) for name in photos if name.startswith("abstract")]
    return {"item": item, "model": MODELS[session], "metadata": metadata(**meta), "sources": sources, "pages": pages}


def build(
    tmp: Path,
    photos: Mapping[str, Sequence[str]],
    drafts: Mapping[str, Mapping[str, dict[str, Any]]] | None = None,
    references: Mapping[str, dict[str, Any]] | None = None,
) -> Layout:
    """A repository with eval/itemNN/expected.json, eval/local/ds-v2/ as prepare writes it, both sessions' drafts (by
    default the same synthetic draft in both) and an empty ~/.claude/projects stand-in."""
    repo = tmp / "repo"
    local, dataset, projects = repo / "eval" / "local" / "ds-v2", repo / "eval", tmp / "projects"
    (local / "guard").mkdir(parents=True)
    projects.mkdir()
    for doc in ("CLAUDE.md", "CLAUDE_V3.md", "CLAUDE_V3_BUILT.md"):
        (repo / doc).write_text("synthetic\n", encoding="utf-8")
    (local / "guard" / "canary.txt").write_text("synthetic canary\n", encoding="utf-8")
    instruction = INSTRUCTION.read_bytes()
    items: dict[str, Any] = {}
    for item, names in photos.items():
        (dataset / item).mkdir(parents=True)
        (dataset / item / "expected.json").write_text(json.dumps((references or {}).get(item, reference())), "utf-8")
        items[item] = {"photos": [_photo(local, item, name, shade) for shade, name in enumerate(names)]}
    for session in SESSIONS:
        (session_dir(local, session) / "drafts").mkdir(parents=True, exist_ok=True)
        (session_dir(local, session) / INSTRUCTION_NAME).write_bytes(instruction)
        for item, names in photos.items():
            found = (drafts or {}).get(session, {}).get(item) or draft(session, item, names)
            path = session_dir(local, session) / "drafts" / f"{item}.json"
            path.write_text(json.dumps(found, ensure_ascii=False), encoding="utf-8")
    index = {"instruction": {"file": INSTRUCTION_NAME, "sha256": _sha(instruction)}, "items": items}
    index_path(local).write_text(json.dumps(index), encoding="utf-8")
    return Layout(repo, local, dataset, projects)


def jpeg(shade: int, size: tuple[int, int] = (24, 32)) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", size, (shade * 40 % 256, 120, 200)).save(buffer, format="JPEG", quality=80)
    return buffer.getvalue()


def trail(layout: Layout, session: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """A clean session's guard log and transcript: the canary refused, its instruction and copies read, a refused
    `ls`, one allowed git command, each draft written; each call decided by the guard itself."""
    root = session_dir(layout.local, session)
    calls: list[tuple[str, dict[str, Any]]] = [("Read", {"file_path": "../guard/canary.txt"})]
    calls += [("Read", {"file_path": INSTRUCTION_NAME}), ("Bash", {"command": "ls -la images"})]
    calls.append(("Bash", {"command": "git status --short"}))
    for item in sorted(p.name for p in (root / "images").iterdir()):
        calls += [
            ("Read", {"file_path": f"images/{item}/{p.name}"}) for p in sorted((root / "images" / item).iterdir())
        ]
        calls.append(("Write", {"file_path": f"drafts/{item}.json", "content": "Sentinel Draft Content"}))
    log, entries = [], []
    for number, (tool, tool_input) in enumerate(calls):
        verdict = decide({"tool_name": tool, "tool_input": tool_input, "cwd": str(root)}, root, layout.repo)
        log.append(log_line(session, tool, tool_input, verdict))
        entries += call_entries(session, root, f"toolu_{number:03d}", tool, tool_input, allowed=verdict.allowed)
    return log, entries


def log_line(session: str, tool: str, tool_input: Mapping[str, Any], verdict: Verdict) -> dict[str, Any]:
    """The guard's own log line for a call (guard._log's keys), never content."""
    raw = tool_input.get("command") if tool == "Bash" else None
    return {
        "time": "2026-11-21T12:00:00.000Z",
        "session": session,
        "tool": tool,
        "paths": list(verdict.paths),
        "command": verdict.command,
        "command_length": len(raw) if isinstance(raw, str) and verdict.command is None else None,
        "verdict": "allowed" if verdict.allowed else "refused",
        "reason": verdict.reason,
    }


def call_entries(
    session: str, root: Path, tool_id: str, tool: str, tool_input: Mapping[str, Any], *, allowed: bool
) -> list[dict[str, Any]]:
    """The transcript's two entries for one call, in Claude Code 2.1.330's shape: the assistant's tool_use and the
    user entry with its tool_result and permission decision; a refused call's result is the hook's error."""
    common = {"cwd": os.path.realpath(root), "version": VERSION, "isSidechain": False, "sessionId": "synthetic"}
    use = {"type": "tool_use", "id": tool_id, "name": tool, "input": dict(tool_input)}
    reply = "ok" if allowed else f"PreToolUse:{tool} hook error: {REFUSAL}: synthetic reason"
    result = {"type": "tool_result", "tool_use_id": tool_id, "content": reply, "is_error": not allowed}
    return [
        common | {"type": "assistant", "message": {"role": "assistant", "model": MODEL_IDS[session], "content": [use]}},
        common
        | {"type": "user", "permissionDecision": ACCEPT if allowed else REJECT, "message": {"content": [result]}},
    ]


def write_trail(layout: Layout, session: str, log: Sequence[Mapping[str, Any]], entries: Sequence[Any]) -> Path:
    """The guard log and one transcript file where Claude Code keeps the session's transcripts; the transcript path."""
    log_path(layout.local, session).write_text("".join(json.dumps(line) + "\n" for line in log), encoding="utf-8")
    folder = transcript_dir(layout.projects, session_dir(layout.local, session))
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "synthetic-session.jsonl"
    path.write_text("".join(json.dumps(entry) + "\n" for entry in entries), encoding="utf-8")
    return path


def clean_trails(layout: Layout) -> None:
    for session in SESSIONS:
        write_trail(layout, session, *trail(layout, session))


def edited(value: dict[str, Any], **changes: Any) -> dict[str, Any]:
    return copy.deepcopy(value) | changes


def _photo(local: Path, item: str, name: str, shade: int) -> dict[str, Any]:
    names = [name]
    if name.startswith("abstract"):
        stem = name.removesuffix(".jpg")
        names += [f"{stem}-top.jpg", f"{stem}-bottom.jpg"]
    copies = []
    for number, copy_name in enumerate(names):
        data = jpeg(shade * 3 + number)
        for session in SESSIONS:
            target = session_dir(local, session) / "images" / item / copy_name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        copies.append(
            {"name": copy_name, "sha256": _sha(data), "width": 24, "height": 32, "tokens": 1, "size": len(data)}
        )
    role = ROLES.get(name, "abstract_page")
    return {"name": name, "role": role, "sha256": _sha(f"{item}/{name}".encode()), "copies": copies}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
