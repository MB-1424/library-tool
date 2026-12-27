"""The upgrade on a copy of a real V2 database (S-18 AC-6; R-29; CLAUDE_V3.md 4.8). Run by hand on the
owner's Mac, never by CI: it copies the file into a temporary folder, runs the program's own start on the copy, compares
every value that V2 stored, brings the backup made before the upgrade back in its place, compares again, and deletes the
copy.

The original is only read, byte by byte; SQLite never opens it. What is printed: counts, yes or no, and fingerprints of
whole tables, never a value (R-10). Ends with 0 when everything is equal, else with 1.

Run in backend/: .venv/bin/python -X warn_default_encoding -m scripts.migration_check ../data/library.db
"""

import hashlib
import shutil
import sqlite3
import sys
import tempfile
from collections.abc import Sequence
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from libtool.db.backup import BACKUPS_FOLDER
from libtool.db.connection import connect
from libtool.db.database import DATABASE_FILE, open_database
from libtool.db.errors import DatabaseError
from libtool.db.instance import InstanceLock
from libtool.db.restore import restore
from libtool.server_settings import DatabaseSettings

V2_COLUMNS = {
    "records": ("id", "created_at", "extracted_json", "final_json", "midad_record_id", "status", "error"),
    "users": ("id", "username", "password_hash", "display_name", "created_at"),
}
Values = dict[str, list[tuple[object, ...]]]  # by "table.column": each row's type and bytes


def main(arguments: Sequence[str]) -> int:
    if len(arguments) != 1 or not Path(arguments[0]).is_file():
        print("usage: python -m scripts.migration_check <the V2 database's file>")
        return 1
    original = Path(arguments[0])
    before = _outside(original)
    with tempfile.TemporaryDirectory(prefix="libtool-migration-check-") as folder:
        copy = Path(folder) / DATABASE_FILE
        shutil.copyfile(original, copy)
        try:
            equal = _check(copy)
        except (DatabaseError, sqlite3.Error) as error:
            print(f"the check stopped: {error if isinstance(error, DatabaseError) else type(error).__name__}")
            equal = False
    untouched = _outside(original) == before
    print(f"the original: SHA-256 {before[0]}; its bytes, size, time and folder unchanged: {_yes(untouched)}")
    print("the copy: deleted")
    print("RESULT: everything equal" if equal and untouched else "RESULT: NOT EQUAL")
    return 0 if equal and untouched else 1


def _check(copy: Path) -> bool:
    v2 = _values(copy)
    settings = DatabaseSettings(busy_timeout_ms=5_000, daily_backups_kept=1, upgrade_backups_kept=1)
    with InstanceLock(copy.parent, settings.busy_timeout_ms) as lock:
        open_database(lock, settings).close()
        upgraded = hashlib.sha256(copy.read_bytes()).hexdigest()
        v3 = _values(copy)
        open_database(lock, settings).close()
        same_again = hashlib.sha256(copy.read_bytes()).hexdigest() == upgraded
    results = [_compared(table, v2, v3) for table in V2_COLUMNS]
    backups = list((copy.parent / BACKUPS_FOLDER).iterdir())
    backed_up = len(backups) == 1 and _values(backups[0]) == v2
    print(f"the backup made before the upgrade holds the same values: {_yes(backed_up)}")
    print(f"a second start changed no byte: {_yes(same_again)}")
    with closing(connect(copy, "ro&immutable=1", 0)) as file:
        version = file.execute("PRAGMA user_version").fetchone()[0]
        admins = file.execute("SELECT count(*) FROM users WHERE role = 'admin'").fetchone()[0]
        owned = file.execute("SELECT count(*) FROM records JOIN users ON users.id = records.user_id").fetchone()[0]
        sound = file.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
    rights = f"accounts with role admin: {admins}; records with an owner: {owned}"
    print(f"now version {version}; {rights}; sound: {_yes(sound)}")
    with InstanceLock(copy.parent, settings.busy_timeout_ms) as lock:
        restore(lock, backups, settings.busy_timeout_ms, datetime.now(UTC))
    restored = _values(copy) == v2
    print(f"that backup, restored over the upgraded copy, gives the same values: {_yes(restored)}")
    return all(results) and backed_up and same_again and sound and restored


def _compared(table: str, v2: Values, v3: Values) -> bool:
    columns = [f"{table}.{column}" for column in V2_COLUMNS[table]]
    different = [name for name in columns if v2[name] != v3[name]]
    marks = _fingerprint(v2, columns), _fingerprint(v3, columns)
    rows = f"{len(v2[columns[0]])} before, {len(v3[columns[0]])} after"
    print(f"{table}: {rows}; V2's columns equal: {len(columns) - len(different)} of {len(columns)}", end="")
    print(f"; different: {', '.join(different)}" if different else "", end="")
    print(f"; fingerprint {marks[0]} before, {marks[1]} after")
    if table == "records":
        for name in ("records.extracted_json", "records.final_json"):
            print(f"  {name}: {sum(a == b for a, b in zip(v2[name], v3[name], strict=False))} equal byte for byte")
    return not different


def _values(path: Path) -> Values:
    values: Values = {}
    with closing(connect(path, "ro&immutable=1", 0)) as file:
        for table, columns in V2_COLUMNS.items():
            for column in columns:
                query = f"SELECT typeof({column}), CAST({column} AS BLOB) FROM {table} ORDER BY id"  # noqa: S608 - fixed names
                values[f"{table}.{column}"] = file.execute(query).fetchall()
    return values


def _fingerprint(values: Values, columns: list[str]) -> str:
    # Of the whole table: a single short value could be guessed from a fingerprint of its own.
    return hashlib.sha256(repr([values[name] for name in columns]).encode()).hexdigest()[:16]


def _outside(path: Path) -> tuple[str, int, int, list[str]]:
    state = path.stat()
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return digest, state.st_size, state.st_mtime_ns, sorted(entry.name for entry in path.parent.iterdir())


def _yes(value: bool) -> str:
    return "yes" if value else "NO"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
