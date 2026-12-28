"""The restore command (S-18 AC-9; CLAUDE_V3.md 4.8), run by hand while the program is stopped. It prints names, times
and counts, never a value.

Run in backend/ (`...` is `.venv/bin/python -X warn_default_encoding -m scripts.restore`):
  ...                    lists the backups in DATA_DIR/backups and in BACKUP_DIR, and says which files are damaged or
                         cannot be read
  ... <name or path>     puts that one in the database's place; the database it replaces is kept in a folder of DATA_DIR

Close any other program that has library.db open first. Windows refuses to move the file while one has it open; macOS
and Linux do not, and SQLite in that program could then delete the restored database's WAL.
"""

import os
import sys
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from pathlib import Path

from libtool.db.backup import BACKUPS_FOLDER, backups_in, is_whole, made_at
from libtool.db.errors import DatabaseError, error_name
from libtool.db.instance import InstanceLock
from libtool.db.restore import restore
from libtool.settings import SettingsError, load_settings, require_data_dir

BACKEND = Path(__file__).resolve().parents[1]


def main(arguments: Sequence[str], environ: Mapping[str, str], env_file: Path | None) -> int:
    try:
        settings = load_settings(BACKEND / "settings.toml", env_file, environ)
        data_dir = require_data_dir(settings)
        folders = {"DATA_DIR": data_dir / BACKUPS_FOLDER}
        if settings.backup_dir is not None:
            folders["BACKUP_DIR"] = Path(settings.backup_dir)
        if len(arguments) != 1:
            return _list(folders, settings.database.busy_timeout_ms)
        asked = Path(arguments[0])
        places = [asked] if asked.name != arguments[0] else [folder / asked for folder in folders.values()]
        with InstanceLock(data_dir, settings.database.busy_timeout_ms) as lock:
            done = restore(lock, places, settings.database.busy_timeout_ms, datetime.now(UTC))
    except SettingsError as error:  # each problem names a setting, never a value (R-23)
        print("CONFIG_INVALID:", "; ".join(error.problems))
        return 1
    except DatabaseError as error:
        print(f"not restored: {error}")
        return 1
    print(f"restored: {done.backup.name}, made {_local(done.backup)}, {done.records} records")
    if done.replaced is not None:
        print(f"the database it replaces is kept in DATA_DIR/{done.replaced.name}")
    print("start the program again as usual; everyone logs in again")
    return 0


def _list(folders: Mapping[str, Path], timeout_ms: int) -> int:
    def state(copy: Path) -> str:
        nonlocal timeout_ms
        try:
            return "good" if is_whole(copy, timeout_ms) else "DAMAGED"
        except OSError as error:
            timeout_ms = 0  # one wait is enough for the whole list
            return f"cannot be read ({error_name(error)})"

    names = {backup.name for folder in folders.values() for backup in backups_in(folder)}
    for name in sorted(names, reverse=True):
        copies = {where: folder / name for where, folder in folders.items() if (folder / name).exists()}
        states = ", ".join(f"{where}: {state(copy)}" for where, copy in copies.items())
        print(f"{_local(Path(name))}  {name}  {states}")
    print(f"{len(names)} backups, the newest first; to bring one back, give its name to the same command")
    return 0


def _local(backup: Path) -> str:
    return f"{made_at(backup).astimezone():%Y-%m-%d %H:%M}"  # as this computer's clock shows it


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], os.environ, BACKEND / ".env"))
