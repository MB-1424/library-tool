"""S-04's runner and run command on the fake Messages API (evals/runner.py, evals/run.py; the S-04 spec's AC-5): the
pre-registered smoke as 61 calls in the seed's order, each setup's request, the same image bytes for every setup, the
dry-run plan and its costs, no call without the plan's confirmation, the run cap, a billing 400 aborting with nothing
scored, an infrastructure outcome repeated once, records without a value beside raw/ with them, and the key search.
Synthetic photos, references and answers only, in a temporary folder (R-10); no network, no SDK import (R-24)."""

import asyncio
import base64
import dataclasses
import hashlib
import io
import json
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import httpx2
import pytest
from fake_api import KEY, RoutedAPI, Scripted, Sleeps, error, ok, provider_settings, seeded_rng
from PIL import Image

from evals.references import load_reference
from evals.run import run_plan
from evals.runner import (
    ABSTRACT_SETUPS,
    ALL_ITEMS,
    ARM,
    FULL,
    METADATA_SETUPS,
    PAGES,
    RUNS,
    SMOKE,
    SMOKE_ITEMS,
    TITLE_PAGE_ALONE,
    WITH_COVER,
    ItemRun,
    execute,
    full_plan,
    item_run_costs,
    ordered,
    plan_id,
    prepare,
    smoke_plan,
)
from libtool.provider.adapter import Adapter
from libtool.provider.client import build_client

SETTINGS = provider_settings()
SEED = 20261116
# Sentinels in the answers and references (synthetic, R-10): none may reach a committed file or a printed line.
TITLE, AUTHOR, PAGE_TEXT = "Sentinel Title Alpha", "Sentinel Author Beta", "Sentinel page text gamma " * 12
METADATA = {
    "title_main": TITLE,
    "title_separator": None,
    "title_subtitle": None,
    "title_parallel": None,
    "author": AUTHOR,
    "supervisors": ["Sentinel Delta Omega"],
    "date_printed": "2024",
    "college_forms": ["Sentinel College"],
    "department_forms": ["Sentinel Department"],
}
PAGE = {"page_status": "transcribed", "header": "Sentinel Header", "text": PAGE_TEXT, "keywords": None}
CREDIT = "Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing."


def _photo(path: Path, size: tuple[int, int], seed: int) -> None:
    buffer = io.BytesIO()
    Image.effect_noise(size, 40 + seed).convert("RGB").save(buffer, format="JPEG", quality=85)
    path.write_bytes(buffer.getvalue())


def _dataset(root: Path) -> Path:
    """The four smoke items, synthetic: three theses with one English abstract page each and a book without one."""
    for number, item in enumerate(SMOKE_ITEMS):
        folder = root / item
        folder.mkdir(parents=True)
        reference = {
            "title": TITLE,
            "author": AUTHOR,
            "supervisor": "Dr. Sentinel Delta Omega",
            "year": "2024",
            "college": "Sentinel College",
            "department": "Sentinel Department",
            "language": "english",
            "abstract": None if item == "item15" else "Sentinel Header " + PAGE_TEXT,
        }
        (folder / "expected.json").write_text(json.dumps(reference), encoding="utf-8")
        _photo(folder / "inner.jpg", (420, 600), number)
        _photo(folder / "cover.jpg", (400, 580), number + 10)
        if item != "item15":
            _photo(folder / "abstract1.jpg", (410, 590), number + 20)
    return root


def _answers(metadata: list[Scripted] | None = None, pages: list[Scripted] | None = None) -> dict[str, list[Scripted]]:
    return {
        "Title page": metadata if metadata is not None else [ok(json.dumps(METADATA)) for _ in range(40)],
        "Abstract page 1": pages if pages is not None else [ok(json.dumps(PAGE)) for _ in range(21)],
    }


def _smoke(tmp_path: Path, confirm: str | None, fake: RoutedAPI, *, cap: int | None = None) -> tuple[int, list[str]]:
    lines: list[str] = []
    dataset = tmp_path / "eval"
    if not dataset.exists():
        _dataset(dataset)
    extra: dict[str, Any] = {} if cap is None else {"cap_micro_usd": cap}
    code = asyncio.run(
        run_plan(
            SETTINGS,
            SMOKE,
            dataset=dataset,
            runs=tmp_path / "runs",
            seed=SEED,
            confirm=confirm,
            transport=fake.transport(),
            environ={},
            emit=lines.append,
            **extra,
        )
    )
    return code, lines


def _plan_id(lines: list[str]) -> str:
    return next(line.split("plan ", 1)[1].split()[0] for line in lines if line.startswith("S-04 smoke plan "))


def test_the_smoke_plan_is_61_calls_of_the_pre_registered_setups(tmp_path: Path) -> None:
    prepared = asyncio.run(prepare(_dataset(tmp_path), SMOKE_ITEMS, SETTINGS.images))
    plan = smoke_plan(prepared)
    assert len(METADATA_SETUPS) == 5 and len(ABSTRACT_SETUPS) == 6 and ARM.thinking == "between_tools"
    assert sum(prepared[run.item].calls(run.variant) for run in plan) == 61
    assert sum(run.variant in (WITH_COVER, TITLE_PAGE_ALONE) for run in plan) == 40
    assert {run.item for run in plan if run.variant == PAGES} == {"item04", "item06", "item11"}
    assert ordered(plan, SEED) == ordered(plan, SEED) != plan
    assert sorted(map(repr, ordered(plan, SEED))) == sorted(map(repr, plan))


def test_a_dry_run_prints_the_plan_and_its_costs_and_makes_no_call(tmp_path: Path) -> None:
    fake = RoutedAPI(_answers())
    code, lines = _smoke(tmp_path, None, fake)
    assert code == 0
    assert fake.requests == []
    text = "\n".join(lines)
    for expected in (
        "item-runs 61",
        "calls 61",
        "expected cost $",
        "ceiling $",
        "run cap $10.00",
        "dry run: no call made",
    ):
        assert expected in text
    assert f"--seed {SEED} --confirm {_plan_id(lines)}" in text


def test_no_call_without_the_plans_own_confirmation(tmp_path: Path) -> None:
    fake = RoutedAPI(_answers())
    code, lines = _smoke(tmp_path, "000000000000", fake)
    assert code == 2
    assert fake.requests == []
    assert any("does not match" in line for line in lines)


def test_a_confirmed_run_sends_each_setups_request_in_the_seeds_order(tmp_path: Path) -> None:
    _, dry = _smoke(tmp_path, None, RoutedAPI(_answers()))
    fake = RoutedAPI(_answers())
    code, lines = _smoke(tmp_path, _plan_id(dry), fake)
    assert code == 0, lines
    assert fake.counts() == {"Title page": 40, "Abstract page 1": 21}
    prepared = asyncio.run(prepare(tmp_path / "eval", SMOKE_ITEMS, SETTINGS.images))
    order = ordered(smoke_plan(prepared), SEED)
    assert len(fake.requests) == len(order)  # one call per item-run in the smoke: the i-th request is the i-th run
    for run, (label, body) in zip(order, fake.requests, strict=True):
        setup = run.setup
        thinking = {"type": setup.thinking}
        assert (body["model"], body["output_config"]["effort"], body["thinking"], body["max_tokens"]) == (
            setup.model,
            setup.effort,
            thinking,
            16_000,
        )
        images = [block["source"]["data"] for block in body["messages"][0]["content"] if block["type"] == "image"]
        item = prepared[run.item]
        if run.variant == PAGES:
            assert label == "Abstract page 1" and images == [_b64(item.pages[0].image.jpeg)]
        else:
            expected = [item.title_page] + ([item.cover] if run.variant == WITH_COVER else [])
            assert label == "Title page" and images == [_b64(image.image.jpeg) for image in expected if image]


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def test_the_records_hold_no_value_while_raw_holds_them(tmp_path: Path) -> None:
    _, dry = _smoke(tmp_path, None, RoutedAPI(_answers()))
    code, lines = _smoke(tmp_path, _plan_id(dry), RoutedAPI(_answers()))
    assert code == 0
    (run_dir,) = (tmp_path / "runs").iterdir()
    committed = {path.name: path.read_text(encoding="utf-8") for path in run_dir.iterdir() if path.is_file()}
    assert set(committed) == {"run.json", "scores.json", "report.md"}
    raw = "".join(path.read_text(encoding="utf-8") for path in (run_dir / "raw").iterdir())
    for sentinel in (TITLE, AUTHOR, "Sentinel page text", "Sentinel Header"):
        assert sentinel in raw
        assert all(sentinel not in text for text in [*committed.values(), *lines])
    assert "req_synthetic_1" in raw and "req_synthetic_1" not in committed["run.json"]  # ids masked when committed
    for text in [*committed.values(), raw, *lines]:
        assert KEY not in text
    run = json.loads(committed["run.json"])
    assert (run["stopped"], run["seed"], len(run["executions"]), run["dataset"]) == (None, SEED, 61, "ds@v1")
    assert len(json.loads(committed["scores.json"])) == 61


def test_a_key_shaped_text_in_an_answer_stops_the_run_and_writes_no_raw_file(tmp_path: Path) -> None:
    leaking = dict(METADATA, author="sk-ant-" + "z" * 30)
    _, dry = _smoke(tmp_path, None, RoutedAPI(_answers()))
    answers = _answers(metadata=[ok(json.dumps(leaking)) for _ in range(40)])
    code, lines = _smoke(tmp_path, _plan_id(dry), RoutedAPI(answers))
    assert code == 3
    assert lines[-1].startswith("key check: FAILED")
    (run_dir,) = (tmp_path / "runs").iterdir()
    raw = run_dir / "raw"
    assert all("sk-ant-" not in path.read_text(encoding="utf-8") for path in raw.iterdir()) if raw.exists() else True
    assert not (run_dir / "run.json").exists()  # nothing more is written once the check fails


def _execute(
    tmp_path: Path, runs: list[ItemRun], answers: dict[str, list[Scripted]], cap: int
) -> tuple[Any, RoutedAPI]:
    prepared = asyncio.run(prepare(_dataset(tmp_path), SMOKE_ITEMS, SETTINGS.images))
    fake = RoutedAPI(answers)

    async def run() -> Any:
        client = build_client(SETTINGS, transport=fake.transport(), environ={})
        adapter = Adapter(SETTINGS, client, rng=seeded_rng(), sleep=Sleeps())
        try:
            return await execute(runs, prepared, adapter, SETTINGS, cap_micro_usd=cap, emit=lambda line: None)
        finally:
            await client.close()

    return asyncio.run(run()), fake


METADATA_RUN = ItemRun("item04", METADATA_SETUPS[0], WITH_COVER)
PAGE_RUN = ItemRun("item04", ABSTRACT_SETUPS[0], PAGES)


def test_the_cap_stops_before_an_item_run_that_could_pass_it(tmp_path: Path) -> None:
    prepared = asyncio.run(prepare(_dataset(tmp_path / "sizes"), SMOKE_ITEMS, SETTINGS.images))
    worst = 2 * item_run_costs(METADATA_RUN, prepared, SETTINGS.provider.prices).ceiling
    outcome, fake = _execute(tmp_path, [METADATA_RUN, METADATA_RUN, METADATA_RUN], _answers(), cap=worst + 1)
    assert outcome.stopped == "cap"
    assert len(fake.requests) == 1  # the second run's worst case would pass the cap beside the first run's cost
    nothing, idle = _execute(tmp_path / "again", [METADATA_RUN], _answers(), cap=worst - 1)
    assert (nothing.stopped, idle.requests) == ("cap", [])


def test_an_attempt_that_reports_no_cost_counts_at_its_worst_against_the_cap(tmp_path: Path) -> None:
    """A request that timed out may still be billed, and the API's pages do not say; nothing says so either way, so the
    cap takes the worst: before S-14 round 2 such an attempt counted as nothing."""
    prepared = asyncio.run(prepare(_dataset(tmp_path / "sizes"), SMOKE_ITEMS, SETTINGS.images))
    ceiling = item_run_costs(PAGE_RUN, prepared, SETTINGS.provider.prices).ceiling
    lost = _answers(pages=[httpx2.ReadTimeout("synthetic"), *[ok(json.dumps(PAGE)) for _ in range(3)]])
    outcome, fake = _execute(tmp_path, [PAGE_RUN, PAGE_RUN], lost, cap=2 * ceiling + ceiling // 2)
    assert (outcome.stopped, len(fake.requests)) == ("cap", 2)  # one attempt lost, one answered; no second item-run
    unreached = _answers(pages=[httpx2.ConnectTimeout("synthetic"), *[ok(json.dumps(PAGE)) for _ in range(3)]])
    outcome, fake = _execute(tmp_path / "again", [PAGE_RUN, PAGE_RUN], unreached, cap=2 * ceiling + ceiling // 2)
    assert (outcome.stopped, len(fake.requests)) == (None, 3)  # never sent, so never billed


def test_a_billing_400_aborts_and_nothing_is_scored(tmp_path: Path) -> None:
    answers = _answers(metadata=[error(400, "invalid_request_error", CREDIT)])
    outcome, fake = _execute(tmp_path, [METADATA_RUN, PAGE_RUN], answers, cap=10_000_000)
    assert outcome.stopped == "abort PROVIDER_QUOTA_EXHAUSTED"
    assert len(fake.requests) == 1
    assert [execution.verdict for execution in outcome.executions] == ["abort"]


def test_an_infrastructure_outcome_is_repeated_once(tmp_path: Path) -> None:
    server = [error(500, "api_error"), error(500, "api_error")]  # the adapter's two attempts
    answers = _answers(pages=[*server, ok(json.dumps(PAGE))])
    outcome, fake = _execute(tmp_path, [PAGE_RUN], answers, cap=10_000_000)
    assert outcome.stopped is None
    assert len(fake.requests) == 3
    assert [(execution.verdict, execution.repeated) for execution in outcome.executions] == [
        ("infrastructure", False),
        ("scored", True),
    ]
    twice = _answers(pages=[*server, *server])
    again, fake_again = _execute(tmp_path / "again", [PAGE_RUN], twice, cap=10_000_000)
    assert len(fake_again.requests) == 4
    assert [execution.verdict for execution in again.executions] == ["infrastructure", "infrastructure"]


def test_the_synthetic_dataset_reads_as_ds_v1_does(tmp_path: Path) -> None:
    reference = load_reference(_dataset(tmp_path) / "item04")
    assert (reference.fields["supervisors"], reference.language) == ("Sentinel Delta Omega", "english")


# --- S-37's full plan (the S-37 spec's Plan, AC-3) --------------------------------------------------------------------

BOOKS, TWO_PAGES = ("item13", "item14", "item15"), ("item05", "item12")


def _full_dataset(root: Path, items: Sequence[str] = ALL_ITEMS) -> Path:
    """Synthetic items shaped as ds@v1's: one English abstract page on 01-12, two on 05 and 12, none on the books."""
    for number, item in enumerate(items):
        folder = root / item
        folder.mkdir(parents=True)
        pages = 0 if item in BOOKS else 2 if item in TWO_PAGES else 1
        reference = {
            "title": TITLE,
            "author": AUTHOR,
            "supervisor": None if pages == 0 else "Dr. Sentinel Delta Omega",
            "year": "2024",
            "college": None if pages == 0 else "Sentinel College",
            "department": None if pages == 0 else "Sentinel Department",
            "language": "english",
            "abstract": "Sentinel Header " + PAGE_TEXT if pages else None,
        }
        (folder / "expected.json").write_text(json.dumps(reference), encoding="utf-8")
        _photo(folder / "inner.jpg", (140, 200), number)
        _photo(folder / "cover.jpg", (130, 190), number + 30)
        for page in range(pages):
            _photo(folder / f"abstract{page + 1}.jpg", (135, 195), number + 60 + page)
    return root


def _run(tmp_path: Path, confirm: str | None, fake: RoutedAPI, items: Sequence[str]) -> tuple[int, list[str]]:
    lines: list[str] = []
    dataset = tmp_path / "eval"
    if not dataset.exists():
        _full_dataset(dataset, items)
    code = asyncio.run(
        run_plan(
            SETTINGS,
            FULL,
            dataset=dataset,
            runs=tmp_path / "runs",
            seed=SEED,
            confirm=confirm,
            items=items,
            transport=fake.transport(),
            environ={},
            emit=lines.append,
        )
    )
    return code, lines


def _full_id(lines: list[str]) -> str:
    return next(line.split("plan ", 1)[1].split()[0] for line in lines if line.startswith("S-37 full plan "))


def test_the_full_plan_is_702_calls_in_666_item_runs_over_three_runs(tmp_path: Path) -> None:
    prepared = asyncio.run(prepare(_full_dataset(tmp_path), ALL_ITEMS, SETTINGS.images))
    plan = full_plan(prepared)
    calls = [prepared[run.item].calls(run.variant) for run in plan]
    assert (len(plan), sum(calls), RUNS, FULL.runs, FULL.cap_micro_usd) == (666, 702, 3, 3, 40_000_000)
    assert sum(run.variant in (WITH_COVER, TITLE_PAGE_ALONE) for run in plan) == 450
    assert sum(count for run, count in zip(plan, calls, strict=True) if run.variant == PAGES) == 252
    assert Counter(run.repeat for run in plan) == {1: 222, 2: 222, 3: 222}
    assert {run.setup for run in plan if run.variant == PAGES} == set(ABSTRACT_SETUPS)  # no arm (AC-9 decision (b))
    assert {run.item for run in plan if run.variant == PAGES} == set(ALL_ITEMS) - set(BOOKS)
    order = ordered(plan, SEED)
    assert sorted(map(repr, order)) == sorted(map(repr, plan)) and len({run.repeat for run in order[:20]}) == 3


def test_the_full_plan_needs_both_photos_of_every_item(tmp_path: Path) -> None:
    dataset = _full_dataset(tmp_path, ("item04", "item13"))
    (dataset / "item13" / "cover.jpg").unlink()
    prepared = asyncio.run(prepare(dataset, ("item04", "item13"), SETTINGS.images))
    with pytest.raises(ValueError, match="item13"):
        full_plan(prepared)


def test_a_single_run_plans_id_is_s04s_and_a_full_plans_names_its_repeats(tmp_path: Path) -> None:
    prepared = asyncio.run(prepare(_dataset(tmp_path), SMOKE_ITEMS, SETTINGS.images))
    order, prices = ordered(smoke_plan(prepared), SEED), SETTINGS.provider.prices

    def s04_id(runs: list[ItemRun]) -> str:  # S-04's canonical form, as evals/runner.py built it at r35
        canonical = {
            "seed": SEED,
            "max_tokens": 16_000,
            "prices": prices.verified.isoformat(),
            "order": [[run.item, run.setup.name, run.variant] for run in runs],
            "references": {item: ready.reference.sha256 for item, ready in prepared.items()},
            "images": {item: [_sha256(i.image.jpeg) for i in ready.all_images()] for item, ready in prepared.items()},
        }
        return hashlib.sha256(json.dumps(canonical, sort_keys=True).encode("utf-8")).hexdigest()[:12]

    assert plan_id(order, SEED, prepared, prices) == s04_id(order)
    repeated = [dataclasses.replace(run, repeat=2) for run in order]
    assert plan_id(repeated, SEED, prepared, prices) != s04_id(repeated)


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def test_a_dry_run_of_the_full_plan_prints_it_and_makes_no_call(tmp_path: Path) -> None:
    fake = RoutedAPI({})
    code, lines = _run(tmp_path, None, fake, ALL_ITEMS)
    assert (code, fake.requests) == (0, [])
    text = "\n".join(lines)
    for expected in (
        "3 runs",
        "item-runs 666, calls 702: metadata 450, abstract pages 252",
        "expected cost $",
        "ceiling $",
        "run cap $40.00",
        "dry run: no call made",
    ):
        assert expected in text
    assert f"-m evals.run --plan full --seed {SEED} --confirm {_full_id(lines)}" in text


def test_a_confirmed_full_run_records_each_repeat_and_the_s37_report(tmp_path: Path) -> None:
    items = ("item04", "item05", "item15")  # one page, two pages, a book: 144 calls over 3 runs
    answers: dict[str, list[Scripted]] = {
        "Title page": [ok(json.dumps(METADATA)) for _ in range(90)],
        "Abstract page 1": [ok(json.dumps(PAGE)) for _ in range(36)],
        "Abstract page 2": [ok(json.dumps(PAGE)) for _ in range(18)],
    }
    _, dry = _run(tmp_path, None, RoutedAPI({}), items)
    fake = RoutedAPI(answers)
    code, lines = _run(tmp_path, _full_id(dry), fake, items)
    assert code == 0, lines[-5:]
    assert fake.counts() == {"Title page": 90, "Abstract page 1": 36, "Abstract page 2": 18}
    (run_dir,) = (tmp_path / "runs").iterdir()
    assert run_dir.name.startswith("s37-full-")
    committed = {path.name: path.read_text(encoding="utf-8") for path in run_dir.iterdir() if path.is_file()}
    run = json.loads(committed["run.json"])
    assert (run["step"], run["plan_kind"], run["runs"], len(run["executions"])) == ("S-37", "full", 3, 126)
    assert {execution["repeat"] for execution in run["executions"]} == {1, 2, 3}
    assert all(len(entry) == 4 for entry in run["plan"])  # item, setup, variant, repeat
    scores = json.loads(committed["scores.json"])
    assert all(score["repeat"] in (1, 2, 3) and score["burden"] is not None for score in scores)
    for heading in ("# S-37 full report", "## Runs", "## Noise margins and ties", "## Cover comparison"):
        assert heading in committed["report.md"]
    for text in [*committed.values(), *lines]:
        assert all(sentinel not in text for sentinel in (TITLE, AUTHOR, "Sentinel page text", "Sentinel Header"))
        assert KEY not in text
