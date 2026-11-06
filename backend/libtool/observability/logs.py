"""The console log (S-38; CLAUDE_V3.md 4.11): one redacted JSON line per record on stderr, warnings included.

`configure_logging(settings)` installs one root handler at the `[logging] level` (a second call replaces it, never
stacks one) and calls `logging.captureWarnings(True)`, so a warning becomes a `py.warnings` record at WARNING;
`reset_logging()` undoes both, so `warnings.showwarning` is the original again. `write_startup_error` writes the
CONFIG_INVALID line without any configured level, since an invalid configuration has none (R-23). S-18 wires both
into the app's start; this module has no entry point.

A line, as Q4 of CLAUDE_V3_HISTORY.md [DOC r17] decided: ASCII only, so U+2028, U+2029 and U+0085 are escaped like a
line feed and nothing splits it; `time` (ISO-8601 UTC with milliseconds and "Z"), `level`, `logger`, `event` (the
record's literal message, never formatted with its arguments), `fields` (its `extra`; a third-party record's
%-arguments go under `args`), and only when present `exception` (the exception with its chain and notes, formatted
here, never another formatter's cached `exc_text`) and `stack` (a caller's `stack_info`). Every value passes the
redaction with the loaded key; a non-finite float becomes text; a record that cannot be formatted still gives a line.
"""

import json
import logging
import math
import sys
import traceback
from collections.abc import Iterable
from datetime import UTC, datetime
from typing import TextIO

from libtool.observability.redact import Redacted, redact, redact_fields, redact_text
from libtool.settings import Settings, SettingsError

STARTUP_LOGGER = "libtool.settings"
STARTUP_EVENT = "configuration invalid; the process exits"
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


def configure_logging(settings: Settings, *, stream: TextIO | None = None) -> None:
    """Install the one JSON root handler at `settings.logging.level`, with the loaded key as a known secret, and
    capture warnings. A second call replaces the handler and keeps the root level the first one found."""
    root = logging.getLogger()
    installed = _installed(root)
    previous = installed[0].previous_level if installed else root.level
    for old in installed:
        root.removeHandler(old)
        old.close()
    key = settings.provider_api_key
    handler = _JsonHandler(stream if stream is not None else sys.stderr, previous)
    handler.setFormatter(JsonFormatter(known_secrets=(key.get_secret_value(),) if key is not None else ()))
    handler.setLevel(settings.logging.level)
    root.addHandler(handler)
    # The root's level too: a logger without its own level creates no record below it.
    root.setLevel(settings.logging.level)
    logging.captureWarnings(True)


def reset_logging() -> None:
    """Remove the handler configure_logging installed, give the root its earlier level back and stop capturing
    warnings, which restores `warnings.showwarning`."""
    root = logging.getLogger()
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
