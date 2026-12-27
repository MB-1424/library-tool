"""A file that another program uses (S-18; CLAUDE_V3.md 4.8). Windows may refuse to open, empty, rename or delete a file
that another program has open or mapped into its memory: a virus scanner may, or a killed program that is still ending.
macOS and Linux do not. So whoever does any of that here tries again, for as long as a write would wait."""

import errno
import sqlite3
import sys
from collections.abc import Callable
from time import monotonic, sleep

ON_WINDOWS = sys.platform == "win32"  # a name of its own, so that a test can act Windows out on every system
# Its numbers for it: access denied, sharing violation, lock violation, user-mapped section open.
_WINDOWS_IN_USE = (5, 32, 33, 1224)
# SQLite 3.50.4 tries again by itself for about 1.4 s before the first two of these; but not for library.db-shm, which
# it opens and empties first of all after a crash.
_SQLITE_IN_USE = (sqlite3.SQLITE_CANTOPEN, sqlite3.SQLITE_IOERR_DELETE, sqlite3.SQLITE_IOERR_TRUNCATE)


def is_in_use(error: BaseException) -> bool:
    """Whether it may be that. Windows' own number comes only with a rename, a delete or a folder. Python's `open` says
    "permission denied", or "invalid argument" for a mapped file, as it also does when the account has no right."""
    number = getattr(error, "winerror", None)
    if number is not None:
        return number in _WINDOWS_IN_USE
    if isinstance(error, sqlite3.Error):
        return ON_WINDOWS and getattr(error, "sqlite_errorcode", None) in _SQLITE_IN_USE
    return ON_WINDOWS and isinstance(error, OSError) and error.errno in (errno.EACCES, errno.EINVAL)


def until_free[T](
    action: Callable[[], T], timeout_ms: int, waited_for: Callable[[BaseException], bool] = is_in_use
) -> T:
    """What `action` returns. Its error comes at once, or after `timeout_ms` when it is one that is waited for."""
    end = monotonic() + timeout_ms / 1000
    while True:
        try:
            return action()
        except (OSError, sqlite3.Error) as error:
            if not waited_for(error) or monotonic() >= end:
                raise
        sleep(timeout_ms / 1000 / 100)
