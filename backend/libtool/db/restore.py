"""The restore (S-18; CLAUDE_V3.md 4.8): a backup takes the database's place, and the files it replaces are kept.

It may be stopped at any point. The replaced file leaves the name library.db first and the restored one takes it last,
and while there is none the program does not start (`open_database`) and the same command goes on. So no start ever sees
the restored file beside the replaced one's WAL or journal, which SQLite would write over it without a word. The old
files are moved, not copied: that needs no space and works for a file that can no longer be read."""

import sqlite3
from collections.abc import Sequence
from contextlib import closing, suppress
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from libtool.db.backup import copy_whole, is_whole
from libtool.db.connection import connect
from libtool.db.database import DATABASE_FILE
from libtool.db.errors import DatabaseError, DatabaseErrorCode, error_name, is_busy
from libtool.db.instance import InstanceLock
from libtool.db.migrations import checked_version, load_migrations
from libtool.db.waiting import until_free

RESTORING = "library.restoring"  # the backup's checked copy, until it takes the database's name
REPLACING = "replacing"  # the folder of the replaced files while they move into it, ...
REPLACED = "replaced-%Y%m%dT%H%M%S%fZ"  # ... and once all are there; the program never deletes it


@dataclass(frozen=True)
class Restored:
    backup: Path
    records: int
    replaced: Path | None  # None: there was no database


def restore(lock: InstanceLock, places: Sequence[Path], busy_timeout_ms: int, now: datetime) -> Restored:
    """Bring back the first of `places`, all of one backup, that is as it was made; or a DatabaseError that says whether
    anything was changed. The held lock is the proof that the program does not run."""
    if not lock.held:
        raise ValueError("the instance lock is not held")
    backup = _first_whole_one(places, busy_timeout_ms)
    file, new = lock.data_dir / DATABASE_FILE, lock.data_dir / RESTORING
    try:
        records = _checked_copy(backup, new, busy_timeout_ms)
    except (OSError, sqlite3.Error, DatabaseError) as error:
        _tidy(lock.data_dir)
        what = "copied now" if is_busy(error) else "used"
        problem = f"the backup cannot be {what} ({error_name(error)}); nothing was changed"
        raise DatabaseError(_code(error), problem) from error
    try:
        replaced = _put_aside(file, f"{now:{REPLACED}}", busy_timeout_ms)
        until_free(lambda: new.rename(file), busy_timeout_ms)
    except OSError as error:
        _tidy(lock.data_dir)
        now_what = "nothing was changed" if file.exists() else "it is not finished: run the same command again"
        raise DatabaseError(_code(error), f"the files cannot be moved ({error_name(error)}); {now_what}") from error
    return Restored(backup, records, replaced)


def _code(error: Exception) -> DatabaseErrorCode:
    if isinstance(error, DatabaseError):
        return error.code
    return DatabaseErrorCode.BUSY if is_busy(error) else DatabaseErrorCode.ERROR


def _first_whole_one(places: Sequence[Path], busy_timeout_ms: int) -> Path:
    unread = None
    for place in places:
        try:
            if is_whole(place, busy_timeout_ms):
                return place
        except OSError as error:
            unread = error
    if unread:
        raise DatabaseError(_code(unread), f"the backup cannot be read ({error_name(unread)}); nothing was changed")
    what = "is damaged or was renamed" if any(place.exists() for place in places) else "is not there"
    raise DatabaseError(DatabaseErrorCode.UNUSABLE, f"the backup {what}; nothing was changed")


def _tidy(data_dir: Path) -> None:
    with suppress(OSError):
        (data_dir / RESTORING).unlink(missing_ok=True)
    with suppress(OSError):
        (data_dir / REPLACING).rmdir()  # goes only when it is empty


def _checked_copy(backup: Path, new: Path, busy_timeout_ms: int) -> int:
    """The number of its records, once the copy is whole, sound and not from a newer program."""
    copy_whole(backup, new, busy_timeout_ms)
    with closing(connect(new, "ro&immutable=1", busy_timeout_ms)) as copy:
        checked_version(copy, load_migrations())
        return int(copy.execute("SELECT count(*) FROM records").fetchone()[0])


def _put_aside(file: Path, name: str, busy_timeout_ms: int) -> Path | None:
    """Move the database, with the last writes that a crash left in its WAL or its journal, into a folder `name`."""

    def move(source: Path, target: Path) -> None:
        until_free(lambda: source.rename(target), busy_timeout_ms)

    # First what holds no data, since SQLite makes it anew, and what Windows is most likely to refuse.
    until_free(lambda: file.with_name(f"{file.name}-shm").unlink(missing_ok=True), busy_timeout_ms)
    replacing = file.with_name(REPLACING)
    found = [old for end in ("", "-wal", "-journal") if (old := file.with_name(file.name + end)).exists()]
    if any((replacing / old.name).exists() for old in found):
        # A restore was stopped, and since then someone put another file there: two databases, each kept.
        move(replacing, file.with_name(f"{name}-stopped"))
    if not found and not replacing.exists():
        return None
    until_free(lambda: replacing.mkdir(exist_ok=True), busy_timeout_ms)
    for old in found:
        move(old, replacing / old.name)
    move(replacing, file.with_name(name))
    return file.with_name(name)
