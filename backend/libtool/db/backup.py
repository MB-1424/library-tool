"""The backups (S-18; CLAUDE_V3.md 4.8): one a day and one before each upgrade in DATA_DIR/backups, and a second copy of
each in BACKUP_DIR when that is set.

SQLite itself makes the copy, whole even while the file is in use; it is read back from the disk and compared before
it gets its name. The name holds the UTC time, the kind and the first digits of the file's SHA-256: SQLite's own check
does not see a changed letter, the digits do. An old one is deleted only after a new one is checked and in its place,
and never the new one itself, whatever the clock says; so the newest good one always stays."""

import hashlib
import logging
import os
import re
import shutil
import sqlite3
from collections.abc import Callable
from contextlib import AbstractContextManager, suppress
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from libtool.db.connection import connect
from libtool.db.errors import DatabaseError, error_name
from libtool.db.waiting import until_free
from libtool.server_settings import DatabaseSettings

BACKUPS_FOLDER = "backups"
Kind = Literal["daily", "before-upgrade"]
_TIME = "%Y%m%dT%H%M%S%fZ"  # first in the name, so names sort by age
_NAME = re.compile(r"library-(\d{8}T\d{12}Z)-(daily|before-upgrade)-([0-9a-f]{16})\.db")
_UNFINISHED = "library.partial"  # one name for all, so what a crash leaves is taken away by the next backup
logger = logging.getLogger(__name__)


def backups_in(folder: Path, kind: Kind | None = None) -> list[Path]:
    """The oldest first; none when there is no such folder. A file of any other name is someone else's."""
    names = {path: _NAME.fullmatch(path.name) for path in folder.glob("library-*.db")}
    return sorted(path for path, match in names.items() if match and kind in (None, match[2]))


def made_at(backup: Path) -> datetime:
    return datetime.strptime(backup.name.split("-")[1], _TIME).replace(tzinfo=UTC)


def is_whole(backup: Path) -> bool:
    """Whether the file is there with every byte as it was made, by the digits in its name."""
    match = _NAME.fullmatch(backup.name)
    try:
        return match is not None and _digits(backup) == match[3]
    except OSError:
        return False


def copy_whole(backup: Path, target: Path) -> None:
    """Copy it byte for byte, onto the disk, and read it back; raises OSError."""
    shutil.copyfile(backup, target)
    with target.open("r+b") as file:
        os.fsync(file.fileno())
    if not backup.name.endswith(f"-{_digits(target)}.db"):
        raise OSError("the copy is not the backup")


class Backups:
    """Those of one DATA_DIR. `problem` says why the last one failed or has no second copy, for readiness (round 4)."""

    def __init__(self, data_dir: Path, settings: DatabaseSettings, second: Path | None) -> None:
        self._folder = data_dir / BACKUPS_FOLDER
        self._second = second
        self._kept = {"daily": settings.daily_backups_kept, "before-upgrade": settings.upgrade_backups_kept}
        self._timeout_ms = settings.busy_timeout_ms
        self.problem: str | None = None

    def last(self) -> datetime | None:
        """When the newest one was made, by its name."""
        found = backups_in(self._folder)
        return made_at(found[-1]) if found else None

    def before_upgrade(self, source: sqlite3.Connection) -> Path:
        """Raises OSError or sqlite3.Error: without it no upgrade runs. `source` has begun to read, as `_made` needs."""
        backup = self._made(source, "before-upgrade", datetime.now(UTC))
        self._copy_to_second(backup, "before-upgrade")
        return backup

    def daily(self, reading: Callable[[], AbstractContextManager[sqlite3.Connection]], now: datetime) -> None:
        """The backup of `now`'s day (UTC), unless a good one is there; a missing second copy is made up for each time.
        A failure stops nothing: it is logged and stands in `problem` until a later call succeeds."""
        try:
            days = [path for path in backups_in(self._folder, "daily") if made_at(path).date() == now.date()]
            backup = next((path for path in reversed(days) if is_whole(path)), None)
            if backup is None:
                with reading() as source:
                    if _is_new(source):
                        return
                    backup = self._made(source, "daily", now)
        except (OSError, sqlite3.Error, DatabaseError) as error:
            self.problem = f"the daily backup failed ({error_name(error)})"
            logger.error("the daily backup failed", extra={"error": error_name(error)})
            return
        self.problem = None
        self._copy_to_second(backup, "daily")

    def _made(self, source: sqlite3.Connection, kind: Kind, now: datetime) -> Path:
        """`source` has begun to read: otherwise Python tries again without end while another program holds the file."""
        self._folder.mkdir(exist_ok=True)
        self._clear()
        unfinished = self._folder / _UNFINISHED
        try:
            target = connect(unfinished, "rwc", 0)
            try:
                source.backup(target)
                # Without the mark of a file that uses a WAL. Whoever copies it by hand to the name library.db beside
                # the WAL of a crash is then refused at the start, where SQLite would write the old tables over it.
                target.execute("PRAGMA journal_mode = DELETE")
            finally:
                target.close()
            copy = connect(unfinished, "ro&immutable=1", 0)  # from the disk again, as a restore would read it
            try:
                if copy.execute("PRAGMA quick_check").fetchall() != [("ok",)] or _contents(copy) != _contents(source):
                    raise sqlite3.DatabaseError("the copy is not the database")
            finally:
                copy.close()
            backup = self._folder / f"library-{now:{_TIME}}-{kind}-{_digits(unfinished)}.db"
            until_free(lambda: unfinished.rename(backup), self._timeout_ms)
        except BaseException:
            with suppress(OSError):
                self._clear()
            raise
        self._turn_over(backup, kind)
        return backup

    def _clear(self) -> None:
        for left in self._folder.glob(f"{_UNFINISHED}*"):  # SQLite may have put a journal beside it
            until_free(left.unlink, self._timeout_ms)

    def _turn_over(self, new: Path, kind: Kind) -> None:
        """Keep the new one and the newest others of its kind in its folder, in all as many as the settings say."""
        others = [path for path in backups_in(new.parent, kind) if path.name != new.name]
        for old in others[: max(0, len(others) + 1 - self._kept[kind])]:
            with suppress(OSError):  # in use, on Windows: the next turn takes it
                old.unlink()

    def _copy_to_second(self, backup: Path, kind: Kind) -> None:
        """Byte for byte, so BACKUP_DIR may be on a network share, where SQLite must not open a database. A missing
        BACKUP_DIR is not made: it may be a disk that is not connected."""
        if self._second is None or is_whole(self._second / backup.name):
            return
        unfinished, copy = self._second / _UNFINISHED, self._second / backup.name
        try:
            copy_whole(backup, unfinished)
            until_free(lambda: unfinished.replace(copy), self._timeout_ms)
        except OSError as error:
            self.problem = f"the second copy of a backup failed ({error_name(error)})"
            logger.error("the second copy of a backup failed", extra={"kind": kind, "error": error_name(error)})
            return
        self._turn_over(copy, kind)


def _digits(path: Path) -> str:
    with path.open("rb") as file:
        return hashlib.file_digest(file, "sha256").hexdigest()[:16]


def _is_new(source: sqlite3.Connection) -> bool:
    """Neither an account nor a record: a brand-new database gets no backup (owner, 2026-12-27, decision 2 of
    CLAUDE_V3_HISTORY_2026Q4.md [DOC r70]), and its empty copies push no older one out."""
    query = "SELECT EXISTS (SELECT 1 FROM users) OR EXISTS (SELECT 1 FROM records)"
    return not source.execute(query).fetchone()[0]


def _contents(connection: sqlite3.Connection) -> tuple[object, ...]:
    """The version, every table's text and its number of rows."""
    tables = connection.execute("SELECT name, sql FROM sqlite_schema WHERE type = 'table' ORDER BY name").fetchall()
    quoted = ['"{}"'.format(name.replace('"', '""')) for name, _ in tables]
    rows = [connection.execute(f"SELECT count(*) FROM {name}").fetchone() for name in quoted]  # noqa: S608 - its own tables
    return connection.execute("PRAGMA user_version").fetchone(), tables, rows
