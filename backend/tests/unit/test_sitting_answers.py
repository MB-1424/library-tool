"""What the sitting keeps and what it may change (AC-7, AC-8; evals/sitting/{answers, corrected}.py): the save log only
grows and each line of it is read alone; the cards' file is sealed; a chosen title is divided where it is nearest to the
reference's own parts; and a reading that the field contract cannot hold is refused by its field, never by its value.
Made-up references (R-10)."""

import json
from pathlib import Path

import pytest
from ds_v2_synthetic import EXTRACTION, Layout, written

from evals.sitting import ANSWERS_NAME, CARDS_NAME, SittingError
from evals.sitting.answers import Answer, append_answer, cards_text, read_answers, read_cards, standing
from evals.sitting.cards import NEITHER, NO, UNSURE, YES, Card
from evals.sitting.corrected import Changes, compose_corrected, divided, problems_with

PARTS = {"title_main": "Sentinel Main", "title_separator": " : ", "title_subtitle": "Sub Title", "title_parallel": None}
PLACE = Card("01", "field", "item05", ("item05/inner.jpg",), "author", ("one", None))
EVENT = Card("02", "looped", "item05", ("item05/abstract1.jpg",), "text", passage="one", copies=3)


@pytest.fixture(scope="module")
def layout(tmp_path_factory: pytest.TempPathFactory) -> Layout:
    return written(tmp_path_factory.mktemp("answers"))


def test_the_save_log_only_grows_and_a_line_that_a_crash_cut_costs_that_line_alone(tmp_path: Path) -> None:
    first, second = (Answer("01", answer, "2026-12-27T10:00:00Z", "sha") for answer in ("reading 1", NEITHER))
    assert read_answers(tmp_path) == ([], 0)
    append_answer(tmp_path, first)
    log = tmp_path / ANSWERS_NAME
    log.write_bytes(log.read_bytes() + b'{"card": "02", "ans')
    kept = log.read_bytes()
    append_answer(tmp_path, second)
    assert log.read_bytes().startswith(kept) and read_answers(tmp_path) == ([first, second], 1)


def test_an_answer_counts_on_its_own_cards_alone_and_only_one_that_the_card_can_have() -> None:
    given = [("01", "reading 2", "sha"), ("01", UNSURE, "other cards"), ("01", YES, "sha"), ("02", NO, "sha")]
    answers = [Answer(card, answer, "time", cards) for card, answer, cards in [*given, ("03", NO, "sha")]]
    found = standing(answers, "sha", [PLACE, EVENT])
    assert {card: one.answer for card, one in found.items()} == {"01": "reading 2", "02": NO}
    assert PLACE.answers == ("reading 1", "reading 2", NEITHER, UNSURE) and EVENT.answers == (YES, NO, UNSURE)


def test_the_cards_file_reads_back_and_a_damaged_one_is_refused_without_a_quote(tmp_path: Path) -> None:
    raw = tmp_path / "s15-named-x" / "raw"
    raw.mkdir(parents=True)
    text = cards_text({"step": "S-15"}, [PLACE, EVENT])
    (raw / CARDS_NAME).write_text(text, encoding="utf-8")
    assert read_cards(raw) == (text, (PLACE, EVENT))
    other = text.replace("sitting cards", "Sentinel cards")  # another kind of file with cards in it
    assert other != text
    for damaged in ("", '{"kind": "Sentinel"}', text.replace('"code"', '"Sentinel"'), '"Sentinel!"', other):
        (raw / CARDS_NAME).write_text(damaged, encoding="utf-8")
        with pytest.raises(SittingError) as found:
            read_cards(raw)
        assert str(found.value) == "s15-named-x/raw/cards.json cannot be read"


@pytest.mark.parametrize(
    ("chosen", "main", "separator", "subtitle"),
    [
        ("Sentinel Mains : Sub Title", "Sentinel Mains", " : ", "Sub Title"),
        ("Sentinel Main: Sub Titles", "Sentinel Main", ": ", "Sub Titles"),
        ("Sentinel Main Sub Title", "Sentinel Main", " ", "Sub Title"),
        ("Sentinel : Main : Sub Title", "Sentinel : Main", " : ", "Sub Title"),
        ("Sentinel Main : Sub - Title", "Sentinel Main", " : ", "Sub - Title"),
    ],
)
def test_a_chosen_title_is_divided_nearest_to_the_references_own_parts(
    chosen: str, main: str, separator: str, subtitle: str
) -> None:
    found = {"title_main": main, "title_separator": separator, "title_subtitle": subtitle, "title_parallel": None}
    assert divided(chosen, PARTS) == found


def test_a_title_without_a_subtitle_is_all_main_title_and_one_word_cannot_be_divided() -> None:
    alone = PARTS | {"title_separator": None, "title_subtitle": None}
    nothing = dict.fromkeys(PARTS)
    assert divided("Sentinel : Main", alone) == nothing | {"title_main": "Sentinel : Main"}
    assert divided(None, PARTS) == nothing and divided("Sentinel", PARTS) is None
    bare = divided("Sentinel Mains Sub Title", PARTS | {"title_separator": None})
    assert bare == nothing | {"title_main": "Sentinel Mains", "title_subtitle": "Sub Title"}


def _made(layout: Layout, **fields: str | None) -> dict[str, bytes]:
    changes = Changes({("item05", name): value for name, value in fields.items()})
    changes.provenance["item05"] = {name: {"choice": "sitting"} for name in fields}
    return compose_corrected(layout.dataset, changes, {}, {}, EXTRACTION)


def test_a_reference_takes_the_chosen_values_as_they_are(layout: Layout) -> None:
    chosen = {
        "title": "Sentinel Main Titles Sentinel Subtitle",
        "supervisors": "Sentinel Adviser\nSecond Adviser",
        "year": "1445هـ / 2024م",
        "college": None,
    }
    files = _made(layout, **chosen)
    made = json.loads(files["ds-v2.1/item05/expected.json"])
    before = json.loads((layout.dataset / "ds-v2" / "item05" / "expected.json").read_text(encoding="utf-8"))
    assert made["supervisors"] == ["Sentinel Adviser", "Second Adviser"]
    assert (made["title"], made["title_main"]) == (chosen["title"], "Sentinel Main Titles")
    assert (made["year"], made["college"], made["provenance"]["year"]) == (chosen["year"], None, {"choice": "sitting"})
    changed = {name for name in made if made[name] != before[name]}
    assert changed == {"dataset", "provenance", "title", "title_main", "supervisors", "year", "college"}
    assert _made(layout, **chosen) == files and _made(layout) == {}  # the same answers, the same bytes; none, no file


@pytest.mark.parametrize(
    ("field", "value", "problem"),
    [
        ("author", "Dr. Sentinel Name", "item05/author: label_leak"),
        ("department", "Sentـinel Name", "item05/department: the field contract does not hold the chosen reading"),
        ("title", "Sentinel", "item05/title: the chosen reading cannot be divided"),
    ],
)
def test_a_reading_the_contract_cannot_hold_is_refused_by_its_field(
    layout: Layout, field: str, value: str, problem: str
) -> None:
    with pytest.raises(SittingError) as found:
        _made(layout, **{field: value})
    assert problem in str(found.value) and value not in str(found.value)


def test_a_reference_that_no_longer_composes_the_same_is_refused(layout: Layout, tmp_path: Path) -> None:
    path = layout.dataset / "ds-v2" / "item07" / "expected.json"
    kept = path.read_text(encoding="utf-8")
    try:
        path.write_text(kept.replace('"author": "Sentinel Author"', '"author": "Sentinel  Author"'), encoding="utf-8")
        with pytest.raises(SittingError, match="item07: composes otherwise than ds@v2's reference without a change"):
            _made(layout, author="Sentinel Name")
    finally:
        path.write_text(kept, encoding="utf-8")
    files = _made(layout, author="Sentinel Name")
    (tmp_path / "ds-v2.1" / "item09").mkdir(parents=True)
    (tmp_path / "ds-v2.1" / "item09" / "expected.json").write_text("{}", encoding="utf-8")
    problems = problems_with(tmp_path, files)
    assert "ds-v2.1/item09/expected.json: no file that the answers make" in problems and len(problems) == 6
