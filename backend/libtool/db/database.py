"""The open database (S-18; CLAUDE_V3.md 4.8): one connection writes, behind one lock and as long as the app runs, and
every other one only reads.

Why one: SQLite up to 3.51.2 has a bug that can, rarely, damage a WAL file when two connections write or checkpoint at
the same instant, and Python 3.14 brings 3.50.4 (decision 1 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r66]). All of it blocks,
so async code calls it in a worker thread (R-32)."""

import logging
import os
import sqlite3
import threading
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from libtool.db.backup import BACKUPS_FOLDER, Backups, backups_in
from libtool.db.connection import connect
from libtool.db.errors import DatabaseError, DatabaseErrorCode, coded, error_name
from libtool.db.instance import InstanceLock
from libtool.db.migrations import Migration, checked_version, load_migrations, upgrade
from libtool.db.waiting import is_in_use, until_free
from libtool.server_settings import V2_DATA, DatabaseSettings

DATABASE_FILE = "library.db"  # V2's name for it: a V2 file is copied into DATA_DIR as it is
_LOGINS_SINCE = 3  # the migration that makes the table `sessions`
logger = logging.getLogger(__name__)


class Database:
    def __init__(
        self, path: Path, writer: sqlite3.Connection, busy_timeout_ms: int, backups: Backups, version: int
    ) -> None:
        self.backups = backups
        self._version = version
        self.data_dir = path.parent
        self._path = path
        self._writer = writer
        self._turn = threading.Lock()
        self._busy_timeout_ms = busy_timeout_ms

    @contextmanager
    def writing(self) -> Iterator[sqlite3.Connection]:
        """One short write: everything inside is stored together at its end, or nothing when it raises. DB_BUSY when no
        turn comes within `busy_timeout_ms`; one write inside another gets none."""
        if not self._turn.acquire(timeout=self._busy_timeout_ms / 1000):
            raise DatabaseError(DatabaseErrorCode.BUSY, "another write of this program did not end in time")
        try:
            with coded(DatabaseErrorCode.ERROR):
                self._writer.execute("BEGIN IMMEDIATE")
                try:
                    yield self._writer
                    self._writer.execute("COMMIT")
                except BaseException:
                    if self._writer.in_transaction:
                        self._writer.execute("ROLLBACK")
                    raise
        finally:
            self._turn.release()

    @contextmanager
    def reading(self) -> Iterator[sqlite3.Connection]:
        """A connection of its own that cannot write and sees one state of the file throughout; no write holds it up."""
        with coded(DatabaseErrorCode.ERROR):
            connection = connect(self._path, "ro", self._busy_timeout_ms)
            try:
                connection.execute("BEGIN")
                yield connection
            finally:
                connection.close()

    def is_current(self) -> bool:
        """Whether the file, read anew from the disk, still has the version that this program brought it to."""
        with self.reading() as connection:
            return bool(connection.execute("PRAGMA user_version").fetchone() == (self._version,))

    def back_up_daily(self, now: datetime) -> None:
        """Today's backup (`now` in UTC), unless it is there: at the start and then again and again as long as the app
        runs. It holds up no write and never raises for a disk or a database that fails: `backups.problem` says so."""
        self.backups.daily(self.reading, now)

    def close(self) -> None:
        """After the write that is under way, if any."""
        with self._turn:
            self._writer.close()


def open_database(
    lock: InstanceLock,
    settings: DatabaseSettings,
    migrations: Sequence[Migration] | None = None,
    backup_dir: Path | None = None,
) -> Database:
    """The database in the locked DATA_DIR, checked and upgraded, or a DatabaseError. A file that is refused keeps every
    byte; one that is missing is made, unless a backup or a stopped restore says that there was one."""
    if not lock.held:
        raise ValueError("the instance lock is not held")
    path = lock.data_dir / DATABASE_FILE
    _refuse_to_begin_anew(path, backup_dir)
    _refuse_what_is_not_ours(path, settings.busy_timeout_ms)
    backups = Backups(lock.data_dir, settings, backup_dir)
    known = load_migrations() if migrations is None else migrations
    with coded(DatabaseErrorCode.UNUSABLE, "the file cannot be used"):
        connection = connect(path, "rwc", settings.busy_timeout_ms)
        try:
            version = checked_version(connection, known)  # nothing has changed the file yet
            if version != known[-1].number:
                backup = upgrade(connection, version, known, lambda: backups.before_upgrade(connection))
                names = {"from_version": version, "to_version": known[-1].number, "backup": backup and backup.name}
                logger.info("the database was brought to this version", extra=names)  # from None: a new file
            if (version or 0) >= _LOGINS_SINCE:
                _end_the_logins_of_a_restored_file(connection)
            connection.setconfig(sqlite3.SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE, False)
            mode = connection.execute("PRAGMA journal_mode = WAL").fetchone()[0]
            if mode != "wal":
                raise DatabaseError(DatabaseErrorCode.UNUSABLE, f"its disk cannot use WAL, only {mode}")
            # Opens the WAL, before any reader does: the last one to use it then is the writer, who takes it away.
            connection.execute("SELECT count(*) FROM sqlite_schema").fetchone()
        except BaseException:
            connection.close()
            raise
    return Database(path, connection, settings.busy_timeout_ms, backups, known[-1].number)


def _end_the_logins_of_a_restored_file(connection: sqlite3.Connection) -> None:
    """A backup holds the logins of its time, and some have ended since: by hand, or by a new password (S-19 AC-4).

    A file without the mark of a WAL was put here, by the restore command or by hand, and has not run since. The mark
    comes only after this, so a start that is cut off in between does it again."""
    if connection.execute("PRAGMA journal_mode").fetchone() == ("wal",):
        return
    ended = connection.execute("DELETE FROM sessions").rowcount
    if ended:
        logger.info("the database was put back, so every login in it has ended", extra={"logins": ended})


def _refuse_to_begin_anew(path: Path, backup_dir: Path | None) -> None:
    """A missing file is a new database only where nothing speaks of an older one (owner, 2026-12-27, decision 1 of
    CLAUDE_V3_HISTORY_2026Q4.md [DOC r70]): its backups, its WAL, or what a restore leaves when it is stopped."""
    if path.exists() or path.is_symlink():
        return
    folder = path.parent
    left = [*backups_in(folder / BACKUPS_FOLDER), *folder.glob("library.*"), *folder.glob("replac*")]
    where = "DATA_DIR" if left else "BACKUP_DIR" if backup_dir and backups_in(backup_dir) else None
    if where:
        detail = f"{path.name} is missing, but {where} holds its backups or what a stopped restore left"
        command = "bring one back with: python -m scripts.restore; for a new database use an empty folder"
        raise DatabaseError(DatabaseErrorCode.UNUSABLE, f"{detail}; {command}")


def _refuse_what_is_not_ours(path: Path, busy_timeout_ms: int) -> None:
    """V2's own file is never upgraded where it lies (R-10), and a link would lead there or anywhere else."""
    v2 = V2_DATA / DATABASE_FILE
    if path.is_symlink() or (path.exists() and v2.exists() and path.samefile(v2)):
        raise DatabaseError(DatabaseErrorCode.UNUSABLE, f"{DATABASE_FILE} must be a file of its own, not a link")
    if not path.exists():
        return
    # SQLite opens a file it may not write without a word and fails at the first save. Before SQLite has it open:
    # closing a file would drop SQLite's own locks on it.
    problem = f"{DATABASE_FILE} cannot be written"
    if not os.access(path, os.W_OK):  # on Windows this sees the file's read-only mark, which no wait would take away
        raise DatabaseError(DatabaseErrorCode.UNUSABLE, f"{problem} (PermissionError)")
    try:
        uses_wal = until_free(lambda: _uses_wal(path), busy_timeout_ms)
    except OSError as error:
        code = DatabaseErrorCode.BUSY if is_in_use(error) else DatabaseErrorCode.UNUSABLE
        raise DatabaseError(code, f"{problem} ({error_name(error)})") from None
    # A crash leaves the last writes in the WAL beside the file. When a file that never used one is then copied to this
    # name, as V2's is, SQLite would write the old tables over it without a word.
    wal = path.with_name(f"{DATABASE_FILE}-wal")
    if not uses_wal and wal.exists() and wal.stat().st_size > 0:
        detail = f"{wal.name} belongs to another database than {DATABASE_FILE}"
        ways = "bring a backup back with: python -m scripts.restore; for a V2 file use an empty DATA_DIR"
        raise DatabaseError(DatabaseErrorCode.UNUSABLE, f"{detail}; {ways}")


def _uses_wal(path: Path) -> bool:
    with path.open("r+b") as file:
        return file.read(20)[18:] == b"\x02\x02"
