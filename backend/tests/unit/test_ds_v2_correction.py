"""ds@v2.1 (S-14's AC-8; evals/ds_v2/correction.py) on synthetic decisions (R-10): written only when a later decision
changed a value, every reference read back through its own manifest, which names ds@v2's and what changed, ds@v2's files
byte-equal; nothing written when the owner decided the same again; each reason to refuse named by file or item."""

import hashlib
import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from ds_v2_synthetic import CHAIN, EXTRACTION, TIME, Layout, clean_trails, state_of, written

from evals.dataset import DatasetError, load_dataset
from evals.ds_v2.__main__ import main
from evals.ds_v2.decisions import DECISIONS_NAME, append_decision, append_decisions
from evals.ds_v2.sample import load_sample
from evals.ds_v2.write import Composed, compose, write
from evals.references import DS_V2, DS_V2_1

ITEMS = tuple(CHAIN)
AUTHOR, SPAN = "item01/author", "item01/abstract1.jpg/text/1"
OTHER_AUTHOR = "مصنوع آخر"  # synthetic


@pytest.fixture
def layout(tmp_path: Path) -> Layout:
    return written(tmp_path)


def _decide(layout: Layout, unit: str, choice: str, **fields: str) -> None:
    """The unit opened again and decided, as the owner's sitting does it."""
    path, sample = layout.local / DECISIONS_NAME, load_sample(layout.local).pages
    append_decisions(path, state_of(layout, sample).reopen([unit], TIME))
    append_decision(path, state_of(layout, sample).decide(unit, choice, fields, TIME))


def _confirm(layout: Layout, page: str) -> None:
    state = state_of(layout, load_sample(layout.local).pages)
    decision = state.decide(f"{page}/page", "confirmed", {"basis": state.basis(page) or ""}, TIME)
    append_decision(layout.local / DECISIONS_NAME, decision)


def _compose(layout: Layout) -> Composed:
    return compose(layout.local, layout.dataset, EXTRACTION, DS_V2_1)


def _files(layout: Layout) -> dict[str, bytes]:
    found = {p.relative_to(layout.dataset).as_posix(): p for p in layout.dataset.rglob("*") if p.is_file()}
    return {name: path.read_bytes() for name, path in found.items() if not name.startswith("local/")}


def _run(layout: Layout, *arguments: str) -> int:
    paths = {"--local": layout.local, "--repo": layout.repo, "--dataset": layout.dataset, "--projects": layout.projects}
    return main(["write", "--version", DS_V2_1, *arguments, *(str(part) for pair in paths.items() for part in pair)])


def test_the_same_decisions_again_need_no_new_dataset(layout: Layout, capsys: pytest.CaptureFixture[str]) -> None:
    for unit in (AUTHOR, SPAN):
        _decide(layout, unit, "opus")  # what `written` chose
    for page in load_sample(layout.local).pages:
        _confirm(layout, page)
    composed = _compose(layout)
    assert (composed.files, composed.problems) == ({}, ())
    assert composed.lines[-1] == "against ds@v2: units decided otherwise 0; items whose reference changes 0"
    clean_trails(layout)
    before = _files(layout)
    assert _run(layout) == 0 and _files(layout) == before
    assert "write: ds@v2.1 is not needed: no reference differs from ds@v2's; nothing written" in capsys.readouterr().out


def test_a_changed_value_makes_ds_v2_1_beside_an_untouched_ds_v2(
    layout: Layout, capsys: pytest.CaptureFixture[str]
) -> None:
    clean_trails(layout)
    before = _files(layout)
    _decide(layout, AUTHOR, "typed", value=OTHER_AUTHOR)
    _decide(layout, SPAN, "opus")
    assert _run(layout, "--dry-run") == 0 and _files(layout) == before
    assert _run(layout) == 0
    printed = capsys.readouterr().out
    assert "units decided otherwise 1 (item01/author); items whose reference changes 1 (item01)" in printed
    assert "4 references in eval/ds-v2.1/ and eval/ds-v2.1/manifest.json" in printed and OTHER_AUTHOR not in printed
    after = _files(layout)
    assert {name: after[name] for name in before} == before
    assert set(after) - set(before) == {"ds-v2.1/manifest.json"} | {f"ds-v2.1/{i}/expected.json" for i in ITEMS}
    manifest = json.loads(after["ds-v2.1/manifest.json"])
    assert (manifest["dataset"], manifest["corrects"]) == (
        DS_V2_1,
        {
            "dataset": DS_V2,
            "manifest_sha256": hashlib.sha256(before["manifest.json"]).hexdigest(),
            "units": [AUTHOR],
            "items": ["item01"],
        },
    )
    old, new = (load_dataset(layout.dataset, name, ITEMS) for name in (DS_V2, DS_V2_1))
    assert (old.references["item01"].fields["author"], new.references["item01"].fields["author"]) == (
        "احمد مصنوع",
        OTHER_AUTHOR,
    )
    for item in ITEMS[1:]:
        assert new.references[item].fields == old.references[item].fields
        assert new.references[item].pages == old.references[item].pages and new.references[item].dataset == DS_V2_1
    assert new.photos == old.photos and new.references["item05"].scores("language") is False
    assert _run(layout) == 1  # never an overwrite


def test_a_page_corrected_whole_is_named_as_its_unit(layout: Layout) -> None:
    state = state_of(layout, load_sample(layout.local).pages)
    page = next(page for page in state.pages if page not in (*state.sample, "item01/abstract1.jpg"))
    parts = {"header": "Corrected Header", "text": "corrected words", "keywords": "", "basis": state.basis(page) or ""}
    append_decision(layout.local / DECISIONS_NAME, state.decide(f"{page}/page", "corrected", parts, TIME))
    composed = _compose(layout)
    assert composed.problems == ()
    corrected = json.loads(composed.files["ds-v2.1/manifest.json"])["corrects"]
    assert (corrected["units"], corrected["items"]) == ([f"{page}/page"], [page.split("/")[0]])


def _an_earlier_line_changed(layout: Layout) -> str:
    path = layout.local / DECISIONS_NAME
    text = path.read_text(encoding="utf-8")
    path.write_text(text.replace(TIME, "2026-12-20T12:00:01Z", 1), encoding="utf-8")
    lines = json.loads((layout.dataset / "manifest.json").read_text(encoding="utf-8"))["decisions"]["lines"]
    return f"decisions.jsonl: its first {lines} lines are not those ds@v2 was written from"


def _a_reference_changed(layout: Layout) -> str:
    path = layout.dataset / "ds-v2" / "item07" / "expected.json"
    path.write_bytes(path.read_bytes() + b" ")
    return "ds-v2/item07/expected.json: not the file the manifest records"


def _another_rule_at_work(layout: Layout) -> str:
    """item05's reference as another composition would have written it, the manifest with it."""
    path, manifest = layout.dataset / "ds-v2" / "item05" / "expected.json", layout.dataset / "manifest.json"
    raw: dict[str, Any] = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(raw | {"title": "Sentinel Other Composition"}), encoding="utf-8")
    found = json.loads(manifest.read_text(encoding="utf-8"))
    found["references"]["ds-v2/item05/expected.json"] = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest.write_text(json.dumps(found), encoding="utf-8")
    return "item05: composes otherwise than ds@v2's reference with no unit decided otherwise"


def _no_ds_v2(layout: Layout) -> str:
    (layout.dataset / "manifest.json").unlink()
    return "manifest.json: the manifest is missing or unreadable"


def _already_there(layout: Layout) -> str:
    (layout.dataset / "ds-v2.1").mkdir()
    return "ds-v2.1: already there: a correction is ds@v2.1, never an overwrite"


def _still_open(layout: Layout) -> str:
    sample = load_sample(layout.local).pages
    append_decisions(layout.local / DECISIONS_NAME, state_of(layout, sample).reopen(["item05/college"], TIME))
    return "item05/college: not decided"


@pytest.mark.parametrize(
    "change",
    [_an_earlier_line_changed, _a_reference_changed, _another_rule_at_work, _no_ds_v2, _already_there, _still_open],
    ids=lambda change: change.__name__.strip("_"),
)
def test_a_correction_of_something_else_is_refused_and_writes_nothing(
    layout: Layout, change: Callable[[Layout], str]
) -> None:
    _decide(layout, AUTHOR, "typed", value=OTHER_AUTHOR)
    problem = change(layout)
    composed = _compose(layout)
    assert problem in composed.problems and composed.files == {}
    assert "Sentinel" not in " ".join((*composed.problems, *composed.lines))


@pytest.mark.parametrize("name", ["ds-v2.1/item05/expected.json", "item01/cover.jpg"])
def test_a_changed_file_of_ds_v2_1_is_refused_by_name(layout: Layout, name: str) -> None:
    _decide(layout, AUTHOR, "typed", value=OTHER_AUTHOR)
    write(_compose(layout), layout.dataset)
    (layout.dataset / name).write_bytes((layout.dataset / name).read_bytes() + b" ")
    with pytest.raises(DatasetError, match=name):
        load_dataset(layout.dataset, DS_V2_1, ("item13",))
