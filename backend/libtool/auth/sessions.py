"""The logins (S-19; D-20; CLAUDE_V3.md 4.10): who may begin one, whose it is, and when it ends.

The token is made here and goes into the browser's cookie; the database keeps its SHA-256 alone, so that a copy of the
file logs nobody in. Each change of a password or a login is one transaction, and no hash is worked out inside one: it
takes a quarter of a second, and other writes would wait. All of it blocks (R-32); the time comes from the caller, who
also lets only one of `set_up`, `log_in` and `change_password` run at a time: each hash takes 128 MiB."""

import hashlib
import logging
import secrets
from datetime import UTC, datetime, timedelta

from libtool.auth.accounts import COLUMNS, Account, any_account, is_valid_display_name
from libtool.auth.passwords import (
    hash_password,
    is_text,
    is_valid_password,
    is_valid_username,
    needs_new_hash,
    verify_password,
)
from libtool.auth.throttle import Throttle
from libtool.db.connection import Connection
from libtool.db.database import Database
from libtool.db.errors import DatabaseError
from libtool.server_settings import LoginSettings

# How old the stored time of the last use may be: storing it at each request would make every reader wait for the one
# writer. So a login can end up to this much early, never late.
USE_STORED_EVERY = timedelta(minutes=1)
logger = logging.getLogger(__name__)


class Sessions:
    def __init__(self, database: Database, settings: LoginSettings) -> None:
        self._database = database
        self._idle = timedelta(hours=settings.idle_hours)
        self._longest = timedelta(days=settings.longest_days)
        # Apart, so that wrong tries at the login never hold up whoever is logged in, nor the reverse.
        self._logins, self._changes = Throttle(settings), Throttle(settings)

    def set_up(self, username: str, password: str, display_name: str, now: datetime) -> str | None:
        """Make the first account and log it in: the token, or None when there is an account already. It becomes admin
        and gets the records that nobody owns. The caller has checked the three texts."""
        if not (is_valid_username(username) and is_valid_password(password) and is_valid_display_name(display_name)):
            raise ValueError("not a valid name or password")
        if any_account(self._database):
            return None
        row = (username.strip(), hash_password(password), display_name.strip(), _text(now))
        with self._database.writing() as connection:
            # Asked again where nobody can come between: of many at once, one makes the account.
            made = connection.execute(
                "INSERT INTO users (username, password_hash, display_name, role, password_changed_at)"
                " SELECT ?, ?, ?, 'admin', ? WHERE NOT EXISTS (SELECT 1 FROM users)",
                row,
            )
            if made.rowcount != 1 or made.lastrowid is None:
                return None
            connection.execute("UPDATE records SET user_id = ? WHERE user_id IS NULL", (made.lastrowid,))
            return self._begin(connection, made.lastrowid, now)

    def log_in(self, username: str, password: str, now: datetime) -> str | None:
        """The token, or None: whether the name or the password is wrong is not said, and each way costs one hash at
        today's cost, so the time does not tell it either. V2's hash is made anew here; the password stays. After too
        many wrong tries for the name, whether an account has it or not: TooManyTries, and nothing is checked."""
        name = username.strip() if is_valid_username(username) else ""  # no account has any of the others
        return self._logins.counted(name, now, lambda: self._log_in(name, password, now))

    def _log_in(self, name: str, password: str, now: datetime) -> str | None:
        if not password or not is_text(password):
            return None  # no account has it, whatever the name
        while True:
            account_id, stored = self._hash_of("username", name)
            right = verify_password(password, stored)
            new = hash_password(password) if needs_new_hash(stored) else stored
            if not right or account_id is None:
                return None
            with self._database.writing() as connection:
                if _replaced(connection, account_id, stored, new):
                    return self._begin(connection, account_id, now)
            # The hash was changed since it was read: the same question again, to the new one.

    def account(self, token: str, now: datetime) -> Account | None:
        """Whose login the token is, or None when it is nobody's or has ended."""
        digest = _digest(token)
        with self._database.reading() as connection:
            row = connection.execute(
                f"SELECT sessions.created_at, sessions.last_used_at, {COLUMNS} FROM sessions"  # noqa: S608 - fixed names
                " JOIN users ON users.id = sessions.user_id WHERE token_sha256 = ?",
                (digest,),
            ).fetchone()
        if row is None:
            return None
        # Without the sign: a clock that was set back would else keep a login alive until it has caught up.
        age, unused = (abs(now - datetime.fromisoformat(at)) for at in row[:2])
        if age >= self._longest or unused >= self._idle:
            return None
        if unused >= USE_STORED_EVERY:
            self._store_use(digest, now)
        return Account(*row[2:])

    def log_out(self, token: str) -> None:
        with self._database.writing() as connection:
            connection.execute("DELETE FROM sessions WHERE token_sha256 = ?", (_digest(token),))

    def change_password(self, account_id: int, current: str, new: str, now: datetime) -> str | None:
        """End every login of the account and begin one with the new password: its token, or None when `current` is
        wrong; TooManyTries after too many wrong ones. The caller has checked the new one."""
        if not is_valid_password(new):
            raise ValueError("not a valid password")
        return self._changes.counted(account_id, now, lambda: self._change_password(account_id, current, new, now))

    def _change_password(self, account_id: int, current: str, new: str, now: datetime) -> str | None:
        while True:
            _, stored = self._hash_of("id", account_id)
            if not verify_password(current, stored):
                return None
            made = hash_password(new)
            with self._database.writing() as connection:
                if _replaced(connection, account_id, stored, made):
                    _end_the_old(connection, account_id, now)
                    return self._begin(connection, account_id, now)

    def _hash_of(self, column: str, value: str | int) -> tuple[int | None, str]:
        query = f"SELECT id, password_hash FROM users WHERE {column} = ?"  # noqa: S608 - one of two fixed names
        with self._database.reading() as connection:
            return connection.execute(query, (value,)).fetchone() or (None, "")

    def _begin(self, connection: Connection, account_id: int, now: datetime) -> str:
        ended = (_text(now - self._idle), _text(now - self._longest))
        connection.execute("DELETE FROM sessions WHERE last_used_at <= ? OR created_at <= ?", ended)
        token = secrets.token_urlsafe(32)
        row = (_digest(token), account_id, _text(now), _text(now))
        connection.execute(
            "INSERT INTO sessions (token_sha256, user_id, created_at, last_used_at) VALUES (?, ?, ?, ?)", row
        )
        return token

    def _store_use(self, digest: str, now: datetime) -> None:
        try:
            with self._database.writing() as connection:
                connection.execute("UPDATE sessions SET last_used_at = ? WHERE token_sha256 = ?", (_text(now), digest))
        except DatabaseError as error:  # the login is good, so the request goes on; the next one tries again
            logger.warning("the last use of a login was not stored", extra={"code": error.code, "detail": error.detail})


def set_password(database: Database, account_id: int, new: str, now: datetime) -> None:
    """For whoever forgot the old one, which is not asked for (K-107): only the command does this, while the program
    is stopped. It ends every login of the account and begins none. The caller has checked the new one."""
    if not is_valid_password(new):
        raise ValueError("not a valid password")
    made = hash_password(new)
    with database.writing() as connection:
        connection.execute("UPDATE users SET password_hash = ? WHERE id = ?", (made, account_id))
        _end_the_old(connection, account_id, now)


def _end_the_old(connection: Connection, account_id: int, now: datetime) -> None:
    """What a new password ends, whoever set it: every login that the old one had begun."""
    connection.execute("UPDATE users SET password_changed_at = ? WHERE id = ?", (_text(now), account_id))
    connection.execute("DELETE FROM sessions WHERE user_id = ?", (account_id,))


def _replaced(connection: Connection, account_id: int, stored: str, new: str) -> bool:
    """Put the new hash in the place of the one that was checked; False when that one is no longer there."""
    change = "UPDATE users SET password_hash = ? WHERE id = ? AND password_hash = ?"
    return connection.execute(change, (new, account_id, stored)).rowcount == 1


def _digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8", "replace")).hexdigest()


def _text(at: datetime) -> str:
    return at.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
