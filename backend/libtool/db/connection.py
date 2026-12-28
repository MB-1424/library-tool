"""How a connection is opened (S-18; CLAUDE_V3.md 4.8): the one place that calls `sqlite3.connect`."""

import sqlite3
from pathlib import Path
from typing import Literal

from libtool.db.waiting import until_free

# Read and write, made when it is missing; only read; only read, by a promise that no program writes to it, so SQLite
# puts no file of its own beside it.
Mode = Literal["rwc", "ro", "ro&immutable=1"]
Connection = sqlite3.Connection  # for the type hints of who gets one; nobody else imports sqlite3


def connect(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
    """No transaction begins or ends by itself (`autocommit`), and any thread may use the connection, one at a time.
    Closing it never writes a WAL back into the file, unless its owner turns that on: `open_database`'s writer, once
    the file is known to be ours. Opening it waits while Windows has one of its files in use."""
    return until_free(lambda: _connected(path, mode, busy_timeout_ms), busy_timeout_ms)


def _connected(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
    connection = sqlite3.connect(
        database=f"{path.absolute().as_uri()}?mode={mode}",
        uri=True,
        timeout=busy_timeout_ms / 1000,
        autocommit=True,
        check_same_thread=False,
    )
    try:
        # First: `synchronous` reads the tables, which opens the WAL that a crash left. If that failed, closing would
        # write the WAL into a file that is then refused, and delete it.
        connection.setconfig(sqlite3.SQLITE_DBCONFIG_NO_CKPT_ON_CLOSE, True)
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA synchronous = FULL")
    except BaseException:
        connection.close()
        raise
    return connection
