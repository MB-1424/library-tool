"""The owner's blind sitting from the stored runs to the last answer (AC-6, AC-7; evals/sitting/), on a stubbed blind
run of S-15's 11 setups and through the real commands: nothing on the page, in its addresses and headers, in the
terminal or in the save log names a model, a setup, a draft or ds@v2's own reading; every answer is kept, a changed one
beside the earlier; and nothing starts on a photo, a card or a run that is not the one it should be. What the answers
settle: test_sitting_scoring.py. Synthetic photos, references and answers only (R-10)."""

import io
import json
import re
import shutil
from collections.abc import Callable, Iterator
from pathlib import Path
from urllib.parse import urlencode

import pytest
from blind_world import ITEMS, TITLE, Planted, World
from sitting_synthetic import ELEVEN
from sitting_world import LOOP, PAGE1, PLANTED, Held, held_copy, page_app, post, stored_world
from wsgi_client import PORT, call

from evals.blind import opened
from evals.decision.__main__ import main as decide
from evals.ds_v2.copies import photo_copies
from evals.named import named_plan
from evals.sitting import ANSWERS_NAME, CARDS_NAME
from evals.sitting.__main__ import main
from evals.sitting.cards import NEITHER, UNSURE, YES
from evals.sitting.page import SittingApp, serve

NAMES = re.compile(
    r"sonnet|opus|fable|haiku|claude|anthropic|\bv1\b|metadata |\beffort|draft|ds.?v2|reference|baseline"
    r"|سونيت|سونت|أوبوس|اوبوس|فيبل|هايكو|كلود|أنثروبيك|مسودة|مسودتان|مرجع|نموذج|نسخة",
    re.I,
)
SAID = (
    r"cards: \d+: \d+ fields, \d+ places in the abstract pages' words, \d+ notes on a whole page"
    r"|places not shown because their readings look alike: \d+"
    r"|saved: card \d\d \((\d+ left|every card is answered)\)"
)
LINE = (
    r'\{"card": "\d\d", "answer": "(reading \d|neither|cannot tell|yes|no)", '
    r'"time": "[\dT:Z-]{20}", "cards": "\w{64}"\}'
)


@pytest.fixture(scope="module")
def stored(tmp_path_factory: pytest.TempPathFactory) -> World:
    return stored_world(tmp_path_factory.mktemp("sitting"))


@pytest.fixture
def held(stored: World, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Held:
    return held_copy(stored, tmp_path, monkeypatch)


def test_the_page_the_terminal_and_the_log_name_no_source(
    held: Held, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    seen: list[str] = []

    def visit(app: SittingApp) -> None:
        """What a person meets in a whole sitting: every page before any answer, after each and at the end."""
        for number, card in enumerate(app.cards):
            seen.extend(_everything(app))
            status, headers, body = post(app, card.code, card.answers[number % len(card.answers)])
            seen.extend([status, repr(headers), body.decode("utf-8")])
        seen.extend(_everything(app))
        for refused in (post(app, "99", YES), call(app, "/card/99"), call(app, "/photo/01/7/whole")):
            seen.extend([refused[0], refused[2].decode("utf-8")])

    monkeypatch.setattr("evals.sitting.__main__.serve", visit)
    assert main(["serve", "--step", "S-15"]) == 0
    said = capsys.readouterr()
    assert said.err == "" and [line for line in said.out.splitlines() if not re.fullmatch(SAID, line)] == []
    assert len(seen) > 300 and not [text for text in (*seen, said.out) if NAMES.search(text)]
    log = (held.raw / ANSWERS_NAME).read_text(encoding="utf-8")
    assert not NAMES.search(log) and len(held.log()) == len(held.cards())
    assert all(re.fullmatch(LINE, line) for line in log.splitlines())  # no reading, nor what an answer means
    # What the file of the cards holds, for whoever opens the seal: the facts of the search, and no card names a source.
    sealed = (held.raw / CARDS_NAME).read_text(encoding="utf-8")
    assert re.fullmatch(r'"[A-Za-z0-9+/]+=*"\n', sealed)
    facts = json.loads(opened(sealed))
    assert not NAMES.search(json.dumps(facts.pop("cards"), ensure_ascii=False))
    assert set(facts) == {"kind", "step", "dataset", "manifest_sha256", "seed", "runs"}


def _everything(app: SittingApp) -> Iterator[str]:
    """Every page the app has, with its status, its address and its headers, and every address that a page holds."""
    addresses = ["/", "/style.css", *(f"/card/{card.code}" for card in app.cards)]
    for address in addresses:
        status, headers, body = call(app, address)
        page = body.decode("utf-8")
        assert status == "200 OK" and "<script" not in page
        yield from (address, repr(headers), page)
        for photo in re.findall(r'src="([^"]+)"', page):
            status, headers, body = call(app, photo)
            assert (status, headers["Content-Type"]) == ("200 OK", "image/jpeg") and body[:2] == b"\xff\xd8"
            yield from (photo, repr(headers))


def test_every_kind_of_place_and_event_stands_on_its_card(held: Held) -> None:
    assert main(["find", "--step", "S-15"]) == 0
    cards = held.cards()
    assert [(card.item, card.kind) for card in cards] == [
        *[("item01", "words")] * 5,
        ("item05", "words"),
        ("item05", "looped"),
        ("item07", "field"),
        ("item07", "field"),
        ("item07", "summarised"),
        ("item13", "field"),
    ]
    spans = [card for card in cards if card.either]
    assert len(spans) == 5 and {tuple(sorted(map(str, card.readings))) for card in spans} == {
        ("أولا - ثانيا -", "أولا. ثانيا."),
        *((f"{word} -", f"{word}.") for word in ("اصطناعي", "أولى", "ثانية", "ثالثة")),
    }
    pages = [call(page_app(held), f"/card/{card.code}")[2].decode("utf-8") for card in cards]
    assert all(('src="/photo/' + card.code + "/0/") in page for card, page in zip(cards, pages, strict=True))
    assert sum("قبلت هنا كل" in page for page in pages) == 5  # what "cannot tell" does on these alone
    before = held.files()
    assert main(["find", "--step", "S-15"]) == 0 and held.files() == before  # found again, the same


def test_an_answer_is_kept_at_once_and_a_changed_one_stands_beside_it(held: Held) -> None:
    main(["find", "--step", "S-15"])
    out = io.StringIO()
    app, author = page_app(held, out), held.card("item07/author")
    for refused in (
        post(app, author.code, "reading 3"),
        post(app, author.code, YES),
        post(app, "12", NEITHER),
        post(app, author.code, NEITHER, HTTP_ORIGIN="http://example.org"),
        call(app, "/answer", method="POST", body=urlencode({"card": author.code, "answer": NEITHER}).encode()),
    ):
        assert refused[0][:3] in ("400", "403")
    assert held.log() == [] and out.getvalue() == ""
    status, headers, _ = post(app, author.code, "reading 1")
    assert (status, headers["Location"]) == ("303 See Other", f"/card/{int(author.code) + 1:02d}")
    first = (held.raw / ANSWERS_NAME).read_bytes()
    assert out.getvalue() == f"saved: card {author.code} (10 left)\n"
    with (held.raw / ANSWERS_NAME).open("ab") as handle:
        handle.write(b'{"card": "0')  # a crash in the middle of a line
    again = page_app(held, out)  # and the page started once more
    post(again, author.code, UNSURE)
    now = (held.raw / ANSWERS_NAME).read_bytes()
    assert now.startswith(first) and [
        line["answer"] for line in map(json.loads, (now.splitlines()[0], now.splitlines()[-1]))
    ] == [
        "reading 1",
        UNSURE,
    ]
    assert again.answers() == {author.code: UNSURE}
    page = call(again, f"/card/{author.code}")[2].decode("utf-8")
    assert page.count("جوابك الآن") == 1 and page.index("جوابك الآن") > page.index("لا أستطيع الحكم")


def test_the_page_goes_on_to_the_next_card_without_an_answer(held: Held) -> None:
    main(["find", "--step", "S-15"])
    app = page_app(held)
    went = [post(app, code, UNSURE)[1]["Location"] for code in ("02", "01", "11", "03")]
    assert went == ["/card/03", "/card/03", "/card/03", "/card/04"]


def test_a_sitting_waits_for_the_runs_still_owed(held: Held, stored: World, capsys: pytest.CaptureFixture[str]) -> None:
    shutil.rmtree(held.root / "runs")
    assert main(["find", "--step", "S-15"]) == 1
    assert capsys.readouterr().out == "find: refused: S-15 has no finished run\n"
    loops: Planted = {("sonnet", "item05", PAGE1): [{"text": LOOP}] * 2}
    assert stored.command(held.root / "runs", stored.fake(loops)).code == 0
    assert main(["find", "--step", "S-15"]) == 1
    owed = "find: refused: S-15 has runs still to be made before the sitting: --plan follow-up\n"
    assert capsys.readouterr().out == owed and not (held.raw / CARDS_NAME).exists()


def test_a_run_stopped_before_its_end_keeps_no_card(
    held: Held, stored: World, capsys: pytest.CaptureFixture[str]
) -> None:
    runs = held.root / "runs"
    shutil.rmtree(runs)
    fake = stored.fake({("opus", "item07", TITLE): [{"date_printed": "2025"}]})
    assert stored.command(runs, fake, cap=stored.worst + 10_000).code == 1  # its cap
    assert stored.command(runs, fake).code == 0  # the same command goes on, in a folder of its own
    stopped, finished = sorted(runs.iterdir())
    assert main(["find", "--step", "S-15"]) == 0
    assert (finished / "raw" / CARDS_NAME).exists() and not (stopped / "raw" / CARDS_NAME).exists()
    capsys.readouterr()
    assert decide(["--step", "S-15"]) == 1 and "6 of 6 cards have no answer" in capsys.readouterr().out


def test_other_cards_than_the_runs_give_and_a_photo_exchanged_are_refused(
    held: Held, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr("evals.sitting.__main__.serve", lambda _: pytest.fail("the page was served"))
    main(["find", "--step", "S-15"])
    cards, copy = held.raw / CARDS_NAME, photo_copies(held.root / "local" / "ds-v2")["item07/inner.jpg"]["whole"]
    kept, photo = cards.read_text(encoding="utf-8"), copy.read_bytes()
    capsys.readouterr()
    copy.write_bytes(photo + b" ")
    assert main(["serve", "--step", "S-15"]) == 1
    assert "refused: item07/inner" in (said := capsys.readouterr().out) and "not the one index.json recorded" in said
    copy.write_bytes(photo)
    cards.write_text(opened(kept).replace("Sentinel Authors", "Sentinel Somebody"), encoding="utf-8")
    assert main(["serve", "--step", "S-15"]) == 1
    assert capsys.readouterr().out == "serve: refused: raw/cards.json holds other cards than the stored runs give\n"


def test_an_error_that_nothing_handled_is_named_by_its_type_alone(
    held: Held, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    main(["find", "--step", "S-15"])
    out = io.StringIO()
    app = page_app(held, out)
    for copies in photo_copies(held.root / "local" / "ds-v2").values():
        for copy in copies.values():
            copy.unlink(missing_ok=True)
    status, _, body = call(app, "/photo/01/0/whole")
    assert status == "500 Internal Server Error" and "item01" not in body.decode("utf-8")
    assert out.getvalue() == "page: an error (FileNotFoundError); nothing was saved by this request\n"

    def broken(*_: object) -> None:
        raise ValueError("Sentinel Author")

    monkeypatch.setattr("evals.sitting.__main__.gather", broken)
    capsys.readouterr()
    assert main(["find", "--step", "S-15"]) == 1
    assert capsys.readouterr().out == "find: stopped by an error (ValueError); nothing more was written\n"


def test_the_count_on_a_scored_run_prints_numbers_alone(
    held: Held, stored: World, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    runs = held.root / "runs"
    plan = named_plan("S-14", ITEMS, ELEVEN, 3)
    assert stored.command(runs, stored.fake(PLANTED), kind=plan).code == 0
    (folder,) = runs.glob("s14-*")
    before = held.files()
    assert main(["count", "--run", folder.name]) == 0
    said = capsys.readouterr().out
    assert held.files() == before and not re.search(r"sonnet|opus|item\d|Sentinel|Invented", said)
    assert "cards: 11: 3 fields, 6 places in the abstract pages' words, 2 notes on a whole page" in said
    assert "on 2 pages, 5 are spans shown whatever is read" in said
    assert "page events by kind: looped 1, translated 0, summarised 1" in said
    assert main(["count", "--run", held.folder.name]) == 1  # sealed: not a run that was scored
    assert "not one that was scored before" in capsys.readouterr().out


def test_the_page_says_where_it_is_served_and_where_it_stopped(held: Held, monkeypatch: pytest.MonkeyPatch) -> None:
    main(["find", "--step", "S-15"])
    out = io.StringIO()
    app = page_app(held, out)
    post(app, "01", UNSURE)
    with (held.raw / ANSWERS_NAME).open("ab") as handle:
        handle.write(b"{\n")

    class Server:
        def __enter__(self) -> Server:
            return self

        def __exit__(self, *_: object) -> None:
            return None

        def serve_forever(self) -> None:
            raise KeyboardInterrupt

    build: Callable[..., Server] = lambda *_: Server()  # noqa: E731
    monkeypatch.setattr("evals.sitting.page.build_server", build)
    serve(app)
    assert out.getvalue().splitlines()[1:] == [
        f"serving the sitting on http://127.0.0.1:{PORT}/ (only this computer; Ctrl-C stops it)",
        f"11 cards, 1 answered; the answers go to eval/runs/{held.folder.name}/raw/answers.jsonl",
        "1 of its lines cannot be read and count as no answer",
        "",
        "stopped; 1 of 11 cards answered",
    ]
