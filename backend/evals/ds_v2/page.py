"""
evals/ds_v2/page.py — `serve`, the comparison page (CLAUDE_V3 §9 S-12, "The page": AC-8): a page on this computer alone
(evals/local_page.py), which the owner opens in a browser to decide every disagreeing and forced unit and to read the
sample's pages in full; each choice is appended to eval/local/ds-v2/decisions.jsonl at once (decisions.py), so the owner
can stop the server at any time and go on later. The bulk acceptance (bulk.py, review.py): /bulk shows the count of
class A's open units and saves them on one confirmed POST; /review is class B's table, whose choices post to /decide
like any other.

Before it serves, it checks that the drafts are those the comparison and the sample were made from, and that every photo
copy it shows is the one index.json recorded (the bytes both sessions read). Photos are served by unit, the file chosen
by the comparison's names, never by a path from the request. No request line, value or traceback is logged, only the
saved decision's unit id and choice (R-10).
"""

from collections import Counter
from pathlib import Path
from typing import Any, TextIO
from urllib.parse import parse_qs
from wsgiref.types import WSGIEnvironment

from evals.ds_v2 import IMAGES, SESSIONS, drafts_sha256, review, session_dir, views
from evals.ds_v2.bulk import bulk_decisions
from evals.ds_v2.compare import TITLE_PARTS, load_comparison
from evals.ds_v2.copies import CopyError, photo_copies
from evals.ds_v2.decisions import (
    DECISIONS_NAME,
    DecisionError,
    State,
    append_decision,
    append_decisions,
    read_decisions,
)
from evals.ds_v2.markup import anchor
from evals.ds_v2.sample import load_sample
from evals.local_page import HOST, LocalApp, Response, build_server, html_page, now, see

STYLE = Path(__file__).with_name("page.css")
FIELDS = ("token", "unit", "choice", "value", "basis", "back", "header", "text", "keywords", *TITLE_PARTS)


class PageError(Exception):
    """No comparison or sample yet, drafts changed since, or a photo copy that is not the one index.json recorded."""


class PageApp(LocalApp):
    """The page for the comparison in `local`."""

    def __init__(self, local: Path, port: int, out: TextIO) -> None:
        super().__init__(port, out, STYLE, FIELDS, views.refused_page)
        if not (local / "comparison.json").is_file():
            raise PageError("no comparison.json: run compare first")
        self.comparison, self.sha256 = load_comparison(local)
        drafts = {session: drafts_sha256(local, session) for session in SESSIONS}
        if drafts != {session: self.comparison["drafts"][session]["sha256"] for session in SESSIONS}:
            raise PageError("the drafts changed since compare: run compare again")
        if not (local / "sample.json").is_file():
            raise PageError("no sample.json: run sample first")
        self.sample = load_sample(local)
        if self.sample.drafts != drafts:
            raise PageError("sample.json was drawn for other drafts")
        self.images = session_dir(local, SESSIONS[0]) / IMAGES
        try:
            photo_copies(local)
        except CopyError as error:
            raise PageError(str(error)) from None
        self.local = local

    def state(self) -> tuple[State, dict[str, Any]]:
        decisions, unreadable = read_decisions(self.local / DECISIONS_NAME)
        state = State(self.comparison, self.sha256, decisions, self.sample.pages)
        files = {"path": f"eval/local/ds-v2/{DECISIONS_NAME}", "count": len(decisions), "unreadable": unreadable}
        return state, files

    def respond(self, method: str, path: str, environ: WSGIEnvironment) -> Response:
        if method == "POST" and path == "/decide":
            return self._decide(environ)
        if method == "POST" and path == "/bulk":
            return self._bulk(environ)
        if method != "GET":
            return self.refused("405 Method Not Allowed", "method not allowed")
        if path == "/":
            state, files = self.state()
            return html_page("200 OK", views.overview(state, files))
        if path.startswith("/item/") and path.removeprefix("/item/") in self.comparison["photos"]:
            state, _ = self.state()
            return html_page("200 OK", views.item_page(state, path.removeprefix("/item/"), self.token))
        if path == "/photo":
            return self._photo(environ)
        if path in {"/bulk", "/review"}:
            state, _ = self.state()
            page = views.bulk_page if path == "/bulk" else views.review_page
            return html_page("200 OK", page(state, self.token))
        return self.refused("404 Not Found", "not found")

    def _decide(self, environ: WSGIEnvironment) -> Response:
        fields, refused = self.form(environ)
        if refused is not None:
            return refused
        state, _ = self.state()
        try:
            decision = state.decide(fields.get("unit", ""), fields.get("choice", ""), fields, now())
        except DecisionError as error:
            return self.refused("400 Bad Request", str(error))
        append_decision(self.local / DECISIONS_NAME, decision)
        self.out.write(f"saved: {decision.unit} ({decision.choice.split(':')[0]})\n")
        after, _ = self.state()
        if fields.get("back") == review.BACK:
            return see(review.next_row(after, decision.unit))
        following = after.next_open(decision.unit)
        target = following["id"] if following is not None else decision.unit
        return see(f"/item/{decision.unit.split('/')[0]}#{anchor(target)}")

    def _bulk(self, environ: WSGIEnvironment) -> Response:
        """Class A's open units, each saved as the drafts' value with its rule, if they are what the page showed."""
        fields, refused = self.form(environ)
        if refused is not None:
            return refused
        state, _ = self.state()
        try:
            decisions = bulk_decisions(state, fields.get("basis", ""), now())
        except DecisionError as error:
            return self.refused("400 Bad Request", str(error))
        append_decisions(self.local / DECISIONS_NAME, decisions)
        rules = ", ".join(f"{rule} {n}" for rule, n in sorted(Counter(str(d.bulk) for d in decisions).items()))
        self.out.write(f"saved in bulk: {len(decisions)} units ({rules})\n")
        return see("/")

    def _photo(self, environ: WSGIEnvironment) -> Response:
        query = parse_qs(environ.get("QUERY_STRING", ""), max_num_fields=4)
        unit = next((u for u in self.comparison["units"] if u["id"] == query.get("unit", [""])[0]), None)
        part, number = query.get("part", ["whole"])[0], query.get("n", ["0"])[0]
        if unit is None or not number.isdigit() or int(number) >= len(unit["photos"]):
            return self.refused("404 Not Found", "no such photo")
        name = unit["photos"][int(number)]
        photo = next(p for p in self.comparison["photos"][unit["item"]] if p["name"] == name)
        copy = photo["copies"].get(part)
        if copy is None:
            return self.refused("404 Not Found", "no such photo")
        return "200 OK", [("Content-Type", "image/jpeg")], (self.images / unit["item"] / copy).read_bytes()


def serve(local: Path, port: int, out: TextIO) -> int:
    try:
        app = PageApp(local, port, out)
    except PageError as error:
        out.write(f"serve: refused: {error}\n")
        return 1
    with build_server(app, port) as server:
        state, files = app.state()
        open_now = len(state.open_units())
        out.write(
            f"serving the comparison page on http://{HOST}:{port}/ (only this computer; Ctrl-C stops it)\n"
            f"decisions: eval/local/ds-v2/{DECISIONS_NAME} ({files['count']} lines; {open_now} units open)\n"
        )
        out.flush()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            state, files = app.state()
            decided, still = len(state.current), len(state.open_units())
            out.write(f"\nstopped; {files['count']} lines in the file, {decided} units decided, {still} units open\n")
    return 0
