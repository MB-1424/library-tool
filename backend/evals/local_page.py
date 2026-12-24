"""
evals/local_page.py — a page the owner opens in a browser on this computer alone, for the ds@v2 kit's comparison page
(evals/ds_v2/page.py; S-12's AC-8) and S-15's blind sitting (evals/sitting/page.py): a WSGI app on the standard
library's server (no dependency, R-26), bound to 127.0.0.1 and nothing else.

Each request must name the server itself as its Host (no other name reaches it, so a page elsewhere cannot read it
through DNS rebinding); a POST must carry the form token made at this start and come from this page (no foreign Origin
or Sec-Fetch-Site), or nothing is written; another site may only link to the page (a top-level navigation, which reads
nothing), never load anything from it. Every response forbids scripts, framing and caching (no value kept in the
browser's cache); no request line, value or traceback is logged (R-10).
"""

import datetime
import hmac
import secrets
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Any, TextIO
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer, make_server
from wsgiref.types import StartResponse, WSGIEnvironment

HOST = "127.0.0.1"
DEFAULT_PORT = 8765
MAX_BODY = 256 * 1024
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


class LocalApp:
    """An app that answers only as http://127.0.0.1:<port>; a page of its own gives `respond`. `fields` are the form
    fields it takes, `refused_page` a refusal in the page's words."""

    def __init__(
        self, port: int, out: TextIO, style: Path, fields: tuple[str, ...], refused_page: Callable[[str], str]
    ) -> None:
        self.port, self.out = port, out
        self.origin = f"http://{HOST}:{port}"
        self.token = secrets.token_urlsafe(32)  # made at each start: a form from an earlier run is refused
        self.style = style.read_bytes()
        self._fields, self._refused_page = fields, refused_page

    def respond(self, method: str, path: str, environ: WSGIEnvironment) -> Response:
        raise NotImplementedError

    def refused(self, status: str, reason: str) -> Response:
        return html_page(status, self._refused_page(reason))

    def __call__(self, environ: WSGIEnvironment, start_response: StartResponse) -> Iterable[bytes]:
        try:
            status, headers, body = self._respond(environ)
        except Exception as error:  # a traceback could quote a value (R-10): its type only
            self.out.write(f"page: an error ({type(error).__name__}); nothing was saved by this request\n")
            status, headers, body = self.refused("500 Internal Server Error", "internal error")
        start_response(status, headers + HEADERS)
        return [body]

    def form(self, environ: WSGIEnvironment) -> tuple[dict[str, str], Response | None]:
        """The posted form's known fields, or the refusal: too large, unreadable, or without this start's token."""
        try:
            length = int(environ.get("CONTENT_LENGTH") or 0)
        except ValueError:
            length = -1
        if not 0 < length <= MAX_BODY:
            return {}, self.refused("413 Content Too Large", "the form is empty or too large")
        try:
            body = environ["wsgi.input"].read(length).decode("utf-8")
            parsed = parse_qs(body, keep_blank_values=True, max_num_fields=len(self._fields) + 1)
        except UnicodeDecodeError, ValueError:
            return {}, self.refused("400 Bad Request", "the form could not be read")
        fields = {key: values[0] for key, values in parsed.items() if key in self._fields and values}
        if not hmac.compare_digest(fields.get("token", "").encode(), self.token.encode()):
            return {}, self.refused("403 Forbidden", "the form's token is not this start's: reload the page")
        return fields, None

    def _respond(self, environ: WSGIEnvironment) -> Response:
        refusal = self._refusal(environ)
        if refusal is not None:
            return self.refused("403 Forbidden", refusal)
        method, path = environ.get("REQUEST_METHOD", "GET"), environ.get("PATH_INFO", "/")
        if method == "GET" and path == "/style.css":
            return "200 OK", [("Content-Type", "text/css; charset=utf-8")], self.style
        return self.respond(method, path, environ)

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


class _QuietHandler(WSGIRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        """No request line: its path names what is judged, and nothing here may ever log more (R-10)."""


class _Server(WSGIServer):
    def handle_error(self, request: Any, client_address: Any) -> None:
        """A connection that failed outside the app: no traceback (R-10)."""


def build_server(app: LocalApp, port: int) -> WSGIServer:
    """The server for `app` on 127.0.0.1 only; no setting or flag binds another address."""
    return make_server(HOST, port, app, server_class=_Server, handler_class=_QuietHandler)


def html_page(status: str, page: str) -> Response:
    return status, [("Content-Type", "text/html; charset=utf-8")], page.encode("utf-8")


def see(target: str) -> Response:
    """Where the browser goes once a form is saved."""
    return "303 See Other", [("Location", target)], b""


def now() -> str:
    return datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
