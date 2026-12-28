"""The command for a forgotten password (S-19 AC-11; K-107; CLAUDE_V3.md 4.10), run by hand while the program is
stopped. Nobody can read the old password, so it sets a new one, and every login of the account ends.

Run in backend/: .venv/bin/python -m scripts.set_password, on Windows .venv\\Scripts\\python -m scripts.set_password

It names the account and asks for the new password twice, hidden. It takes no argument: a password on a command line
stays in the terminal's history, and other programs can read it. It opens the database as a start of the program does,
so a file of V2 is upgraded first, after its backup.
"""

import getpass
import os
import sys
import warnings
from collections.abc import Callable, Mapping, Sequence
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from libtool.auth.accounts import all_accounts
from libtool.auth.passwords import MIN_PASSWORD_LENGTH, is_valid_password
from libtool.auth.sessions import set_password
from libtool.db.database import DATABASE_FILE, Database, open_database
from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.db.instance import InstanceLock
from libtool.settings import SettingsError, load_settings, require_data_dir

BACKEND = Path(__file__).resolve().parents[1]


class _NothingChanged(Exception):
    """Why the command ends without a new password, in words for the person at the terminal."""


def hidden(prompt: str) -> str:
    """What is typed, never shown. Where that cannot be promised nothing is asked: Python would warn and show it, and
    on Windows it would pass over a pipe and wait for the keys of a console that may not be there."""
    if sys.stdin is None or not sys.stdin.isatty():
        raise _NothingChanged("a password is typed by hand; run this in a terminal window of its own")
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        try:
            return getpass.getpass(prompt)
        except getpass.GetPassWarning:
            raise _NothingChanged("this window cannot hide what is typed; use another terminal") from None


def main(
    arguments: Sequence[str],
    settings_file: Path,
    env_file: Path | None,
    environ: Mapping[str, str],
    ask: Callable[[str], str] = hidden,
) -> int:
    try:
        if arguments:  # never repeated here: it may be a password
            raise _NothingChanged(
                "it takes no argument, it asks for the password itself; one that was typed on the command line is in"
                " the terminal's history now, so choose another"
            )
        settings = load_settings(settings_file, env_file, environ)
        data_dir = require_data_dir(settings)
        second = None if settings.backup_dir is None else Path(settings.backup_dir)
        # Held until the end, so that no start comes between: the program is the one that writes (4.8).
        with InstanceLock(data_dir, settings.database.busy_timeout_ms) as lock:
            if not (data_dir / DATABASE_FILE).exists():  # opening it would make a new one
                raise _NothingChanged(f"DATA_DIR has no {DATABASE_FILE}; start the program, and it says what to do")
            with closing(open_database(lock, settings.database, backup_dir=second)) as database:
                _change(database, ask)
    except SettingsError as error:  # each problem names a setting, never a value (R-23)
        print("CONFIG_INVALID:", "; ".join(error.problems))
        return 1
    except _NothingChanged as why:
        print(f"no password was changed: {why}")
        return 1
    except DatabaseError as error:
        print(f"no password was changed: {error}")
        if error.code is DatabaseErrorCode.INSTANCE_LOCKED:
            print("stop it first, with Ctrl-C in its window; then run this again")
        return 1
    except KeyboardInterrupt, EOFError:  # Ctrl-C or Ctrl-D, while it waits or asks
        print("\nno password was changed: it was stopped by hand")
        return 1
    print("the new password is set, and every login has ended; start the program again as usual")
    return 0


def _change(database: Database, ask: Callable[[str], str]) -> None:
    accounts = all_accounts(database)
    if not accounts:
        raise _NothingChanged("there is no account yet; start the program and make it there")
    if len(accounts) > 1:  # V3 starts with one (I-95)
        raise _NothingChanged(f"there are {len(accounts)} accounts, and this command cannot choose between them")
    [account] = accounts
    print(f"account: {_printable(account.username)} ({_printable(account.display_name)})", flush=True)
    new = ask(f"new password, {MIN_PASSWORD_LENGTH} characters or more (nothing shows while you type): ")
    if not is_valid_password(new):
        raise _NothingChanged(f"it needs {MIN_PASSWORD_LENGTH} characters or more, all of them valid text")
    if ask("the same again: ") != new:
        raise _NothingChanged("the two are not the same")
    set_password(database, account.id, new, datetime.now(UTC))


def _printable(name: str) -> str:
    """A name with the characters that this output knows, and the others as their numbers: written to a file or a pipe,
    Windows' own code page may have no Arabic, and Python would stop there."""
    encoding = sys.stdout.encoding or "utf-8"
    return name.encode(encoding, "backslashreplace").decode(encoding)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:], BACKEND / "settings.toml", BACKEND / ".env", os.environ))
