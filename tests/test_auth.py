"""
Unit tests for the local single-account login (V2 Step 23).

Covers core/auth.py (pure hashing/verification) and the account functions in
core/database.py. Every test runs against a TEMPORARY database file, so the real
data/library.db is never touched.

The most important test here is test_password_never_stored_in_plaintext: it reads
the raw database file off disk and asserts the typed password does not appear
anywhere in its bytes. That is the mechanical proof behind the project's binding
rule that a password can never be displayed — it simply is not stored in a form
anything could display.
"""

import importlib

import pytest

import config
from core import auth, database


@pytest.fixture()
def temp_db(tmp_path, monkeypatch):
    """Point config.DB_PATH at a throwaway database for the duration of a test."""
    db_path = tmp_path / "test_library.db"
    monkeypatch.setattr(config, "DB_PATH", db_path)
    database.init_db()
    return db_path


# ---------------------------------------------------------------------------
# core/auth.py — pure hashing / verification
# ---------------------------------------------------------------------------
def test_hash_verify_round_trip():
    """The correct password verifies against its own hash."""
    encoded = auth.hash_password("correct horse")
    assert auth.verify_password("correct horse", encoded) is True


def test_wrong_password_is_rejected():
    """A wrong password does not verify."""
    encoded = auth.hash_password("correct horse")
    assert auth.verify_password("wrong horse", encoded) is False


def test_hash_is_salted_so_same_password_hashes_differently():
    """Two hashes of the same password differ (random per-account salt)."""
    a = auth.hash_password("same-password")
    b = auth.hash_password("same-password")
    assert a != b
    # ...but each still verifies against its own hash.
    assert auth.verify_password("same-password", a)
    assert auth.verify_password("same-password", b)


def test_hash_does_not_contain_the_plaintext():
    """The encoded hash never embeds the password itself."""
    encoded = auth.hash_password("hunter2-secret")
    assert "hunter2-secret" not in encoded
    assert encoded.startswith("scrypt$")


@pytest.mark.parametrize(
    "encoded",
    ["", "not-a-hash", "scrypt$bad", "bcrypt$1$2$3$xx$yy", "scrypt$a$b$c$d$e"],
)
def test_malformed_hash_fails_closed(encoded):
    """A corrupt/unknown stored value reads as 'wrong password', never a pass or crash."""
    assert auth.verify_password("anything", encoded) is False


def test_empty_password_never_verifies():
    """An empty password is rejected even against a valid hash."""
    encoded = auth.hash_password("realpassword")
    assert auth.verify_password("", encoded) is False


def test_hash_password_rejects_empty():
    """Hashing an empty password is a programming error, not a silent no-op."""
    with pytest.raises(ValueError):
        auth.hash_password("")


@pytest.mark.parametrize("username", ["amal.q", "abc", "a_b-c.1", "User123"])
def test_valid_usernames(username):
    assert auth.is_valid_username(username) is True


@pytest.mark.parametrize("username", ["", "ab", "أمل", "has space", "bad!char", None])
def test_invalid_usernames(username):
    assert auth.is_valid_username(username) is False


@pytest.mark.parametrize("password,expected", [("123456", True), ("12345", False), ("", False)])
def test_password_minimum_length(password, expected):
    assert auth.is_valid_password(password) is expected


# ---------------------------------------------------------------------------
# core/database.py — account storage
# ---------------------------------------------------------------------------
def test_no_account_on_a_fresh_database(temp_db):
    """A fresh install has no account — this is what triggers the creation screen."""
    assert database.account_exists() is False
    assert database.get_account() is None


def test_create_account_then_sign_in(temp_db):
    """Creating the account makes it exist and lets the credentials verify."""
    account = database.create_account("amal.q", "secret123", "أمل القحطاني")
    assert account["username"] == "amal.q"
    assert account["display_name"] == "أمل القحطاني"
    assert database.account_exists() is True
    assert database.verify_credentials("amal.q", "secret123") is not None


def test_returned_account_never_includes_the_password_hash(temp_db):
    """No account dict leaving the storage layer carries a hash (Rule 1, structural)."""
    created = database.create_account("amal.q", "secret123", "أمل")
    fetched = database.get_account()
    verified = database.verify_credentials("amal.q", "secret123")
    for account in (created, fetched, verified):
        assert "password_hash" not in account
        assert set(account) == {"id", "username", "display_name", "created_at"}


def test_password_never_stored_in_plaintext(temp_db):
    """Read the raw DB file: the typed password appears nowhere in its bytes."""
    database.create_account("amal.q", "MyPlainTextPw1", "أمل")
    raw = temp_db.read_bytes()
    assert b"MyPlainTextPw1" not in raw
    # The scrypt marker IS present, proving a real hash was written.
    assert b"scrypt$" in raw


def test_wrong_credentials_return_none(temp_db):
    """Both a wrong password and an unknown username fail the same way."""
    database.create_account("amal.q", "secret123", "أمل")
    assert database.verify_credentials("amal.q", "wrongpass") is None
    assert database.verify_credentials("someone.else", "secret123") is None


def test_only_one_account_per_device(temp_db):
    """A second account cannot be created — one account per device."""
    database.create_account("amal.q", "secret123", "أمل")
    with pytest.raises(database.DatabaseError):
        database.create_account("other.user", "secret456", "آخر")


def test_create_account_validates_input(temp_db):
    """Bad username / short password / blank display name are all refused."""
    with pytest.raises(database.DatabaseError):
        database.create_account("ab", "secret123", "أمل")          # username too short
    with pytest.raises(database.DatabaseError):
        database.create_account("amal.q", "123", "أمل")            # password too short
    with pytest.raises(database.DatabaseError):
        database.create_account("amal.q", "secret123", "   ")      # blank display name
    assert database.account_exists() is False


def test_update_display_name(temp_db):
    """The display name is editable and persists."""
    account = database.create_account("amal.q", "secret123", "أمل")
    updated = database.update_display_name(account["id"], "أمل القحطاني")
    assert updated["display_name"] == "أمل القحطاني"
    assert database.get_account()["display_name"] == "أمل القحطاني"
    # The username is NOT touched by a display-name change.
    assert database.get_account()["username"] == "amal.q"


def test_update_display_name_rejects_blank(temp_db):
    account = database.create_account("amal.q", "secret123", "أمل")
    with pytest.raises(database.DatabaseError):
        database.update_display_name(account["id"], "  ")


def test_change_password_requires_the_current_one(temp_db):
    """A wrong current password returns False and leaves the old password working."""
    account = database.create_account("amal.q", "secret123", "أمل")
    assert database.change_password(account["id"], "WRONG", "newsecret") is False
    assert database.verify_credentials("amal.q", "secret123") is not None
    assert database.verify_credentials("amal.q", "newsecret") is None


def test_change_password_takes_effect(temp_db):
    """With the correct current password, the new one replaces the old."""
    account = database.create_account("amal.q", "secret123", "أمل")
    assert database.change_password(account["id"], "secret123", "newsecret") is True
    assert database.verify_credentials("amal.q", "secret123") is None
    assert database.verify_credentials("amal.q", "newsecret") is not None


def test_change_password_rejects_short_new_password(temp_db):
    account = database.create_account("amal.q", "secret123", "أمل")
    with pytest.raises(database.DatabaseError):
        database.change_password(account["id"], "secret123", "123")


def test_set_password_is_the_admin_reset_path(temp_db):
    """set_password() skips the current-password check (scripts/reset_password.py)."""
    account = database.create_account("amal.q", "forgotten", "أمل")
    database.set_password(account["id"], "resetbyadmin")
    assert database.verify_credentials("amal.q", "resetbyadmin") is not None
    assert database.verify_credentials("amal.q", "forgotten") is None


# ---------------------------------------------------------------------------
# Regression guard: Step 23 must not disturb the records table.
# ---------------------------------------------------------------------------
def test_records_table_untouched_by_auth(temp_db):
    """save_record()/get_all_records() still work unchanged alongside `users`.

    Step 23's one-account-per-device decision means `records` gained no user_id
    column and save_record()'s signature did not change — which is what keeps the
    eval harness and every other caller working.
    """
    record_id = database.save_record("{}", "{}", status=database.STATUS_EXTRACTED)
    rows = database.get_all_records()
    assert record_id > 0
    assert len(rows) == 1
    assert set(rows[0].keys()) == {
        "id", "created_at", "extracted_json", "final_json",
        "midad_record_id", "status", "error",
    }


def test_init_db_is_idempotent(temp_db):
    """Calling init_db() again is safe and preserves existing rows."""
    database.create_account("amal.q", "secret123", "أمل")
    database.save_record("{}", "{}", status=database.STATUS_EXTRACTED)
    database.init_db()
    assert database.account_exists() is True
    assert len(database.get_all_records()) == 1


def test_auth_module_has_no_database_import():
    """core/auth.py stays pure: no storage, no Streamlit (decision #5)."""
    source = importlib.import_module("core.auth").__file__
    with open(source, encoding="utf-8") as handle:
        text = handle.read()
    assert "import sqlite3" not in text
    assert "streamlit" not in text
    assert "from core import database" not in text
