"""A photo that cannot be stored to the end (S-20 AC-4; R-15): the program killed at each step, and each write refused
as on a full disk. A place then holds the old photo or the new one, whole, and the next upload works."""

import errno
import io
import os
import shutil
from itertools import count
from pathlib import Path
from typing import Any

import pytest
from database_world import child, heard
from items_world import BLUE, GREEN, RED, TITLE, colour_of, files_in, files_of, items_on, photo, put

from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.items.items import ItemError, ItemErrorCode


def test_a_program_killed_at_any_step_leaves_the_old_photo_or_the_new_one(tmp_path: Path) -> None:
    ready, sent = tmp_path / "ready", tmp_path / "sent"
    ready.mkdir()
    sent.write_bytes(photo(GREEN))
    with items_on(ready) as (_, items, item):
        put(items, item, TITLE, photo(RED))
    left, without_a_row = [], 0
    for stop_at in count():
        data_dir = tmp_path / str(stop_at)
        shutil.copytree(ready, data_dir)
        with child("store-photo", data_dir, str(sent), str(stop_at)) as process:
            said = heard(process)
            process.kill()
            process.wait()
        if said != "stopped":
            break
        with items_on(data_dir) as (_, items, item):
            [stored] = items.item(item).photos
            left.append(colour_of(data_dir, stored))
            without_a_row += files_in(data_dir) != files_of(stored)
            after = put(items, item, TITLE, photo(BLUE))
            assert items.item(item).photos == [after]
        assert colour_of(data_dir, after) == "blue"
    assert said == f"stored after {len(left)}"
    old = left.count("red")
    assert left == ["red"] * old + ["green"] * (len(left) - old)  # it changes once, by one step
    assert old >= 10 and len(left) - old >= 4  # before the row: the files, twice in halves; after it: the old ones
    assert without_a_row >= 8  # or no kill came between a file and its row, and this would show nothing


class FullDisk:
    """The write number `at` finds the disk full, a file's after its first half. It counts the folder that is made, and
    of each photo's file that it is made, written and brought onto the disk."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, at: int) -> None:
        self.at, self.seen = at, 0
        real_mkdir, real_open, real_fsync, disk = Path.mkdir, Path.open, os.fsync, self

        class File(io.FileIO):
            def write(self, data: Any) -> int:
                if disk.is_full():
                    super().write(data[: len(data) // 2])
                    raise OSError(errno.ENOSPC, "synthetic")
                return super().write(data)

        def made(path: Path, *arguments: Any, **keywords: Any) -> None:
            self.check()
            real_mkdir(path, *arguments, **keywords)

        def opened(path: Path, mode: str = "r", *arguments: Any, **keywords: Any) -> Any:
            if path.suffix != ".jpg" or mode != "wb":
                return real_open(path, mode, *arguments, **keywords)
            self.check()
            return File(path, mode)

        def synced(number: int) -> None:
            self.check()
            real_fsync(number)

        monkeypatch.setattr(Path, "mkdir", made)
        monkeypatch.setattr(Path, "open", opened)
        monkeypatch.setattr(os, "fsync", synced)

    def is_full(self) -> bool:
        self.seen += 1
        return self.seen == self.at + 1

    def check(self) -> None:
        if self.is_full():
            raise OSError(errno.ENOSPC, "synthetic")


def test_a_full_disk_at_any_write_keeps_the_old_photo_and_says_so(tmp_path: Path) -> None:
    with items_on(tmp_path) as (_, items, item):
        first = put(items, item, TITLE, photo(RED))
        for at in range(7):
            with pytest.MonkeyPatch.context() as patch:
                FullDisk(patch, at)
                with pytest.raises(ItemError) as refused:
                    put(items, item, TITLE, photo(GREEN))
            assert refused.value.code is ItemErrorCode.NOT_STORED
            assert refused.value.detail == "the photo's files cannot be written (OSError ENOSPC)"
            assert items.item(item).photos == [first]
            assert files_in(tmp_path) == files_of(first)  # a full disk gets the room back
        with pytest.MonkeyPatch.context() as patch:
            disk = FullDisk(patch, 7)
            after = put(items, item, TITLE, photo(GREEN))
        assert disk.seen == 7  # there was no other write to refuse
        assert items.item(item).photos == [after]


def test_a_database_that_may_not_grow_keeps_the_last_photo_it_has(tmp_path: Path) -> None:
    """SQLite's own limit stands in for a full disk, so the refusal is SQLite's own."""
    with items_on(tmp_path) as (database, items, item):
        database._writer.execute("PRAGMA max_page_count = 1")  # SQLite takes the pages that the file has by now
        last = None
        with pytest.raises(DatabaseError) as full:
            for _ in range(100):  # until its last page is full
                last = put(items, item, TITLE, photo(RED))
        assert (full.value.code, full.value.detail) == (DatabaseErrorCode.ERROR, "SQLITE_FULL")
        assert last is not None and items.item(item).photos == [last]
        assert files_in(tmp_path) == files_of(last)
        database._writer.execute("PRAGMA max_page_count = 1000000")
        after = put(items, item, TITLE, photo(GREEN))
        assert items.item(item).photos == [after]
    assert colour_of(tmp_path, after) == "green"
