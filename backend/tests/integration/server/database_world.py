"""What the database tests share (S-18 round 2): a synthetic V2 file, what a file holds, and a second process. Every
value is synthetic (R-10).

The guard for tests that wait (accepted by the owner, 2026-12-27, decision 3 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r68]):
each waits for a word from the other side, never for a time; the limit only ends a test that would hang."""

import hashlib
import locale
import mmap
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import threading
from collections.abc import Callable, Iterator, Sequence
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from pathlib import Path, PurePath

import pytest

from libtool.db import waiting
from libtool.db.backup import backups_in, is_whole
from libtool.db.connection import connect
from libtool.db.database import DATABASE_FILE, Database, open_database
from libtool.db.instance import LOCK_FILE, InstanceLock
from libtool.db.migrations import Migration
from libtool.db.restore import Restored, restore
from libtool.server_settings import DatabaseSettings

LIMIT_S = 60.0
BACKEND = Path(__file__).resolve().parents[3]
KEPT = {"daily_backups_kept": 30, "upgrade_backups_kept": 10}
# A wait that should end well: the limit only ends a test that hangs.
PATIENT = DatabaseSettings(busy_timeout_ms=60_000, **KEPT)
# Only where a test expects DB_BUSY or INSTANCE_LOCKED: the file is held until it has come.
SHORT = DatabaseSettings(busy_timeout_ms=50, **KEPT)

DAY = datetime(2027, 3, 1, 7, 30, tzinfo=UTC)
NOW = datetime(2027, 3, 2, 8, 0, tzinfo=UTC)
REPLACED = "replaced-20270302T080000000000Z"
MAY_BE = "another program may be using it, or this account may have no right to it"
REFUSES_TO_START = (
    "library.db is missing, but DATA_DIR holds its backups or what a stopped restore left; bring one back"
)

# core/database.py at `v2-final`, its two statements word for word: not read from the migration, which must match them.
V2_RECORDS = """
CREATE TABLE IF NOT EXISTS records (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at       TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    extracted_json   TEXT    NOT NULL,
    final_json       TEXT    NOT NULL,
    midad_record_id  TEXT,
    status           TEXT    NOT NULL,
    error            TEXT
)
"""
V2_USERS = """
CREATE TABLE IF NOT EXISTS users (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    username       TEXT    NOT NULL UNIQUE,
    password_hash  TEXT    NOT NULL,
    display_name   TEXT    NOT NULL,
    created_at     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
)
"""
V2_COLUMNS = {
    "records": ("id", "created_at", "extracted_json", "final_json", "midad_record_id", "status", "error"),
    "users": ("id", "username", "password_hash", "display_name", "created_at"),
}
# As V2 writes it; then what reading and writing it again would change: spaces, a repeated key, escapes, a line end; and
# marks, joined and split letters, and no final brace.
JSON_TEXTS = (
    '{"title": "عنوان تجريبي", "year_converted": true, "author": null}',
    '{ "title":"\\u0639\\u0646 A\\/B",  "title": "ثانٍ" ,"n": 1.0e2 }\r\n',
    '{"title": "مُشَكَّل ـ \u200f\u00a0\U0001f4d6 e\u0301", "keywords": "a; b؛ ج"',
)
ACCOUNT = ("synthetic-user", "scrypt$16384$8$1$c2FsdA==$aGFzaA==", "حساب تجريبي")


def v2_file(path: Path, *, records: int = 9, accounts: int = 1, padding: int = 0) -> None:
    """A file as V2 leaves it, ids with a gap and a deleted last one; without the account table for `accounts` = -1."""
    with closing(sqlite3.connect(database=path, autocommit=True)) as v2:
        v2.execute(V2_RECORDS)
        if accounts >= 0:
            v2.execute(V2_USERS)
        for number in range(records + 1):
            texts = (JSON_TEXTS[number % 3] + " " * padding, JSON_TEXTS[(number + 1) % 3])
            at = f"2026-08-{number + 1:02} 09:30:00"
            insert = "INSERT INTO records (id, created_at, extracted_json, final_json, status) VALUES (?, ?, ?, ?, ?)"
            v2.execute(insert, (number + 1 + (number > 3), at, *texts, "extracted"))
        v2.execute("DELETE FROM records WHERE id = (SELECT max(id) FROM records)")
        for number in range(accounts):
            insert = "INSERT INTO users (username, password_hash, display_name) VALUES (?, ?, ?)"
            v2.execute(insert, (f"{ACCOUNT[0]}{number or ''}", *ACCOUNT[1:]))


def v2_values(path: Path) -> dict[str, list[tuple[object, ...]]]:
    """V2's columns of both tables, each value with its type and its bytes, and the last ids given."""
    values = {}
    with closing(connect(path, "ro&immutable=1", 0)) as file:
        for table, columns in V2_COLUMNS.items():
            parts = ", ".join(f"typeof({column}), CAST({column} AS BLOB)" for column in columns)
            values[table] = file.execute(f"SELECT {parts} FROM {table} ORDER BY id").fetchall()  # noqa: S608 - fixed names
        values["last ids"] = file.execute("SELECT name, seq FROM sqlite_sequence ORDER BY name").fetchall()
    return values


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def names(folder: Path) -> set[str]:
    return {path.name for path in folder.iterdir()}


def names_folder(said: str, folder: PurePath) -> bool:
    """Whether a text names the folder, by its last two names. The whole path would be missed on Windows (I-100): JSON
    writes each backslash twice, and the log writes a home folder, where Windows keeps its temporary files, as `~`."""
    said, path = (re.sub(r"[\\/]+", "/", text) for text in (said, str(folder)))
    return "/".join(path.split("/")[-2:]) in said


@contextmanager
def started(
    data_dir: Path,
    migrations: Sequence[Migration] | None = None,
    settings: DatabaseSettings = PATIENT,
    backup_dir: Path | None = None,
) -> Iterator[Database]:
    """The start as far as the database goes, and the end."""
    with InstanceLock(data_dir, settings.busy_timeout_ms) as lock:
        database = open_database(lock, settings, migrations, backup_dir)
        try:
            yield database
        finally:
            database.close()


@contextmanager
def child(
    job: str, data_dir: Path, *more: str, encoding: str | None = "utf-8", terminal: int | None = None
) -> Iterator[subprocess.Popen[str]]:
    """Another process that does one job of database_child.py; it is gone at the end, whatever happens. It writes in
    `encoding`, or with None in the one that this system gives a pipe; `terminal` takes the place of the pipes."""
    python, environ = sys.executable, os.environ | {"PYTHONPATH": str(BACKEND)}
    environ.pop("PYTHONIOENCODING", None)
    if encoding is not None:
        environ["PYTHONIOENCODING"] = encoding
    if sys.platform == "win32":
        # A virtual environment's python.exe is only a starter there, and the program is its child: kill the starter
        # and the program lives a moment longer. So start the real one, as Python's own multiprocessing (bpo-35797).
        python = sys._base_executable  # type: ignore[attr-defined,unused-ignore]
        environ["__PYVENV_LAUNCHER__"] = sys.executable
    command = [python, "-X", "warn_default_encoding", str(Path(__file__).with_name("database_child.py")), job]
    with subprocess.Popen(  # noqa: S603 - this folder's own program, no shell
        [*command, str(data_dir), *more],
        env=environ,
        encoding=encoding or locale.getencoding(),
        stdin=subprocess.PIPE if terminal is None else terminal,
        stdout=subprocess.PIPE if terminal is None else terminal,
        stderr=terminal,
        start_new_session=terminal is not None,  # else it would ask at the terminal that the tests were started from
    ) as process:
        limit = threading.Timer(LIMIT_S, process.kill)  # a line that never comes then reads as an empty one
        limit.start()
        try:
            yield process
        finally:
            limit.cancel()
            process.kill()


def heard(process: subprocess.Popen[str]) -> str:
    assert process.stdout is not None
    return process.stdout.readline().strip()


def tell(process: subprocess.Popen[str], word: str) -> None:
    assert process.stdin is not None
    process.stdin.write(word + "\n")
    process.stdin.flush()


def database_file(data_dir: Path) -> Path:
    return data_dir / DATABASE_FILE


def crashed(data_dir: Path) -> tuple[str, str]:
    """Leave what a killed program leaves, with its last record in the WAL only; the SHA-256 of the file and the WAL."""
    with child("start", data_dir) as process:
        assert heard(process) == "runs with 1"
        process.kill()
        process.wait()
    assert (data_dir / "library.db-wal").stat().st_size > 0
    return left(data_dir)


def left(data_dir: Path) -> tuple[str, str]:
    return sha256(database_file(data_dir)), sha256(data_dir / "library.db-wal")


def copy_of_a_crash(folder: Path) -> Path:
    original = folder / "crashed"
    original.mkdir()
    before = crashed(original)
    copy = never_opened(original, folder / "copy")
    assert left(copy) == before
    return copy


def never_opened(crashed: Path, copy: Path) -> Path:
    """The same files after a crash, but no program ever had them open, so only the test decides who holds what. No
    start reads the shm of a crash, so this one is empty of sense."""
    shutil.copytree(crashed, copy, ignore=shutil.ignore_patterns(LOCK_FILE, "library.db-shm"))
    (copy / "library.db-shm").write_bytes(bytes(32_768))
    return copy


class Clock:
    """The time as the test says it: only a wait moves it."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.now = 0.0
        self.waits: list[float] = []
        monkeypatch.setattr(waiting, "monotonic", lambda: self.now)
        monkeypatch.setattr(waiting, "sleep", self._wait)

    def _wait(self, seconds: float) -> None:
        self.waits.append(seconds)
        self.now += seconds


def everything(path: Path) -> dict[str, list[tuple[object, ...]]]:
    """Each value of each table with its type and its bytes, the last ids given, each table's text, and the version."""
    with closing(connect(path, "ro&immutable=1", 0)) as file:
        schema = file.execute("SELECT type, name, tbl_name, sql FROM sqlite_schema ORDER BY name").fetchall()
        found = {"schema": schema, "version": file.execute("PRAGMA user_version").fetchall()}
        for table in [name for kind, name, *_ in schema if kind == "table"]:
            columns = [row[1] for row in file.execute(f"PRAGMA table_info({table})")]
            parts = ", ".join(f"typeof({column}), CAST({column} AS BLOB)" for column in columns)
            found[table] = file.execute(f"SELECT {parts} FROM {table} ORDER BY rowid").fetchall()  # noqa: S608 - its own names
    return found


def with_its_wal(file: Path, room: Path) -> dict[str, list[tuple[object, ...]]]:
    """What a file holds together with the WAL beside it, read on a copy of the two in the new folder `room`."""
    room.mkdir()
    for path in file.parent.glob("library.db*"):
        (room / path.name).write_bytes(path.read_bytes())
    with closing(sqlite3.connect(database=room / file.name, autocommit=True)) as copy:
        copy.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    return everything(room / file.name)


def add_records(database: Database, *titles: str) -> None:
    insert = "INSERT INTO records (extracted_json, final_json, status) VALUES (?, ?, 'extracted')"
    with database.writing() as connection:
        connection.executemany(insert, [(JSON_TEXTS[1], f'{{"title": "{title}"}}') for title in titles])


def everything_in(folder: Path) -> dict[str, str]:
    """Every file below `folder`, the lock's aside, by its name and its SHA-256."""
    files = [path for path in folder.rglob("*") if path.is_file() and path.name != LOCK_FILE]
    return {path.relative_to(folder).as_posix(): sha256(path) for path in files}


def windows_says_in_use(monkeypatch: pytest.MonkeyPatch, name: str, times: int, winerror: int = 32) -> list[str]:
    """As on Windows while another program has `name` open: the first `times` tries to rename or delete it fail; the
    list says how each went."""
    tries: list[str] = []

    def refusing(method: str) -> None:
        real = getattr(Path, method)

        def action(self: Path, *arguments: object, **keywords: object) -> object:
            if self.name == name:
                tries.append("refused" if len(tries) < times else "done")
                if tries[-1] == "refused":
                    error = PermissionError(13, "synthetic")
                    error.winerror = winerror  # type: ignore[attr-defined,unused-ignore]
                    raise error
            return real(self, *arguments, **keywords)

        monkeypatch.setattr(Path, method, action)

    for method in ("rename", "replace", "unlink"):
        refusing(method)
    return tries


def held_by_another(path: Path, how: str) -> Callable[[], None]:
    """Another program has it: open and shared with no one, or mapped into its memory. What is returned lets go."""
    if how == "mapped":
        with path.open("r+b") as file:
            return mmap.mmap(file.fileno(), 0).close
    if sys.platform == "win32":
        import _winapi

        null, there = _winapi.NULL, _winapi.OPEN_EXISTING
        handle = _winapi.CreateFile(str(path), _winapi.GENERIC_READ, 0, null, there, 0, null)
        return lambda: _winapi.CloseHandle(handle)
    return path.open("rb").close


def restored(data_dir: Path, *places: Path, now: datetime = NOW, wait_ms: int = PATIENT.busy_timeout_ms) -> Restored:
    with InstanceLock(data_dir, wait_ms) as lock:
        return restore(lock, places, wait_ms, now)


def whole(backup: Path) -> bool:
    return is_whole(backup, PATIENT.busy_timeout_ms)


def daily_backup(data_dir: Path, records: int = 9) -> Path:
    """A V2 file upgraded and backed up that day; the backup."""
    v2_file(database_file(data_dir), records=records)
    with started(data_dir) as database:
        database.back_up_daily(DAY)
    [backup] = backups_in(data_dir / "backups", "daily")
    return backup


def changed_later_and_crashed(data_dir: Path) -> None:
    """A record changed, one deleted, others added; then one more that a crash left in the WAL alone."""
    with started(data_dir) as database:
        add_records(database, "later 1", "later 2")
        with database.writing() as connection:
            connection.execute("UPDATE records SET final_json = '{}' WHERE id = 2")
            connection.execute("DELETE FROM records WHERE id = 1")
    with child("start", data_dir) as process:
        assert heard(process) == "runs with 11"
        process.kill()
        process.wait()
    assert (data_dir / "library.db-wal").stat().st_size > 0
