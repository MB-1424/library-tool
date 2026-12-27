"""The open database (S-18; CLAUDE_V3.md 4.8): one connection writes, behind one lock and as long as the app runs, and
every other one only reads.

Why one: SQLite up to 3.51.2 has a bug that can, rarely, damage a WAL file when two connections write or checkpoint at
the same instant, and Python 3.14 brings 3.50.4 (decision 1 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r66]). All of it blocks,
so async code calls it in a worker thread (R-32)."""

import logging
import sqlite3
import threading
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from time import monotonic, sleep

from libtool.db.backup import back_up
from libtool.db.connection import connect
from libtool.db.errors import DatabaseError, DatabaseErrorCode, coded
from libtool.db.instance import InstanceLock
from libtool.db.migrations import Migration, checked_version, load_migrations, upgrade
from libtool.server_settings import V2_DATA, DatabaseSettings

DATABASE_FILE = "library.db"  # V2's name for it: a V2 file is copied into DATA_DIR as it is
logger = logging.getLogger(__name__)


class Database:
    def __init__(self, path: Path, writer: sqlite3.Connection, busy_timeout_ms: int) -> None:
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

    def close(self) -> None:
        """After the write that is under way, if any."""
        with self._turn:
            self._writer.close()


def open_database(
    lock: InstanceLock, settings: DatabaseSettings, migrations: Sequence[Migration] | None = None
) -> Database:
    """The database in the locked DATA_DIR, checked and upgraded, or a DatabaseError. A file that is refused keeps every
    byte; one that is missing is made."""
    if not lock.held:
        raise ValueError("the instance lock is not held")
    path = lock.data_dir / DATABASE_FILE
    _refuse_what_is_not_ours(path)
    known = load_migrations() if migrations is None else migrations
    with coded(DatabaseErrorCode.UNUSABLE, "the file cannot be used"):
        connection, version = _first_look(path, known, settings.busy_timeout_ms)
        try:
            if version != known[-1].number:
                backup = upgrade(connection, version, known, lambda: back_up(connection, lock.data_dir))
                names = {"from_version": version, "to_version": known[-1].number, "backup": backup and backup.name}
                logger.info("the database was brought to this version", extra=names)  # from None: a new file
            connection.setconfig(sqlite3.SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE, False)
            mode = connection.execute("PRAGMA journal_mode = WAL").fetchone()[0]
            if mode != "wal":
                raise DatabaseError(DatabaseErrorCode.UNUSABLE, f"its disk cannot use WAL, only {mode}")
        except BaseException:
            connection.close()
            raise
    return Database(path, connection, settings.busy_timeout_ms)


def _first_look(path: Path, known: Sequence[Migration], busy_timeout_ms: int) -> tuple[sqlite3.Connection, int | None]:
    """The connection that will write, and the version of its file, which nothing has changed yet.

    After a crash SQLite first empties library.db-shm, and Windows refuses that while any program has this file mapped
    into its memory: a virus scanner may, or for a moment the ended program itself. SQLite 3.50.4 tries again when it
    cannot open, read, write or delete a file, but not here. So the start tries again, for as long as a write would
    wait: the database is in use, not unusable."""
    end = monotonic() + busy_timeout_ms / 1000
    while True:
        connection = None
        try:
            connection = connect(path, "rwc", busy_timeout_ms)
            return connection, checked_version(connection, known)
        except BaseException as error:
            if connection is not None:
                connection.close()
            if getattr(error, "sqlite_errorcode", None) != sqlite3.SQLITE_IOERR_TRUNCATE:
                raise
            if monotonic() >= end:
                detail = f"another program still uses {path.name}-shm (SQLITE_IOERR_TRUNCATE)"
                raise DatabaseError(DatabaseErrorCode.BUSY, detail) from error
        sleep(busy_timeout_ms / 1000 / 100)


def _refuse_what_is_not_ours(path: Path) -> None:
    """V2's own file is never upgraded where it lies (R-10), and a link would lead there or anywhere else."""
    v2 = V2_DATA / DATABASE_FILE
    if path.is_symlink() or (path.exists() and v2.exists() and path.samefile(v2)):
        raise DatabaseError(DatabaseErrorCode.UNUSABLE, f"{DATABASE_FILE} must be a file of its own, not a link")
    if not path.exists():
        return
    try:
        # SQLite opens a file it may not write without a word and fails at the first save. Before SQLite has it open:
        # closing a file would drop SQLite's own locks on it.
        with path.open("r+b") as file:
            uses_wal = file.read(20)[18:] == b"\x02\x02"
    except OSError as error:
        detail = f"{DATABASE_FILE} cannot be written ({type(error).__name__})"
        raise DatabaseError(DatabaseErrorCode.UNUSABLE, detail) from None
    # A crash leaves the last writes in the WAL beside the file. When a file that never used one is then copied to this
    # name, as V2's is, SQLite would write the old tables over it without a word.
    wal = path.with_name(f"{DATABASE_FILE}-wal")
    if not uses_wal and wal.exists() and wal.stat().st_size > 0:
        detail = f"{wal.name} belongs to another database than {DATABASE_FILE}; use an empty DATA_DIR"
        raise DatabaseError(DatabaseErrorCode.UNUSABLE, detail)
