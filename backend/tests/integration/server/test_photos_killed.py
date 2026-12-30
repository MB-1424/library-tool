"""The program killed while it deletes photos, and the whole program killed in the middle of an upload (S-20 AC-11,
AC-12; R-15), each as a second process; then a new start, which ends what was begun and takes the next photo. Each kill
comes after a word from the other side, never after a time (the guard, database_world.py)."""

import shutil
import socket
from datetime import timedelta
from itertools import count
from pathlib import Path
from typing import Any

import pytest
from app_world import OURS, Running, logged, settings_file
from database_world import LIMIT_S, NOW, child, heard, tell
from items_world import (
    BLUE,
    COVER,
    GREEN,
    RED,
    TITLE,
    colour_of,
    files_in,
    files_of,
    items_on,
    left_without_a_row,
    photo,
    put,
)
from login_world import NAME, PASSWORD, SHOWN, cookie, rows

DAYS = timedelta(days=1)
LONG_AGO = NOW - 400 * DAYS
UNFINISHED = "SELECT count(*) FROM item_images WHERE removed_at IS NOT NULL AND purged_at IS NULL"


def test_a_look_killed_at_any_step_leaves_whole_photos_or_none_and_the_next_one_ends_it(tmp_path: Path) -> None:
    ready, over = tmp_path / "ready", NOW + 30 * DAYS
    ready.mkdir()
    with items_on(ready) as (_, items, item):
        stored = [put(items, item, place, photo(RED)) for place in (TITLE, COVER)]
    left_without_a_row(ready, "a" * 32, LONG_AGO)
    has, unfinished = [], 0
    for stop_at in count():
        data_dir = tmp_path / str(stop_at)
        shutil.copytree(ready, data_dir)
        with child("delete-photos", data_dir, str(stop_at), over.isoformat()) as process:
            said = heard(process)
            process.kill()
            process.wait()
        if said != "stopped":
            break
        with items_on(data_dir) as (database, items, item):
            has.append(len(items.item(item).photos))
            for one in items.item(item).photos:
                assert colour_of(data_dir, one) == "red"
            unfinished += rows(database, UNFINISHED) != [(0,)]
            items.delete_due(over)
            assert (items.item(item).photos, rows(database, UNFINISHED)) == ([], [(0,)])
            assert files_in(data_dir) == set()
    assert said == f"done after {len(has)}"
    assert has == sorted(has, reverse=True) and set(has) == {0, len(stored)}  # both at once, by one step
    assert unfinished >= 6  # kills between the mark and the last of the files, or this would show nothing


def test_the_next_start_deletes_what_a_killed_program_left(tmp_path: Path) -> None:
    """The whole program, by its own clock: what is over was over years ago, and the rest is of today."""
    data_dir, file = tmp_path / "data", settings_file(tmp_path)
    data_dir.mkdir()
    with items_on(data_dir) as (database, items, item):
        killed, over = put(items, item, TITLE, photo(RED)), put(items, item, COVER, photo(RED))
        with database.writing() as connection:
            connection.execute("UPDATE items SET changed_at = '2020-01-01T00:00:00Z'")
            connection.execute("UPDATE item_images SET removed_at = '2020-02-01T00:00:00Z' WHERE id = ?", (killed.id,))
    left_without_a_row(data_dir, "a" * 32, LONG_AGO.replace(year=2020))
    fresh = {path.name for end in (".jpg", "-small.jpg") if (path := data_dir / "images" / f"{'b' * 32}{end}")}
    for name in fresh:
        (data_dir / "images" / name).write_bytes(b"synthetic")  # written now, as by a kill a moment ago
    assert files_in(data_dir) > files_of(killed, over) | fresh
    with child("serve", data_dir, str(file)) as process:
        Running(process)
        tell(process, "SIGTERM")  # its end waits for the look that its start has begun
        logged(process, "the program stopped")
        assert process.wait(LIMIT_S) == 0
    assert files_in(data_dir) == fresh
    with items_on(data_dir) as (database, items, item):
        assert (items.item(item).photos, rows(database, UNFINISHED)) == ([], [(0,)])


# --- the whole program over a real port -----------------------------------------------------------------------------


def _begun(program: Running, login: dict[str, str], data: bytes) -> socket.socket:
    """An upload whose head is sent, once the program asks for its body: from then on it is in the middle of it."""
    host, _, port = program.address.removeprefix("http://").rpartition(":")
    head = {"Host": f"{host}:{port}", "Content-Length": str(len(data)), "Expect": "100-continue"} | OURS | login
    connection = socket.create_connection((host, int(port)), timeout=LIMIT_S)
    asked = "".join(f"{name}: {value}\r\n" for name, value in head.items())
    connection.sendall(f"POST /api/items/1/images?role=abstract_page&page=1 HTTP/1.1\r\n{asked}\r\n".encode())
    said = b""
    while not said.endswith(b"\r\n\r\n"):
        said += connection.recv(1)
    assert said.startswith(b"HTTP/1.1 100 ")
    return connection


def _seen(program: Running, login: dict[str, str]) -> list[tuple[Any, bytes, bytes]]:
    """The item's photos as it tells them, each with both its pictures."""
    photos = program.ask("GET", "/api/items/1", login).json()["photos"]
    address = "/api/items/1/images/{}/{}"
    return [
        (one, *(program.ask("GET", address.format(one["id"], which), login).content for which in ("full", "thumb")))
        for one in photos
    ]


@pytest.mark.parametrize("where", ["while it is sent", "in the middle of its file"])
def test_a_killed_program_has_the_photos_it_answered_for_and_takes_the_next_one(tmp_path: Path, where: str) -> None:
    data_dir, file = tmp_path / "data", str(settings_file(tmp_path))
    data_dir.mkdir()
    account, third = {"username": NAME, "password": PASSWORD, "display_name": SHOWN}, photo(BLUE)
    with child("serve", data_dir, file, "5") as process:  # of two files for each photo, the first one of the third
        program = Running(process)
        login = cookie(program.ask("POST", "/api/auth/setup", json=account))
        assert program.ask("POST", "/api/items", login).status_code == 201
        for role, colour in (("title_page", RED), ("cover", GREEN)):
            stored = program.ask("POST", f"/api/items/1/images?role={role}", login, content=photo(colour))
            assert stored.status_code == 201
        before, files = _seen(program, login), files_in(data_dir)
        with _begun(program, login, third) as connection:
            connection.sendall(third[: len(third) // 2])
            if where == "in the middle of its file":
                connection.sendall(third[len(third) // 2 :])
                logged(process, "stopped in a file")
            process.kill()
            process.wait()
    assert (len(before), len(files)) == (2, 4)
    half = files_in(data_dir) - files
    assert len(half) == (where == "in the middle of its file")
    with child("serve", data_dir, file) as process:
        program = Running(process)
        assert _seen(program, login) == before
        address = "/api/items/1/images?role=abstract_page&page=1"
        assert program.ask("POST", address, login, content=third).status_code == 201
        after = _seen(program, login)
        assert (after[:2], len(after)) == (before, 3)
        tell(process, "SIGTERM")
        logged(process, "the program stopped")
        assert process.wait(LIMIT_S) == 0
    assert len(files_in(data_dir)) == 6 + len(half)  # half a file is nobody's photo and waits out its days
    assert half < files_in(data_dir) or not half
