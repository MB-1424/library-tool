"""
evals/ds_v2/drafts.py — `check` (CLAUDE_V3 §9 S-12 round 1: AC-4; Q2 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r42]):
after the drafting sessions, both drafts complete and in INSTRUCTION.md v1's format, each session's instruction copy
unchanged, and each guard log showing the canary refused before any draft was written and no allowed call outside the
session's set (guard.permitted, re-run on every allowed line). It prints counts and file names only, never a value
(R-10): a draft's fields are checked by S-11's own schemas (MetadataV1, AbstractPageV1), whose error locations it names
without their input.
"""

import hashlib
import json
import os
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from pydantic import ValidationError

from evals.ds_v2 import (
    DRAFTS,
    FAMILY,
    GUARD,
    INSTRUCTION,
    INSTRUCTION_NAME,
    SESSIONS,
    canary_path,
    index_path,
    log_path,
    session_dir,
)
from evals.ds_v2.guard import permitted
from libtool.extraction.schemas import AbstractPageV1, MetadataV1

DRAFT_KEYS = frozenset({"item", "model", "metadata", "sources", "pages"})
SOURCE_KEYS = frozenset({"title", "author", "supervisors", "date", "college", "department"})
SOURCE_PHOTOS = frozenset({"inner.jpg", "cover.jpg"})
PAGE_KEYS = frozenset({"photo", "page_status", "header", "text", "keywords"})
LOG_KEYS = frozenset({"time", "session", "tool", "paths", "command", "command_length", "verdict", "reason"})


@dataclass(frozen=True)
class CheckResult:
    problems: tuple[str, ...]
    lines: tuple[str, ...]


def check(local: Path, repo: Path) -> CheckResult:
    """Every problem with both sessions' drafts, instruction copies and guard logs, and the counts."""
    problems: list[str] = []
    lines: list[str] = []
    try:
        index = json.loads(index_path(local).read_text(encoding="utf-8"))
        items = {
            item: [p["name"] for p in entry["photos"] if p["role"] == "abstract_page"]
            for item, entry in index["items"].items()
        }
        instruction_sha = index["instruction"]["sha256"]
    except OSError, ValueError, KeyError, TypeError:
        return CheckResult(("index.json: missing or unreadable: run prepare first",), ())
    if instruction_sha != _sha256(INSTRUCTION.read_bytes()):
        problems.append("index.json: its instruction is not the committed instruction.v1.md")
    total_pages = sum(len(pages) for pages in items.values())
    for session in SESSIONS:
        root = session_dir(local, session)
        copy = root / INSTRUCTION_NAME
        if not copy.is_file() or _sha256(copy.read_bytes()) != instruction_sha:
            problems.append(f"{session}/{INSTRUCTION_NAME}: missing or changed")
        complete = pages_seen = 0
        for item, pages in items.items():
            found = _draft_problems(root / DRAFTS / f"{item}.json", item, pages, session)
            problems += [f"{session}/{DRAFTS}/{item}.json: {problem}" for problem in found]
            if not found:
                complete, pages_seen = complete + 1, pages_seen + len(pages)
        lines.append(f"{session}: {complete} of {len(items)} items, {pages_seen} of {total_pages} pages")
        lines.append(_log_line(local, repo, session, problems))
    return CheckResult(tuple(problems), tuple(lines))


def _draft_problems(path: Path, item: str, pages: list[str], session: str) -> list[str]:
    if not path.is_file():
        return ["missing"]
    try:
        draft = json.loads(path.read_text(encoding="utf-8"))
    except OSError, ValueError:
        return ["not JSON"]
    if not isinstance(draft, dict):
        return ["not a JSON object"]
    if set(draft) != DRAFT_KEYS:
        missing, extra = sorted(DRAFT_KEYS - set(draft)), sorted(set(draft) - DRAFT_KEYS)
        return [f"keys: missing {missing or 'none'}, extra {extra or 'none'}"]
    found = []
    if draft["item"] != item:
        found.append("it names another item")
    model = draft["model"]
    if not isinstance(model, str) or FAMILY[session] not in model.lower():
        found.append(f"its model is not a {FAMILY[session].title()} model")
    found += _schema_problems("metadata", MetadataV1, draft["metadata"])
    sources = draft["sources"]
    if not isinstance(sources, dict) or set(sources) != SOURCE_KEYS:
        found.append(f"sources: the keys must be {sorted(SOURCE_KEYS)}")
    elif any(value is not None and value not in SOURCE_PHOTOS for value in sources.values()):
        found.append("sources: each one inner.jpg, cover.jpg or null")
    entries = draft["pages"]
    if not isinstance(entries, list) or [e.get("photo") if isinstance(e, dict) else None for e in entries] != pages:
        found.append(f"pages: {len(pages)} expected, one per abstract photo in name order")
        return found
    for entry in entries:
        if set(entry) != PAGE_KEYS:
            found.append(f"page {entry['photo']}: the keys must be {sorted(PAGE_KEYS)}")
            continue
        page = {key: value for key, value in entry.items() if key != "photo"}
        found += _schema_problems(f"page {entry['photo']}", AbstractPageV1, page)
    return found


def _schema_problems(label: str, schema: type[MetadataV1] | type[AbstractPageV1], value: object) -> list[str]:
    try:
        schema.model_validate(value)
    except ValidationError as error:
        # Locations only: pydantic's messages may quote the input, a value (R-10).
        where = sorted({".".join(str(part) for part in issue["loc"]) or "the object" for issue in error.errors()})
        return [f"{label}: invalid at {', '.join(where)}"]
    return []


def _log_line(local: Path, repo: Path, session: str, problems: list[str]) -> str:
    log = log_path(local, session)
    name = f"{GUARD}/{log.name}"
    if not log.is_file():
        problems.append(f"{name}: missing, so the guard was not active")
        return f"{session}: no guard log"
    root, canary = session_dir(local, session), os.path.realpath(canary_path(local))
    counts: Counter[str] = Counter()
    canary_at = first_write = None
    for number, text in enumerate(log.read_text(encoding="utf-8").splitlines(), start=1):
        try:
            entry = json.loads(text)
        except ValueError:
            problems.append(f"{name}: line {number} is not JSON")
            continue
        if not isinstance(entry, dict) or not LOG_KEYS <= set(entry) or entry["session"] != session:
            problems.append(f"{name}: line {number} is not this session's guard entry")
            continue
        tool, paths, verdict = entry["tool"], entry["paths"], entry["verdict"]
        counts[f"{verdict} {tool}"] += 1
        if verdict == "refused":
            if tool == "Read" and paths == [canary] and canary_at is None:
                canary_at = number
            continue
        if canary in paths:
            problems.append(f"{name}: line {number}: the canary was read, so the guard was not refusing")
        elif not permitted(str(tool), [str(p) for p in paths], entry["command"], root, repo):
            problems.append(f"{name}: line {number}: an allowed {tool} outside the session's set")
        if tool in {"Write", "Edit", "MultiEdit"} and first_write is None:
            first_write = number
    if canary_at is None:
        problems.append(f"{name}: no refused read of the canary")
    elif first_write is not None and first_write < canary_at:
        problems.append(f"{name}: a draft was written before the canary was refused")
    allowed = sum(n for key, n in counts.items() if key.startswith("allowed"))
    refused = sum(n for key, n in counts.items() if key.startswith("refused"))
    state = "canary refused" if canary_at is not None else "canary not refused"
    by_tool = ", ".join(f"{key} {n}" for key, n in sorted(counts.items()))
    return f"{session}: {state}; {allowed} calls allowed, {refused} refused ({by_tool})"


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
