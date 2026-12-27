"""A file that another program uses (S-18; CLAUDE_V3.md 4.8). Windows refuses to empty, rename or delete a file while
any program has it open or mapped into its memory: a virus scanner may, or for a moment a program that has just ended.
macOS and Linux do not. So whoever changes a file's size or name tries again, for as long as a write would wait."""

import sqlite3
from collections.abc import Callable
from time import monotonic, sleep

# How Windows says so: access denied, sharing violation, lock violation, user-mapped section open.
_WINDOWS_IN_USE = (5, 32, 33, 1224)


def is_in_use(error: BaseException) -> bool:
    # SQLite 3.50.4 tries again by itself when it cannot open, read, write or delete a file, but not when it cannot
    # empty library.db-shm, its first step after a crash.
    emptying = getattr(error, "sqlite_errorcode", None) == sqlite3.SQLITE_IOERR_TRUNCATE
    return emptying or getattr(error, "winerror", None) in _WINDOWS_IN_USE


def until_free[T](action: Callable[[], T], timeout_ms: int) -> T:
    """What `action` returns. Its error comes at once, or after `timeout_ms` when the file is in use for so long."""
    end = monotonic() + timeout_ms / 1000
    while True:
        try:
            return action()
        except (OSError, sqlite3.Error) as error:
            if not is_in_use(error) or monotonic() >= end:
                raise
        sleep(timeout_ms / 1000 / 100)
