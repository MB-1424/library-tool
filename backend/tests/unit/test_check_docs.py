"""The doc lint's items 4 and 5 on tiny synthetic doc sets in a temporary folder, never the repo's docs. I-45: item 5
fails, naming what it could not read, when the base ref or a base doc is unreadable. Item 4 fails when §9 still holds a
Done spec, since CLAUDE.md §5 item 9 archives it at the kickoff that sets the step Done (owner, 2026-10-30)."""

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

REPO = Path(__file__).resolve().parents[3]
RULES, PLAN, HISTORY = "CLAUDE.md", "CLAUDE_V3.md", "CLAUDE_V3_HISTORY.md"

# The smallest doc set that passes items 1 to 4, 6 and 7: one step In progress with its spec and one [DOC r1] entry.
DOCS = {
    RULES: "Doc set revision: r1 · 2026-01-01\n",
    PLAN: (
        "Doc set revision: r1 · 2026-01-01 · Now: S-01 (In progress) · Next: —\n"
        "## §6 Step index\n"
        "| # | ID | Title | Type | Phase | State | Depends | Branch | PR / merge |\n"
        "|---|---|---|---|---|---|---|---|---|\n"
        "| 1 | S-01 | Synthetic step | build | P0 | In progress | — | b | — |\n"
        "## §9 Step specifications\n"
        "### S-01 — Synthetic step\n"
        "END OF CLAUDE_V3.md\n"
    ),
    HISTORY: "## [DOC r1] 2026-01-01 — synthetic\n",
}

# A Done step's spec with a complete STATUS, kept in §9 or archived in HISTORY.
DONE_SPEC = (
    "### S-01 — Done step\n"
    "STATUS · written 2026-01-01 on b1\n"
    "Merged: PR #1 · abc1234 · 2026-01-01\n"
    "Result: synthetic.\n"
    "Not verified: none\n"
)


def _with_done_step(archived: bool) -> dict[str, str]:
    """S-01 Done and S-02 In progress; S-01's spec sits in §9, or in HISTORY as `[S-01 RECORD]` when archived."""
    plan = (
        "Doc set revision: r1 · 2026-01-01 · Now: S-02 (In progress) · Next: —\n"
        "## §6 Step index\n"
        "| # | ID | Title | Type | Phase | State | Depends | Branch | PR / merge |\n"
        "|---|---|---|---|---|---|---|---|---|\n"
        "| 1 | S-01 | Done step | build | P0 | Done | — | b1 | PR #1 · abc1234 · 2026-01-01 |\n"
        "| 2 | S-02 | Current step | build | P0 | In progress | S-01 | b2 | — |\n"
        "## §9 Step specifications\n" + ("" if archived else DONE_SPEC) + "### S-02 — Current step\n"
        "END OF CLAUDE_V3.md\n"
    )
    record = "\n## [S-01 RECORD] 2026-01-01 — archived\n\n" + DONE_SPEC if archived else ""
    return {RULES: DOCS[RULES], PLAN: plan, HISTORY: DOCS[HISTORY] + record}


def _lint() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_docs", REPO / "tools" / "check_docs.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write(folder: Path, names: tuple[str, ...] = (RULES, PLAN, HISTORY), docs: dict[str, str] = DOCS) -> Path:
    folder.mkdir()
    for name in names:
        (folder / name).write_text(docs[name], encoding="utf-8")
    return folder


def _run(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *argv: str,
    docs: dict[str, str] = DOCS,
) -> tuple[int, str]:
    monkeypatch.chdir(_write(tmp_path / "work", docs=docs))
    code: int = _lint().main(list(argv))
    return code, capsys.readouterr().out


def test_an_unreadable_base_ref_fails_item_5(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # `git show` of a ref that does not resolve fails as it does in a blobless clone whose remote is gone.
    code, out = _run(tmp_path, monkeypatch, capsys, "--base", "no-such-ref")
    assert code == 1, out
    assert "FAIL [item 5]" in out
    assert "no-such-ref" in out
    assert "bootstrap" not in out


def test_a_base_folder_missing_a_doc_fails_item_5(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base = _write(tmp_path / "base", (RULES, PLAN))
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base))
    assert code == 1, out
    assert "FAIL [item 5]" in out
    assert HISTORY in out
    assert "bootstrap" not in out


def test_a_readable_unchanged_base_passes_item_5(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base = _write(tmp_path / "base")
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base))
    assert code == 0, out
    assert "FAIL" not in out
    assert "bootstrap" not in out


def test_a_done_spec_left_in_section_9_fails_item_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _with_done_step(archived=False)
    base = _write(tmp_path / "base", docs=docs)
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=docs)
    assert code == 1, out
    assert "FAIL [item 4]" in out
    assert "S-01" in out


def test_an_archived_done_spec_passes_item_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _with_done_step(archived=True)
    base = _write(tmp_path / "base", docs=docs)
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=docs)
    assert code == 0, out
    assert "FAIL" not in out
