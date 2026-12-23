"""The harness on ds@v2 (S-12's AC-11 and AC-12) on the fake Messages API, synthetic photos, references and answers only
(R-10): the plan of named items and setups, dry and paid, each page scored on its own photo's reference and edit_burden
by hand; a changed photo or reference refused before any call; a stored run rescored equal to its direct scoring, in a
new folder, its own files byte-equal, on ds@v1 too, its flags, outcomes and compositions by the current rules (S-14's
AC-4); a run whose photos or results differ refused."""

import asyncio
import base64
import json
import shutil
from pathlib import Path
from typing import Any

import httpx2
import pytest
from ds_v2_synthetic import CHAIN, EXTRACTION, Layout, chain_drafts, written
from fake_api import RoutedAPI, Scripted, error, ok, provider_settings

from evals.dataset import DatasetError, load_dataset
from evals.named import PlanError, named_plan
from evals.references import DS_V1, DS_V2
from evals.rescore import RescoreError, recomposed, rescore, stored_executions
from evals.run import main, run_plan
from evals.runner import PreparedItem, prepare

SETTINGS = provider_settings()
SEED = 20261222
ITEMS = ("item01", "item05", "item07", "item13")
SETUPS = ("metadata sonnet low", "abstract opus medium")
# D-O's draft is what CHAIN's references hold, so an answer equal to it scores perfectly; these two do not.
AUTHOR = "Sentinel Authors"  # item07: one letter too many
PAGE_TWO = "phi chi psi"  # item05's second page: its last word dropped


@pytest.fixture(scope="module")
def layout(tmp_path_factory: pytest.TempPathFactory) -> Layout:
    return written(tmp_path_factory.mktemp("ds-v2-runs"))


def _answers(layout: Layout) -> dict[str, list[Scripted]]:
    """Every call answered by its photo with what D-O's draft gives it, but for the two planted errors."""
    drafts = chain_drafts()["opus"]
    drafts["item07"]["metadata"]["author"] = AUTHOR
    drafts["item05"]["pages"][1]["text"] = PAGE_TWO
    prepared = asyncio.run(prepare(layout.dataset, ITEMS, SETTINGS.images, DS_V2))
    uploads = load_dataset(layout.dataset, DS_V2, ITEMS).photos
    by_image: dict[str, dict[str, Any]] = {}
    for item, ready in prepared.items():
        assert ready.title_page is not None
        by_image[_b64(ready.title_page.image.jpeg)] = drafts[item]["metadata"]
        pages = {page["photo"]: {k: v for k, v in page.items() if k != "photo"} for page in drafts[item]["pages"]}
        for image, path in zip(ready.pages, uploads[item].abstract_pages, strict=True):
            by_image[_b64(image.image.jpeg)] = pages[path.name]

    async def answer(request: httpx2.Request) -> httpx2.Response:
        blocks = json.loads(request.content)["messages"][0]["content"]
        image = next(block["source"]["data"] for block in blocks if block["type"] == "image")
        return ok(json.dumps(by_image[image]))

    return {label: [answer] * 20 for label in ("Title page", "Abstract page 1", "Abstract page 2")}


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _run(layout: Layout, runs: Path, fake: RoutedAPI, *, confirm: bool, repeats: int = 1) -> tuple[int, list[str]]:
    kind = named_plan("S-14", ITEMS, SETUPS, repeats)
    lines: list[str] = []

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

    code = once(None)
    if confirm and code == 0:
        code = once(next(line.split("plan ", 1)[1].split()[0] for line in lines if line.startswith("S-14 named plan ")))
    return code, lines


def _stored(layout: Layout, tmp: Path, *, repeats: int = 1) -> Path:
    """A named plan's stored run; its folder."""
    code, lines = _run(layout, tmp / "runs", RoutedAPI(_answers(layout)), confirm=True, repeats=repeats)
    assert code == 0, lines[-3:]
    (folder,) = (tmp / "runs").iterdir()
    return folder


def _scores(folder: Path) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = json.loads((folder / "scores.json").read_text(encoding="utf-8"))
    return found


def _bytes(folder: Path) -> dict[str, bytes]:
    return {p.relative_to(folder).as_posix(): p.read_bytes() for p in folder.rglob("*") if p.is_file()}


def test_a_named_plan_is_priced_and_named_whole_and_makes_no_call_without_its_id(
    layout: Layout, tmp_path: Path
) -> None:
    fake = RoutedAPI({})
    code, lines = _run(layout, tmp_path / "runs", fake, confirm=False, repeats=2)
    text = "\n".join(lines)
    assert (code, fake.requests) == (0, []) and not (tmp_path / "runs").exists()
    # 4 items x 1 metadata setup and 3 items x 1 abstract setup, twice; item05 has two pages of its own language
    assert (
        "ds@v2" in text and "item-runs 14, calls 16: metadata 8, abstract pages 8" in text and "run cap $10.00" in text
    )
    command = (
        '--plan named --step S-14 --items item01,item05,item07,item13 --setups "metadata sonnet low,abstract opus '
    )
    assert command + f'medium" --runs 2 --seed {SEED} --confirm ' in text


def test_ds_v2_scores_every_page_on_its_own_reference_and_the_burden_by_hand(layout: Layout, tmp_path: Path) -> None:
    folder = _stored(layout, tmp_path)
    run = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    assert (folder.name[:10], run["dataset"], run["metrics"]["edit_burden"]) == (
        "s14-named-",
        "ds@v2",
        "edit_burden@v3",
    )
    scores = {(score["item"], score["component"]): score for score in _scores(folder)}
    assert len(scores) == 7 and {score["variant"] for score in scores.values()} == {
        "title page and cover",
        "abstract pages",
    }
    for key, score in scores.items():
        planted = {("item07", "metadata"): 1, ("item05", "abstract"): len(" omega")}.get(key, 0)
        assert (key, score["burden"], score["burden_plain"]) == (key, planted, planted)
    assert [field["field"] for field in scores[("item07", "metadata")]["fields"] if not field["scored"]] == ["language"]
    first, second = scores[("item05", "abstract")]["pages"]
    assert (first["edits"], second["edits"], second["deletion_run"]) == (0, len(" omega"), 1)
    (page,) = scores[("item01", "abstract")]["pages"]  # the Arabic page alone was sent, and scored on its own reference
    assert page["edits"] == 0 and not scores[("item01", "abstract")]["keywords_invented"]
    (page,) = scores[("item07", "abstract")]["pages"]  # its second photo: matched by the photo, not by the order
    assert (page["edits"], page["reference_chars"] > 0) == (0, True)
    report = (folder / "report.md").read_text(encoding="utf-8")
    assert "## Edit burden (edit_burden@v3" in report and "Reference defects" not in report
    assert "Sentinel" not in report


def test_a_failed_call_is_typed_in_full_in_the_burden(layout: Layout, tmp_path: Path) -> None:
    refused = [error(400, "invalid_request_error", "Could not process image")] * 20  # the model's outcome (§3.4)
    answers = _answers(layout) | {"Title page": list(refused), "Abstract page 2": list(refused)}
    code, lines = _run(layout, tmp_path / "runs", RoutedAPI(answers), confirm=True)
    assert code == 0, lines[-3:]
    (folder,) = (tmp_path / "runs").iterdir()
    scores = {(score["item"], score["component"]): score for score in _scores(folder)}
    book = load_dataset(layout.dataset, DS_V2, ITEMS).references["item13"].fields
    typed = sum(len(book[name] or "") for name in ("title", "author", "year"))
    assert (scores[("item13", "metadata")]["fields"], scores[("item13", "metadata")]["burden"]) == ([], typed)
    lost = scores[("item05", "abstract")]
    assert lost["burden"] == len(" phi chi psi omega") + len("six")  # page two's text and keywords, page one kept
    assert lost["pages"][0]["edits"] == 0 and "empty" in lost["pages"][1]["catastrophic"]


def test_a_looping_page_is_catastrophic_and_its_text_stays_in_the_burden(layout: Layout, tmp_path: Path) -> None:
    looped = " ".join(["phi chi psi omega"] * 40)
    page_two = {"page_status": "transcribed", "header": "Page Two", "text": looped, "keywords": "six"}
    answers = _answers(layout) | {"Abstract page 2": [ok(json.dumps(page_two))] * 20}
    code, lines = _run(layout, tmp_path / "runs", RoutedAPI(answers), confirm=True)
    assert code == 0, lines[-3:]
    (folder,) = (tmp_path / "runs").iterdir()
    (score,) = [s for s in _scores(folder) if (s["item"], s["component"]) == ("item05", "abstract")]
    assert "looped" in score["pages"][1]["catastrophic"] and "looped" not in score["pages"][0]["catastrophic"]
    assert score["burden"] == len(looped) - len("phi chi psi omega")  # a librarian deletes every repeat


@pytest.mark.parametrize("name", ["item07/abstract1.jpg", "ds-v2/item13/expected.json"])
def test_a_changed_photo_or_reference_is_refused_before_any_call(layout: Layout, tmp_path: Path, name: str) -> None:
    dataset = tmp_path / "eval"
    shutil.copytree(layout.dataset, dataset, ignore=shutil.ignore_patterns("local"))
    (dataset / name).write_bytes((dataset / name).read_bytes() + b" ")
    fake = RoutedAPI({})
    code, lines = _run(
        Layout(layout.repo, layout.local, dataset, layout.projects), tmp_path / "runs", fake, confirm=True
    )
    assert (code, fake.requests) == (2, []) and not (tmp_path / "runs").exists()
    assert lines == [f"ds@v2: {name}: not the file the manifest records: no call made"]


@pytest.mark.parametrize("repeats", [1, 2])
def test_a_rescore_equals_the_direct_scoring_and_leaves_the_stored_run_as_it_was(
    layout: Layout, tmp_path: Path, repeats: int
) -> None:
    stored = _stored(layout, tmp_path, repeats=repeats)
    before = _bytes(stored)
    lines: list[str] = []
    folder = rescore(tmp_path / "runs", layout.dataset, stored.name, DS_V2, EXTRACTION, emit=lines.append)
    assert _bytes(stored) == before and folder.name.startswith("s12-rescore-")
    direct = [score | {"seconds": round(score["seconds"], 3)} for score in _scores(stored)]
    assert _scores(folder) == direct  # every number the same; run.json keeps the wall clock to the millisecond
    assert set(_bytes(folder)) == {"run.json", "scores.json", "report.md"}  # no raw/: no value is copied
    run = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    assert (run["source_run"], run["source_dataset"], run["recomposed_differently"]) == (stored.name, "ds@v2", 0)
    printed = "\n".join(lines)
    assert f"Rescored without a call from the stored run {stored.name}." in printed
    assert "Sentinel" not in printed and all(b"Sentinel" not in data for data in _bytes(folder).values())
    assert ("## Noise margins" in printed) == (repeats > 1) and "Reference defects" not in printed


def test_a_rescore_scores_what_the_composition_gives_now_and_counts_what_changed(
    layout: Layout, tmp_path: Path
) -> None:
    """As if the run had been composed under another field contract: the parts are the call's, the title is not."""
    stored = _stored(layout, tmp_path)
    direct = _scores(stored)
    entries = _entries(stored)
    next(e for e in entries if e["result"]["metadata"])["result"]["metadata"]["result"]["title"] = "Another Title"
    _store(stored, entries)
    folder = rescore(tmp_path / "runs", layout.dataset, stored.name, DS_V2, EXTRACTION, emit=lambda line: None)
    assert json.loads((folder / "run.json").read_text(encoding="utf-8"))["recomposed_differently"] == 1
    assert [score["fields"] for score in _scores(folder)] == [score["fields"] for score in direct]


def _flagged_by_the_old_rule(abstract: dict[str, Any]) -> None:
    """item05's pages as S-37's run stored item10's (I-56): the second flagged as a loop, suspect, nothing composed."""
    page = abstract["pages"][1]
    page |= {"outcome": "suspect", "code": "OUTPUT_SUSPECT"}
    page["flags"].insert(0, {"name": "abstract_repetition", "field": "abstract", "page": 1})
    abstract |= {"outcome": "suspect", "result": None}


def _not_flagged_by_the_old_rule(abstract: dict[str, Any]) -> None:
    """A loop as a rule that misses it would have stored it: both pages ok and composed."""
    page = abstract["pages"][1]
    page |= {"outcome": "ok", "code": None}
    page["flags"] = [flag for flag in page["flags"] if flag["name"] != "abstract_repetition"]
    composed = {"abstract": "stored", "keywords": None, "entered": [0, 1], "left_out": [], "flags": []}
    abstract |= {"outcome": "ok", "result": composed}


RUN_OF_8 = "phi chi psi omega rho sigma tau upsilon"


@pytest.mark.parametrize(
    ("text", "stored_as", "outcome"),
    [
        (" ".join(f"{RUN_OF_8} row{n}" for n in range(6)), _flagged_by_the_old_rule, "ok"),  # printed so, no loop
        (" ".join([RUN_OF_8] * 6), _not_flagged_by_the_old_rule, "suspect"),
    ],
    ids=["flagged by the old rule", "missed by the old rule"],
)
def test_a_rescore_sets_flags_outcome_and_abstract_by_the_current_rules_and_counts_the_change(
    layout: Layout, tmp_path: Path, text: str, stored_as: Any, outcome: str
) -> None:
    page_two = {"page_status": "transcribed", "header": "Page Two", "text": text, "keywords": "six"}
    answers = _answers(layout) | {"Abstract page 2": [ok(json.dumps(page_two))] * 20}
    code, lines = _run(layout, tmp_path / "runs", RoutedAPI(answers), confirm=True)
    assert code == 0, lines[-3:]
    (stored,) = (tmp_path / "runs").iterdir()
    direct = [score | {"seconds": round(score["seconds"], 3)} for score in _scores(stored)]
    entries, record = _entries(stored), json.loads((stored / "run.json").read_text(encoding="utf-8"))
    truth = stored_executions(stored, record)  # what the service itself returned for these outputs under these rules
    (abstract,) = [e["result"]["abstract"] for e in entries if e["item"] == "item05" and e["result"]["abstract"]]
    assert abstract["outcome"] == outcome
    stored_as(abstract)
    _store(stored, entries)
    before = _bytes(stored)
    references = load_dataset(layout.dataset, DS_V2, ITEMS).references
    old = stored_executions(stored, record)
    assert old != truth
    assert [recomposed(e, references[e.item_run.item], EXTRACTION) for e in old] == truth
    printed: list[str] = []
    folder = rescore(tmp_path / "runs", layout.dataset, stored.name, DS_V2, EXTRACTION, emit=printed.append)
    assert _bytes(stored) == before and _scores(folder) == direct
    run = json.loads((folder / "run.json").read_text(encoding="utf-8"))
    assert (run["recomposed_differently"], run["abstracts_changed"]) == (1, 1)
    assert "composed or flagged otherwise than the run stored them: 1 (abstract 1, metadata 0)" in printed[-1]


def _older(value: Any) -> Any:
    """A record as S-04 stored it: no run's number and no thinking counts, which S-37 added."""
    if isinstance(value, dict):
        newer = {"runs", "repeat", "thinking_blocks", "thinking_tokens"}
        return {key: _older(found) for key, found in value.items() if key not in newer}
    return [_older(found) for found in value] if isinstance(value, list) else value


def test_a_run_stored_before_s37_is_rescored_too(layout: Layout, tmp_path: Path) -> None:
    stored = _stored(layout, tmp_path)
    direct = [score | {"seconds": round(score["seconds"], 3)} for score in _scores(stored)]
    record = _older(json.loads((stored / "run.json").read_text(encoding="utf-8")))
    (stored / "run.json").write_text(json.dumps(record), encoding="utf-8")
    _store(stored, _older(_entries(stored)))
    folder = rescore(tmp_path / "runs", layout.dataset, stored.name, DS_V2, EXTRACTION, emit=lambda line: None)
    assert _older(_scores(folder)) == _older(direct)  # every score; the thinking counts it never had stay unknown


def test_a_rescore_on_ds_v1_scores_the_same_outputs_on_the_other_references(layout: Layout, tmp_path: Path) -> None:
    stored = _stored(layout, tmp_path)
    folder = rescore(tmp_path / "runs", layout.dataset, stored.name, DS_V1, EXTRACTION, emit=lambda line: None)
    scores = {(score["item"], score["component"]): score for score in _scores(folder)}
    assert all(score["burden_plain"] is None for score in scores.values())
    assert len(scores[("item05", "abstract")]["pages"]) == 1  # ds@v1 holds the two pages as one text


def _entries(stored: Path) -> list[dict[str, Any]]:
    with (stored / "raw" / "results.jsonl").open(encoding="utf-8") as lines:
        return [json.loads(line) for line in lines]


def _store(stored: Path, entries: list[dict[str, Any]]) -> None:
    text = "".join(json.dumps(entry) + "\n" for entry in entries)
    (stored / "raw" / "results.jsonl").write_text(text, encoding="utf-8")


def _aborted(layout: Layout, stored: Path, entries: list[dict[str, Any]]) -> str:
    run = json.loads((stored / "run.json").read_text(encoding="utf-8"))
    (stored / "run.json").write_text(json.dumps(run | {"stopped": "abort: synthetic"}), encoding="utf-8")
    return r"it stopped before its plan's end \(abort: synthetic\), so nothing of it is scored"


def _other_photo(layout: Layout, stored: Path, entries: list[dict[str, Any]]) -> str:
    entry = next(entry for entry in entries if entry["item"] == "item07" and entry["result"]["metadata"])
    entry["result"]["metadata"]["call"]["images"][0]["source_sha256"] = "0" * 64
    return "item07: a title_page photo that is not the dataset's"


def _another_order(layout: Layout, stored: Path, entries: list[dict[str, Any]]) -> str:
    entries.reverse()
    return "result 1 is not the execution the record names there"


def _a_result_missing(layout: Layout, stored: Path, entries: list[dict[str, Any]]) -> str:
    entries.pop()
    return "6 results for 7 recorded executions"


def _a_field_the_result_does_not_have(layout: Layout, stored: Path, entries: list[dict[str, Any]]) -> str:
    entries[0]["result"]["other"] = None
    return "result 1 does not read back as it was stored"


def _a_field_missing(layout: Layout, stored: Path, entries: list[dict[str, Any]]) -> str:
    del (entries[0]["result"]["metadata"] or entries[0]["result"]["abstract"])["outcome"]
    return "result 1 does not read back as it was stored"


CHANGES = (_other_photo, _another_order, _a_result_missing, _a_field_the_result_does_not_have, _a_field_missing)


@pytest.mark.parametrize("change", [*CHANGES, _aborted])
def test_a_run_that_is_not_its_record_or_the_datasets_is_refused(layout: Layout, tmp_path: Path, change: Any) -> None:
    stored = _stored(layout, tmp_path)
    entries = _entries(stored)
    message = change(layout, stored, entries)
    _store(stored, entries)
    with pytest.raises(RescoreError, match=message):
        rescore(tmp_path / "runs", layout.dataset, stored.name, DS_V2, EXTRACTION, emit=lambda line: None)
    assert [folder.name for folder in (tmp_path / "runs").iterdir()] == [stored.name]


def test_an_unknown_run_and_a_changed_dataset_are_refused(layout: Layout, tmp_path: Path) -> None:
    with pytest.raises(RescoreError, match=r"no run\.json"):
        rescore(tmp_path, layout.dataset, "s14-named-none", DS_V2, EXTRACTION)
    stored = _stored(layout, tmp_path)
    with pytest.raises(DatasetError, match="manifest"):
        rescore(tmp_path / "runs", tmp_path, stored.name, DS_V2, EXTRACTION)
    (stored / "raw" / "results.jsonl").unlink()  # as on a machine that only has the committed files
    with pytest.raises(RescoreError, match=r"raw/results\.jsonl"):
        rescore(tmp_path / "runs", layout.dataset, stored.name, DS_V2, EXTRACTION)


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"step": "../S-14"}, "is no step"),
        ({"items": ("item99",)}, "no item 'item99'"),
        ({"setups": ("metadata haiku low",)}, "no setup 'metadata haiku low'"),
        ({"items": ("item01", "item01")}, "an item named twice"),
        ({"runs": 0}, "a plan needs"),
        ({"setups": ()}, "a plan needs"),
    ],
)
def test_a_plan_that_names_nothing_real_is_refused(changes: dict[str, Any], message: str) -> None:
    arguments: dict[str, Any] = {"step": "S-14", "items": ITEMS, "setups": SETUPS, "runs": 1} | changes
    with pytest.raises(PlanError, match=message):
        named_plan(**arguments)


def test_an_abstract_setup_on_a_book_alone_is_no_plan(layout: Layout) -> None:
    kind = named_plan("S-14", ("item13",), ("abstract opus low",), 1)
    prepared: dict[str, PreparedItem] = asyncio.run(prepare(layout.dataset, ("item13",), SETTINGS.images, DS_V2))
    with pytest.raises(PlanError, match="prints an abstract"):
        kind.build(prepared)


@pytest.mark.parametrize(
    "arguments",
    [
        ["--seed", "1", "--items", "item01"],  # a named plan's arguments without --plan named
        ["--seed", "1", "--plan", "named", "--step", "S-14", "--items", "item01", "--setups", "metadata sonnet"],
        ["--seed", "1", "--plan", "named", "--items", "item01", "--setups", "metadata sonnet low"],
    ],
)
def test_the_command_refuses_a_plan_it_cannot_build(arguments: list[str], capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(arguments)
    assert stopped.value.code == 2 and "error:" in capsys.readouterr().err


def test_chain_is_what_these_tests_count_on() -> None:
    assert tuple(CHAIN) == ITEMS and AUTHOR != chain_drafts()["opus"]["item07"]["metadata"]["author"]
