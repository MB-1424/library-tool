"""The places and events of S-15's blind sitting (AC-6; evals/sitting/{places, events, search}.py) on made-up outputs:
a reading that 5 of a model's 9 runs share, or 4 of 6, is shown and one fewer is not; runs that disagree among
themselves are not shown; both models' readings stand on one card; the spans named are shown whatever is read; and one
run is enough for every kind of event (R-10)."""

import random

import pytest
from ds_v2_synthetic import ARABIC_TEXT, EXTRACTION, TEXT, written
from sitting_synthetic import FAILED, LOST, SPAN, TITLE, Runs, corrected

from evals.sitting import SittingError
from evals.sitting.cards import HIDDEN, Card, Reading, looked, told_apart
from evals.sitting.events import loop_of
from evals.words import Wording, differences
from libtool.extraction.flags import FlagName, page_flags
from libtool.extraction.validators import validate_page


@pytest.fixture(scope="module")
def runs(tmp_path_factory: pytest.TempPathFactory) -> Runs:
    return Runs(written(tmp_path_factory.mktemp("places")))


def _cards(runs: Runs, planted: object = None, **more: object) -> list[Card]:
    return [case.card for case in runs.found(planted, **more).cases]  # type: ignore[arg-type]


def _read(card: Card) -> set[str | None]:
    return set(card.readings)


def test_runs_that_read_as_ds_v2_does_give_no_card(runs: Runs) -> None:
    found = runs.found()
    assert (found.cases, found.alike) == ((), 0)


@pytest.mark.parametrize(("model", "most"), [("sonnet", 5), ("opus", 4)])
def test_a_field_is_a_place_when_more_than_half_of_a_models_runs_read_it_otherwise(
    runs: Runs, model: str, most: int
) -> None:
    other = {"author": "Sentinel Authors"}
    assert _cards(runs, {(model, "item07", TITLE): [other] * (most - 1)}) == []
    (card,) = _cards(runs, {(model, "item07", TITLE): [other] * most})
    assert (card.code, card.kind, card.item, card.where) == ("01", "field", "item07", "author")
    assert card.photos == ("item07/inner.jpg", "item07/cover.jpg")
    assert _read(card) == {"Sentinel Author", "Sentinel Authors"}


@pytest.mark.parametrize("model", ["sonnet", "opus"])
def test_words_are_a_place_when_five_of_a_models_nine_runs_read_them_otherwise(runs: Runs, model: str) -> None:
    other = {"text": TEXT.replace("theta iota", "theta iotas")}
    assert _cards(runs, {(model, "item05", "abstract1.jpg"): [other] * 4}) == []
    (card,) = _cards(runs, {(model, "item05", "abstract1.jpg"): [other] * 5})
    assert (card.kind, card.photos, card.where) == ("words", ("item05/abstract1.jpg",), "text")
    assert _read(card) == {"iota", "iotas"}
    assert (card.before, card.after) == ("delta epsilon zeta eta theta", "kappa lambda mu nu xi")
    assert not card.lower


def test_runs_that_disagree_among_themselves_are_no_place(runs: Runs) -> None:
    planted = {
        ("sonnet", "item07", TITLE): [{"author": f"Sentinel Author {number % 3}"} for number in range(9)],
        ("opus", "item05", "abstract1.jpg"): [
            {"text": TEXT.replace("iota", f"iota{number % 2}")} for number in range(8)
        ],
    }
    assert _cards(runs, planted) == []


def test_four_of_one_model_and_five_of_the_other_are_never_counted_together(runs: Runs) -> None:
    other = {"author": "Sentinel Authors"}
    assert _cards(runs, {("sonnet", "item07", TITLE): [other] * 4, ("opus", "item07", TITLE): [other] * 3}) == []


def test_a_lost_run_is_no_run_and_a_failed_one_reads_nothing(runs: Runs) -> None:
    other = {"author": "Sentinel Authors"}
    lost = {("sonnet", "item07", TITLE): [other] * 4 + [LOST] * 2}
    assert len(_cards(runs, lost)) == 1  # 4 of 7
    failed = {("sonnet", "item07", TITLE): [other] * 4 + [FAILED] * 2}
    assert _cards(runs, failed) == []  # 4 of 9
    empty = {("sonnet", "item05", "abstract1.jpg"): [{"text": None, "header": None, "page_status": "no_text"}] * 9}
    assert _cards(runs, empty) == []  # a page without text reads nothing: no reading to show


def test_a_null_field_is_a_reading(runs: Runs) -> None:
    (card,) = _cards(runs, {("opus", "item07", TITLE): [{"college_forms": []}] * 4})
    assert card.where == "college" and _read(card) == {"Sentinel College", None}


def test_both_models_readings_stand_on_one_card(runs: Runs) -> None:
    planted = {
        ("sonnet", "item07", TITLE): [{"author": "Sentinel Authors"}] * 9,
        ("opus", "item07", TITLE): [{"author": "Sentinel Arthur"}] * 6,
        ("sonnet", "item05", "abstract1.jpg"): [{"text": TEXT.replace("iota kappa", "iotas kappa")}] * 5,
        ("opus", "item05", "abstract1.jpg"): [{"text": TEXT.replace("iota kappa", "jota kappa")}] * 5,
    }
    words, author = _cards(runs, planted)
    assert _read(author) == {"Sentinel Author", "Sentinel Authors", "Sentinel Arthur"}
    assert _read(words) == {"iota", "iotas", "jota"}


def test_two_readings_that_the_scorers_do_not_tell_apart_are_one(runs: Runs) -> None:
    accent = {"author": "Sentin\u00e9l Author"}
    assert _cards(runs, {("sonnet", "item07", TITLE): [accent] * 9}) == []  # ds@v2's own, to the scorers
    planted = {
        ("sonnet", "item07", TITLE): [{"author": "Sentinel Authors"}] * 9,
        ("opus", "item07", TITLE): [{"author": "Sentin\u00e9l Authors"}] * 6,
    }
    (card,) = _cards(runs, planted)
    assert _read(card) == {"Sentinel Author", "Sentinel Authors"}
    own, often, rare = Reading("own"), Reading("b\u0301"), Reading("b")
    assert told_apart(own, [rare, often, often]) == (own, often)  # as most of the runs write it
    assert told_apart(own, [rare, often]) == told_apart(own, [often, rare]) == (own, rare)


def test_overlapping_readings_stand_on_one_card_and_neighbours_on_two(runs: Runs) -> None:
    planted = {
        ("sonnet", "item05", "abstract1.jpg"): [{"text": TEXT.replace("theta iota kappa", "thetaiota kappa")}] * 9,
        ("opus", "item05", "abstract1.jpg"): [{"text": TEXT.replace("theta iota kappa", "theta iotakappa")}] * 9,
    }
    (card,) = _cards(runs, planted)
    assert _read(card) == {"theta iota kappa", "thetaiota kappa", "theta iotakappa"}
    planted = {("sonnet", "item05", "abstract1.jpg"): [{"text": TEXT.replace("theta iota", "thata jota")}] * 9}
    first, second = _cards(runs, planted)
    assert (_read(first), _read(second)) == ({"theta", "thata"}, {"iota", "jota"})
    # The neighbour is asked on its own card, so neither card shows how it is read.
    assert first.after == f"{HIDDEN} kappa lambda mu nu" and second.before == f"delta epsilon zeta eta {HIDDEN}"


def test_the_spans_named_are_shown_whatever_a_model_reads(runs: Runs) -> None:
    (card,) = _cards(runs, again=(SPAN,))
    assert card.either and card.photos == ("item01/abstract1.jpg",) and _read(card) == {"قليله", "قليلة"}
    third = {("sonnet", "item01", "abstract1.jpg"): [{"text": ARABIC_TEXT.replace("قليلة", "جليلة")}] * 9}
    (card,) = _cards(runs, third, again=(SPAN,))
    assert card.either and _read(card) == {"قليله", "قليلة", "جليلة"}
    (card,) = _cards(runs, third)  # not named: a place like any other
    assert not card.either and _read(card) == {"قليله", "جليلة"}
    with pytest.raises(SittingError, match=r"do not hold: item01/abstract1\.jpg/text/9"):
        runs.found(again=("item01/abstract1.jpg/text/9",))


def test_one_run_is_enough_for_a_wrong_year_and_for_an_invented_value(runs: Runs) -> None:
    planted = {
        ("sonnet", "item05", TITLE): [{"date_printed": "2025"}],
        ("opus", "item13", TITLE): [{"college_forms": ["Invented College"]}],
        ("opus", "item07", "abstractEN.jpg"): [{"keywords": "invented; words"}],
    }
    year, words, college = _cards(runs, planted)
    assert (year.item, year.where, _read(year)) == ("item05", "year", {"2024", "2025"})
    assert (words.item, words.where, _read(words)) == ("item07", "keywords", {"", "invented; words"})
    assert (words.before, words.after, words.lower) == ("", "", True)
    assert (college.item, college.where, _read(college)) == ("item13", "college", {None, "Invented College"})


def test_a_missing_year_and_a_label_are_no_event(runs: Runs) -> None:
    planted = {("sonnet", "item05", TITLE): [{"date_printed": None}, {"author": "Dr. Sentinel Author"}]}
    assert _cards(runs, planted) == []


def test_one_run_is_enough_for_a_looped_a_translated_and_a_summarised_page(runs: Runs) -> None:
    passage = "one two three four five six seven eight"
    planted = {
        ("sonnet", "item05", "abstract1.jpg"): [
            {"text": f"{TEXT} {' '.join([passage] * 4)}"},
            {},
            {"text": ARABIC_TEXT},
        ],
        ("opus", "item05", "abstract2.jpg"): [{"text": "phi", "header": None, "keywords": None}],
    }
    looped, translated, summarised = _cards(runs, planted)
    assert (looped.kind, looped.passage, looped.copies) == ("looped", passage, 4)
    assert (translated.kind, translated.script) == ("translated", "arabic")
    assert (summarised.kind, summarised.words) == ("summarised", 1)
    assert [card.photos for card in (looped, translated, summarised)] == [
        ("item05/abstract1.jpg",),
        ("item05/abstract1.jpg",),
        ("item05/abstract2.jpg",),
    ]
    assert looped.readings == () and looped.answers == ("yes", "no", "cannot tell")


def test_a_second_measurement_shows_its_looped_pages_alone(runs: Runs) -> None:
    looped = {"text": " ".join(["one two three four five six seven eight"] * 4)}
    again = runs.executions(
        repeats=(4,),
        planted={
            ("sonnet", "item05", TITLE): [{"date_printed": "2025"}],
            ("opus", "item05", "abstract1.jpg"): [looped],
            ("opus", "item05", "abstract2.jpg"): [{"text": "phi", "header": None, "keywords": None}],
            ("opus", "item07", "abstractEN.jpg"): [{"keywords": "invented; words"}],
        },
    )
    (card,) = _cards(runs, extra=again)
    assert (card.kind, card.photos) == ("looped", ("item05/abstract1.jpg",))


def test_a_setup_run_again_whole_is_judged_by_its_new_runs(runs: Runs) -> None:
    name = "metadata sonnet low v1"
    planted = {("sonnet", "item05", TITLE): [{"date_printed": "2025"}] * 3}  # its first three runs
    fresh = [run for run in runs.executions(repeats=(7, 8, 9), planted={}) if run.item_run.setup.name == name]
    assert len(_cards(runs, planted)) == 1
    assert _cards(runs, planted, extra=fresh, replaced=(name,)) == []


def test_the_same_event_in_several_runs_is_one_card_with_all_of_them(runs: Runs) -> None:
    looped = {"text": " ".join(["one two three four five six seven eight"] * 4)}
    found = runs.found(
        {("sonnet", "item05", "abstract1.jpg"): [looped] * 2, ("opus", "item05", "abstract1.jpg"): [looped]}
    )
    (case,) = found.cases
    assert sorted((event.setup, event.repeat) for event in case.events) == [
        ("abstract opus low v1", 1),
        ("abstract sonnet low v1", 1),
        ("abstract sonnet low v1", 2),
    ]


def test_two_runs_that_loop_on_other_passages_are_two_cards(runs: Runs) -> None:
    passages = ("One, two three; four five six Seven eight", "nine ten eleven twelve thirteen Fourteen fifteen sixteen")
    planted = {("sonnet", "item05", "abstract1.jpg"): [{"text": " ".join([one] * 6)} for one in passages]}
    cards = _cards(runs, planted)  # the shortest passage, as it is written, and every copy of it in a row
    assert {(card.kind, card.passage, card.copies) for card in cards} == {("looped", one, 6) for one in passages}


def test_a_word_that_every_reading_of_a_place_holds_stays_in_the_passage(runs: Runs) -> None:
    mine, other = (Wording({"text": text}) for text in (TEXT, TEXT.replace("iota kappa lambda", "iotas kappa lambdas")))
    header = {"header": "Sentinel Header"}
    mine, other = Wording(mine.parts | header), Wording(other.parts | header)
    span = {"item05/abstract1.jpg": {"a span": ((), differences(mine, other))}}
    looped = {("opus", "item05", "abstract1.jpg"): [{"text": " ".join([TEXT] * 3)}]}
    words, page = _cards(runs, looped, spans=span, again=("a span",))
    assert _read(words) == {"iota kappa lambda", "iotas kappa lambdas"} and words.either
    assert page.passage == TEXT.replace("iota kappa lambda", f"{HIDDEN} kappa {HIDDEN}")


def test_a_loop_never_tells_which_reading_of_a_place_a_run_gave(runs: Runs) -> None:
    other = TEXT.replace("theta iota", "theta iotas")
    planted = {
        ("sonnet", "item05", "abstract1.jpg"): [{"text": other}] * 8 + [{"text": " ".join([other] * 3)}],
    }
    words, looped = _cards(runs, planted)
    assert _read(words) == {"iota", "iotas"}
    assert looped.kind == "looped" and looped.passage == TEXT.replace("iota", HIDDEN)


def test_the_loops_passage_is_found_exactly_when_the_flag_is_set() -> None:
    rng, rules = random.Random(7), EXTRACTION.flags  # noqa: S311 - made-up words, nothing secret
    looped = 0
    for _ in range(3_000):
        words = [rng.choice("abc") for _ in range(rng.randrange(1, 40))]
        if rng.random() < 0.5:
            at, size = rng.randrange(len(words)), rng.randrange(1, 9)
            words[at:at] = words[at : at + size] * rng.randrange(2, 9)
        text = " ".join(words)
        page = validate_page({"page_status": "transcribed", "header": None, "text": text, "keywords": None})
        flagged = any(flag.name is FlagName.ABSTRACT_REPETITION for flag in page_flags(0, page, rules=rules))
        found = loop_of(text, rules.repeat_words, rules.repeat_times)
        assert (found is not None) == flagged
        if found is not None:
            passage, copies = found
            assert copies >= rules.repeat_times and " ".join([passage] * copies) in text
            looped += 1
    assert looped > 300


def test_a_stroke_and_a_hyphen_are_one_dash_in_the_vote_and_on_the_card(runs: Runs) -> None:
    def reads(mark: str) -> dict[str, str]:
        return {"text": TEXT.replace("iota kappa", f"iota {mark} kappa")}

    page = ("sonnet", "item05", "abstract1.jpg")
    assert _cards(runs, {page: [reads("-")] * 2 + [reads("ـ")] * 2}) == []
    (card,) = _cards(runs, {page: [reads("-")] * 2 + [reads("ـ")] * 3})  # neither form alone has five
    assert _read(card) == {"", "-"} and (card.before, card.after) == (
        "epsilon zeta eta theta iota",
        "kappa lambda mu nu xi",
    )
    assert _cards(runs, {page: [reads("-")] * 4 + [reads("\u2013")] * 4}) == []  # a longer dash is another mark
    (case,) = runs.found({page: [reads("ـ")] * 9}).cases
    assert case.own is not None
    (change,) = case.changes[1 - case.own]
    assert (change.text, change.tokens) == ("-", ("-",))  # what a reference would hold, once it is chosen


def test_a_stroke_is_shown_as_a_hyphen_whoever_wrote_it_and_a_stretched_word_as_it_is(runs: Runs) -> None:
    assert looked("كـتاب ـ ـــ") == "كـتاب - -"
    own = corrected(runs.dataset, "item05", page=TEXT.replace("iota kappa", "iota ـ kappa"))
    (card,) = _cards(runs, dataset=own)  # ds@v2 with a stroke that no run reads
    assert _read(card) == {"-", ""}
    mine, other = (Wording({"header": "Sentinel Header", "text": text}) for text in (TEXT, f"{TEXT} ـ"))
    span = {"item05/abstract1.jpg": {"a span": ((), differences(mine, other))}}
    (case,) = runs.found(spans=span, again=("a span",)).cases  # a draft that wrote one
    assert _read(case.card) == {"-", ""}
    assert [(one.text, one.tokens) for change in case.changes for one in change] == [("-", ("-",))]


def test_a_place_whose_readings_look_alike_is_not_shown_but_counted(runs: Runs) -> None:
    dashed = TEXT.replace("iota kappa", "iota - kappa")
    dataset = corrected(runs.dataset, "item05", page=dashed)
    page, stroke = "abstract1.jpg", {"text": dashed.replace("-", "ـ")}
    planted = {("sonnet", "item05", page): [stroke] * 9, ("opus", "item05", page): [{"text": dashed}] * 9}
    found = runs.found(planted, dataset=dataset)
    assert (found.cases, found.alike) == ((), 1)
    beside = {"text": stroke["text"].replace("kappa", "kappas")}
    found = runs.found(planted | {("sonnet", "item05", page): [beside] * 9}, dataset=dataset)
    assert [_read(case.card) for case in found.cases] == [{"kappa", "kappas"}] and found.alike == 1
    fields = {"title_separator": " ـ ", "department_forms": ["قسم ـ اصطناعي"], "date_printed": "1445هـ ـ 2024م"}
    found = runs.found({("opus", "item01", TITLE): [fields] * 6})
    assert all("ـ" not in (text or "").replace("هـ", "") for case in found.cases for text in case.card.readings)
