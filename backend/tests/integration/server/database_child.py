"""The other process of the database tests: `python database_child.py <job> <DATA_DIR>`. It says one word per line and
goes on when a line comes in, so neither side waits for a time."""

import os
import sqlite3
import sys
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path

from libtool.db import database as module
from libtool.db import restore as restoring
from libtool.db.connection import Mode, connect
from libtool.db.errors import DatabaseError
from libtool.db.instance import InstanceLock
from libtool.db.migrations import Migration, load_migrations
from libtool.server_settings import DatabaseSettings

SETTINGS = DatabaseSettings(busy_timeout_ms=5_000, daily_backups_kept=30, upgrade_backups_kept=10)


def say(word: str) -> None:
    print(word, flush=True)


def start(data_dir: Path) -> None:
    """The program: starts, stores one record and runs until a line comes in, or says the code that ended it."""
    try:
        with InstanceLock(data_dir) as lock:
            database = module.open_database(lock, SETTINGS)
            with database.writing() as connection:
                insert = "INSERT INTO records (extracted_json, final_json, status) VALUES ('{}', '{}', 'extracted')"
                connection.execute(insert)
                count = connection.execute("SELECT count(*) FROM records").fetchone()[0]
            say(f"runs with {count}")
            sys.stdin.readline()
            database.close()
    except DatabaseError as error:
        say(f"ended with {error.code}")
        sys.exit(1)


def hold(data_dir: Path, how: str = "EXCLUSIVE") -> None:
    """Any other program that has the file open and is in the middle of a change, or about to begin one (IMMEDIATE)."""
    other = sqlite3.connect(database=data_dir / module.DATABASE_FILE, autocommit=True)
    other.execute(f"BEGIN {how}")
    say("holds it")
    sys.stdin.readline()
    other.execute("ROLLBACK")
    other.close()
    say("let go")


def stop_halfway(data_dir: Path) -> None:
    """An upgrade that has already written into the file when it stops for good, for the test to kill it there."""

    def halfway() -> None:
        say("halfway")
        sys.stdin.readline()

    def small(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
        connection = connect(path, mode, busy_timeout_ms)
        connection.execute("PRAGMA cache_size = 1")  # so little memory that SQLite must write before the end
        connection.create_function("halfway", 0, halfway)
        return connection

    module.connect = small  # type: ignore[attr-defined]
    stops = Migration(3, "0003_stops.sql", "UPDATE records SET extracted_json = 'lost'; SELECT halfway();")
    with InstanceLock(data_dir) as lock:
        module.open_database(lock, SETTINGS, [*load_migrations(), stops])


def restore(data_dir: Path, backup: str, stop_at: str) -> None:
    """The restore, which stops for good before change number `stop_at` to a file's name, for the test to kill it."""
    changes = 0

    def counted[T](action: Callable[[], T], timeout_ms: int) -> T:
        nonlocal changes
        if changes == int(stop_at):
            say("stopped")
            sys.stdin.readline()
        changes += 1
        return action()

    restoring.until_free = counted  # type: ignore[attr-defined]
    with InstanceLock(data_dir) as lock:
        restoring.restore(lock, [Path(backup)], SETTINGS.busy_timeout_ms, datetime.now(UTC))
    say(f"restored after {changes}")


if __name__ == "__main__":
    jobs: dict[str, Callable[..., None]] = {
        "start": start,
        "hold": hold,
        "hold-to-write": lambda data_dir: hold(data_dir, "IMMEDIATE"),
        "stop-halfway": stop_halfway,
        "restore": restore,
        "who": lambda data_dir: say(str(os.getpid())),
    }
    jobs[sys.argv[1]](Path(sys.argv[2]), *sys.argv[3:])
