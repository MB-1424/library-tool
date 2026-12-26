"""S-15's definitions 2, 13 to 15 and 17 on made-up pairings (AC-3, AC-4; evals/decision/choice.py): the margin against
examples worked by hand, every step at its threshold and one below, the split rule, and the two older rules picking
otherwise."""

import dataclasses
import math
import random
from collections.abc import Sequence
from fractions import Fraction

import pytest
from decision_synthetic import ITEMS

from evals.decision.choice import (
    RULE,
    RULE_R19,
    RULE_R55,
    Choice,
    Entry,
    Row,
    aligned,
    beyond,
    choose,
    decide,
    margin,
)
from evals.decision.parts import Pairing, Side
from evals.stats import paired

ROW = Row(Fraction(10), Fraction(10), 0, True, (10.0, 10.0, 10.0), Fraction(1_000))


def _entry(
    name: str = "x",
    burdens: Sequence[float] = (10,) * 15,
    *,
    critical: int = 0,
    stable: int = 15,
    p50: float = 10.0,
    cost: int = 1_000,
    efforts: tuple[int, int] = (1, 1),
    abstract: str | None = None,
    passed: bool = True,
) -> Entry:
    """A pairing of model `name`, its abstract on `abstract`'s when that is another."""
    rows = {
        item: Row(
            Fraction(burden).limit_denominator(45),
            Fraction(burden).limit_denominator(45),
            int(place < critical),
            place < stable,
            (p50,) * 3,
            Fraction(cost),
        )
        for place, (item, burden) in enumerate(zip(ITEMS, burdens, strict=True))
    }
    sides = (
        Side(f"m {name}", "metadata", name, efforts[0]),
        Side(f"a {abstract}", "abstract", abstract or name, efforts[1]),
    )
    return Entry(Pairing(*sides), passed, rows)


def _by(places: int, more: float, burden: float = 10) -> list[float]:
    """`burden` on every item, and `more` on the first `places`."""
    return [burden + more * (place < places) for place in range(15)]


@pytest.mark.parametrize(
    ("higher", "lower", "worked", "separates"),
    [
        # 3 characters more on 5 items: gap 1, variance (5 x 4 + 10 x 1) / 14, 2 errors 0.756; the floor of 1 holds
        (_by(5, 3), 10, 1.0, False),
        (_by(6, 3), 10, 1.0, True),  # on 6 items: gap 1.2, 2 errors 0.786
        (_by(1, 30), 10, 4.0, False),  # 30 on one item: gap 2, variance 60, the error 2
        (_by(15, 2, 40), 40, 2.0, False),  # 2 on each of 40: gap 2, no error, 5% of 40 is 2
        (_by(15, 2.2, 40), 40, 2.0, True),
    ],
)
def test_definition_14_is_the_largest_of_two_errors_five_percent_and_one_character(
    higher: list[float], lower: float, worked: float, separates: bool
) -> None:
    one, other = _entry(burdens=[lower] * 15), _entry("y", higher)
    assert margin(one, other, 1) == pytest.approx(worked)
    assert beyond(one, other, 1) is separates and not beyond(other, one, 1)
    by_item = [{item: float(row.burden) for item, row in entry.rows.items()} for entry in (one, other)]
    assert margin(one, other, 0) == pytest.approx(paired("", "x", "y", by_item[0], by_item[1]).margin)  # S-37's own


def test_the_floor_ties_what_r19_would_have_told_apart() -> None:
    one, other = _entry(burdens=[0.2] * 15), _entry("y", [1.2] * 15)
    assert not beyond(one, other, RULE.floor) and beyond(one, other, RULE_R19.floor)


LOWER = [9.8] * 15  # within the margin of 10 characters an item, and lower


@pytest.mark.parametrize(
    ("behind", "level"),
    [
        ({"critical": 2}, {"critical": 1}),
        ({"stable": 11}, {"stable": 12}),
    ],
    ids=["critical errors", "stability"],
)
def test_definition_15_drops_a_pairing_from_the_steps_number_on(behind: dict[str, int], level: dict[str, int]) -> None:
    """`y` has the lower burden, so it wins unless the step before drops it."""
    steady = _entry()
    assert _pick(steady, _entry("y", LOWER, **behind)) == "x"  # type: ignore[arg-type]
    assert _pick(steady, _entry("y", LOWER, **level)) == "y"  # type: ignore[arg-type]


def test_definition_15_takes_the_lower_burden_by_any_difference_whatever_the_time_and_the_price() -> None:
    least = [10.0] * 14 + [10 - 1 / 3]  # one character less in one item-run of 45
    slow = _entry("y", least, p50=60.0, cost=9_000)
    assert _pick(_entry(), slow) == "y"
    assert decide([_entry(), slow], RULE_R55).left[0].pairing.metadata.model == "x"


def test_definition_15_goes_on_to_time_price_and_effort_on_equal_burdens() -> None:
    assert _pick(_entry(cost=2_000), _entry("y", p50=11.0)) == "x"
    assert _pick(_entry(cost=2_000), _entry("y", p50=10.9)) == "y"  # under a second: the price decides
    assert _pick(_entry(cost=1_001, efforts=(0, 0)), _entry("y")) == "y"
    assert _pick(_entry(efforts=(0, 2)), _entry("y", efforts=(1, 0))) == "x"  # the metadata's effort first
    assert _pick(_entry(efforts=(1, 1)), _entry("y", efforts=(1, 0))) == "y"
    same = decide([_entry(), _entry("y")], RULE)
    assert same.pick is None and len(same.left) == 2  # nothing separates them: the owner decides


def test_each_step_reads_only_what_the_steps_before_it_left() -> None:
    far, close = _entry("y", [30.0] * 15), _entry("z", LOWER, critical=3)
    choice = decide([_entry(critical=2), far, close], RULE)
    assert choice.trail[:2] == (("within the margin", 2), ("fewer critical errors", 2))  # 3 against 2, not against 0
    assert choice.pick is not None and choice.pick.pairing.metadata.model == "z"


def test_definition_2_adopts_a_mixed_pairing_only_past_the_margin() -> None:
    single = _entry()
    assert _pick(single, _entry("y", [9.0] * 15, abstract="x")) == "x"  # exactly the margin
    assert _pick(single, _entry("y", [8.9] * 15, abstract="x")) == "y"
    assert _pick(single, _entry("y", [1.0] * 15, abstract="x", passed=False)) == "x"
    lowest, picked = _entry(critical=9), _entry("z", [10.8] * 15)
    assert (
        _pick(lowest, picked, _entry("y", [9.5] * 15, abstract="x")) == "z"
    )  # past the pick's margin, not the lowest's


def test_definition_2_runs_among_the_mixed_ones_when_no_one_model_pairing_passes() -> None:
    out = _entry(burdens=[1.0] * 15, passed=False)
    mixed = [_entry("y", abstract="x"), _entry("z", LOWER, abstract="x")]
    assert _pick(out, *mixed) == "z"
    assert decide([out], RULE) == Choice() == decide([], RULE)


def test_definition_17_picks_otherwise_where_any_difference_decides() -> None:
    one, two = _entry(critical=1, burdens=LOWER), _entry("y")
    assert _pick(one, two) == "x"
    assert decide([one, two], RULE_R19).left == (two,)  # one critical error in 45 decided there
    low = _entry("z", [1.0] * 15, efforts=(0, 0))
    assert decide([one, two, low], RULE).left == (low,)
    assert decide([one, two, low], RULE_R19).left == (two,)  # it had no abstract setup at effort low


def test_definition_17_selects_among_all_and_splits_after() -> None:
    single, mixed = _entry(critical=1), _entry("y", abstract="x")
    assert decide([single, mixed], RULE_R19).left == (single,)  # picked for its errors, and not past the margin
    near, far = _entry("n", [10.4] * 15, critical=1), _entry("f", [10.8] * 15)
    lowest = _entry("y", critical=2, abstract="x")  # a mixed one: `far` is past its margin, and not past that of `near`
    assert decide([near, far, lowest], RULE_R19).left == (near,)
    ahead = _entry("y", [8.0] * 15, abstract="x")
    assert decide([single, ahead], RULE_R19).left == (ahead,)
    assert decide([ahead], RULE_R19).left == (ahead,)


def test_the_order_of_the_setups_never_changes_a_pick() -> None:
    rng = random.Random(15)  # noqa: S311 - made-up numbers
    for _ in range(60):
        entries = [
            _entry(
                name,
                [rng.choice((0, 1 / 3, 2 / 3, 1, 5)) for _ in ITEMS],
                critical=rng.randrange(4),
                stable=rng.randrange(8, 16),
                p50=rng.choice((6.0, 6.5, 7.2)),
                cost=rng.choice((1_000, 1_001)),
                efforts=(rng.randrange(3), rng.randrange(3)),
                abstract=rng.choice(("x", "y")),
                passed=rng.random() < 0.9,
            )
            for name in "xyxyxyxy"
        ]
        for rule in (RULE, RULE_R55, RULE_R19):
            picks = {frozenset(map(id, decide(rng.sample(entries, len(entries)), rule).left)) for _ in range(5)}
            assert len(picks) == 1


def test_an_item_that_one_pairing_lacks_leaves_the_comparison_of_all() -> None:
    full, short = _entry(), _entry("y")
    gone = dataclasses.replace(short, rows={item: row for item, row in short.rows.items() if item != "item03"})
    two_runs = dataclasses.replace(gone, rows={**gone.rows, "item04": dataclasses.replace(ROW, agrees=None)})
    one, other = aligned([full, two_runs])
    assert set(one.rows) == set(other.rows) == set(ITEMS) - {"item03"}
    assert (one.stable, other.stable) == (13, 13)


def test_leaving_an_item_out_can_change_the_pick() -> None:
    one, other = _entry(burdens=_by(1, -9)), _entry("y", [9.9] * 15)
    assert _pick(one, other) == "x"
    assert _pick(one.without("item01"), other.without("item01")) == "y"


def test_a_pairing_without_a_time_is_never_the_fast_one() -> None:
    timeless = _entry("y")
    timeless = dataclasses.replace(
        timeless, rows={item: dataclasses.replace(row, seconds=()) for item, row in timeless.rows.items()}
    )
    assert timeless.p50 == math.inf and choose([timeless, _entry()], RULE).left[0].pairing.metadata.model == "x"


def _pick(*entries: Entry) -> str:
    choice = decide(entries, RULE)
    assert choice.pick is not None, choice
    return choice.pick.pairing.metadata.model
