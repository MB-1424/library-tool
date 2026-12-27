"""A copy of the database made by SQLite itself (S-18; CLAUDE_V3.md 4.8), whole even while the file is in use, and
checked before it counts. Round 3 adds the daily one, the numbers kept, BACKUP_DIR and the restore."""

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from libtool.db.connection import connect

BACKUPS_FOLDER = "backups"
UPGRADE_BACKUP = "library-%Y%m%dT%H%M%S%fZ-before-upgrade.db"  # by the UTC time, so names sort by age


def back_up(source: sqlite3.Connection, data_dir: Path) -> Path:
    """Copy what `source` reads into DATA_DIR/backups and check the copy; raises OSError or sqlite3.Error.

    `source` has begun to read: otherwise Python tries again without end while another program holds the file."""
    folder = data_dir / BACKUPS_FOLDER
    folder.mkdir(exist_ok=True)
    final = folder / f"{datetime.now(UTC):{UPGRADE_BACKUP}}"
    unchecked = final.with_suffix(".partial")
    try:
        target = connect(unchecked, "rwc", 0)
        try:
            source.backup(target)
        finally:
            target.close()
        copy = connect(unchecked, "ro&immutable=1", 0)  # from the disk again, as a restore would read it
        try:
            if copy.execute("PRAGMA quick_check").fetchall() != [("ok",)] or _contents(copy) != _contents(source):
                raise sqlite3.DatabaseError("the copy is not the database")
        finally:
            copy.close()
        unchecked.rename(final)
    except BaseException:
        unchecked.unlink(missing_ok=True)
        raise
    return final


def _contents(connection: sqlite3.Connection) -> tuple[object, ...]:
    """The version, every table's text and its number of rows."""
    tables = connection.execute("SELECT name, sql FROM sqlite_schema WHERE type = 'table' ORDER BY name").fetchall()
    quoted = ['"{}"'.format(name.replace('"', '""')) for name, _ in tables]
    rows = [connection.execute(f"SELECT count(*) FROM {name}").fetchone() for name in quoted]  # noqa: S608 - its own tables
    return connection.execute("PRAGMA user_version").fetchone(), tables, rows
