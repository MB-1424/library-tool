"""S-15's definitions 1 to 12 on synthetic parts and scores (AC-2; evals/decision/parts.py and gates.py,
evals/followups.py): every limit met and then passed by one."""

from fractions import Fraction

import pytest
from decision_synthetic import A_X, A_Y, BARS, BOOKS, ITEMS, M_X, M_Y, MIXED, PAGES, World, X, Y

from evals.baseline import Baseline, score_v2
from evals.decision.gates import bars_of, judge
from evals.decision.parts import AGAIN, SECOND, Measured, Side, block_of, pairings
from evals.followups import owed
from evals.references import DS_V2, METADATA_FIELDS, PageReference, Reference
from evals.stored import StoredError

ALL_PASS = {"G-R": True, "G-A": True, "G-M": True, "G-L": True}


def _failing(*names: str) -> dict[str, bool]:
    return {name: name not in names for name in ALL_PASS}


def _numbers(world: World) -> dict[str, str]:
    return {gate.name: gate.numbers for gate in judge(X, world.found, world.readings, BARS)}


def test_definition_1_pairs_every_metadata_setup_with_every_abstract_setup() -> None:
    metadata = [Side(f"m{n}", "metadata", "x" if n < 3 else "y", n % 3) for n in range(5)]
    abstract = [Side(f"a{n}", "abstract", "x" if n < 3 else "y", n % 3) for n in range(6)]
    found = pairings(World(*metadata, *abstract).first)
    models = [pairing.metadata.model for pairing in found if pairing.one_model]
    assert (len(found), models.count("x"), models.count("y")) == (30, 9, 6)
    assert [block_of(repeat) for repeat in (1, 3, 4, 6, 7, 9)] == [(0, 1), (0, 3), (1, 1), (1, 3), (2, 1), (2, 3)]


def test_a_clean_run_passes_every_gate_and_owes_nothing() -> None:
    world = World()
    assert {pairing: world.gates(pairing) for pairing in (X, Y, MIXED)} == dict.fromkeys((X, Y, MIXED), ALL_PASS)
    assert owed(world.found) is None


def test_definition_3_allows_one_failed_item_run_a_pairing_and_no_untyped_one() -> None:
    world = World()
    world.part(M_X, "item02", 1, state="failed")
    assert world.gates() == ALL_PASS
    world.part(A_X, "item02", 1, state="failed")  # the same item-run: still one
    assert world.gates()["G-R"]
    world.part(A_X, "item04", 3, state="failed")
    assert not world.gates()["G-R"] and world.gates(MIXED)["G-R"] and world.gates(Y)["G-R"]
    untyped = World()
    untyped.part(M_X, "item02", 1, state="failed", typed=False)
    assert not untyped.gates()["G-R"]
    crashed = World()
    crashed.crashed.add((A_X.name, 0))
    assert not crashed.gates()["G-R"] and crashed.gates(MIXED)["G-R"]


def test_definition_4_measures_again_the_setups_that_failed_and_only_them() -> None:
    world = World()
    world.part(M_X, "item02", 1, state="failed")
    assert owed(world.found) is None  # one failure passes G-R in every pairing
    world.part(A_X, "item04", 3, state="failed")
    assert owed(world.found) == (SECOND, frozenset({M_X.name, A_X.name}))
    world.measured_again(M_X, A_X)
    assert world.gates()["G-R"] and owed(world.found) is None  # the new runs are clean
    world.part(M_X, "item09", 1, second=True, state="failed")
    assert world.gates()["G-R"]
    world.part(A_X, "item10", 2, second=True, state="failed")
    assert not world.gates()["G-R"] and owed(world.found) is None  # it failed again: once more is all it gets
    alone = World()
    for item in ("item02", "item03"):
        alone.part(M_X, item, 1, state="failed")
    assert owed(alone.found) == (SECOND, frozenset({M_X.name}))
    alone.measured_again(M_X)
    alone.part(A_X, "item05", 1, state="failed")  # its other setup keeps its first runs
    assert alone.gates()["G-R"]
    alone.part(M_X, "item06", 1, second=True, state="failed")
    assert not alone.gates()["G-R"]


def test_a_looped_page_passes_the_reliability_gate_and_fails_the_accuracy_gate() -> None:
    world = World()
    world.part(A_X, "item10", 1, state="failed")
    world.page(A_X, PAGES["item10"][0], 1, broken=("looped",))
    assert world.gates() == _failing("G-A")
    world.part(A_X, "item01", 1, state="failed")
    world.measured_again(A_X)
    assert world.gates() == _failing("G-A")  # whatever the second measurement says


def test_definition_5_runs_a_setup_again_whole_once_it_lost_three() -> None:
    world = World()
    for item in ("item01", "item02"):
        world.part(M_X, item, 1, state="lost")
    assert owed(world.found) is None and world.gates() == ALL_PASS
    world.part(M_X, "item03", 1, state="lost")
    world.part(A_Y, "item03", 1, state="failed")
    world.part(A_Y, "item04", 1, state="failed")
    assert owed(world.found) == (AGAIN, frozenset({M_X.name}))  # first of all: its runs may change what follows
    world.replaced.add(M_X.name)
    with pytest.raises(StoredError, match="the owner decides"):
        owed(world.found)


def test_definition_5_leaves_a_lost_item_run_out_of_every_denominator() -> None:
    world = World()
    fields = {**world.readings[M_X.name, "item01", 2].fields, "title": (False, False)}
    world.reads(M_X, "item01", 2, burden=9, fields=fields)
    world.part(M_X, "item01", 1, state="lost")
    world.part(A_X, "item02", 1, state="lost", seconds=500.0)
    rows = world.entry().rows
    assert (rows["item01"].burden, len(rows["item01"].seconds), rows["item01"].agrees) == (Fraction(9, 2), 2, None)
    assert rows["item02"].seconds == (10.0, 10.0) and world.gates()["G-L"]
    assert _numbers(world)["G-M"].startswith("209 of 210,")  # 216 less the lost one's six, one of the rest wrong
    for run in (2, 3):
        world.part(M_X, "item01", run, state="lost")
    assert "item01" not in world.entry().rows


def test_definition_6_counts_a_failure_as_nothing_right_and_as_no_agreement() -> None:
    world = World()
    world.part(M_X, "item01", 1, state="failed")
    assert _numbers(world)["G-M"].startswith("210 of 216,")
    assert world.entry().rows["item01"].agrees is False and world.entry().rows["item02"].agrees is True
    for run in (2, 3):  # three failures alike agree on nothing
        world.part(M_X, "item01", run, state="failed")
    assert world.entry().rows["item01"].agrees is False


@pytest.mark.parametrize(("wrong", "passes"), [(43, True), (44, False)])
def test_definition_7_needs_173_of_216_fields_right_on_v2s_items(wrong: int, passes: bool) -> None:
    world, left = World(), wrong
    for item in ITEMS:
        for run in (1, 2, 3):
            fields = dict(world.readings[M_X.name, item, run].fields)
            for name in ("title", "author", "year"):
                # 03, 07 and 12 are V2's empty items, and the language is reported apart: never counted
                if item not in BARS.items:
                    fields[name] = fields["language"] = (False, False)
                elif left:
                    fields[name], left = (False, False), left - 1
            world.reads(M_X, item, run, fields=fields)
    assert _numbers(world)["G-M"].startswith(f"{216 - wrong} of 216,")
    assert world.gates() == (ALL_PASS if passes else _failing("G-M"))


def _v2(cut: dict[str, int], wrong: int) -> tuple[Baseline, dict[str, Reference]]:
    """V2 on two theses, an Arabic one with a page in each language and an English one, each page of 100 characters less
    those `cut`; `wrong` of the English one's six fields are."""
    pages = {"item01": [("abstract1.jpg", "arabic"), ("abstractEN.jpg", "english")], "item02": [("own.jpg", "english")]}
    references, outputs = {}, {}
    for (item, photos), language in zip(pages.items(), ("arabic", "english"), strict=True):
        texts = {photo: ("ب" if lang == "arabic" else "b") * 100 for photo, lang in photos}
        held = [PageReference(p, "", n, lang, None, texts[p], None) for n, (p, lang) in enumerate(photos)]
        fields = dict.fromkeys(METADATA_FIELDS, "synthetic")
        references[item] = Reference(item, "", language, fields, None, {}, DS_V2, None, tuple(held))
        read = {
            name: "other" if item == "item02" and n < wrong else "synthetic" for n, name in enumerate(METADATA_FIELDS)
        }
        abstract = "\n\n".join(texts[photo][cut[photo] :] for photo, _ in photos)
        outputs[item] = {"result": read | {"supervisor": read["supervisors"], "abstract": abstract}}
    return score_v2(outputs, references, deciding_share=0.5), references


def test_definitions_7_and_9_take_the_bars_from_what_v2_and_a_setup_both_read() -> None:
    v2, references = _v2({"abstract1.jpg": 5, "abstractEN.jpg": 35, "own.jpg": 1}, wrong=2)
    bars, r19 = bars_of(v2, references), bars_of(v2, references, every_page=True)
    assert bars.pages == r19.pages == {"item01/abstract1.jpg", "item02/own.jpg"} and bars.items == {"item01", "item02"}
    assert (bars.accuracy, bars.arabic, bars.fields) == (Fraction(95, 100), Fraction(93, 100), Fraction(10, 12))
    assert (r19.accuracy, r19.arabic) == (Fraction(92, 100), Fraction(93, 100))  # 41 of 300 characters: the minimum
    v2, references = _v2({"abstract1.jpg": 13, "abstractEN.jpg": 0, "own.jpg": 0}, wrong=4)
    bars = bars_of(v2, references)
    assert (bars.accuracy, bars.arabic, bars.fields) == (Fraction(92, 100), Fraction(85, 100), Fraction(4, 5))


@pytest.mark.parametrize("event", ["wrong_year", "invented"])
def test_definition_8_allows_one_item_run_with_each_event(event: str) -> None:
    world = World()
    world.reads(M_X, "item07", 1, events=frozenset({event}))  # on all 15 items, V2's empty ones too
    assert world.gates() == ALL_PASS
    other = A_X if event == "invented" else M_X  # keywords that no page prints are the abstract's
    world.reads(other, "item08", 1, events=frozenset({event}))
    assert world.gates() == _failing("G-M")
    assert world.gates(MIXED)["G-M"] is (event == "invented")


@pytest.mark.parametrize(
    ("pages", "most"),
    [(("item05", "item06", "item08"), 2_340), (("item01", "item02", "item03"), 1_620)],
    ids=["all pages at 94%", "Arabic pages at 91%"],
)
def test_definition_9_pools_the_edits_over_the_pages_v2_read(pages: tuple[str, ...], most: int) -> None:
    world = World()
    world.page(A_X, PAGES["item07"][0], 1, edits=900)  # the page V2 did not read is measured for loops alone
    each = most // len(pages)
    for item in pages:
        world.page(A_X, PAGES[item][0], 1, edits=each)
    assert world.gates() == ALL_PASS
    world.page(A_X, PAGES[pages[0]][0], 1, edits=each + 1)
    assert world.gates() == _failing("G-A")


@pytest.mark.parametrize("kind", ["translated", "summarised", "looped"])
def test_definition_10_allows_no_translated_summarised_or_looped_page(kind: str) -> None:
    world = World()
    world.page(A_X, PAGES["item07"][0], 1, broken=(kind,))
    assert world.gates() == _failing("G-A")


def test_definition_10_allows_three_other_broken_page_runs_on_three_pages() -> None:
    kinds = (("empty", "below_half", "deletion_run"), ("below_half",), ("deletion_run",))  # several count once
    world = World()
    for run, (item, broken) in enumerate(zip(("item01", "item06", "item07"), kinds, strict=True), start=1):
        world.page(A_X, PAGES[item][0], run, broken=broken)
    assert world.gates() == ALL_PASS
    world.page(A_X, PAGES["item08"][0], 1, broken=("empty",))
    assert world.gates() == _failing("G-A")
    twice = World()
    for run in (1, 2):
        twice.page(A_X, PAGES["item05"][1], run, broken=("deletion_run",))
    assert twice.gates() == _failing("G-A")


def test_definition_11_takes_the_longer_part_and_the_books_metadata_alone() -> None:
    world = World()
    world.part(M_X, "item01", 1, seconds=30.0)
    world.part(A_X, "item01", 1, seconds=20.0)
    world.part(A_X, "item02", 1, seconds=40.0)
    world.part(M_X, BOOKS[0], 1, seconds=25.0)
    rows = world.entry().rows
    assert [rows[item].seconds[0] for item in ("item01", "item02", BOOKS[0])] == [30.0, 40.0, 25.0]


def test_definition_11_times_no_lost_part_and_allows_two_slow_items_of_45() -> None:
    world = World()
    for side, item in ((A_X, "item01"), (A_X, "item02"), (M_X, "item03")):
        world.part(side, item, 1, state="lost", seconds=900.0)
    for item in ("item04", "item05"):
        world.part(A_X, item, 1, seconds=900.0)
    assert world.gates() == ALL_PASS and _numbers(world)["G-L"] == "10.0 s"
    world.part(A_X, "item06", 1, seconds=900.0)
    assert world.gates() == _failing("G-L")


@pytest.mark.parametrize(("slowest", "passes"), [(120.0, True), (120.5, False)])
def test_definition_11_holds_the_95th_percentile_to_120_seconds(slowest: float, passes: bool) -> None:
    """45 times: the 95th percentile lies 0.8 of the way from the 42nd to the 43rd."""
    world = World()
    for run, item in enumerate(("item01", "item02", "item03"), start=1):
        world.part(A_X, item, run, seconds=slowest)
    world.part(M_X, "item04", 1, seconds=120.0)
    assert world.gates() == (ALL_PASS if passes else _failing("G-L"))
    assert owed(world.found) == (None if passes else (SECOND, frozenset({A_X.name})))  # the one over 120 s alone
    if not passes:
        world.measured_again(A_X)
        assert world.gates() == ALL_PASS


def test_definition_12_counts_the_item_runs_with_a_critical_error_once_each() -> None:
    world = World()
    world.reads(M_X, "item01", 1, events=frozenset({"label", "wrong_year"}))
    world.reads(A_X, "item01", 1, events=frozenset({"invented"}))
    world.reads(M_X, "item01", 2, events=frozenset({"label"}))
    world.reads(M_Y, "item01", 3, events=frozenset({"label"}))
    assert (world.entry(X).critical, world.entry(Y).critical, world.entry(MIXED).critical) == (2, 1, 2)


def test_an_owed_run_reads_no_score() -> None:
    """What is run once more is known before the sitting, so it is decided without a reading."""
    world = World()
    for item in ("item02", "item03"):
        world.part(M_X, item, 1, state="failed")
    assert owed(Measured(world.first, {})) == (SECOND, frozenset({M_X.name}))
