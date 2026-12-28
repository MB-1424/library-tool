"""Who may ask at all (S-19 AC-6, AC-7; R-30; CLAUDE_V3 §4.10): a login for every route but the open ones, and a table
of foreign addresses, pages and missing headers. The requests are made by hand here, so that each header is what the
test says and a body that somebody reads is noticed."""

import asyncio
import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest
from app_world import OWN, lines, log_of, settings_for
from fastapi import APIRouter, FastAPI
from login_world import T0, add_account, app_with_logins, begun, logins
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route

from libtool.api.app import create_app
from libtool.api.guards import COOKIE, OPEN

HEADERS = {
    "content-security-policy": "default-src 'self'; frame-ancestors 'none'",
    "referrer-policy": "no-referrer",
}
HOST, PAGE = ("host", OWN), ("x-requested-with", "synthetic page")
UPLOAD = ("content-type", "multipart/form-data; boundary=synthetic")
type Named = tuple[str, str]


@dataclass
class Answer:
    status: int
    headers: dict[str, str]
    body: bytes
    read: int  # how often the app asked for the body

    @property
    def code(self) -> str | None:
        return json.loads(self.body)["error"]["code"] if self.status >= 400 else None


def sent(app: FastAPI, method: str, path: str, *headers: Named) -> Answer:
    told: list[Any] = []
    read = 0

    async def receive() -> dict[str, Any]:
        nonlocal read
        read += 1
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: Any) -> None:
        told.append(message)

    named = [(name.encode(), value.encode()) for name, value in headers]
    scope = {"type": "http", "method": method, "path": path, "headers": named, "query_string": b""}
    asyncio.run(app(scope, receive, send))
    answered = {name.decode(): value.decode() for name, value in told[0]["headers"]}
    return Answer(told[0]["status"], answered, b"".join(part.get("body", b"") for part in told[1:]), read)


# --- AC-6: a login for every route but the open ones ----------------------------------------------------------------

# R-30, word for word, not taken from the code.
OPEN_BY_THE_RULE = (
    "GET /api/health, GET /api/health/ready, GET /api/config/public, GET /api/auth/state, POST /api/auth/login, "
    "POST /api/auth/setup"
)


def _routes(router: Any) -> Iterator[tuple[str, str]]:
    """Every route the app has, those of a router in a router too, whether the schema shows them or not."""
    for route in router.routes:
        inner = getattr(route, "original_router", None) or getattr(route, "app", None)
        if getattr(route, "methods", None):
            yield from ((method, route.path) for method in route.methods)
        elif hasattr(inner, "routes"):
            yield from ((method, getattr(route, "path", "") + path) for method, path in _routes(inner))


def _add_routes(app: FastAPI) -> None:
    """As a later step may add one: at the app, by a router, left out of the schema, or a whole app of its own."""
    router = APIRouter(prefix="/api/synthetic")

    @router.get("/by-router/{number}")
    @app.post("/api/synthetic/at-the-app/{number}")
    @app.get("/api/synthetic/hidden/{number}", include_in_schema=False)
    def answers(number: int) -> int:
        return number

    app.include_router(router)
    mounted = [Route("/{number}", lambda _: PlainTextResponse("1"))]
    app.mount("/api/synthetic/mounted", Starlette(routes=mounted))


def test_every_route_but_the_open_ones_needs_a_login_and_so_does_one_that_is_added(tmp_path: Path) -> None:
    assert {" ".join(route) for route in OPEN} == set(OPEN_BY_THE_RULE.split(", "))
    with app_with_logins(tmp_path) as (app, *_):
        own = set(_routes(app))
        assert {path for _, path in own} == set(app.openapi()["paths"])  # the walk misses none
        _add_routes(app)
        added = set(_routes(app)) - own
        assert {path.split("/")[3] for _, path in added} == {"by-router", "at-the-app", "hidden", "mounted"}
        closed = sorted((own | added) - OPEN)
        assert {("POST", "/api/auth/logout"), ("PATCH", "/api/me"), ("POST", "/api/me/password")} < set(closed)
        for method, path in closed:
            answer = sent(app, method, path.replace("{number}", "1"), HOST, PAGE)
            assert (answer.status, answer.code, answer.read) == (401, "AUTH_REQUIRED", 0), (method, path)
        for method, path in own & OPEN:
            assert sent(app, method, path, HOST, PAGE).code != "AUTH_REQUIRED", (method, path)


def test_with_a_login_a_route_that_is_added_answers_and_with_a_token_of_nobody_it_does_not(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        app = create_app(settings_for(tmp_path), database, lambda: T0)
        _add_routes(app)
        token = begun(sessions, T0)
        paths = [f"/api/synthetic/{name}/1" for name in ("by-router", "hidden", "mounted")]
        for path in paths:
            assert sent(app, "GET", path, HOST, ("cookie", f"other=1; {COOKIE}={token}")).status == 200
        for wrong in (f"{COOKIE}={token}x", f"{COOKIE}=", COOKIE, f"other={token}", f"{COOKIE}=\x00;;=", token):
            answer = sent(app, "GET", paths[0], HOST, ("cookie", wrong))
            assert (answer.status, answer.code) == (401, "AUTH_REQUIRED"), wrong


def test_an_address_that_nobody_has_or_another_method_is_no_way_around(tmp_path: Path) -> None:
    with app_with_logins(tmp_path) as (app, *_):
        for method, path in (
            ("GET", "/api"),
            ("GET", "/api/"),
            ("GET", "/api/none"),
            ("GET", "/api/me/"),
            ("GET", "/api/auth/login"),
            ("HEAD", "/api/health"),
            ("DELETE", "/api/auth/state"),
        ):
            assert sent(app, method, path, HOST, PAGE).status == 401, (method, path)
        for path in ("//api/me", "/API/me", "/apis", "/x/../api/me"):  # none of these is a route's address
            assert sent(app, "GET", path, HOST).code == "NOT_FOUND", path


def test_a_database_that_cannot_be_asked_is_named_and_nobody_is_let_in(tmp_path: Path) -> None:
    with log_of(settings_for(tmp_path)) as console, app_with_logins(tmp_path) as (app, database, _):
        console.truncate(0)
        console.seek(0)
        with database.writing() as connection:
            connection.execute("DROP TABLE sessions")
        answer = sent(app, "PATCH", "/api/me", HOST, PAGE, ("cookie", f"{COOKIE}=synthetic"))
        told = lines(console.getvalue())
    assert (answer.status, answer.code) == (500, "DB_ERROR")
    assert [line["event"] for line in told] == ["the database failed a request", "request"]
    assert {line["fields"]["ref"] for line in told} == {answer.headers["x-request-id"]}


# --- AC-7: foreign addresses, foreign pages, missing headers --------------------------------------------------------

FOREIGN_HOSTS: dict[str, tuple[Named, ...]] = {
    "none": (),
    "empty": (("host", ""),),
    "a name for this machine": (("host", "localhost:8000"),),
    "without the port": (("host", "127.0.0.1"),),
    "another port": (("host", "127.0.0.1:8001"),),
    "a longer port": (("host", "127.0.0.1:80000"),),
    "another loopback address": (("host", OWN.replace("0.0.1", "0.0.2")),),
    "the IPv6 one": (("host", "[::1]:8000"),),
    "a dot at the end": (("host", "127.0.0.1.:8000"),),
    "a foreign name that leads here": (("host", "synthetic.invalid:8000"),),
    "one that begins like ours": (("host", f"{OWN}.synthetic.invalid"),),
    "ours as a user's name": (("host", f"{OWN}@synthetic.invalid"),),
    "ours and another": (HOST, ("host", "synthetic.invalid")),
    "ours twice": (HOST, HOST),
    "ours in the wrong header": (("x-forwarded-host", OWN), ("host", "synthetic.invalid")),
}
FOREIGN_PAGES: dict[str, tuple[Named, ...]] = {
    "no header of ours": (),
    "an empty one": (("x-requested-with", ""),),
    "an upload without it": (UPLOAD,),
    "an upload of a foreign page": (PAGE, UPLOAD, ("origin", "http://synthetic.invalid")),
    "a foreign origin": (PAGE, ("origin", "http://synthetic.invalid")),
    "no origin at all": (PAGE, ("origin", "null")),
    "another port of this machine": (PAGE, ("origin", "http://127.0.0.1:8001")),
    "a name for this machine": (PAGE, ("origin", "http://localhost:8000")),
    "another scheme": (PAGE, ("origin", f"https://{OWN}")),
    "an origin that begins like ours": (PAGE, ("origin", f"http://{OWN}.synthetic.invalid")),
    "ours and a foreign one": (PAGE, ("origin", f"http://{OWN}"), ("origin", "http://synthetic.invalid")),
    "another site": (PAGE, ("sec-fetch-site", "cross-site")),
    "another port, by the browser": (PAGE, ("sec-fetch-site", "same-site")),
    "typed by hand": (PAGE, ("sec-fetch-site", "none")),
    "our origin from another site": (PAGE, ("origin", f"http://{OWN}"), ("sec-fetch-site", "cross-site")),
}
METHODS = ("POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS")
OURS = (("origin", f"http://{OWN}"), ("sec-fetch-site", "same-origin"))


@pytest.fixture
def ran(tmp_path: Path) -> Iterator[tuple[FastAPI, list[str], Any]]:
    """The app, a log of the requests that reached a route, and the console."""
    reached: list[str] = []
    with log_of(settings_for(tmp_path)) as console, app_with_logins(tmp_path) as (app, *_):

        @app.api_route("/synthetic/any", methods=["GET", *METHODS])
        def any_method() -> None:
            reached.append("a route ran")

        console.truncate(0)
        console.seek(0)
        yield app, reached, console


def _is_refused(
    ran: tuple[FastAPI, list[str], Any], method: str, path: str, named: Any, status: int, code: str
) -> None:
    app, reached, console = ran
    before = len(lines(console.getvalue()))
    answer = sent(app, method, path, *named)
    assert (answer.status, answer.code, answer.read, reached) == (status, code, 0, [])
    error = json.loads(answer.body)["error"]
    assert (error["stage"], error["retryable"]) == ("auth", False)
    assert HEADERS.items() <= answer.headers.items()
    ref = answer.headers["x-request-id"]
    assert error["ref"] == ref
    why, line = lines(console.getvalue())[before:]
    assert (why["event"], why["fields"]) == ("a request was refused", {"ref": ref, "code": code})
    assert line["fields"] | {"ms": 0} == {"ref": ref, "method": method, "route": None, "status": status, "ms": 0}


@pytest.mark.parametrize("what", FOREIGN_HOSTS)
def test_a_request_for_another_address_is_refused_whatever_it_asks(
    ran: tuple[FastAPI, list[str], Any], what: str
) -> None:
    paths = (("GET", "/synthetic/any"), ("GET", "/api/health"), ("POST", "/api/auth/login"), ("PATCH", "/api/me"))
    for method, path in paths:
        _is_refused(ran, method, path, (*FOREIGN_HOSTS[what], PAGE, *OURS), 400, "HOST_REJECTED")


@pytest.mark.parametrize("what", FOREIGN_PAGES)
def test_a_request_that_could_change_something_is_refused_from_a_foreign_page(
    ran: tuple[FastAPI, list[str], Any], what: str
) -> None:
    for method in METHODS:
        _is_refused(ran, method, "/synthetic/any", (HOST, *FOREIGN_PAGES[what]), 403, "CSRF_REJECTED")
    for path in ("/api/auth/login", "/api/me/password"):
        _is_refused(ran, "POST", path, (HOST, *FOREIGN_PAGES[what]), 403, "CSRF_REJECTED")


def test_the_programs_own_page_and_a_tool_without_a_browser_are_let_in(ran: tuple[FastAPI, list[str], Any]) -> None:
    app, reached, _ = ran
    for method in METHODS:
        for named in ((HOST, PAGE), (HOST, PAGE, *OURS), (HOST, PAGE, UPLOAD, *OURS)):
            assert sent(app, method, "/synthetic/any", *named).status == 200
    # Reading changes nothing, and without CORS a foreign page cannot see the answer.
    assert sent(app, "GET", "/synthetic/any", HOST, ("origin", "http://synthetic.invalid")).status == 200
    assert len(reached) == 3 * len(METHODS) + 1
