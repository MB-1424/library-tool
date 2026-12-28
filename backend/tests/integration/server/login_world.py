"""What the tests of the account and its logins share (S-19 round 1). Every name and password is synthetic (R-10).

A hash takes a quarter of a second, so an account that a test only needs is put in with a hash made once."""

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from functools import cache
from pathlib import Path

from database_world import started

from libtool.auth.passwords import hash_password
from libtool.auth.sessions import Sessions
from libtool.db.database import Database
from libtool.server_settings import LoginSettings

NAME, PASSWORD, SHOWN = "synthetic.user", "كلمة synthetic 1", "حساب تجريبي"
T0 = datetime(2027, 3, 1, 8, 0, tzinfo=UTC)
LIMITS = LoginSettings(idle_hours=8, longest_days=7)
HOUR, MINUTE, SECOND = timedelta(hours=1), timedelta(minutes=1), timedelta(seconds=1)


@cache
def the_hash() -> str:
    return hash_password(PASSWORD)


@contextmanager
def logins(data_dir: Path, settings: LoginSettings = LIMITS) -> Iterator[tuple[Database, Sessions]]:
    with started(data_dir) as database:
        yield database, Sessions(database, settings)


def add_account(database: Database, name: str = NAME, stored: str | None = None) -> int:
    with database.writing() as connection:
        added = connection.execute(
            "INSERT INTO users (username, password_hash, display_name, role) VALUES (?, ?, ?, 'admin')",
            (name, stored or the_hash(), SHOWN),
        )
        assert added.lastrowid is not None
        return added.lastrowid


def rows(database: Database, query: str, values: Sequence[object] = ()) -> list[tuple[object, ...]]:
    with database.reading() as connection:
        return connection.execute(query, values).fetchall()


def begun(sessions: Sessions, at: datetime = T0) -> str:
    token = sessions.log_in(NAME, PASSWORD, at)
    assert token is not None
    return token
