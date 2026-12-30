"""An item's photos (S-20 AC-2, AC-3; CLAUDE_V3 §2, §4.4, §4.8; D-21): what is stored of each kind and what is not, the
four places, and an item that is closed."""

import asyncio
import hashlib
import io
import os
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from database_world import NOW, SHORT
from items_world import (
    BLUE,
    CAMERA,
    COVER,
    GREEN,
    PLACES,
    RED,
    TITLE,
    colour_of,
    files_in,
    files_of,
    items_on,
    photo,
    put,
)
from login_world import rows
from PIL import Image

from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.images import normalize
from libtool.images.errors import ImageError, ImageErrorCode
from libtool.images.normalize import ImageRole, NormalizedImage
from libtool.items.items import ItemError, ItemErrorCode, Items, Place
from libtool.settings import ImageSettings

MARKS = "SELECT id, removed_at IS NOT NULL, purged_at IS NOT NULL FROM item_images ORDER BY id"


class Written:
    """Every file that Python opens to write, anywhere, while a test is `watching`. A hook stays for good, so there is
    one. SQLite opens its own files: the test searches those."""

    def __init__(self) -> None:
        self.files: list[Path] | None = None
        sys.addaudithook(self._seen)

    @contextmanager
    def watching(self) -> Iterator[list[Path]]:
        found: list[Path] = []
        self.files = found
        try:
            yield found
        finally:
            self.files = None

    def _seen(self, event: str, arguments: tuple[Any, ...]) -> None:
        writes = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC
        if self.files is not None and event == "open" and arguments[2] & writes and isinstance(arguments[0], str):
            self.files.append(Path(arguments[0]))


written = Written()


@pytest.mark.parametrize("fmt", ["JPEG", "MPO", "PNG", "WEBP", "HEIF"])
def test_each_kind_is_stored_upright_and_small_with_the_originals_facts_and_no_original(
    tmp_path: Path, fmt: str
) -> None:
    sent = tmp_path / "IMG_0001.jpg"  # HEIC too: iPhones often name it so
    sent.write_bytes(photo(GREEN, fmt))
    original, data_dir = sent.read_bytes(), tmp_path / "data"
    data_dir.mkdir()
    with Image.open(io.BytesIO(original)) as opened:
        assert opened.format == fmt
        assert opened.getexif()[0x010F] == CAMERA
    with items_on(data_dir) as (database, items, item):
        with written.watching() as files:
            stored = put(items, item, TITLE, original)
        assert {path.name for path in files} == files_of(stored) == files_in(data_dir)
        assert {path.parent for path in files} == {data_dir / "images"}
        assert items.item(item).photos == [stored]
        assert rows(database, "SELECT user_id, state, saved_at FROM items") == [(1, "draft", None)]
    kept = [path.read_bytes() for path in data_dir.rglob("*") if path.is_file()]  # the database is closed and whole now
    middle = len(original) // 2
    for part in (original[:64], original[middle : middle + 64], CAMERA.encode()):
        assert part in original
        assert not any(part in data for data in kept)
    assert colour_of(data_dir, stored) == "green"
    assert (stored.role, stored.page, stored.crop_box) == ("title_page", None, None)
    assert (stored.width, stored.height, stored.stored_at) == (600, 800, "2027-03-02T08:00:00Z")
    width_and_height = (600, 800) if fmt == "HEIF" else (800, 600)  # pillow-heif turns a HEIF as it opens it
    facts = (stored.source_format, stored.source_bytes, stored.source_width, stored.source_height)
    assert facts == (fmt, len(original), *width_and_height)
    assert stored.source_sha256 == hashlib.sha256(original).hexdigest()


def test_what_was_cut_from_a_photo_is_kept_as_numbers(tmp_path: Path) -> None:
    table = Image.new("RGB", (900, 1600), (214, 208, 196))
    table.paste((38, 44, 70), (120, 250, 780, 1350))
    data = io.BytesIO()
    table.save(data, "PNG")
    with items_on(tmp_path) as (_, items, item):
        stored = put(items, item, COVER, data.getvalue())
    assert stored.crop_box is not None
    left, top, right, bottom = map(int, stored.crop_box.split(","))
    assert 0 < left < 120 and 0 < top < 250 and 780 < right < 900 and 1350 < bottom < 1600
    assert (stored.width, stored.height) == (right - left, bottom - top)


def test_an_item_has_four_places_and_no_other(tmp_path: Path) -> None:
    page, title = ImageRole.ABSTRACT_PAGE, ImageRole.TITLE_PAGE
    for role, number in ((page, None), (page, 0), (page, 3), (title, 1), (ImageRole.COVER, 0)):
        with pytest.raises(ValueError, match="no such place"):
            Place(role, number)
    with items_on(tmp_path) as (database, items, item):
        stored = [put(items, item, place, photo()) for place in PLACES]
        assert items.item(item).photos == stored
        assert [(photo.role, photo.page) for photo in stored] == [(place.role, place.page) for place in PLACES]
        # The table itself refuses what the program would never write.
        no_place = ("page = 3 WHERE id = 4", "page = NULL WHERE id = 4", "page = 1 WHERE id = 1")
        taken = ("page = 1 WHERE id = 4", "role = 'cover' WHERE id = 1")
        for changes, rule in ((no_place, "CONSTRAINT_CHECK"), (taken, "CONSTRAINT_UNIQUE")):
            for change in changes:
                with pytest.raises(DatabaseError, match=rule), database.writing() as connection:
                    connection.execute(f"UPDATE item_images SET {change}")  # noqa: S608 - this test's own words
        assert items.item(item).photos == stored


def test_a_new_photo_takes_the_place_only_once_it_is_stored(tmp_path: Path) -> None:
    with items_on(tmp_path) as (database, items, item):
        first, cover = put(items, item, TITLE, photo(RED)), put(items, item, COVER, photo(RED))
        with pytest.raises(ImageError) as unreadable:
            put(items, item, TITLE, photo(BLUE)[:2000])
        assert unreadable.value.code is ImageErrorCode.UNREADABLE
        assert items.item(item).photos == [first, cover]
        second = put(items, item, TITLE, photo(GREEN), NOW + timedelta(minutes=5))
        assert items.item(item).photos == [cover, second]
        times = [("2027-03-02T08:00:00Z", "2027-03-02T08:05:00Z")]  # begun, and last changed: a failure is no change
        assert rows(database, "SELECT created_at, changed_at FROM items") == times
        assert rows(database, MARKS) == [(1, 1, 1), (2, 0, 0), (3, 0, 0)]  # its row stays, with what the photo was
    assert files_in(tmp_path) == files_of(cover, second)
    assert [colour_of(tmp_path, stored) for stored in (cover, second)] == ["red", "green"]


def test_of_two_at_once_for_one_place_one_stays(tmp_path: Path) -> None:
    async def both(items: Items, item: int) -> None:
        await asyncio.gather(*(items.add_photo(item, TITLE, photo(colour), NOW) for colour in (RED, BLUE)))

    with items_on(tmp_path) as (database, items, item):
        asyncio.run(both(items, item))
        [left] = items.item(item).photos
        assert sorted(rows(database, MARKS)) == sorted([(left.id, 0, 0), (3 - left.id, 1, 1)])
    assert files_in(tmp_path) == files_of(left)
    assert colour_of(tmp_path, left) in ("red", "blue")


@pytest.mark.parametrize("state", ["extracted", "saved", "discarded"])
@pytest.mark.parametrize("when", ["before", "while the photo is made ready"])
def test_a_closed_item_takes_no_photo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, state: str, when: str) -> None:
    real, opened = normalize.normalize_image, []
    with items_on(tmp_path) as (database, items, item):
        first = put(items, item, TITLE, photo())

        def close() -> None:
            with database.writing() as connection:
                connection.execute("UPDATE items SET state = ?", (state,))

        def meanwhile(data: bytes, role: ImageRole, settings: ImageSettings) -> NormalizedImage:
            opened.append(role)
            close()
            return real(data, role, settings)

        monkeypatch.setattr(normalize, "normalize_image", meanwhile)
        if when == "before":
            close()
        for place in (TITLE, COVER):
            with pytest.raises(ItemError) as refused:
                put(items, item, place, photo(GREEN))
            assert refused.value.code is ItemErrorCode.CLOSED
            assert refused.value.detail == f"the item is {state}; only a draft can be changed"
        assert len(opened) == (when != "before")  # known to be closed, it costs no work
        assert items.item(item).photos == [first]
    assert files_in(tmp_path) == files_of(first)


def test_an_item_that_nobody_has_takes_no_photo(tmp_path: Path) -> None:
    with items_on(tmp_path) as (_, items, item):
        with pytest.raises(ItemError) as refused:
            put(items, item + 1, TITLE, photo())
        assert refused.value.code is ItemErrorCode.NOT_FOUND
        with pytest.raises(DatabaseError, match="FOREIGNKEY"):
            items.begin(77, NOW)  # nor does an account that nobody has get an item
    assert files_in(tmp_path) == set()


def test_a_database_that_another_program_holds_keeps_the_old_photo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """DB_BUSY, once the new files are already written: they go again."""
    with items_on(tmp_path, SHORT) as (database, items, item):
        first = put(items, item, TITLE, photo())
        real, written = items._files.write, []

        def then_held(ready: NormalizedImage) -> str:
            written.append(real(ready))
            assert len(files_in(tmp_path)) == 4
            assert database._turn.acquire(blocking=False)  # as a write of this program that does not end in time
            return written[-1]

        monkeypatch.setattr(items._files, "write", then_held)
        with pytest.raises(DatabaseError) as busy:
            put(items, item, TITLE, photo(GREEN))
        database._turn.release()
        assert busy.value.code is DatabaseErrorCode.BUSY
        assert items.item(item).photos == [first]
    assert files_in(tmp_path) == files_of(first)
