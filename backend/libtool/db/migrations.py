"""The numbered migrations (S-18; D-19, R-29; CLAUDE_V3.md 4.8): what a file must be before it is touched, and how it is
brought to this version's tables.

A file's version is its `user_version`: 0 for V2's and for a new one. Everything missing is applied in one transaction,
after a backup made inside it, so the backup is exactly what the upgrade starts from, and a failure or a crash at any
point leaves the file as it was. `schema_meta` keeps each migration's number, time and SHA-256."""

import hashlib
import sqlite3
from collections.abc import Callable, Mapping, Sequence
from contextlib import closing
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from libtool.db.errors import DatabaseError, DatabaseErrorCode, error_name, is_busy

SQL = Path(__file__).resolve().parent / "sql"
# Every migration in its order, with the SHA-256 of its exact bytes. A row never changes once it is merged: databases
# hold it. A new migration is a new file and a new row.
KNOWN_SHA256: Mapping[str, str] = {
    "0001_v2_tables.sql": "716bb3c276e41c2d825632eebf40cc815b4787cd3428b54b0e54a4d552b78d14",
    "0002_v3_columns.sql": "2722a0ab8ab2b5808e6452b5b02d0e8a64c4372f2a12833f0975910520d1913b",
    "0003_sessions.sql": "13c86998ceae4eb378d2044c2e2c60fa1db3c90fdfe15d62551cbb9aad337445",
    "0004_items.sql": "93ebe854b754a93531f3602c5f4743e0a5ebf8c7facfc5852ec37870b7a14d56",
    "0005_jobs.sql": "cfd0cd134970c0cddf53bf5d669425dc8ae862ed7d7bdcc93d3bfb53d24cea66",
    "0006_readings.sql": "39fdcf62e0e50c72ff3a16c28deab56db112368f06c18d1bc4811882baedd998",
}


@dataclass(frozen=True)
class Migration:
    number: int
    name: str
    sql: str

    @property
    def sha256(self) -> str:
        return hashlib.sha256(self.sql.encode("utf-8")).hexdigest()


def load_migrations(folder: Path = SQL, known: Mapping[str, str] = KNOWN_SHA256) -> tuple[Migration, ...]:
    """The program's own migrations, or DATABASE_UNUSABLE when a file's bytes are not the known ones, as after a
    checkout with other line ends (I-62)."""
    migrations = []
    for number, (name, sha256) in enumerate(known.items(), start=1):
        data = (folder / name).read_bytes()
        if hashlib.sha256(data).hexdigest() != sha256:
            raise _unusable(f"{name} is not the file this version of the program was made with")
        migrations.append(Migration(number, name, data.decode("utf-8")))
    return tuple(migrations)


def checked_version(connection: sqlite3.Connection, migrations: Sequence[Migration]) -> int | None:
    """The file's version, None for an empty one, or DATABASE_UNUSABLE; reads only.

    The tables must be exactly the ones the migrations up to that version make; V2's file may lack a table of the two,
    since V2 made the second one later."""
    problems = connection.execute("PRAGMA quick_check").fetchall()
    if problems != [("ok",)]:
        raise _unusable(f"the file is damaged (problems found: {len(problems)})")
    version = int(connection.execute("PRAGMA user_version").fetchone()[0])
    if version > migrations[-1].number:
        newest = migrations[-1].number
        raise _unusable(f"the file has version {version}, from a newer program; this one knows up to {newest}")
    found = _tables(connection)
    if version == 0 and not found:
        return None
    applied = migrations[: max(version, 1)]
    expected = _tables_after(applied)
    if not (found == expected if version else found.items() <= expected.items()):
        raise _unusable(f"the file's tables are not the ones of version {version}")
    if "schema_meta" in found:
        rows = connection.execute("SELECT migration, sha256 FROM schema_meta ORDER BY migration").fetchall()
        if rows != [(migration.number, migration.sha256) for migration in applied]:
            raise _unusable("the file was upgraded by other migrations than this program's")
    return version


def upgrade(
    connection: sqlite3.Connection,
    version: int | None,
    migrations: Sequence[Migration],
    back_up: Callable[[], Path],
) -> Path | None:
    """Apply every migration after `version`, all or none, and return the backup made first; an empty file has nothing
    to back up. Raises DATABASE_UNUSABLE, or DB_BUSY while another program holds the file."""
    backup = None
    doing = "the backup before the upgrade failed, so nothing was changed"
    # Not IMMEDIATE: SQLite copies no database whose own connection writes. The first change takes the write lock.
    connection.execute("BEGIN")
    try:
        connection.execute("SELECT count(*) FROM sqlite_schema").fetchone()  # begins to read, which holds off others
        if version is not None:
            backup = back_up()
        for migration in migrations[version or 0 :]:
            doing = f"{migration.name} failed; the file is as it was" + (
                f", its backup is {backup.name}" if backup else ""
            )
            connection.executescript(migration.sql)
        now = datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
        connection.executemany(
            "INSERT INTO schema_meta (migration, applied_at, sha256) VALUES (?, ?, ?)",
            [(migration.number, now, migration.sha256) for migration in migrations[version or 0 :]],
        )
        connection.execute(f"PRAGMA user_version = {migrations[-1].number:d}")
        connection.execute("COMMIT")
    except BaseException as error:
        if connection.in_transaction:
            connection.execute("ROLLBACK")
        if isinstance(error, sqlite3.Error | OSError):
            code = DatabaseErrorCode.BUSY if is_busy(error) else DatabaseErrorCode.UNUSABLE
            raise DatabaseError(code, f"{doing} ({error_name(error)})") from error
        raise
    return backup


def _tables(connection: sqlite3.Connection) -> dict[str, str]:
    """Everything the file defines by name, without SQLite's own, each text with its spaces evened out."""
    rows = connection.execute(r"SELECT name, sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite\_%' ESCAPE '\'")
    return {name: " ".join((sql or "").split()) for name, sql in rows}


def _tables_after(migrations: Sequence[Migration]) -> dict[str, str]:
    with closing(sqlite3.connect(database=":memory:", autocommit=True)) as empty:
        for migration in migrations:
            empty.executescript(migration.sql)
        return _tables(empty)


def _unusable(detail: str) -> DatabaseError:
    return DatabaseError(DatabaseErrorCode.UNUSABLE, detail)
