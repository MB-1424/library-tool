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

# Status values a record can have, kept as constants to avoid typos elsewhere.
STATUS_EXTRACTED = "extracted"  # extracted + reviewed, saved, not yet submitted
STATUS_SUBMITTED = "submitted"  # successfully entered into Midad
STATUS_FAILED = "failed"        # a Midad submission attempt failed

# The single table this tool uses. Created on demand by init_db().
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
    """Create the database file and `records` table if they don't exist.

    Idempotent — safe to call on every application startup.
    """
    try:
        conn = _connect()
        try:
            conn.execute(_CREATE_TABLE_SQL)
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
