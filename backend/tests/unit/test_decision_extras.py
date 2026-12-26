"""What S-15 reports and never decides by (AC-4; evals/decision/extras.py, verdict.py and report.py), on made-up parts
whose answers are known: what the two older rules would have picked, the subtitle left in the main title, what a
finalist gets wrong twice, either draft's reading, each item left out, and the limits of the evidence (R-10)."""

import dataclasses
from collections.abc import Callable
from fractions import Fraction
from pathlib import Path

import pytest
from decision_synthetic import BARS, ITEMS, M_X, M_Y, PAGES, World
from ds_v2_synthetic import ARABIC_TEXT, CHAIN, TEXT, Layout, chain_drafts, written

from evals.dataset import load_dataset
from evals.decision.extras import either_readings, either_way, subtitles
from evals.decision.gates import Bars
from evals.decision.parts import Side
from evals.decision.report import LIMITS, decision_report
from evals.decision.verdict import Verdict, conclude
from evals.ds_v2.spans import draft_spans
from evals.references import DS_V2
from evals.scoring import strict_operand

A_X, A_Y = Side("abstract x", "abstract", "x", 1), Side("abstract y", "abstract", "y", 1)  # r19 had no effort low
PRINTED = ("item01", "item02", "item03", "item04", "item07", "item10", "item13", "item14", "item15")  # the subtitles
X_WINS, Y_WINS = "metadata x + abstract x", "metadata y + abstract y"


def _world() -> World:
    return World(M_X, M_Y, A_X, A_Y)


def _verdict(world: World, bars_r19: Bars = BARS) -> Verdict:
    return conclude(DS_V2, world.found, world.readings, BARS, bars_r19)


def _report(verdict: Verdict) -> list[str]:
    return decision_report([verdict], {DS_V2: PRINTED}, ["synthetic-run"])


def _line(lines: list[str], begins: str) -> str:
    (found,) = [line for line in lines if line.startswith(begins)]
    return found.removeprefix(begins)


def _slower(world: World) -> None:
    """Every item 2 seconds slower with model x."""
    for item in ITEMS:
        for run in (1, 2, 3):
            world.part(M_X, item, run, seconds=12.0)


def _one_label(world: World) -> None:
    world.reads(M_X, "item06", 1, events=frozenset({"label"}))


@pytest.mark.parametrize(
    ("planted", "r55", "r19"), [(_slower, Y_WINS, Y_WINS), (_one_label, X_WINS, Y_WINS)], ids=["speed", "one label"]
)
def test_definition_17_the_report_says_what_the_older_rules_would_have_picked(
    planted: Callable[[World], None], r55: str, r19: str
) -> None:
    world = _world()
    planted(world)
    world.reads(M_Y, "item08", 1, burden=1)  # the only character to fix: it decides today and in neither older rule
    for item in ITEMS:
        world.part(M_Y, item, 1, cost_micro_usd=1_100)
    lines = _report(_verdict(world))
    assert _line(lines, "- The pick: ") == f"**{X_WINS}**"
    assert _line(lines, "- r55's order of the tie-break would pick: ") == r55
    assert _line(lines, "- r19's rule, unamended, would pick: ") == r19


def test_definition_17_judges_r19_by_its_own_bars() -> None:
    world = _world()
    world.reads(M_Y, "item08", 1, burden=1)
    world.part(M_Y, "item08", 1, cost_micro_usd=1_100)
    world.page(A_X, PAGES["item06"][0], 1, edits=40)  # 99.9% of the pages' characters
    strict = dataclasses.replace(BARS, accuracy=Fraction(9_995, 10_000))
    assert _line(_report(_verdict(world)), "- r19's rule, unamended, would pick: ") == X_WINS
    lines = _report(_verdict(world, strict))
    assert _line(lines, "- The pick: ") == f"**{X_WINS}**"
    assert _line(lines, "- r19's rule, unamended, would pick: ") == Y_WINS
    assert "(r19's 99.9500% and 91.0000%)" in _line(lines, "Bars: ")


def test_definition_18_counts_the_subtitle_left_in_the_main_title() -> None:
    world = _world()
    for item, run in (("item01", 1), ("item01", 2), ("item13", 3), ("item05", 1)):  # item05 prints no subtitle
        world.reads(M_X, item, run, subtitle_in_main=True)
    world.part(M_Y, "item02", 1, state="lost")
    found = _line(_report(_verdict(world)), "title_parts@v1, the subtitle left inside the main title (reported only): ")
    assert found == "metadata x 3 of 27, metadata y 0 of 26"


def test_a_finalist_is_listed_with_what_it_gets_wrong_in_two_of_its_three_runs() -> None:
    world = _world()
    for item, field, runs, lenient in (
        ("item02", "author", (1, 3), True),
        ("item05", "year", (1, 2, 3), False),
        ("item07", "title", (2,), False),  # once: not listed
    ):
        for run in runs:
            fields = {**world.readings[M_Y.name, item, run].fields, field: (lenient, False)}
            world.reads(M_Y, item, run, fields=fields, burden=1)
    world.page(A_Y, PAGES["item12"][1], 2, edits=7)
    lines = _report(_verdict(world))
    pick, other = (lines.index(line) for line in lines if line.startswith(("- metadata x", "- metadata y")))
    assert lines[pick : pick + 2] == [f"- {X_WINS}", "  - metadata x: wrong nothing twice"]
    assert lines[other].startswith(f"- {Y_WINS}: +0.133 characters an item against the pick, margin 1.000")
    assert lines[other + 1] == "  - metadata y: wrong item02 author 2 (lenient), item05 year 3"
    assert "item12/abstract1.jpg 0/0/0, item12/abstract2.jpg 0/7/0" in lines[other + 3]


def test_either_drafts_reading_and_each_item_left_out_are_reported_beside_the_pick() -> None:
    world = _world()
    for run in (1, 2, 3):
        world.reads(A_X, "item05", run, burden=5, either=1)  # four of the five are on a span the drafts differed on
        for item in ("item06", "item07"):
            world.reads(M_Y, item, run, burden=1, either=1)
    lines = _report(_verdict(world))
    assert _line(lines, "- The pick: ") == f"**{Y_WINS}**"
    assert _line(lines, "- With either draft's reading accepted where the two differed: ") == X_WINS
    left = "- With each item left out in turn, the gates as they stand: "
    assert _line(lines, left) == f"the same pick 14 times of 15; without item05: {X_WINS}"


def test_every_failure_is_named_and_the_limits_of_the_evidence_end_the_report() -> None:
    world = _world()
    world.part(M_X, "item02", 1, state="failed")
    world.part(A_Y, "item03", 2, state="lost")
    world.reads(M_Y, "item04", 3, fields={**world.readings[M_Y.name, "item04", 3].fields, "language": (False, False)})
    world.measured_again(A_X)
    lines = _report(_verdict(world))
    assert _line(lines, "Failed through the model: ") == (
        "item02 run 1 of metadata x. Lost: item03 run 2 of abstract y. Run again whole: none. Measured a second time: "
        "abstract x. Another language derived: item04 run 3 of metadata y."
    )
    assert lines[-len(LIMITS) :] == [f"- {limit}" for limit in LIMITS]
    text = " ".join(LIMITS)
    for said in (
        "15 items",
        "drafted by two Claude models",
        "5 of the 18 pages in full",
        "best of many",
        "Provisional",
    ):
        assert said in text


@pytest.fixture(scope="module")
def layout(tmp_path_factory: pytest.TempPathFactory) -> Layout:
    return written(tmp_path_factory.mktemp("either"))


def test_an_abstract_is_read_with_either_drafts_reading_of_each_span_they_differed_on(layout: Layout) -> None:
    references = load_dataset(layout.dataset, DS_V2, tuple(CHAIN)).references
    spans = draft_spans(layout.local, references)
    # One word; the header of item05's second page is no span.
    assert {page: list(own) for page, own in spans.items()} == {"item01/abstract1.jpg": ["item01/abstract1.jpg/text/1"]}
    decided, other = ARABIC_TEXT.replace("قليلة", "قليله"), ARABIC_TEXT
    ways = either_way({page: tuple(own.values()) for page, own in spans.items()}, references, references, {})
    assert either_readings(ways) == {"item01": (strict_operand(decided), strict_operand(other))}
    first = references["item01"].pages[0]
    elsewhere = dataclasses.replace(first, text="a text that nobody decided")
    item = dataclasses.replace(references["item01"], pages=(elsewhere, *references["item01"].pages[1:]))
    assert draft_spans(layout.local, {**references, "item01": item}) == {}


def test_a_span_is_one_that_a_setup_reads_and_the_scorers_tell_apart(tmp_path: Path) -> None:
    drafts = chain_drafts()
    drafts["fable"]["item07"]["pages"][0]["text"] = ARABIC_TEXT.replace("جملة", "جمله")  # the thesis is English
    for session, mark in (("opus", ","), ("fable", "\u066b")):  # both the decimal mark of a printed number
        drafts[session]["item05"]["pages"][0]["text"] = f"{TEXT} 3{mark}5"
    made = written(tmp_path, drafts)
    references = load_dataset(made.dataset, DS_V2, tuple(CHAIN)).references
    assert references["item05"].pages[0].text == f"{TEXT} 3,5"
    assert {page: len(own) for page, own in draft_spans(made.local, references).items()} == {"item01/abstract1.jpg": 1}


def test_the_printed_subtitles_come_from_the_references(layout: Layout) -> None:
    found = subtitles(layout.dataset, DS_V2, tuple(CHAIN))
    assert found == {"item01": "فرع اصطناعي", **dict.fromkeys(("item05", "item07", "item13"), "Sentinel Subtitle")}
