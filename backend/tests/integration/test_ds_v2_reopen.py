"""`reopen` (S-14 round 1's AC-5; evals/ds_v2/decisions.py) on synthetic drafts and decisions (R-10): the named units
alone open again, by lines added to decisions.jsonl and nothing rewritten; a name that is no unit, given twice or open
already refused with nothing written; `write` refused until each is decided again, and then holding the new reading; on
the page a reopened unit red with every choice and no trace of its earlier decision, a reopened full read with both
buttons whether or not its page is the sample's, and the overview's list of what was reopened with its state."""

import io
import re
from pathlib import Path

import pytest
from ds_v2_synthetic import EXTRACTION, TEXT, TIME, Layout, build, decide_all, draft, edited, page, state_of
from test_ds_v2_page import _post, _sample
from wsgi_client import PORT
from wsgi_client import call as _call

from evals.ds_v2.__main__ import main
from evals.ds_v2.compare import build as compare
from evals.ds_v2.compare import write_comparison
from evals.ds_v2.decisions import DECISIONS_NAME, State, append_decision, read_decisions
from evals.ds_v2.markup import COPY, anchor
from evals.ds_v2.page import PageApp, serve
from evals.ds_v2.sample import load_sample, take_sample
from evals.ds_v2.write import Composed, compose

TWO_PAGES = ["inner.jpg", "cover.jpg", "abstract1.jpg", "abstractEN.jpg"]
PHOTOS = {"item01": TWO_PAGES, "item02": TWO_PAGES[:3], "item03": TWO_PAGES[:3], "item08": TWO_PAGES}
MARKED = ("beta", "epsilon", "iota", "xi", "sigma")  # five words that end in a full stop or in a hyphen
SPANS = tuple(f"item01/abstract1.jpg/text/{number}" for number in range(1, 6))
READS = ("item08/abstract1.jpg/page", "item03/abstract1.jpg/page")  # neither is a sample page
UNITS = (*SPANS, *READS)


def _text(mark: str) -> str:
    return " ".join(word + mark if word in MARKED else word for word in TEXT.split())


@pytest.fixture
def layout(tmp_path: Path) -> Layout:
    """Everything decided, the spans as D-O reads them, and the sample's three pages confirmed."""
    drafts = {
        session: {
            "item01": edited(
                draft(session, "item01", TWO_PAGES),
                pages=[page("abstract1.jpg", text=_text(mark)), page("abstractEN.jpg")],
            )
        }
        for session, mark in (("fable", "."), ("opus", "-"))
    }
    found = build(tmp_path, PHOTOS, drafts)
    write_comparison(found.local, compare(found.local, found.dataset, EXTRACTION))
    take_sample(found.local)
    _sample(found, ["item01/abstractEN.jpg", "item02/abstract1.jpg", "item08/abstractEN.jpg"])
    decide_all(found)
    assert _state(found).open_units() == [] and _compose(found).problems == ()
    return found


@pytest.fixture
def app(layout: Layout) -> PageApp:
    return PageApp(layout.local, PORT, io.StringIO())


def _state(layout: Layout) -> State:
    return state_of(layout, load_sample(layout.local).pages)


def _open(layout: Layout) -> list[str]:
    return [unit["id"] for unit in _state(layout).open_units()]


def _compose(layout: Layout) -> Composed:
    return compose(layout.local, layout.dataset, EXTRACTION)


def _reopen(layout: Layout, *units: str) -> int:
    return main(["reopen", *units, "--local", str(layout.local)])


def _decide(layout: Layout, unit: str, choice: str, **fields: str) -> None:
    append_decision(layout.local / DECISIONS_NAME, _state(layout).decide(unit, choice, fields, TIME))


def _card(app: PageApp, unit: str) -> str:
    """The unit's card on its item's page: an open <section>, or a closed <details> the owner need not decide."""
    html = _call(app, f"/item/{unit.split('/')[0]}")[2].decode("utf-8")
    found = re.search(rf'<(section|details) class="[^"]*" id="{anchor(unit)}">.*?</\1>', html, re.DOTALL)
    assert found is not None
    return found.group(0)


def _offers(card: str, choice: str) -> bool:
    return f'name="choice" value="{choice}"' in card


def test_the_named_units_alone_open_by_added_lines_only(layout: Layout, capsys: pytest.CaptureFixture[str]) -> None:
    path = layout.local / DECISIONS_NAME
    before, decided, lines = path.read_bytes(), _state(layout).current, len(read_decisions(path)[0])
    assert _reopen(layout, *UNITS) == 0
    assert path.read_bytes().startswith(before)  # every earlier line as it was, byte for byte
    added = read_decisions(path)[0][lines:]
    assert [(d.unit, d.choice, d.value) for d in added] == [(unit, "reopened", None) for unit in UNITS]
    assert sorted(_open(layout)) == sorted(UNITS)
    assert _state(layout).current == {unit: found for unit, found in decided.items() if unit not in UNITS}
    printed = capsys.readouterr().out
    assert f"7 units open again; {lines} lines before, {lines + 7} now" in printed and "units open in all: 7" in printed
    assert "Sentinel" not in printed and "beta" not in printed


@pytest.mark.parametrize(
    ("units", "problem"),
    [
        ((*SPANS, "item99/abstract1.jpg/text/1"), "item99/abstract1.jpg/text/1: no such unit"),
        (("item01/abstract1.jpg",), "item01/abstract1.jpg: no such unit"),  # a page; its full read is <page>/page
        ((SPANS[0], SPANS[1], SPANS[0]), f"{SPANS[0]}: named twice"),
    ],
)
def test_a_name_that_is_no_unit_or_given_twice_is_refused_and_nothing_written(
    layout: Layout, capsys: pytest.CaptureFixture[str], units: tuple[str, ...], problem: str
) -> None:
    before = (layout.local / DECISIONS_NAME).read_bytes()
    assert _reopen(layout, *units) == 1
    assert f"reopen: refused: {problem}; nothing written" in capsys.readouterr().out
    assert (layout.local / DECISIONS_NAME).read_bytes() == before and _open(layout) == []


def test_a_second_run_of_the_same_command_is_refused(layout: Layout, capsys: pytest.CaptureFixture[str]) -> None:
    assert _reopen(layout, *UNITS) == 0
    before = (layout.local / DECISIONS_NAME).read_bytes()
    assert _reopen(layout, *UNITS) == 1
    assert f"{SPANS[0]}: open already" in capsys.readouterr().out
    assert (layout.local / DECISIONS_NAME).read_bytes() == before


def test_no_comparison_is_refused(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["reopen", SPANS[0], "--local", str(tmp_path)]) == 1
    assert "reopen: refused: run compare and sample first" in capsys.readouterr().out
    assert list(tmp_path.iterdir()) == []


def test_write_refuses_until_each_is_decided_again_and_then_holds_the_new_reading(layout: Layout) -> None:
    _reopen(layout, *UNITS)
    waiting = {unit: f"{unit}: not decided" for unit in SPANS} | {unit: f"{unit}: not read in full" for unit in READS}
    assert sorted(_compose(layout).problems) == sorted(waiting.values())
    again: dict[str, tuple[str, dict[str, str]]] = dict.fromkeys(SPANS, ("fable", {}))
    again[SPANS[4]] = ("typed", {"value": "sigma;"})
    for unit in UNITS:
        choice, fields = again.get(unit) or ("confirmed", {"basis": _state(layout).basis(unit[: -len("/page")]) or ""})
        _decide(layout, unit, choice, **fields)
        del waiting[unit]
        assert sorted(_compose(layout).problems) == sorted(waiting.values())
    composed = _compose(layout)
    reference = composed.files["ds-v2/item01/expected.json"].decode("utf-8")
    assert _text(".").replace("sigma.", "sigma;") in reference and _text("-") not in reference


def test_a_reopened_span_is_red_with_every_choice_and_no_trace_of_its_decision(layout: Layout, app: PageApp) -> None:
    before = _card(app, SPANS[0])
    assert 'class="card done"' in before and COPY["current"] in before and COPY["reopened"] not in before
    _reopen(layout, *UNITS)
    for unit in SPANS:
        card = _card(app, unit)
        assert 'class="card open"' in card and COPY["reopened"] in card and COPY["reopened_note"] in card
        assert COPY["current"] not in card  # the earlier choice is neither shown nor preselected
        assert all(_offers(card, choice) for choice in ("fable", "opus", "typed", "null"))
    assert _post(app, SPANS[0], "fable", app.token)[1]["Location"] == f"/item/item01#{anchor(SPANS[1])}"
    card = _card(app, SPANS[0])
    assert 'class="card done"' in card and COPY["current"] in card and COPY["reopened"] in card
    assert COPY["reopened_note"] not in card  # it is decided: nothing waits


def test_a_reopened_page_is_confirmed_or_corrected_though_the_sample_has_it_not(layout: Layout, app: PageApp) -> None:
    for unit in READS:
        before = _card(app, unit)
        assert before.startswith("<details") and not _offers(before, "confirmed") and _offers(before, "corrected")
    _reopen(layout, *READS)
    for unit in READS:
        card = _card(app, unit)
        assert 'class="card open"' in card and _offers(card, "confirmed") and _offers(card, "corrected")
        assert COPY["reopened"] in card and COPY["reopened_note"] in card
    clean, wrong = READS
    state = _state(layout)
    basis = {unit: state.basis(unit[: -len("/page")]) or "" for unit in READS}
    assert _post(app, clean, "confirmed", app.token, basis=basis[clean])[0] == "303 See Other"
    parts = {"header": "Sentinel Header", "text": f"{TEXT} phi", "keywords": ""}
    assert _post(app, wrong, "corrected", app.token, basis=basis[wrong], **parts)[0] == "303 See Other"
    assert _open(layout) == [] and _compose(layout).problems == ()
    assert COPY["confirmed"] in _card(app, clean) and COPY["corrected"] in _card(app, wrong)


def test_a_correction_is_what_the_card_shows_and_only_a_button_that_says_so_withdraws_it(
    layout: Layout, app: PageApp
) -> None:
    # Found by clicking (S-14 round 1): the card kept the text from before the correction, and a second began from it.
    unit = READS[0]
    _reopen(layout, unit)
    basis = _state(layout).basis("item08/abstract1.jpg") or ""
    assert COPY["confirm"] in _card(app, unit) and COPY["withdraw"] not in _card(app, unit)
    parts = {"header": "Sentinel Header", "text": f"{TEXT} phi", "keywords": ""}
    _post(app, unit, "corrected", app.token, basis=basis, **parts)
    card = _card(app, unit)
    assert "<mark>phi</mark>" in card and f"{TEXT} phi</textarea>" in card  # as `write` takes it, the change marked
    assert COPY["withdraw"] in card and COPY["confirm"] not in card
    assert " phi" in _compose(layout).files["ds-v2/item08/expected.json"].decode("utf-8")
    _post(app, unit, "confirmed", app.token, basis=basis)
    card = _card(app, unit)
    assert "phi" not in card and COPY["confirm"] in card and COPY["withdraw"] not in card
    assert " phi" not in _compose(layout).files["ds-v2/item08/expected.json"].decode("utf-8")


def test_a_confirmed_read_opens_again_when_its_page_changes(layout: Layout) -> None:
    _reopen(layout, READS[0])
    _decide(layout, READS[0], "confirmed", basis=_state(layout).basis("item08/abstract1.jpg") or "")
    assert _open(layout) == []
    _decide(layout, "item08/abstract1.jpg/header", "typed", value="Another Header")
    assert _open(layout) == [READS[0]]


def test_an_agreed_value_reopened_is_no_longer_taken_as_agreed(layout: Layout) -> None:
    header = "item03/abstract1.jpg/header"
    _reopen(layout, header)
    state = _state(layout)
    assert _open(layout) == [header] and state.value(state.units[header]) == (False, None)
    assert state.basis("item03/abstract1.jpg") is None  # nor is its page ready for a full read
    _decide(layout, header, "agreed")
    assert _open(layout) == [] and _state(layout).value(state.units[header]) == (True, "Sentinel Header")


def test_the_overview_lists_what_was_reopened_with_its_state(layout: Layout, app: PageApp) -> None:
    assert COPY["reopened_title"] not in _call(app)[2].decode("utf-8")
    _reopen(layout, *UNITS)
    _post(app, SPANS[0], "opus", app.token)
    html = _call(app)[2].decode("utf-8")
    found = re.search(rf"<h2>{COPY['reopened_title']}</h2>.*?</ul>", html, re.DOTALL)
    assert found is not None
    listed = found.group(0)
    assert re.findall(r'href="([^"]*)"', listed) == [f"/item/{u.split('/')[0]}#{anchor(u)}" for u in sorted(UNITS)]
    assert (listed.count(COPY["open"]), listed.count(COPY["decided"])) == (6, 1)
    assert COPY["review_open"].format(open=6, total=7) in listed


def test_the_closing_line_counts_no_reopened_line_as_a_decision(
    layout: Layout, monkeypatch: pytest.MonkeyPatch
) -> None:
    class Stopped:
        """The server as `serve` uses it, interrupted (Ctrl-C) as soon as it runs."""

        def __enter__(self) -> Stopped:
            return self

        def __exit__(self, *_: object) -> None:
            return None

        def serve_forever(self) -> None:
            raise KeyboardInterrupt

    decided = len(_state(layout).current)
    assert _reopen(layout, *UNITS) == 0
    _decide(layout, SPANS[0], "fable")
    monkeypatch.setattr("evals.ds_v2.page.build_server", lambda app, port: Stopped())
    out = io.StringIO()
    assert serve(layout.local, PORT, out) == 0
    lines = len(read_decisions(layout.local / DECISIONS_NAME)[0])
    assert lines > decided - len(SPANS) + 1  # the 7 `reopened` lines and what they set aside are in the file too
    assert out.getvalue().splitlines()[-1] == (
        f"stopped; {lines} lines in the file, {decided - len(SPANS) + 1} units decided, 6 units open"
    )
