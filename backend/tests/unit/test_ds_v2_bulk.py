"""The bulk acceptance's classification and decisions (S-12; the owner's decision of 2026-12-14, [DOC r47]): among the
metadata units where both drafts agree and only ds@v1 differs, class A is a difference field-contract@v1 alone explains,
by its named rule, and everything else is class B; forced units, item13's title and units the drafts disagree on are
never candidates; the bulk acceptance saves each open class-A unit as the drafts' value marked with its rule, never a
unit already decided, and refuses a set other than the one shown. A tatweel-only difference is class A only in the
year's marker, never in a name or another field (the owner's decision of 2026-12-19, [DOC r48]). Every draft and
reference is synthetic (R-10)."""

import json
from pathlib import Path
from typing import Any

import pytest
from ds_v2_synthetic import Layout, build, draft, reference

from evals.ds_v2.bulk import basis, bulk_decisions, candidate, classify, open_class_a, summary
from evals.ds_v2.compare import build as compare
from evals.ds_v2.compare import load_comparison, write_comparison
from evals.ds_v2.decisions import (
    DECISIONS_NAME,
    DecisionError,
    State,
    append_decision,
    append_decisions,
    read_decisions,
)
from libtool.settings import load_settings

EXTRACTION = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction
NAMES = ["inner.jpg", "cover.jpg", "abstract1.jpg"]
TIME = "2026-12-14T12:00:00Z"
# Per item: the drafts' metadata (the same in both) and ds@v1's reference changes.
CASES: dict[str, tuple[dict[str, Any], dict[str, Any]]] = {
    "item01": (  # year-marker: ds@v1 without the marker's tatweel, a space before each marker, a dash between
        {"date_printed": "1445هـ 2024م"},
        {"year": "1445 ه - 2024 م"},
    ),
    "item02": (  # B: tatweel in a name; the title's separator where nothing is printed
        {"author": "Sentinel Autـhor"},
        {"title": "Sentinel Main Title: Sentinel Subtitle"},
    ),
    "item03": (  # the parallel title beside the title; B: a letter in a name, another year
        {"title_parallel": "Sentinel Parallel", "date_printed": "2024"},
        {
            "title": "Sentinel Main Title Sentinel Subtitle = Sentinel Parallel",
            "author": "Sentinel Auther",
            "year": "2023",
        },
    ),
    "item04": (  # B: a space inside a name, a college ds@v1 has and no draft prints, a subtitle ds@v1 lacks, two
        # supervisors in ds@v1's one text, another calendar letter
        {"college_forms": [], "supervisors": ["Sentinel Adviser", "Sentinel Second"], "date_printed": "1445ه"},
        {
            "author": "SentinelAuthor",
            "title": "Sentinel Main Title",
            "supervisor": "Sentinel Adviser Sentinel Second",
            "year": "1445\u06be",  # U+06BE, the other Hijri marker letter
        },
    ),
    "item05": (  # B: a year ds@v1 lacks, a word between the title's parts, tatweel in a supervisor and a department
        {"supervisors": ["Sentinel Advـiser"], "department_forms": ["Sentinel Departـment"]},
        {"year": None, "title": "Sentinel Main Title or Sentinel Subtitle"},
    ),
    "item07": (  # forced (I-05): never a candidate, whatever ds@v1 says
        {"college_forms": ["Sentinel College"]},
        {"college": "Sentinel Other College", "department": "Sentinel Other Department"},
    ),
}
EXPECTED = {
    "item01/year": "year-marker",
    "item02/title": "title-separator",
    "item02/author": None,
    "item03/title": "parallel-title",
    "item03/author": None,
    "item03/year": None,
    "item04/title": None,
    "item04/author": None,
    "item04/supervisors": None,
    "item04/year": None,
    "item04/college": None,
    "item05/title": None,
    "item05/supervisors": None,
    "item05/department": None,
    "item05/year": None,
}


@pytest.fixture
def layout(tmp_path: Path) -> Layout:
    photos = {item: NAMES for item in CASES} | {"item06": NAMES}
    drafts: dict[str, dict[str, dict[str, Any]]] = {"fable": {}, "opus": {}}
    for session in drafts:
        for item, (meta, _) in CASES.items():
            drafts[session][item] = draft(session, item, NAMES, **meta)
    drafts["opus"]["item06"] = draft("opus", "item06", NAMES, author="Sentinel Other Author")  # the drafts differ
    references = {item: reference(**changes) for item, (_, changes) in CASES.items()}
    found = build(tmp_path, photos, drafts, references | {"item06": reference(author="Sentinel Ref Author")})
    write_comparison(found.local, compare(found.local, found.dataset, EXTRACTION))
    return found


def _state(layout: Layout, sample: tuple[str, ...] = ()) -> State:
    decisions, _ = read_decisions(layout.local / DECISIONS_NAME)
    return State(*load_comparison(layout.local), decisions, sample)


def test_each_rule_explains_only_its_own_difference_and_the_rest_is_b(layout: Layout) -> None:
    found = {c.unit: c.rule for c in classify(_state(layout))}
    assert found == EXPECTED


def test_a_tatweel_only_difference_is_class_a_in_the_years_marker_alone(layout: Layout) -> None:
    """The owner's decision 2 (b) of 2026-12-19: a tatweel inside a name is typographic, a cataloguer does not type
    it, and the bulk acceptance must not fix it into a name; after the Hijri marker it is a writing convention."""
    state = _state(layout)
    found = {c.unit: c.rule for c in classify(state)}
    for unit in ("item02/author", "item05/supervisors", "item05/department"):
        assert "\u0640" in json.dumps(state.units[unit]["shown"]["fable"], ensure_ascii=False)
        assert found[unit] is None
    assert found["item01/year"] == "year-marker"
    assert "tatweel" not in "\n".join(summary(state))


def test_forced_units_disagreeing_drafts_and_agreed_units_are_never_candidates(layout: Layout) -> None:
    state = _state(layout)
    units = {c.unit for c in classify(state)}
    assert state.units["item07/college"]["reasons"] == ["ds-v1", "forced"] and "item07/college" not in units
    assert "drafts" in state.units["item06/author"]["reasons"] and "item06/author" not in units
    assert not state.units["item01/author"]["reasons"] and "item01/author" not in units


def test_bulk_saves_each_open_class_a_unit_as_the_drafts_value_with_its_rule(layout: Layout) -> None:
    state = _state(layout)
    shown = open_class_a(state)
    decisions = bulk_decisions(state, basis(shown), TIME)
    assert [(d.unit, d.choice, d.bulk) for d in decisions] == [(c.unit, "drafts", c.rule) for c in shown]
    assert len(decisions) == 3 and all(d.comparison == state.sha256 and d.time == TIME for d in decisions)
    by_unit = {d.unit: d.value for d in decisions}
    assert by_unit["item01/year"] == "1445هـ / 2024م"
    assert by_unit["item02/title"] == state.units["item02/title"]["options"][0]["value"]  # the drafts' parts
    append_decisions(layout.local / DECISIONS_NAME, decisions)
    after = _state(layout)
    assert [d.bulk for d in after.current.values()] == [d.bulk for d in decisions]
    assert open_class_a(after) == [] and all(
        after.is_open(after.units[unit]) for unit, rule in EXPECTED.items() if not rule
    )
    text = "\n".join(summary(after))
    assert "class A 3, open 0; class B 12, open 12" in text and "Sentinel" not in text


def test_bulk_leaves_a_decided_unit_alone_and_refuses_another_set_than_the_one_shown(layout: Layout) -> None:
    state = _state(layout)
    shown = basis(open_class_a(state))
    append_decision(layout.local / DECISIONS_NAME, state.decide("item01/year", "ds-v1", {}, TIME))
    later = _state(layout)
    assert [c.unit for c in open_class_a(later)] == ["item02/title", "item03/title"]
    with pytest.raises(DecisionError, match="changed since they were shown"):
        bulk_decisions(later, shown, TIME)
    append_decisions(layout.local / DECISIONS_NAME, bulk_decisions(later, basis(open_class_a(later)), TIME))
    final = _state(layout)
    assert final.current["item01/year"].choice == "ds-v1" and final.current["item01/year"].bulk is None
    with pytest.raises(DecisionError, match="no unit is left"):
        bulk_decisions(final, basis([]), TIME)


def test_the_drafts_choice_needs_both_drafts_to_agree(layout: Layout) -> None:
    state = _state(layout)
    assert state.decide("item04/author", "drafts", {}, TIME).value == "Sentinel Author"
    with pytest.raises(DecisionError, match="the drafts differ"):
        state.decide("item06/author", "drafts", {}, TIME)


def test_item13s_title_and_a_unit_on_a_sample_page_are_never_candidates(layout: Layout) -> None:
    unit = _state(layout).units["item01/year"]
    assert candidate(unit, ())
    assert not candidate(unit | {"page": "item01/abstract1.jpg"}, ("item01/abstract1.jpg",))
    assert not candidate(unit | {"id": "item13/title"}, ())
    assert not candidate(_state(layout).units["item01/abstract1.jpg/header"] | {"reasons": ["ds-v1"]}, ())


def test_a_bulk_line_that_names_no_rule_is_unreadable(layout: Layout) -> None:
    line = {"unit": "item01/year", "choice": "drafts", "value": None, "time": TIME, "comparison": "x", "bulk": 3}
    (layout.local / DECISIONS_NAME).write_text(json.dumps(line) + "\n", encoding="utf-8")
    assert read_decisions(layout.local / DECISIONS_NAME) == ([], 1)
