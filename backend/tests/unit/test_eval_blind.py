"""What keeps a blind run's results from a reader (AC-1; evals/blind.py, records.py, stored.py): the sealing, the key
search that comes before it, the lines of totals, and the plans whose steps are blind. Synthetic only (R-10, R-11)."""

import json
from pathlib import Path

import pytest

from evals.blind import EVERY, RECORD_NAME, Totals, opened, sealed
from evals.named import named_plan, setup_named
from evals.records import Guard, KeyInOutput
from evals.runner import FULL, SMOKE, Execution, ItemRun, RunOutcome
from evals.stored import record_of
from libtool.extraction.service import ItemResult

KEY = "-".join(["sk", "ant", "test", "z" * 24])  # synthetic, built at runtime (MF-47)
TEXT = '{"item": "item01", "setup": "metadata opus low", "title_main": "عنوان اصطناعي"}\n{"second": "line"}\n'


def test_a_sealed_text_is_one_line_that_says_nothing_and_opens_to_the_same_text() -> None:
    line = sealed(TEXT)
    assert line.count("\n") == 1 and line.endswith('"\n') and line.isascii()
    assert not any(word in line for word in ("item01", "metadata", "opus", "title", "second"))
    assert opened(line) == TEXT and opened(line.rstrip("\n")) == TEXT


def test_an_unsealed_text_reads_as_it_is_and_a_spoiled_one_is_refused() -> None:
    assert opened(TEXT) == TEXT
    for spoiled in ('"bm90IGNvbXByZXNzZWQ="\n', '"not base64 at all"\n', sealed(TEXT)[:-30]):
        with pytest.raises(ValueError):
            opened(spoiled)


def test_the_key_is_searched_for_before_a_text_is_sealed(tmp_path: Path) -> None:
    said: list[str] = []
    guard = Guard(KEY, said.append, blind=True)
    for number, text in enumerate((f"a trace with {KEY}\n", "another sk-ant-" + "q" * 30)):
        with pytest.raises(KeyInOutput):
            guard.write(tmp_path / f"{number}.json", text)
        assert (tmp_path / f"{number}.json").read_bytes() == b""
    with pytest.raises(KeyInOutput):
        guard.line(KEY)
    guard.write(tmp_path / "clean.json", TEXT)
    assert opened((tmp_path / "clean.json").read_text(encoding="utf-8")) == TEXT and said == []


def test_a_runs_record_is_read_sealed_until_its_scoring_writes_run_json(tmp_path: Path) -> None:
    assert record_of(tmp_path) == {}
    (tmp_path / "raw").mkdir()
    (tmp_path / "raw" / RECORD_NAME).write_text(sealed('{"stopped": null, "from": "raw"}'), encoding="utf-8")
    assert record_of(tmp_path)["from"] == "raw"
    (tmp_path / "run.json").write_text('{"stopped": null, "from": "run.json"}', encoding="utf-8")
    assert record_of(tmp_path)["from"] == "run.json"


def test_only_s_15s_plans_are_blind() -> None:
    items, setups = ("item01",), ("metadata sonnet low",)
    assert [named_plan(step, items, setups, 1).blind for step in ("S-14", "S-15")] == [False, True]
    assert not (SMOKE.blind or FULL.blind or named_plan("S-15", items, setups, 1).hidden)


@pytest.mark.parametrize("hidden", [False, True])
def test_the_lines_of_a_blind_run_are_totals_and_of_a_hidden_one_not_even_these(hidden: bool) -> None:
    setup = setup_named("metadata sonnet low")
    assert setup is not None
    order = [ItemRun("item01", setup, "title page and cover", run) for run in range(1, EVERY + 2)]
    said: list[str] = []
    totals, result = Totals(said.append, order, hidden=hidden), ItemResult(None, None)
    totals.unprinted("1/21 item01 metadata sonnet low: scored, ok, 5.0 s")
    for number, run in enumerate(order[:EVERY], start=1):
        totals.add(Execution(run, result, "scored", repeated=False, seconds=77.7, charged_micro_usd=9))
        assert len(said) == (0 if hidden else number // EVERY)
    crash = json.loads(totals.crash(RuntimeError("synthetic")))
    assert (crash["item"], crash["setup"], crash["repeat"]) == ("item01", setup.name, EVERY + 1)  # the one under way
    totals.ended("s15-named-x", RunOutcome([], stopped="cap"))
    text = "\n".join(said)
    assert "stopped: cap; the same command goes on" in text and "nothing is scored" in text
    assert not any(word in text for word in ("sonnet", "item01", "77.7", "scored, ok"))
    assert ("20 of 21" in text) is not hidden
    assert any(letter.isdigit() for letter in text.replace("s15-named-x", "")) is not hidden
