-- How a reading begins, what it is read from and what it costs (CLAUDE_V3 §4.7, §4.8; S-22). Never change this file:
-- databases record its SHA-256.

-- The click that began the job: a page that never saw the answer sends the same key again. NULL only from before.
ALTER TABLE jobs ADD COLUMN idempotency_key TEXT;
CREATE UNIQUE INDEX jobs_key ON jobs (user_id, idempotency_key);

-- The job that read the part: its own, or an earlier one that it was taken over from. NULL only from before.
ALTER TABLE job_parts ADD COLUMN read_by INTEGER REFERENCES jobs (id);

-- The photos that a part is read from, as they were when its job began: a photo that is replaced later keeps its row.
CREATE TABLE job_part_images (
    job_part_id  INTEGER NOT NULL REFERENCES job_parts (id),
    image_id     INTEGER NOT NULL REFERENCES item_images (id),
    PRIMARY KEY (job_part_id, image_id)
);

-- The attempt log: one row for each attempt of a call to Claude, whatever became of it. Never a photo, a text, a name
-- or a key; the crop and the size of what was sent stand with the part's photos. `component` and `page` as in
-- `job_parts`. `failure` tells apart what one code covers, as DNS, TLS and proxy. `unpriced`: it may have been billed,
-- and nobody knows how much; without it and without a cost it was not billed. Thinking is part of `output_tokens`.
CREATE TABLE provider_calls (
    id                           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id                      INTEGER NOT NULL REFERENCES users (id),
    job_id                       INTEGER NOT NULL REFERENCES jobs (id),
    component                    TEXT    NOT NULL CHECK (component IN ('metadata', 'abstract')),
    page                         INTEGER,
    attempt                      INTEGER NOT NULL,
    model                        TEXT    NOT NULL,
    returned_model               TEXT,
    effort                       TEXT    NOT NULL,
    thinking                     TEXT    NOT NULL,
    max_tokens                   INTEGER NOT NULL,
    prompt                       TEXT    NOT NULL,
    prompt_sha256                TEXT    NOT NULL,
    output_schema                TEXT    NOT NULL,
    output_schema_sha256         TEXT    NOT NULL,
    ended_at                     TEXT    NOT NULL,
    duration_ms                  INTEGER NOT NULL,
    outcome                      TEXT    NOT NULL,
    code                         TEXT,
    failure                      TEXT,
    http_status                  INTEGER,
    error_type                   TEXT,
    error_code                   TEXT,
    stop_reason                  TEXT,
    refusal_category             TEXT,
    request_id                   TEXT,
    workspace_id                 TEXT,
    service_tier                 TEXT,
    inference_geo                TEXT,
    input_tokens                 INTEGER,
    output_tokens                INTEGER,
    thinking_tokens              INTEGER,
    cache_creation_input_tokens  INTEGER,
    cache_read_input_tokens      INTEGER,
    cost_micro_usd               INTEGER,
    unpriced                     INTEGER NOT NULL CHECK (unpriced IN (0, 1)),
    CHECK (unpriced = 0 OR cost_micro_usd IS NULL),
    CHECK (ifnull(page, 0) IN (1, 2) AND component = 'abstract' OR page IS NULL AND component = 'metadata')
);

-- So that no attempt is counted twice.
CREATE UNIQUE INDEX provider_calls_attempt ON provider_calls (job_id, component, ifnull(page, 0), attempt);
