"""S-15's blind run on the fake Messages API (AC-1; evals/blind.py, run.py, followups.py): from the dry run's id to its
end nothing that a person can read says how a setup, a model or an item did, though errors are planted; a run stopped in
every way it can be is gone on from by the same command, which never calls a finished item-run again; and what the rules
still ask for is run without telling which setups it is. Synthetic photos, references and answers only (R-10)."""

import json
import re
from pathlib import Path
from typing import Any

import pytest
from blind_world import (
    CALLS,
    ITEM_RUNS,
    ITEMS,
    LOOP,
    OPUS_CALL,
    SEED,
    SETUPS,
    SONNET_CALL,
    TITLE,
    Planted,
    Said,
    World,
    quicken,
    world,
)
from ds_v2_synthetic import EXTRACTION
from fake_api import error

from evals.blind import opened
from evals.decision.parts import AGAIN, SECOND, block_of
from evals.followups import follow_up, stored
from evals.references import DS_V2
from evals.rescore import RescoreError, rescore
from evals.run import main
from evals.stored import StoredError, earlier_runs, read_executions, record_of
from libtool.extraction.service import ExtractionService

CREDIT = "Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing."
# Wrong in ways that every gate and every step of the choice would show: a wrong year, an author, an invented value.
WRONG: Planted = {
    ("sonnet", "item05", TITLE): [{"date_printed": "2025"}] * 3,
    ("opus", "item07", TITLE): [{"author": "Sentinel Authors"}] * 2,
    ("opus", "item07", "abstractEN.jpg"): [{"keywords": "Sentinel; Invention"}] * 3,
}
LOOPS: Planted = {  # two item-runs of one setup that fail
    ("sonnet", "item01", "abstract1.jpg"): [{"text": LOOP}],
    ("sonnet", "item07", "abstractEN.jpg"): [{"text": LOOP}],
}
DOWN: Planted = {  # three item-runs of one setup lost: both attempts of each and of its repeat
    ("opus", item, TITLE): [error(500, "api_error")] * 4 for item in ("item01", "item05", "item13")
}
RUN = r"s15-(named|second|again)-2026\w+"
STOPS = r"stopped: (cap|infrastructure|abort \w+); the same command goes on from what it finished"
# All that a blind run may print once it has made a call: any other line fails the tests.
TOTALS = [
    r"\d+ of 42 item-runs finished, \$\d+\.\d\d spent in \d+ min",
    rf"run {RUN}: (the plan is finished|{STOPS})",
    r"in all: \d+ of 42 item-runs, \d+ calls, \d+ item-runs repeated, \d+ lost, \d+ failed through the model; this run "
    r"spent \$\d+\.\d{4}( \(at most \$\d+\.\d{4}\))? in \d+ min",
    rf"nothing is scored: every output is sealed in eval/runs/{RUN}/raw/ \(gitignored\)",
    rf"run {RUN}: stopped by an unexpected \w+; the same command goes on from it",
    r"nothing more is to be run: the owner's blind sitting comes next",
    r"to be run once more before the sitting: \d setups? \(definition [45]\); its dry run: \.venv/bin/python -X "
    r"warn_default_encoding -m evals\.run --plan follow-up --step S-15 --seed 20261224",
    r"before the sitting: a setup run once more lost more than 2 item-runs too: the owner decides",
]
SEALED = re.compile(r'"[A-Za-z0-9+/]+=*"?')  # a line that a crash cut short has no closing quote


class Crash(BaseException):
    """What nothing in the run handles: the process is gone."""


@pytest.fixture(scope="module")
def blind(tmp_path_factory: pytest.TempPathFactory) -> World:
    return world(tmp_path_factory.mktemp("blind"))


@pytest.fixture(autouse=True)
def quick(monkeypatch: pytest.MonkeyPatch) -> None:
    quicken(monkeypatch)


def _nothing_to_see(said: Said, runs: Path) -> None:
    """Every line after the plan's own is one of the totals, and every file is a sealed one in raw/."""
    for line in said.then:
        assert any(re.fullmatch(form, line) for form in TOTALS), line
    files = [path for path in runs.rglob("*") if path.is_file()]
    assert files and {path.parent.name for path in files} == {"raw"}
    for path in files:
        for line in path.read_text(encoding="utf-8").splitlines():
            assert SEALED.fullmatch(line), path.name


def _folders(runs: Path) -> list[Path]:
    return sorted(runs.iterdir(), key=lambda folder: folder.name.rsplit("-", 1)[1])


def _outputs(runs: Path) -> list[Any]:
    """The finished run's results in order, without the clock and without the run that made each."""
    return [(e.item_run, e.verdict, e.repeated, _values(e.result)) for e in read_executions(_folders(runs)[-1])]


def _values(result: Any) -> tuple[Any, Any]:
    abstract = result.abstract
    return result.metadata and result.metadata.parts, abstract and [page.page for page in abstract.pages]


def test_a_blind_run_ends_with_totals_in_the_terminal_and_sealed_files_alone(blind: World, tmp_path: Path) -> None:
    fake, runs = blind.fake(WRONG), tmp_path / "runs"
    said = blind.command(runs, fake)
    assert said.code == 0 and blind.asked(fake) == blind.each_call
    _nothing_to_see(said, runs)
    spent = f"${(CALLS // 2 * (SONNET_CALL + OPUS_CALL)) / 1e6:.4f}"
    assert [line.split(",")[0] for line in said.then[:2]] == [f"{n} of 42 item-runs finished" for n in (20, 40)]
    assert said.then[3].endswith(f"0 failed through the model; this run spent {spent} in 0 min")
    assert said.then[-1] == "nothing more is to be run: the owner's blind sitting comes next"
    (folder,) = runs.iterdir()
    assert {path.name for path in (folder / "raw").iterdir()} == {
        "plan.json",
        "results.jsonl",
        "log.jsonl",
        "record.json",
    }
    # The errors are there to be found: only the sealing keeps them from a reader.
    results = [opened(line) for line in (folder / "raw" / "results.jsonl").read_text(encoding="utf-8").splitlines()]
    assert sum("Sentinel; Invention" in line for line in results) == 3 and len(results) == ITEM_RUNS
    record, log = record_of(folder), opened((folder / "raw" / "log.jsonl").read_text(encoding="utf-8"))
    assert (record["stopped"], record["plan_kind"], len(record["executions"])) == (None, "named", ITEM_RUNS)
    for word in ("sentinel", "burden", "lenient", "strict", "accuracy", "edits", "wrong", "invented"):
        assert word not in log.lower() and word not in json.dumps(record["executions"]).lower(), word


def test_a_finished_blind_plan_is_refused_and_no_other_command_scores_it(blind: World, tmp_path: Path) -> None:
    fake, runs = blind.fake(), tmp_path / "runs"
    assert blind.command(runs, fake).code == 0
    (folder,) = runs.iterdir()
    again = blind.command(runs, fake)
    assert (again.code, again.then, sum(blind.asked(fake).values())) == (2, [], CALLS)
    assert again.plan[-1] == f"{folder.name} finished this plan: nothing is left to call; another --seed is another run"
    with pytest.raises(RescoreError, match=r"no run\.json with raw/results\.jsonl here"):
        rescore(runs, blind.layout.dataset, folder.name, DS_V2, EXTRACTION)
    assert [path.name for path in runs.iterdir()] == [folder.name]


def _torn(runs: Path) -> None:
    """The crash that cuts the last line short, before the run's record was written: its execution is no execution."""
    raw = _folders(runs)[-1] / "raw"
    raw.joinpath("results.jsonl").write_bytes(raw.joinpath("results.jsonl").read_bytes()[:-40])
    raw.joinpath("record.json").unlink()


@pytest.mark.parametrize(
    ("events", "stop", "asked_twice"),
    [
        ({20: error(400, "invalid_request_error", CREDIT)}, "stopped: abort PROVIDER_QUOTA_EXHAUSTED;", 1),
        ({n: error(500, "api_error") for n in range(12, 40)}, "stopped: infrastructure;", None),
    ],
    ids=["abort", "outage"],
)
def test_a_stopped_blind_run_goes_on_by_the_same_command(
    blind: World, tmp_path: Path, events: dict[int, Any], stop: str, asked_twice: int | None
) -> None:
    runs = tmp_path / "runs"
    fake = blind.fake(events=events)
    stopped = blind.command(runs, fake)
    assert stopped.code == 1 and stop in stopped.then[-3]
    _nothing_to_see(stopped, runs)
    events.clear()  # the cause is gone
    said = blind.command(runs, fake)
    assert said.code == 0 and f"goes on from {_folders(runs)[0].name}: " in said.plan[-1]
    _nothing_to_see(said, runs)
    over = blind.asked(fake) - blind.each_call
    if asked_twice is not None:
        assert sum(over.values()) == asked_twice  # the call that aborted, whose answer never came
    assert blind.asked(fake) >= blind.each_call - over and _finished(runs) == ITEM_RUNS


def _finished(runs: Path) -> int:
    return sum(execution.last for execution in read_executions(_folders(runs)[-1]))


def test_a_blind_run_stopped_by_its_cap_ends_as_an_unstopped_one(blind: World, tmp_path: Path) -> None:
    assert blind.command(tmp_path / "whole", blind.fake(WRONG)).code == 0
    fake, runs, codes = blind.fake(WRONG), tmp_path / "runs", list[int]()
    while not codes or codes[-1] == 1:
        before = {path: path.read_bytes() for path in runs.rglob("*") if path.is_file()}
        said = blind.command(runs, fake, cap=blind.worst + 10_000)
        codes.append(said.code)
        _nothing_to_see(said, runs)
        assert all(path.read_bytes() == data for path, data in before.items())  # no earlier run's file is touched
    assert codes[-1] == 0 and 3 <= len(codes) <= 9, codes
    assert blind.asked(fake) == blind.each_call  # 48 calls, none twice
    assert _outputs(runs) == _outputs(tmp_path / "whole")
    spent = [record_of(folder)["spent_micro_usd"] for folder in _folders(runs)]
    assert sum(spent) == CALLS // 2 * (SONNET_CALL + OPUS_CALL)


def test_a_blind_run_that_crashed_goes_on_from_what_is_on_the_disk(blind: World, tmp_path: Path) -> None:
    events: dict[int, Any] = {15: Crash()}
    fake, runs = blind.fake(events=events), tmp_path / "runs"
    with pytest.raises(BaseExceptionGroup):
        blind.command(runs, fake)
    (dead,) = runs.iterdir()
    assert {path.name for path in (dead / "raw").iterdir()} == {"plan.json", "results.jsonl"}
    assert [run.stopped for run in earlier_runs(runs, "S-15")] == ["crash"]
    said = blind.command(runs, fake, cap=blind.worst + 200_000)
    _nothing_to_see(said, runs)
    _torn(runs)
    said = blind.command(runs, fake)
    _nothing_to_see(said, runs)
    assert said.code == 0 and _finished(runs) == ITEM_RUNS
    over = blind.asked(fake) - blind.each_call
    assert 2 <= sum(over.values()) <= 4  # the item-run the crash came under, and the one whose line was cut


def test_an_exception_in_a_blind_run_is_named_by_its_type_and_its_setup_measured_again(
    blind: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[str] = []

    class Breaking(ExtractionService):
        async def extract(self, *args: Any, **kwargs: Any) -> Any:
            calls.append("one")
            if len(calls) == 15:
                raise RuntimeError("metadata sonnet low v1 read Sentinel Author")
            return await super().extract(*args, **kwargs)

    monkeypatch.setattr("evals.runner.ExtractionService", Breaking)
    fake, runs = blind.fake(), tmp_path / "runs"
    said = blind.command(runs, fake)
    assert said.code == 1 and "stopped by an unexpected RuntimeError" in said.then[-1]
    _nothing_to_see(said, runs)
    trace = json.loads(opened((_folders(runs)[0] / "raw" / "crash.json").read_text(encoding="utf-8")))
    assert "Sentinel Author" in trace["trace"][-1]  # kept for whoever repairs it, and sealed
    said = blind.command(runs, fake)
    _nothing_to_see(said, runs)
    assert said.code == 0 and blind.asked(fake) == blind.each_call
    assert said.then[-1].startswith("to be run once more before the sitting: 1 setup (definition 4)")
    due = follow_up(runs, "S-15")
    assert due is not None and {run.setup.name for run in due.build(blind.prepared)} == {trace["setup"]}


HIDDEN = [
    rf"S-15 (second|again) plan \w{{12}} · ds@v2 · seed 20261224 · items {', '.join(ITEMS)}",
    r"setups: \d, 3 runs each \(which ones is told after the sitting\); each costs under \$1, as the dearest did in "
    rf"{RUN}",
    r"run cap \$\d+\.\d\d",
    r"step cap \$40\.00 for S-15's paid runs together: at most \$\d+ of it can be spent already, so this run stops at "
    r"the rest",
    rf"goes on from {RUN}: what it finished is not called again",
    rf"{RUN}: stopped, and its plan is another, so this one pays for all its own calls",
]


def _all_of(blind: World, runs: Path, fake: Any, kind: Any = None) -> Said:
    """The same command until its plan is finished, every line and file of it checked."""
    for _ in range(9):
        said = blind.command(runs, fake, kind=kind)
        _nothing_to_see(said, runs)
        if said.code == 0:
            return said
    raise AssertionError("the plan did not end")


def _hidden(said: Said) -> None:
    for line in said.plan:
        assert any(re.fullmatch(form, line) for form in HIDDEN), line
    assert not any(re.match(r"\d+ of|in all", line) for line in said.then), said.then  # not even how many item-runs


def test_a_setup_that_failed_twice_is_measured_again_unnamed(blind: World, tmp_path: Path) -> None:
    fake, runs = blind.fake(LOOPS), tmp_path / "runs"
    said = _all_of(blind, runs, fake)
    assert said.then[-1].startswith("to be run once more before the sitting: 1 setup (definition 4); its dry run: ")
    due = follow_up(runs, "S-15")
    assert due is not None and due.name == "second"
    order = due.build(blind.prepared)
    assert {(run.setup.name, *block_of(run.repeat)) for run in order} == {(SETUPS[2], SECOND, k) for k in (1, 2, 3)}
    assert len(order) == 9  # the three items with an abstract
    made = blind.asked(fake)
    said = _all_of(blind, runs, fake, due)
    _hidden(said)
    assert (
        blind.asked(fake) - made == {("sonnet", item, page): 3 for item, page in blind.answers if page != TITLE}
        and said.then[-1] == "nothing more is to be run: the owner's blind sitting comes next"
    )
    assert follow_up(runs, "S-15") is None
    found = stored(runs, "S-15")
    assert len(found.run_ids) == 2 and len(found.parts.first) == ITEM_RUNS and len(found.parts.second) == 9


def test_the_follow_up_command_makes_its_plan_from_the_stored_runs(
    blind: World, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("evals.run.REPO", blind.layout.repo)
    arguments = ["--plan", "follow-up", "--step", "S-15", "--seed", str(SEED)]
    for wrong, problem in (
        (arguments, "S-15 has no finished run"),
        ([*arguments[:3], "S-14", *arguments[4:]], "belongs"),
    ):
        with pytest.raises(SystemExit):
            main(wrong)
        assert problem in capsys.readouterr().err
    runs = blind.layout.dataset / "runs"
    fake = blind.fake(LOOPS)
    assert blind.command(runs, fake).code == 0
    assert main(arguments) == 0  # a dry run: the command has no fake to call
    said = capsys.readouterr().out.splitlines()
    assert said[0].startswith("S-15 second plan ") and said[1].startswith("setups: 1, 3 runs each")
    assert any("evals.run --plan follow-up --step S-15 --seed 20261224 --confirm " in line for line in said)
    assert blind.command(runs, fake, kind=follow_up(runs, "S-15")).code == 0
    assert main(arguments) == 0
    assert capsys.readouterr().out == "nothing more is to be run: the owner's blind sitting comes next\n"


def test_a_setup_that_lost_three_item_runs_is_run_again_whole_unnamed(blind: World, tmp_path: Path) -> None:
    fake, runs = blind.fake(DOWN), tmp_path / "runs"
    said = _all_of(blind, runs, fake)
    assert "3 lost" in said.then[-3] and "1 setup (definition 5)" in said.then[-1]
    due = follow_up(runs, "S-15")
    assert due is not None and due.name == "again"
    assert {(run.setup.name, *block_of(run.repeat)) for run in due.build(blind.prepared)} == {
        (SETUPS[1], AGAIN, k) for k in (1, 2, 3)
    }
    fake = blind.fake()
    _hidden(_all_of(blind, runs, fake, due))
    assert sum(blind.asked(fake).values()) == 12
    parts = stored(runs, "S-15").parts
    assert parts.replaced == {SETUPS[1]} and {part.state for part in parts.first.values()} == {"ok"}
    assert follow_up(runs, "S-15") is None


def test_a_setup_lost_again_is_the_owners_to_decide(blind: World, tmp_path: Path) -> None:
    runs = tmp_path / "runs"
    _all_of(blind, runs, blind.fake(DOWN))
    said = _all_of(blind, runs, blind.fake(DOWN), follow_up(runs, "S-15"))
    assert said.then[-1].startswith("before the sitting: a setup run once more lost more than 2 item-runs too")
    with pytest.raises(StoredError, match="the owner decides"):
        follow_up(runs, "S-15")


def test_a_follow_up_waits_for_the_plans_end_and_stops_as_unnamed_as_it_runs(blind: World, tmp_path: Path) -> None:
    fake, runs = blind.fake(LOOPS), tmp_path / "runs"
    assert blind.command(runs, fake, cap=blind.worst + 60_000).code == 1
    with pytest.raises(StoredError, match="S-15 has no finished run"):
        follow_up(runs, "S-15")
    _all_of(blind, runs, fake)
    due = follow_up(runs, "S-15")
    assert due is not None
    said = blind.command(runs, fake, kind=due, cap=blind.worst // 2 + 5_000)  # Sonnet costs half as much
    _hidden(said)
    _nothing_to_see(said, runs)
    assert said.code == 1 and "stopped: cap" in said.then[-2]
    said = _all_of(blind, runs, fake, due)
    _hidden(said)
    assert any(line.startswith("goes on from s15-second-") for line in said.plan)
