"""
core/auth.py — password hashing and credential rules (V2 Step 23).

PURE functions only: no database access, no Streamlit, no file I/O. Storage is
core/database.py's job; this module just turns a password into a hash and checks
one against it. Keeping it pure is what makes it directly unit-testable (see
tests/test_auth.py) and is why it lives apart from the storage layer.

🔒 HONEST-SECURITY FRAMING (CLAUDE_V2.md Step 23):
This is a LOCK ON A DOOR, NOT A SAFE. The SQLite file sits unencrypted on disk —
anyone with file access to the machine can read every record regardless of the
login. Hashing the password here only ensures that the PASSWORD itself is never
recoverable from the database; it does NOT make the catalogued data secure. No
part of the UI may imply otherwise.

Why scrypt: it is in Python's standard library (`hashlib.scrypt`), so the login
adds ZERO new dependencies, and it is deliberately slow + memory-hard, which is
what makes a stolen hash expensive to brute-force. Plaintext storage is forbidden.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import os
import re

# ---------------------------------------------------------------------------
# Credential rules — the same limits the design bundle's fields advertise, kept
# here as the single source of truth so the UI and the tests agree.
# ---------------------------------------------------------------------------
# Minimum password length. Step 23 explicitly rules out a heavier strength policy
# ("no password-strength policy beyond a sane minimum") — this is that minimum.
MIN_PASSWORD_LENGTH = 6

# Usernames are typed at a login box on a shared desktop, so they stay ASCII:
# letters, digits, dot, underscore, hyphen; 3 characters or more.
USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9._-]{3,}$")

# ---------------------------------------------------------------------------
# scrypt parameters.
# n=2**14 with r=8 costs ~16 MB and a few hundred ms per hash — unnoticeable on a
# once-per-session login, but expensive to attack in bulk. They are encoded INTO
# each stored hash (see _ENCODED_FORMAT), so these values can be raised later
# without invalidating existing accounts.
# ---------------------------------------------------------------------------
_SCRYPT_N = 2 ** 14
_SCRYPT_R = 8
_SCRYPT_P = 1
_SALT_BYTES = 16
_KEY_BYTES = 64
# OpenSSL rejects a run whose memory need exceeds maxmem; 128*n*r = 16 MB here,
# so 64 MB leaves headroom if the parameters above are ever increased.
_MAXMEM = 64 * 1024 * 1024

# Stored form: "scrypt$n$r$p$<salt_b64>$<hash_b64>" — self-describing, so a hash
# written by an older parameter set still verifies after the constants change.
_ENCODED_FORMAT = "scrypt${n}${r}${p}${salt}${hash}"


def is_valid_username(username: str) -> bool:
    """True if the username matches the allowed pattern (see USERNAME_PATTERN)."""
    return bool(USERNAME_PATTERN.fullmatch((username or "").strip()))


def is_valid_password(password: str) -> bool:
    """True if the password meets the minimum length."""
    return len(password or "") >= MIN_PASSWORD_LENGTH


def hash_password(password: str) -> str:
    """Hash a plaintext password with a fresh random salt.

    Args:
        password: The plaintext password (never stored anywhere).

    Returns:
        The encoded hash string, safe to persist. The plaintext is not recoverable
        from it — which is exactly why the UI can only ever OFFER A CHANGE of
        password, never a display of one.

    Raises:
        ValueError: If the password is empty.
    """
    if not password:
        raise ValueError("Password must not be empty.")

    # A per-account random salt makes identical passwords hash differently and
    # defeats precomputed (rainbow-table) attacks.
    salt = os.urandom(_SALT_BYTES)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        dklen=_KEY_BYTES,
        maxmem=_MAXMEM,
    )
    return _ENCODED_FORMAT.format(
        n=_SCRYPT_N,
        r=_SCRYPT_R,
        p=_SCRYPT_P,
        salt=base64.b64encode(salt).decode("ascii"),
        hash=base64.b64encode(derived).decode("ascii"),
    )


def verify_password(password: str, encoded: str) -> bool:
    """Check a plaintext password against a stored encoded hash.

    Re-derives the hash using the parameters recorded IN the stored string (not
    the current module constants), so old accounts keep working after a parameter
    change.

    Args:
        password: The plaintext password just typed by the operator.
        encoded: The stored hash string produced by hash_password().

    Returns:
        True on a match, False otherwise. A malformed or empty stored value
        returns False rather than raising — a corrupt row must read as "wrong
        password", never as a crash or an accidental pass.
    """
    if not password or not encoded:
        return False

    # Parse the self-describing stored format; anything unexpected fails closed.
    try:
        scheme, n_str, r_str, p_str, salt_b64, hash_b64 = encoded.split("$")
        if scheme != "scrypt":
            return False
        n, r, p = int(n_str), int(r_str), int(p_str)
        salt = base64.b64decode(salt_b64)
        expected = base64.b64decode(hash_b64)
    except (ValueError, TypeError):
        return False

    try:
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=n,
            r=r,
            p=p,
            dklen=len(expected),
            maxmem=_MAXMEM,
        )
    except ValueError:
        # Stored parameters are unusable on this machine (e.g. absurd n) — treat
        # as a failed login rather than letting the exception reach the UI.
        return False

    # compare_digest keeps the comparison constant-time, so a wrong password can't
    # be narrowed down by timing how quickly it was rejected.
    return hmac.compare_digest(derived, expected)
