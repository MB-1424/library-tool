"""The app without a port (S-18 AC-10; CLAUDE_V3 §4.9, §4.10, §4.12): the one shape of an error, its reference, the
headers, one log line per request, and that neither an answer nor the log holds a path, a key or a record. The routes
that fail are the tests' own. Who may ask at all is test_guards.py's (S-19)."""

import asyncio
import io
import re
from collections.abc import AsyncIterator, Iterator, MutableMapping
from pathlib import Path
from typing import Annotated, Any

import pytest
from app_world import KEY, OWN, app_on, ask, lines, log_of, settings_for, told_in
from database_world import SHORT
from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict

from libtool.api import middleware
from libtool.db.database import Database
from libtool.db.errors import DatabaseError, DatabaseErrorCode

# Synthetic: what no answer and no log line may show.
FOLDER = "/srv/synthetic folder/library.db"
RECORD = "عنوان رسالة تجريبي"
SECRETS = (KEY, FOLDER, RECORD)
ALL = " | ".join(SECRETS)
HEADERS = {
    "content-security-policy": "default-src 'self'; frame-ancestors 'none'",
    "referrer-policy": "no-referrer",
}


class Thing(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pages: int
    parts: dict[str, int] = {}


def _add_routes(app: FastAPI, database: Database) -> None:
    @app.post("/synthetic/things/{thing}")
    def make(thing: int, body: Thing, limit: int = 3, x_part: Annotated[int, Header()] = 0) -> int:
        return thing + body.pages + limit + x_part

    @app.get("/synthetic/status/{status}")
    def refuses(status: int) -> None:
        raise HTTPException(status, detail=ALL)

    @app.get("/synthetic/busy")
    def writes() -> None:
        with database.writing():
            pass

    @app.get("/synthetic/failing")
    def stores_half() -> None:
        with database.writing() as connection:
            connection.execute("INSERT INTO records (extracted_json) VALUES (?)", (ALL,))

    @app.get("/synthetic/ends")
    def ends() -> None:
        raise DatabaseError(DatabaseErrorCode.UNUSABLE, ALL)

    @app.get("/synthetic/bug")
    def bug() -> None:
        try:
            raise KeyError(ALL)
        except KeyError as error:
            raise RuntimeError(ALL) from error

    @app.get("/synthetic/half")
    async def half() -> StreamingResponse:
        async def parts() -> AsyncIterator[bytes]:
            yield b"half"
            raise RuntimeError(ALL)

        return StreamingResponse(parts())


@pytest.fixture
def world(tmp_path: Path) -> Iterator[tuple[FastAPI, Database, io.StringIO]]:
    with log_of(settings_for(tmp_path)) as console, app_on(tmp_path, SHORT) as (app, database):
        console.truncate(0)
        console.seek(0)
        _add_routes(app, database)
        yield app, database, console


type World = tuple[FastAPI, Database, io.StringIO]


def test_the_app_has_these_routes_and_no_other_address_answers(tmp_path: Path) -> None:
    status = {"/api/health", "/api/health/ready"}
    account = {
        f"/api/{name}" for name in ("auth/state", "auth/setup", "auth/login", "auth/logout", "me", "me/password")
    }
    item = "/api/items/{item_id}"
    photo = f"{item}/images/{{image_id}}"
    items = {"/api/items", item, f"{item}/discard", f"{item}/images", photo, f"{photo}/thumb", f"{photo}/full"}
    with app_on(tmp_path) as (app, _):
        jobs = {"/api/items/{item_id}/extractions", "/api/jobs/{job_id}", "/api/jobs/{job_id}/cancel"}
        assert set(app.openapi()["paths"]) == status | account | items | jobs | {"/api/config/public"}
        assert ask(app, "GET", "/api/health").json() == {"status": "ok"}
        for address in ("/", "/docs", "/redoc", "/openapi.json", "/docs/oauth2-redirect"):
            answer = ask(app, "GET", address)
            assert (answer.status_code, answer.json()["error"]["code"]) == (404, "NOT_FOUND"), address
        for address in ("/api", "/api/health/", "/api/healthz"):  # nobody learns what is there without a login (S-19)
            answer = ask(app, "GET", address)
            assert (answer.status_code, answer.json()["error"]["code"]) == (401, "AUTH_REQUIRED"), address


REQUEST, DATABASE = ("request", False), ("database", False)
REFUSED: list[tuple[str, str, int, str, tuple[str | None, bool], str | None]] = [
    ("GET", "/none", 404, "NOT_FOUND", REQUEST, "there is nothing at this address"),
    ("POST", "/synthetic/bug", 405, "METHOD_NOT_ALLOWED", REQUEST, "this address does not take this method"),
    ("GET", "/synthetic/status/403", 403, "FORBIDDEN", REQUEST, "this account may not do that"),
    ("GET", "/synthetic/status/404", 404, "NOT_FOUND", REQUEST, "there is nothing at this address"),
    (
        "GET",
        "/synthetic/status/428",
        428,
        "PRECONDITION_REQUIRED",
        REQUEST,
        "the request must name the version it changes (If-Match)",
    ),
    ("GET", "/synthetic/status/400", 422, "REQUEST_INVALID", REQUEST, "the request cannot be read"),
    ("GET", "/synthetic/status/x", 422, "REQUEST_INVALID", REQUEST, "path.status: int_parsing"),
    ("GET", "/synthetic/failing", 500, "DB_ERROR", DATABASE, "the database reported an error"),
    ("GET", "/synthetic/ends", 500, "INTERNAL", (None, False), None),
    ("GET", "/synthetic/status/503", 500, "INTERNAL", (None, False), None),
    ("GET", "/synthetic/bug", 500, "INTERNAL", (None, False), None),
]


@pytest.mark.parametrize(("method", "address", "status", "code", "kind", "detail"), REFUSED)
def test_every_error_has_the_one_shape_the_headers_and_its_reference_in_the_log(
    world: World, method: str, address: str, status: int, code: str, kind: tuple[str | None, bool], detail: str | None
) -> None:
    app, _, console = world
    answer = ask(app, method, address)
    _is_the_envelope(answer, status, code, kind, detail)
    assert answer.headers.get("allow") == ("GET" if status == 405 else None)
    told = lines(console.getvalue())
    assert {line["fields"]["ref"] for line in told} == {answer.headers["x-request-id"]}
    assert [line["fields"]["status"] for line in told if line["event"] == "request"] == [status]
    assert len(told) == (2 if status == 500 else 1)  # a failure of ours says in one more line what it was


def _is_the_envelope(answer: Any, status: int, code: str, kind: tuple[str | None, bool], detail: str | None) -> None:
    ref = answer.headers["x-request-id"]
    assert re.fullmatch("[0-9a-f]{12}", ref)
    stage, retryable = kind
    error = {"code": code, "stage": stage, "retryable": retryable, "ref": ref, "detail": detail}
    assert (answer.status_code, answer.json()) == (status, {"error": error})
    assert HEADERS.items() <= dict(answer.headers).items()


def test_a_busy_database_is_an_answer_that_may_be_tried_again(world: World) -> None:
    app, database, console = world
    with database.writing():  # held until the answer has come
        answer = ask(app, "GET", "/synthetic/busy")
    _is_the_envelope(answer, 503, "DB_BUSY", ("database", True), "the database is in use; try again in a moment")
    [why, _] = lines(console.getvalue())
    assert why["fields"] == {
        "ref": answer.headers["x-request-id"],
        "code": "DB_BUSY",
        "detail": "another write of this program did not end in time",
    }
    assert ask(app, "GET", "/synthetic/busy").status_code == 200


def test_a_request_that_does_not_fit_is_told_by_the_names_of_its_fields(world: World) -> None:
    app, *_ = world
    parts = {"cover": "x", KEY: "x", RECORD: "x", "a" * 41: "x"}
    answer = ask(
        app,
        "POST",
        "/synthetic/things/x",
        params={"limit": ALL},
        headers={"x-part": KEY},
        json={"parts": parts, KEY: 1, "unknown": 1},
    )
    assert answer.status_code == 422
    assert sorted(answer.json()["error"]["detail"].split("; ")) == [
        "body.?: extra_forbidden",
        "body.?: extra_forbidden",
        "body.pages: missing",
        *["body.parts.?: int_parsing"] * 3,
        "body.parts.cover: int_parsing",
        "header.x-part: int_parsing",
        "path.thing: int_parsing",
        "query.limit: int_parsing",
    ]
    many = ask(app, "POST", "/synthetic/things/1", json={"pages": 1, "parts": {f"part_{n}": "x" for n in range(50)}})
    assert len(many.json()["error"]["detail"].split("; ")) == 20
    assert ask(app, "POST", "/synthetic/things/1", json={"pages": 1}).json() == 5


ASKED: dict[str, tuple[str, str, dict[str, Any]]] = {
    "in an error and its cause": ("GET", "/synthetic/bug", {}),
    "in a refusal's own text": ("GET", "/synthetic/status/403", {}),
    "in a record the database refuses": ("GET", "/synthetic/failing", {}),
    "in an error of the start": ("GET", "/synthetic/ends", {}),
    "in an address nobody has": ("GET", f"/none/{ALL}", {}),
    "in an address's part": ("GET", f"/synthetic/status/{ALL}", {}),
    "in a query": ("GET", "/api/health", {"params": {"q": ALL, ALL: "q"}}),
    "in a query that does not fit": ("POST", "/synthetic/things/1", {"params": {"limit": ALL}, "json": {"pages": 1}}),
    "in a body's values": ("POST", "/synthetic/things/1", {"json": {"pages": ALL, "parts": ALL}}),
    "in a body's names": ("POST", "/synthetic/things/1", {"json": {ALL: 1, KEY: 1, "parts": {ALL: "x", FOLDER: "x"}}}),
    "in a body that is no JSON": ("POST", "/synthetic/things/1", {"content": ALL.encode()}),
    "in headers": ("GET", "/none", {"headers": {"X-Request-ID": KEY, "Cookie": KEY, "Authorization": KEY}}),
}


@pytest.mark.parametrize("where", ASKED)
def test_no_answer_and_no_log_line_holds_a_path_a_key_or_a_record(world: World, where: str) -> None:
    app, _, console = world
    method, address, more = ASKED[where]
    answer = ask(app, method, address, **more)
    _holds_nothing(f"{answer.headers} {answer.text}")
    _holds_nothing(console.getvalue())
    assert len(lines(console.getvalue())) >= 1


def _holds_nothing(said: str) -> None:
    assert told_in(said, (*SECRETS, "Traceback")) == []


def test_one_line_tells_a_request_by_its_pattern_and_never_by_its_address(
    world: World, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, _, console = world
    clock = iter([10.0, 10.25, 20.0, 20.5, 30.0, 30.75])
    monkeypatch.setattr(middleware, "perf_counter", lambda: next(clock))
    ask(app, "GET", "/api/health?secret=1")
    ask(app, "POST", "/synthetic/things/7?limit=9", json={"pages": 1})
    ask(app, "GET", "/synthetic/none")
    told = lines(console.getvalue())
    assert [line["event"] for line in told] == ["request"] * 3
    seen = [(line["fields"]["method"], line["fields"]["route"], line["fields"]["status"]) for line in told]
    assert seen == [("GET", "/api/health", 200), ("POST", "/synthetic/things/{thing}", 200), ("GET", None, 404)]
    assert all(set(line["fields"]) == {"ref", "method", "route", "status", "ms"} for line in told)
    assert [line["fields"]["ms"] for line in told] == [250.0, 500.0, 750.0]
    assert len({line["fields"]["ref"] for line in told}) == 3


def test_an_answer_that_fails_halfway_is_cut_off_and_logged(world: World) -> None:
    app, _, console = world
    sent: list[MutableMapping[str, Any]] = []

    async def receive() -> MutableMapping[str, Any]:
        await asyncio.Event().wait()  # the browser stays
        return {}

    async def send(message: MutableMapping[str, Any]) -> None:
        sent.append(message)

    named = [(b"host", OWN.encode())]
    scope = {"type": "http", "method": "GET", "path": "/synthetic/half", "headers": named, "query_string": b""}
    asyncio.run(app(scope, receive, send))
    assert [message["type"] for message in sent] == ["http.response.start", "http.response.body"]
    assert sent[1] == {"type": "http.response.body", "body": b"half", "more_body": True}  # and no end: uvicorn cuts it
    [line, why] = lines(console.getvalue())
    assert line["fields"]["status"] == 200
    assert (why["fields"]["code"], why["fields"]["ref"]) == ("INTERNAL", line["fields"]["ref"])
    assert [one["error"] for one in why["fields"]["fault"]][-1] == "RuntimeError"
    assert " parts" in why["fields"]["fault"][-1]["at"][-1]
    _holds_nothing(console.getvalue())


def test_no_other_site_is_let_in_and_nothing_is_reported_outside(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("FASTAPI_OTEL_AUTO_CONFIGURE", "true")
    foreign = {"Origin": "http://synthetic.invalid", "Access-Control-Request-Method": "GET"}
    with app_on(tmp_path) as (app, _):
        for method, status in (("GET", 200), ("OPTIONS", 403)):
            answer = ask(app, method, "/api/health", headers=foreign)
            assert answer.status_code == status
            assert not [name for name in answer.headers if name.startswith("access-control-")]
        reports = {kind for kind, on in app._telemetry.items() if on}
        assert reports == set()
