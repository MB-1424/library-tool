-- The items and their photos (CLAUDE_V3 §4.8; D-21): one row in `items` for each thesis or book that is being catalogued.
-- Never change this file: databases record its SHA-256.
CREATE TABLE items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL REFERENCES users (id),
    state       TEXT    NOT NULL CHECK (state IN ('draft', 'extracted', 'saved', 'discarded')),
    created_at  TEXT    NOT NULL,
    changed_at  TEXT    NOT NULL,
    saved_at    TEXT
);

-- One row for each photo that an item has or had. Its files are DATA_DIR/images/<file_name>.jpg and, small,
-- <file_name>-small.jpg. `removed_at`: it is no longer the item's, and its files may go; `purged_at`: they are gone. The
-- row stays, and with it what the photo was; `source_...` describes the original, which is never kept.
CREATE TABLE item_images (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id        INTEGER NOT NULL REFERENCES items (id),
    role           TEXT    NOT NULL CHECK (role IN ('title_page', 'cover', 'abstract_page')),
    page           INTEGER,
    file_name      TEXT    NOT NULL UNIQUE,
    sha256         TEXT    NOT NULL,
    width          INTEGER NOT NULL,
    height         INTEGER NOT NULL,
    crop_box       TEXT,
    source_sha256  TEXT    NOT NULL,
    source_format  TEXT    NOT NULL,
    source_bytes   INTEGER NOT NULL,
    source_width   INTEGER NOT NULL,
    source_height  INTEGER NOT NULL,
    stored_at      TEXT    NOT NULL,
    removed_at     TEXT,
    purged_at      TEXT,
    CHECK (ifnull(page, 0) IN (1, 2) AND role = 'abstract_page' OR page IS NULL AND role <> 'abstract_page')
);

-- One photo in each place of an item. NULL is never equal to NULL in an index, so a place without a page counts as 0.
CREATE UNIQUE INDEX item_images_place ON item_images (item_id, role, ifnull(page, 0)) WHERE removed_at IS NULL;
