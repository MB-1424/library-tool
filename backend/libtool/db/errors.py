"""The database's failures with the stable codes of CLAUDE_V3.md 4.12. The detail is safe English: it names a rule, a
version, a backup or SQLite's own name for the error, never a path, a table of a foreign file or a value (R-16)."""

import errno
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from enum import StrEnum

from libtool.db.waiting import is_in_use

_LOCKED = (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
_IN_USE = "another program may be using it, or this account may have no right to it"  # Windows does not say which


class DatabaseErrorCode(StrEnum):
    BUSY = "DB_BUSY"
    ERROR = "DB_ERROR"
    # These two end the process at its start: the file cannot be used, or another process already uses the folder.
    UNUSABLE = "DATABASE_UNUSABLE"
    INSTANCE_LOCKED = "INSTANCE_LOCKED"


class DatabaseError(Exception):
    def __init__(self, code: DatabaseErrorCode, detail: str) -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}")


def is_busy(error: BaseException) -> bool:
    """Whether the file may be free again later: another program holds it or, on Windows, has it open. An extended code
    holds the plain one in its last byte."""
    return is_in_use(error) or (
        isinstance(error, sqlite3.Error) and getattr(error, "sqlite_errorcode", 0) & 0xFF in _LOCKED
    )


def error_name(error: BaseException) -> str:
    """What failed, without the path or the value that the error's own text may hold; and why, when it is in use."""
    if isinstance(error, DatabaseError):
        return error.detail
    name = getattr(error, "sqlite_errorname", None) or type(error).__name__
    if type(error) is OSError and error.errno is not None:  # an error without a type of its own, as a full disk
        name = f"OSError {errno.errorcode.get(error.errno, error.errno)}"
    return f"{name}: {_IN_USE}" if is_in_use(error) else name


@contextmanager
def coded(otherwise: DatabaseErrorCode, detail: str = "") -> Iterator[None]:
    """Give SQLite's errors a code: DB_BUSY when another program holds the file, else `otherwise` with `detail`. One
    that SQLite has no name for, such as a wrong number of values, is a bug in this program and passes as it is."""
    try:
        yield
    except sqlite3.Error as error:
        if getattr(error, "sqlite_errorname", None) is None:
            raise
        code = otherwise
        if is_busy(error):
            code, detail = DatabaseErrorCode.BUSY, "the file is not free now"
        raise DatabaseError(code, f"{detail} ({error_name(error)})" if detail else error_name(error)) from error
