"""The backups (S-18 AC-9; CLAUDE_V3 §4.8) on synthetic data: one a day and one before each upgrade, each checked; the
number kept, with the newest good one always among them; the second folder; and a failure that is logged, kept for
readiness and stops nothing. No test waits for a day: the day is passed in."""

import json
import logging
import re
import sqlite3
import sys
from collections.abc import Callable
from contextlib import closing
from datetime import timedelta
from pathlib import Path, PureWindowsPath

import pytest
from database_world import (
    ACCOUNT,
    DAY,
    MAY_BE,
    PATIENT,
    Clock,
    add_records,
    database_file,
    everything,
    names,
    names_folder,
    started,
    v2_file,
    whole,
    windows_says_in_use,
)
from fastapi.responses import JSONResponse

from libtool.db.backup import backups_in, made_at
from libtool.db.connection import Mode, connect
from libtool.observability.logs import JsonFormatter

DISK_FULL = "the daily backup failed (SQLITE_FULL)"


def _in(data_dir: Path) -> list[Path]:
    return backups_in(data_dir / "backups")


def _days(data_dir: Path) -> list[str]:
    return [f"{made_at(backup):%Y-%m-%d}" for backup in _in(data_dir)]


def _records(backup: Path) -> int:
    return len(everything(backup)["records"])


def _damage(path: Path, at: int = -100) -> None:
    data = bytearray(path.read_bytes())
    data[at] ^= 1
    path.write_bytes(data)


def _full_disk(monkeypatch: pytest.MonkeyPatch) -> None:
    def connect_or_not(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
        connection = connect(path, mode, busy_timeout_ms)
        if mode == "rwc":
            connection.execute("PRAGMA max_page_count = 2")  # SQLite then fails as on a full disk
        return connection

    monkeypatch.setattr("libtool.db.backup.connect", connect_or_not)


def test_a_backup_holds_every_value_and_no_file_is_left_beside_it(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    with started(tmp_path) as database:
        add_records(database, "عنوان تجريبي", "a second")
        database.back_up_daily(DAY)
        assert (database.backups.problem, database.backups.last()) == (None, DAY)
    upgrade, daily = sorted(_in(tmp_path), key=lambda backup: "daily" in backup.name)
    assert re.fullmatch(r"library-20270301T073000000000Z-daily-[0-9a-f]{16}\.db", daily.name)
    assert everything(daily) == everything(database_file(tmp_path))
    assert (_records(upgrade), _records(daily)) == (9, 11)
    for backup in (upgrade, daily):
        assert whole(backup)
        assert backup.read_bytes()[18:20] == b"\1\1"  # without the mark of a file that uses a WAL
    assert names(tmp_path / "backups") == {upgrade.name, daily.name}


def test_one_a_day(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    midnight = DAY.replace(hour=0, minute=0)
    with started(tmp_path) as database:
        for moment in (midnight, DAY, midnight + timedelta(days=1, microseconds=-1), midnight + timedelta(days=1)):
            database.back_up_daily(moment)
    assert [made_at(backup) for backup in _in(tmp_path) if "daily" in backup.name] == [
        midnight,
        midnight + timedelta(days=1),
    ]


def test_a_backup_during_a_write_holds_what_was_stored_and_holds_up_nothing(tmp_path: Path) -> None:
    with started(tmp_path) as database:
        add_records(database, "stored")
        with database.writing() as connection:
            connection.execute("UPDATE records SET final_json = 'not stored yet'")
            database.back_up_daily(DAY)  # in the middle of the write, which neither waits for it nor loses anything
            [backup] = _in(tmp_path)
            assert everything(backup)["records"][0][7] == b'{"title": "stored"}'
    assert everything(database_file(tmp_path))["records"][0][7] == b"not stored yet"


@pytest.mark.parametrize("first", ["a record", "an account"])
def test_a_brand_new_database_gets_no_backup_until_it_holds_something(tmp_path: Path, first: str) -> None:
    with started(tmp_path) as database:
        database.back_up_daily(DAY)
        assert not (tmp_path / "backups").exists()
        assert (database.backups.problem, database.backups.last()) == (None, None)
        if first == "a record":
            add_records(database, "the first")
        else:
            with database.writing() as connection:
                insert = "INSERT INTO users (username, password_hash, display_name) VALUES (?, ?, ?)"
                connection.execute(insert, ACCOUNT)
        database.back_up_daily(DAY)
        assert len(_in(tmp_path)) == 1


def test_thirty_days_stay_and_only_the_oldest_daily_ones_go(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path), records=1)
    others = ("library-copy.db", "library-20200101T000000000000Z-daily.db", "library.db", "notes.txt")
    with started(tmp_path) as database:
        for name in others:
            (tmp_path / "backups" / name).write_text("someone else's", encoding="utf-8")
        for number in range(35):
            database.back_up_daily(DAY + timedelta(days=number))
            add_records(database, f"of day {number + 1}")
    daily = backups_in(tmp_path / "backups", "daily")
    assert [made_at(backup) for backup in daily] == [DAY + timedelta(days=number) for number in range(5, 35)]
    # Day n's backup holds V2's one record and those of the n days before: each is its own day's, and each is whole.
    assert [_records(backup) for backup in daily] == list(range(6, 36))
    assert all(whole(backup) for backup in daily)
    assert len(backups_in(tmp_path / "backups", "before-upgrade")) == 1  # the oldest of all by content, not of its kind
    assert all((tmp_path / "backups" / name).read_text(encoding="utf-8") == "someone else's" for name in others)


def test_ten_backups_before_an_upgrade_stay_and_no_daily_one_goes_for_them(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    with started(tmp_path) as database:
        database.back_up_daily(DAY)
    for records in range(1, 13):
        database_file(tmp_path).unlink()
        v2_file(database_file(tmp_path), records=records)
        with started(tmp_path):
            pass
    assert [_records(backup) for backup in backups_in(tmp_path / "backups", "before-upgrade")] == list(range(3, 13))
    assert len(backups_in(tmp_path / "backups", "daily")) == 1


def test_a_clock_set_back_never_costs_the_newest_backup(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    settings = PATIENT.model_copy(update={"daily_backups_kept": 3})
    with started(tmp_path, settings=settings) as database:
        for number in range(3):
            database.back_up_daily(DAY + timedelta(days=number))
        (_in(tmp_path)[0]).unlink()  # the one before the upgrade has the real clock's time
        for year in (2015, 2016):  # each is the oldest by its name, and the newest there is
            add_records(database, f"written in {year}")
            database.back_up_daily(DAY.replace(year=year))
            [newest] = [backup for backup in _in(tmp_path) if made_at(backup).year == year]
            assert (whole(newest), _records(newest)) == (True, 9 + year - 2014)
            assert len(_in(tmp_path)) == 3


def _forgets_a_record(copy: Path) -> None:
    with closing(sqlite3.connect(database=copy, autocommit=True)) as file:
        file.execute("DELETE FROM records WHERE id = 1")


def _loses_a_page(copy: Path) -> None:
    copy.write_bytes(copy.read_bytes()[:-4096])


@pytest.mark.parametrize("harm", [None, _forgets_a_record, _loses_a_page], ids=["disk full", "a record", "a page"])
def test_a_backup_that_fails_deletes_nothing_is_logged_and_stops_nothing(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    harm: Callable[[Path], None] | None,
) -> None:
    v2_file(database_file(tmp_path))
    settings = PATIENT.model_copy(update={"daily_backups_kept": 3})

    def harmed(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
        if mode != "rwc" and harm:  # the copy is written; now it is opened to be checked
            harm(path)
        return connect(path, mode, busy_timeout_ms)

    with started(tmp_path, settings=settings) as database:
        for number in range(3):
            database.back_up_daily(DAY + timedelta(days=number))
        _, good, *newer = _in(tmp_path)
        for backup in newer:
            _damage(backup)  # the newest two went bad on the disk: the third is the newest good one
        before = names(tmp_path / "backups")
        caplog.clear()
        with monkeypatch.context() as broken:
            if harm:
                broken.setattr("libtool.db.backup.connect", harmed)
            else:
                _full_disk(broken)
            database.back_up_daily(DAY + timedelta(days=3))
        assert names(tmp_path / "backups") == before  # nothing half made is left, and nothing went
        assert whole(good)
        [line] = [json.loads(JsonFormatter().format(record)) for record in caplog.records]
        assert (line["level"], line["event"]) == ("ERROR", "the daily backup failed")
        assert database.backups.problem == f"the daily backup failed ({line['fields']['error']})"
        assert harm or database.backups.problem == DISK_FULL
        assert not names_folder(json.dumps(line), tmp_path)
        add_records(database, "the program goes on")
        database.back_up_daily(DAY + timedelta(days=3))  # the next try, an hour later, finds the disk in order
        newest = _in(tmp_path)[-1] if "daily" in _in(tmp_path)[-1].name else _in(tmp_path)[-2]
    assert database.backups.problem is None
    assert (whole(newest), _records(newest)) == (True, 10)


def test_a_backup_of_today_that_went_bad_is_made_again(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    with started(tmp_path) as database:
        database.back_up_daily(DAY)
        [bad] = backups_in(tmp_path / "backups", "daily")
        _damage(bad)
        database.back_up_daily(DAY + timedelta(hours=1))
        database.back_up_daily(DAY + timedelta(hours=2))
    assert [whole(backup) for backup in backups_in(tmp_path / "backups", "daily")] == [False, True]


def test_what_a_crash_left_of_a_backup_is_taken_away_and_never_counts(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    (tmp_path / "backups").mkdir()
    for name in ("library.partial", "library.partial-journal"):
        (tmp_path / "backups" / name).write_bytes(b"half made" * 1_000)
    assert _in(tmp_path) == []
    with started(tmp_path) as database:
        database.back_up_daily(DAY)
        assert database.backups.problem is None
    assert names(tmp_path / "backups") == {backup.name for backup in _in(tmp_path)}


@pytest.mark.parametrize("folder", ["C:/Users/synthetic/Temp/test_0/data", "D:/library/test_0/data"])
def test_a_folder_of_windows_is_found_in_a_log_line_and_in_an_answer(folder: str) -> None:
    """By `names_folder`, on which the checks here, of the start and of readiness rest; `in` alone would miss it."""
    path = PureWindowsPath(folder)
    line = JsonFormatter().format(logging.makeLogRecord({"msg": "synthetic", "at": str(path)}))
    for said in (line, bytes(JSONResponse({"at": str(path)}).body).decode()):
        assert str(path) not in said
        assert names_folder(said, path) and not names_folder(said, path.with_name("other"))


# --- the second folder ----------------------------------------------------------------------------------------------


def test_the_second_folder_gets_each_backup_byte_for_byte_and_turns_over_alike(tmp_path: Path) -> None:
    data_dir, second = tmp_path / "data-dir", tmp_path / "second"
    data_dir.mkdir()
    second.mkdir()
    (second / "notes.txt").write_text("someone else's", encoding="utf-8")
    v2_file(database_file(data_dir))
    settings = PATIENT.model_copy(update={"daily_backups_kept": 2})
    with started(data_dir, settings=settings, backup_dir=second) as database:
        for number in range(4):
            database.back_up_daily(DAY + timedelta(days=number))
        assert database.backups.problem is None
    first = {backup.name: backup.read_bytes() for backup in _in(data_dir)}
    assert len(first) == 3  # the one before the upgrade and the last two days
    assert {backup.name: backup.read_bytes() for backup in backups_in(second)} == first
    assert names(second) == {*first, "notes.txt"}


def test_a_second_folder_that_is_not_there_stops_nothing_and_gets_todays_copy_later(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    data_dir, second = tmp_path / "data-dir", tmp_path / "second"
    data_dir.mkdir()
    v2_file(database_file(data_dir))
    problem = "the second copy of a backup failed (FileNotFoundError)"
    with started(data_dir, backup_dir=second) as database:  # as when its disk is not connected
        assert database.backups.problem == problem  # of the one before the upgrade, which ran
        database.back_up_daily(DAY)
        assert database.backups.problem == problem
        assert not second.exists()  # not made: it would lie on another disk than it says
        lines = [
            json.loads(JsonFormatter().format(record)) for record in caplog.records if record.levelno > logging.INFO
        ]
        assert [line["fields"] for line in lines] == [
            {"kind": kind, "error": "FileNotFoundError"} for kind in ("before-upgrade", "daily")
        ]
        assert not names_folder(json.dumps(lines), tmp_path)
        assert len(_in(data_dir)) == 2
        second.mkdir()
        database.back_up_daily(DAY + timedelta(hours=1))
        assert database.backups.problem is None
        [copy] = backups_in(second)
        assert (copy.name, whole(copy)) == (backups_in(data_dir / "backups", "daily")[0].name, True)
        _damage(copy)
        database.back_up_daily(DAY + timedelta(hours=2))
        assert whole(copy)


def test_a_second_copy_that_fails_deletes_no_older_one(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    data_dir, second = tmp_path / "data-dir", tmp_path / "second"
    data_dir.mkdir()
    second.mkdir()
    v2_file(database_file(data_dir))
    settings = PATIENT.model_copy(update={"daily_backups_kept": 1})

    def cut_short(source: Path, target: Path) -> None:
        target.write_bytes(source.read_bytes()[:-1])

    with started(data_dir, settings=settings, backup_dir=second) as database:
        database.back_up_daily(DAY)
        before = names(second)
        monkeypatch.setattr("libtool.db.backup.shutil.copyfile", cut_short)
        database.back_up_daily(DAY + timedelta(days=1))
        assert database.backups.problem == "the second copy of a backup failed (OSError)"
    assert names(second) - {"library.partial"} == before
    assert all(whole(backup) for backup in backups_in(second))


# --- files in use, as Windows has it --------------------------------------------------------------------------------


def test_a_backup_waits_while_windows_has_its_file_in_use(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    v2_file(database_file(tmp_path))
    with started(tmp_path) as database:
        clock = Clock(monkeypatch)
        tries = windows_says_in_use(monkeypatch, "library.partial", 3)
        database.back_up_daily(DAY)
        assert (tries, len(clock.waits)) == (["refused"] * 3 + ["done"], 3)
        assert database.backups.problem is None
        windows_says_in_use(monkeypatch, "library.partial", 10_000)
        database.back_up_daily(DAY + timedelta(days=1))
        assert database.backups.problem == f"the daily backup failed (PermissionError: {MAY_BE})"
        assert clock.now >= PATIENT.busy_timeout_ms / 1000
    assert [made_at(backup) for backup in backups_in(tmp_path / "backups", "daily")] == [DAY]


def test_an_old_backup_that_another_program_has_open_stays_until_the_next_turn(tmp_path: Path) -> None:
    """The real thing: Windows refuses to delete an open file, macOS and Linux do not."""
    v2_file(database_file(tmp_path))
    settings = PATIENT.model_copy(update={"daily_backups_kept": 1})
    with started(tmp_path, settings=settings) as database:
        database.back_up_daily(DAY)
        [old] = backups_in(tmp_path / "backups", "daily")
        with old.open("rb"):
            database.back_up_daily(DAY + timedelta(days=1))
            assert database.backups.problem is None
            assert old.exists() == (sys.platform == "win32")
        database.back_up_daily(DAY + timedelta(days=2))
    assert [made_at(backup) for backup in backups_in(tmp_path / "backups", "daily")] == [DAY + timedelta(days=2)]


@pytest.mark.parametrize("harm", ["a letter", "the first byte", "the last byte", "cut", "longer", "empty", "renamed"])
def test_a_backup_that_is_not_as_it_was_made_is_told_from_a_good_one(tmp_path: Path, harm: str) -> None:
    v2_file(database_file(tmp_path))
    with started(tmp_path) as database:
        add_records(database, "a synthetic title")
    [backup] = _in(tmp_path)
    data = backup.read_bytes()
    assert whole(backup)
    changed = {
        "a letter": data.replace("عنوان".encode(), "عنوار".encode(), 1),
        "the first byte": b"s" + data[1:],
        "the last byte": data[:-1] + bytes([data[-1] ^ 1]),
        "cut": data[:-1],
        "longer": data + b"\0",
        "empty": b"",
        "renamed": data,
    }[harm]
    assert harm == "renamed" or changed != data
    if harm == "renamed":
        backup = backup.rename(backup.with_name("library-of-monday.db"))
    backup.write_bytes(changed)
    assert not whole(backup)
