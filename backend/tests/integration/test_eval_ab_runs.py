"""S-14's year-rule test on the fake Messages API (AC-11; evals/run.py, evals/stored.py, evals/ab.py): the plan of both
prompt versions from the dry run's id to the verdict, and its paid run stopped in every way it can be (its cap, the
step's, an abort, an outage, a crash between calls or under one) and gone on from by the same command, which never
calls a finished item-run again: every request is counted. Nothing is scored before the plan is finished. Synthetic
photos, references and answers only (R-10); no network."""

import asyncio
import base64
import json
from collections import Counter
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx2
import pytest
from ds_v2_synthetic import CHAIN, EXTRACTION, TIME, Layout, chain_drafts, state_of, written
from fake_api import RoutedAPI, Scripted, Sleeps, error, ok, provider_settings, seeded_rng

from evals.baseline import baseline
from evals.costs import STEP_CAPS_MICRO_USD
from evals.ds_v2.decisions import DECISIONS_NAME, append_decision, append_decisions
from evals.ds_v2.sample import load_sample
from evals.ds_v2.write import compose, write
from evals.named import named_plan
from evals.references import DS_V2, DS_V2_1
from evals.rescore import RescoreError, rescore
from evals.run import run_plan
from evals.runner import PreparedItem, item_run_costs, prepare
from evals.stored import StoredError, alone, earlier_runs, kept, read_executions
from libtool.extraction.prompts import load_prompt
from libtool.provider.adapter import Adapter
from libtool.provider.client import ProviderClient
from libtool.settings import Settings

SETTINGS = provider_settings()
SEED = 20261222
ITEMS = tuple(CHAIN)
VERSIONS = ("v0", "v0-year")
ARMS = tuple(f"metadata {model} medium {version}" for model in ("sonnet", "opus") for version in VERSIONS)
CALLS = 48  # 4 items x 3 runs x 4 arms, one call each
SONNET_CALL, OPUS_CALL = 3_664, 7_328  # the fake's 812 tokens in and 204 out, at $2 and $10 or $4 and $20 a million
CREDIT = "Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing."
Asked = tuple[str, str, str]  # the model, the prompt version and the item of a request


class Crash(BaseException):
    """What nothing in the run handles: the process is gone."""


@dataclass(frozen=True)
class World:
    """The synthetic dataset, and how a request names its item (by its title page) and its version (by its text)."""

    layout: Layout
    prepared: Mapping[str, PreparedItem]
    items: Mapping[str, str]
    versions: Mapping[str, str]

    def asked(self, fake: RoutedAPI) -> list[Asked]:
        """Every request the fake received, in order."""
        found = []
        for _, body in fake.requests:
            blocks = body["messages"][0]["content"]
            image = next(block["source"]["data"] for block in blocks if block["type"] == "image")
            found.append((body["model"].split("-")[1], self.versions[blocks[-1]["text"]], self.items[image]))
        return found

    @property
    def worst(self) -> int:
        """What the plan's dearest item-run can cost: both attempts at their token cap."""
        order = named_plan("S-14", ITEMS, ARMS, 3).build(self.prepared)
        return 2 * max(item_run_costs(run, self.prepared, SETTINGS.provider.prices).ceiling for run in order)


def _world(layout: Layout) -> World:
    prepared = asyncio.run(prepare(layout.dataset, ITEMS, SETTINGS.images, DS_V2))
    pages = {item: ready.title_page for item, ready in prepared.items() if ready.title_page is not None}
    items = {base64.b64encode(page.image.jpeg).decode("ascii"): item for item, page in pages.items()}
    return World(layout, prepared, items, {load_prompt("metadata", version).text: version for version in VERSIONS})


@pytest.fixture(scope="module")
def world(tmp_path_factory: pytest.TempPathFactory) -> World:
    return _world(written(tmp_path_factory.mktemp("year-rule")))


@pytest.fixture(autouse=True)
def quick(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test waits: a run's folder is named by the second it starts in, and a second attempt waits for some."""

    class Clock:
        time = datetime(2026, 12, 24, tzinfo=UTC)

        def now(self, zone: object) -> datetime:
            self.time += timedelta(seconds=1)
            return self.time

    def adapter(settings: Settings, client: ProviderClient) -> Adapter:
        return Adapter(settings, client, rng=seeded_rng(), sleep=Sleeps())

    monkeypatch.setattr("evals.run.datetime", Clock())
    monkeypatch.setattr("evals.run.Adapter", adapter)


def _fake(
    world: World, events: Mapping[int, Scripted] | None = None, worse: tuple[str, str] | None = None
) -> RoutedAPI:
    """Every request answered with what the reference holds, but for the requests that `events` names by their number
    over the whole test, and, under the rule, the author of the item that `worse` names, on its model."""
    drafts = chain_drafts()["opus"]

    async def answer(request: httpx2.Request) -> httpx2.Response:
        event = (events or {}).get(len(fake.requests))
        if isinstance(event, BaseException):
            raise event
        if isinstance(event, httpx2.Response):
            return event
        model, version, item = world.asked(fake)[-1]
        found = dict(drafts[item]["metadata"])
        if (model, item) == worse and version == "v0-year":
            found["author"] = "Sentinel Someone"
        return ok(json.dumps(found))

    fake = RoutedAPI({"Title page": [answer] * 1000})
    return fake


def _command(
    world: World,
    runs: Path,
    fake: RoutedAPI,
    *,
    dry: bool = False,
    cap: int | None = None,
    seed: int = SEED,
    emit: Callable[[str], None] | None = None,
) -> tuple[int, list[str]]:
    """The command as the owner gives it: the dry run, then the paid run with the id that the dry run printed."""
    kind, lines = named_plan("S-14", ITEMS, ARMS, 3), []

    def once(identity: str | None) -> int:
        def out(line: str) -> None:
            lines.append(line)
            if emit is not None and identity is not None:
                emit(line)

        return asyncio.run(
            run_plan(
                SETTINGS,
                kind,
                dataset=world.layout.dataset,
                runs=runs,
                seed=seed,
                confirm=identity,
                cap_micro_usd=cap,
                transport=fake.transport(),
                environ={},
                emit=out,
            )
        )

    code = once(None)
    if dry:
        return code, lines
    identity = next(line.split("plan ", 1)[1].split()[0] for line in lines if line.startswith("S-14 named plan "))
    lines.clear()
    return once(identity), lines


def _folders(runs: Path) -> list[Path]:
    return sorted(runs.iterdir(), key=lambda folder: (folder / "raw" / "results.jsonl").stat().st_ctime_ns)


def _record(folder: Path) -> dict[str, Any]:
    found: dict[str, Any] = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    return found


def _bytes(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def _numbers(folder: Path) -> list[dict[str, Any]]:
    """The run's scores in order, without the wall clock."""
    scores = json.loads((folder / "scores.json").read_text(encoding="utf-8"))
    return [
        {key: value for key, value in score.items() if key not in ("seconds", "calls")}
        | {"tokens": [(call["input_tokens"], call["output_tokens"]) for call in score["calls"]]}
        for score in scores
    ]


def _verdict(folder: Path) -> str:
    report = (folder / "report.md").read_text(encoding="utf-8")
    return report.split("## The rule that", 1)[1].split("\n## ", 1)[0]


@pytest.mark.parametrize("worse", [None, ("opus", "item07")], ids=["kept", "dropped"])
def test_the_trial_from_the_dry_runs_id_to_the_verdict(
    world: World, tmp_path: Path, worse: tuple[str, str] | None
) -> None:
    fake = _fake(world, worse=worse)
    code, lines = _command(world, tmp_path / "runs", fake, dry=True)
    text = "\n".join(lines)
    assert (code, fake.requests) == (0, []) and not (tmp_path / "runs").exists()
    assert "item-runs 48, calls 48: metadata 48, abstract pages 0" in text
    assert "run cap $10.00" in text and "step cap $20.00 for S-14's paid runs together: $0.00 of it" in text
    assert f'--setups "{",".join(ARMS)}" --runs 3 --seed {SEED} --confirm ' in text
    code, lines = _command(world, tmp_path / "runs", fake)
    assert code == 0, lines[-3:]
    assert Counter(world.asked(fake)) == {(a.split()[1], a.split()[3], i): 3 for a in ARMS for i in ITEMS}
    (folder,) = (tmp_path / "runs").iterdir()
    run = _record(folder)
    assert run["prompts"] == {f"metadata.{v}": load_prompt("metadata", v).sha256 for v in VERSIONS}
    for execution in run["executions"]:
        version = execution["setup"].split()[-1]
        call = execution["metadata"]["call"]
        assert (call["prompt"], call["prompt_sha256"]) == (f"metadata.{version}", run["prompts"][f"metadata.{version}"])
    assert (run["stopped"], run["continues"], run["carried"], len(run["executions"])) == (None, None, 0, CALLS)
    assert run["spent_micro_usd"] == run["charged_micro_usd"] == 24 * SONNET_CALL + 24 * OPUS_CALL
    verdict = _verdict(folder)
    if worse is None:
        assert "the rule is kept: no count is lower with metadata.v0-year." in verdict
    else:
        assert (
            "the rule is dropped: lower with metadata.v0-year: author of metadata opus medium (strict, lenient)."
            in (verdict)
        )
        assert "| metadata opus medium | author | 12 | 12 | 9 | 12 | 9 |" in verdict
    assert "Sentinel" not in "\n".join(lines) and all(
        b"Sentinel" not in data for name, data in _bytes(folder).items() if not name.startswith("raw/")
    )
    again = rescore(
        tmp_path / "runs", world.layout.dataset, folder.name, DS_V2, EXTRACTION, step="S-14", emit=lambda _: None
    )
    assert _verdict(again) == verdict  # the stored run says the same without a call


def test_a_run_stops_at_its_cap_and_the_same_command_pays_for_no_finished_call_again(
    world: World, tmp_path: Path
) -> None:
    whole = _fake(world, worse=("sonnet", "item05"))
    assert _command(world, tmp_path / "whole", whole)[0] == 0
    (reference,) = (tmp_path / "whole").iterdir()
    fake, cap = _fake(world, worse=("sonnet", "item05")), world.worst + 40_000
    codes: list[int] = []
    runs = tmp_path / "runs"
    runs.mkdir()
    while not codes or codes[-1] == 1:
        before = {folder.name: _bytes(folder) for folder in runs.iterdir()}
        code, lines = _command(world, runs, fake, cap=cap)
        codes.append(code)
        assert {name: _bytes(runs / name) for name in before} == before  # no earlier run's file is touched
        if code == 1:
            (stopped,) = [folder for folder in runs.iterdir() if folder.name not in before]
            record, report = _record(stopped), (stopped / "report.md").read_text(encoding="utf-8")
            assert record["stopped"] == "cap" and record["charged_micro_usd"] <= cap
            assert json.loads((stopped / "scores.json").read_text(encoding="utf-8")) == []
            assert "Nothing is scored: the plan is not finished" in report and "Verdict" not in report
            assert "Verdict" not in "\n".join(lines)
    assert codes[-1] == 0 and 3 <= len(codes) <= 9, codes
    assert world.asked(fake) == world.asked(whole)  # 48 calls in the plan's order, each once
    folders = _folders(runs)
    last = _record(folders[-1])
    spent = [_record(folder)["spent_micro_usd"] for folder in folders]
    assert sum(spent) == 24 * SONNET_CALL + 24 * OPUS_CALL == last["spent_micro_usd"] + last["carried_micro_usd"]
    assert last["step_before_micro_usd"] == sum(spent[:-1])
    assert _numbers(folders[-1]) == _numbers(reference) and _verdict(folders[-1]) == _verdict(reference)
    assert "the rule is dropped" in _verdict(reference)
    carried = [execution["carried_from"] for execution in last["executions"]]
    made = [len(_record(folder)["executions"]) - _record(folder)["carried"] for folder in folders]
    names = [folder.name for folder in folders]
    assert (
        carried == [n for n, count in zip(names[:-1], made[:-1], strict=True) for _ in range(count)] + [None] * made[-1]
    )
    for folder in folders[:-1]:
        with pytest.raises(RescoreError, match=r"it stopped before its plan's end \(cap\)"):
            rescore(runs, world.layout.dataset, folder.name, DS_V2, EXTRACTION)


def test_a_finished_plan_is_never_paid_for_again(world: World, tmp_path: Path) -> None:
    fake = _fake(world)
    assert _command(world, tmp_path / "runs", fake)[0] == 0
    (folder,) = (tmp_path / "runs").iterdir()
    code, lines = _command(world, tmp_path / "runs", fake)
    assert (code, len(fake.requests)) == (2, CALLS)
    assert lines[-1] == f"{folder.name} finished this plan: nothing is left to call; another --seed is another run"
    code, lines = _command(world, tmp_path / "runs", fake, dry=True)
    assert code == 0 and "--confirm" not in "\n".join(lines)
    assert [path.name for path in (tmp_path / "runs").iterdir()] == [folder.name]


def test_a_crash_between_two_calls_loses_nothing(world: World, tmp_path: Path) -> None:
    fake, runs = _fake(world), tmp_path / "runs"

    def die(line: str) -> None:
        if line.startswith("11/48 "):
            raise Crash

    with pytest.raises(Crash):
        _command(world, runs, fake, emit=die)
    (dead,) = runs.iterdir()
    assert not (dead / "run.json").exists() and len(read_executions(dead)) == 11
    worst = world.worst
    (earlier,) = earlier_runs(runs, "S-14")
    own = sum(execution.charged_micro_usd for execution in read_executions(dead))
    assert (earlier.stopped, earlier.charged_micro_usd) == ("crash", own + worst)  # a call may have been under way
    code, lines = _command(world, runs, fake)
    assert code == 0 and Counter(Counter(world.asked(fake)).values()) == {3: 16}  # 48 calls, none twice
    assert any(line.startswith(f"goes on from {dead.name}: 11 of the 48 item-runs are finished") for line in lines)
    assert _record(_folders(runs)[-1])["step_before_micro_usd"] == own + worst


def test_a_crash_under_a_call_repeats_that_one_alone(world: World, tmp_path: Path) -> None:
    fake, runs = _fake(world, events={12: Crash()}), tmp_path / "runs"
    with pytest.raises(BaseExceptionGroup):
        _command(world, runs, fake)
    assert _command(world, runs, fake)[0] == 0
    asked = world.asked(fake)
    assert len(asked) == CALLS + 1 and asked[11] == asked[12]  # the twelfth, whose answer never came
    assert Counter(Counter(asked).values()) == {3: 15, 4: 1}


def test_a_run_that_goes_on_can_crash_and_be_gone_on_from_too(world: World, tmp_path: Path) -> None:
    fake, runs = _fake(world, events={9: Crash(), 21: Crash()}), tmp_path / "runs"
    for _ in range(2):
        with pytest.raises(BaseExceptionGroup):
            _command(world, runs, fake)
    assert _command(world, runs, fake)[0] == 0
    assert len(fake.requests) == CALLS + 2
    first, second, last = _folders(runs)
    carried = Counter(execution["carried_from"] for execution in _record(last)["executions"])
    assert carried == {first.name: 8, second.name: 11, None: 29}


def test_an_abort_scores_nothing_and_only_its_call_is_made_again(world: World, tmp_path: Path) -> None:
    fake, runs = _fake(world, events={20: error(400, "invalid_request_error", CREDIT)}), tmp_path / "runs"
    code, lines = _command(world, runs, fake)
    assert code == 1 and "stopped: abort PROVIDER_QUOTA_EXHAUSTED" in lines[-1]
    (aborted,) = runs.iterdir()
    assert json.loads((aborted / "scores.json").read_text(encoding="utf-8")) == []
    assert _command(world, runs, fake)[0] == 0
    asked = world.asked(fake)
    assert len(asked) == CALLS + 1 and asked[19] == asked[20]
    last = _record(_folders(runs)[-1])
    assert (last["continues"], last["carried"]) == (aborted.name, 19)
    assert {execution["verdict"] for execution in last["executions"]} == {"scored"}


def test_an_outage_stops_the_run_after_two_item_runs_which_leave_both_versions(world: World, tmp_path: Path) -> None:
    # Each lost item-run is two executions of two attempts: requests 6 to 13.
    fake = _fake(world, events={n: error(500, "api_error") for n in range(6, 14)})
    runs = tmp_path / "runs"
    code, lines = _command(world, runs, fake)
    assert (code, len(fake.requests)) == (1, 13) and "stopped: infrastructure" in lines[-1]
    (stopped,) = runs.iterdir()
    record = _record(stopped)
    assert record["charged_micro_usd"] > record["spent_micro_usd"]  # eight attempts without a cost, at their worst
    assert _command(world, runs, fake)[0] == 0
    asked = world.asked(fake)
    assert len(asked) == 5 + 8 + (CALLS - 7)  # the two lost are not called again: they had their repeat
    verdict = _verdict(_folders(runs)[-1])
    named = verdict.split("out of both versions: ", 1)[1]
    assert named.count(" run ") == 2 and "none" not in named and "the rule is kept" in verdict


def test_an_outage_that_ends_after_one_item_run_does_not_stop_the_run(world: World, tmp_path: Path) -> None:
    lost = {n: error(500, "api_error") for n in (6, 7, 8, 9, 12, 13, 14, 15)}  # two, with others between them
    code, _ = _command(world, tmp_path / "runs", _fake(world, events=lost))
    assert code == 0


def test_a_run_stopped_before_an_item_runs_repeat_goes_on_with_that_repeat(world: World, tmp_path: Path) -> None:

    def die(line: str) -> None:
        if line.startswith("4/48 "):
            raise Crash

    fake, runs = _fake(world, events={n: error(500, "api_error") for n in (4, 5)}), tmp_path / "runs"
    with pytest.raises(Crash):
        _command(world, runs, fake, emit=die)
    code, lines = _command(world, runs, fake)
    assert code == 0 and any(": 3 of the 48 item-runs are finished" in line for line in lines)
    executions = _record(_folders(runs)[-1])["executions"]
    assert [(e["verdict"], e["repeated"], e["carried_from"] is None) for e in executions[3:5]] == [
        ("infrastructure", False, False),
        ("scored", True, True),
    ]
    assert len(executions) == CALLS + 1 and len(fake.requests) == CALLS + 2


def test_the_steps_cap_holds_over_all_its_runs_and_refuses_the_next(
    world: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    cap = world.worst + 60_000
    monkeypatch.setitem(STEP_CAPS_MICRO_USD, "S-14", cap)
    fake, runs = _fake(world), tmp_path / "runs"
    codes: list[int] = []
    while not codes or codes[-1] == 1:
        code, lines = _command(world, runs, fake)
        codes.append(code)
    assert codes[-1] == 2 and lines[-1] == "less is left than the next item-run can cost at its worst: no call made"
    records = [_record(folder) for folder in _folders(runs)]
    assert len(records) == len(codes) - 1 and sum(record["charged_micro_usd"] for record in records) <= cap
    assert 0 < len(fake.requests) < CALLS and records[0]["cap_micro_usd"] == cap


def _torn(folder: Path) -> str:
    """The crash that cuts the last line short: its execution is no execution."""
    path = folder / "raw" / "results.jsonl"
    path.write_bytes(path.read_bytes()[:-40])
    return ""


def _reordered(folder: Path) -> str:
    path = folder / "raw" / "results.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    path.write_text("".join([lines[1], lines[0], *lines[2:]]), encoding="utf-8")
    return "result 1 is not the plan's next item-run"


def _another_prompt(folder: Path) -> str:
    path = folder / "raw" / "results.jsonl"
    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    entries[2]["result"]["metadata"]["call"]["prompt_sha256"] = "0" * 64
    path.write_text("".join(json.dumps(entry, ensure_ascii=False) + "\n" for entry in entries), encoding="utf-8")
    return "result 3 was called with another prompt"


def _unreadable(folder: Path) -> str:
    path = folder / "raw" / "results.jsonl"
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    path.write_text("".join([lines[0], "{\n", *lines[2:]]), encoding="utf-8")
    return "result 2 does not read back as it was stored"


def _a_field_gone(folder: Path) -> str:
    path = folder / "raw" / "results.jsonl"
    entries = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
    del entries[0]["seconds"]
    path.write_text("".join(json.dumps(entry, ensure_ascii=False) + "\n" for entry in entries), encoding="utf-8")
    return "result 1 does not read back as it was stored"


def _on_another_mac(folder: Path) -> str:
    (folder / "raw" / "results.jsonl").unlink()
    return "its raw/results.jsonl is not here, so nothing can go on from it"


@pytest.mark.parametrize("change", [_torn, _reordered, _another_prompt, _unreadable, _a_field_gone, _on_another_mac])
def test_a_stopped_run_is_gone_on_from_whole_or_not_at_all(
    world: World, tmp_path: Path, change: Callable[[Path], str]
) -> None:
    fake, runs = _fake(world), tmp_path / "runs"
    assert _command(world, runs, fake, cap=world.worst + 40_000)[0] == 1
    (stopped,) = runs.iterdir()
    made = len(fake.requests)
    problem = change(stopped)
    code, lines = _command(world, runs, fake)
    if change is _torn:
        assert code == 0 and len(fake.requests) == CALLS + 1  # the one whose line was cut is called again
        return
    assert (code, len(fake.requests)) == (2, made)
    assert lines[-1] == f"{stopped.name}: {problem}: no call made" and "Sentinel" not in "\n".join(lines)
    assert [folder.name for folder in runs.iterdir()] == [stopped.name]


def test_another_plans_stopped_run_is_named_and_never_gone_on_from(world: World, tmp_path: Path) -> None:
    fake, runs = _fake(world), tmp_path / "runs"
    assert _command(world, runs, fake, cap=world.worst + 40_000)[0] == 1
    (stopped,) = runs.iterdir()
    code, lines = _command(world, runs, fake, dry=True, seed=SEED + 1)
    text = "\n".join(lines)
    assert code == 0 and not any(line.startswith("goes on from") for line in lines)
    assert f"{stopped.name}: stopped, and its plan is another, so this one pays for all its own calls" in lines
    spent = _record(stopped)["charged_micro_usd"]
    assert f"${spent / 1e6:.2f} of it can be spent already, so this run stops at $10.00" in text


def test_a_second_command_beside_a_run_still_going_makes_no_call(world: World, tmp_path: Path) -> None:
    fake, runs = _fake(world), tmp_path / "runs"
    assert _command(world, runs, fake, cap=world.worst + 40_000)[0] == 1
    made = len(fake.requests)
    with alone(runs):
        code, lines = _command(world, runs, fake, dry=True)
        assert (code, lines[-1]) == (2, "another run is still going: no call made")
    with alone(runs, paying=False):  # two dry runs at once: neither is a run
        assert _command(world, runs, fake, dry=True)[0] == 0
    inside: list[int] = []

    def meanwhile(line: str) -> None:
        if not inside and "/48 " in line:
            inside.append(len(fake.requests))
            with pytest.raises(StoredError, match="another run is still going"), alone(runs):
                pytest.fail("a second run held the folder")

    assert _command(world, runs, fake, emit=meanwhile)[0] == 0
    assert inside == [made + 1] and len(fake.requests) == CALLS


def test_kept_executions_name_the_run_that_made_them(world: World, tmp_path: Path) -> None:
    fake, runs = _fake(world), tmp_path / "runs"
    assert _command(world, runs, fake, cap=world.worst + 40_000)[0] == 1
    (stopped,) = runs.iterdir()
    stored = read_executions(stopped)
    order = [execution.item_run for execution in stored]
    assert {execution.carried_from for execution in stored} == {None}
    assert {execution.carried_from for execution in kept(stopped, order)} == {stopped.name}
    with pytest.raises(StoredError, match="is not the plan's next item-run"):
        kept(stopped, order[:-1])


OTHER_AUTHOR = "مصنوع آخر"  # synthetic


def test_a_corrected_dataset_is_read_by_the_plan_the_rescore_and_the_baseline(tmp_path: Path) -> None:
    """ds@v2.1 with one author corrected (AC-8): the answers hold ds@v2's, so on ds@v2.1 that one is wrong."""
    layout = written(tmp_path / "corrected")
    sample, path = load_sample(layout.local).pages, layout.local / DECISIONS_NAME
    append_decisions(path, state_of(layout, sample).reopen(["item01/author"], TIME))
    append_decision(path, state_of(layout, sample).decide("item01/author", "typed", {"value": OTHER_AUTHOR}, TIME))
    write(compose(layout.local, layout.dataset, EXTRACTION, DS_V2_1), layout.dataset)
    fake, runs = _fake(_world(layout)), tmp_path / "runs"
    kind, lines = named_plan("S-14", ITEMS, ARMS[:1], 1, DS_V2_1), list[str]()

    def once(identity: str | None) -> int:
        return asyncio.run(
            run_plan(
                SETTINGS,
                kind,
                dataset=layout.dataset,
                runs=runs,
                seed=SEED,
                confirm=identity,
                transport=fake.transport(),
                environ={},
                emit=lines.append,
            )
        )

    assert once(None) == 0 and "· ds@v2.1 ·" in lines[0] and "--dataset ds@v2.1 --seed" in "\n".join(lines)
    assert once(lines[0].split("plan ", 1)[1].split()[0]) == 0
    (folder,) = runs.iterdir()

    def wrong(found: Path) -> list[str]:
        scores = json.loads((found / "scores.json").read_text(encoding="utf-8"))
        return [f"{s['item']} {f['field']}" for s in scores for f in s["fields"] if not f["lenient"]]

    old = rescore(runs, layout.dataset, folder.name, DS_V2, EXTRACTION, emit=lambda _: None)
    new = rescore(runs, layout.dataset, folder.name, DS_V2_1, EXTRACTION, step="S-15", emit=lambda _: None)
    assert (wrong(folder), wrong(old), wrong(new)) == (["item01 author"], [], ["item01 author"])
    assert [_record(found)["dataset"] for found in (folder, old, new)] == [DS_V2_1, DS_V2, DS_V2_1]
    for item in ITEMS:
        reference = json.loads((layout.dataset / "ds-v2" / item / "expected.json").read_text(encoding="utf-8"))
        result = reference | {"supervisor": "\n".join(reference["supervisors"]), "abstract": None}
        output = {"result": result, "model_name": "synthetic", "saved_at": "2026-07-20T00:00:00"}
        (layout.dataset / item / "actual").mkdir()
        (layout.dataset / item / "actual" / "ocr.json").write_text(json.dumps(output), encoding="utf-8")
    for name, right in ((DS_V2, 4), (DS_V2_1, 3)):
        (tmp_path / name).mkdir()
        v2 = baseline(layout.dataset, tmp_path / name, EXTRACTION, dataset=name, items=ITEMS, emit=lambda _: None)
        report = (v2 / "report.md").read_text(encoding="utf-8")
        assert _record(v2)["dataset"] == name and f"on {name}, no call made" in report
        assert f"| author | {right}/4 " in report
