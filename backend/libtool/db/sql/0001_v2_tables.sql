-- V2's two tables, as core/database.py made them at `v2-final` (lines 27-37 and 48-56), word for word: IF NOT EXISTS lets
-- a V2 file and a new one take the same road. Never change this file: databases record its SHA-256.
CREATE TABLE IF NOT EXISTS records (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at       TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    extracted_json   TEXT    NOT NULL,
    final_json       TEXT    NOT NULL,
    midad_record_id  TEXT,
    status           TEXT    NOT NULL,
    error            TEXT
);
CREATE TABLE IF NOT EXISTS users (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    username       TEXT    NOT NULL UNIQUE,
    password_hash  TEXT    NOT NULL,
    display_name   TEXT    NOT NULL,
    created_at     TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);
