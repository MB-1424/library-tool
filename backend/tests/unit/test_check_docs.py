"""The doc lint's items 4, 5 and 7 on tiny synthetic doc sets in a temporary folder, never the repo's docs. I-45: item 5
fails, naming what it could not read, when the base ref or a base doc is unreadable. Item 4 fails when §9 still holds a
Done spec, since CLAUDE.md §5 item 9 archives it at the kickoff that sets the step Done (owner, 2026-10-30). I-47: item
4 also checks the STATUS of each `[S-xx RECORD]` added since the base, so an archived STATUS cannot skip the checks;
I-55 (S-39): it counts every §9 STATUS's lines in the round that writes it, whatever the step's state.
Item 7's size limits (owner, 2026-11-06; CLAUDE.md §5 item 12): inside a step a doc may pass them and the lint warns; a
kickoff (the header's Now differs from the base's) fails when the text it keeps from the base still passes one. S-39
restored CLAUDE_V3.md's 125 KB budget and 135 KB limit."""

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


def _archived_since_base(record: str) -> tuple[dict[str, str], dict[str, str]]:
    """The base (r1) still holds S-01's spec in §9; the docs (r2) hold `record` as a new `[S-01 RECORD]` instead."""
    docs = _with_done_step(archived=True)
    docs[RULES] = docs[RULES].replace("r1", "r2")
    docs[PLAN] = docs[PLAN].replace("revision: r1", "revision: r2")
    record_entry = "\n## [S-01 RECORD] 2026-01-01 — archived\n\n" + record
    docs[HISTORY] = DOCS[HISTORY] + record_entry + "\n## [DOC r2] 2026-01-02 — x\n"
    return _with_done_step(archived=False), docs


EXTRA_LINES = "".join(f"Evidence {n}: synthetic\n" for n in range(11))  # DONE_SPEC's 4 counted lines + 11 = 15
BAD_RECORDS = {
    "Merged: —": DONE_SPEC.replace("Merged: PR #1 · abc1234 · 2026-01-01", "Merged: —"),
    "no Not verified line": DONE_SPEC.replace("Not verified: none\n", ""),
    "16 counted lines": DONE_SPEC + EXTRA_LINES + "Evidence 11: synthetic\n",
}


@pytest.mark.parametrize("name", list(BAD_RECORDS))
def test_a_new_record_with_an_incomplete_status_fails_item_4(
    name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base_docs, docs = _archived_since_base(BAD_RECORDS[name])
    base = _write(tmp_path / "base", docs=base_docs)
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=docs)
    assert code == 1, out
    assert "FAIL [item 4] [S-01 RECORD]" in out


def test_a_new_record_with_a_complete_status_of_15_lines_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    base_docs, docs = _archived_since_base(DONE_SPEC + EXTRA_LINES)
    base = _write(tmp_path / "base", docs=base_docs)
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=docs)
    assert code == 0, out
    assert "FAIL" not in out


def test_a_record_already_in_the_base_is_not_checked_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _archived_since_base(BAD_RECORDS["Merged: —"])[1]
    base = _write(tmp_path / "base", docs=docs)
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=docs)
    assert code == 0, out
    assert "FAIL" not in out


def test_the_repositorys_s_08_record_passes_item_4(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # The real record, read from the working tree (no git history: the Windows job's checkout is shallow), checked as a
    # new record in the synthetic doc set; it cites IDs this set does not define, so only item 4 is asserted.
    history = (REPO / HISTORY).read_text(encoding="utf-8")
    start = history.index("## [S-08 RECORD]")
    record = history[history.index("\n", start) + 1 : history.index("\n## ", start)]
    base_docs, docs = _archived_since_base(record)
    base = _write(tmp_path / "base", docs=base_docs)
    out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=docs)[1]
    assert "Merged: PR #24" in record
    assert "[item 4]" not in out


def _filler(tag: str, lines: int) -> str:
    """Distinct 95-byte lines with no ID, URL or key in them."""
    return "".join(f"filler {tag} {n:04d} {'x' * 80}\n" for n in range(lines))


PLAN_OVER = 1500  # 1,500 lines of 95 bytes: 142,500 bytes, above CLAUDE_V3.md's 135 KB limit
RULES_OVER = 220  # 220 lines of 95 bytes: above CLAUDE.md's 200 lines and 20,000 bytes
# S-39 restored CLAUDE_V3.md's 125 KB budget and 135 KB limit, raised to 145 KB and 160 KB for a time by Q11 of
# CLAUDE_V3_HISTORY_2026Q4.md [DOC r33]; 1,350 lines (128,250 bytes) sit between the budget and the limit.
PLAN_BETWEEN = 1350


def _in_step(plan_added: str = "", rules_added: str = "") -> tuple[dict[str, str], dict[str, str]]:
    """A later round of S-01: the base is DOCS (r1, Now S-01); the docs (r2) add text to S-01's spec or CLAUDE.md."""
    spec = "### S-01 — Synthetic step\n"
    docs = {
        RULES: "Doc set revision: r2 · 2026-01-02\n" + rules_added,
        PLAN: DOCS[PLAN].replace("revision: r1", "revision: r2").replace(spec, spec + plan_added),
        HISTORY: DOCS[HISTORY] + "\n## [DOC r2] 2026-01-02 — synthetic\n",
    }
    return dict(DOCS), docs


def _kickoff(
    kept: str = "", archived: str = "", added: str = "", rules_kept: str = "", rules_added: str = ""
) -> tuple[dict[str, str], dict[str, str]]:
    """The base (r1) ends S-01, In review; the docs (r2) begin S-02 with S-01 Done and its spec archived. `kept` is in
    §4 at both, `archived` in S-01's spec (which moves to HISTORY), `added` in S-02's new spec; `rules_kept` is in
    CLAUDE.md at both, `rules_added` only in the docs."""
    s01 = "### S-01 — Done step\n" + archived + DONE_SPEC.split("\n", 1)[1]

    def plan(revision: int, now: str, rows: str, specs: str) -> str:
        return (
            f"Doc set revision: r{revision} · 2026-01-0{revision} · Now: {now} · Next: —\n"
            "## §4 Architecture\n" + kept + "## §6 Step index\n"
            "| # | ID | Title | Type | Phase | State | Depends | Branch | PR / merge |\n"
            "|---|---|---|---|---|---|---|---|---|\n"
            + rows
            + "## §9 Step specifications\n"
            + specs
            + "END OF CLAUDE_V3.md\n"
        )

    base = {
        RULES: "Doc set revision: r1 · 2026-01-01\n" + rules_kept,
        PLAN: plan(1, "S-01 (In review)", "| 1 | S-01 | Done step | build | P0 | In review | — | b1 | — |\n", s01),
        HISTORY: DOCS[HISTORY],
    }
    rows = (
        "| 1 | S-01 | Done step | build | P0 | Done | — | b1 | PR #1 · abc1234 · 2026-01-01 |\n"
        "| 2 | S-02 | Next step | build | P0 | In progress | S-01 | b2 | — |\n"
    )
    docs = {
        RULES: "Doc set revision: r2 · 2026-01-02\n" + rules_kept + rules_added,
        PLAN: plan(2, "S-02 (In progress)", rows, "### S-02 — Next step\n" + added),
        HISTORY: DOCS[HISTORY]
        + "\n## [S-01 RECORD] 2026-01-02 — archived\n\n"
        + s01
        + "\n## [DOC r2] 2026-01-02 — x\n",
    }
    return base, docs


def _lint_pair(
    pair: tuple[dict[str, str], dict[str, str]],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> tuple[int, str]:
    base = _write(tmp_path / "base", docs=pair[0])
    return _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=pair[1])


def test_inside_a_step_a_plan_over_its_limit_only_warns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _lint_pair(_in_step(plan_added=_filler("p", PLAN_OVER)), tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out
    assert "WARN [item 7] CLAUDE_V3.md is 142," in out
    assert "allowed inside a step" in out


def test_inside_a_step_a_rules_file_over_its_limits_only_warns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _lint_pair(_in_step(rules_added=_filler("r", RULES_OVER)), tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out
    assert "WARN [item 7] CLAUDE.md is 221 lines" in out
    assert "WARN [item 7] CLAUDE.md is 20," in out


def test_a_kickoff_that_archives_the_excess_passes_and_the_new_steps_text_only_warns(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    pair = _kickoff(
        archived=_filler("a", PLAN_OVER), added=_filler("n", PLAN_OVER), rules_added=_filler("r", RULES_OVER)
    )
    assert len(pair[0][PLAN].encode("utf-8")) > 135_000  # the base was over the limit before the kickoff
    code, out = _lint_pair(pair, tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out
    assert "WARN [item 7] CLAUDE_V3.md is 142," in out
    assert "WARN [item 7] CLAUDE.md is 221 lines" in out


def test_a_kickoff_that_keeps_a_plan_over_its_limit_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _lint_pair(_kickoff(kept=_filler("k", PLAN_OVER)), tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert "FAIL [item 7] CLAUDE_V3.md keeps 142," in out
    assert "the kickoff of S-02" in out


def test_a_kickoff_that_keeps_a_rules_file_over_its_limits_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _lint_pair(_kickoff(rules_kept=_filler("r", RULES_OVER)), tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert "FAIL [item 7] CLAUDE.md keeps 220 lines" in out  # its header line is rewritten, not kept
    assert "FAIL [item 7] CLAUDE.md keeps 20," in out


# S-39: CLAUDE_V3.md's 125 KB budget and 135 KB limit restored; the first two tests fail on the r39 lint (145, 160 KB).


def test_a_kickoff_keeping_a_plan_over_the_restored_limit_fails_naming_no_temporary_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _lint_pair(_kickoff(kept=_filler("k", PLAN_OVER)), tmp_path, monkeypatch, capsys)
    assert code == 1, out
    assert "FAIL [item 7] CLAUDE_V3.md keeps 142," in out
    assert "(limit 135 KB)" in out
    assert "temporary" not in out


def test_inside_a_step_a_plan_between_the_budget_and_the_limit_warns_of_the_budget(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _lint_pair(_in_step(plan_added=_filler("p", PLAN_BETWEEN)), tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "WARN [item 7] CLAUDE_V3.md is 128," in out
    assert "over the 125 KB budget" in out
    assert "limit 135 KB" not in out


def test_a_kickoff_keeping_a_plan_between_the_budget_and_the_limit_passes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    code, out = _lint_pair(_kickoff(kept=_filler("k", PLAN_BETWEEN)), tmp_path, monkeypatch, capsys)
    assert code == 0, out
    assert "FAIL" not in out


# I-55 (S-39): item 4 counts a STATUS's lines in the round that writes it, whatever the step's state.
STATUS_15 = "STATUS · written 2026-01-01 on b\nMerged: —\nResult: synthetic.\nNot verified: none\n" + EXTRA_LINES


def _with_status(state: str, status: str) -> dict[str, str]:
    """DOCS with S-01 in `state` and `status` under its §9 heading, the appendix's heading closing it as in the plan."""
    plan = DOCS[PLAN].replace("(In progress)", f"({state})").replace("| In progress |", f"| {state} |")
    spec = "### S-01 — Synthetic step\n"
    return {**DOCS, PLAN: plan.replace(spec, spec + status + "## Appendix A — Templates\n")}


@pytest.mark.parametrize("state", ["In progress", "In review"])
def test_a_status_over_15_counted_lines_fails_item_4_before_its_step_is_done(
    state: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    docs = _with_status(state, STATUS_15 + "Evidence 11: synthetic\n")
    base = _write(tmp_path / "base", docs=docs)
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=docs)
    assert code == 1, out
    assert "FAIL [item 4] S-01 STATUS has 16 counted lines (maximum 15)" in out


def test_a_status_of_15_counted_lines_with_later_evidence_passes_before_its_step_is_done(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    later = "Later evidence (r2, 2026-01-02): CI green\n  on both jobs\n"
    docs = _with_status("In review", STATUS_15 + later)
    base = _write(tmp_path / "base", docs=docs)
    code, out = _run(tmp_path, monkeypatch, capsys, "--base-dir", str(base), docs=docs)
    assert code == 0, out
    assert "FAIL" not in out
