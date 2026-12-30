"""How long photos stay (S-20 AC-10, AC-11; D-21; CLAUDE_V3 §4.4): the days after the save or after the last change,
what the item says of it, and what a look does with files in use, files without a row and files of someone else. The
time is passed in, 30 days at once; nobody waits for it."""

import asyncio
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from app_world import ask, client, lines, log_of, settings_for
from database_world import DAY, LIMIT_S, MAY_BE, NOW, database_file, restored, windows_says_in_use
from items_world import (
    BLUE,
    COVER,
    GREEN,
    RED,
    TITLE,
    Page,
    colour_of,
    error_of,
    files_in,
    files_of,
    items_on,
    left_without_a_row,
    page_on,
    photo,
    put,
    written,
)
from login_world import MINUTE, SECOND, T0, rows

from libtool.db.backup import backups_in
from libtool.items.items import ItemError, Items
from libtool.items.store import PhotoFiles

DAYS = timedelta(days=1)
FACTS = "SELECT id, item_id, role, file_name, sha256, width, source_sha256, source_bytes, stored_at FROM item_images"
MARKS = "SELECT removed_at, purged_at FROM item_images ORDER BY id"


def _text(at: datetime) -> str:
    return f"{at:%Y-%m-%dT%H:%M:%SZ}"


def _look(page: Page, at: datetime) -> None:
    """The program's own look, at that time."""
    page.at(at)
    Items(page.database, page.settings, page.database.data_dir).delete_due(at)


def _days_of(page: Page) -> tuple[int, str | None, str | None]:
    """How many photos the item has, until when, and when their days were over."""
    item = page.ask("GET", page.item).json()
    return len(item["photos"]), item["photos_kept_until"], item["photos_deleted_at"]


def _set(page: Page, change: str) -> None:
    """What a later step's route will do to the item: S-23's save, S-22's extraction."""
    with page.database.writing() as connection:
        connection.execute(f"UPDATE items SET {change} WHERE id = 1")  # noqa: S608 - this test's own words


def test_photos_stay_30_days_after_the_save_and_what_they_were_stays_for_good(tmp_path: Path) -> None:
    saved = T0 + 3 * DAYS
    over = saved + 30 * DAYS
    with log_of(settings_for(tmp_path)) as console, page_on(tmp_path) as page:
        page.upload(photo(RED))
        page.upload(photo(GREEN), "role=cover")
        _set(page, f"state = 'saved', saved_at = '{_text(saved)}', changed_at = '{_text(saved)}'")
        _set(page, f"changed_at = '{_text(saved + 10 * DAYS)}'")  # an edit of the record begins nothing anew
        facts, files = rows(page.database, FACTS), files_in(tmp_path)
        assert len(files) == 4
        _look(page, over - MINUTE)
        assert _days_of(page) == (2, _text(over), None)
        assert page.ask("GET", f"{page.item}/images/1/full").status_code == 200
        assert files_in(tmp_path) == files
        console.truncate(0)
        console.seek(0)
        _look(page, over)
        [told] = lines(console.getvalue())
        assert (told["event"], told["fields"]) == ("photos were deleted", {"photos": 2, "without_a_row": 0})
        assert _days_of(page) == (0, None, _text(over))
        assert files_in(tmp_path) == set()
        for which in ("full", "thumb"):
            gone = error_of(page.ask("GET", f"{page.item}/images/1/{which}"))
            assert gone == (404, "NOT_FOUND", "the item has no such photo")
        assert rows(page.database, FACTS) == facts  # its hashes, its sizes and its times
        assert rows(page.database, MARKS) == [(_text(over), _text(over))] * 2
        console.truncate(0)
        console.seek(0)
        _look(page, over + DAYS)
        assert console.getvalue() == ""  # a look that finds nothing says nothing
        assert rows(page.database, MARKS) == [(_text(over), _text(over))] * 2


@pytest.mark.parametrize("state", ["draft", "extracted"])
def test_without_a_save_they_stay_30_days_after_the_last_change(tmp_path: Path, state: str) -> None:
    second, third = T0 + 20 * DAYS, T0 + 45 * DAYS
    with page_on(tmp_path) as page:
        page.upload(photo(RED))
        other = page.ask("POST", "/api/items").json()["id"]
        assert page.ask("POST", f"/api/items/{other}/images?role=cover", content=photo(BLUE)).status_code == 201
        page.at(second)
        page.upload(photo(GREEN), "role=cover")  # a photo that comes is a change, for all of the item's photos ...
        _look(page, T0 + 30 * DAYS)
        assert page.ask("GET", f"/api/items/{other}").json()["photos"] == []  # nothing changed on this one
        assert _days_of(page) == (2, _text(second + 30 * DAYS), None)
        page.at(third)
        assert page.ask("DELETE", f"{page.item}/images/1").status_code == 200  # ... and one that goes is one too
        _set(page, f"state = '{state}'")
        over = third + 30 * DAYS
        page.at(over - MINUTE)
        assert page.ask("GET", f"{page.item}/images/3/full").status_code == 200  # to look at it is none
        _look(page, over - MINUTE)
        assert _days_of(page) == (1, _text(over), None)
        _look(page, over)
        assert _days_of(page) == (0, None, _text(over))
        assert files_in(tmp_path) == set()
        assert page.ask("GET", page.item).json()["state"] == state  # what was read of it stays


def test_a_draft_whose_photos_are_gone_takes_new_ones_and_their_days_begin(tmp_path: Path) -> None:
    later = T0 + 40 * DAYS
    with page_on(tmp_path) as page:
        page.upload(photo(RED))
        _look(page, later)
        assert _days_of(page) == (0, None, _text(later))
        assert page.upload(photo(GREEN)).status_code == 201
        assert _days_of(page) == (1, _text(later + 30 * DAYS), None)
        _look(page, later + 30 * DAYS - MINUTE)
        assert len(files_in(tmp_path)) == 2


@pytest.mark.parametrize("days", [10, 60])
def test_another_number_of_days_binds_the_photos_that_are_there(tmp_path: Path, days: int) -> None:
    settings = settings_for(tmp_path)
    with page_on(tmp_path) as page:
        page.upload(photo(RED))
        assert _days_of(page) == (1, _text(T0 + 30 * DAYS), None)
        changed = settings.items.model_copy(update={"photos_kept_days": days})
        page.restart(settings.model_copy(update={"items": changed}))
        said = ask(page.app, "GET", "/api/config/public").json()["photo"]["kept_days"]
        over = T0 + said * DAYS
        assert (said, _days_of(page)) == (days, (1, _text(over), None))
        _look(page, over - MINUTE)
        assert _days_of(page) == (1, _text(over), None)
        _look(page, over)
        assert _days_of(page) == (0, None, _text(over))


def test_photos_that_somebody_took_away_are_not_said_to_have_been_over(tmp_path: Path) -> None:
    """Also when an upload that began before the removal is stored after it, and so sets the item's time back."""
    with items_on(tmp_path) as (_, items, item):
        cover = put(items, item, COVER, photo(RED), NOW)
        items.remove_photo(item, cover.id, NOW + 40 * SECOND)
        assert items.item(item).photos_deleted_at is None
        title = put(items, item, TITLE, photo(GREEN), NOW + 10 * SECOND)
        assert items.item(item).changed_at == _text(NOW + 10 * SECOND)
        assert items.item(item).photos_deleted_at is None
        items.discard(item, NOW + 60 * SECOND)
        gone = items.item(item)
        assert (gone.photos, gone.photos_kept_until, gone.photos_deleted_at) == ([], None, None)
        assert files_in(tmp_path).isdisjoint(files_of(cover, title))


# --- what a look leaves, and what it takes along --------------------------------------------------------------------


@pytest.mark.parametrize("end", [".jpg", "-small.jpg"])
def test_a_file_in_use_stays_for_the_next_look_and_holds_up_no_other(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, end: str
) -> None:
    over = NOW + 30 * DAYS
    with log_of(settings_for(tmp_path)) as console, items_on(tmp_path) as (database, items, item):
        title, cover = put(items, item, TITLE, photo(RED)), put(items, item, COVER, photo(GREEN))
        old = left_without_a_row(tmp_path, "a" * 32, NOW)
        tries = windows_says_in_use(monkeypatch, f"{title.file_name}{end}", 1)
        also = windows_says_in_use(monkeypatch, f"{'a' * 32}{end}", 1)
        console.truncate(0)
        console.seek(0)
        items.delete_due(over)
        assert (tries, also) == (["refused"], ["refused"])  # tried once: nobody waits
        assert items.item(item).photos == []  # the item has it no more, whatever becomes of its files
        still = files_in(tmp_path)
        assert {f"{title.file_name}{end}", f"{'a' * 32}{end}"} <= still <= files_of(title) | old
        assert rows(database, MARKS) == [(_text(over), None), (_text(over), _text(over))]
        why = {"photos": 1, "error": f"PermissionError: {MAY_BE}"}
        told = [(line["level"], line["fields"]) for line in lines(console.getvalue())]
        assert told == [("WARNING", why), ("WARNING", why), ("INFO", {"photos": 1, "without_a_row": 0})]
        items.delete_due(over + timedelta(hours=1))
        assert files_in(tmp_path) == set()
        assert rows(database, MARKS)[0] == (_text(over), _text(over + timedelta(hours=1)))
    assert files_of(cover).isdisjoint(still)


def test_a_file_without_a_row_waits_out_its_days_and_a_foreign_one_stays_for_good(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    images = tmp_path / "images"
    with items_on(tmp_path) as (_, items, item):
        items.delete_due(NOW)  # before the first photo there is no folder
        assert not images.exists()
        stored = put(items, item, TITLE, photo(RED))
        written(images / f"{stored.file_name}.jpg", NOW - 400 * DAYS)  # however old: its row keeps it
        waits = left_without_a_row(tmp_path, "b" * 32, NOW)
        written(images / f"{'b' * 32}.jpg", NOW - 400 * DAYS)  # the younger of its two files counts
        half = left_without_a_row(tmp_path, "c" * 32, NOW - 31 * DAYS)
        (images / f"{'c' * 32}.jpg").unlink()
        foreign = {"notes.txt", f"{'d' * 31}.jpg", f"{'D' * 32}.jpg", f"{'d' * 32}.jpeg", f"{'d' * 32}-large.jpg"}
        for name in foreign:
            (images / name).write_bytes(b"synthetic")
            written(images / name, NOW - 400 * DAYS)
        (images / f"{'e' * 32}.jpg").mkdir()
        written(images / f"{'e' * 32}.jpg", NOW - 400 * DAYS)
        foreign.add(f"{'e' * 32}.jpg")
        items.delete_due(NOW + 30 * DAYS - MINUTE)
        assert not half & files_in(tmp_path)
        assert files_in(tmp_path) == files_of(stored) | waits | foreign
        put(items, item, COVER, photo(GREEN), NOW + 29 * DAYS)  # so that the item's own days go on
        items.delete_due(NOW + 30 * DAYS)
        assert files_in(tmp_path) == files_of(*items.item(item).photos) | foreign
        assert len(items.item(item).photos) == 2
    assert "removed photos are left for the next look" not in caplog.messages  # nobody even tried the folder


def test_after_a_restore_a_lost_file_is_told_and_a_newer_photo_waits_so_that_it_can_be_taken_back(
    tmp_path: Path,
) -> None:
    images = tmp_path / "images"
    with items_on(tmp_path) as (database, items, item):
        old = put(items, item, TITLE, photo(RED))
        database.back_up_daily(DAY)
        new = put(items, item, TITLE, photo(GREEN))
        assert files_in(tmp_path) == files_of(new)
        for name in files_of(new):
            written(images / name, NOW)
    [backup] = backups_in(tmp_path / "backups", "daily")
    replaced = restored(tmp_path, backup).replaced
    assert replaced is not None
    with items_on(tmp_path) as (_, items, item):
        assert items.item(item).photos == [old]
        for small in (False, True):
            with pytest.raises(ItemError) as lost:
                items.picture(item, old.id, small=small)
            assert str(lost.value) == "NOT_FOUND: the photo's file is not there"
        items.delete_due(NOW + 30 * DAYS - MINUTE)
        assert files_in(tmp_path) == files_of(new)
    database_file(tmp_path).replace(tmp_path / "the wrong one")
    (replaced / "library.db").replace(database_file(tmp_path))
    with items_on(tmp_path) as (_, items, item):
        assert items.item(item).photos == [new]
        assert colour_of(tmp_path, new) == "green"
    (tmp_path / "the wrong one").replace(database_file(tmp_path))
    with items_on(tmp_path) as (_, items, item):  # nobody took it back: then its days are over like any other's
        items.delete_due(NOW + 30 * DAYS)
        assert files_in(tmp_path) == set()


@contextmanager
def _held_look(monkeypatch: pytest.MonkeyPatch) -> Iterator[tuple[threading.Event, threading.Event]]:
    """A look whose first file does not go before the test says so, as on a disk that takes its time."""
    under_way, go_on = threading.Event(), threading.Event()
    real = PhotoFiles.delete

    def delete(files: PhotoFiles, name: str) -> None:
        under_way.set()
        assert go_on.wait(LIMIT_S)
        real(files, name)

    monkeypatch.setattr(PhotoFiles, "delete", delete)
    try:
        yield under_way, go_on
    finally:
        go_on.set()


def test_the_look_at_the_start_holds_up_neither_the_start_nor_a_request(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def run(page: Page, under_way: threading.Event, go_on: threading.Event) -> Any:
        async with page.app.router.lifespan_context(page.app), client(page.app) as http:
            try:
                assert await asyncio.to_thread(under_way.wait, LIMIT_S)
                shown = (await http.get(page.item, headers=page.login)).json()
                address = f"{page.item}/images?role=cover"
                stored = await http.post(address, headers=page.login, content=photo(GREEN))
                assert len(files_in(tmp_path)) == 4  # so the look was under way all the time
            finally:
                go_on.set()
            return shown, stored.status_code

    with page_on(tmp_path) as page:
        page.upload(photo(RED))
        page.at(T0 + 30 * DAYS)
        with _held_look(monkeypatch) as events:
            shown, status = asyncio.run(run(page, *events))
        assert (shown["photos"], shown["photos_deleted_at"], status) == ([], _text(page.clock.now), 201)
        assert len(files_in(tmp_path)) == 2  # the program's end waited for the look
        assert not (tmp_path / "backups").exists()  # that look is an hour away: the start itself makes the day's
        assert _days_of(page)[0] == 1
