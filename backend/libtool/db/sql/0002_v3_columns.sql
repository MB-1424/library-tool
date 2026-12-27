-- What V3 adds to V2's tables (CLAUDE_V3 §4.8): one new table and nullable columns only (R-29). Never change this file:
-- databases record its SHA-256.
CREATE TABLE schema_meta (
    migration   INTEGER PRIMARY KEY,
    applied_at  TEXT    NOT NULL,
    sha256      TEXT    NOT NULL
);

ALTER TABLE users ADD COLUMN role TEXT;
ALTER TABLE users ADD COLUMN disabled_at TEXT;
ALTER TABLE users ADD COLUMN password_changed_at TEXT;

ALTER TABLE records ADD COLUMN user_id INTEGER REFERENCES users (id);
ALTER TABLE records ADD COLUMN version INTEGER DEFAULT 1;
-- They stay NULL on V2's rows: V2 stored the clock of its machine without a time zone, and a guess would look like a fact.
ALTER TABLE records ADD COLUMN created_at_utc TEXT;
ALTER TABLE records ADD COLUMN updated_at_utc TEXT;

-- V2 has one account, which owns every record. A file with several was not made by V2: nobody there gets a right by guess.
UPDATE users SET role = 'admin' WHERE (SELECT count(*) FROM users) = 1;
UPDATE records SET user_id = (SELECT id FROM users) WHERE (SELECT count(*) FROM users) = 1;
