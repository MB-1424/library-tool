"""What the owner's answers settle, up to the scoring (AC-7, AC-8; evals/sitting/settle.py, corrected.py), on the
stubbed sitting of sitting_world.py and through the real commands: the scoring opens no output while a card is open; the
answers make ds@v2.1 or leave ds@v2 as it is; "neither" and "cannot tell" change no value; and "cannot tell" on item01's
five spans charges nobody there. Synthetic photos, references and answers only (R-10)."""

import hashlib
import json
import re
import shutil
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import pytest
from blind_world import ITEMS, Planted, World
from sitting_synthetic import ELEVEN, STOPS
from sitting_world import PAGE1, PAGE2, Held, answer_all, held_copy, page_app, post, stored_world

from evals.dataset import load_dataset
from evals.decision.__main__ import main as decide
from evals.references import DS_V2, DS_V2_1
from evals.sitting import ANSWERS_NAME, CARDS_NAME
from evals.sitting.__main__ import main
from evals.sitting.answers import read_cards
from evals.sitting.cards import NEITHER, NO, UNSURE, chosen
from evals.stored import RESULTS_NAME

EDITS = 3  # what a dash costs where the reference holds a full stop: the scorers drop the space after the stop


@pytest.fixture(scope="module")
def stored(tmp_path_factory: pytest.TempPathFactory) -> World:
    return stored_world(tmp_path_factory.mktemp("scoring"))


@pytest.fixture
def held(stored: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Held:
    found = held_copy(stored, tmp_path, monkeypatch)
    assert main(["find", "--step", "S-15"]) == 0
    return found


def _scored(held: Held, capsys: pytest.CaptureFixture[str]) -> tuple[list[str], list[dict[str, Any]], dict[str, Any]]:
    """The scoring's lines, its verdicts, the one that decides first, and its record."""
    capsys.readouterr()
    assert decide(["--step", "S-15"]) == 0
    folder = max(held.root.joinpath("runs").glob("s15-decision-*"))
    scores, record = (json.loads((folder / name).read_text(encoding="utf-8")) for name in ("scores.json", "run.json"))
    return capsys.readouterr().out.splitlines(), scores, record


def _burden(verdict: Mapping[str, Any], model: str, item: str) -> int:
    """The characters to fix in the item over all of a model's runs of it, nine of its pages and those of its fields."""
    rows: dict[str, float] = {pairing["pairing"]: pairing["items"][item][0] for pairing in verdict["pairings"]}
    metadata, abstract = (
        [name for name in ELEVEN if name.startswith(f"{part} {model}")] for part in ("metadata", "abstract")
    )
    return round(3 * sum(rows[f"{metadata[0]} + {name}"] for name in abstract))


def _cleared(record: Mapping[str, Any]) -> list[tuple[str, str]]:
    return [(event["kind"], event["where"]) for event in record["cleared"]]


def _spans(numbers: Mapping[int, str] | range) -> str:
    return ", ".join(f"item01/{PAGE1} (card {number:02d})" for number in numbers)


def test_the_scoring_waits_for_the_last_card_and_opens_no_output_before(
    held: Held, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    answer_all(held)
    lines = (held.raw / ANSWERS_NAME).read_text(encoding="utf-8").splitlines(keepends=True)
    (held.raw / ANSWERS_NAME).write_text("".join(lines[:-1]), encoding="utf-8")
    capsys.readouterr()
    before, names, really = held.files(), list[str](), Path.open

    def watched(path: Path, *how: Any, **more: Any) -> Any:
        names.append(path.name)
        return really(path, *how, **more)

    with monkeypatch.context() as patch:
        patch.setattr(Path, "open", watched)
        assert decide(["--step", "S-15"]) == 1 and main(["write", "--step", "S-15"]) == 1
    waits = "the owner's blind sitting on S-15's run is not over: 1 of 11 cards have no answer"
    assert capsys.readouterr().out == f"decision: refused: {waits}; nothing written\nwrite: refused: {waits}\n"
    assert CARDS_NAME in names and RESULTS_NAME not in names and held.files() == before
    (held.raw / ANSWERS_NAME).write_text("".join(lines), encoding="utf-8")
    assert decide(["--step", "S-15"]) == 0 and "- The pick: **" in capsys.readouterr().out
    assert post(page_app(held), "01", NEITHER)[0] == "409 Conflict"  # scored: no answer counts any more
    assert main(["find", "--step", "S-15"]) == 1 and "its sitting is over" in capsys.readouterr().out


def test_answers_given_on_other_cards_than_the_runs_give_settle_nothing(
    held: Held, capsys: pytest.CaptureFixture[str]
) -> None:
    answer_all(held)
    text = read_cards(held.raw)[0]
    other = text.replace("Sentinel Authors", "Sentinel Somebody")
    assert other != text
    (held.raw / CARDS_NAME).write_text(other, encoding="utf-8")
    log, (own, turned) = held.raw / ANSWERS_NAME, (hashlib.sha256(one.encode()).hexdigest() for one in (text, other))
    log.write_text(log.read_text(encoding="utf-8").replace(own, turned), encoding="utf-8")
    capsys.readouterr()
    assert decide(["--step", "S-15"]) == 1 and main(["write", "--step", "S-15"]) == 1
    refused = "S-15's stored runs do not give the cards that were answered"
    assert capsys.readouterr().out == f"decision: refused: {refused}; nothing written\nwrite: refused: {refused}\n"


def test_another_reading_makes_ds_v2_1_and_leaves_ds_v2_as_it_is(
    held: Held, capsys: pytest.CaptureFixture[str]
) -> None:
    before = held.files()
    author, year = held.card("item07/author"), held.card("item07/year")
    spans = held.card("أولى -"), held.card("ثانية -")  # two of the five, on one page
    wanted = ((author, "Sentinel Authors"), (year, "2025"), (spans[0], "أولى -"), (spans[1], "ثانية -"))
    answer_all(held, {card.code: chosen(card.readings.index(text)) for card, text in wanted})
    capsys.readouterr()
    assert decide(["--step", "S-15"]) == 1  # the answers change a value and ds@v2.1 is not there yet
    assert "differ: ds-v2.1/item01/expected.json: missing" in capsys.readouterr().out
    counts = "11 cards answered, 4 of the answers change a value of ds@v2"
    assert main(["write", "--step", "S-15", "--dry-run"]) == 0
    assert capsys.readouterr().out == f"{counts}\ndry run: 5 files would be written; nothing written\n"
    assert main(["write", "--step", "S-15"]) == 0
    wrote = (
        r"4 references in eval/ds-v2\.1/ and eval/ds-v2\.1/manifest\.json, SHA-256 [0-9a-f]{16}…, read back through it"
    )
    assert re.fullmatch(f"{counts}\n{wrote}\n", capsys.readouterr().out)
    after = held.files()
    assert {name for name in after if name not in before} == {
        f"eval/runs/{held.folder.name}/raw/{ANSWERS_NAME}",
        "eval/ds-v2.1/manifest.json",
        *(f"eval/ds-v2.1/{item}/expected.json" for item in ITEMS),
    }
    assert {name: after[name] for name in before} == before  # ds@v2, its photos and the run
    old, new = (load_dataset(held.root, name, ITEMS).references for name in (DS_V2, DS_V2_1))
    assert (new["item07"].fields["author"], new["item07"].fields["year"]) == ("Sentinel Authors", "2025")
    assert new["item01"].pages[0].text == STOPS.replace("أولى.", "أولى -").replace("ثانية.", "ثانية -")
    assert (new["item05"].fields, new["item05"].abstract) == (old["item05"].fields, old["item05"].abstract)
    manifest = json.loads((held.root / "ds-v2.1" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["corrects"]["dataset"] == DS_V2 and manifest["corrects"]["items"] == ["item01", "item07"]
    assert manifest["corrects"]["units"] == [
        *(f"item01/{PAGE1}/words/{span.code}" for span in spans),
        "item07/author",
        "item07/year",
    ]
    decided = manifest["decisions"]
    assert (decided["decided_by"], decided["cards"], decided["by_answer"]["another reading"]) == ("the owner", 11, 4)
    assert main(["write", "--step", "S-15"]) == 1 and "already there" in capsys.readouterr().out
    lines, (corrected, before_it), record = _scored(held, capsys)
    assert (corrected["dataset"], before_it["dataset"]) == (DS_V2_1, DS_V2)
    assert _cleared(record) == [("wrong_year", "year")]  # the year that the owner chose is a wrong one on neither
    # Two spans of the five now have Sonnet's dash, so Opus's nine runs are charged there and Sonnet's three strokes.
    assert (_burden(before_it, "opus", "item01"), _burden(corrected, "opus", "item01")) == (0, 9 * 2 * EDITS)
    assert _burden(before_it, "sonnet", "item01") == 9 * 6 * EDITS
    assert _burden(corrected, "sonnet", "item01") == 9 * 4 * EDITS + 3 * 2
    changed = f"{_spans(range(3, 5))}, item07/author (card 08), item07/year (card 09)"
    assert f"- another reading: 4: {changed}" in lines
    (held.root / "ds-v2.1" / "item05" / "expected.json").write_text("{}", encoding="utf-8")
    assert decide(["--step", "S-15"]) == 1
    assert "item05/expected.json: not what the answers make" in capsys.readouterr().out


def test_neither_and_cannot_tell_change_no_value_and_are_listed(held: Held, capsys: pytest.CaptureFixture[str]) -> None:
    before = held.files()
    given = {card.code: NEITHER for card in held.cards() if card.either}
    given |= {"06": UNSURE, "08": NEITHER, "09": UNSURE, "11": NEITHER}  # words of a page and three fields
    answer_all(held, given)
    capsys.readouterr()
    assert main(["write", "--step", "S-15"]) == 0
    assert capsys.readouterr().out == (
        "11 cards answered, 0 of the answers change a value of ds@v2\nds@v2.1 is not needed; nothing written\n"
    )
    assert set(held.files()) - set(before) == {f"eval/runs/{held.folder.name}/raw/{ANSWERS_NAME}"}
    lines, scores, _ = _scored(held, capsys)
    assert [verdict["dataset"] for verdict in scores] == [DS_V2] and "## The owner's blind sitting" in lines
    assert f"- neither: 7: {_spans(range(1, 6))}, item07/author (card 08), item13/college (card 11)" in lines
    assert f"- cannot tell: 2: item05/{PAGE2} (card 06), item07/year (card 09)" in lines
    assert _burden(scores[0], "sonnet", "item01") == 9 * 6 * EDITS  # "neither" on item01's spans charges every dash
    assert _burden(scores[0], "sonnet", "item05") > 0  # and "cannot tell" on any other words what is not ds@v2's


def test_cannot_tell_on_the_five_spans_charges_neither_model_and_v2_alike(
    held: Held, capsys: pytest.CaptureFixture[str]
) -> None:
    v2 = held.root / "item01" / "actual" / "ocr.json"  # V2 reads the dashes too
    output = json.loads(v2.read_text(encoding="utf-8"))
    output["result"]["abstract"] = output["result"]["abstract"].replace(".", " -")
    v2.write_text(json.dumps(output), encoding="utf-8")
    answer_all(held, {card.code: UNSURE for card in held.cards() if card.either})
    with (held.raw / ANSWERS_NAME).open("ab") as handle:
        handle.write(b'{"card": "0')  # a last line that a crash cut short
    assert main(["write", "--step", "S-15"]) == 0 and "ds@v2.1 is not needed" in capsys.readouterr().out
    lines, (either, plain), _ = _scored(held, capsys)
    assert (either["dataset"], plain["dataset"]) == (f"{DS_V2}, either reading accepted at 5 places", DS_V2)
    assert f"- cannot tell, so every reading shown is accepted there: 5: {_spans(range(1, 6))}" in lines
    assert "- lines of the save log that cannot be read and count as no answer: 1" in lines
    assert (_burden(plain, "opus", "item01"), _burden(either, "opus", "item01")) == (0, 0)
    # Nothing for a hyphen; three runs wrote strokes, another character than the hyphen: one edit for each of six marks.
    assert (_burden(plain, "sonnet", "item01"), _burden(either, "sonnet", "item01")) == (9 * 6 * EDITS, 3 * 6)
    bars = [float(found[1]) for line in lines if (found := re.search(r"Bars: .*?, Arabic ([\d.]+)%", line))]
    assert len(bars) == 2 and bars[0] > bars[1]  # V2's own accuracy, which the bars are made of


def test_a_span_read_otherwise_and_four_that_cannot_be_told_are_settled_together(
    held: Held, capsys: pytest.CaptureFixture[str]
) -> None:
    span = held.card("أولى -")
    unsure = {card.code: UNSURE for card in held.cards() if card.either}
    answer_all(held, unsure | {span.code: chosen(span.readings.index("أولى -"))})
    assert main(["write", "--step", "S-15"]) == 0
    _, (corrected, plain), _ = _scored(held, capsys)
    assert corrected["dataset"] == f"{DS_V2_1}, either reading accepted at 4 places"
    assert _burden(corrected, "opus", "item01") == 9 * EDITS and _burden(corrected, "sonnet", "item01") == 3 * 6
    assert _burden(plain, "opus", "item01") == 0


@pytest.mark.parametrize("spans", [UNSURE, NEITHER], ids=["either-way", "as-ds-v2"])
def test_a_cleared_event_counts_in_no_gate(held: Held, capsys: pytest.CaptureFixture[str], spans: str) -> None:
    looped, short = held.card("looped"), held.card("summarised")
    given = {card.code: spans for card in held.cards() if card.either}
    answer_all(held, given | {looped.code: NO, short.code: UNSURE})
    lines, (verdict, *_), record = _scored(held, capsys)
    assert _cleared(record) == [("looped", f"item05/{PAGE1}")]
    assert record["datasets"][0] == verdict["dataset"] and set(record["sitting"]) == {
        "run",
        "cards_sha256",
        "answers_sha256",
    }
    assert any(f"printed so: 1: looped item05/{PAGE1} (card {looped.code})" in line for line in lines)
    assert any("an event that cannot be told: 1: summarised" in line for line in lines)


def test_a_correction_that_makes_a_page_event_stops_before_anything_is_written(
    held: Held, stored: World, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.rmtree(held.root / "runs")
    longer = "and ten more words that only one of the models reads here"  # the other's pages are then summaries
    planted: Planted = {("sonnet", "item05", PAGE2): [{"text": f"phi chi psi omega {longer}"}] * 9}
    assert stored.command(held.root / "runs", stored.fake(planted)).code == 0
    main(["find", "--step", "S-15"])
    card = held.card(longer)
    answer_all(held, {card.code: chosen(card.readings.index(longer))})
    capsys.readouterr()
    assert main(["write", "--step", "S-15"]) == 1 and decide(["--step", "S-15"]) == 1
    stops = "item05: once corrected it shows a page event that no card asked about"
    assert capsys.readouterr().out == f"write: refused: {stops}\ndecision: refused: {stops}; nothing written\n"
    assert not (held.root / "ds-v2.1").exists()
