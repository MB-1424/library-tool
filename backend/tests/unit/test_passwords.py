# Ported from V2 tests/test_auth.py at v2-final (4b243bb) in S-08 (R-25): its pure group, 24 test items unchanged, and
# test_auth_module_has_no_database_import adapted to V3's module names; the docstring and the trap tests at the end are
# new; annotations and V3 file names differ. The storage tests stay for S-18, S-19 and S-23 (`[S-05 FINDINGS]` part B).
# S-19: V2's test of the shortest password takes 8 characters in place of 6 (decision 2 of [DOC r73]).
"""
Unit tests for libtool/auth/passwords.py (V2 Step 23): pure hashing, verification and credential rules.

V2's storage tests (the account functions and the raw-database plaintext check) are in tests/integration/server/.
S-08's tests pin its change of the scrypt cost: a new hash uses N=2**17 and verifies, V2's own hashes still
verify, and V2's 64 MiB maxmem would have refused the new hash (the trap found in S-05). S-19's, at the end, pin the
rule for a new password and what a damaged hash does (I-78).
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


@pytest.mark.parametrize("password,expected", [("12345678", True), ("1234567", False), ("", False)])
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


def _hashed(password: str, n: int = 2**14, r: int = 8, p: int = 1, length: int = 64) -> str:
    """A stored hash as V2 made them, or one of another cost or length."""
    salt = bytes(range(16))
    derived = hashlib.scrypt(password.encode(), salt=salt, n=n, r=r, p=p, dklen=length, maxmem=64 * 1024 * 1024)
    return "$".join(["scrypt", f"{n}", f"{r}", f"{p}", *(base64.b64encode(part).decode() for part in (salt, derived))])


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
    encoded = _hashed("synthetic secret")
    assert auth.verify_password("synthetic secret", encoded) is True
    assert auth.verify_password("another secret", encoded) is False


def test_v2_maxmem_would_refuse_a_new_hash(monkeypatch: pytest.MonkeyPatch) -> None:
    """The trap: with V2's 64 MiB maxmem, verify_password fails closed on an N=2**17 hash (S-05's finding C7)."""
    encoded = auth.hash_password("synthetic secret")
    monkeypatch.setattr(auth, "_MAXMEM", 64 * 1024 * 1024)
    assert auth.verify_password("synthetic secret", encoded) is False


# ---------------------------------------------------------------------------
# S-19: the rule for a new password, and a damaged hash (I-78)
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("letter", ["س", "٣", " ", "\U0001f4d6"])
def test_a_password_has_8_characters_and_no_other_rule(letter: str) -> None:
    assert (auth.is_valid_password(letter * 7), auth.is_valid_password(letter * 8)) == (False, True)


def test_a_password_that_is_no_text_is_refused_and_fails_no_other_way() -> None:
    """Half of a surrogate pair passes a JSON body, and no byte can stand for it."""
    broken = "synthetic \ud83d"
    assert auth.is_valid_password(broken) is False
    assert auth.verify_password(broken, _hashed("synthetic")) is False


def test_a_short_password_of_v2_still_works_and_asks_for_a_new_hash() -> None:
    encoded = _hashed("123456")
    assert (auth.verify_password("123456", encoded), auth.needs_new_hash(encoded)) == (True, True)
    assert auth.needs_new_hash(auth.hash_password("123456")) is False
    assert auth.needs_new_hash("") is True
    # Cut short at today's cost, it is no hash either: checking it does no work, which the caller must know.
    assert auth.needs_new_hash(auth.hash_password("123456")[:-24]) is True


SALT, KEY = (base64.b64encode(bytes(size)).decode() for size in (16, 64))


@pytest.mark.parametrize("cost", [f"{2**70}$8$1", f"16384${2**40}$1", f"16384$8${2**20}", "2$8$1", "-16384$8$1"])
def test_a_hash_with_another_cost_fails_the_login_without_any_work(monkeypatch: pytest.MonkeyPatch, cost: str) -> None:
    """I-78: the first of them raised an error. Whoever can write a hash must not choose how much work it makes."""
    monkeypatch.setattr(hashlib, "scrypt", lambda *_, **__: pytest.fail("it was worked out"))
    assert auth.verify_password("synthetic secret", f"scrypt${cost}${SALT}${KEY}") is False


@pytest.mark.parametrize("length", [1, 2, 63, 65])
def test_a_hash_of_another_length_fails_even_the_right_password(length: int) -> None:
    """I-78: one byte is right for one wrong password in 256."""
    assert auth.verify_password("synthetic secret", _hashed("synthetic secret", length=length)) is False


def test_a_hash_cut_to_one_byte_lets_no_wrong_password_in() -> None:
    cut = _hashed("synthetic secret", length=1)
    assert [number for number in range(600) if auth.verify_password(f"wrong {number}", cut)] == []


def test_a_hash_with_a_foreign_letter_in_it_fails() -> None:
    encoded = _hashed("synthetic secret")
    assert auth.verify_password("synthetic secret", f"{encoded[:-20]}!{encoded[-20:]}") is False
