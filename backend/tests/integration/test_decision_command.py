"""S-15's scoring command on stubbed blind runs (AC-1, AC-4, AC-5; evals/decision/__main__.py): it opens nothing before
the owner's sitting is over; with a stand-in for that sitting it scores the sealed runs as they are, writes their
records once, and picks by errors planted here and counted by hand; an event the owner cleared counts nowhere; the
masked mode prints counts alone. Synthetic photos, references and answers only (R-10)."""

import dataclasses
import json
import re
from pathlib import Path
from typing import Any

import pytest
from blind_world import ITEM_RUNS, ITEMS, LOOP, SETUPS, TITLE, Planted, World, quicken, world
from ds_v2_synthetic import ARABIC_TEXT, EXTRACTION
from fake_api import ok

from evals.dataset import load_dataset
from evals.decision.__main__ import DecisionError, Sitting, main, masked, score
from evals.decision.parts import measured
from evals.decision.readings import Event, Truth, readings
from evals.followups import follow_up
from evals.named import named_plan
from evals.references import DS_V2
from evals.rescore import rescore
from evals.scoring import METADATA_BURDEN, strict_operand
from evals.stored import read_executions

METADATA_X, METADATA_Y, ABSTRACT_X, ABSTRACT_Y = SETUPS  # Sonnet's are x, Opus's y
X, Y = f"{METADATA_X} + {ABSTRACT_X}", f"{METADATA_Y} + {ABSTRACT_Y}"
# Sonnet: one letter too many in one author, each run: 1 character in 1 of 4 items. Opus: the last word of a page
# dropped in one run, 6 characters: 2 in 1 of 4 items.
SMALL: Planted = {
    ("sonnet", "item07", TITLE): [{"author": "Sentinel Authors"}] * 3,
    ("opus", "item05", "abstract2.jpg"): [{"text": "phi chi psi"}],
}


@pytest.fixture(scope="module")
def blind(tmp_path_factory: pytest.TempPathFactory) -> World:
    return world(tmp_path_factory.mktemp("decision"))


@pytest.fixture(autouse=True)
def quick(monkeypatch: pytest.MonkeyPatch) -> None:
    quicken(monkeypatch)


def _run(blind: World, runs: Path, planted: Planted) -> Path:
    """The finished blind run's folder."""
    assert blind.command(runs, blind.fake(planted)).code == 0
    (folder,) = runs.iterdir()
    return folder


def _score(blind: World, runs: Path, sitting: Sitting | None = Sitting(DS_V2)) -> tuple[list[str], dict[str, Any]]:  # noqa: B008
    lines: list[str] = []
    folder = score(runs, blind.layout.dataset, "S-15", EXTRACTION, sitting, emit=lines.append)
    (verdict,) = json.loads((folder / "scores.json").read_text(encoding="utf-8"))
    assert (folder / "report.md").read_text(encoding="utf-8") == "\n".join(lines) + "\n"
    return lines, verdict


def _bytes(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def _latest(runs: Path) -> Path:
    return max(runs.glob("s15-decision-*"), key=lambda folder: folder.name)


def _gates(verdict: dict[str, Any], pairing: str) -> dict[str, bool]:
    (found,) = [entry["gates"] for entry in verdict["pairings"] if entry["pairing"] == pairing]
    return {name: passed for name, (passed, _) in found.items()}


def test_nothing_is_opened_before_the_sitting_is_over(
    blind: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    runs = tmp_path / "runs"
    folder = _run(blind, runs, SMALL)
    before = _bytes(runs)

    def opened(*_: object) -> None:
        pytest.fail("a stored output was opened")

    for name in ("stored", "read_executions", "record_of", "_truth"):
        monkeypatch.setattr(f"evals.decision.__main__.{name}", opened)
    with pytest.raises(DecisionError, match="the owner's blind sitting on S-15's run is not over"):
        score(runs, blind.layout.dataset, "S-15", EXTRACTION, None)
    monkeypatch.setattr("evals.decision.__main__.REPO", tmp_path)
    assert main(["--step", "S-15"]) == 1  # the command itself has no sitting to give before round 2
    assert capsys.readouterr().out.startswith(
        "decision: refused: the owner's blind sitting on S-15's run is not over: "
    )
    assert _bytes(runs) == before and [path.name for path in runs.iterdir()] == [folder.name]


def test_the_sealed_run_is_scored_whole_and_the_pick_is_the_one_counted_by_hand(blind: World, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    folder = _run(blind, runs, SMALL)
    raw = _bytes(folder)
    lines, verdict = _score(blind, runs)
    assert f"- The pick: **{X}**" in lines and verdict["picks"]["pick"] == [X]
    burdens = {entry["pairing"]: entry["burden"] for entry in verdict["pairings"]}
    assert burdens == {X: 0.25, Y: 0.5, f"{METADATA_X} + {ABSTRACT_Y}": 0.75, f"{METADATA_Y} + {ABSTRACT_X}": 0.0}
    assert all(_gates(verdict, pairing) == dict.fromkeys(("G-R", "G-A", "G-M", "G-L"), True) for pairing in (X, Y))
    assert "- r55's order of the tie-break would pick: " + X in lines  # the cheaper of two that are as fast
    assert "- r19's rule, unamended, would pick: none: no pairing passes the gates" in lines  # no abstract at low then
    assert f"  - {METADATA_X}: wrong item07 author 3" in lines  # one letter is beyond the lenient ruler too
    assert any(line.startswith("title_parts@v1") and "0 of 12" in line for line in lines)
    own = _bytes(folder)
    assert {name: own[name] for name in raw} == raw and set(own) - set(raw) == {"run.json", "scores.json", "report.md"}
    scores = json.loads(own["scores.json"])
    assert len(scores) == ITEM_RUNS and sum(s["burden"] for s in scores) == 3 * 1 + 6
    everything = [text for name, text in _bytes(runs).items() if "raw/" not in name]
    assert len(everything) == 6 and not any(b"Sentinel" in text for text in everything)
    again, _ = _score(blind, runs)
    assert again == lines and _bytes(folder) == own  # a later scoring leaves the run's own record as it is
    other = rescore(runs, blind.layout.dataset, folder.name, DS_V2, EXTRACTION, step="S-15", emit=lambda _: None)
    rescored = json.loads((other / "scores.json").read_text(encoding="utf-8"))
    assert [s | {"seconds": 0} for s in rescored] == [s | {"seconds": 0} for s in scores]


def test_a_wrong_year_counts_until_the_owner_clears_it(blind: World, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    folder = _run(blind, runs, {("sonnet", "item05", TITLE): [{"date_printed": "2025"}] * 2})
    years = [
        Event(METADATA_X, "item05", run.item_run.repeat, "wrong_year", "year")
        for run in read_executions(folder)
        if (found := run.result.metadata) and found.result and found.result.year == "2025"
    ]
    _, verdict = _score(blind, runs)
    assert _gates(verdict, X) == {"G-R": True, "G-A": True, "G-M": False, "G-L": True}
    assert verdict["picks"]["pick"] == [Y]
    cleared = Sitting(DS_V2, frozenset({years[0]}))
    lines, verdict = _score(blind, runs, cleared)
    assert all(_gates(verdict, X).values()) and "invented 0" in "".join(lines)
    (entry,) = [entry for entry in verdict["pairings"] if entry["pairing"] == X]
    assert (entry["critical"], entry["burden"]) == (1, pytest.approx(2 / 3 / 4))  # the digit is still one to fix
    record = json.loads((_latest(runs) / "run.json").read_text(encoding="utf-8"))
    assert record["cleared"] == [dataclasses.asdict(years[0])]


def test_a_year_that_misses_by_strokes_alone_is_no_wrong_year(blind: World, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    _run(blind, runs, {("sonnet", "item01", TITLE): [{"date_printed": "1445هـــ - 2024م"}] * 3})
    lines, verdict = _score(blind, runs)
    (x,) = [entry for entry in verdict["pairings"] if entry["pairing"] == X]
    assert x["gates"]["G-M"] == [True, "72 of 72, wrong years 0, invented 0"]
    assert (x["critical"], x["burden"]) == (0, pytest.approx(2 / 4))  # still two characters to take out
    assert f"  - {METADATA_X}: wrong item01 year 3 (lenient)" in lines


def test_a_looped_page_counts_until_the_owner_clears_it(blind: World, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    folder = _run(blind, runs, {("opus", "item01", "abstract1.jpg"): [{"text": " ".join([ARABIC_TEXT] * 3)}]})
    (looped,) = [
        Event(ABSTRACT_Y, "item01", run.item_run.repeat, "looped", "item01/abstract1.jpg")
        for run in read_executions(folder)
        if run.result.abstract and run.result.abstract.outcome == "suspect"
    ]
    for sitting, failed in ((Sitting(DS_V2), 1), (Sitting(DS_V2, frozenset({looped})), 0)):
        lines, verdict = _score(blind, runs, sitting)
        (row,) = [line for line in lines if line.startswith(f"| {METADATA_Y} | {ABSTRACT_Y} | no | {failed} failed |")]
        assert "broken 1**" in row and verdict["picks"]["pick"] == [X]  # three times its text is below half either way


def test_failures_inventions_and_labels_are_counted_from_the_outputs(blind: World, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    planted: Planted = {
        ("sonnet", "item13", TITLE): [ok("", stop="refusal")],
        ("opus", "item07", "abstractEN.jpg"): [{"keywords": "Sentinel; Invention"}] * 2,  # the page prints none
        ("opus", "item05", TITLE): [{"author": "Dr. Sentinel Author"}],
    }
    folder = _run(blind, runs, planted)
    lines, verdict = _score(blind, runs)
    x, y = (next(entry for entry in verdict["pairings"] if entry["pairing"] == name) for name in (X, Y))
    assert x["gates"]["G-R"] == [True, "1 failed"]
    assert x["gates"]["G-M"] == [True, "66 of 72, wrong years 0, invented 0"]
    assert y["gates"]["G-M"][0] is False and y["gates"]["G-M"][1].endswith("wrong years 0, invented 2")
    assert (x["critical"], y["critical"]) == (0, 3) and verdict["picks"]["pick"] == [X]
    references = load_dataset(blind.layout.dataset, DS_V2, ITEMS).references
    typed = sum(len(strict_operand(references["item13"].fields[name])) for name in METADATA_BURDEN)
    assert x["burden"] == pytest.approx(typed / 3 / 4)  # every character of the failed run to type
    executions = read_executions(folder)
    read = readings(executions, measured(executions), Truth(references, {}, {}), EXTRACTION)
    assert [key[:2] for key, found in read.items() if found.values is None] == [
        (METADATA_X, "item13")
    ]  # agrees with none
    assert x["stable"] == 3 and any(line.startswith("Failed through the model: item13 run ") for line in lines)


def test_a_setup_still_to_be_run_again_keeps_the_scoring_waiting(blind: World, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    loops: Planted = {("sonnet", "item01", "abstract1.jpg"): [{"text": LOOP}] * 2}
    _run(blind, runs, loops)
    with pytest.raises(DecisionError, match=r"has runs still to be made \(definitions 4 and 5\)"):
        score(runs, blind.layout.dataset, "S-15", EXTRACTION, Sitting(DS_V2))
    due = follow_up(runs, "S-15")
    assert blind.command(runs, blind.fake(), kind=due).code == 0
    lines, verdict = _score(blind, runs)
    assert _gates(verdict, X) == {"G-R": True, "G-A": False, "G-M": True, "G-L": True}  # looped twice all the same
    assert verdict["picks"]["pick"] == [Y]
    assert any(f"Measured a second time: {ABSTRACT_X}." in line for line in lines)
    assert sum((folder / "run.json").is_file() for folder in runs.iterdir()) == 3  # both runs' and the decision's


def test_the_masked_mode_takes_a_scored_run_to_the_end_and_prints_counts_alone(blind: World, tmp_path: Path) -> None:
    runs, lines = tmp_path / "runs", list[str]()
    kind = named_plan("S-14", ITEMS, SETUPS, 3)
    assert blind.command(runs, blind.fake(SMALL), kind=kind).code == 0
    (folder,) = runs.iterdir()
    before = _bytes(runs)
    masked(runs, blind.layout.dataset, folder.name, EXTRACTION, emit=lines.append)
    text = "\n".join(lines)
    assert not re.search(r"sonnet|opus|item\d|metadata [a-z]|abstract [a-z]|Sentinel", text)
    assert f"4 setups under random codes: {ITEM_RUNS} item-runs, 4 pairings; no call" in text
    # 24 metadata runs of 6 fields, three with a wrong author; 24 page-runs, one with 6 edits.
    assert "fields: 144 field-runs, lenient 141, strict 141; language 24 of 24; edits 3" in text
    assert "pages: 24 page-runs, edits 6, broken 0" in text and "failed 0, lost 0" in text
    assert "4 pairings pass their gates" in text and "report lines were made and none is printed" in text
    assert _bytes(runs) == before


def test_the_masked_mode_never_opens_a_run_that_was_not_scored(blind: World, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    folder = _run(blind, runs, SMALL)
    with pytest.raises(DecisionError, match="not one that was scored before"):
        masked(runs, blind.layout.dataset, folder.name, EXTRACTION)
