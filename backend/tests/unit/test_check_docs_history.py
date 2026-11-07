"""The doc lint on a HISTORY continued in a file per quarter (S-10 round 4, AC-12; I-52). CLAUDE_V3_HISTORY.md's header
rule continues it in CLAUDE_V3_HISTORY_<year>Q<n>.md once it passes about 5,000 lines; the lint reads every such file
with it, oldest first, in items 1, 2, 4, 5, 6 and 7: an ID defined in either counts, and each file only grows from its
base. Tiny synthetic doc sets in a temporary folder, never the repo's docs; test_check_docs.py holds the rest."""

from pathlib import Path

import pytest
from test_check_docs import DOCS, DONE_SPEC, HISTORY, PLAN, RULES, _lint, _with_done_step

Q4, Q1 = "CLAUDE_V3_HISTORY_2026Q4.md", "CLAUDE_V3_HISTORY_2027Q1.md"
TOP = "# CLAUDE_V3_HISTORY_2026Q4.md — synthetic continuation\n"


def _at(revision: int, docs: dict[str, str], continuations: dict[str, str]) -> dict[str, str]:
    """`docs` with both headers at `revision` and the continuation files added."""
    raised = dict(docs)
    raised[RULES] = docs[RULES].replace("revision: r1", f"revision: r{revision}")
    raised[PLAN] = docs[PLAN].replace("revision: r1", f"revision: r{revision}")
    return {**raised, **continuations}


def _lint_pair(
    base: dict[str, str],
    docs: dict[str, str],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> tuple[int, str]:
    for folder, files in (("base", base), ("work", docs)):
        (tmp_path / folder).mkdir()
        for name, text in files.items():
            (tmp_path / folder / name).write_text(text, encoding="utf-8")
    monkeypatch.chdir(tmp_path / "work")
    code: int = _lint().main(["--base-dir", str(tmp_path / "base")])
    return code, capsys.readouterr().out


def test_the_newest_doc_entry_may_be_in_the_continuation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _at(2, DOCS, {Q4: TOP + "\n## [DOC r2] 2026-01-02 — synthetic\n"})
    code, out = _lint_pair(dict(DOCS), docs, tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out


def test_every_quarters_file_is_read_and_no_other(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # A file outside the pattern is not HISTORY: its r9 would otherwise be the newest entry and fail item 1.
    docs = _at(
        3,
        DOCS,
        {
            Q4: TOP + "\n## [DOC r2] 2026-01-02 — synthetic\n",
            Q1: "# CLAUDE_V3_HISTORY_2027Q1.md — synthetic\n\n## [DOC r3] 2027-01-02 — synthetic\n",
            "CLAUDE_V3_HISTORY_notes.md": "## [DOC r9] 2027-01-03 — not a continuation\n",
        },
    )
    code, out = _lint_pair(dict(DOCS), docs, tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out


def test_an_issue_closed_in_the_continuation_counts_as_defined(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _at(2, DOCS, {Q4: TOP + "\n## [I-07 CLOSED] 2026-01-02 — synthetic\n\n## [DOC r2] 2026-01-02 — x\n"})
    docs[PLAN] = docs[PLAN].replace("END OF CLAUDE_V3.md", "Cites I-07.\nEND OF CLAUDE_V3.md")
    code, out = _lint_pair(dict(DOCS), docs, tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out


def test_an_id_cited_in_the_continuation_must_be_defined(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _at(2, DOCS, {Q4: TOP + "\n## [DOC r2] 2026-01-02 — cites D-99\n"})
    code, out = _lint_pair(dict(DOCS), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 2] D-99 is cited but not defined (first at {Q4}:3)" in out


@pytest.mark.parametrize(
    ("status", "passes"),
    [(DONE_SPEC, True), (DONE_SPEC.replace("Not verified: none\n", ""), False)],
    ids=["a complete STATUS", "no Not verified line"],
)
def test_a_record_archived_in_the_continuation_is_read_and_checked(
    status: str,
    passes: bool,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # The kickoff archives S-01's spec into the newest HISTORY file: item 2 finds its record there, item 4 checks it.
    record = f"\n## [S-01 RECORD] 2026-01-02 — archived\n\n{status}\n## [DOC r2] 2026-01-02 — x\n"
    docs = _at(2, _with_done_step(archived=True), {Q4: TOP + record})
    docs[HISTORY] = DOCS[HISTORY]
    code, out = _lint_pair(_with_done_step(archived=False), docs, tmp_path, monkeypatch, capsys)
    assert (code == 0) is passes, out
    assert ("FAIL [item 4] [S-01 RECORD] STATUS has no 'Not verified:' line" in out) is not passes
    assert "[item 2]" not in out


def test_the_continuation_only_grows_from_its_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base = _at(2, DOCS, {Q4: TOP + "\n## [DOC r2] 2026-01-02 — synthetic\n"})
    docs = _at(3, DOCS, {Q4: TOP + "\n## [DOC r2] 2026-01-02 — rewritten\n\n## [DOC r3] 2026-01-03 — x\n"})
    code, out = _lint_pair(base, docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 5] {Q4} is not append-only: the base is not a prefix (first difference at line 3)" in out


def test_a_continuation_at_the_base_cannot_disappear(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base = _at(2, DOCS, {Q4: TOP + "\n## [I-07 CLOSED] 2026-01-02 — synthetic\n\n## [DOC r2] 2026-01-02 — x\n"})
    docs = _at(3, DOCS, {})
    docs[HISTORY] = DOCS[HISTORY] + "\n## [DOC r3] 2026-01-03 — x\n"
    code, out = _lint_pair(base, docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 5] {Q4} is at the base but missing" in out
    assert "FAIL [item 5] I-07 is defined at the base but no longer defined" in out


def test_a_key_in_the_continuation_fails_item_6(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    key = "-".join(["sk", "x" * 24])  # synthetic, built at runtime
    docs = _at(2, DOCS, {Q4: TOP + f"\n## [DOC r2] 2026-01-02 — x\n\n- a pasted {key}\n"})
    code, out = _lint_pair(dict(DOCS), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 6] possible API key at {Q4}:5" in out


def test_documentation_domains_listed_in_the_continuation_count(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    entry = "\n## [DOC r2] 2026-01-02 — x\n\n- Documentation domains: docs.example.org\n"
    docs = _at(2, DOCS, {Q4: TOP + entry})
    docs[PLAN] = docs[PLAN].replace("END OF CLAUDE_V3.md", "See https://docs.example.org/page.\nEND OF CLAUDE_V3.md")
    code, out = _lint_pair(dict(DOCS), docs, tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "WARN [item 6]" not in out


def test_a_long_line_in_the_continuation_fails_item_7(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _at(2, DOCS, {Q4: TOP + "\n## [DOC r2] 2026-01-02 — x\n\n" + "y" * 221 + "\n"})
    code, out = _lint_pair(dict(DOCS), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 7] {Q4}:5 has 221 characters" in out


def test_an_older_history_file_is_frozen_once_a_newer_one_is_at_the_base(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # Decision 3 (a) of [DOC r26]: with 2026Q4 at the base, CLAUDE_V3_HISTORY.md never changes again, not even by an
    # entry appended at its end; new entries go to the newest file.
    base = _at(2, DOCS, {Q4: TOP + "\n## [DOC r2] 2026-01-02 — x\n"})
    docs = _at(3, DOCS, {Q4: base[Q4] + "\n## [DOC r3] 2026-01-03 — x\n"})
    docs[HISTORY] = DOCS[HISTORY] + "\n## [I-07 CLOSED] 2026-01-03 — appended to the old file\n"
    code, out = _lint_pair(base, docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 5] {HISTORY} is frozen: {Q4}, a newer HISTORY file, is at the base" in out


def test_the_newest_file_at_the_base_may_still_take_its_last_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # As CLAUDE_V3_HISTORY.md took [I-52 CLOSED] when CLAUDE_V3_HISTORY_2026Q4.md began: the next quarter's file is not
    # at the base yet, so the base's newest file still grows in the change that starts it.
    base = _at(2, DOCS, {Q4: TOP + "\n## [DOC r2] 2026-01-02 — x\n"})
    pointer = "\n## [I-07 CLOSED] 2027-01-01 — continued in CLAUDE_V3_HISTORY_2027Q1.md\n"
    docs = _at(3, DOCS, {Q4: base[Q4] + pointer, Q1: "# CLAUDE_V3_HISTORY_2027Q1.md\n\n## [DOC r3] 2027-01-02 — x\n"})
    code, out = _lint_pair(base, docs, tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out
