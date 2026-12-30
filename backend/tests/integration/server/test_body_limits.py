"""How much of a request is taken in (S-20 AC-8; CLAUDE_V3 §4.9, §4.10). Here a body is sent in pieces, and the test
counts how many of them the app asks for. At the end the whole program is asked over a real port, where the answer comes
before the upload's end. Nobody waits for a time (the guard, database_world.py)."""

import asyncio
import http.client
import io
import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from itertools import repeat
from pathlib import Path
from typing import Any

import pytest
from app_world import OURS, OWN, Running, lines, log_of, logged, settings_file, settings_for, told_in
from database_world import LIMIT_S, child
from items_world import Page, files_in, page_on, photo
from login_world import NAME, PASSWORD, SHOWN, cookie, rows
from starlette.requests import Request

PIECE = 4_000
MOST = 5 * PIECE  # for this test's photos and for every other body of it
TOO_MANY = 1_000  # pieces: a body that nobody may read to its end


@dataclass
class Answer:
    status: int | None  # none: nothing was sent
    error: tuple[str, str] | None
    read: int  # how many pieces the app took


@contextmanager
def small_page_on(data_dir: Path) -> Iterator[tuple[Page, io.StringIO]]:
    settings = settings_for(data_dir)
    items = settings.items.model_copy(update={"max_photo_bytes": MOST, "max_body_bytes": MOST})
    with log_of(settings) as console, page_on(data_dir, items=items) as page:
        console.truncate(0)
        console.seek(0)
        yield page, console


def sent(page: Page, what: str, pieces: list[bytes], *more: tuple[str, str], goes: bool = False) -> Answer:
    """The pieces one by one. Then the body is at its end, or its sender `goes` without having ended it."""
    method, address = ADDRESSES[what]
    path, _, query = address.format(item=page.item).partition("?")
    told: list[Any] = []
    read = 0

    async def receive() -> dict[str, Any]:
        nonlocal read
        if read == len(pieces):
            return {"type": "http.disconnect"}
        read += 1
        return {"type": "http.request", "body": pieces[read - 1], "more_body": goes or read < len(pieces)}

    async def send(message: Any) -> None:
        told.append(message)

    headers = {"Host": OWN, "Content-Type": "application/json"} | OURS
    named = [(name.lower().encode(), value.encode()) for name, value in (*headers.items(), *more)]
    scope = {"type": "http", "method": method, "path": path, "headers": named, "query_string": query.encode()}
    asyncio.run(page.app(scope, receive, send))
    if not told:
        return Answer(None, None, read)
    error = json.loads(b"".join(part["body"] for part in told[1:])).get("error")
    return Answer(told[0]["status"], error and (error["code"], error["detail"]), read)


ADDRESSES = {
    "a photo": ("POST", "{item}/images?role=title_page"),
    "another body": ("PATCH", "/api/me"),
    "a login": ("POST", "/api/auth/login"),  # the one body that somebody without a login can send
    "a route that looks": ("POST", "/synthetic/looks"),  # the test's own
}
FITS = {
    "a photo": (photo().ljust(MOST, b"\0"), 201),
    "another body": (json.dumps({"display_name": SHOWN}).encode().ljust(MOST), 200),
}
TOO_LARGE = {
    "a photo": (413, ("IMAGE_TOO_LARGE", "the photo is larger than 20,000 bytes")),
    "another body": (422, ("REQUEST_INVALID", "the body is larger than 20,000 bytes")),
    "a login": (422, ("REQUEST_INVALID", "the body is larger than 20,000 bytes")),
}
LENGTHS: dict[str, Callable[[int], list[tuple[str, str]]]] = {  # as the sender names it
    "with its length": lambda length: [("Content-Length", str(length))],
    "without one": lambda _: [],
    "with one too small": lambda _: [("Content-Length", "7")],
    "with one that is no number": lambda _: [("Content-Length", "-1")],
}


def _cut(body: bytes) -> list[bytes]:
    return [body[at : at + PIECE] for at in range(0, len(body), PIECE)]


@pytest.mark.parametrize("length", LENGTHS)
@pytest.mark.parametrize("what", FITS)
def test_a_body_may_reach_the_limit_and_not_pass_it_whatever_length_is_named(
    tmp_path: Path, what: str, length: str
) -> None:
    body, status = FITS[what]
    named = LENGTHS[length]
    with small_page_on(tmp_path) as (page, _):
        login = ("Cookie", page.login["Cookie"])
        assert len(body) == MOST
        assert sent(page, what, _cut(body), login, *named(MOST)) == Answer(status, None, 5)
        before = page.photos(), files_in(tmp_path)
        one_more = sent(page, what, _cut(body + b" "), login, *named(MOST + 1))
        endless = sent(page, what, list(repeat(bytes(PIECE), TOO_MANY)), login, *named(TOO_MANY * PIECE))
        # Known from the length before anything is read, or with the first piece that is too many.
        read = 0 if length == "with its length" else 6
        assert [one_more, endless] == [Answer(*TOO_LARGE[what], read)] * 2
        assert (page.photos(), files_in(tmp_path)) == before


def test_nobody_without_a_login_has_a_body_read_but_for_the_login_itself(tmp_path: Path) -> None:
    pieces = list(repeat(bytes(PIECE), TOO_MANY))
    with small_page_on(tmp_path) as (page, _):
        for what in ("a photo", "another body"):
            answer = sent(page, what, pieces, ("Content-Length", str(TOO_MANY * PIECE)))
            assert (answer.status, answer.read) == (401, 0), what
        assert sent(page, "a login", pieces) == Answer(*TOO_LARGE["a login"], 6)


@pytest.mark.parametrize("pieces", [0, 2])
@pytest.mark.parametrize("what", FITS)
def test_a_browser_that_goes_away_leaves_nothing_and_no_error(tmp_path: Path, what: str, pieces: int) -> None:
    body, status = FITS[what]
    with small_page_on(tmp_path) as (page, console):
        login = ("Cookie", page.login["Cookie"])
        gone = sent(page, what, _cut(body)[:pieces], login, ("Content-Length", str(MOST)), goes=True)
        assert gone == Answer(None, None, pieces)
        [line] = lines(console.getvalue())
        assert (line["level"], line["event"], line["fields"]["status"]) == ("INFO", "request", None)
        assert (page.photos(), files_in(tmp_path)) == ([], set())
        assert rows(page.database, "SELECT count(*) FROM item_images") == [(0,)]
        assert sent(page, what, _cut(body), login).status == status  # and the next one works


def test_a_route_that_has_its_whole_body_learns_itself_that_the_browser_is_gone(tmp_path: Path) -> None:
    """As one that sends its answer over minutes will have to (S-21)."""
    seen: list[tuple[bytes, bool]] = []

    async def looks(request: Request) -> dict[str, str]:
        seen.append((await request.body(), await request.is_disconnected()))
        return {}

    with small_page_on(tmp_path) as (page, _):
        page.app.post("/synthetic/looks")(looks)
        assert sent(page, "a route that looks", [b"one", b"two"]).status == 200
    assert seen == [(b"onetwo", True)]


FILE_NAME, CONTENT = "اسم-ملف synthetic-file-name.jpg", "محتوى-تجريبي synthetic-content"
NAMING = (("Content-Disposition", "attachment; filename=synthetic-file-name.jpg"), ("X-File-Name", FILE_NAME))


def test_no_log_line_and_no_row_holds_a_photos_bytes_or_a_name_that_was_sent(tmp_path: Path) -> None:
    good, text = photo() + CONTENT.encode(), CONTENT.encode() * 20
    with small_page_on(tmp_path) as (page, console):
        login = ("Cookie", page.login["Cookie"])
        seen = [
            sent(page, "a photo", pieces, login, *NAMING).status
            for pieces in ([good], [good[:900] + CONTENT.encode()], [text], [text] * TOO_MANY)
        ]
        assert seen == [201, 422, 415, 413]
        named = page.upload(good, "role=cover", params={"role": "cover", "filename": FILE_NAME, FILE_NAME: "x"})
        assert named.status_code == 201
        kept = str(rows(page.database, "SELECT * FROM items") + rows(page.database, "SELECT * FROM item_images"))
        said = console.getvalue()
    assert len(lines(said)) == 5 + 3  # each request's own line, and why three were refused
    for texts in (said, kept, " ".join(files_in(tmp_path))):
        assert told_in(texts, ("synthetic-file-name", "synthetic-content", *FILE_NAME.split(), *CONTENT.split())) == []
        assert "JFIF" not in texts and "Exif" not in texts


# --- the whole program over a real port ------------------------------------------------------------------------------

MEGABYTE = bytes(1_000_000)


def test_over_a_real_port_the_refusal_comes_before_the_uploads_end_and_the_program_goes_on(tmp_path: Path) -> None:
    """The committed limit, 25 MB, with a length and without one; then the rest is sent all the same, as a browser may
    do, and the same connection takes the next request. At last a sender goes away halfway."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    with child("serve", data_dir, str(settings_file(tmp_path))) as process:
        program = Running(process)
        account = {"username": NAME, "password": PASSWORD, "display_name": SHOWN}
        login = cookie(program.ask("POST", "/api/auth/setup", json=account))
        assert program.ask("POST", "/api/items", login).status_code == 201
        address = program.address.removeprefix("http://")

        def upload(length: str, value: str) -> http.client.HTTPConnection:
            connection = http.client.HTTPConnection(address, timeout=LIMIT_S)
            connection.putrequest("POST", "/api/items/1/images?role=cover")
            for name, text in (OURS | login | {length: value}).items():
                connection.putheader(name, text)
            connection.endheaders()
            return connection

        def chunk(data: bytes) -> bytes:
            return f"{len(data):x}\r\n".encode() + data + b"\r\n"

        for length, value, first, rest in (
            ("Content-Length", "40000000", [MEGABYTE], [MEGABYTE] * 39),
            ("Transfer-Encoding", "chunked", [chunk(MEGABYTE)] * 26, [chunk(MEGABYTE)] * 14 + [b"0\r\n\r\n"]),
        ):
            connection = upload(length, value)
            for piece in first:
                connection.send(piece)
            answer = connection.getresponse()  # and most of the body is not even sent
            code = json.loads(answer.read())["error"]["code"]
            assert (answer.status, code) == (413, "IMAGE_TOO_LARGE"), length
            for piece in rest:
                connection.send(piece)
            connection.request("GET", "/api/health")
            assert connection.getresponse().status == 200, length
            connection.close()
            assert [logged(process, "request")["status"] for _ in range(2)] == [413, 200]

        connection = upload("Content-Length", "20000000")
        connection.send(MEGABYTE)
        connection.close()
        assert logged(process, "request")["status"] is None  # `logged` takes no line above INFO on its way
        assert program.ask("GET", "/api/items/1", login).json()["photos"] == []
        assert files_in(data_dir) == set()
        assert program.ask("POST", "/api/items/1/images?role=cover", login, content=photo()).status_code == 201
