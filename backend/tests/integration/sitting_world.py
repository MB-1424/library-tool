"""The owner's blind sitting for its tests (test_sitting.py, test_sitting_scoring.py): a stubbed blind run of S-15's 11
setups with one error of every kind planted, in an eval/ folder of its own for each test, and the page answered as a
browser answers it. Synthetic photos, references and answers only (R-10)."""

import io
import json
import shutil
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlencode

import pytest
from blind_world import ITEMS, TITLE, Planted, World, quicken, world
from ds_v2_synthetic import EXTRACTION, TEXT
from sitting_synthetic import DASHES, ELEVEN, dashed_drafts
from wsgi_client import PORT, Response, call

from evals.ds_v2.copies import photo_copies
from evals.named import named_plan
from evals.sitting import ANSWERS_NAME, SHOWN_AGAIN
from evals.sitting.answers import read_cards, sha256_of_text
from evals.sitting.cards import YES, Card, chosen
from evals.sitting.gather import gather
from evals.sitting.page import SittingApp

PAGE1, PAGE2 = "abstract1.jpg", "abstract2.jpg"
LOOP = " ".join([TEXT] * 3)
STROKES = DASHES.replace("-", "ـ")
# Of Sonnet's nine runs of item01's page six write its dashes as hyphens and three as strokes; a letter too many in one
# author, every run; a last word dropped in five; one loop. Opus: a wrong year, an invented value, a page in two words.
PLANTED: Planted = {
    ("sonnet", "item01", PAGE1): [{"text": DASHES}] * 6 + [{"text": STROKES}] * 3,
    ("sonnet", "item07", TITLE): [{"author": "Sentinel Authors"}] * 9,
    ("sonnet", "item05", PAGE2): [{"text": "phi chi psi"}] * 5,
    ("sonnet", "item05", PAGE1): [{"text": LOOP}],
    ("opus", "item07", TITLE): [{"date_printed": "2025"}],
    ("opus", "item13", TITLE): [{"college_forms": ["Invented College"]}],
    ("opus", "item07", "abstractEN.jpg"): [{"text": "alpha beta", "header": None}],
}


@dataclass(frozen=True)
class Held:
    """The stubbed run in an eval/ folder of its own, which each test gets a copy of."""

    world: World
    repo: Path

    @property
    def root(self) -> Path:
        return self.repo / "eval"

    @property
    def folder(self) -> Path:
        (folder,) = self.root.joinpath("runs").glob("s15-named-*")
        return folder

    @property
    def raw(self) -> Path:
        return self.folder / "raw"

    def cards(self) -> tuple[Card, ...]:
        return read_cards(self.raw)[1]

    def card(self, where: str) -> Card:
        """The one card of a field ("item07/author"), or of a page and what stands there."""
        (found,) = [card for card in self.cards() if where in (f"{card.item}/{card.where}", *card.readings, card.kind)]
        return found

    def log(self) -> list[dict[str, str]]:
        path = self.raw / ANSWERS_NAME
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def files(self) -> dict[str, bytes]:
        return {p.relative_to(self.repo).as_posix(): p.read_bytes() for p in self.repo.rglob("*") if p.is_file()}


def stored_world(tmp: Path) -> World:
    """The eleven setups' run with PLANTED, finished."""
    found = world(tmp, dashed_drafts())
    with pytest.MonkeyPatch.context() as patch:
        quicken(patch)
        plan = named_plan("S-15", ITEMS, ELEVEN, 3)
        assert found.command(found.layout.dataset / "runs", found.fake(PLANTED), kind=plan).code == 0
    return found


def held_copy(stored: World, tmp: Path, monkeypatch: pytest.MonkeyPatch) -> Held:
    """A copy of it that the real commands take for the repository."""
    quicken(monkeypatch)
    repo = tmp / "repo"
    shutil.copytree(stored.layout.repo, repo)
    for name in ("evals.sitting.__main__.REPO", "evals.decision.__main__.REPO"):
        monkeypatch.setattr(name, repo)
    return Held(stored, repo)


def page_app(held: Held, out: io.StringIO | None = None) -> SittingApp:
    text, cards = read_cards(held.raw)
    copies = photo_copies(held.root / "local" / "ds-v2")
    closed = (held.folder / "run.json").exists
    return SittingApp(cards, sha256_of_text(text), held.raw, copies, PORT, out or io.StringIO(), closed)


def post(app: SittingApp, code: str, answer: str, **headers: str) -> Response:
    form = urlencode({"token": app.token, "card": code, "answer": answer}).encode()
    own = {"HTTP_ORIGIN": f"http://127.0.0.1:{PORT}", "HTTP_SEC_FETCH_SITE": "same-origin"}
    return call(app, "/answer", method="POST", body=form, **own | headers)


def answer_all(held: Held, given: Mapping[str, str] | None = None) -> None:
    """Every card answered through the page: by `given`, else so that nothing changes: ds@v2's own reading of a place,
    and an event an error of the reading."""
    app = page_app(held)
    for case in gather(held.root / "runs", held.root, "S-15", EXTRACTION, SHOWN_AGAIN).cases:
        unchanged = YES if case.own is None else chosen(case.own)
        assert post(app, case.card.code, (given or {}).get(case.card.code, unchanged))[0] == "303 See Other"
