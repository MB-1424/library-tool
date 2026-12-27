"""The log (S-38, S-18; CLAUDE_V3.md 4.11): one redacted JSON line per record on stderr, and in the server's log files,
warnings included.

`configure_logging(settings)` installs one root handler at the `[logging] level` (a second call replaces it, never
stacks one) and calls `logging.captureWarnings(True)`, so a warning becomes a `py.warnings` record at WARNING;
`reset_logging()` undoes both, so `warnings.showwarning` is the original again. `write_startup_error` writes the
CONFIG_INVALID line without any configured level, since an invalid configuration has none (R-23). `open_log_files`
(S-18) writes every line to DATA_DIR/logs as well, in files that turn over at their size. libtool/main.py, the app's
start, calls them; this module has no entry point.

A line that cannot be written, on a full disk for one, leaves UNWRITTEN_EVENT on stderr, with the error's type and
number: never the record, which Python's own handlers would print there unredacted (I-83).

A line, as Q4 of CLAUDE_V3_HISTORY.md [DOC r17] decided: ASCII only, so U+2028, U+2029 and U+0085 are escaped like a
line feed and nothing splits it; `time` (ISO-8601 UTC with milliseconds and "Z"), `level`, `logger`, `event` (the
record's literal message, never formatted with its arguments), `fields` (its `extra`; a third-party record's
%-arguments go under `args`), and only when present `exception` (the exception with its chain and notes, formatted
here, never another formatter's cached `exc_text`) and `stack` (a caller's `stack_info`). Every value passes the
redaction with the loaded key; a non-finite float becomes text; a record that cannot be formatted still gives a line.
"""

import contextlib
import json
import logging
import logging.handlers
import math
import sys
import traceback
from collections.abc import Iterable
from datetime import UTC, datetime
from pathlib import Path
from typing import TextIO

from libtool.db.errors import DatabaseError, DatabaseErrorCode, error_name
from libtool.db.waiting import is_in_use, until_free
from libtool.observability.redact import Redacted, redact, redact_fields, redact_text
from libtool.settings import Settings, SettingsError

STARTUP_LOGGER = "libtool.settings"
STARTUP_EVENT = "configuration invalid; the process exits"
UNWRITTEN_EVENT = "a log line could not be written"
LOGS_FOLDER = "logs"
LOG_FILE = "libtool.log"  # the file being written
FULL_LOG_FILE = "libtool-%Y%m%dT%H%M%S%fZ.log"  # a full one, named by the UTC time it was full
FULL_LOG_FILES = f"libtool-{'[0-9]' * 8}T{'[0-9]' * 12}Z.log"  # only these are ever deleted
# The attributes every record has, and the two that Formatter.format adds: any other attribute came from `extra`.
_RECORD_ATTRIBUTES = frozenset(logging.LogRecord("", 0, "", 0, "", None, None).__dict__) | {"message", "asctime"}


class JsonFormatter(logging.Formatter):
    """Formats a record as one redacted JSON line, without its terminator; never raises."""

    def __init__(self, *, known_secrets: Iterable[str] = ()) -> None:
        super().__init__()
        self._known = tuple(known_secrets)

    def format(self, record: logging.LogRecord) -> str:
        try:
            return _dumps(_finite(_line(record, self._known)))
        except Exception as error:
            # The record, not the log, is broken: the line says so instead of a traceback on stderr.
            return _dumps(_fallback(record, error))


class _JsonHandler(logging.StreamHandler[TextIO]):
    """The root handler that configure_logging installs; it keeps the root level it found, for reset_logging."""

    def __init__(self, stream: TextIO, previous_level: int) -> None:
        super().__init__(stream)
        self.previous_level = previous_level

    def handleError(self, record: logging.LogRecord) -> None:
        _write_unwritten()


class _LogFiles(logging.handlers.RotatingFileHandler):
    """The handler that open_log_files adds. Its own turn-over is one rename. Python's renames every older file first:
    while another program holds the newest one open, which Windows then refuses to rename, each further try would push
    the older files on until they are gone (R-15)."""

    def doRollover(self) -> None:
        # Let go of first: a close that fails, or a file that cannot be opened again, costs that line and no other,
        # since Python opens the file for the next line when there is no stream.
        stream, self.stream = self.stream, None
        if stream is not None:
            stream.close()
        current = Path(self.baseFilename)
        with contextlib.suppress(OSError):  # it could not be renamed: it grows on, and the next line tries again
            current.rename(current.with_name(f"{datetime.now(UTC):{FULL_LOG_FILE}}"))
        for old in sorted(current.parent.glob(FULL_LOG_FILES))[: -self.backupCount]:
            with contextlib.suppress(OSError):
                old.unlink()

    def handleError(self, record: logging.LogRecord) -> None:
        _write_unwritten()


def configure_logging(settings: Settings, *, stream: TextIO | None = None) -> None:
    """Install the one JSON root handler at `settings.logging.level`, with the loaded key as a known secret, and
    capture warnings. A second call replaces the handler and keeps the root level the first one found."""
    root = logging.getLogger()
    installed = _installed(root)
    previous = installed[0].previous_level if installed else root.level
    for old in installed:
        root.removeHandler(old)
        old.close()
    handler = _JsonHandler(stream if stream is not None else sys.stderr, previous)
    _add(root, handler, settings)
    # The root's level too: a logger without its own level creates no record below it.
    root.setLevel(settings.logging.level)
    logging.captureWarnings(True)


def open_log_files(settings: Settings, data_dir: Path) -> None:
    """Write every line to `data_dir`/logs as well, redacted as on the console, `files_kept` files of `file_max_bytes`
    each; a second call replaces the first. Called after configure_logging and once the instance lock is held, since
    two programs must not turn over one file. While Windows has the file in use it waits, as the database does."""
    folder = data_dir / LOGS_FOLDER
    size, others = settings.logging.file_max_bytes, settings.logging.files_kept - 1

    def opened() -> _LogFiles:
        folder.mkdir(exist_ok=True)
        return _LogFiles(folder / LOG_FILE, maxBytes=size, backupCount=others, encoding="utf-8")

    try:
        handler = until_free(opened, settings.database.busy_timeout_ms)
    except OSError as error:  # its own text holds the path
        problem = f"DATA_DIR: its {LOGS_FOLDER} folder cannot be written ({error_name(error)})"
        if is_in_use(error):
            raise DatabaseError(DatabaseErrorCode.BUSY, problem) from None
        raise SettingsError([problem]) from None
    root = logging.getLogger()
    _close_log_files(root)
    _add(root, handler, settings)


def reset_logging() -> None:
    """Remove the handlers configure_logging and open_log_files installed, give the root its earlier level back and
    stop capturing warnings, which restores `warnings.showwarning`."""
    root = logging.getLogger()
    _close_log_files(root)
    for handler in _installed(root):
        root.removeHandler(handler)
        handler.close()
        root.setLevel(handler.previous_level)
    logging.captureWarnings(False)


def write_startup_error(
    error: SettingsError, *, stream: TextIO | None = None, known_secrets: Iterable[str] = ()
) -> None:
    """Write the CONFIG_INVALID line straight to the stream (stderr by default), whatever the logging state: an
    invalid configuration has no level (R-23). Its problems name settings and rules, never values (S-07)."""
    record = logging.LogRecord(STARTUP_LOGGER, logging.CRITICAL, __file__, 0, STARTUP_EVENT, None, None)
    record.__dict__.update(code=error.code, problems=list(error.problems))
    out = stream if stream is not None else sys.stderr
    out.write(JsonFormatter(known_secrets=known_secrets).format(record) + "\n")
    out.flush()


def _installed(root: logging.Logger) -> list[_JsonHandler]:
    return [handler for handler in root.handlers if isinstance(handler, _JsonHandler)]


def _close_log_files(root: logging.Logger) -> None:
    for files in [handler for handler in root.handlers if isinstance(handler, _LogFiles)]:
        root.removeHandler(files)
        files.close()


def _add(root: logging.Logger, handler: logging.Handler, settings: Settings) -> None:
    """One formatter for the console and the files, so both hold the same redacted lines."""
    key = settings.provider_api_key
    handler.setFormatter(JsonFormatter(known_secrets=(key.get_secret_value(),) if key is not None else ()))
    handler.setLevel(settings.logging.level)
    root.addHandler(handler)


def _write_unwritten() -> None:
    """The fixed line, straight to stderr; when stderr fails too, there is no place left to say so."""
    error = sys.exception()
    line: dict[str, Redacted] = {
        "time": _utc(datetime.now(UTC)),
        "level": "ERROR",
        "logger": __name__,
        "event": UNWRITTEN_EVENT,
        "fields": {"error": type(error).__name__, "errno": getattr(error, "errno", None)},
    }
    with contextlib.suppress(Exception):
        sys.stderr.write(_dumps(line) + "\n")
        sys.stderr.flush()


def _line(record: logging.LogRecord, known: tuple[str, ...]) -> dict[str, Redacted]:
    extra = {name: value for name, value in record.__dict__.items() if name not in _RECORD_ATTRIBUTES}
    fields = redact_fields(extra, known_secrets=known)
    if record.args:
        # A third-party record's %-arguments stay data: the event is the literal message, never formatted with them.
        fields["args"] = redact(record.args, known_secrets=known)
    line: dict[str, Redacted] = {
        "time": _utc(datetime.fromtimestamp(record.created, UTC)),
        "level": redact(record.levelname, known_secrets=known),
        "logger": redact(record.name, known_secrets=known),
        "event": redact(record.msg, known_secrets=known),
        "fields": fields,
    }
    exception = record.exc_info[1] if record.exc_info else None
    if exception is not None:
        # Formatted here from the exception itself: its __cause__, __context__ and __notes__ come with it.
        line["exception"] = redact_text("".join(traceback.format_exception(exception)), known_secrets=known)
    if record.stack_info:
        line["stack"] = redact_text(record.stack_info, known_secrets=known)
    return line


def _fallback(record: logging.LogRecord, error: Exception) -> dict[str, Redacted]:
    """A line built only from plain strings, so it cannot fail in turn."""
    level, name = getattr(record, "levelname", None), getattr(record, "name", None)
    return {
        "time": _utc(datetime.now(UTC)),
        "level": level if type(level) is str else "ERROR",
        "logger": redact_text(name) if type(name) is str else "[unknown]",
        "event": f"[record not formatted: {type(error).__name__}]",
        "fields": {},
    }


def _utc(moment: datetime) -> str:
    return moment.isoformat(timespec="milliseconds").removesuffix("+00:00") + "Z"


def _finite(value: Redacted) -> Redacted:
    """Strict JSON has no NaN or Infinity: a non-finite float becomes the text Python's json module would write."""
    if isinstance(value, float) and not math.isfinite(value):
        return "NaN" if math.isnan(value) else ("Infinity" if value > 0 else "-Infinity")
    if isinstance(value, dict):
        return {name: _finite(item) for name, item in value.items()}
    if isinstance(value, list):
        return [_finite(item) for item in value]
    return value


def _dumps(value: Redacted) -> str:
    # ensure_ascii escapes every non-ASCII character, U+2028, U+2029 and U+0085 among them, and JSON escapes every
    # control character, so one record is one line whatever its text holds.
    return json.dumps(value, ensure_ascii=True, allow_nan=False, separators=(",", ":"))
