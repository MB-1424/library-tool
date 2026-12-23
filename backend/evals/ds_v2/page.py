"""
evals/ds_v2/page.py — `serve`, the comparison page (CLAUDE_V3 §9 S-12, "The page": AC-8): a WSGI app on the standard
library's server (no dependency, R-26), bound to 127.0.0.1 and nothing else, which the owner opens in a browser to
decide every disagreeing and forced unit and to read the sample's pages in full; each choice is appended to
eval/local/ds-v2/decisions.jsonl at once (decisions.py), so the owner can stop the server at any time and go on later.
The bulk acceptance (bulk.py, review.py): /bulk shows the count of class A's open units and saves them on one confirmed
POST; /review is class B's table, whose choices post to /decide like any other.

Before it serves, it checks that the drafts are those the comparison and the sample were made from, and that every photo
copy it shows is the one index.json recorded (the bytes both sessions read). Each request must name the server itself
as its Host (no other name reaches it, so a page elsewhere cannot read it through DNS rebinding); a POST must carry the
form token made at this start and come from this page (no foreign Origin or Sec-Fetch-Site), or nothing is written;
another site may only link to the page (a top-level navigation, which reads nothing), never load anything from it.
Photos are served by unit, the file chosen by the comparison's names, never by a path from the request. Every
response forbids scripts, framing and caching (no value kept in the browser's cache); no request line, value or
traceback is logged, only the saved decision's unit id and choice (R-10).
"""

import datetime
import hashlib
import hmac
import json
import secrets
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any, TextIO
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server
from wsgiref.types import StartResponse, WSGIEnvironment

from evals.ds_v2 import IMAGES, SESSIONS, drafts_sha256, index_path, review, session_dir, views
from evals.ds_v2.bulk import bulk_decisions
from evals.ds_v2.compare import TITLE_PARTS, load_comparison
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

HOST = "127.0.0.1"
DEFAULT_PORT = 8765
STYLE = Path(__file__).with_name("page.css")
MAX_BODY = 256 * 1024
FIELDS = ("token", "unit", "choice", "value", "basis", "back", "header", "text", "keywords", *TITLE_PARTS)
HEADERS = [
    (
        "Content-Security-Policy",
        "default-src 'none'; img-src 'self'; style-src 'self'; form-action 'self'; frame-ancestors 'none'; "
        "base-uri 'none'",
    ),
    ("X-Content-Type-Options", "nosniff"),
    # same-origin, never no-referrer: under no-referrer a browser sends "Origin: null" on the page's own form POSTs,
    # which the origin check refuses (every click in Chrome, [DOC r47]); no other site ever gets a referrer.
    ("Referrer-Policy", "same-origin"),
    ("Cache-Control", "no-store"),
    ("Cross-Origin-Resource-Policy", "same-origin"),
    ("X-Frame-Options", "DENY"),
]
Response = tuple[str, list[tuple[str, str]], bytes]


class PageError(Exception):
    """No comparison or sample yet, drafts changed since, or a photo copy that is not the one index.json recorded."""


class PageApp:
    """The page for the comparison in `local`, answering only as http://127.0.0.1:<port>."""

    def __init__(self, local: Path, port: int, out: TextIO) -> None:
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
        _check_copies(local, self.images)
        self.local, self.port, self.out = local, port, out
        self.origin = f"http://{HOST}:{port}"
        self.token = secrets.token_urlsafe(32)  # made at each start: a form from an earlier run is refused
        self.style = STYLE.read_bytes()

    def state(self) -> tuple[State, dict[str, Any]]:
        decisions, unreadable = read_decisions(self.local / DECISIONS_NAME)
        state = State(self.comparison, self.sha256, decisions, self.sample.pages)
        files = {"path": f"eval/local/ds-v2/{DECISIONS_NAME}", "count": len(decisions), "unreadable": unreadable}
        return state, files

    def __call__(self, environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
        try:
            status, headers, body = self._respond(environ)
        except Exception as error:  # a traceback could quote a value (R-10): its type only
            self.out.write(f"page: an error ({type(error).__name__}); nothing was saved by this request\n")
            status, headers, body = _html("500 Internal Server Error", views.refused_page("internal error"))
        start_response(status, headers + HEADERS)
        return [body]

    def _respond(self, environ: WSGIEnvironment) -> Response:
        refusal = self._refusal(environ)
        if refusal is not None:
            return _html("403 Forbidden", views.refused_page(refusal))
        method, path = environ.get("REQUEST_METHOD", "GET"), environ.get("PATH_INFO", "/")
        if method == "POST" and path == "/decide":
            return self._decide(environ)
        if method == "POST" and path == "/bulk":
            return self._bulk(environ)
        if method != "GET":
            return _html("405 Method Not Allowed", views.refused_page("method not allowed"))
        if path == "/":
            state, files = self.state()
            return _html("200 OK", views.overview(state, files))
        if path == "/style.css":
            return "200 OK", [("Content-Type", "text/css; charset=utf-8")], self.style
        if path.startswith("/item/") and path.removeprefix("/item/") in self.comparison["photos"]:
            state, _ = self.state()
            return _html("200 OK", views.item_page(state, path.removeprefix("/item/"), self.token))
        if path == "/photo":
            return self._photo(environ)
        if path in {"/bulk", "/review"}:
            state, _ = self.state()
            page = views.bulk_page if path == "/bulk" else views.review_page
            return _html("200 OK", page(state, self.token))
        return _html("404 Not Found", views.refused_page("not found"))

    def _refusal(self, environ: WSGIEnvironment) -> str | None:
        if environ.get("HTTP_HOST") != f"{HOST}:{self.port}":
            return f"this page answers as {HOST}:{self.port} only"
        if environ.get("REMOTE_ADDR", HOST) != HOST:
            return "this page answers this computer only"
        site = environ.get("HTTP_SEC_FETCH_SITE", "same-origin")
        if environ.get("REQUEST_METHOD") == "POST":
            if site != "same-origin" or environ.get("HTTP_ORIGIN", self.origin) != self.origin:
                return "a form from another site or origin"
        elif site not in {"same-origin", "none"} and environ.get("HTTP_SEC_FETCH_MODE") != "navigate":
            return "a request from another site"  # a link from elsewhere opens the page; nothing else may load it
        return None

    def _form(self, environ: WSGIEnvironment) -> tuple[dict[str, str], Response | None]:
        """The posted form's known fields, or the refusal: too large, unreadable, or without this start's token."""
        try:
            length = int(environ.get("CONTENT_LENGTH") or 0)
        except ValueError:
            length = -1
        if not 0 < length <= MAX_BODY:
            return {}, _html("413 Content Too Large", views.refused_page("the form is empty or too large"))
        try:
            body = environ["wsgi.input"].read(length).decode("utf-8")
            parsed = parse_qs(body, keep_blank_values=True, max_num_fields=len(FIELDS) + 1)
        except UnicodeDecodeError, ValueError:
            return {}, _html("400 Bad Request", views.refused_page("the form could not be read"))
        fields = {key: values[0] for key, values in parsed.items() if key in FIELDS and values}
        if not hmac.compare_digest(fields.get("token", "").encode(), self.token.encode()):
            return {}, _html(
                "403 Forbidden", views.refused_page("the form's token is not this start's: reload the page")
            )
        return fields, None

    def _decide(self, environ: WSGIEnvironment) -> Response:
        fields, refused = self._form(environ)
        if refused is not None:
            return refused
        state, _ = self.state()
        try:
            decision = state.decide(fields.get("unit", ""), fields.get("choice", ""), fields, _now())
        except DecisionError as error:
            return _html("400 Bad Request", views.refused_page(str(error)))
        append_decision(self.local / DECISIONS_NAME, decision)
        self.out.write(f"saved: {decision.unit} ({decision.choice.split(':')[0]})\n")
        after, _ = self.state()
        if fields.get("back") == review.BACK:
            return "303 See Other", [("Location", review.next_row(after, decision.unit))], b""
        following = after.next_open(decision.unit)
        target = following["id"] if following is not None else decision.unit
        return "303 See Other", [("Location", f"/item/{decision.unit.split('/')[0]}#{anchor(target)}")], b""

    def _bulk(self, environ: WSGIEnvironment) -> Response:
        """Class A's open units, each saved as the drafts' value with its rule, if they are what the page showed."""
        fields, refused = self._form(environ)
        if refused is not None:
            return refused
        state, _ = self.state()
        try:
            decisions = bulk_decisions(state, fields.get("basis", ""), _now())
        except DecisionError as error:
            return _html("400 Bad Request", views.refused_page(str(error)))
        append_decisions(self.local / DECISIONS_NAME, decisions)
        rules = ", ".join(f"{rule} {n}" for rule, n in sorted(Counter(str(d.bulk) for d in decisions).items()))
        self.out.write(f"saved in bulk: {len(decisions)} units ({rules})\n")
        return "303 See Other", [("Location", "/")], b""

    def _photo(self, environ: WSGIEnvironment) -> Response:
        query = parse_qs(environ.get("QUERY_STRING", ""), max_num_fields=4)
        unit = next((u for u in self.comparison["units"] if u["id"] == query.get("unit", [""])[0]), None)
        part, number = query.get("part", ["whole"])[0], query.get("n", ["0"])[0]
        if unit is None or not number.isdigit() or int(number) >= len(unit["photos"]):
            return _html("404 Not Found", views.refused_page("no such photo"))
        name = unit["photos"][int(number)]
        photo = next(p for p in self.comparison["photos"][unit["item"]] if p["name"] == name)
        copy = photo["copies"].get(part)
        if copy is None:
            return _html("404 Not Found", views.refused_page("no such photo"))
        return "200 OK", [("Content-Type", "image/jpeg")], (self.images / unit["item"] / copy).read_bytes()


class _QuietHandler(WSGIRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        """No request line: its path names units, and nothing here may ever log more (R-10)."""


class _Server(WSGIServer):
    def handle_error(self, request: Any, client_address: Any) -> None:
        """A connection that failed outside the app: no traceback (R-10)."""


def build_server(app: PageApp, port: int) -> WSGIServer:
    """The server for `app` on 127.0.0.1 only; no setting or flag binds another address."""
    return make_server(HOST, port, app, server_class=_Server, handler_class=_QuietHandler)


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


def _check_copies(local: Path, images: Path) -> None:
    index = json.loads(index_path(local).read_text(encoding="utf-8"))
    for item, entry in index["items"].items():
        for photo in entry["photos"]:
            for copy in photo["copies"]:
                path = images / item / copy["name"]
                if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != copy["sha256"]:
                    raise PageError(f"{item}/{copy['name']}: the copy is not the one index.json recorded")


def _now() -> str:
    return datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def _html(status: str, page: str) -> Response:
    return status, [("Content-Type", "text/html; charset=utf-8")], page.encode("utf-8")
