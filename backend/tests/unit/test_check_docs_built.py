"""The doc lint on CLAUDE_V3_BUILT.md, the plan's current truth (S-39; D-35). Like HISTORY's continuations it is read
when present: item 1 its revision header and END line; item 2 its citations, no definition or record in it, and every
"CLAUDE_V3_BUILT §N" pointer in a living doc naming one of its labels; item 5 a change to it raises the revision, it is
new since a base without it and never goes once at the base; item 6 its patterns; item 7 its 40 KB budget and 50 KB
limit (kept text at a kickoff) and its 220-character lines. Tiny synthetic doc sets in a temporary folder, never the
repo's docs; test_check_docs.py holds the rest."""

import shutil
import stat
import subprocess
from pathlib import Path

import pytest
from test_check_docs import DOCS, HISTORY, PLAN, RULES, _filler, _kickoff, _lint

BUILT = "CLAUDE_V3_BUILT.md"
BUILT_TEXT = (
    "# CLAUDE_V3_BUILT.md — synthetic\n\n"
    "Doc set revision: r1 · 2026-01-01\n\n"
    "## §4 Architecture (as built)\n\n"
    "4.2 Repo layout: tools/check_docs.py.\n\n"
    "END OF CLAUDE_V3_BUILT.md\n"
)
POINTER = "Built: CLAUDE_V3_BUILT §4.2.\n"
BUILT_OVER = 540  # 540 lines of 95 bytes: 51,300 bytes, above the 50 KB limit (Q3 (a) of [DOC r40])
BUILT_BETWEEN = 450  # 42,750 bytes: over the 40 KB budget, under the limit
GIT = shutil.which("git")  # a full path, so no partial-path process start


def _docs(revision: int = 1, built: str | None = BUILT_TEXT, plan_extra: str = "") -> dict[str, str]:
    """DOCS at `revision` (a [DOC rN] entry for each), with the built file unless `built` is None."""
    docs = {
        RULES: DOCS[RULES].replace("r1", f"r{revision}"),
        PLAN: DOCS[PLAN]
        .replace("revision: r1", f"revision: r{revision}")
        .replace("END OF CLAUDE_V3.md", plan_extra + "END OF CLAUDE_V3.md"),
        HISTORY: DOCS[HISTORY] + "".join(f"\n## [DOC r{n}] 2026-01-0{n} — x\n" for n in range(2, revision + 1)),
    }
    if built is not None:
        docs[BUILT] = built.replace("revision: r1", f"revision: r{revision}")
    return docs


def _added(text: str, line: str) -> str:
    """The built file with `line` added just above its END line."""
    return text.replace("END OF CLAUDE_V3_BUILT.md", line + "\n\nEND OF CLAUDE_V3_BUILT.md")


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


def test_a_built_file_new_since_the_base_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # S-39's own PR: the base holds no built file; the docs add it, with the plan pointing to one of its labels.
    code, out = _lint_pair(_docs(1, built=None), _docs(2, plan_extra=POINTER), tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out


def test_a_built_file_with_another_revision_fails_item_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(2)
    docs[BUILT] = BUILT_TEXT  # still r1
    code, out = _lint_pair(_docs(1, built=None), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 1] header revisions differ: {PLAN} r2, {BUILT} r1" in out


def test_a_built_file_without_its_end_line_fails_item_1(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(2)
    docs[BUILT] = docs[BUILT].replace("END OF CLAUDE_V3_BUILT.md\n", "")
    code, out = _lint_pair(_docs(1, built=None), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 1] the last non-empty line of {BUILT} is not exactly 'END OF CLAUDE_V3_BUILT.md'" in out


def test_an_id_cited_in_the_built_file_must_be_defined(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(2)
    docs[BUILT] = docs[BUILT].replace("tools/check_docs.py.", "tools/check_docs.py (D-99).")
    code, out = _lint_pair(_docs(1, built=None), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 2] D-99 is cited but not defined (first at {BUILT}:7)" in out


@pytest.mark.parametrize(
    "line",
    [
        "- R-99 A rule in the wrong file.",
        "| D-99 | Accepted (explicit, 2026-01-01) | a decision | — | — |",
        "| 9 | S-99 | A step | docs | P0 | Proposed | — | b | — |",
        "## [I-99 CLOSED] 2026-01-01 — a closed issue",
        "## [DOC r9] 2026-01-01 — an entry",
    ],
    ids=["rule", "decision row", "step row", "closed issue", "doc entry"],
)
def test_a_definition_or_record_in_the_built_file_fails_item_2(
    line: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(2)
    docs[BUILT] = _added(docs[BUILT], line)
    code, out = _lint_pair(_docs(1, built=None), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 2] {BUILT}:9 defines or records" in out


@pytest.mark.parametrize("built", [BUILT_TEXT, None], ids=["the label missing", "the file missing"])
def test_a_pointer_that_names_no_label_of_the_built_file_fails_item_2(
    built: str | None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(2, built=built, plan_extra="Built: CLAUDE_V3_BUILT §4.9.\n")
    code, out = _lint_pair(_docs(1, built=None), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 2] CLAUDE_V3_BUILT §4.9 names no label of {BUILT} (first at {PLAN}:" in out


def test_a_built_file_at_the_base_cannot_disappear(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _lint_pair(_docs(1), _docs(2, built=None), tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 5] {BUILT} is at the base but missing" in out


@pytest.mark.skipif(GIT is None, reason="needs git")
def test_a_git_base_that_lists_the_built_file_but_cannot_read_it_fails_item_5(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # I-45's blobless clone: the base's tree lists the built file, but its blob cannot be read.
    repo = tmp_path / "repo"
    repo.mkdir()
    for name, text in _docs(1).items():
        (repo / name).write_text(text, encoding="utf-8")

    def git(*args: str) -> str:
        assert GIT is not None
        # A fixed argument list without a shell, in a repository this test made under tmp_path.
        done = subprocess.run([GIT, "-C", str(repo), *args], check=True, capture_output=True, encoding="utf-8")  # noqa: S603
        return done.stdout.strip()

    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=synthetic", "-c", "user.email=synthetic@example.invalid", "commit", "-q", "-m", "base")
    blob = git("rev-parse", f"HEAD:{BUILT}")
    loose = repo / ".git" / "objects" / blob[:2] / blob[2:]
    loose.chmod(stat.S_IREAD | stat.S_IWRITE)  # git writes objects read-only; Windows refuses to delete those
    loose.unlink()
    monkeypatch.chdir(repo)
    code: int = _lint().main(["--base", "HEAD"])
    out = capsys.readouterr().out
    assert code == 1, out
    assert f"FAIL [item 5] cannot read the base at HEAD: {BUILT} (" in out


def test_a_change_to_the_built_file_raises_the_revision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(1)
    docs[BUILT] = docs[BUILT].replace("tools/check_docs.py.", "tools/check_docs.py, changed.")
    code, out = _lint_pair(_docs(1), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert "FAIL [item 5] the docs changed but the revision did not go up (base r1, now r1)" in out


def test_a_key_in_the_built_file_fails_item_6(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    key = "-".join(["sk", "x" * 24])  # synthetic, built at runtime
    docs = _docs(2)
    docs[BUILT] = _added(docs[BUILT], f"a pasted {key}")
    code, out = _lint_pair(_docs(1, built=None), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 6] possible API key at {BUILT}:9" in out


def test_a_long_line_in_the_built_file_fails_item_7(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(2)
    docs[BUILT] = _added(docs[BUILT], "y" * 221)
    code, out = _lint_pair(_docs(1, built=None), docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 7] {BUILT}:9 has 221 characters" in out


def test_inside_a_step_a_built_file_over_its_limit_only_warns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(2)
    docs[BUILT] = _added(docs[BUILT], _filler("b", BUILT_OVER))
    code, out = _lint_pair(_docs(1), docs, tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out
    assert f"WARN [item 7] {BUILT} is 51," in out
    assert "(limit 50 KB): allowed inside a step" in out


def test_a_built_file_over_its_budget_warns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _docs(2)
    docs[BUILT] = _added(docs[BUILT], _filler("b", BUILT_BETWEEN))
    code, out = _lint_pair(_docs(1), docs, tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert f"WARN [item 7] {BUILT} is 42," in out
    assert "over the 40 KB budget" in out


def test_a_kickoff_keeping_a_built_file_over_its_limit_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base, docs = _kickoff()
    kept = _added(BUILT_TEXT, _filler("k", BUILT_OVER))
    base[BUILT], docs[BUILT] = kept, kept.replace("revision: r1", "revision: r2")
    code, out = _lint_pair(base, docs, tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert f"FAIL [item 7] {BUILT} keeps 51," in out
    assert "the kickoff of S-02" in out
