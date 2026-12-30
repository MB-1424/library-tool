-- The jobs (CLAUDE_V3 §4.7, §4.8; D-18): one row in `jobs` for each reading of an item. One with `ended_at` never changes.
-- Never change this file: databases record its SHA-256.
CREATE TABLE jobs (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id   INTEGER NOT NULL REFERENCES items (id),
    user_id   INTEGER NOT NULL REFERENCES users (id),
    state     TEXT    NOT NULL
              CHECK (state IN ('running', 'succeeded', 'partial', 'failed', 'cancelled', 'interrupted')),
    code      TEXT,
    begun_at  TEXT    NOT NULL,
    ended_at  TEXT,
    CHECK ((state = 'running') = (ended_at IS NULL))
);

-- An item is read once at a time.
CREATE UNIQUE INDEX jobs_running ON jobs (item_id) WHERE state = 'running';

-- What a job reads: the metadata, and each abstract page by its number, 1 or 2 as in `item_images`. `outcome` is NULL
-- until the part is final; `code` says why it is not ok; `result` is what was read, as JSON.
CREATE TABLE job_parts (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    job_id     INTEGER NOT NULL REFERENCES jobs (id),
    component  TEXT    NOT NULL CHECK (component IN ('metadata', 'abstract')),
    page       INTEGER,
    outcome    TEXT    CHECK (outcome IN ('ok', 'failed', 'suspect')),
    code       TEXT,
    result     TEXT,
    CHECK (ifnull(page, 0) IN (1, 2) AND component = 'abstract' OR page IS NULL AND component = 'metadata')
);

-- One row for each part. NULL is never equal to NULL in an index, so the metadata counts as page 0.
CREATE UNIQUE INDEX job_parts_part ON job_parts (job_id, component, ifnull(page, 0));
