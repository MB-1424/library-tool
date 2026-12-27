"""One process per DATA_DIR (S-18; CLAUDE_V3.md 4.1): an exclusive lock on a file there, as long as the process runs.

The lock is the system's, not the file's existence, so nothing is left to clean up after a crash: when the process ends,
however it ends, the lock is gone. The file stays, empty; deleting it would let two processes lock two files."""

import errno
import os
import sys
from pathlib import Path
from types import TracebackType
from typing import Self

from libtool.db.errors import DatabaseError, DatabaseErrorCode, error_name
from libtool.db.waiting import is_in_use, until_free
from libtool.settings_files import SettingsError

LOCK_FILE = "instance.lock"

if sys.platform == "win32":
    import msvcrt

    def _lock(file: int) -> None:
        msvcrt.locking(file, msvcrt.LK_NBLCK, 1)  # the first byte, which need not exist

    def _unlock(file: int) -> None:
        os.lseek(file, 0, os.SEEK_SET)
        msvcrt.locking(file, msvcrt.LK_UNLCK, 1)
else:
    import fcntl

    def _lock(file: int) -> None:
        fcntl.flock(file, fcntl.LOCK_EX | fcntl.LOCK_NB)

    def _unlock(file: int) -> None:
        fcntl.flock(file, fcntl.LOCK_UN)


def _is_held(error: BaseException) -> bool:
    return isinstance(error, OSError) and error.errno in (errno.EAGAIN, errno.EACCES, errno.EDEADLK)


class InstanceLock:
    """Held from its creation to `release`. INSTANCE_LOCKED when another process holds it for all of `timeout_ms`: one
    that was stopped or killed a moment ago may be ending. `open_database` takes the lock as its proof."""

    def __init__(self, data_dir: Path, timeout_ms: int) -> None:
        self.data_dir = data_dir
        self._file: int | None = None
        try:
            file = until_free(lambda: os.open(data_dir / LOCK_FILE, os.O_RDWR | os.O_CREAT, 0o600), timeout_ms)
        except OSError as error:  # its own text holds the path
            problem = f"DATA_DIR: its {LOCK_FILE} cannot be opened ({error_name(error)})"
            if is_in_use(error):
                raise DatabaseError(DatabaseErrorCode.BUSY, problem) from None
            raise SettingsError([problem]) from None
        try:
            until_free(lambda: _lock(file), timeout_ms, _is_held)
        except OSError as error:
            os.close(file)
            if _is_held(error):
                detail = "the program already runs on this DATA_DIR"
                raise DatabaseError(DatabaseErrorCode.INSTANCE_LOCKED, detail) from None
            raise SettingsError([f"DATA_DIR: its disk cannot lock a file ({type(error).__name__})"]) from None
        self._file = file

    @property
    def held(self) -> bool:
        return self._file is not None

    def release(self) -> None:
        file, self._file = self._file, None
        if file is not None:
            _unlock(file)
            os.close(file)

    def __enter__(self) -> Self:
        return self

    def __exit__(self, kind: type[BaseException] | None, error: BaseException | None, at: TracebackType | None) -> None:
        self.release()
