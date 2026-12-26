"""
evals/sitting/page.py — the blind page on this computer alone (evals/local_page.py; the S-15 spec, AC-7), on which the
owner answers each card from its photo; an answer is on the disk before the page moves on, the terminal says "saved"
with the card's code and how many are left, and nothing else is printed or logged.

The app is given the cards and never what their answers mean, so no page, address, header or line of it can tell whose a
reading is or which one ds@v2 holds. A photo is asked for by the card's code, never by a path. Once the run is scored
the page takes no answer any more.
"""

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import TextIO
from wsgiref.types import WSGIEnvironment

from evals.local_page import HOST, LocalApp, Response, build_server, html_page, now, see
from evals.sitting import ANSWERS_NAME
from evals.sitting.answers import Answer, append_answer, read_answers, standing
from evals.sitting.cards import Card
from evals.sitting.views import card_page, overview, refused_page

STYLE = Path(__file__).with_name("page.css")
FIELDS = ("token", "card", "answer")


class SittingApp(LocalApp):
    """The page for `cards`, whose answers go to `raw`; `copies` holds each photo's copies by part, `closed` says
    whether the run has been scored."""

    def __init__(
        self,
        cards: Sequence[Card],
        sha256: str,
        raw: Path,
        copies: Mapping[str, Mapping[str, Path]],
        port: int,
        out: TextIO,
        closed: Callable[[], bool],
    ) -> None:
        super().__init__(port, out, STYLE, FIELDS, refused_page)
        self.cards, self.raw = tuple(cards), raw
        self._sha256, self._copies, self._closed = sha256, copies, closed
        self._place = {card.code: number for number, card in enumerate(self.cards)}

    def answers(self) -> dict[str, str]:
        given = standing(read_answers(self.raw)[0], self._sha256, self.cards)
        return {code: answer.answer for code, answer in given.items()}

    def respond(self, method: str, path: str, environ: WSGIEnvironment) -> Response:
        if method == "POST" and path == "/answer":
            return self._answer(environ)
        if method != "GET":
            return self.refused("405 Method Not Allowed", "method not allowed")
        if path == "/":
            return html_page("200 OK", overview(self.cards, self.answers()))
        where = path.strip("/").split("/")
        if where[0] == "card" and len(where) == 2 and where[1] in self._place:
            number = self._place[where[1]]
            halves = [self._copies[photo].keys() for photo in self.cards[number].photos]
            return html_page("200 OK", card_page(self.cards, number, self.answers(), halves, self.token))
        if where[0] == "photo" and len(where) == 4 and where[1] in self._place:
            return self._photo(self.cards[self._place[where[1]]], where[2], where[3])
        return self.refused("404 Not Found", "not found")

    def _answer(self, environ: WSGIEnvironment) -> Response:
        fields, refused = self.form(environ)
        if refused is not None:
            return refused
        code, answer = fields.get("card", ""), fields.get("answer", "")
        if code not in self._place or answer not in self.cards[self._place[code]].answers:
            return self.refused("400 Bad Request", "no such card, or no such answer on it")
        if self._closed():
            return self.refused("409 Conflict", "the run is scored: the sitting is over")
        append_answer(self.raw, Answer(code, answer, now(), self._sha256))
        given = self.answers()
        left = len(self.cards) - len(given)
        self.out.write(
            f"saved: card {code} ({left} left)\n" if left else f"saved: card {code} (every card is answered)\n"
        )
        self.out.flush()
        after = self._place[code] + 1
        following = [card.code for card in (*self.cards[after:], *self.cards[:after]) if card.code not in given]
        return see(f"/card/{following[0]}" if following else "/")

    def _photo(self, card: Card, number: str, part: str) -> Response:
        if number.isdigit() and int(number) < len(card.photos):
            copy = self._copies[card.photos[int(number)]].get(part)
            if copy is not None:
                return "200 OK", [("Content-Type", "image/jpeg")], copy.read_bytes()
        return self.refused("404 Not Found", "no such photo")


def serve(app: SittingApp) -> None:
    """Until Ctrl-C; raises OSError when the port is taken."""
    with build_server(app, app.port) as server:
        total, where = len(app.cards), app.raw.parent.name
        app.out.write(
            f"serving the sitting on http://{HOST}:{app.port}/ (only this computer; Ctrl-C stops it)\n"
            f"{total} cards, {len(app.answers())} answered; the answers go to eval/runs/{where}/raw/{ANSWERS_NAME}\n"
        )
        if unreadable := read_answers(app.raw)[1]:
            app.out.write(f"{unreadable} of its lines cannot be read and count as no answer\n")
        app.out.flush()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            app.out.write(f"\nstopped; {len(app.answers())} of {total} cards answered\n")
