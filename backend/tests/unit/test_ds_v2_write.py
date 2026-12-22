"""`write` (S-12 AC-10; evals/ds_v2/write.py) on synthetic drafts and decisions (R-10): every reference composed by
S-11's own functions with its provenance, the manifest's SHA-256 of every file, the counts and the sample's bounds; each
reason to refuse, named by unit or file and never by value, with nothing written: an open or stale unit, an unread
sample page, an error both drafts share, a file that changed since the comparison, a ds@v2 already there, a value that
breaks field-contract@v2, a failed `check`; the dry run writes nothing. field-contract@v2's tatweel rule: the five text
fields composed without it whatever the owner chose, its units listed, a Hijri marker's kept."""

import hashlib
import json
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from ds_v2_synthetic import (
    CHAIN,
    EXTRACTION,
    TIME,
    Layout,
    build,
    chain_drafts,
    clean_trails,
    decide_all,
    state_of,
    written,
)

from evals.dataset import load_dataset
from evals.ds_v2.__main__ import main
from evals.ds_v2.decisions import DECISIONS_NAME, Decision, append_decision, read_decisions
from evals.ds_v2.sample import SAMPLE_NAME, bad_pages_at_most, load_sample, rate_at_most
from evals.ds_v2.write import Composed, compose, write
from evals.references import DS_V2
from evals.scoring import page_operand
from libtool.extraction.compose import compose_abstract, compose_metadata
from libtool.extraction.validators import validate_metadata, validate_page


def _decided(tmp: Path, **choices: tuple[str, dict[str, str]]) -> Layout:
    """CHAIN decided; `choices` by unit id, its "/" written "__"."""
    layout = build(tmp, CHAIN, chain_drafts())
    decide_all(layout, {unit.replace("__", "/"): choice for unit, choice in choices.items()})
    return layout


def _compose(layout: Layout) -> Composed:
    return compose(layout.local, layout.dataset, EXTRACTION)


def _read(layout: Layout, item: str) -> dict[str, Any]:
    found: dict[str, Any] = json.loads((layout.dataset / "ds-v2" / item / "expected.json").read_text(encoding="utf-8"))
    return found


def _tree(folder: Path) -> set[str]:
    return {path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file()}


def test_each_reference_is_composed_by_the_extractions_own_functions(tmp_path: Path) -> None:
    layout = written(tmp_path)
    opus = chain_drafts()["opus"]  # what `decide_all` chose wherever the drafts or ds@v1 differ
    for item in CHAIN:
        found, draft = _read(layout, item), opus[item]
        expected = compose_metadata(validate_metadata(draft["metadata"]), extraction=EXTRACTION)
        for name in ("title", "author", "year", "college", "department", "language"):
            assert found[name] == getattr(expected, name), (item, name)
        assert found["supervisors"] == list(expected.supervisors)
        assert [found[part] for part in ("title_main", "title_separator", "title_subtitle", "title_parallel")] == [
            draft["metadata"][part] for part in ("title_main", "title_separator", "title_subtitle", "title_parallel")
        ]
        pages = {n: validate_page({k: v for k, v in p.items() if k != "photo"}) for n, p in enumerate(draft["pages"])}
        abstract = compose_abstract(pages, expected.language, extraction=EXTRACTION)
        assert abstract is not None and (found["abstract"], found["keywords"]) == (abstract.abstract, abstract.keywords)
        assert [(p["photo"], p["header"], p["text"], p["keywords"]) for p in found["abstract_pages"]] == [
            (p["photo"], p["header"], p["text"], p["keywords"]) for p in draft["pages"]
        ]
    assert [(p["index"], p["lang"]) for p in _read(layout, "item01")["abstract_pages"]] == [
        (0, "arabic"),
        (1, "english"),
    ]


def test_the_provenance_and_the_manifest_say_where_every_value_came_from(tmp_path: Path) -> None:
    layout = written(tmp_path)
    provenance = _read(layout, "item01")["provenance"]
    assert provenance["author"] == {"choice": "opus", "time": TIME}
    assert provenance["abstract1.jpg/header"] == "agreed" and "abstract1.jpg/text/1" in provenance
    manifest = json.loads((layout.dataset / "manifest.json").read_text(encoding="utf-8"))
    assert (manifest["dataset"], manifest["field_contract"]) == ("ds@v2", "field-contract@v2")
    assert _read(layout, "item01")["field_contract"] == "field-contract@v2"
    for name, sha256 in (manifest["photos"] | manifest["references"]).items():
        assert hashlib.sha256((layout.dataset / name).read_bytes()).hexdigest() == sha256
    assert set(manifest["photos"]) == {f"{item}/{name}" for item, names in CHAIN.items() for name in names}
    assert manifest["made_from"]["drafts"]["fable"]["models"] == ["Claude Fable 5.2"]
    decisions = manifest["decisions"]
    state = state_of(layout, load_sample(layout.local).pages)
    assert decisions["current"] == decisions["lines"] == len(state.current) and state.open_units() == []
    assert decisions["by_choice"]["confirmed"] == 3 and decisions["by_choice"]["opus"] == decisions["current"] - 3
    sample = manifest["sample"]
    texts = [
        page_operand(page["header"], page["text"], page["keywords"])
        for name in sample["pages"]
        for page in _read(layout, name.split("/")[0])["abstract_pages"]
        if page["photo"] == name.split("/")[1]
    ]
    assert (sample["read_in_full"], sample["shared_errors"], sample["characters"]) == (3, 0, sum(map(len, texts)))
    assert sample["at_most_at_95"]["of_pages"] == 6


def test_what_a_clean_sample_bounds_at_95_percent() -> None:
    assert bad_pages_at_most(18, 3) == 10  # C(8, 3) / C(18, 3) is 6.9%; with 11 bad pages 4.3%
    assert bad_pages_at_most(3, 3) == 0
    assert rate_at_most(4_521) == pytest.approx(3 / 4_521, rel=0.01)  # the rule of three
    assert (1 - rate_at_most(641)) ** 641 == pytest.approx(0.05) and rate_at_most(0) == 1.0


def _append(layout: Layout, unit: str, choice: str, value: Any, *, comparison: str | None = None) -> None:
    sha256 = state_of(layout, ()).sha256 if comparison is None else comparison
    append_decision(layout.local / DECISIONS_NAME, Decision(unit, choice, value, TIME, sha256))


def _drop_a_decision(layout: Layout) -> str:
    path = layout.local / DECISIONS_NAME
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    path.write_text("".join(line for line in lines if '"unit": "item01/author"' not in line), encoding="utf-8")
    return "item01/author: not decided"


def _another_comparison(layout: Layout) -> str:
    _append(layout, "item05/college", "typed", "Sentinel Other College", comparison="0" * 64)
    return "item05/college: its last decision is on another comparison"


def _unknown_unit(layout: Layout) -> str:
    _append(layout, "item99/title", "typed", "Sentinel")
    return "item99/title: decided, but no unit of this comparison"


def _unreadable_line(layout: Layout) -> str:
    with (layout.local / DECISIONS_NAME).open("a", encoding="utf-8") as handle:
        handle.write("{\n")
    return "decisions.jsonl: 1 lines cannot be read"


def _unread_sample_page(layout: Layout) -> str:
    page = load_sample(layout.local).pages[0]
    _append(layout, f"{page}/page", "confirmed", {"basis": "0" * 64})
    return f"{page}/page: not read in full"


def _shared_error(layout: Layout) -> str:
    state = state_of(layout, load_sample(layout.local).pages)
    page = state.sample[0]
    parts = {"header": "Sentinel Header", "text": "Sentinel corrected", "keywords": ""}
    decision = state.decide(f"{page}/page", "corrected", parts | {"basis": state.basis(page) or ""}, TIME)
    append_decision(layout.local / DECISIONS_NAME, decision)
    return f"{page}/page: corrected on a sample page, an error both drafts share: the owner's choice"


def _page_changed_after_its_correction(layout: Layout) -> str:
    sample = load_sample(layout.local).pages
    state = state_of(layout, sample)
    page = next(page for page in state.pages if page not in sample)
    _append(layout, f"{page}/page", "corrected", {"basis": "0" * 64, "header": None, "text": "x", "keywords": None})
    return f"{page}/page: corrected before one of the page's units changed: read it again"


def _changed(name: str, message: str) -> Callable[[Layout], str]:
    def change(layout: Layout) -> str:
        path = (layout.local if name.startswith("opus") else layout.dataset) / name
        path.write_bytes(path.read_bytes() + b" ")
        return message

    return change


def _agreed_header_changed_on_a_sample_page(layout: Layout) -> str:
    state = state_of(layout, load_sample(layout.local).pages)
    header = next(f"{page}/header" for page in state.sample if state.units[f"{page}/header"]["agree"])
    _append(layout, header, "typed", "Another Header")
    return f"{header}: corrected on a sample page, an error both drafts share: the owner's choice"


def _a_sample_of_other_drafts(layout: Layout) -> str:
    path = layout.local / SAMPLE_NAME
    raw = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(raw | {"drafts": {"fable": "0" * 64, "opus": "0" * 64}}), encoding="utf-8")
    return "sample.json: drawn for other drafts"


def _missing_photo(layout: Layout) -> str:
    (layout.dataset / "item07" / "cover.jpg").unlink()
    return "item07/cover.jpg: missing"


def _already_there(layout: Layout) -> str:
    (layout.dataset / "ds-v2").mkdir()
    return "ds-v2: already there: a correction is ds@v2.1, never an overwrite"


COMPARED = "not the file the drafts were compared on"
REFUSALS: list[Callable[[Layout], str]] = [
    _drop_a_decision,
    _another_comparison,
    _unknown_unit,
    _unreadable_line,
    _unread_sample_page,
    _shared_error,
    _agreed_header_changed_on_a_sample_page,
    _a_sample_of_other_drafts,
    _page_changed_after_its_correction,
    _changed("opus/drafts/item05.json", "opus/drafts: not the drafts compared: run compare again"),
    _changed("item05/abstract1.jpg", f"item05/abstract1.jpg: {COMPARED}"),
    _changed("item13/expected.json", f"item13/expected.json: {COMPARED}"),
    _missing_photo,
    _already_there,
]


@pytest.mark.parametrize("change", REFUSALS, ids=lambda change: change.__name__.strip("_"))
def test_it_refuses_naming_the_unit_or_the_file_and_writes_nothing(
    tmp_path: Path, change: Callable[[Layout], str]
) -> None:
    layout = _decided(tmp_path)
    problem = change(layout)
    composed = _compose(layout)
    assert problem in composed.problems and composed.files == {}
    if change in (_unread_sample_page, _shared_error, _agreed_header_changed_on_a_sample_page):
        assert not any("bounds at 95%" in line for line in composed.lines)  # no claim from a sample that is not clean
    assert "Sentinel" not in " ".join((*composed.problems, *composed.lines))


@pytest.mark.parametrize(
    ("unit", "value", "problem"),
    [
        ("item05/author", "Dr. Sentinel Author", "item05/author: label_leak"),
        ("item05/college", "Sentinel College كلية اصطناعية", "item05/college: two languages in one value"),
        ("item05/language", "arabic", "item05/language: not the language §2 derives"),
        ("item05/language", "arabic", "item05/abstract: no page in the template's language"),
        ("item05/year", "Spring 2024", "item05/year: §2 composes another value"),
        ("item05/supervisors", ["Sentinel Advis\u0640er"], None),  # composed without its tatweel (field-contract@v2)
        ("item05/author", "Sentinel \u0640 Author \u0640", None),  # one alone goes with a space beside it
        ("item01/author", "ه\u0640 مصنوع", None),  # an initial written as a marker is: only a title keeps it
        ("item01/year", "1446ه / 2024م", None),  # another year than the drafts read, no marker's tatweel dropped
        ("item01/year", "1445ه\u0640\u0640 / 2024م", None),  # more tatweel than they read: the owner's reading
        ("item05/author", "Sentinel  Au\u064ethor", None),  # tashkeel and a second space: stored as the rule writes it
    ],
)
def test_a_value_that_breaks_the_field_contract_is_refused(
    tmp_path: Path, unit: str, value: Any, problem: str | None
) -> None:
    layout = _decided(tmp_path)
    _append(layout, unit, "typed", value)
    problems = _compose(layout).problems
    assert problem in problems if problem else problems == ()


TATWEEL_READ: dict[str, Any] = {  # both drafts': a stretched word in the title and in a name, a marker in the subtitle
    "title_main": "Sentinel Ma\u0640in Title",
    "title_subtitle": "(1445ه\u0640)",
    "supervisors": ["Sentinel Advis\u0640er"],
}


def _with_tatweel(tmp: Path, choices: dict[str, tuple[str, dict[str, str]]]) -> Layout:
    drafts = chain_drafts()
    for session in drafts:
        drafts[session]["item05"]["metadata"] |= TATWEEL_READ
    layout = build(tmp, CHAIN, drafts)
    decide_all(layout, choices)
    return layout


@pytest.mark.parametrize("choice", ["opus", "ds-v1"])  # with the tatweel both drafts read, and without it
def test_the_five_text_fields_are_written_without_tatweel_whichever_value_was_chosen(
    tmp_path: Path, choice: str
) -> None:
    """field-contract@v2 (the owner, 2026-12-22, [DOC r50]): the reference is what the tool composes from the print."""
    layout = _with_tatweel(tmp_path, {"item05/supervisors": (choice, {})})
    composed = _compose(layout)
    assert composed.problems == ()
    assert "tatweel left out by field-contract@v2: 2 (item05/title, item05/supervisors)" in composed.lines
    write(composed, layout.dataset)
    found = _read(layout, "item05")
    assert found["supervisors"] == ["Sentinel Adviser"]
    assert found["title"] == "Sentinel Main Title (1445ه\u0640)"  # the marker's stays
    assert found["title_main"] == TATWEEL_READ["title_main"]  # a part is as printed, like the tool's
    assert found["provenance"]["supervisors"] == {"choice": choice, "time": TIME}
    manifest = json.loads((layout.dataset / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["tatweel_left_out"] == ["item05/title", "item05/supervisors"]


def test_a_unit_is_listed_only_where_a_source_read_a_tatweel_that_goes(tmp_path: Path) -> None:
    layout = _decided(tmp_path)
    assert "tatweel left out by field-contract@v2: 0" in _compose(layout).lines  # item01's marker keeps its own
    _append(layout, "item05/college", "typed", "Sentinel Colle\u0640ge")  # the owner's value alone holds one
    assert "tatweel left out by field-contract@v2: 1 (item05/college)" in _compose(layout).lines


@pytest.mark.parametrize(
    ("unit", "typed", "problems"),
    [
        ("item01/year", {"value": "1445ه / 2024م"}, ("item01/year: {}",)),
        ("item05/title", {"title_main": "Sentinel Main Title", "title_subtitle": "(1445ه)"}, ("item05/title: {}",)),
        ("item05/title", {"title_main": "Sentinel Main Title", "title_subtitle": "(1445ه\u0640)"}, ()),
    ],
)
def test_a_hijri_markers_tatweel_both_drafts_read_is_not_dropped_by_a_decision(
    tmp_path: Path, unit: str, typed: dict[str, str], problems: tuple[str, ...]
) -> None:
    layout = _with_tatweel(tmp_path, {unit: ("typed", typed)})
    said = "without a Hijri marker's tatweel both drafts read, which §2 keeps"
    assert _compose(layout).problems == tuple(problem.format(said) for problem in problems)


def test_an_item_whose_metadata_reads_nothing_at_all_is_refused(tmp_path: Path) -> None:
    drafts = chain_drafts()
    nothing = dict.fromkeys(("title_main", "title_subtitle", "author", "date_printed"))
    for session in drafts:
        drafts[session]["item13"]["metadata"] |= nothing
    layout = build(tmp_path, CHAIN, drafts)
    decide_all(layout)
    assert "item13/metadata: all_null_metadata" in _compose(layout).problems


def test_a_page_with_a_header_alone_and_one_no_script_decides_are_read_as_such(tmp_path: Path) -> None:
    drafts = chain_drafts()
    for session in drafts:
        drafts[session]["item05"]["pages"][1] |= {"page_status": "no_text", "header": "Page Two", "text": None}
        drafts[session]["item07"]["pages"][0] |= {"header": None, "text": "12 34"}
    layout = build(tmp_path, CHAIN, drafts)
    decide_all(layout)
    composed = _compose(layout)
    assert composed.problems == ()
    write(composed, layout.dataset)
    assert [page["lang"] for page in _read(layout, "item05")["abstract_pages"]] == ["english", "english"]
    assert [page["lang"] for page in _read(layout, "item07")["abstract_pages"]] == [None, "english"]
    uploads = load_dataset(layout.dataset, DS_V2, ("item07",)).photos["item07"].abstract_pages
    assert [path.name for path in uploads] == ["abstract1.jpg", "abstractEN.jpg"]  # a librarian cannot tell it apart


def test_a_bulk_acceptance_and_a_changed_agreed_value_are_told_apart_in_the_records(tmp_path: Path) -> None:
    layout = _decided(tmp_path)
    accepted = state_of(layout, ()).decide("item05/year", "drafts", {}, TIME)
    append_decision(layout.local / DECISIONS_NAME, replace(accepted, bulk="year-marker"))
    _append(layout, "item05/author", "typed", "Another Author")  # every source agreed on it
    composed = _compose(layout)
    assert composed.problems == () and list(composed.files)[-1] == "manifest.json"
    write(composed, layout.dataset)
    provenance = _read(layout, "item05")["provenance"]
    assert provenance["year"] == {"choice": "drafts", "time": TIME, "bulk": "year-marker"}
    decisions = json.loads((layout.dataset / "manifest.json").read_text(encoding="utf-8"))["decisions"]
    assert (decisions["in_bulk"], decisions["corrected_outside_the_sample"]) == ({"year-marker": 1}, 1)


def test_write_overwrites_no_file_and_a_failure_leaves_no_manifest(tmp_path: Path) -> None:
    layout = _decided(tmp_path)
    composed = _compose(layout)
    there = layout.dataset / "ds-v2" / "item13" / "expected.json"
    there.parent.mkdir(parents=True)
    there.write_text("the owner's", encoding="utf-8")
    with pytest.raises(FileExistsError):
        write(composed, layout.dataset)
    assert there.read_text(encoding="utf-8") == "the owner's" and not (layout.dataset / "manifest.json").exists()


def test_a_page_corrected_outside_the_sample_is_stored_as_corrected_and_counted_apart(tmp_path: Path) -> None:
    layout = _decided(tmp_path)
    state = state_of(layout, load_sample(layout.local).pages)
    arabic = "item01/abstract1.jpg"  # its template's own page: the English words below would leave it none
    page = next(page for page in state.pages if page not in (*state.sample, arabic))
    parts = {"header": "Corrected header", "text": "corrected words", "keywords": "", "basis": state.basis(page) or ""}
    append_decision(layout.local / DECISIONS_NAME, state.decide(f"{page}/page", "corrected", parts, TIME))
    composed = _compose(layout)
    assert composed.problems == ()
    write(composed, layout.dataset)
    item, photo = page.split("/")
    (found,) = [entry for entry in _read(layout, item)["abstract_pages"] if entry["photo"] == photo]
    assert (found["header"], found["text"], found["keywords"]) == ("Corrected header", "corrected words", None)
    manifest = json.loads((layout.dataset / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["decisions"]["corrected_outside_the_sample"] == 1 and manifest["sample"]["shared_errors"] == 0


def test_a_typed_value_holding_a_line_separator_reads_back_as_one_decision(tmp_path: Path) -> None:
    """JSON leaves U+2028 and U+0085 as they are, and str.splitlines would cut the decision in two there."""
    path = tmp_path / DECISIONS_NAME
    path.touch()
    assert read_decisions(path) == ([], 0)
    typed = Decision("item05/author", "typed", "Sentinel\u2028Author\u0085", TIME, "0" * 64)
    append_decision(path, typed)
    append_decision(path, typed)
    assert read_decisions(path) == ([typed, typed], 0)


def _run(layout: Layout, *arguments: str) -> int:
    paths = {"--local": layout.local, "--repo": layout.repo, "--dataset": layout.dataset, "--projects": layout.projects}
    return main(["write", *arguments, *(str(part) for pair in paths.items() for part in pair)])


def test_the_command_prints_counts_only_and_a_dry_run_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    layout = _decided(tmp_path)
    clean_trails(layout)
    before = _tree(layout.dataset) | {"local/ds-v2/i59.json"}  # `check` records I-59's verdict on its first pass
    assert _run(layout, "--dry-run") == 0
    assert _tree(layout.dataset) == before
    assert _run(layout) == 0
    assert _tree(layout.dataset) - before == {"manifest.json"} | {f"ds-v2/{item}/expected.json" for item in CHAIN}
    assert _run(layout) == 1  # never an overwrite
    printed = capsys.readouterr().out
    assert "read back through it" in printed and "manifest.json: already there" in printed
    assert "Sentinel" not in printed and "اصطناعي" not in printed


def test_a_failed_check_and_a_missing_comparison_refuse_the_write(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    layout = _decided(tmp_path)  # no guard log: `check` cannot pass
    before = _tree(layout.dataset)
    assert _run(layout) == 1
    assert "write: refused: `check` must pass first" in capsys.readouterr().out and _tree(layout.dataset) == before
    clean_trails(layout)
    (layout.local / "comparison.json").unlink()
    assert _run(layout) == 1 and "write: refused: run compare and sample first" in capsys.readouterr().out
