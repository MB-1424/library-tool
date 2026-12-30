"""Every file operation of libtool/db, of the log files' opening, of the password command and of a photo that is stored,
shown or deleted (S-20), refused in turn, as Windows refuses a file that another program uses (S-18; owner, 2026-12-27,
decision 1 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r72]). Refused for a moment, all goes on as if nothing had been. Refused
for good, it waits as long as a write would, then says what `SCENES` lists, which is true, and the same thing done again
later ends well. A file that is to be deleted waits for the next look instead.

Python tells an audit hook of each file it opens, renames, deletes or locks, each folder it makes or removes and each
database it has SQLite open. What SQLite does to a file after that no hook sees: for that, and for Windows' own answers,
the tests at the end hold real files, which only CI's Windows job minds."""

import errno
import io
import logging
import mmap
import os
import re
import shutil
import sqlite3
import sys
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager, redirect_stdout
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from app_world import lines, log_of, settings_for
from database_world import (
    BACKEND,
    DAY,
    MAY_BE,
    NOW,
    PATIENT,
    SHORT,
    Clock,
    add_records,
    child,
    copy_of_a_crash,
    database_file,
    everything,
    heard,
    never_opened,
    restored,
    started,
    v2_file,
    whole,
)
from items_world import (
    COVER,
    GREEN,
    RED,
    TITLE,
    colour_of,
    files_in,
    files_of,
    items_on,
    left_without_a_row,
    photo,
    put,
)

from libtool.auth import sessions
from libtool.db import waiting
from libtool.db.backup import backups_in
from libtool.db.errors import DatabaseError
from libtool.db.instance import InstanceLock
from libtool.items.items import ItemError
from libtool.observability.logs import open_log_files, reset_logging
from libtool.settings import load_settings
from scripts import set_password as command
from scripts.restore import main

ONE_DAY = PATIENT.model_copy(update={"daily_backups_kept": 1, "busy_timeout_ms": 5_000})
OVER = NOW + timedelta(days=30)  # for a photo that is stored at NOW (D-21)
WAIT_S = 5.0  # of the settings above and of settings.toml, on the test's own clock
# A backup's time and digits and a photo's random name, which each run makes anew.
CHANGING = re.compile(r"-\d{8}T\d{12}Z|-[0-9a-f]{16}(?=\.db)|(?<=images/)[0-9a-f]{32}")


class Windows:
    """Refuses one of the operations it sees. Python never takes a hook away again: so there is one, and it rests except
    while a test is `watching`."""

    def __init__(self) -> None:
        self.watched = False
        self.refuse(Path(), -1, 0)
        sys.addaudithook(self._before)

    def refuse(self, folder: Path, at: int, times: int) -> None:
        self.folder, self.at, self.times = folder, at, times
        self.seen: list[str] = []

    @contextmanager
    def watching(self) -> Iterator[None]:
        self.watched = True
        try:
            yield
        finally:
            self.watched = False

    def _before(self, event: str, arguments: tuple[Any, ...]) -> None:
        if self.watched and (operation := self._operation(event, arguments)):
            self.seen.append(operation)
            if self.times and len(self.seen) > self.at >= 0 and operation == self.seen[self.at]:
                self.times -= 1
                raise _refusal(event)

    def _operation(self, event: str, arguments: tuple[Any, ...]) -> str | None:
        """What is done and to which file, or None for what no other program's use of a file can refuse."""
        if event in ("fcntl.flock", "msvcrt.locking"):
            return "lock data/instance.lock" if arguments[1] & 2 else None  # LOCK_EX and LK_NBLCK; not the release
        if event == "sqlite3.connect":
            file = str(arguments[0]).partition("?")[0]
            here = self.folder.as_uri() + "/"
            return f"sqlite {file.removeprefix(here)}" if file.startswith(here) else None
        named = event == "open" or (event.startswith("os.") and event not in ("os.listdir", "os.scandir"))
        if not named or not isinstance(arguments[0], str | bytes | os.PathLike):
            return None
        path = Path(os.fsdecode(arguments[0]))
        if not path.is_relative_to(self.folder):
            return None
        how = event.removeprefix("os.")
        if event == "open":
            how = "write" if arguments[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC) else "read"
        return f"{how} {path.relative_to(self.folder).as_posix()}"


def _refusal(event: str) -> Exception:
    """`open` and the lock say "permission denied" and no more; what `os` does brings Windows' own number."""
    if event == "sqlite3.connect":
        cannot = sqlite3.OperationalError("unable to open database file")
        cannot.sqlite_errorname, cannot.sqlite_errorcode = "SQLITE_CANTOPEN", sqlite3.SQLITE_CANTOPEN
        return cannot
    error = PermissionError(13, "synthetic")
    if event.startswith("os."):
        error.winerror = 32  # type: ignore[attr-defined,unused-ignore]
    return error


windows = Windows()

# --- what the program does with its files ---------------------------------------------------------------------------


def _v2(folder: Path) -> None:
    (folder / "data").mkdir()
    v2_file(database_file(folder / "data"))


def _crashed(folder: Path) -> None:
    """Upgraded, backed up on `DAY` in both folders, one record later, and one more that a crash left in the WAL."""
    program = folder / "program"
    program.mkdir()
    v2_file(database_file(program))
    with started(program, backup_dir=folder / "second") as database:
        database.back_up_daily(DAY)
        add_records(database, "later")
    with child("start", program) as process:
        assert heard(process) == "runs with 11"
        process.kill()
        process.wait()
    never_opened(program, folder / "data")


def _crashed_in_a_backup(folder: Path) -> None:
    _crashed(folder)
    (folder / "data" / "backups" / "library.partial").write_bytes(b"what the crash left")


def _start(folder: Path) -> object:
    with (
        windows.watching(),
        started(folder / "data", settings=ONE_DAY, backup_dir=folder / "second") as database,
        database.reading() as connection,
    ):
        return database.backups.problem or connection.execute("SELECT count(*) FROM records").fetchone()[0]


def _back_up(folder: Path, days: int) -> object:
    with started(folder / "data", settings=ONE_DAY, backup_dir=folder / "second") as database:
        with windows.watching():
            database.back_up_daily(DAY + timedelta(days=days))
        newest = [backups_in(place, "daily")[-1] for place in (folder / "data" / "backups", folder / "second")]
        return database.backups.problem or [whole(backup) for backup in newest]


def _restore(folder: Path, both: bool) -> object:
    [backup] = backups_in(folder / "data" / "backups", "daily")
    places = [backup, folder / "second" / backup.name] if both else [backup]
    now = NOW + timedelta(days=len(list((folder / "data").glob("replaced*"))))
    with windows.watching():
        restored(folder / "data", *places, now=now, wait_ms=ONE_DAY.busy_timeout_ms)
    return everything(database_file(folder / "data")) == everything(backup)


def _list(folder: Path) -> object:
    said = io.StringIO()
    with redirect_stdout(said), windows.watching():
        assert main([], {"DATA_DIR": str(folder / "data"), "BACKUP_DIR": str(folder / "second")}, None) == 0
    return [line.split("  ")[-1] for line in said.getvalue().splitlines()[:-1]]


def _set_password(folder: Path) -> object:
    said, environ = io.StringIO(), {"DATA_DIR": str(folder / "data"), "BACKUP_DIR": str(folder / "second")}
    with pytest.MonkeyPatch.context() as patch, redirect_stdout(said):
        patch.setattr(sessions, "hash_password", lambda password: "synthetic")  # a real one takes a quarter of a second
        with windows.watching():
            command.main([], BACKEND / "settings.toml", None, environ, lambda prompt: "synthetic password")
    return said.getvalue()


def _an_item(folder: Path, *photos: bytes) -> None:
    (folder / "data").mkdir()
    with items_on(folder / "data") as (_, items, item):
        for data in photos:
            put(items, item, TITLE, data)


def _put_a_photo(folder: Path) -> object:
    with items_on(folder / "data", ONE_DAY) as (_, items, item):
        try:
            with windows.watching():
                put(items, item, TITLE, photo(GREEN))
        except ItemError as error:
            assert {colour_of(folder / "data", stored) for stored in items.item(item).photos} <= {"red"}
            return str(error)
        return [colour_of(folder / "data", stored) for stored in items.item(item).photos]


def _show_a_photo(folder: Path) -> object:
    with items_on(folder / "data", ONE_DAY) as (_, items, item):
        [stored] = items.item(item).photos
        try:
            with windows.watching():
                return [len(items.picture(item, stored.id, small=small)) for small in (False, True)]
        except ItemError as error:
            return str(error)


def _an_item_and_a_photo_without_a_row(folder: Path) -> None:
    _an_item(folder, photo(RED))
    left_without_a_row(folder / "data", "a" * 32, NOW)


def _look_at_the_photos(folder: Path) -> object:
    settings = settings_for(folder / "data")
    with log_of(settings) as console, items_on(folder / "data", ONE_DAY) as (_, items, item):
        with windows.watching():
            items.delete_due(OVER)
        cut = [line for line in lines(console.getvalue()) if "cut short" in line["event"]]
        return "".join(line["fields"]["error"] for line in cut) or items.item(item).photos


def _open_logs(folder: Path) -> object:
    settings = load_settings(BACKEND / "settings.toml", None, {})
    try:
        with windows.watching():
            open_log_files(settings, folder / "data")
        logging.getLogger("libtool.synthetic").warning("a line")
    finally:
        reset_logging()
    return lines((folder / "data" / "logs" / "libtool.log").read_text(encoding="utf-8"))[-1]["event"]


# --- what it says when an operation stays refused -------------------------------------------------------------------

# By operation, a repeated one with its number; {} is the reason. None: it goes on, and ends as if undisturbed.
Said = Mapping[str, object]
LOCK: Said = {
    "write data/instance.lock": "DB_BUSY: DATA_DIR: its instance.lock cannot be opened ({})",
    "lock data/instance.lock": "INSTANCE_LOCKED: the program already runs on this DATA_DIR",
}
START: Said = {
    **LOCK,
    "write data/library.db": "DB_BUSY: library.db cannot be written ({})",
    "sqlite data/library.db": "DB_BUSY: the file is not free now ({})",
    "sqlite data/library.db 2": "DB_BUSY: the file is not free now ({})",  # the first read of the running program
}


NO_PASSWORD: Said = {operation: f"no password was changed: {says}\n" for operation, says in START.items()}
STOP_IT = "stop it first, with Ctrl-C in its window; then run this again\n"


def _backup(kind: str, says: str, by_sqlite: str) -> Said:
    """One backup and its second copy, which fails alone."""
    own = {
        "sqlite data/backups/library.partial": by_sqlite,
        "sqlite data/backups/library.partial 2": by_sqlite,
        "read data/backups/library.partial": says,
        "rename data/backups/library.partial": says,
    }
    second = (
        f"read second/library-{kind}.db",
        f"read data/backups/library-{kind}.db",
        "write second/library.partial",
        "write second/library.partial 2",
        "read second/library.partial",
        "rename second/library.partial",
    )
    return own | dict.fromkeys(second, "the second copy of a backup failed ({})")


NO_UPGRADE = "DB_BUSY: the backup before the upgrade failed, so nothing was changed ({})"
NO_BACKUP = "the daily backup failed ({})"
NOT_FREE = "the daily backup failed (the file is not free now ({}))"
NOT_COPIED = "DB_BUSY: the backup cannot be copied now ({}); nothing was changed"
NOT_MOVED = "DB_BUSY: the files cannot be moved ({}); nothing was changed"
NOT_FINISHED = "DB_BUSY: the files cannot be moved ({}); it is not finished: run the same command again"
RESTORE: Said = {
    **LOCK,
    "read data/backups/library-daily.db": "DB_BUSY: the backup cannot be read ({}); nothing was changed",
    "read data/backups/library-daily.db 2": NOT_COPIED,
    "write data/library.restoring": NOT_COPIED,
    "write data/library.restoring 2": NOT_COPIED,
    "read data/library.restoring": NOT_COPIED,
    "sqlite data/library.restoring": NOT_COPIED,
    "remove data/library.db-shm": NOT_MOVED,
    "mkdir data/replacing": NOT_MOVED,
    "rename data/library.db": NOT_MOVED,
    "rename data/library.db-wal": NOT_FINISHED,
    "rename data/replacing": NOT_FINISHED,
    "rename data/library.restoring": NOT_FINISHED,
}
NOT_STORED = "IMAGE_NOT_STORED: the photo's files cannot be written ({})"
NOT_SHOWN = "IMAGE_IN_USE: the photo's file cannot be read now ({})"
NO_LOGS = "DB_BUSY: DATA_DIR: its logs folder cannot be written ({})"
GOOD = "DATA_DIR: good, BACKUP_DIR: good"
HERE, THERE = "DATA_DIR: cannot be read ({}), BACKUP_DIR: good", "DATA_DIR: good, BACKUP_DIR: cannot be read ({})"

SCENES: dict[str, tuple[Callable[[Path], None], Callable[[Path], object], Said]] = {
    "a start with an upgrade": (
        _v2,
        _start,
        {**START, "mkdir data/backups": NO_UPGRADE, **_backup("before-upgrade", NO_UPGRADE, NO_UPGRADE)},
    ),
    "a start after a crash": (_crashed, _start, START),
    "the daily backup": (
        _crashed_in_a_backup,
        lambda folder: _back_up(folder, 1),
        {
            "sqlite data/library.db": NOT_FREE,
            "mkdir data/backups": None,  # it is there
            "remove data/backups/library.partial": NO_BACKUP,
            **_backup("daily", NO_BACKUP, NOT_FREE),
            "remove data/backups/library-daily.db": None,  # an old one: the next turn takes it
            "remove second/library-daily.db": None,
        },
    ),
    "the daily backup when it is there": (
        _crashed,
        lambda folder: _back_up(folder, 0),
        {
            "read data/backups/library-daily.db": None,  # another one is made
            "read second/library-daily.db": "the second copy of a backup failed ({})",
        },
    ),
    "a restore": (_crashed, lambda folder: _restore(folder, both=False), RESTORE),
    "a restore from the first of two folders": (
        _crashed,
        lambda folder: _restore(folder, both=True),
        {**RESTORE, "read data/backups/library-daily.db": None},  # it takes the second
    ),
    "the list of backups": (
        _crashed,
        _list,
        {
            "read data/backups/library-daily.db": [HERE, GOOD],
            "read second/library-daily.db": [THERE, GOOD],
            "read data/backups/library-before-upgrade.db": [GOOD, HERE],
            "read second/library-before-upgrade.db": [GOOD, THERE],
        },
    ),
    "a new password after a crash": (
        _crashed,
        _set_password,
        {**NO_PASSWORD, "lock data/instance.lock": f"{NO_PASSWORD['lock data/instance.lock']}{STOP_IT}"},
    ),
    "the first photo": (
        _an_item,
        _put_a_photo,
        {
            "sqlite data/library.db": "DB_BUSY: the file is not free now ({})",
            "mkdir data/images": NOT_STORED,
            "write data/images/.jpg": NOT_STORED,
            "write data/images/-small.jpg": NOT_STORED,
        },
    ),
    "a photo in the place of another": (
        lambda folder: _an_item(folder, photo(RED)),
        _put_a_photo,
        {
            "sqlite data/library.db": "DB_BUSY: the file is not free now ({})",
            "mkdir data/images": None,  # it is there
            "write data/images/.jpg": NOT_STORED,
            "write data/images/-small.jpg": NOT_STORED,
            "remove data/images/.jpg": None,  # the old one's: they are left, and the new photo is stored
            "remove data/images/-small.jpg": None,
        },
    ),
    "a photo that is shown": (
        lambda folder: _an_item(folder, photo(RED)),
        _show_a_photo,
        {
            "sqlite data/library.db": "DB_BUSY: the file is not free now ({})",
            "sqlite data/library.db 2": "DB_BUSY: the file is not free now ({})",
            "read data/images/.jpg": NOT_SHOWN,
            "read data/images/-small.jpg": NOT_SHOWN,
        },
    ),
    "the look at the photos": (
        _an_item_and_a_photo_without_a_row,
        _look_at_the_photos,
        {
            "sqlite data/library.db": "the file is not free now ({})",
            "remove data/images/.jpg": None,  # the item has it no more, and its files go at the next look
            "remove data/images/-small.jpg": None,
            "remove data/images/.jpg 2": None,
            "remove data/images/-small.jpg 2": None,
        },
    ),
    "the log files": (
        lambda folder: (folder / "data").mkdir(),
        _open_logs,
        dict.fromkeys(("mkdir data/logs", "write data/logs/libtool.log"), NO_LOGS),
    ),
}


def _named(seen: Sequence[str]) -> list[str]:
    names = [CHANGING.sub("", operation) for operation in seen]
    counts = [names[: at + 1].count(name) for at, name in enumerate(names)]
    return [name if count == 1 else f"{name} {count}" for name, count in zip(names, counts, strict=True)]


@pytest.mark.parametrize("scene", SCENES)
def test_each_refused_operation_is_tried_again_and_then_the_message_is_true(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, scene: str
) -> None:
    make, act, says = SCENES[scene]
    ready = tmp_path / "ready"
    (ready / "second").mkdir(parents=True)
    make(ready)
    clock = Clock(monkeypatch)
    monkeypatch.setattr(waiting, "ON_WINDOWS", True)

    def run(at: int, times: int) -> tuple[object, object, float]:
        """On a fresh copy: what came of it, what comes of it done again undisturbed, and how long the first took."""
        folder, began = tmp_path / f"{at} {times}", clock.now
        shutil.copytree(ready, folder)
        windows.refuse(folder, at, times)
        try:
            came = act(folder)
        except DatabaseError as error:
            came = str(error)
        waited = clock.now - began
        seen = windows.seen
        windows.refuse(folder, -1, 0)
        again = act(folder)
        windows.seen = seen
        return came, again, waited

    undisturbed, again, waited = run(-1, 0)
    assert (again, waited) == (undisturbed, 0)
    operations = _named(windows.seen)
    assert set(operations) == set(says)  # whoever adds an operation says here what its refusal does
    for at, operation in enumerate(operations):
        assert run(at, 3)[:2] == (undisturbed, undisturbed), f"{operation}: refused for a moment"
        came, again, waited = run(at, 10_000)
        reason = f"{'SQLITE_CANTOPEN' if operation.startswith('sqlite') else 'PermissionError'}: {MAY_BE}"
        expected = says[operation]
        if isinstance(expected, str):
            expected = expected.format(reason)
        elif isinstance(expected, list):
            expected = [state.format(reason) for state in expected]
        assert came == (undisturbed if expected is None else expected), f"{operation}: refused for good"
        assert not re.search("UNUSABLE|DAMAGED|damaged|cannot be used", str(came))
        assert expected is None or WAIT_S <= waited < WAIT_S * 1.1, f"{operation}: waited {waited} s"
        assert again == undisturbed, f"{operation}: done again"


def _sqlite(code: int) -> sqlite3.Error:
    error = sqlite3.OperationalError("synthetic")
    error.sqlite_errorcode = code
    return error


def _by_windows(number: int) -> OSError:
    error = PermissionError(errno.EACCES, "synthetic")
    error.winerror = number  # type: ignore[attr-defined,unused-ignore]
    return error


NEVER, ON_WINDOWS, EVERYWHERE = (False, False), (True, False), (True, True)


@pytest.mark.parametrize(
    ("error", "in_use"),
    [
        *[(OSError(number, "synthetic"), ON_WINDOWS) for number in (errno.EACCES, errno.EINVAL)],  # EINVAL: mapped
        *[(OSError(number, "synthetic"), NEVER) for number in (errno.ENOENT, errno.EEXIST, errno.ENOSPC, errno.EROFS)],
        *[(_by_windows(number), EVERYWHERE) for number in (5, 32, 33, 1224)],  # a number that only Windows gives
        *[(_by_windows(number), NEVER) for number in (3, 19, 112, 10013)],  # no path, read-only, full, a port refused
        *[(_sqlite(code), ON_WINDOWS) for code in (14, 2570, 1546)],  # cannot open, delete or empty a file
        *[(_sqlite(code), NEVER) for code in (5, 10, 13, 26, 778)],  # busy, any failure of the disk, full, no database
    ],
    ids=repr,
)
def test_what_counts_as_a_file_in_use(
    monkeypatch: pytest.MonkeyPatch, error: Exception, in_use: tuple[bool, bool]
) -> None:
    for on_windows, expected in zip((True, False), in_use, strict=True):
        monkeypatch.setattr(waiting, "ON_WINDOWS", on_windows)
        assert waiting.is_in_use(error) is expected


# --- real files and a real lock -------------------------------------------------------------------------------------


def test_a_start_waits_for_a_program_that_is_still_ending(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    ending = InstanceLock(tmp_path, PATIENT.busy_timeout_ms)
    waits = []

    def ends(seconds: float) -> None:
        waits.append(seconds)
        ending.release()

    monkeypatch.setattr(waiting, "sleep", ends)
    with started(tmp_path):
        assert len(waits) == 1


def _held(path: Path, how: str) -> Callable[[], None]:
    """Another program has it: open and shared with no one, or mapped into its memory. What is returned lets go."""
    if how == "mapped":
        with path.open("r+b") as file:
            return mmap.mmap(file.fileno(), 0).close
    if sys.platform == "win32":
        import _winapi

        null, there = _winapi.NULL, _winapi.OPEN_EXISTING
        handle = _winapi.CreateFile(str(path), _winapi.GENERIC_READ, 0, null, there, 0, null)
        return lambda: _winapi.CloseHandle(handle)
    return path.open("rb").close


@pytest.fixture
def hold(monkeypatch: pytest.MonkeyPatch) -> Iterator[Callable[[Path, str], None]]:
    """Hold a file until the program meets it and waits, which only Windows makes it do; so no speed matters."""
    held: list[Callable[[], None]] = []
    waits: list[float] = []

    def let_go(seconds: float = 0) -> None:
        waits.append(seconds)
        while held:
            held.pop()()

    monkeypatch.setattr(waiting, "sleep", let_go)
    yield lambda path, how: held.append(_held(path, how))
    assert bool(waits) == (sys.platform == "win32")
    let_go()


@pytest.mark.parametrize("name", ["instance.lock", "library.db", "library.db-wal", "library.db-shm"])
def test_a_start_waits_for_a_file_that_a_program_really_holds(
    tmp_path: Path, hold: Callable[[Path, str], None], name: str
) -> None:
    data_dir = copy_of_a_crash(tmp_path)
    (data_dir / "instance.lock").touch()
    hold(data_dir / name, "open")
    with started(data_dir) as database, database.reading() as connection:
        assert connection.execute("SELECT count(*) FROM records").fetchone() == (1,)


@pytest.mark.parametrize(
    ("name", "how"), [("the backup", "open"), ("library.partial", "open"), ("library.partial", "mapped")]
)
def test_a_second_copy_waits_for_a_file_that_a_program_really_holds(
    tmp_path: Path, hold: Callable[[Path, str], None], name: str, how: str
) -> None:
    data_dir, second = tmp_path / "data", tmp_path / "second"
    data_dir.mkdir()
    v2_file(database_file(data_dir))
    with started(data_dir) as database:
        database.back_up_daily(DAY)
    second.mkdir()
    (second / "library.partial").write_bytes(b"what a crash left")
    [backup] = backups_in(data_dir / "backups", "daily")
    hold(backup if name == "the backup" else second / name, how)
    with started(data_dir, backup_dir=second) as database:
        database.back_up_daily(DAY)
        assert database.backups.problem is None
    [copy] = backups_in(second)
    assert whole(copy)


@pytest.mark.parametrize(("end", "how"), [(".jpg", "open"), (".jpg", "mapped"), ("-small.jpg", "open")])
def test_a_photo_that_a_program_really_holds_is_replaced_and_its_files_can_go_later(
    tmp_path: Path, end: str, how: str
) -> None:
    with items_on(tmp_path) as (database, items, item):
        old, cover = put(items, item, TITLE, photo(RED)), put(items, item, COVER, photo(RED))
        let_go = _held(tmp_path / "images" / f"{old.file_name}{end}", how)
        new = put(items, item, TITLE, photo(GREEN))  # Windows refuses to delete the old one, and nobody waits for that
        let_go()
        assert items.item(item).photos == [cover, new]
        with database.reading() as connection:
            marks = connection.execute("SELECT removed_at IS NULL, purged_at IS NULL FROM item_images").fetchall()
        assert marks == [(0, sys.platform == "win32"), (1, 1), (1, 1)]
        items._files.delete(old.file_name)
    assert files_in(tmp_path) == files_of(cover, new)
    assert colour_of(tmp_path, new) == "green"


@pytest.mark.parametrize("end", [".jpg", "-small.jpg"])
def test_a_photo_that_a_program_really_holds_is_shown_once_it_lets_go(
    tmp_path: Path, hold: Callable[[Path, str], None], end: str
) -> None:
    with items_on(tmp_path) as (_, items, item):
        stored = put(items, item, TITLE, photo(RED))
        file = tmp_path / "images" / f"{stored.file_name}{end}"
        whole = file.read_bytes()
        hold(file, "open")
        assert items.picture(item, stored.id, small=end == "-small.jpg") == whole


@pytest.mark.parametrize("end", [".jpg", "-small.jpg"])
def test_a_photo_that_a_program_really_holds_for_too_long_is_told_and_shown_at_the_next_try(
    tmp_path: Path, end: str
) -> None:
    with items_on(tmp_path, SHORT) as (_, items, item):
        stored = put(items, item, TITLE, photo(RED))
        file = tmp_path / "images" / f"{stored.file_name}{end}"
        whole = file.read_bytes()
        let_go = _held(file, "open")  # until the answer has come
        try:
            shown: object = items.picture(item, stored.id, small=end == "-small.jpg")
        except ItemError as error:
            shown = str(error)
        let_go()
        assert shown == (NOT_SHOWN.format(f"PermissionError: {MAY_BE}") if sys.platform == "win32" else whole)
        assert items.picture(item, stored.id, small=end == "-small.jpg") == whole


@pytest.mark.parametrize(("end", "how"), [(".jpg", "open"), (".jpg", "mapped"), ("-small.jpg", "open")])
def test_a_photo_that_a_program_really_holds_when_its_days_are_over_goes_at_the_next_look(
    tmp_path: Path, end: str, how: str
) -> None:
    with items_on(tmp_path) as (_, items, item):
        stored, without_a_row = put(items, item, TITLE, photo(RED)), "a" * 32
        left_without_a_row(tmp_path, without_a_row, NOW)
        held = [tmp_path / "images" / f"{name}{end}" for name in (stored.file_name, without_a_row)]
        let_go = [_held(file, how) for file in held]
        items.delete_due(OVER)
        for lets_go in let_go:
            lets_go()
        assert items.item(item).photos == []
        assert [file.exists() for file in held] == [sys.platform == "win32"] * 2
        items.delete_due(OVER + timedelta(hours=1))
        assert files_in(tmp_path) == set()
