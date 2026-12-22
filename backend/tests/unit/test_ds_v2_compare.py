"""`compare` (S-12 AC-6; the ds@v2 method's point 2 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r41]; Q4 (a) of [DOC r42]):
the agreement rule (equal after NFC, tashkeel and whitespace; a hamza, alef, ى or ي, ة or ه, digit-script, punctuation,
tatweel, case or inner-space difference differs), nulls, lists, ds@v1 after the reference side on its seven units
only, the forced units, a draft's second form, word spans and the composed fields. Every draft and reference here is
synthetic, in a temporary folder (R-10)."""

import json
from pathlib import Path
from typing import Any

import pytest
from ds_v2_synthetic import Layout, build, draft, edited, page, reference

from evals.ds_v2.compare import COMPARISON_NAME, agreement_form, load_comparison, summary, write_comparison
from evals.ds_v2.compare import build as compare
from libtool.settings import load_settings

EXTRACTION = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction
TWO = {"item01": ["inner.jpg", "cover.jpg", "abstract1.jpg"], "item02": ["inner.jpg", "cover.jpg"]}


def _units(layout: Layout) -> dict[str, dict[str, Any]]:
    return {unit["id"]: unit for unit in compare(layout.local, layout.dataset, EXTRACTION)["units"]}


def _with(tmp: Path, fable: dict[str, Any] | None = None, opus: dict[str, Any] | None = None, **ref: Any) -> Layout:
    """item01's drafts with these metadata changes per session, and its ds@v1 reference with `ref`'s."""
    drafts = {
        "fable": {"item01": draft("fable", "item01", TWO["item01"], **(fable or {}))},
        "opus": {"item01": draft("opus", "item01", TWO["item01"], **(opus or {}))},
    }
    return build(tmp, TWO, drafts, {"item01": reference(**ref)})


@pytest.mark.parametrize(
    ("one", "other"),
    [
        ("أحمد", "أحمد"),  # the hamza on the alef composed or decomposed: NFC
        ("محمد", "مُحَمَّد"),  # tashkeel, shadda included
        ("كتاب", "كتابٰ"),  # the superscript alef
        ("alpha  beta\n gamma", "alpha beta gamma"),  # each whitespace run one space
        ("  alpha beta ", "alpha beta"),  # the ends trimmed
    ],
)
def test_the_rule_folds_only_nfc_tashkeel_and_whitespace(one: str, other: str) -> None:
    assert agreement_form(one) == agreement_form(other)


@pytest.mark.parametrize(
    ("one", "other"),
    [
        ("أحمد", "احمد"),  # a hamza form
        ("إسلام", "أسلام"),  # an alef form
        ("على", "علي"),  # ى or ي
        ("مدرسة", "مدرسه"),  # ة or ه
        ("٢٠٢٤", "2024"),  # a digit script
        ("alpha, beta", "alpha، beta"),  # punctuation
        ("Alpha", "alpha"),  # letter case
        ("عبدالرحمن", "عبد الرحمن"),  # a space inside a name
        ("1445هـ", "1445ه"),  # tatweel
    ],
)
def test_every_other_difference_differs(one: str, other: str) -> None:
    assert agreement_form(one) != agreement_form(other)


def test_a_title_separator_keeps_its_ends_and_nothing_is_null() -> None:
    assert agreement_form(" : ", keep_ends=True) == " : "
    assert agreement_form(" : ", keep_ends=True) != agreement_form(": ", keep_ends=True)
    assert agreement_form(None) is None and agreement_form("َ ") is None


def test_drafts_that_agree_with_ds_v1_leave_nothing_to_decide(tmp_path: Path) -> None:
    units = _units(build(tmp_path, TWO))
    open_units = [unit_id for unit_id, unit in units.items() if unit["reasons"]]
    assert open_units == []
    title = units["item01/title"]
    assert title["agree"] and title["value"]["title_main"] == "Sentinel Main Title"


def test_tashkeel_and_whitespace_runs_agree_while_tatweel_differs(tmp_path: Path) -> None:
    layout = _with(
        tmp_path,
        fable={"author": "Sentinel Author", "date_printed": "2024م", "college_forms": ["Sentinel  College"]},
        opus={"author": "Sentinel Authorَ", "date_printed": "2024مـ", "college_forms": ["Sentinel College"]},
        year="2024م",
    )
    units = _units(layout)
    assert units["item01/author"]["reasons"] == []
    assert units["item01/college"]["reasons"] == []  # a whitespace run is one space
    assert "drafts" in units["item01/year"]["reasons"]


def test_a_tatweel_is_shown_and_differs_as_it_was_read_in_every_metadata_field(tmp_path: Path) -> None:
    """The comparison is of what the sources read (decision 2 (b) of [DOC r48]); field-contract@v2's rule, which drops
    the tatweel from the reference, is `write`'s, so the stored comparison stays the one its decisions rest on."""
    read: dict[str, Any] = {
        "title_main": "Sentinel Ma\u0640in Title",
        "author": "Sentinel Aut\u0640hor",
        "supervisors": ["Sentinel Advis\u0640er"],
        "college_forms": ["Sentinel Colle\u0640ge"],
        "department_forms": ["Sentinel Depart\u0640ment"],
    }
    units = _units(_with(tmp_path, fable=read, opus=read))
    alone = _units(_with(tmp_path / "b", fable=read))
    for field in ("title", "author", "supervisors", "college", "department"):
        unit = units[f"item01/{field}"]
        assert unit["reasons"] == ["ds-v1"], field  # both drafts read it, ds@v1 does not
        assert "\u0640" in json.dumps(unit["shown"]["fable"]["value"], ensure_ascii=False), field
        assert alone[f"item01/{field}"]["reasons"] == ["drafts", "ds-v1"], field
    assert "\u0640" in units["item01/title"]["shown"]["opus"]["composed"]


def test_null_equals_null_and_a_null_against_a_value_differs(tmp_path: Path) -> None:
    layout = _with(tmp_path, fable={"author": None}, opus={"author": None}, author=None)
    assert _units(layout)["item01/author"]["reasons"] == []
    layout = _with(tmp_path / "b", fable={"author": None})
    assert _units(layout)["item01/author"]["reasons"] == ["drafts", "ds-v1"]


def test_lists_go_entry_by_entry(tmp_path: Path) -> None:
    two = ["Sentinel Adviser", "Sentinel Second"]
    layout = _with(tmp_path, fable={"supervisors": two}, opus={"supervisors": two[::-1]})
    assert "drafts" in _units(layout)["item01/supervisors"]["reasons"]
    layout = _with(tmp_path / "b", fable={"supervisors": two}, opus={"supervisors": two}, supervisor=" ".join(two))
    unit = _units(layout)["item01/supervisors"]
    assert unit["reasons"] == ["ds-v1"]  # ds@v1's one text of two names is one entry
    assert [o["value"] for o in unit["options"] if o["id"] == "ds-v1"] == [["Sentinel Adviser Sentinel Second"]]


def test_ds_v1_is_a_source_for_its_seven_units_only(tmp_path: Path) -> None:
    layout = _with(tmp_path, author="Sentinel Other Author", abstract="nothing like any page")
    units = _units(layout)
    assert units["item01/author"]["reasons"] == ["ds-v1"]
    assert units["item01/author"]["value"] is None and not units["item01/author"]["agree"]
    pages = [unit for unit in units.values() if unit["kind"] != "metadata"]
    assert pages and all(o["source"] != "ds-v1" for unit in pages for o in unit["options"])
    assert all(unit["reasons"] == [] for unit in pages)
    assert "ds-v1" not in {o["id"] for o in units["item01/title"]["options"]}  # ds@v1's title has no parts


def test_ds_v1_after_the_reference_side(tmp_path: Path) -> None:
    layout = _with(tmp_path, author="Dr. Sentinel Author", supervisor="Prof. Sentinel Adviser", year=2024)
    units = _units(layout)
    assert all(units[f"item01/{field}"]["reasons"] == [] for field in ("author", "supervisors", "year"))


@pytest.mark.parametrize(("item", "field"), [("item07", "college"), ("item07", "department"), ("item13", "title")])
def test_forced_units_go_to_the_owner_whatever_the_sources_say(tmp_path: Path, item: str, field: str) -> None:
    layout = build(tmp_path, {item: ["inner.jpg", "cover.jpg"], "item14": ["inner.jpg", "cover.jpg"]})
    units = _units(layout)
    assert units[f"{item}/{field}"]["reasons"] == ["forced"] and units[f"{item}/{field}"]["agree"]
    assert units["item14/year"]["reasons"] == ["forced"]
    assert units[f"{item}/author"]["reasons"] == []


def test_a_draft_that_prints_two_forms_differs_and_each_form_is_an_option(tmp_path: Path) -> None:
    forms = ["Sentinel Department", "قسم التجربة"]
    layout = _with(tmp_path, opus={"department_forms": forms})
    unit = _units(layout)["item01/department"]
    assert unit["reasons"] == ["forms:opus"]
    assert {o["id"]: o["value"] for o in unit["options"]}["opus:2"] == "قسم التجربة"
    assert unit["shown"]["opus"]["forms"] == forms


def test_the_composed_fields_are_s11s(tmp_path: Path) -> None:
    meta = {
        "title_main": "Sentinel\nMain Title",
        "date_printed": "May 2024",
        "college_forms": ["كلية التجربة", "Sentinel College"],
    }
    layout = _with(tmp_path, fable=meta, opus=meta)
    units = _units(layout)
    assert units["item01/title"]["shown"]["fable"]["composed"] == "Sentinel Main Title Sentinel Subtitle"
    assert units["item01/title"]["reasons"] == []  # the composed title equals ds@v1's
    assert units["item01/year"]["shown"]["fable"]["value"] == "2024" and units["item01/year"]["reasons"] == []
    assert units["item01/college"]["shown"]["fable"]["value"] == "Sentinel College"  # the template's form
    assert units["item01/college"]["reasons"] == ["forms:fable", "forms:opus"]
    assert units["item01/language"]["value"] == "english"
    layout = _with(tmp_path / "b", fable={"date_printed": "1445هـ - 2024م"}, opus={"date_printed": "1445هـ - 2024م"})
    assert _units(layout)["item01/year"]["shown"]["fable"]["value"] == "1445هـ / 2024م"


def test_word_spans_carry_both_sides_and_their_context(tmp_path: Path) -> None:
    words = "alpha beta gamma delta epsilon zeta eta theta iota kappa".split()
    other = [*words]
    other[1], other[8] = "BETA", "IOTA"
    del other[5]
    pages = {
        "fable": [page("abstract1.jpg", text=" ".join(words))],
        "opus": [page("abstract1.jpg", text=" ".join(other))],
    }
    drafts = {s: {"item01": edited(draft(s, "item01", TWO["item01"]), pages=pages[s])} for s in pages}
    comparison = compare(build(tmp_path, TWO, drafts).local, tmp_path / "repo" / "eval", EXTRACTION)
    spans = [unit for unit in comparison["units"] if unit["kind"] == "span"]
    assert [[o["value"] for o in s["options"]] for s in spans] == [["beta", "BETA"], ["zeta", ""], ["iota", "IOTA"]]
    assert spans[0]["before"] == "alpha" and spans[0]["after"] == "gamma delta epsilon zeta eta"
    assert spans[2]["photos"] == ["abstract1.jpg"] and spans[2]["position"] == 0.8
    (record,) = comparison["pages"]
    rebuilt = [
        s.get("equal") or {u["id"]: u for u in spans}[s["span"]]["options"][0]["value"] for s in record["segments"]
    ]
    assert " ".join(rebuilt) == " ".join(words)


def test_a_text_that_differs_by_tashkeel_or_whitespace_alone_has_no_span(tmp_path: Path) -> None:
    pages = {
        "fable": [page("abstract1.jpg", text="محمد  كتب\nكتابا")],
        "opus": [page("abstract1.jpg", text="مُحَمَّد كتب كتاباً", header="Another Header")],
    }
    drafts = {s: {"item01": edited(draft(s, "item01", TWO["item01"]), pages=pages[s])} for s in pages}
    units = _units(build(tmp_path, TWO, drafts))
    assert not [u for u in units.values() if u["kind"] == "span"]
    assert units["item01/abstract1.jpg/header"]["reasons"] == ["drafts"]
    assert units["item01/abstract1.jpg/keywords"]["reasons"] == [] and units["item01/abstract1.jpg/page"]["agree"]


def test_the_comparison_is_the_same_bytes_for_the_same_drafts_and_counts_only(tmp_path: Path) -> None:
    layout = _with(tmp_path, opus={"author": "Sentinel Other"})
    first = write_comparison(layout.local, compare(layout.local, layout.dataset, EXTRACTION))
    assert write_comparison(layout.local, compare(layout.local, layout.dataset, EXTRACTION)) == first
    loaded, sha256 = load_comparison(layout.local)
    assert sha256 == first and json.loads((layout.local / COMPARISON_NAME).read_text("utf-8")) == loaded
    lines = summary(loaded)
    assert "to decide 1 (title 0, author 1," in lines[0]
    assert "Sentinel" not in "\n".join(lines)
