# Ported from V2 core/auth.py at v2-final (4b243bb) in S-08 (R-25). Changed: the scrypt cost N from 2**14 to 2**17 and
# maxmem from 64 to 256 MiB, with their comments (CLAUDE_V3 §4.10; S-05's finding C7: V2's maxmem refuses a 2**17
# hash), V3 file names and ruff format's layout; the rest is V2's. V2's storage (core/database.py) is S-18's and
# S-19's in V3. Changed in S-19: 8 characters in place of 6 (owner, decision 2 of CLAUDE_V3_HISTORY_2026Q4.md [DOC
# r73]); text that UTF-8 cannot hold is refused; a stored hash counts only with a cost and a length that V2 or V3 gave
# it (I-78), which `_parsed` checks, for `needs_new_hash` too.
"""
libtool/auth/passwords.py — password hashing and credential rules (V2 Step 23).

PURE functions only: no database access, no Streamlit, no file I/O. Storage is
accounts.py's and sessions.py's job; this module just turns a password into a hash and checks
one against it. Keeping it pure is what makes it directly unit-testable (see
tests/unit/test_passwords.py) and is why it lives apart from the storage layer.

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
# ("no password-strength policy beyond a sane minimum") — this is that minimum. It
# binds a new password only: a shorter one of V2 works until it is changed.
MIN_PASSWORD_LENGTH = 8

# Usernames are typed at a login box on a shared desktop, so they stay ASCII:
# letters, digits, dot, underscore, hyphen; 3 characters or more.
USERNAME_PATTERN = re.compile(r"^[a-zA-Z0-9._-]{3,}$")

# ---------------------------------------------------------------------------
# scrypt parameters.
# n=2**17 with r=8 costs 128 MiB and about 0.3 s per hash (OWASP's minimum; S-08
# raised V2's 2**14) — unnoticeable on a once-per-session login, but expensive to
# attack in bulk. They are encoded INTO each stored hash (see _ENCODED_FORMAT), so
# V2's 2**14 hashes still verify and these values can be raised again later.
# ---------------------------------------------------------------------------
_SCRYPT_N = 2**17
_SCRYPT_R = 8
_SCRYPT_P = 1
_SALT_BYTES = 16
_KEY_BYTES = 64
# OpenSSL rejects a run whose memory need exceeds maxmem; 128*n*r = 128 MiB here
# plus a little, so exactly 128 MiB is refused (measured in S-08) and 256 MiB leaves
# headroom. verify_password uses the same limit, so a hash made here always verifies.
_MAXMEM = 256 * 1024 * 1024
# Every cost (n, r, p) that a stored hash can have: V2's and the one above. Any other was
# not made by this program, and would let a damaged file choose how much work a login is.
_KNOWN_COSTS = ((2**14, 8, 1), (_SCRYPT_N, _SCRYPT_R, _SCRYPT_P))

# Stored form: "scrypt$n$r$p$<salt_b64>$<hash_b64>" — self-describing, so a hash
# written by an older parameter set still verifies after the constants change.
_ENCODED_FORMAT = "scrypt${n}${r}${p}${salt}${hash}"


def is_valid_username(username: str | None) -> bool:
    """True if the username matches the allowed pattern (see USERNAME_PATTERN)."""
    return bool(USERNAME_PATTERN.fullmatch((username or "").strip()))


def is_valid_password(password: str) -> bool:
    """True if a new password meets the minimum length and is text that can be stored."""
    return len(password or "") >= MIN_PASSWORD_LENGTH and is_text(password)


def is_text(value: str) -> bool:
    """False for half of a surrogate pair, which a JSON body can hold and UTF-8 cannot."""
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def hash_password(password: str) -> str:
    """Hash a plaintext password with a fresh random salt.

    Args:
        password: The plaintext password (never stored anywhere).

    Returns:
        The encoded hash string, safe to persist. The plaintext is not recoverable
        from it — which is exactly why the UI can only ever OFFER A CHANGE of
        password, never a display of one.

    Raises:
        ValueError: If the password is empty or cannot be encoded (see is_text).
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
    parsed = _parsed(encoded)
    if not password or parsed is None:
        return False
    (n, r, p), salt, expected = parsed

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
        # The typed text cannot be encoded, or this machine refuses the parameters — a
        # failed login rather than an exception that reaches the UI.
        return False

    # compare_digest keeps the comparison constant-time, so a wrong password can't
    # be narrowed down by timing how quickly it was rejected.
    return hmac.compare_digest(derived, expected)


def needs_new_hash(encoded: str) -> bool:
    """True unless the stored hash was made at today's cost: V2's were not, and a damaged one is none.

    So verify_password has done one hash at today's cost exactly when this is False.
    """
    parsed = _parsed(encoded)
    return parsed is None or parsed[0] != _KNOWN_COSTS[-1]


def _parsed(encoded: str) -> tuple[tuple[int, int, int], bytes, bytes] | None:
    """The cost, the salt and the hash in the stored form; None, so a failed login, for
    anything that this program or V2 did not write."""
    try:
        scheme, n_str, r_str, p_str, salt_b64, hash_b64 = (encoded or "").split("$")
        cost = int(n_str), int(r_str), int(p_str)
        salt = base64.b64decode(salt_b64, validate=True)
        expected = base64.b64decode(hash_b64, validate=True)
    except ValueError, TypeError:
        return None
    # A hash cut short would be right for many passwords: at one byte, for one in 256.
    if scheme != "scrypt" or cost not in _KNOWN_COSTS or len(expected) != _KEY_BYTES:
        return None
    return cost, salt, expected
