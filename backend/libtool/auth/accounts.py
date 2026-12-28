"""The account as the rest of the app may see it (S-19; CLAUDE_V3.md 4.10): its hash never leaves this package (4.3).

V3 starts with one account (owner, 2026-12-28, decision 1 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r74]). Nothing here counts
on that: each function takes the account it is about, so that others can follow (I-95). All of it blocks (R-32)."""

from dataclasses import dataclass

from libtool.auth.passwords import is_text
from libtool.db.database import Database

COLUMNS = "users.id, users.username, users.display_name, users.role"  # of an Account, in its order


@dataclass(frozen=True)
class Account:
    id: int
    username: str
    display_name: str
    role: str | None


def any_account(database: Database) -> bool:
    """Whether the first setup is over."""
    with database.reading() as connection:
        return bool(connection.execute("SELECT EXISTS (SELECT 1 FROM users)").fetchone()[0])


def all_accounts(database: Database) -> list[Account]:
    with database.reading() as connection:
        return [Account(*row) for row in connection.execute(f"SELECT {COLUMNS} FROM users ORDER BY id")]  # noqa: S608 - fixed names


def is_valid_display_name(name: str) -> bool:
    return bool(name.strip()) and is_text(name)


def rename(database: Database, account_id: int, display_name: str) -> Account:
    """Change the name that is shown; the one that logs in stays. The caller has checked the new one."""
    if not is_valid_display_name(display_name):
        raise ValueError("not a display name")
    with database.writing() as connection:
        connection.execute("UPDATE users SET display_name = ? WHERE id = ?", (display_name.strip(), account_id))
        row = connection.execute(f"SELECT {COLUMNS} FROM users WHERE id = ?", (account_id,)).fetchone()  # noqa: S608 - fixed names
    return Account(*row)
