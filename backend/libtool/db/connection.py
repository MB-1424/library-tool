"""How a connection is opened (S-18; CLAUDE_V3.md 4.8): the one place that calls `sqlite3.connect`."""

import sqlite3
from pathlib import Path
from typing import Literal

# Read and write, made when it is missing; only read; only read, by a promise that no program writes to it, so SQLite
# puts no file of its own beside it.
Mode = Literal["rwc", "ro", "ro&immutable=1"]


def connect(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
    """No transaction begins or ends by itself (`autocommit`), and any thread may use the connection, one at a time."""
    connection = sqlite3.connect(
        database=f"{path.absolute().as_uri()}?mode={mode}",
        uri=True,
        timeout=busy_timeout_ms / 1000,
        autocommit=True,
        check_same_thread=False,
    )
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA synchronous = FULL")
    except BaseException:
        connection.close()
        raise
    return connection
