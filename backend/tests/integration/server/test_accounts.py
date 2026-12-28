# Ported from V2 tests/test_auth.py at v2-final (4b243bb) in S-19 (R-25): 12 of its 15 storage tests, adapted to V3's
# functions and to passwords of 8 characters. Its test of the reset script comes with the command (S-19 round 3); its
# two on the records table and on a second init_db() are S-18's (test_database_start.py).
"""The account (S-19 AC-1, AC-3; CLAUDE_V3 §4.10) on a synthetic database: the first setup, who may log in, the shown
name and the new password; and that no hash and no password leaves its place (K-104)."""

import base64
import hashlib
import threading
from dataclasses import fields
from pathlib import Path
from typing import Any

import pytest
from database_world import add_records, database_file, v2_file
from login_world import NAME, PASSWORD, SHOWN, T0, add_account, begun, logins, rows, the_hash

from libtool.auth import sessions as module
from libtool.auth.accounts import Account, any_account, rename
from libtool.auth.passwords import hash_password, needs_new_hash, verify_password

NEW = "another synthetic 2"


def _hash_calls(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """The cost of each hash that is worked out from now on."""
    costs: list[int] = []
    real = hashlib.scrypt

    def counted(password: bytes, **how: Any) -> bytes:
        costs.append(how["n"])
        return real(password, **how)

    monkeypatch.setattr(hashlib, "scrypt", counted)
    return costs


def v2_hash(password: str) -> str:
    """As V2 made it."""
    derived = hashlib.scrypt(password.encode(), salt=bytes(16), n=2**14, r=8, p=1, dklen=64, maxmem=2**26)
    return "$".join(["scrypt", "16384", "8", "1", *(base64.b64encode(part).decode() for part in (bytes(16), derived))])


def test_the_first_setup_makes_the_account_and_logs_it_in(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        assert any_account(database) is False
        token = sessions.set_up(NAME, PASSWORD, f" {SHOWN} ", T0)
        assert any_account(database) is True
        assert token is not None
        assert sessions.account(token, T0) == Account(1, NAME, SHOWN, "admin")
        assert sessions.account(begun(sessions), T0) == Account(1, NAME, SHOWN, "admin")
        assert rows(database, "SELECT password_changed_at FROM users") == [("2027-03-01T08:00:00Z",)]


def test_the_account_of_the_first_setup_owns_the_records_that_nobody_owned(tmp_path: Path) -> None:
    """A V2 file from before V2's accounts: its records are there, and nobody."""
    v2_file(database_file(tmp_path), accounts=-1)
    with logins(tmp_path) as (database, sessions):
        assert sessions.set_up(NAME, PASSWORD, SHOWN, T0)
        assert rows(database, "SELECT user_id, count(*) FROM records GROUP BY user_id") == [(1, 9)]
        assert rows(database, "SELECT DISTINCT version, updated_at_utc FROM records") == [(1, None)]


def test_a_second_setup_makes_nothing_and_works_out_no_hash(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        add_records(database, "of nobody")
        monkeypatch.setattr(module, "hash_password", lambda _: pytest.fail("it was worked out"))
        assert sessions.set_up("other.user", NEW, "آخر", T0) is None
        assert rows(database, "SELECT username FROM users") == [(NAME,)]
        assert rows(database, "SELECT user_id FROM records") == [(None,)]
        assert rows(database, "SELECT * FROM sessions") == []


def test_of_two_setups_at_once_one_makes_the_account(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Each has seen that there is no account before either goes on; no speed decides (decision 3 of [DOC r68])."""
    both, tokens = threading.Barrier(2, timeout=60), []

    def together(_: str) -> str:
        both.wait()
        return the_hash()

    the_hash()
    monkeypatch.setattr(module, "hash_password", together)
    with logins(tmp_path) as (database, sessions):
        tries = [
            threading.Thread(target=lambda name=name: tokens.append((name, sessions.set_up(name, PASSWORD, SHOWN, T0))))
            for name in ("first.user", "second.user")
        ]
        for one in tries:
            one.start()
        for one in tries:
            one.join()
        [winner] = [name for name, token in tokens if token]
        assert rows(database, "SELECT username FROM users") == [(winner,)]
        assert rows(database, "SELECT count(*) FROM sessions") == [(1,)]


@pytest.mark.parametrize(
    ("name", "password", "shown"),
    [("ab", PASSWORD, SHOWN), (NAME, "1234567", SHOWN), (NAME, PASSWORD, "   "), (NAME, PASSWORD, "half \ud83d")],
)
def test_a_setup_with_a_bad_text_makes_nothing(tmp_path: Path, name: str, password: str, shown: str) -> None:
    with logins(tmp_path) as (database, sessions):
        with pytest.raises(ValueError, match="not a valid name or password"):
            sessions.set_up(name, password, shown, T0)
        assert any_account(database) is False


def test_no_account_carries_its_hash(tmp_path: Path) -> None:
    assert [field.name for field in fields(Account)] == ["id", "username", "display_name", "role"]
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        assert the_hash() not in repr(sessions.account(begun(sessions), T0))


# --- logging in -----------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("stored", ["today's", "V2's", "damaged", "of 1 byte"])
def test_every_wrong_login_gets_one_answer_after_one_hash_of_todays_cost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, stored: str
) -> None:
    kept = {"today's": the_hash(), "V2's": v2_hash(PASSWORD), "damaged": "scrypt$131072$8$1$!$!"}
    with logins(tmp_path) as (database, sessions):
        add_account(database, stored=kept.get(stored, the_hash()[:-84]))
        costs = _hash_calls(monkeypatch)
        for name in (NAME, "someone.else", "not a name", "half \ud83d", ""):
            costs.clear()
            assert sessions.log_in(name, "wrong synthetic", T0) is None
            assert costs.count(2**17) == 1
        for no_text in ("", "half \ud83d"):  # no account can have it, whatever the name
            costs.clear()
            assert [sessions.log_in(name, no_text, T0) for name in (NAME, "someone.else")] == [None, None]
            assert costs == []
        assert rows(database, "SELECT * FROM sessions") == []


def test_v2s_short_password_logs_in_and_its_hash_is_made_anew(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database, stored=v2_hash("123456"))
        assert sessions.log_in(NAME, "123457", T0) is None
        assert sessions.log_in(NAME, "123456", T0)
        [(stored, changed)] = rows(database, "SELECT password_hash, password_changed_at FROM users")
        assert needs_new_hash(str(stored)) is False
        assert changed is None  # the password is the same one
        assert sessions.log_in(NAME, "123456", T0)
        assert rows(database, "SELECT password_hash FROM users") == [(stored,)]


def test_a_name_is_taken_without_the_spaces_around_it_and_with_its_capitals(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        add_account(database)
        assert sessions.log_in(f" {NAME} ", PASSWORD, T0)
        assert sessions.log_in(NAME.upper(), PASSWORD, T0) is None
        assert sessions.log_in(NAME, f"{PASSWORD} ", T0) is None  # a password is exactly what is typed


def test_a_login_on_a_password_that_changes_meanwhile_is_checked_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The old password was right when it was checked, and no login may begin with it after the change."""
    with logins(tmp_path) as (database, sessions):
        account = add_account(database)
        changed: list[int] = []

        def verified(password: str, stored: str) -> bool:
            right = verify_password(password, stored)
            if not changed:
                changed.append(1)
                with database.writing() as connection:
                    connection.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(NEW), account))
            return right

        monkeypatch.setattr(module, "verify_password", verified)
        assert sessions.log_in(NAME, PASSWORD, T0) is None
        assert rows(database, "SELECT * FROM sessions") == []
        changed.clear()  # and the right one goes on, though the hash is another one by then
        assert sessions.log_in(NAME, NEW, T0)


# --- the shown name and the password --------------------------------------------------------------------------------


def test_the_shown_name_changes_and_the_one_that_logs_in_stays(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        account = add_account(database)
        assert rename(database, account, " اسم آخر ") == Account(account, NAME, "اسم آخر", "admin")
        for bad in ("  ", "half \ud83d"):
            with pytest.raises(ValueError, match="not a display name"):
                rename(database, account, bad)
        assert sessions.account(begun(sessions), T0) == Account(account, NAME, "اسم آخر", "admin")


def test_a_new_password_needs_the_current_one_and_takes_its_place(tmp_path: Path) -> None:
    with logins(tmp_path) as (database, sessions):
        account = add_account(database)
        token = begun(sessions)
        assert sessions.change_password(account, "wrong synthetic", NEW, T0) is None
        with pytest.raises(ValueError, match="not a valid password"):
            sessions.change_password(account, PASSWORD, "1234567", T0)
        assert rows(database, "SELECT password_hash, password_changed_at FROM users") == [(the_hash(), None)]
        assert sessions.account(token, T0)
        assert sessions.change_password(account, PASSWORD, NEW, T0)
        assert rows(database, "SELECT password_changed_at FROM users") == [("2027-03-01T08:00:00Z",)]
        assert sessions.log_in(NAME, PASSWORD, T0) is None
        assert sessions.log_in(NAME, NEW, T0)
