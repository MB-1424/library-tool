"""What the tests of the account and its logins share (S-19). Every name and password is synthetic (R-10).

A hash takes a quarter of a second, so an account that a test only needs is put in with a hash made once, and
`remembered` works out each one that repeats a single time."""

import hashlib
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from functools import cache
from pathlib import Path

import httpx2
import pytest
from app_world import settings_for
from database_world import started
from fastapi import FastAPI

from libtool.api.app import create_app
from libtool.auth.passwords import hash_password
from libtool.auth.sessions import Sessions
from libtool.db.database import Database
from libtool.server_settings import LoginSettings

NAME, PASSWORD, SHOWN = "synthetic.user", "كلمة synthetic 1", "حساب تجريبي"
T0 = datetime(2027, 3, 1, 8, 0, tzinfo=UTC)
LIMITS = LoginSettings(idle_hours=8, longest_days=7, wrong_tries=5, wrong_tries_minutes=15)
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


class Clock:
    """The time as the test tells it."""

    def __init__(self) -> None:
        self.now = T0

    def __call__(self) -> datetime:
        return self.now


@contextmanager
def app_with_logins(data_dir: Path, *, account: bool = True) -> Iterator[tuple[FastAPI, Database, Clock]]:
    with started(data_dir) as database:
        if account:
            add_account(database)
        clock = Clock()
        yield create_app(settings_for(data_dir), database, clock), database, clock


def cookie(answer: httpx2.Response) -> dict[str, str]:
    """What a browser sends back after this answer, and nothing else of it."""
    assert answer.status_code == 200, answer.text
    return {"Cookie": answer.headers["set-cookie"].split(";")[0]}


def remembered(monkeypatch: pytest.MonkeyPatch, during: Callable[[], object] = lambda: None) -> list[int]:
    """Count the hashes that are worked out, by their cost; `during` runs inside each one. One that was worked out
    before is taken from memory."""
    real, costs = cache(hashlib.scrypt), list[int]()

    def scrypt(password: bytes, **how: int) -> bytes:
        costs.append(how["n"])
        during()
        return real(password, **how)

    monkeypatch.setattr(hashlib, "scrypt", scrypt)
    return costs
