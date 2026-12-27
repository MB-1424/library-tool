"""What the database tests share (S-18 round 2): a synthetic V2 file, what a file holds, and a second process. Every
value is synthetic (R-10).

The guard for tests that wait (accepted by the owner, 2026-12-27, decision 3 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r68]):
each waits for a word from the other side, never for a time; the limit only ends a test that would hang."""

import hashlib
import os
import sqlite3
import subprocess
import sys
import threading
from collections.abc import Iterator, Sequence
from contextlib import closing, contextmanager
from pathlib import Path

from libtool.db.connection import connect
from libtool.db.database import DATABASE_FILE, Database, open_database
from libtool.db.instance import InstanceLock
from libtool.db.migrations import Migration
from libtool.server_settings import DatabaseSettings

LIMIT_S = 60.0
BACKEND = Path(__file__).resolve().parents[3]
PATIENT = DatabaseSettings(busy_timeout_ms=60_000)  # a wait that should end well: the limit only ends a test that hangs
SHORT = DatabaseSettings(busy_timeout_ms=50)  # only where a test expects DB_BUSY: the file is held until it has come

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


@contextmanager
def started(
    data_dir: Path, migrations: Sequence[Migration] | None = None, settings: DatabaseSettings = PATIENT
) -> Iterator[Database]:
    """The start as far as the database goes, and the end."""
    with InstanceLock(data_dir) as lock:
        database = open_database(lock, settings, migrations)
        try:
            yield database
        finally:
            database.close()


@contextmanager
def child(job: str, data_dir: Path) -> Iterator[subprocess.Popen[str]]:
    """Another process that does one job of database_child.py; it is gone at the end, whatever happens."""
    command = [sys.executable, "-X", "warn_default_encoding", str(Path(__file__).with_name("database_child.py")), job]
    environ = os.environ | {"PYTHONPATH": str(BACKEND), "PYTHONIOENCODING": "utf-8"}
    with subprocess.Popen(  # noqa: S603 - this folder's own program, no shell
        [*command, str(data_dir)], env=environ, encoding="utf-8", stdin=subprocess.PIPE, stdout=subprocess.PIPE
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
