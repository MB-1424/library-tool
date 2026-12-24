"""No card of S-15's blind sitting can tell whose a reading is (AC-6, AC-7; evals/sitting/{search, cards}.py): when
ds@v2's reading and a model's change places, or the two models do, every card stays what it was, byte for byte; a card
holds a fixed set of facts and none of them names a source; the readings' order is drawn, and drawn the same again.
Made-up outputs and references (R-10)."""

import dataclasses
import re
from collections.abc import Mapping, Sequence
from typing import Any

import pytest
from ds_v2_synthetic import ARABIC_TEXT, TEXT, written
from sitting_synthetic import SPAN, TITLE, Runs, corrected

from evals.sitting.answers import cards_text
from evals.sitting.cards import Card, Reading, place_case
from evals.sitting.search import Found

NAMES = re.compile(r"sonnet|opus|fable|haiku|claude|anthropic|ds@v2|draft|reference|metadata |effort|\bv1\b", re.I)
PAGE1, PAGE2 = "abstract1.jpg", "abstract2.jpg"
# What one side reads otherwise than the synthetic outputs: a field, a year, two neighbouring words and one more, a word
# left out, and keywords where the other has none.
OTHER: dict[tuple[str, str], dict[str, Any]] = {
    ("item07", TITLE): {"author": "Sentinel Authors", "date_printed": "2025"},
    ("item05", PAGE1): {"text": TEXT.replace("theta iota", "thata jota").replace("omicron ", "").replace("nu", "nus")},
    ("item07", "abstractEN.jpg"): {"keywords": "invented; words"},
}


@pytest.fixture(scope="module")
def runs(tmp_path_factory: pytest.TempPathFactory) -> Runs:
    return Runs(written(tmp_path_factory.mktemp("blind")))


def _all(model: str, read: Mapping[tuple[str, str], Mapping[str, Any]]) -> dict[tuple[str, str, str], Any]:
    return {(model, *key): [change] * 9 for key, change in read.items()}


def _text(found: Found) -> str:
    return cards_text({}, [case.card for case in found.cases])


def _mine(found: Found) -> list[str | None]:
    """Of each place the reading that is ds@v2's own."""
    return [case.card.readings[case.own] for case in found.cases if case.own is not None]


def test_the_cards_are_the_same_when_ds_v2_and_a_model_change_places(runs: Runs) -> None:
    one = runs.found(_all("sonnet", OTHER))
    fields = corrected(runs.dataset, "item07", author="Sentinel Authors", year="2025")
    pages = corrected(fields, "item05", page=OTHER["item05", PAGE1]["text"])
    english = dataclasses.replace(pages.references["item07"].pages[1], keywords="invented; words")
    item07 = pages.references["item07"]
    item07 = dataclasses.replace(item07, pages=(item07.pages[0], english), keywords="invented; words")
    turned = dataclasses.replace(pages, references={**pages.references, "item07": item07})
    # Now ds@v2 and Opus read what Sonnet did, and Sonnet what ds@v2 had.
    other = runs.found(_all("opus", OTHER), dataset=turned)
    assert len(one.cases) == 7 and _text(one) == _text(other)
    assert all(own != now for own, now in zip(_mine(one), _mine(other), strict=True))


def test_the_cards_are_the_same_when_the_two_models_change_places(runs: Runs) -> None:
    third: dict[tuple[str, str], dict[str, Any]] = {
        ("item07", TITLE): {"author": "Sentinel Arthur", "college_forms": []},
        ("item05", PAGE1): {"text": TEXT.replace("theta iota", "thetaiota")},
        ("item01", PAGE1): {"text": ARABIC_TEXT.replace("جملة", "جمله")},
    }
    looped, longer = (" ".join([f"{word} two three four five six seven eight"] * 4) for word in ("one", "zero"))
    once = [{"text": looped}, {"text": "phi", "header": None, "keywords": None}]

    def read(first: str, second: str) -> Found:
        events = {(first, "item05", PAGE2): [{"text": longer}], (second, "item05", PAGE2): once}
        return runs.found(_all(first, OTHER) | _all(second, third) | events, again=(SPAN,))

    one = read("sonnet", "opus")
    assert [case.card.kind for case in one.cases] == [
        *["words"] * 2,  # item01: a word of the page, and the drafts' span
        *["words"] * 3,  # item05: two words that the one reads as others and the other as one; "nu"; "omicron"
        *["looped", "looped", "summarised"],
        *["field"] * 3,
        "words",
    ]
    assert _text(one) == _text(read("opus", "sonnet"))


def test_a_card_holds_these_facts_and_no_name(runs: Runs) -> None:
    assert {field.name for field in dataclasses.fields(Card)} == {
        *("code", "kind", "item", "photos", "where", "readings", "before", "after", "lower"),
        *("either", "passage", "copies", "script", "words"),
    }  # another fact would have to be proved to name nobody
    found = runs.found(_all("sonnet", OTHER), again=(SPAN,))
    assert not NAMES.search(_text(found)) and NAMES.search(repr(found.cases[0].events) + "sonnet")
    assert all(re.fullmatch(r"\d\d", case.card.code) for case in found.cases)
    assert [case.card.code for case in found.cases] == [f"{n:02d}" for n in range(1, len(found.cases) + 1)]


def test_the_readings_stand_in_an_order_drawn_from_the_seed_alone() -> None:
    card = Card("", "field", "item01", (), "author")
    readings: Sequence[Reading] = [Reading("ds"), Reading("one"), Reading("two")]
    drawn = [place_case(card, f"item{n:02d}/author", readings, 20261224) for n in range(300)]
    assert drawn == [place_case(card, f"item{n:02d}/author", readings, 20261224) for n in range(300)]
    # Who gives them changes nothing, and ds@v2's own stands first, second and third about as often.
    turned = [place_case(card, f"item{n:02d}/author", [readings[2], *readings[:2]], 20261224) for n in range(300)]
    assert [case.card for case in turned] == [case.card for case in drawn]
    assert all(80 <= [case.own for case in drawn].count(place) <= 120 for place in range(3))
    assert drawn != [place_case(card, f"item{n:02d}/author", readings, 7) for n in range(300)]
