"""
core/database.py — Stage 6 of the pipeline: local logging / persistence.

A thin wrapper around Python's built-in sqlite3. Every processed item is logged
to a single `records` table: what the model extracted, what the operator
approved after editing, the resulting Midad record id, and the final status.

STATUS: Skeleton only — logic is implemented in build Step 4.
"""

from __future__ import annotations

import sqlite3

import config


def init_db() -> None:
    """Create the database file and `records` table if they don't exist.

    Idempotent — safe to call on every application startup.
    """
    raise NotImplementedError("Implemented in build Step 4.")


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
        status: One of e.g. "extracted", "submitted", "failed".
        midad_record_id: The id Midad assigned, if the item was submitted.
        error: A human-readable error message, if the item failed.

    Returns:
        The integer primary key of the inserted row.
    """
    raise NotImplementedError("Implemented in build Step 4.")


def update_record_status(
    record_id: int,
    status: str,
    midad_record_id: str | None = None,
    error: str | None = None,
) -> None:
    """Update an existing row after a Midad submission attempt."""
    raise NotImplementedError("Implemented in build Step 4.")


def get_all_records() -> list[sqlite3.Row]:
    """Return every logged record, newest first, for display/analysis."""
    raise NotImplementedError("Implemented in build Step 4.")
