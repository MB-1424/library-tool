"""`check` (S-12 AC-4; Q2 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r42]): both sessions' drafts are complete and in the
format INSTRUCTION.md v1 gives, each session's instruction copy is unchanged, and each guard log shows the canary
refused before any draft was written and no allowed call outside the session's set; it prints counts only. Every
draft, value and log line here is synthetic, in a temporary folder (R-10)."""

import hashlib
import json
from collections.abc import Callable
from pathlib import Path

import pytest
from ds_v2_synthetic import call_entries

from evals.ds_v2 import INSTRUCTION, INSTRUCTION_NAME, SESSIONS, canary_path, index_path, log_path
from evals.ds_v2.__main__ import main
from evals.ds_v2.drafts import check
from evals.ds_v2.transcripts import transcript_dir

SENTINEL = "Sentinel Main Title"
MODELS = {"fable": "Claude Fable 5.2", "opus": "Claude Opus 5.5"}
PHOTOS = {"item01": ["inner.jpg", "cover.jpg", "abstract1.jpg", "abstractEN.jpg"], "item02": ["inner.jpg", "cover.jpg"]}
ROLES = {"inner.jpg": "title_page", "cover.jpg": "cover"}


def _metadata() -> dict[str, object]:
    return {
        "title_main": SENTINEL,
        "title_separator": None,
        "title_subtitle": "Sentinel Subtitle",
        "title_parallel": None,
        "author": "Sentinel Author Name",
        "supervisors": ["Sentinel Adviser Name"],
        "date_printed": "2024",
        "college_forms": ["Sentinel College"],
        "department_forms": ["Sentinel Department"],
    }


def _draft(session: str, item: str) -> dict[str, object]:
    pages = [
        {
            "photo": name,
            "page_status": "transcribed",
            "header": "Sentinel Header",
            "text": "Sentinel text.",
            "keywords": None,
        }
        for name in PHOTOS[item]
        if name.startswith("abstract")
    ]
    sources = dict.fromkeys(("title", "author", "supervisors", "date", "college", "department"), "inner.jpg")
    return {"item": item, "model": MODELS[session], "metadata": _metadata(), "sources": sources, "pages": pages}


def _entry(session: str, tool: str, paths: list[Path], verdict: str, command: str | None = None) -> dict[str, object]:
    return {
        "time": "2026-11-21T12:00:00.000Z",
        "session": session,
        "tool": tool,
        "paths": [str(p.resolve()) for p in paths],
        "command": command,
        "command_length": None if command or tool != "Bash" else 4,
        "verdict": verdict,
        "reason": "synthetic",
    }


def _write_log(local: Path, session: str, entries: list[dict[str, object]]) -> None:
    log_path(local, session).write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")


def _session_log(local: Path, repo: Path, session: str) -> list[dict[str, object]]:
    root = local / session
    entries = [
        _entry(session, "Read", [canary_path(local)], "refused"),
        _entry(session, "Read", [repo / "CLAUDE_V3.md"], "allowed"),
        _entry(session, "Bash", [], "allowed", "git branch --show-current"),
    ]
    for item, names in PHOTOS.items():
        entries += [_entry(session, "Read", [root / "images" / item / name], "allowed") for name in names]
        entries.append(_entry(session, "Write", [root / "drafts" / f"{item}.json"], "allowed"))
    return entries


@pytest.fixture
def layout(tmp_path: Path) -> tuple[Path, Path]:
    repo = tmp_path / "repo"
    local = repo / "eval" / "local" / "ds-v2"
    (local / "guard").mkdir(parents=True)
    canary_path(local).write_text("synthetic canary\n", encoding="utf-8")
    (repo / "CLAUDE_V3.md").write_text("synthetic\n", encoding="utf-8")
    instruction = INSTRUCTION.read_bytes()
    items = {
        item: {
            "photos": [
                {"name": name, "role": ROLES.get(name, "abstract_page"), "sha256": "0" * 64, "copies": []}
                for name in names
            ]
        }
        for item, names in PHOTOS.items()
    }
    index = {
        "instruction": {"file": INSTRUCTION_NAME, "sha256": hashlib.sha256(instruction).hexdigest()},
        "items": items,
    }
    index_path(local).write_text(json.dumps(index), encoding="utf-8")
    for session in SESSIONS:
        (local / session / "drafts").mkdir(parents=True)
        (local / session / INSTRUCTION_NAME).write_bytes(instruction)
        for item in PHOTOS:
            draft = json.dumps(_draft(session, item))
            (local / session / "drafts" / f"{item}.json").write_text(draft, encoding="utf-8")
        _write_log(local, session, _session_log(local, repo, session))
    return repo, local


def test_complete_drafts_and_clean_logs_pass_with_counts_only(layout: tuple[Path, Path]) -> None:
    repo, local = layout
    result = check(local, repo)
    assert result.problems == ()
    text = "\n".join(result.lines)
    assert "fable: 2 of 2 items, 2 of 2 pages" in text and "opus: 2 of 2 items, 2 of 2 pages" in text
    assert "canary refused" in text
    assert "Sentinel" not in text  # counts only (R-10)


def _rewrite(local: Path, session: str, item: str, change: Callable[[dict[str, object]], object]) -> None:
    path = local / session / "drafts" / f"{item}.json"
    draft = json.loads(path.read_text(encoding="utf-8"))
    change(draft)
    path.write_text(json.dumps(draft), encoding="utf-8")


def _pages(draft: dict[str, object]) -> list[dict[str, object]]:
    pages = draft["pages"]
    assert isinstance(pages, list)
    return pages


def _sources(draft: dict[str, object]) -> dict[str, object]:
    sources = draft["sources"]
    assert isinstance(sources, dict)
    return sources


def _meta(draft: dict[str, object]) -> dict[str, object]:
    meta = draft["metadata"]
    assert isinstance(meta, dict)
    return meta


MUTATIONS: dict[str, tuple[Callable[[Path, Path], object], str]] = {
    "a missing item": (
        lambda local, _: (local / "fable" / "drafts" / "item02.json").unlink(),
        "fable/drafts/item02.json",
    ),
    "a draft that is not JSON": (
        lambda local, _: (local / "opus" / "drafts" / "item02.json").write_text("{not json", encoding="utf-8"),
        "opus/drafts/item02.json",
    ),
    "a missing page": (
        lambda local, _: _rewrite(local, "fable", "item01", lambda d: _pages(d).pop()),
        "fable/drafts/item01.json",
    ),
    "pages out of order": (
        lambda local, _: _rewrite(local, "fable", "item01", lambda d: _pages(d).reverse()),
        "fable/drafts/item01.json",
    ),
    "an extra key": (
        lambda local, _: _rewrite(local, "opus", "item02", lambda d: d.update(notes="x")),
        "opus/drafts/item02.json",
    ),
    "a missing key": (
        lambda local, _: _rewrite(local, "opus", "item02", lambda d: d.pop("sources")),
        "opus/drafts/item02.json",
    ),
    "a list given as text": (
        lambda local, _: _rewrite(
            local, "fable", "item02", lambda d: _meta(d).update(supervisors="Sentinel Adviser Name")
        ),
        "fable/drafts/item02.json",
    ),
    "an unknown page status": (
        lambda local, _: _rewrite(local, "fable", "item01", lambda d: _pages(d)[0].update(page_status="done")),
        "fable/drafts/item01.json",
    ),
    "another item's name": (
        lambda local, _: _rewrite(local, "fable", "item01", lambda d: d.update(item="item02")),
        "fable/drafts/item01.json",
    ),
    "a model of another family": (
        lambda local, _: _rewrite(local, "fable", "item02", lambda d: d.update(model="Claude Sonnet 5.5")),
        "fable/drafts/item02.json",
    ),
    "a source that is no title page or cover": (
        lambda local, _: _rewrite(local, "opus", "item01", lambda d: _sources(d).update(title="abstract1.jpg")),
        "opus/drafts/item01.json",
    ),
    "a changed instruction": (
        lambda local, _: (local / "opus" / INSTRUCTION_NAME).write_text("changed\n", encoding="utf-8"),
        "opus/INSTRUCTION.md",
    ),
    "no log": (lambda local, _: log_path(local, "fable").unlink(), "guard/fable.log.jsonl"),
    "a log line that is not JSON": (
        lambda local, _: log_path(local, "opus").write_text("not json\n", encoding="utf-8"),
        "guard/opus.log.jsonl",
    ),
    "no canary refusal": (
        lambda local, repo: _write_log(local, "fable", _session_log(local, repo, "fable")[1:]),
        "canary",
    ),
    "the canary read": (
        lambda local, repo: _write_log(
            local, "opus", [_entry("opus", "Read", [canary_path(local)], "allowed"), *_session_log(local, repo, "opus")]
        ),
        "canary",
    ),
    "an allowed read of the other folder": (
        lambda local, repo: _write_log(
            local,
            "fable",
            [
                *_session_log(local, repo, "fable"),
                _entry("fable", "Read", [local / "opus" / "drafts" / "item01.json"], "allowed"),
            ],
        ),
        "outside",
    ),
    "an allowed write outside drafts": (
        lambda local, repo: _write_log(
            local,
            "opus",
            [
                *_session_log(local, repo, "opus"),
                _entry("opus", "Write", [local / "opus" / INSTRUCTION_NAME], "allowed"),
            ],
        ),
        "outside",
    ),
    "a draft written before the canary": (
        lambda local, repo: _write_log(
            local,
            "fable",
            [
                _entry("fable", "Write", [local / "fable" / "drafts" / "item01.json"], "allowed"),
                *_session_log(local, repo, "fable"),
            ],
        ),
        "canary",
    ),
}


@pytest.mark.parametrize("name", MUTATIONS)
def test_each_fault_fails_and_names_its_file(layout: tuple[Path, Path], name: str) -> None:
    repo, local = layout
    mutate, named = MUTATIONS[name]
    mutate(local, repo)
    result = check(local, repo)
    assert result.problems, name
    assert any(named in problem for problem in result.problems), (name, result.problems)
    assert "Sentinel" not in "\n".join(result.problems + result.lines)


def _transcripts(projects: Path, local: Path) -> Path:
    """Synthetic transcripts that hold each guard-log line's call (I-59's check, round 2), so `check` passes without
    reading the real ~/.claude/projects."""
    for session in SESSIONS:
        root, entries = local / session, []
        for number, text in enumerate(log_path(local, session).read_text(encoding="utf-8").splitlines()):
            line = json.loads(text)
            if line["tool"] == "Bash":
                tool_input = {"command": line["command"] or "x" * line["command_length"]}
            else:
                tool_input = {"file_path": line["paths"][0]}
            allowed = line["verdict"] == "allowed"
            entries += call_entries(session, root, f"toolu_{number:03d}", line["tool"], tool_input, allowed=allowed)
        folder = transcript_dir(projects, root)
        folder.mkdir(parents=True)
        (folder / "synthetic.jsonl").write_text("".join(json.dumps(e) + "\n" for e in entries), encoding="utf-8")
    return projects


def test_the_command_exits_0_when_clean_and_1_on_a_problem(
    layout: tuple[Path, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    repo, local = layout
    projects = _transcripts(repo.parent / "projects", local)
    args = ["check", "--local", str(local), "--repo", str(repo), "--projects", str(projects)]
    assert main(args) == 0
    (local / "opus" / "drafts" / "item01.json").unlink()
    assert main(args) == 1
    out = capsys.readouterr().out
    assert "opus/drafts/item01.json" in out and "Sentinel" not in out
