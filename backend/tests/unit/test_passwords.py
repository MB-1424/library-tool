# Ported from V2 tests/test_auth.py at v2-final (4b243bb) in S-08 (R-25): its pure group, 24 test items unchanged, and
# test_auth_module_has_no_database_import adapted to V3's module names; the docstring and the trap tests at the end are
# new; annotations and V3 file names differ. The storage tests stay for S-18, S-19 and S-23 (`[S-05 FINDINGS]` part B).
"""
Unit tests for libtool/auth/passwords.py (V2 Step 23): pure hashing, verification and credential rules.

V2's storage tests (the account functions and the raw-database plaintext check) move with the account storage to S-19.
The tests at the end pin S-08's change of the scrypt cost: a new hash uses N=2**17 and verifies, V2's own hashes still
verify, and V2's 64 MiB maxmem would have refused the new hash (the trap found in S-05).
"""

import base64
import hashlib
import importlib

import pytest

from libtool.auth import passwords as auth


# ---------------------------------------------------------------------------
# libtool/auth/passwords.py — pure hashing / verification
# ---------------------------------------------------------------------------
def test_hash_verify_round_trip() -> None:
    """The correct password verifies against its own hash."""
    encoded = auth.hash_password("correct horse")
    assert auth.verify_password("correct horse", encoded) is True


def test_wrong_password_is_rejected() -> None:
    """A wrong password does not verify."""
    encoded = auth.hash_password("correct horse")
    assert auth.verify_password("wrong horse", encoded) is False


def test_hash_is_salted_so_same_password_hashes_differently() -> None:
    """Two hashes of the same password differ (random per-account salt)."""
    a = auth.hash_password("same-password")
    b = auth.hash_password("same-password")
    assert a != b
    # ...but each still verifies against its own hash.
    assert auth.verify_password("same-password", a)
    assert auth.verify_password("same-password", b)


def test_hash_does_not_contain_the_plaintext() -> None:
    """The encoded hash never embeds the password itself."""
    encoded = auth.hash_password("hunter2-secret")
    assert "hunter2-secret" not in encoded
    assert encoded.startswith("scrypt$")


@pytest.mark.parametrize(
    "encoded",
    ["", "not-a-hash", "scrypt$bad", "bcrypt$1$2$3$xx$yy", "scrypt$a$b$c$d$e"],
)
def test_malformed_hash_fails_closed(encoded: str) -> None:
    """A corrupt/unknown stored value reads as 'wrong password', never a pass or crash."""
    assert auth.verify_password("anything", encoded) is False


def test_empty_password_never_verifies() -> None:
    """An empty password is rejected even against a valid hash."""
    encoded = auth.hash_password("realpassword")
    assert auth.verify_password("", encoded) is False


def test_hash_password_rejects_empty() -> None:
    """Hashing an empty password is a programming error, not a silent no-op."""
    with pytest.raises(ValueError):
        auth.hash_password("")


@pytest.mark.parametrize("username", ["amal.q", "abc", "a_b-c.1", "User123"])
def test_valid_usernames(username: str) -> None:
    assert auth.is_valid_username(username) is True


@pytest.mark.parametrize("username", ["", "ab", "أمل", "has space", "bad!char", None])
def test_invalid_usernames(username: str | None) -> None:
    assert auth.is_valid_username(username) is False


@pytest.mark.parametrize("password,expected", [("123456", True), ("12345", False), ("", False)])
def test_password_minimum_length(password: str, expected: bool) -> None:
    assert auth.is_valid_password(password) is expected


def test_auth_module_has_no_database_import() -> None:
    """libtool/auth/passwords.py stays pure: no storage, no Streamlit (decision #5)."""
    source = importlib.import_module("libtool.auth.passwords").__file__
    assert source is not None
    with open(source, encoding="utf-8") as handle:
        text = handle.read()
    assert "import sqlite3" not in text
    assert "streamlit" not in text
    assert "libtool.db" not in text


# ---------------------------------------------------------------------------
# S-08: the scrypt cost raised to N=2**17 (CLAUDE_V3 §4.10)
# ---------------------------------------------------------------------------
def test_a_new_hash_uses_the_target_cost_and_verifies() -> None:
    encoded = auth.hash_password("synthetic secret")
    assert encoded.startswith("scrypt$131072$8$1$")
    assert auth.verify_password("synthetic secret", encoded) is True
    assert auth.verify_password("another secret", encoded) is False


def test_a_v2_hash_still_verifies() -> None:
    """V2's stored hashes (n=2**14, maxmem 64 MiB) keep working after the cost goes up; S-19 rehashes them at login."""
    salt = bytes(range(16))
    derived = hashlib.scrypt(b"synthetic secret", salt=salt, n=2**14, r=8, p=1, dklen=64, maxmem=64 * 1024 * 1024)
    encoded = "$".join(
        ["scrypt", "16384", "8", "1", base64.b64encode(salt).decode(), base64.b64encode(derived).decode()]
    )
    assert auth.verify_password("synthetic secret", encoded) is True
    assert auth.verify_password("another secret", encoded) is False


def test_v2_maxmem_would_refuse_a_new_hash(monkeypatch: pytest.MonkeyPatch) -> None:
    """The trap: with V2's 64 MiB maxmem, verify_password fails closed on an N=2**17 hash (S-05's finding C7)."""
    encoded = auth.hash_password("synthetic secret")
    monkeypatch.setattr(auth, "_MAXMEM", 64 * 1024 * 1024)
    assert auth.verify_password("synthetic secret", encoded) is False
