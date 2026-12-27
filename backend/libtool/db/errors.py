"""The database's failures with the stable codes of CLAUDE_V3.md 4.12. The detail is safe English: it names a rule, a
version, a backup or SQLite's own name for the error, never a path, a table of a foreign file or a value (R-16)."""

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from enum import StrEnum

_LOCKED = (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)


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
    """Whether another program holds the file; an extended code holds the plain one in its last byte."""
    return isinstance(error, sqlite3.Error) and getattr(error, "sqlite_errorcode", 0) & 0xFF in _LOCKED


@contextmanager
def coded(otherwise: DatabaseErrorCode, detail: str = "") -> Iterator[None]:
    """Give SQLite's errors a code: DB_BUSY when another program holds the file, else `otherwise`. An error that SQLite
    has no name for, such as a wrong number of values, is a bug in this program and passes as it is."""
    try:
        yield
    except sqlite3.Error as error:
        name = getattr(error, "sqlite_errorname", None)
        if name is None:
            raise
        code = DatabaseErrorCode.BUSY if is_busy(error) else otherwise
        raise DatabaseError(code, f"{detail} ({name})" if detail else name) from error
