"""When a login ends (S-19 AC-3, AC-4; CLAUDE_V3 §4.10; decision 3 of [DOC r73]) on a synthetic database. The time is
passed in, so nothing waits; a killed start stops at its own word."""

import json
import logging
from datetime import timedelta
from pathlib import Path

import pytest
from database_world import child, database_file, everything, heard, restored, started
from login_world import HOUR, LIMITS, MINUTE, NAME, PASSWORD, SECOND, T0, add_account, begun, logins, rows

from libtool.auth.sessions import set_password
from libtool.db.backup import backups_in
from libtool.db.database import Database
from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.db.migrations import load_migrations
from libtool.observability.logs import JsonFormatter

NEW = "another synthetic 2"
DAY = timedelta(days=1)


@pytest.mark.parametrize(
    ("unused", "goes_on"), [(8 * HOUR - MINUTE, True), (8 * HOUR - SECOND, True), (8 * HOUR, False)]
)
def test_a_login_ends_after_8_hours_without_use(tmp_path: Path, unused: timedelta, goes_on: bool) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        token = begun(sessions)
        assert bool(sessions.account(token, T0 + unused)) is goes_on
        # Each use begins the 8 hours anew, and one that came too late does not.
        assert bool(sessions.account(token, T0 + unused + 7 * HOUR)) is goes_on


def test_a_login_in_constant_use_ends_after_7_days(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        token = begun(sessions)
        assert all(sessions.account(token, T0 + number * 7 * HOUR) for number in range(1, 24))
        assert sessions.account(token, T0 + 7 * DAY - SECOND)
        assert sessions.account(token, T0 + 7 * DAY) is None


def test_other_limits_bind_a_login_that_already_exists(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        token = begun(sessions)
    with logins(tmp_path, LIMITS.model_copy(update={"idle_hours": 1})) as (_, sessions):
        assert sessions.account(token, T0 + HOUR) is None
    with logins(tmp_path) as (_, sessions):  # a restart alone ends nothing
        assert sessions.account(token, T0 + HOUR)


def test_the_last_use_is_stored_once_a_minute_and_ends_a_login_early_never_late(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        token, stored = begun(sessions), "SELECT last_used_at FROM sessions"
        assert sessions.account(token, T0 + 59 * SECOND)
        assert rows(database, stored) == [("2027-03-01T08:00:00Z",)]
        assert sessions.account(token, T0 + MINUTE)
        assert rows(database, stored) == [("2027-03-01T08:01:00Z",)]
        assert sessions.account(token, T0 + MINUTE + 59 * SECOND)
        assert sessions.account(token, T0 + MINUTE + 8 * HOUR) is None


def test_a_clock_that_was_set_back_keeps_no_login_alive(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        token = begun(sessions)
        assert sessions.account(
            token, T0 - 5 * MINUTE
        )  # a small correction ends nothing, and the 8 hours count from it
        assert sessions.account(token, T0 - 5 * MINUTE + 8 * HOUR) is None
        assert sessions.account(begun(sessions), T0 - 400 * DAY) is None


def test_a_request_goes_on_when_its_last_use_cannot_be_stored(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    def busy(_: Database) -> None:
        raise DatabaseError(DatabaseErrorCode.BUSY, "synthetic")

    with logins(tmp_path) as (database, sessions):
        add_account(database)
        token = begun(sessions)
        with monkeypatch.context() as patch:
            patch.setattr(Database, "writing", busy)
            assert sessions.account(token, T0 + HOUR)
        [line] = [json.loads(JsonFormatter().format(record)) for record in caplog.records]
        assert (line["level"], line["fields"]) == ("WARNING", {"code": "DB_BUSY", "detail": "synthetic"})
        assert rows(database, "SELECT last_used_at FROM sessions") == [("2027-03-01T08:00:00Z",)]


def test_logging_out_ends_that_login_at_once_and_no_other(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        here, there = begun(sessions), begun(sessions)
        sessions.log_out(here)
        assert (sessions.account(here, T0), bool(sessions.account(there, T0))) == (None, True)
        sessions.log_out(here)  # twice is no error
        sessions.log_out("never a token")


def test_a_new_password_ends_every_login_of_that_account_and_begins_one(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        account = add_account(database)
        old = [begun(sessions), begun(sessions)]
        with database.writing() as connection:  # one that belongs to another account, which I-95 may bring
            other = connection.execute(
                "INSERT INTO users (username, password_hash, display_name) VALUES ('other', '', 'x') RETURNING id"
            ).fetchone()[0]
            connection.execute("INSERT INTO sessions VALUES ('synthetic', ?, 'now', 'now')", (other,))
        new = sessions.change_password(account, PASSWORD, NEW, T0)
        assert new is not None
        assert [sessions.account(token, T0) for token in old] == [None, None]
        assert sessions.account(new, T0)
        assert rows(database, "SELECT count(*) FROM sessions WHERE user_id = ?", (other,)) == [(1,)]


def test_set_password_is_the_admin_reset_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """V2's test of its reset script (tests/test_auth.py), and that the new password and the end of the old one's
    logins are one change: when the second fails, the first is not there either."""

    def fails(*_: object) -> None:
        raise RuntimeError("synthetic")

    with logins(tmp_path) as (database, sessions):
        account, other = add_account(database), add_account(database, "other")
        token, elsewhere = begun(sessions), sessions.log_in("other", PASSWORD, T0)
        assert elsewhere is not None
        with pytest.raises(ValueError, match="not a valid password"):
            set_password(database, account, "1234567", T0)
        with monkeypatch.context() as patch:
            patch.setattr("libtool.auth.sessions._end_the_old", fails)
            with pytest.raises(RuntimeError, match="synthetic"):
                set_password(database, account, NEW, T0)
        assert sessions.account(token, T0)
        assert sessions.log_in(NAME, NEW, T0) is None
        set_password(database, account, NEW, T0 + MINUTE)
        assert (sessions.account(token, T0), bool(sessions.account(elsewhere, T0))) == (None, True)
        assert rows(database, "SELECT user_id FROM sessions") == [(other,)]  # it begins no login
        changed = rows(database, "SELECT password_changed_at FROM users WHERE id = ?", (account,))
        assert changed == [("2027-03-01T08:01:00Z",)]
        tries = [(NAME, NEW), (NAME, PASSWORD), ("other", NEW), ("other", PASSWORD)]
        assert [bool(sessions.log_in(*sent, T0)) for sent in tries] == [True, False, False, True]


@pytest.mark.parametrize(
    "token", ["", "x", pytest.param("x" * 100_000, id="100000 letters"), "نص", "half \ud83d", "' OR 1=1 --"]
)
def test_a_cookie_that_was_never_given_is_nobodys(tmp_path: Path, token: str) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        begun(sessions)
        [(digest,)] = rows(database, "SELECT token_sha256 FROM sessions")
        assert sessions.account(token, T0) is None
        assert sessions.account(str(digest), T0) is None  # what a copy of the file shows logs nobody in


def test_logins_that_have_ended_are_cleared_away_by_the_next_one(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        unused, used = begun(sessions), begun(sessions)
        assert sessions.account(used, T0 + 7 * HOUR)
        begun(sessions, T0 + 8 * HOUR)
        assert rows(database, "SELECT count(*) FROM sessions") == [(2,)]
        assert sessions.account(used, T0 + 8 * HOUR)
        assert sessions.account(unused, T0 + 8 * HOUR) is None


def test_the_files_hold_neither_a_password_nor_a_token(tmp_path: Path) -> None:
    """K-104, read as bytes: the database, its WAL and a backup, while the program runs and after it."""
    with logins(tmp_path) as (database, sessions):
        first = sessions.set_up(NAME, PASSWORD, "x", T0)
        second = sessions.change_password(1, PASSWORD, NEW, T0)
        assert sessions.log_in(NAME, f"{NEW} wrong", T0) is None
        assert first is not None
        assert second is not None
        database.back_up_daily(T0)
        during = {path.name: path.read_bytes() for path in tmp_path.rglob("library*") if path.is_file()}
    after = {f"{path.name} at the end": path.read_bytes() for path in tmp_path.rglob("library*") if path.is_file()}
    assert {"library.db", "library.db-wal", "library.db at the end"} <= during.keys() | after.keys()
    for data in (during | after).values():
        for secret in (PASSWORD, NEW, first, second):
            assert secret.encode() not in data
    assert b"scrypt$131072$" in after["library.db at the end"]


# --- after a restore ------------------------------------------------------------------------------------------------


def _backup_with_a_login(data_dir: Path) -> tuple[Path, str]:
    """A daily backup that holds a login; the login was ended by its owner after it."""
    with logins(data_dir) as (database, sessions):
        add_account(database)
        token = begun(sessions)
        database.back_up_daily(T0)
        sessions.log_out(token)
        assert sessions.account(token, T0) is None
    [backup] = backups_in(data_dir / "backups", "daily")
    assert len(everything(backup)["sessions"]) == 1
    return backup, token


@pytest.mark.parametrize("how", ["the command", "by hand"])
def test_a_restore_brings_no_login_back(tmp_path: Path, how: str, caplog: pytest.LogCaptureFixture) -> None:
    backup, token = _backup_with_a_login(tmp_path)
    if how == "the command":
        restored(tmp_path, backup)
    else:
        database_file(tmp_path).write_bytes(backup.read_bytes())
    assert everything(database_file(tmp_path)) == everything(backup)  # the restore itself changes no byte of it
    caplog.set_level(logging.INFO)
    with logins(tmp_path) as (_, sessions):
        assert sessions.account(token, T0) is None
        new = begun(sessions)
    [line] = [json.loads(JsonFormatter().format(record)) for record in caplog.records]
    assert (line["event"], line["fields"]) == (
        "the database was put back, so every login in it has ended",
        {"logins": 1},
    )
    with logins(tmp_path) as (_, sessions):
        assert sessions.account(new, T0)  # and only that start ends logins, not the next one


@pytest.mark.parametrize("at", ["DELETE FROM sessions", "PRAGMA journal_mode = WAL", "SELECT count(*) FROM sqlite_sch"])
def test_a_restore_brings_no_login_back_when_the_first_start_is_killed(tmp_path: Path, at: str) -> None:
    backup, token = _backup_with_a_login(tmp_path)
    restored(tmp_path, backup)
    with child("stop-before", tmp_path, at) as process:
        assert heard(process) == "stopped"
        process.kill()
        process.wait()
    with logins(tmp_path) as (database, sessions):
        assert sessions.account(token, T0) is None
        assert rows(database, "SELECT * FROM sessions") == []
        assert rows(database, "SELECT username FROM users") == [(NAME,)]


def test_a_backup_from_before_the_logins_is_upgraded_as_ever(tmp_path: Path) -> None:
    with started(tmp_path, load_migrations()[:2]) as database:
        add_account(database)
        database.back_up_daily(T0)
    [backup] = backups_in(tmp_path / "backups", "daily")
    restored(tmp_path, backup)
    with logins(tmp_path) as (_, sessions):
        assert begun(sessions)
