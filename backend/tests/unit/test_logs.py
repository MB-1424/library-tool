"""The console log on synthetic values only (S-38 AC-1, AC-5, AC-6 and AC-7's level part): one redacted JSON line per
record on stderr, warnings joining it, the CONFIG_INVALID startup line and S-09's decode timeout as a line. Every test
gets back the logging and warnings state it changes (the autouse `logging_state` fixture); a warnings test sets its own
filter, since pytest turns every warning into an error."""

import asyncio
import errno
import io
import json
import logging
import math
import re
import struct
import sys
import threading
import warnings
import zlib
from collections.abc import Iterator, Mapping
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from libtool.images import normalize
from libtool.images.decode import decode_image
from libtool.images.errors import ImageError, ImageErrorCode
from libtool.images.normalize import ImageRole, normalize_image_async
from libtool.observability.logs import JsonFormatter, configure_logging, reset_logging, write_startup_error
from libtool.settings import ImageSettings, Settings, SettingsError, load_settings

BACKEND = Path(__file__).resolve().parents[2]
COMMITTED = load_settings(BACKEND / "settings.toml", None, {})
# Synthetic secrets, built at runtime so that no committed string matches the doc lint's item 6 pattern (MF-47).
FAKE_KEY = "-".join(["sk", "ant", "test", "x" * 24])
LOADED = "".join(["loaded", "K" * 12, "7" * 12])  # in no known format: only the loaded-key rule finds it
ARABIC = "نص تجريبي"  # synthetic: "test text"
LINE_BREAKS = {"line feed": "\n", "carriage return": "\r", "U+2028": "\u2028", "U+2029": "\u2029", "U+0085": "\x85"}
LEVELS = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z")


@pytest.fixture(autouse=True)
def logging_state() -> Iterator[None]:
    """Puts back what these tests change: the root's handlers and level, the `py.warnings` logger's handlers (logging
    gives it a NullHandler at the first captured warning), `warnings.showwarning` and logging's disable level."""
    root, py_warnings = logging.getLogger(), logging.getLogger("py.warnings")
    handlers, level, warning_handlers = root.handlers[:], root.level, py_warnings.handlers[:]
    showwarning, disabled = warnings.showwarning, root.manager.disable
    yield
    reset_logging()
    logging.disable(disabled)
    root.handlers[:] = handlers
    root.setLevel(level)
    py_warnings.handlers[:] = warning_handlers
    warnings.showwarning = showwarning


def _settings(level: str = "INFO") -> Settings:
    return COMMITTED.model_copy(update={"logging": COMMITTED.logging.model_copy(update={"level": level})})


def _no_constant(name: str) -> object:
    raise AssertionError(f"{name} is not strict JSON")


def _lines(capsys: pytest.CaptureFixture[str]) -> list[Any]:
    """Every line on stderr, each strict JSON: stderr holds nothing but these lines."""
    err = capsys.readouterr().err
    assert err.isascii()
    assert err == "" or err.endswith("\n")
    return [json.loads(line, parse_constant=_no_constant) for line in err.splitlines()]


def _ours(handler: logging.Handler) -> bool:
    return isinstance(handler.formatter, JsonFormatter)


# --- AC-1: the line ------------------------------------------------------------------------------------------------


def test_a_record_is_one_ascii_json_line_with_the_decided_keys(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(_settings())
    before = datetime.now(UTC)
    logging.getLogger("libtool.synthetic").info("synthetic event", extra={"college": ARABIC, "count": 3})
    after = datetime.now(UTC)
    [line] = _lines(capsys)
    assert list(line) == ["time", "level", "logger", "event", "fields"]
    assert TIME.fullmatch(line["time"])
    assert (
        before.replace(microsecond=before.microsecond // 1000 * 1000) <= datetime.fromisoformat(line["time"]) <= after
    )
    assert (line["level"], line["logger"], line["event"]) == ("INFO", "libtool.synthetic", "synthetic event")
    assert line["fields"] == {"college": ARABIC, "count": 3}  # Arabic round-trips through the ASCII line


@pytest.mark.parametrize("name", list(LINE_BREAKS))
def test_a_line_break_in_a_message_a_field_or_an_exception_never_splits_the_line(
    name: str, capsys: pytest.CaptureFixture[str]
) -> None:
    char = LINE_BREAKS[name]
    configure_logging(_settings())
    log = logging.getLogger("libtool.synthetic")
    message = f"event{char}continued"  # built at runtime; the scan of libtool/ and evals/ keeps their messages literal
    log.info(message, extra={"detail": f"field{char}continued"})
    try:
        raise ValueError(f"exception{char}continued")
    except ValueError:
        log.exception("failed")
    lines = _lines(capsys)  # str.splitlines, which splits on all five, sees two lines; json.loads reads each
    assert len(lines) == 2
    assert (lines[0]["event"], lines[0]["fields"]) == (f"event{char}continued", {"detail": f"field{char}continued"})
    assert f"ValueError: exception{char}continued" in lines[1]["exception"]
    assert list(lines[1]) == ["time", "level", "logger", "event", "fields", "exception"]


def test_the_exception_holds_its_chain_and_notes_redacted_never_a_cached_exc_text() -> None:
    try:
        try:
            raise KeyError("first cause")
        except KeyError as cause:
            error = ValueError(f"second, with {FAKE_KEY}")
            error.add_note("a synthetic note")
            raise error from cause
    except ValueError:
        record = logging.LogRecord("libtool.synthetic", logging.ERROR, __file__, 1, "failed", None, sys.exc_info())
    record.exc_text = "a stale text that another formatter cached"
    text = json.loads(JsonFormatter().format(record))["exception"]
    assert "KeyError: 'first cause'" in text
    assert "The above exception was the direct cause of the following exception" in text
    assert "ValueError: second, with [redacted: key]" in text
    assert "a synthetic note" in text
    assert FAKE_KEY not in text
    assert "stale" not in text
    assert record.exc_text == "a stale text that another formatter cached"  # never read, never written


def test_a_home_folder_never_reaches_a_line(tmp_path: Path) -> None:
    # I-50: a traceback's frames, a stack and a warning's source name files under the account's home folder.
    source = "C:\\Users\\Synthetic Person\\libtool\\app.py"
    code = compile("raise ValueError('synthetic')", source, "exec")
    try:
        exec(code)  # noqa: S102 - the one way to give a frame another system's path
    except ValueError:
        record = logging.LogRecord("libtool.synthetic", logging.ERROR, source, 1, "failed", None, sys.exc_info())
    record.stack_info = f'Stack (most recent call last):\n  File "{source}", line 1'
    record.__dict__["file"] = Path("/home/synthetic/data").as_posix()
    line = json.loads(JsonFormatter().format(record))
    assert 'File "~\\libtool\\app.py", line 1' in line["exception"]
    assert line["stack"] == 'Stack (most recent call last):\n  File "~\\libtool\\app.py", line 1'
    assert line["fields"] == {"file": "~/data"}
    assert "ynthetic Person" not in json.dumps(line)


def test_non_finite_floats_other_objects_and_a_cycle_give_a_line(capsys: pytest.CaptureFixture[str]) -> None:
    loop: dict[str, object] = {}
    loop["self"] = loop
    fields = {"nan": math.nan, "inf": math.inf, "ninf": -math.inf, "thing": object(), "loop": loop}
    configure_logging(_settings())
    logging.getLogger("libtool.synthetic").info("values", extra=fields)
    [line] = _lines(capsys)  # parsed strictly: no NaN or Infinity constant
    assert line["fields"] == {
        "nan": "NaN",
        "inf": "Infinity",
        "ninf": "-Infinity",
        "thing": "[object: object]",
        "loop": {"self": "[cycle]"},
    }


class _Broken(Mapping[str, object]):
    """A mapping that fails when read, as a broken third-party object might."""

    def __getitem__(self, key: str) -> object:
        raise RuntimeError("synthetic")

    def __iter__(self) -> Iterator[str]:
        raise RuntimeError("synthetic")

    def __len__(self) -> int:
        return 1


def test_a_record_that_cannot_be_formatted_still_gives_a_line(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(_settings())
    logging.getLogger("libtool.synthetic").warning("broken", extra={"data": _Broken()})
    [line] = _lines(capsys)  # and no traceback on stderr
    del line["time"]
    assert line == {
        "level": "WARNING",
        "logger": "libtool.synthetic",
        "event": "[record not formatted: RuntimeError]",
        "fields": {},
    }


def test_a_third_party_records_arguments_stay_data(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(_settings())
    logging.getLogger("thirdparty").info("sent %s in %d parts", f"Bearer {FAKE_KEY}", 3)
    [line] = _lines(capsys)
    assert line["event"] == "sent %s in %d parts"  # the literal message, never formatted with its arguments
    assert line["fields"] == {"args": ["Bearer [redacted: key]", 3]}


def test_every_value_passes_the_redaction_with_the_loaded_key(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / ".env").write_text(f"PROVIDER_API_KEY={LOADED}\n", encoding="utf-8")
    configure_logging(load_settings(BACKEND / "settings.toml", tmp_path / ".env", {}))
    fields = {"set-cookie": "sid=" + "s" * 12, "abstract": ARABIC, "image": b"\xff" * 64, "detail": "Cookie: a=b\nnext"}
    message = "upstream echoed " + LOADED  # a message that, against the rule, quotes a value: the key still goes
    logging.getLogger("libtool.synthetic").warning(message, extra=fields)
    [line] = _lines(capsys)
    assert line["event"] == "upstream echoed [redacted: key]"
    assert line["fields"] == {
        "set-cookie": "[redacted]",
        "abstract": f"[redacted: {len(ARABIC)} characters]",
        "image": "[redacted: 64 bytes]",
        "detail": "Cookie: [redacted]\nnext",
    }


# --- S-18: a line that cannot be written (I-83) ----------------------------------------------------------------------


class _FullDisk(io.StringIO):
    """A stream whose disk is full."""

    def write(self, text: str) -> int:
        raise OSError(errno.ENOSPC, f"No space left on device, while writing {text}")


def test_a_line_that_cannot_be_written_leaves_a_fixed_line_never_the_message(
    capsys: pytest.CaptureFixture[str],
) -> None:
    configure_logging(_settings(), stream=_FullDisk())
    logging.getLogger("thirdparty").warning("sending %s", f"Bearer {FAKE_KEY}", extra={"abstract": ARABIC})
    [line] = _lines(capsys)  # one JSON line and nothing else: no traceback, no message, no argument
    assert (line["level"], line["logger"]) == ("ERROR", "libtool.observability.logs")
    assert line["event"] == "a log line could not be written"
    assert line["fields"] == {"error": "OSError", "errno": errno.ENOSPC}


def test_a_line_that_stderr_itself_refuses_stops_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "stderr", _FullDisk())
    configure_logging(_settings())
    logging.getLogger("libtool.synthetic").error("synthetic event")  # raises nothing


# --- AC-5: warnings ------------------------------------------------------------------------------------------------


def test_a_warning_becomes_one_py_warnings_line_and_the_reset_restores_showwarning(
    capsys: pytest.CaptureFixture[str],
) -> None:
    original = warnings.showwarning
    configure_logging(_settings())
    assert warnings.showwarning is not original
    with warnings.catch_warnings():
        warnings.simplefilter("always")
        warnings.warn("a synthetic warning", UserWarning, stacklevel=1)
    [line] = _lines(capsys)  # nothing else on stderr
    assert (line["level"], line["logger"], line["fields"]) == ("WARNING", "py.warnings", {})
    assert "UserWarning: a synthetic warning" in line["event"]
    reset_logging()
    assert warnings.showwarning is original


def _png_header(width: int, height: int) -> bytes:
    """A PNG whose header announces width x height RGB pixels and holds none: Pillow checks the size at open."""

    def chunk(kind: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", zlib.crc32(kind + payload))

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(b"")) + chunk(b"IEND", b"")


def test_pillows_bomb_warning_becomes_one_line_and_the_decode_still_refuses(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(_settings())
    with warnings.catch_warnings():
        warnings.simplefilter("always")
        with pytest.raises(ImageError) as caught:
            decode_image(_png_header(10_000, 10_000), COMMITTED.images.max_pixels)  # 100 MP
    assert caught.value.code is ImageErrorCode.TOO_MANY_PIXELS
    [line] = _lines(capsys)  # nothing else on stderr
    assert (line["level"], line["logger"]) == ("WARNING", "py.warnings")
    assert "DecompressionBombWarning" in line["event"]


# --- AC-6: the two sources -----------------------------------------------------------------------------------------


def test_the_decode_timeout_record_is_one_line_as_decided(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    release = threading.Event()

    def stuck(data: bytes, role: ImageRole, settings: ImageSettings) -> None:
        release.wait(10)  # a decode that hangs, released below so the event loop can close its thread pool

    monkeypatch.setattr(normalize, "normalize_image", stuck)
    images = COMMITTED.images.model_copy(update={"decode_timeout_s": 0.2})
    configure_logging(_settings())

    async def attempt() -> ImageErrorCode:
        with pytest.raises(ImageError) as caught:
            await normalize_image_async(b"synthetic", ImageRole.COVER, images)
        release.set()
        return caught.value.code

    assert asyncio.run(attempt()) is ImageErrorCode.DECODE_TIMEOUT
    [line] = _lines(capsys)
    assert (line["level"], line["logger"]) == ("WARNING", "libtool.images.normalize")
    assert line["event"] == "image normalization passed its timeout; its thread runs on"
    assert line["fields"] == {"role": "cover", "source_bytes": 9, "timeout_s": 0.2}


@pytest.mark.parametrize("state", ["none configured", *LEVELS, "logging disabled"])
def test_a_settings_error_gives_one_config_invalid_line_in_any_state(
    state: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / ".env").write_text("COLOUR=1\n", encoding="utf-8")
    with pytest.raises(SettingsError) as caught:
        load_settings(BACKEND / "settings.toml", tmp_path / ".env", {"ANTHROPIC_API_KEY": FAKE_KEY})
    error = caught.value
    assert len(error.problems) == 2  # the refused name and the unknown setting
    if state == "logging disabled":
        configure_logging(_settings())
        logging.disable(logging.CRITICAL)  # no record of any level gets through logging now
    elif state != "none configured":
        configure_logging(_settings(state))
    write_startup_error(error)
    [line] = _lines(capsys)
    assert (line["level"], line["logger"]) == ("CRITICAL", "libtool.settings")
    assert line["event"] == "configuration invalid; the process exits"
    assert line["fields"] == {"code": "CONFIG_INVALID", "problems": error.problems}
    assert FAKE_KEY not in json.dumps(line)


# --- AC-7: the level and the one handler ---------------------------------------------------------------------------


@pytest.mark.parametrize("level", LEVELS)
def test_a_record_below_the_level_is_dropped(level: str, capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging(_settings(level))
    log = logging.getLogger("libtool.synthetic")
    for name in LEVELS:
        log.log(logging.getLevelNamesMapping()[name], name.lower())
    assert [line["level"] for line in _lines(capsys)] == LEVELS[LEVELS.index(level) :]


def test_a_second_configuration_replaces_the_handler_and_the_reset_restores_the_root(
    capsys: pytest.CaptureFixture[str],
) -> None:
    root = logging.getLogger()
    level, foreign = root.level, [handler for handler in root.handlers if not _ours(handler)]
    configure_logging(_settings("INFO"))
    configure_logging(_settings("ERROR"))
    assert len([handler for handler in root.handlers if _ours(handler)]) == 1
    assert root.level == logging.ERROR
    logging.getLogger("libtool.synthetic").warning("dropped at ERROR")
    logging.getLogger("libtool.synthetic").error("kept")
    assert [line["event"] for line in _lines(capsys)] == ["kept"]  # one handler, so one line
    reset_logging()
    assert [handler for handler in root.handlers if _ours(handler)] == []
    assert root.level == level
    assert [handler for handler in root.handlers if not _ours(handler)] == foreign  # pytest's handlers untouched
