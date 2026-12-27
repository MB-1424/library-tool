"""The server's log files (S-18 AC-3; CLAUDE_V3 §4.11): the lines of the console, redacted alike; the turn-over at the
size, the number kept; and no line lost, no file deleted, when a rename, a write or an opening fails. Synthetic values
in temporary folders only. The sizes here are far below what [logging] accepts, so a few lines fill a file."""

import errno
import io
import json
import logging
import re
import sys
import warnings
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from libtool.db.errors import DatabaseError
from libtool.observability import logs
from libtool.observability.logs import configure_logging, open_log_files, reset_logging
from libtool.settings import Settings, SettingsError, load_settings

BACKEND = Path(__file__).resolve().parents[2]
# Synthetic secrets, built at runtime so that no committed string matches the doc lint's item 6 pattern (MF-47).
FAKE_KEY = "-".join(["sk", "ant", "test", "x" * 24])
LOADED = "".join(["loaded", "K" * 12, "7" * 12])  # in no known format: only the loaded-key rule finds it
FULL = re.compile(r"libtool-\d{8}T\d{12}Z\.log")
LOG = logging.getLogger("libtool.synthetic")


@pytest.fixture(autouse=True)
def closed_at_the_end() -> Iterator[None]:
    yield
    reset_logging()


def _settings(size: int = 2_000, kept: int = 3) -> Settings:
    settings = load_settings(BACKEND / "settings.toml", None, {"PROVIDER_API_KEY": LOADED})
    small = settings.logging.model_copy(update={"file_max_bytes": size, "files_kept": kept})
    return settings.model_copy(update={"logging": small})


def _start(data_dir: Path, settings: Settings) -> io.StringIO:
    """The console, kept in a stream of its own, and the files: stderr then holds only what a failed write leaves."""
    console = io.StringIO()
    configure_logging(settings, stream=console)
    open_log_files(settings, data_dir)
    return console


def _files(data_dir: Path) -> list[Path]:
    """The log files, the oldest first and the one being written last."""
    folder = data_dir / "logs"
    return [*sorted(path for path in folder.iterdir() if FULL.fullmatch(path.name)), folder / "libtool.log"]


def _numbers(files: list[Path]) -> list[int]:
    lines = [json.loads(line) for path in files for line in path.read_text(encoding="utf-8").splitlines()]
    return [line["fields"]["number"] for line in lines]


def _write(numbers: range) -> None:
    for number in numbers:
        LOG.info("synthetic event", extra={"number": number})


def test_the_file_holds_the_consoles_lines_redacted_alike(tmp_path: Path) -> None:
    console = _start(tmp_path, _settings(size=100_000))
    try:
        raise ValueError(f"synthetic, with {LOADED}, in /Users/synthetic/app.py")
    except ValueError:
        LOG.exception("failed", extra={"abstract": "نص تجريبي", "detail": f"Bearer {FAKE_KEY}", "college": "كلية"})
    LOG.debug("below the level")
    with warnings.catch_warnings():
        warnings.simplefilter("always")
        warnings.warn("a synthetic warning", UserWarning, stacklevel=1)
    [file] = _files(tmp_path)
    text = file.read_text(encoding="utf-8")
    assert text == console.getvalue()
    assert text.isascii()
    [failed, warning] = [json.loads(line) for line in text.splitlines()]
    assert failed["fields"] == {
        "abstract": "[redacted: 9 characters]",
        "detail": "Bearer [redacted: key]",
        "college": "كلية",
    }
    assert "ValueError: synthetic, with [redacted: key], in ~/app.py" in failed["exception"]
    assert warning["logger"] == "py.warnings"
    assert not any(secret in text for secret in (LOADED, FAKE_KEY, "/Users/synthetic"))


def test_the_files_turn_over_at_their_size_and_keep_their_number(tmp_path: Path) -> None:
    _start(tmp_path, _settings(size=2_000, kept=3))
    others = [tmp_path / "logs" / name for name in ("libtool-copy.log", "libtool.log.1", "notes.txt")]
    for other in others:
        other.write_text("someone else's", encoding="utf-8")
    _write(range(100))
    files = _files(tmp_path)
    assert len(files) == 3
    assert all(0 < path.stat().st_size <= 2_000 for path in files)
    numbers = _numbers(files)
    assert numbers == list(range(numbers[0], 100))  # the newest lines, in order, none missing between two files
    assert all(path.read_text(encoding="utf-8") == "someone else's" for path in others)


def test_a_restart_goes_on_in_the_same_file(tmp_path: Path) -> None:
    for numbers in (range(2), range(2, 4)):
        _start(tmp_path, _settings())
        _write(numbers)
        reset_logging()
    assert _numbers(_files(tmp_path)) == [0, 1, 2, 3]
    LOG.error("after the reset")
    assert _numbers(_files(tmp_path)) == [0, 1, 2, 3]


def test_a_second_opening_replaces_the_first(tmp_path: Path) -> None:
    settings = _settings()
    _start(tmp_path, settings)
    open_log_files(settings, tmp_path)
    _write(range(1))
    assert _numbers(_files(tmp_path)) == [0]


def test_a_reader_that_holds_the_file_open_costs_no_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    # Windows refuses to rename a file another program holds; macOS and Linux rename it. Both keep every line.
    _start(tmp_path, _settings(size=1_000, kept=50))
    _write(range(3))
    with (tmp_path / "logs" / "libtool.log").open(encoding="utf-8"):
        _write(range(3, 40))
    _write(range(40, 60))
    assert _numbers(_files(tmp_path)) == list(range(60))
    assert len(_files(tmp_path)) > 1
    assert capsys.readouterr().err == ""


def test_a_rename_that_fails_deletes_nothing_and_the_file_grows_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _start(tmp_path, _settings(size=1_000, kept=3))
    _write(range(30))
    before = {path: path.read_bytes() for path in _files(tmp_path)[:-1]}
    first = _numbers(_files(tmp_path))[0]
    assert len(before) == 2

    def held(self: Path, target: Path) -> Path:
        raise PermissionError(errno.EACCES, "held by another program")

    with monkeypatch.context() as patch:
        patch.setattr(Path, "rename", held)
        _write(range(30, 80))
    assert {path: path.read_bytes() for path in _files(tmp_path)[:-1]} == before
    assert _numbers(_files(tmp_path)) == list(range(first, 80))
    assert _files(tmp_path)[-1].stat().st_size > 1_000
    assert capsys.readouterr().err == ""
    _write(range(80, 81))  # let go of: the next line turns the file over
    assert _numbers(_files(tmp_path)[-1:]) == [80]


def test_a_write_that_fails_costs_that_line_only_and_never_shows_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    # I-83 at a turn-over on a full disk: the old file is let go of and the new one cannot be opened.
    console = _start(tmp_path, _settings(size=1_000, kept=50))
    _write(range(3))

    def full(self: logging.FileHandler) -> Any:
        raise OSError(errno.ENOSPC, "No space left on device", self.baseFilename)

    with monkeypatch.context() as patch:
        patch.setattr(logs._LogFiles, "_open", full)
        LOG.error("a synthetic event " * 60, extra={"number": 3, "detail": FAKE_KEY})
    [line] = [json.loads(line) for line in capsys.readouterr().err.splitlines()]
    assert (line["event"], line["fields"]) == (logs.UNWRITTEN_EVENT, {"error": "OSError", "errno": errno.ENOSPC})
    _write(range(4, 6))
    assert _numbers(_files(tmp_path)) == [0, 1, 2, 4, 5]
    assert len(console.getvalue().splitlines()) == 6  # the console has the line that the file missed
    assert capsys.readouterr().err == ""


class _FailingClose(io.StringIO):
    """A full file whose last bytes the disk refuses when it is closed."""

    def close(self) -> None:
        if not self.closed:
            super().close()  # as a real file does: closed, and the error raised
            raise OSError(errno.ENOSPC, "No space left on device")


def test_a_full_file_that_cannot_be_closed_costs_one_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    _start(tmp_path, _settings())
    [files] = [handler for handler in logging.getLogger().handlers if isinstance(handler, logs._LogFiles)]
    files.close()
    full = _FailingClose()
    full.write("x" * 2_000)
    files.stream = full  # type: ignore[assignment]
    _write(range(3))
    assert _numbers(_files(tmp_path)) == [1, 2]
    [line] = [json.loads(line) for line in capsys.readouterr().err.splitlines()]
    assert line["fields"] == {"error": "OSError", "errno": errno.ENOSPC}


MAY_BE = "another program may be using it, or this account may have no right to it"
# Windows gives a folder where the file belongs the same number as a file in use, so there it waits first.
IN_USE = f"DB_BUSY: {{}} (PermissionError: {MAY_BE})"
NO_FILE = IN_USE if sys.platform == "win32" else "CONFIG_INVALID: {} (IsADirectoryError)"


@pytest.mark.parametrize(
    ("in_the_way", "says"), [("logs", "CONFIG_INVALID: {} (FileExistsError)"), ("logs/libtool.log", NO_FILE)]
)
def test_a_logs_folder_that_cannot_be_written_is_named_without_its_path(
    tmp_path: Path, in_the_way: str, says: str
) -> None:
    if in_the_way == "logs":
        (tmp_path / "logs").touch()  # a file where the folder belongs
    else:
        (tmp_path / in_the_way).mkdir(parents=True)  # a folder where the file belongs
    settings = _settings()
    short = settings.model_copy(update={"database": settings.database.model_copy(update={"busy_timeout_ms": 1})})
    configure_logging(short, stream=io.StringIO())
    with pytest.raises((SettingsError, DatabaseError)) as caught:
        open_log_files(short, tmp_path)
    assert str(caught.value) == says.format("DATA_DIR: its logs folder cannot be written")
    assert caught.value.__cause__ is None
