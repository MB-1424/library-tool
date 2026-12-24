"""Synthetic ds@v2 layouts for S-12's tests: photos, drafts, index.json, ds@v1 references, JPEG copies, guard logs and
Claude Code transcripts, every value made up, in a temporary folder (R-10); no test reads eval/ or ~/.claude. CHAIN is
round 3's dataset: a two-language Arabic thesis, one of two English pages, a forced item whose English template follows
an Arabic page, and a book, whose decided comparison (`decide_all`) `write` turns into ds@v2 (`written`). pytest puts
tests/ on sys.path for conftest.py, so unit and integration tests import this module by name."""

import copy
import hashlib
import io
import json
import os
import random
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

from evals.ds_v2 import INSTRUCTION, INSTRUCTION_NAME, SESSIONS, compare, index_path, log_path, session_dir
from evals.ds_v2.decisions import DECISIONS_NAME, State, append_decision, read_decisions
from evals.ds_v2.guard import Verdict, decide
from evals.ds_v2.sample import take_sample
from evals.ds_v2.transcripts import REFUSAL, transcript_dir
from evals.ds_v2.write import compose, write
from libtool.settings import load_settings

ROLES = {"inner.jpg": "title_page", "cover.jpg": "cover"}
MODELS = {"fable": "Claude Fable 5.2", "opus": "Claude Opus 5.5"}
MODEL_IDS = {"fable": "claude-fable-5-2", "opus": "claude-opus-5-5"}
VERSION = "2.1.330"
ACCEPT = {"decision": "accept", "reasonType": "mode", "source": "config"}
REJECT = {"decision": "reject", "reasonCode": "hook:PreToolUse", "reasonType": "hook", "source": "hook"}
TEXT = "alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma tau upsilon"
ARABIC_TEXT = "نص اصطناعي أول عن شيء لا وجود له في أي رسالة، كتب للاختبار وحده. جملة ثانية: كلمات قليلة أخرى"
EXTRACTION = load_settings(Path(__file__).resolve().parents[1] / "settings.toml", None, {}).extraction
TIME = "2026-12-20T12:00:00Z"
CHAIN = {
    "item01": ["inner.jpg", "cover.jpg", "abstract1.jpg", "abstractEN.jpg"],
    "item05": ["inner.jpg", "cover.jpg", "abstract1.jpg", "abstract2.jpg"],
    "item07": ["inner.jpg", "cover.jpg", "abstract1.jpg", "abstractEN.jpg"],
    "item13": ["inner.jpg", "cover.jpg"],
}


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
        items[item] = {"photos": [_photo(local, dataset, item, name, shade) for shade, name in enumerate(names)]}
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


def chain_drafts() -> dict[str, dict[str, dict[str, Any]]]:
    """CHAIN's two drafts: they differ on item01's author (a hamza) and one word of its Arabic page, and on item05's
    second header; the rest agrees."""
    arabic = {
        "title_main": "عنوان اصطناعي",
        "title_separator": " : ",
        "title_subtitle": "فرع اصطناعي",
        "supervisors": ["زيد اصطناعي", "عمرو اصطناعي"],
        "date_printed": "1445هـ - 2024م",
        "college_forms": ["كلية اصطناعية"],
        "department_forms": ["قسم اصطناعي"],
    }
    book: dict[str, Any] = {"supervisors": [], "college_forms": [], "department_forms": []}
    drafts: dict[str, dict[str, dict[str, Any]]] = {}
    for session in SESSIONS:
        first = session == "fable"
        found = {
            "item01": draft(
                session, "item01", CHAIN["item01"], author="أحمد مصنوع" if first else "احمد مصنوع", **arabic
            ),
            "item05": draft(session, "item05", CHAIN["item05"]),
            "item07": draft(session, "item07", CHAIN["item07"]),
            "item13": draft(session, "item13", CHAIN["item13"], **book),
        }
        text = ARABIC_TEXT if first else ARABIC_TEXT.replace("قليلة", "قليله")
        found["item01"]["pages"] = [
            page("abstract1.jpg", header="المستخلص", text=text, keywords="كلمة؛ أخرى"),
            page("abstractEN.jpg", header="Abstract", keywords="one; two"),
        ]
        found["item07"]["pages"] = [page("abstract1.jpg", header="المستخلص", text=ARABIC_TEXT), page("abstractEN.jpg")]
        found["item05"]["pages"] = [
            page("abstract1.jpg"),
            page("abstract2.jpg", header="Page two" if first else "Page Two", text="phi chi psi omega", keywords="six"),
        ]
        drafts[session] = found
    return drafts


def decide_all(layout: Layout, choices: Mapping[str, tuple[str, dict[str, str]]] | None = None) -> None:
    """The comparison and the sample written, and every open unit decided: by its own entry of `choices` (a choice and
    its form fields), else as D-O gives it; each sample page confirmed once its units are decided."""
    compare.write_comparison(layout.local, compare.build(layout.local, layout.dataset, EXTRACTION))
    sample = take_sample(layout.local)
    while open_units := state_of(layout, sample.pages).open_units():
        state = state_of(layout, sample.pages)
        unit = min(open_units, key=lambda found: found["kind"] == "page")
        choice, fields = (choices or {}).get(unit["id"], ("opus", {}))
        if unit["kind"] == "page":
            choice, fields = "confirmed", {"basis": state.basis(unit["page"]) or ""}
        append_decision(layout.local / DECISIONS_NAME, state.decide(unit["id"], choice, fields, TIME))


def state_of(layout: Layout, sample: Sequence[str]) -> State:
    comparison, sha256 = compare.load_comparison(layout.local)
    return State(comparison, sha256, read_decisions(layout.local / DECISIONS_NAME)[0], sample)


def written(tmp: Path, drafts: Mapping[str, Mapping[str, dict[str, Any]]] | None = None) -> Layout:
    """CHAIN's ds@v2 from its own drafts or these, made as the kit makes it: compared, decided and written, manifest and
    all."""
    layout = build(tmp, CHAIN, drafts or chain_drafts())
    decide_all(layout)
    composed = compose(layout.local, layout.dataset, EXTRACTION)
    assert composed.problems == ()
    write(composed, layout.dataset)
    return layout


def photo_bytes(name: str, size: tuple[int, int] = (135, 195)) -> bytes:
    """A JPEG of noise the name alone determines, large enough for S-09's normalization."""
    noise = random.Random(name).randbytes(size[0] * size[1])  # noqa: S311 - synthetic pixels, nothing secret
    buffer = io.BytesIO()
    Image.frombytes("L", size, noise).convert("RGB").save(buffer, format="JPEG", quality=85)
    return buffer.getvalue()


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


def _photo(local: Path, dataset: Path, item: str, name: str, shade: int) -> dict[str, Any]:
    source = photo_bytes(f"{item}/{name}")
    (dataset / item / name).write_bytes(source)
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
    return {"name": name, "role": role, "sha256": _sha(source), "copies": copies}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
