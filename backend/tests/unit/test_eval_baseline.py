"""V2's stored outputs on ds@v2's ruler (evals/baseline.py; S-12's AC-13), on synthetic outputs and references only
(R-10), shaped as the dev set is: the split in V2's page order, an item whose parts do not match its photos refused by
name, the subsets the outputs themselves decide (12 items, 17 pages, 8 Arabic), and B_abs, B_abs_ar and B_meta with
their denominators, each value scored as V2 stored it; the step a run names (S-14)."""

import json
from pathlib import Path
from typing import Any

import pytest
from ds_v2_synthetic import EXTRACTION, Layout, build, decide_all, draft, page

from evals.abstract_metric import normalize_for_scoring
from evals.baseline import SplitError, baseline, main, score_v2, split_pages
from evals.dataset import load_dataset
from evals.ds_v2 import SESSIONS
from evals.ds_v2.write import compose, write
from evals.references import DS_V2, Reference
from evals.runner import ALL_ITEMS
from evals.scoring import page_operand, pooled_accuracy

ARABIC, ENGLISH = "كلمات اصطناعية قليلة كتبت للاختبار", "made up words written for the test"
# The dev set's shape (§3.1): both languages on 01, 06, 08 and 09, one Arabic page on 02, 03, 04 and 10, two English
# pages on 05 and 12, one on 07 and 11, none on the books; the template is English on 06 and 08.
BOTH, ONE_ARABIC = ("item01", "item06", "item08", "item09"), ("item02", "item03", "item04", "item10")
TWO_ENGLISH, BOOKS = ("item05", "item12"), ("item13", "item14", "item15")
ARABIC_TEMPLATE = ("item01", "item09", *ONE_ARABIC)
SHARE = EXTRACTION.language_deciding_share


def _pages(item: str) -> list[dict[str, Any]]:
    if item in BOTH:
        return [page("abstract1.jpg", text=ARABIC, header=None), page("abstractEN.jpg", text=ENGLISH, header=None)]
    if item in TWO_ENGLISH:
        return [page("abstract1.jpg", text=ENGLISH), page("abstract2.jpg", text=f"{ENGLISH} again", keywords="one")]
    one = page("abstract1.jpg", text=ARABIC if item in ONE_ARABIC else ENGLISH, header=None)
    return [] if item in BOOKS else [one]


def _draft(session: str, item: str) -> dict[str, Any]:
    title = {"title_main": "عنوان اصطناعي", "title_subtitle": None} if item in ARABIC_TEMPLATE else {}
    return draft(session, item, [], **title) | {"pages": _pages(item)}


@pytest.fixture(scope="module")
def layout(tmp_path_factory: pytest.TempPathFactory) -> Layout:
    photos = {item: ["inner.jpg", "cover.jpg", *(p["photo"] for p in _pages(item))] for item in ALL_ITEMS}
    drafts = {session: {item: _draft(session, item) for item in ALL_ITEMS} for session in SESSIONS}
    found = build(tmp_path_factory.mktemp("baseline"), photos, drafts)
    decide_all(found)
    composed = compose(found.local, found.dataset, EXTRACTION)
    assert composed.problems == ()
    write(composed, found.dataset)
    return found


@pytest.fixture(scope="module")
def references(layout: Layout) -> dict[str, Reference]:
    return dict(load_dataset(layout.dataset, DS_V2, ALL_ITEMS).references)


def _outputs(references: dict[str, Reference]) -> dict[str, Any]:
    """V2's file per item: its reference's own values and whole pages, but for what the July run left empty (07, and the
    metadata of 03 and 12) and three planted misses: a rank kept before a name, a wrong letter on an Arabic page, and
    two letters missing on an English one."""
    outputs: dict[str, Any] = {}
    for item, reference in references.items():
        parts = [page_operand(p.header, p.text, p.keywords) for p in reference.pages]
        fields = {name: value for name, value in reference.fields.items() if name != "supervisors"}
        result = fields | {"supervisor": reference.fields["supervisors"], "abstract": "\n\n".join(parts) or None}
        if item in ("item03", "item12"):
            result |= dict.fromkeys(("title", "author", "supervisor", "year", "college", "department", "language"))
        outputs[item] = {"result": result, "model_name": "synthetic", "saved_at": "2026-07-20T00:00:00"}
    outputs["item12"]["result"]["language"] = "english"  # a language alone, which V2 guessed, is no metadata
    outputs["item07"]["result"] = None
    outputs["item11"]["result"]["supervisor"] = "Dr. Sentinel Adviser"
    outputs["item01"]["result"]["abstract"] = outputs["item01"]["result"]["abstract"].replace("قليلة", "قليلت")
    outputs["item06"]["result"]["abstract"] = outputs["item06"]["result"]["abstract"].removesuffix("st")
    return outputs


def test_an_output_splits_into_its_pages_in_v2s_order_or_is_refused() -> None:
    assert split_pages("one\ntwo\n\nthree", ["abstract1.jpg", "abstractEN.jpg"]) == ["one\ntwo", "three"]
    with pytest.raises(SplitError, match="3 parts for 2 abstract photos"):
        split_pages("one\n\ntwo\n\nthree", ["abstract1.jpg", "abstract2.jpg"])


def test_the_subsets_and_the_three_numbers_with_their_denominators(references: dict[str, Reference]) -> None:
    found = score_v2(_outputs(references), references, deciding_share=SHARE)
    assert (len(found.pages), len(found.abstract("arabic")), len({f.item for f in found.fields})) == (17, 8, 12)
    assert {f.item for f in found.fields} == set(ALL_ITEMS) - {"item03", "item07", "item12"}
    assert [(p.photo, p.lang) for p in found.pages if p.item == "item06"] == [
        ("abstract1.jpg", "arabic"),
        ("abstractEN.jpg", "english"),
    ]
    wrong = {(p.item, p.photo): p.score.edits for p in found.pages if p.score.edits}
    assert wrong == {("item01", "abstract1.jpg"): 1, ("item06", "abstractEN.jpg"): 2}
    arabic_characters = 8 * len(normalize_for_scoring(ARABIC))
    assert pooled_accuracy(found.abstract("arabic")) == pytest.approx(1 - 1 / arabic_characters)
    assert pooled_accuracy(found.abstract()) == pytest.approx(1 - 3 / sum(p.reference_chars for p in found.abstract()))
    pooled = found.metadata()
    assert (len(pooled), sum(f.lenient for f in pooled), len(found.metadata("language"))) == (72, 71, 12)
    assert [f.field for f in pooled if not f.lenient] == ["supervisors"]  # the rank as stored: no rule repairs it
    assert found.left_out == (
        "item03: V2's metadata is all null",
        "item07: no V2 output, neither metadata nor 1 abstract page(s)",
        "item12: V2's metadata is all null",
    )


def test_an_item_whose_parts_do_not_match_its_photos_is_left_out_by_name(references: dict[str, Reference]) -> None:
    outputs = _outputs(references)
    outputs["item05"]["result"]["abstract"] = outputs["item05"]["result"]["abstract"].replace("\n\n", "\n")
    found = score_v2(outputs, references, deciding_share=SHARE)
    assert len(found.pages) == 15 and all(p.item != "item05" for p in found.pages)
    assert "item05: refused, 1 parts for 2 abstract photos" in found.left_out
    assert "item05" in {f.item for f in found.fields}  # its metadata still counts


def test_the_run_is_a_new_folder_of_numbers_and_changes_no_output(
    layout: Layout, references: dict[str, Reference], tmp_path: Path
) -> None:
    for item, output in _outputs(references).items():
        (layout.dataset / item / "actual").mkdir(exist_ok=True)
        (layout.dataset / item / "actual" / "ocr.json").write_text(json.dumps(output), encoding="utf-8")
    before = {item: (layout.dataset / item / "actual" / "ocr.json").read_bytes() for item in ALL_ITEMS}
    lines: list[str] = []
    folder = baseline(layout.dataset, tmp_path, EXTRACTION, step="S-14", emit=lines.append)
    assert folder.name.startswith("s14-v2-baseline-") and lines[0] == f"# S-14 V2 baseline: {folder.name}"
    files = {path.name: path.read_text(encoding="utf-8") for path in folder.iterdir()}
    assert set(files) == {"run.json", "scores.json", "report.md"}
    run = json.loads(files["run.json"])
    assert (run["step"], run["dataset"], run["metrics"]["abstract_acc"]) == ("S-14", "ds@v2", "abstract_acc@v3")
    assert "edit_burden" not in run["metrics"] and len(run["left_out"]) == 3
    text = "\n".join(lines)
    assert "pooled over 17 pages" in text and "pooled over 8 Arabic pages" in text
    assert "B_meta: 71/72 (99%) lenient over 12 items" in text and "| language (apart) | 12/12 (100%)" in text
    for shown in (*files.values(), text):
        assert "Sentinel" not in shown and "اصطناعي" not in shown and "made up" not in shown
    assert before == {item: (layout.dataset / item / "actual" / "ocr.json").read_bytes() for item in ALL_ITEMS}


def test_the_command_refuses_a_step_that_is_none(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as stopped:
        main(["--step", "../S-14"])  # it becomes a folder's name
    assert stopped.value.code == 2 and "error: --step is a step such as S-14" in capsys.readouterr().err
