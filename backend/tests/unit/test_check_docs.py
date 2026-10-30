"""I-45: the doc lint's item 5 fails, naming what it could not read, when the base ref or a base doc is unreadable; it
never passes on such a base. Each test lints a tiny synthetic doc set in a temporary folder, never the repo's docs."""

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


def _lint() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_docs", REPO / "tools" / "check_docs.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _write(folder: Path, names: tuple[str, ...] = (RULES, PLAN, HISTORY)) -> Path:
    folder.mkdir()
    for name in names:
        (folder / name).write_text(DOCS[name], encoding="utf-8")
    return folder


def _run(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], *argv: str
) -> tuple[int, str]:
    monkeypatch.chdir(_write(tmp_path / "work"))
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
