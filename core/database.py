"""
core/database.py — Stage 6 of the pipeline: local logging / persistence.

A thin wrapper around Python's built-in sqlite3. Every processed item is logged
to a single `records` table: what the model extracted, what the operator
approved after editing, the resulting Midad record id, and the final status.

JSON payloads are stored as serialized text (the caller does json.dumps); this
module never interprets their contents — it just persists and returns them.

STATUS: Implemented (build Step 4).
"""

from __future__ import annotations

import sqlite3

import config
from core import auth

# Status values a record can have, kept as constants to avoid typos elsewhere.
STATUS_EXTRACTED = "extracted"  # extracted + reviewed, saved, not yet submitted
STATUS_SUBMITTED = "submitted"  # successfully entered into Midad
STATUS_FAILED = "failed"        # a Midad submission attempt failed

# The main table this tool uses. Created on demand by init_db().
_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS records (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at       TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    extracted_json   TEXT    NOT NULL,
    final_json       TEXT    NOT NULL,
    midad_record_id  TEXT,
    status           TEXT    NOT NULL,
    error            TEXT
)
"""

# ---------------------------------------------------------------------------
# Accounts (V2 Step 23) — the local single-account login.
# ---------------------------------------------------------------------------
# ONE account per device: the person who sets up the machine owns it and its
# records. That decision is why `records` is NOT modified here — no user_id
# column, no foreign key, no migration. With a single account every record
# belongs to it by definition, so a column holding one constant value forever
# would be dead weight. It also keeps save_record()'s signature unchanged, which
# is what stops the eval harness (and every other caller) from breaking.
_CREATE_USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    username       TEXT    NOT NULL UNIQUE,
    password_hash  TEXT    NOT NULL,
    display_name   TEXT    NOT NULL,
    created_at     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
)
"""

# The account columns that may ever leave this module. `password_hash` is
# deliberately ABSENT: no caller and no screen can display what it never gets.
_ACCOUNT_COLUMNS = "id, username, display_name, created_at"


class DatabaseError(Exception):
    """Raised when a database operation fails.

    Carries a clear message so the UI can report a logging problem without
    exposing a raw sqlite3 traceback.
    """


def _connect() -> sqlite3.Connection:
    """Open a connection to the configured SQLite file.

    Ensures the database's parent directory exists first (so a fresh checkout or
    a migrated install works without manual setup), and sets row_factory so
    callers get dict-like rows they can address by column name.
    """
    # Make sure the folder that will hold the .db file exists.
    config.DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(config.DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create the database file, the `records` table and the `users` table.

    Idempotent — safe to call on every application startup. Both CREATE
    statements use IF NOT EXISTS, so adding `users` to an existing install just
    creates the new table and leaves every catalogued record untouched.
    """
    try:
        conn = _connect()
        try:
            conn.execute(_CREATE_TABLE_SQL)
            conn.execute(_CREATE_USERS_TABLE_SQL)
            conn.commit()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not initialize the database: {exc}") from exc


def save_record(
    extracted_json: str,
    final_json: str,
    status: str,
    midad_record_id: str | None = None,
    error: str | None = None,
) -> int:
    """Insert a new processed-item row and return its new primary-key id.

    Args:
        extracted_json: The raw model output, serialized as JSON text.
        final_json: The operator-approved data, serialized as JSON text.
        status: One of STATUS_EXTRACTED / STATUS_SUBMITTED / STATUS_FAILED.
        midad_record_id: The id Midad assigned, if the item was submitted.
        error: A human-readable error message, if the item failed.

    Returns:
        The integer primary key of the inserted row.
    """
    sql = """
        INSERT INTO records (extracted_json, final_json, status, midad_record_id, error)
        VALUES (?, ?, ?, ?, ?)
    """
    try:
        conn = _connect()
        try:
            cursor = conn.execute(
                sql, (extracted_json, final_json, status, midad_record_id, error)
            )
            conn.commit()
            return int(cursor.lastrowid)
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not save the record: {exc}") from exc


def update_record_status(
    record_id: int,
    status: str,
    midad_record_id: str | None = None,
    error: str | None = None,
) -> None:
    """Update an existing row after a Midad submission attempt.

    Overwrites `status`, `midad_record_id`, and `error` together, which matches
    our flow: a success sets the Midad id and clears any error; a failure sets
    the error and leaves the Midad id empty.
    """
    sql = """
        UPDATE records
        SET status = ?, midad_record_id = ?, error = ?
        WHERE id = ?
    """
    try:
        conn = _connect()
        try:
            conn.execute(sql, (status, midad_record_id, error, record_id))
            conn.commit()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(
            f"Could not update record {record_id}: {exc}"
        ) from exc


def get_all_records() -> list[sqlite3.Row]:
    """Return every logged record, newest first, for display/analysis."""
    # Ordering by id DESC is a reliable newest-first sort (id auto-increments).
    sql = "SELECT * FROM records ORDER BY id DESC"
    try:
        conn = _connect()
        try:
            return conn.execute(sql).fetchall()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not read records: {exc}") from exc


# ===========================================================================
# Accounts (V2 Step 23) — local single-account login.
#
# This module OWNS storage; core/auth.py owns hashing. Callers pass plaintext in
# and never see a hash: create_account/verify_credentials/change_password call
# into auth internally, and every account dict returned from here excludes
# `password_hash` by construction (_ACCOUNT_COLUMNS). That is the mechanical
# reason no screen can ever display the password — the UI layer is never handed
# one, not even in a form it could decode.
# ===========================================================================
def _row_to_account(row: sqlite3.Row | None) -> dict | None:
    """Turn an account row into a plain dict (or None when there is no account)."""
    if row is None:
        return None
    return {
        "id": row["id"],
        "username": row["username"],
        "display_name": row["display_name"],
        "created_at": row["created_at"],
    }


def account_exists() -> bool:
    """True if this device already has its (single) account.

    Drives the first-run decision in the UI: no account → show account creation;
    account present → show login.
    """
    try:
        conn = _connect()
        try:
            row = conn.execute("SELECT COUNT(*) AS n FROM users").fetchone()
            return bool(row["n"])
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not read the account: {exc}") from exc


def get_account() -> dict | None:
    """Return the device's account WITHOUT its password hash, or None if unset."""
    sql = f"SELECT {_ACCOUNT_COLUMNS} FROM users ORDER BY id LIMIT 1"
    try:
        conn = _connect()
        try:
            return _row_to_account(conn.execute(sql).fetchone())
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not read the account: {exc}") from exc


def create_account(username: str, password: str, display_name: str) -> dict:
    """Create the device's one and only account and return it (hash excluded).

    Args:
        username: The login name (validated against auth.USERNAME_PATTERN).
        password: The plaintext password — hashed here, never stored as typed.
        display_name: The name shown in the top bar.

    Returns:
        The new account as a dict, without the password hash.

    Raises:
        DatabaseError: If an account already exists (one per device), if the
            username/password fail validation, or if the write fails.
    """
    username = (username or "").strip()
    display_name = (display_name or "").strip()

    # Guard the invariants here as well as in the UI, so the rules hold no matter
    # which caller (app, script, test) reaches this function.
    if not display_name:
        raise DatabaseError("Display name must not be empty.")
    if not auth.is_valid_username(username):
        raise DatabaseError("Username does not meet the required format.")
    if not auth.is_valid_password(password):
        raise DatabaseError("Password is shorter than the required minimum.")
    if account_exists():
        raise DatabaseError("An account already exists on this device.")

    sql = "INSERT INTO users (username, password_hash, display_name) VALUES (?, ?, ?)"
    try:
        conn = _connect()
        try:
            # Hash BEFORE the write: the plaintext never reaches the database.
            cursor = conn.execute(sql, (username, auth.hash_password(password), display_name))
            conn.commit()
            row = conn.execute(
                f"SELECT {_ACCOUNT_COLUMNS} FROM users WHERE id = ?", (cursor.lastrowid,)
            ).fetchone()
            return _row_to_account(row)
        finally:
            conn.close()
    except sqlite3.IntegrityError as exc:
        # The UNIQUE constraint on username is the last line of defence.
        raise DatabaseError(f"That username is already taken: {exc}") from exc
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not create the account: {exc}") from exc


def verify_credentials(username: str, password: str) -> dict | None:
    """Check a username/password pair against the stored account.

    Returns:
        The account dict (no hash) on success, or None when the username is
        unknown OR the password is wrong. The two failures are deliberately
        indistinguishable to the caller so the UI cannot leak which half was
        wrong — the login screen shows one combined message.
    """
    sql = "SELECT id, username, password_hash, display_name, created_at FROM users WHERE username = ?"
    try:
        conn = _connect()
        try:
            row = conn.execute(sql, ((username or "").strip(),)).fetchone()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not verify the credentials: {exc}") from exc

    if row is None:
        return None
    if not auth.verify_password(password, row["password_hash"]):
        return None
    return _row_to_account(row)


def update_display_name(user_id: int, display_name: str) -> dict:
    """Change the account's display name (the only editable identity field)."""
    display_name = (display_name or "").strip()
    if not display_name:
        raise DatabaseError("Display name must not be empty.")

    try:
        conn = _connect()
        try:
            conn.execute(
                "UPDATE users SET display_name = ? WHERE id = ?", (display_name, user_id)
            )
            conn.commit()
            row = conn.execute(
                f"SELECT {_ACCOUNT_COLUMNS} FROM users WHERE id = ?", (user_id,)
            ).fetchone()
            if row is None:
                raise DatabaseError("The account no longer exists.")
            return _row_to_account(row)
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not update the display name: {exc}") from exc


def set_password(user_id: int, new_password: str) -> None:
    """Overwrite the stored password hash WITHOUT checking the current password.

    Used by two callers only: change_password() below (which verifies first) and
    scripts/reset_password.py (the local admin recovery path, which is run by
    someone with physical access to the machine and its database file).
    """
    if not auth.is_valid_password(new_password):
        raise DatabaseError("Password is shorter than the required minimum.")

    try:
        conn = _connect()
        try:
            cursor = conn.execute(
                "UPDATE users SET password_hash = ? WHERE id = ?",
                (auth.hash_password(new_password), user_id),
            )
            conn.commit()
            if cursor.rowcount == 0:
                raise DatabaseError("The account no longer exists.")
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not update the password: {exc}") from exc


def change_password(user_id: int, current_password: str, new_password: str) -> bool:
    """Change the password, but only after the CURRENT one checks out.

    Returns:
        True when the password was changed; False when `current_password` is
        wrong (the caller shows a field-level error — this is not an exception).

    Raises:
        DatabaseError: If the account is missing or the new password is too short.
    """
    sql = "SELECT password_hash FROM users WHERE id = ?"
    try:
        conn = _connect()
        try:
            row = conn.execute(sql, (user_id,)).fetchone()
        finally:
            conn.close()
    except sqlite3.Error as exc:
        raise DatabaseError(f"Could not read the account: {exc}") from exc

    if row is None:
        raise DatabaseError("The account no longer exists.")
    # Wrong current password is an expected user error, not a failure state.
    if not auth.verify_password(current_password, row["password_hash"]):
        return False

    set_password(user_id, new_password)
    return True
