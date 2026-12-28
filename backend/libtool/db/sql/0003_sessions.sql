-- The logins (CLAUDE_V3 §4.10; D-20): one row for each browser that is logged in. Only that browser's cookie has the token;
-- here is its SHA-256. When a login ends follows from the two times and the settings, so new settings bind old logins too.
-- Never change this file: databases record its SHA-256.
CREATE TABLE sessions (
    token_sha256  TEXT    NOT NULL PRIMARY KEY,
    user_id       INTEGER NOT NULL REFERENCES users (id),
    created_at    TEXT    NOT NULL,
    last_used_at  TEXT    NOT NULL
);
