"""The account's routes (S-19 AC-5, AC-8, AC-9, AC-10; CLAUDE_V3 §4.9, §4.10), asked as the program's own page would:
what each one does and how it refuses, the throttle, one hash at a time, and that neither a log line nor an error answer
holds a password, a token or a name.

The time is passed in, and who waits here waits for another side's word (the guard in database_world.py)."""

import asyncio
import json
import re
import statistics
import threading
from collections import Counter
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from pathlib import Path
from time import perf_counter
from typing import Any

import httpx2
import pytest
from app_world import ask, client, lines, log_of, settings_for, told_in
from database_world import LIMIT_S
from fastapi import FastAPI
from login_world import (
    HOUR,
    MINUTE,
    NAME,
    PASSWORD,
    SECOND,
    SHOWN,
    T0,
    add_account,
    app_with_logins,
    cookie,
    remembered,
    rows,
)

from libtool.api import auth
from libtool.api.app import create_app
from libtool.auth.sessions import Sessions
from libtool.db.database import Database

NEW, WRONG = "سرّ آخر synthetic 2", "خطأ synthetic 3"
RIGHT = {"username": NAME, "password": PASSWORD}
SETUP = RIGHT | {"display_name": SHOWN}
ME = {"username": NAME, "display_name": SHOWN, "role": "admin"}
LOGGED_IN = {"state": "logged_in", "account": ME}
AT_TODAYS_COST = 2**17


def _error(answer: httpx2.Response) -> tuple[int, str, str | None]:
    error = answer.json()["error"]
    return answer.status_code, error["code"], error["detail"]


def _log_in(app: FastAPI, password: str = PASSWORD, name: str = NAME) -> httpx2.Response:
    return ask(app, "POST", "/api/auth/login", json={"username": name, "password": password})


def _change(app: FastAPI, login: dict[str, str], current: str, new: str = NEW) -> httpx2.Response:
    changed = {"current_password": current, "new_password": new}
    return ask(app, "POST", "/api/me/password", json=changed, headers=login)


INVALID = (401, "AUTH_INVALID_CREDENTIALS", "the name or the password is wrong")
WRONG_CURRENT = (401, "AUTH_INVALID_CREDENTIALS", "the current password is wrong")
HELD = (429, "AUTH_RATE_LIMITED", "too many wrong tries; Retry-After gives the seconds to wait")
NO_LOGIN = (401, "AUTH_REQUIRED", "this needs a login, and there is none or it has ended")


# --- AC-5: the routes -----------------------------------------------------------------------------------------------


def test_from_the_first_setup_to_the_logout(tmp_path: Path) -> None:
    with app_with_logins(tmp_path, account=False) as (app, database, clock):
        assert ask(app, "GET", "/api/auth/state").json() == {"state": "setup", "account": None}
        made = ask(app, "POST", "/api/auth/setup", json=SETUP)
        assert (made.status_code, made.json()) == (200, LOGGED_IN)
        # The token and nothing else, for seven days, out of reach of scripts and of other sites.
        assert re.fullmatch(
            r"library_tool_login=[\w-]{43}; HttpOnly; Max-Age=604800; Path=/; SameSite=strict",
            made.headers["set-cookie"],
        )
        first = cookie(made)
        for _ in range(2):
            assert ask(app, "GET", "/api/auth/state", headers=first).json() == LOGGED_IN
        assert ask(app, "GET", "/api/auth/state").json() == {"state": "login", "account": None}  # another browser
        renamed = ask(app, "PATCH", "/api/me", json={"display_name": " اسم جديد "}, headers=first)
        assert (renamed.status_code, renamed.json()) == (200, ME | {"display_name": "اسم جديد"})
        second = cookie(_log_in(app))
        assert second != first
        ended = ask(app, "POST", "/api/auth/logout", headers=first)
        assert (ended.status_code, ended.json()) == (200, {"state": "login", "account": None})
        gone = r'library_tool_login=""; expires=[^;]+; HttpOnly; Max-Age=0; Path=/; SameSite=strict'
        assert re.fullmatch(gone, ended.headers["set-cookie"])
        assert _error(ask(app, "PATCH", "/api/me", json={"display_name": "x"}, headers=first)) == NO_LOGIN
        assert ask(app, "GET", "/api/auth/state", headers=second).json()["state"] == "logged_in"
        clock.now += 8 * HOUR
        assert ask(app, "GET", "/api/auth/state", headers=second).json()["state"] == "login"
        assert rows(database, "SELECT count(*) FROM users") == [(1,)]


def test_a_new_password_ends_every_login_and_gives_a_new_one(tmp_path: Path) -> None:
    with app_with_logins(tmp_path) as (app, *_):
        here, elsewhere = cookie(_log_in(app)), cookie(_log_in(app))
        assert _error(_change(app, here, WRONG)) == WRONG_CURRENT
        changed = _change(app, here, PASSWORD)
        assert changed.json() == LOGGED_IN
        states = [ask(app, "GET", "/api/auth/state", headers=login).json()["state"] for login in (here, elsewhere)]
        assert states == ["login", "login"]
        assert ask(app, "GET", "/api/auth/state", headers=cookie(changed)).json() == LOGGED_IN
        assert _error(_log_in(app)) == INVALID
        assert _log_in(app, NEW).status_code == 200


NOT_ALLOWED: dict[str, tuple[str, str, dict[str, Any], str]] = {
    "a password of 7": ("POST", "/api/auth/setup", SETUP | {"password": "1234567"}, "body.password: not_allowed"),
    "a name of 2": ("POST", "/api/auth/setup", SETUP | {"username": "ab"}, "body.username: not_allowed"),
    "a name to show that is blank": (
        "POST",
        "/api/auth/setup",
        SETUP | {"display_name": " "},
        "body.display_name: not_allowed",
    ),
    "no name": ("POST", "/api/auth/setup", RIGHT, "body.display_name: missing"),
    "a role of one's own choice": ("POST", "/api/auth/setup", SETUP | {"role": "admin"}, "body.?: extra_forbidden"),
    "half a character in a password": (
        "POST",
        "/api/auth/setup",
        SETUP | {"password": "\ud800" * 8},
        "body.password: not_allowed",
    ),
    "a login without a password": ("POST", "/api/auth/login", {"username": NAME}, "body.password: missing"),
    "a password that is a number": (
        "POST",
        "/api/auth/login",
        RIGHT | {"password": 12345678},
        "body.password: string_type",
    ),
    "a new name that is blank": ("PATCH", "/api/me", {"display_name": ""}, "body.display_name: not_allowed"),
    "a new password of 7": (
        "POST",
        "/api/me/password",
        {"current_password": PASSWORD, "new_password": "1234567"},
        "body.new_password: not_allowed",
    ),
}


@pytest.mark.parametrize("what", NOT_ALLOWED)
def test_what_breaks_a_rule_is_told_by_its_field_and_changes_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, what: str
) -> None:
    method, address, body, detail = NOT_ALLOWED[what]
    with app_with_logins(tmp_path, account=address != "/api/auth/setup") as (app, database, _):
        login = {} if "/auth/" in address else cookie(_log_in(app))
        before = rows(database, "SELECT * FROM users")
        hashes = remembered(monkeypatch)
        as_json = {"content": json.dumps(body), "headers": login | {"Content-Type": "application/json"}}
        assert _error(ask(app, method, address, **as_json)) == (422, "REQUEST_INVALID", detail)
        assert (rows(database, "SELECT * FROM users"), hashes) == (before, [])


def test_the_setup_is_refused_once_there_is_an_account_or_when_others_could_reach_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    hashes = remembered(monkeypatch)
    with app_with_logins(tmp_path, account=False) as (_, database, clock):
        settings = settings_for(tmp_path)
        everywhere = settings.server.model_copy(update={"host": "0.0.0.0"})  # noqa: S104 - it opens no port
        app = create_app(settings.model_copy(update={"server": everywhere}), database, clock)
        answer = ask(app, "POST", "/api/auth/setup", json=SETUP, headers={"Host": everywhere.address})
        only_here = "the account is made while the program serves this machine alone"
        assert _error(answer) == (403, "FORBIDDEN", only_here)
        assert (rows(database, "SELECT * FROM users"), hashes) == ([], [])
        add_account(database)
        answer = ask(create_app(settings, database, clock), "POST", "/api/auth/setup", json=SETUP)
        assert _error(answer) == (403, "FORBIDDEN", "there is an account already")
        assert rows(database, "SELECT count(*) FROM users") == [(1,)]


def test_of_twenty_setups_at_once_one_makes_the_account(tmp_path: Path) -> None:
    async def at_once(app: FastAPI) -> list[httpx2.Response]:
        async with client(app) as http:
            sent = [SETUP | {"username": f"{NAME}{number}"} for number in range(20)]
            return await asyncio.gather(*(http.post("/api/auth/setup", json=body) for body in sent))

    with app_with_logins(tmp_path, account=False) as (app, database, _):
        answers = asyncio.run(at_once(app))
        assert Counter(answer.status_code for answer in answers) == {200: 1, 403: 19}
        [made] = [answer for answer in answers if answer.status_code == 200]
        assert rows(database, "SELECT username, role FROM users") == [(made.json()["account"]["username"], "admin")]
        assert rows(database, "SELECT count(*) FROM sessions") == [(1,)]


# --- AC-8: the throttle ---------------------------------------------------------------------------------------------


def _waits(answer: httpx2.Response) -> int:
    assert _error(answer) == HELD
    return int(answer.headers["retry-after"])


def test_after_five_wrong_tries_the_name_waits_and_whoever_is_logged_in_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    hashes = remembered(monkeypatch)
    with app_with_logins(tmp_path) as (app, database, clock):
        add_account(database, "another.user")
        login = cookie(_log_in(app))
        for minute in range(5):
            clock.now = T0 + minute * MINUTE
            assert _error(_log_in(app, WRONG)) == INVALID
        checked = len(hashes)
        assert [_waits(_log_in(app, password)) for password in (WRONG, PASSWORD)] == [660, 660]
        assert _waits(_log_in(app, name=f" {NAME} ")) == 660  # the same name, as the login reads it
        assert len(hashes) == checked  # neither was checked
        assert _log_in(app, name="another.user").status_code == 200
        # The login that exists goes on, changes its name and its password, and is still the only one that can.
        assert ask(app, "GET", "/api/auth/state", headers=login).json() == LOGGED_IN
        assert ask(app, "PATCH", "/api/me", json={"display_name": SHOWN}, headers=login).status_code == 200
        login = cookie(_change(app, login, PASSWORD))
        assert _waits(_log_in(app, NEW)) == 660
        clock.now = T0 + 15 * MINUTE - SECOND
        assert _waits(_log_in(app, NEW)) == 1
        clock.now = T0 + 15 * MINUTE
        assert _log_in(app, NEW).status_code == 200
        # A restart clears it: it lives in memory.
        for _ in range(6):
            held = _log_in(app, WRONG)
        assert _waits(held) == 60
        assert _log_in(create_app(settings_for(tmp_path), database, clock), NEW).status_code == 200


def test_a_name_that_nobody_has_is_told_the_same_after_the_same_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    hashes = remembered(monkeypatch)
    with app_with_logins(tmp_path) as (app, *_):
        for name in (NAME, "nobody.here", "لا أحد"):
            hashes.clear()
            told = [_log_in(app, WRONG, name) for _ in range(6)]
            assert [_error(answer) for answer in told] == [INVALID] * 5 + [HELD]
            assert _waits(told[5]) == 900
            assert hashes == [AT_TODAYS_COST] * 5


def test_wrong_current_passwords_hold_their_own_form_alone(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    remembered(monkeypatch)
    with app_with_logins(tmp_path) as (app, _, clock):
        login = cookie(_log_in(app))
        for _ in range(5):
            assert _error(_change(app, login, WRONG)) == WRONG_CURRENT
        assert _waits(_change(app, login, PASSWORD)) == 900
        elsewhere = cookie(_log_in(app))  # the login is not held, and the form is, by account, from there too
        assert _waits(_change(app, elsewhere, PASSWORD)) == 900
        assert ask(app, "GET", "/api/auth/state", headers=login).json() == LOGGED_IN
        clock.now += 15 * MINUTE
        assert _change(app, login, PASSWORD).status_code == 200


def test_of_twenty_wrong_tries_at_once_five_are_checked_and_twenty_right_ones_all_pass(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def at_once(app: FastAPI, password: str) -> Counter[int]:
        async with client(app) as http:
            body = {"username": NAME, "password": password}
            answers = await asyncio.gather(*(http.post("/api/auth/login", json=body) for _ in range(20)))
            return Counter(answer.status_code for answer in answers)

    hashes = remembered(monkeypatch)
    with app_with_logins(tmp_path) as (app, *_):
        assert asyncio.run(at_once(app, PASSWORD)) == {200: 20}
        hashes.clear()
        assert asyncio.run(at_once(app, WRONG)) == {401: 5, 429: 15}
        assert hashes == [AT_TODAYS_COST] * 5


# --- AC-9: one hash at a time ---------------------------------------------------------------------------------------


class Held:
    """The hash, held open from its first beginning until the test lets go, and how many run beside each other."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.begun, self.go_on = threading.Event(), threading.Event()
        self.arrived, self.most = 0, 0
        self._inside = 0
        self._count = threading.Lock()
        self.hashes = remembered(monkeypatch, self._during)
        monkeypatch.setattr(auth, "ThreadPoolExecutor", self._executor())

    def _during(self) -> None:
        with self._count:
            self._inside += 1
            self.most = max(self.most, self._inside)
        self.begun.set()
        assert self.go_on.wait(LIMIT_S)
        with self._count:
            self._inside -= 1

    def _executor(self) -> type[ThreadPoolExecutor]:
        held = self

        class Counting(ThreadPoolExecutor):
            def submit(self, *work: Any, **more: Any) -> Future[Any]:
                held.arrived += 1  # on the event loop: the request now waits for its turn
                return super().submit(*work, **more)

        return Counting


async def _until(true: Callable[[], bool]) -> None:
    """Let the other tasks run until they have said so."""
    async with asyncio.timeout(LIMIT_S):
        while not true():
            await asyncio.sleep(0)


def test_of_twenty_logins_no_two_hash_together_and_the_rest_of_the_app_goes_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def run(app: FastAPI, login: dict[str, str]) -> list[float]:
        async with client(app) as http:
            asked = [asyncio.create_task(http.post("/api/auth/login", json=RIGHT)) for _ in range(20)]
            try:
                await _until(lambda: held.arrived == 20 and held.begun.is_set())
                taken = []
                for _ in range(20):
                    began = perf_counter()
                    assert (await http.get("/api/health")).json() == {"status": "ok"}
                    taken.append(perf_counter() - began)
                state = await http.get("/api/auth/state", headers=login)  # it reads the database
                assert state.json() == LOGGED_IN
                renamed = await http.patch("/api/me", json={"display_name": SHOWN}, headers=login)  # and writes it
                assert renamed.status_code == 200
                assert (len(held.hashes), any(task.done() for task in asked)) == (1, False)
            finally:
                held.go_on.set()
            assert {answer.status_code for answer in await asyncio.gather(*asked)} == {200}
        return taken

    with app_with_logins(tmp_path) as (first, database, clock):
        login = cookie(_log_in(first))
        held = Held(monkeypatch)
        taken = asyncio.run(run(create_app(settings_for(tmp_path), database, clock), login))
    assert (held.most, held.hashes) == (1, [AT_TODAYS_COST] * 20)
    print(f"/api/health: the middle one of 20 {statistics.median(taken):.4f} s, the slowest {max(taken):.4f} s")
    assert statistics.median(taken) < 0.2


def test_whoever_gives_up_waiting_does_not_let_the_next_hash_begin(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The setup, the login and the form for a new password stand in one queue; the first asker goes away, and the hash
    that was begun for them still has to end first."""

    async def run(app: FastAPI, login: dict[str, str]) -> list[int]:
        async with client(app) as http:
            gone = asyncio.create_task(http.post("/api/auth/login", json=RIGHT))
            try:
                await _until(held.begun.is_set)
                changed = {"current_password": PASSWORD, "new_password": NEW}
                others = [asyncio.create_task(http.post("/api/me/password", json=changed, headers=login))]
                await _until(lambda: held.arrived == 2)
                others.append(asyncio.create_task(http.post("/api/auth/login", json=RIGHT | {"password": NEW})))
                await _until(lambda: held.arrived == 3)
                gone.cancel()
                with pytest.raises(asyncio.CancelledError):
                    await gone
                for _ in range(20):  # each needs a thread and the database, all that a hash begun too soon would need
                    assert (await http.get("/api/auth/state", headers=login)).json() == LOGGED_IN
                assert len(held.hashes) == 1
            finally:
                held.go_on.set()
            return [answer.status_code for answer in await asyncio.gather(*others)]

    with app_with_logins(tmp_path) as (first, database, clock):
        login = cookie(_log_in(first))
        held = Held(monkeypatch)
        assert asyncio.run(run(create_app(settings_for(tmp_path), database, clock), login)) == [200, 200]
    assert (held.most, len(held.hashes)) == (1, 4)


# --- AC-10: nothing says a password, a token or a name --------------------------------------------------------------


def test_no_log_line_and_no_error_answer_holds_a_password_a_token_or_a_name(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Each planted text is put wherever a request can hold one, right and wrong, and every line and every error answer
    is searched for all of them; so are the answers' headers."""
    remembered(monkeypatch)
    with log_of(settings_for(tmp_path)) as console, app_with_logins(tmp_path, account=False) as (app, database, clock):
        answers = [ask(app, "POST", "/api/auth/setup", json=SETUP), _log_in(app), _log_in(app)]
        first, ended, current = (cookie(answer) for answer in answers)
        answers.append(ask(app, "POST", "/api/auth/logout", headers=ended))
        tokens = [login["Cookie"].partition("=")[2] for login in (first, ended, current)]
        planted = [PASSWORD, WRONG, NEW, NAME, SHOWN, *tokens, "scrypt$"]

        def post(address: str, **more: Any) -> None:
            answers.append(ask(app, "POST", address, **more))

        for text in planted:
            name = text.encode("ascii", "ignore").decode().replace(" ", "")  # what a header can hold
            for login in ({}, current):
                answers.append(ask(app, "GET", f"/api/{text}", params={text: text}, headers=login))
                answers.append(ask(app, "GET", f"/none/{text}", headers=login))
                answers.append(ask(app, "PATCH", "/api/me", json={"display_name": {text: text}}, headers=login))
                answers.append(ask(app, "DELETE", "/api/me", params={text: text}, headers=login))
                post("/api/me/password", json={"current_password": text, text: text}, headers=login)
                post("/api/auth/logout", content=text.encode(), headers={"Origin": f"http://{name}"} | login)
            for address in ("/api/auth/login", "/api/auth/setup"):
                post(address, content=text.encode(), headers={"Content-Type": "application/json"})
                post(address, json=[text, {text: text}])
                post(address, json=text, params={text: text})
                post(address, json=SETUP | {text: text, "username": [text]})
                post(address, json=SETUP, headers={"Host": f"{name}.invalid"})
                post(address, json=SETUP, headers={"Sec-Fetch-Site": name})
                post(address, json=SETUP | {"username": text, "password": text})
            for wrong in (f"library_tool_login={name}", f"{name}={name}", name):
                answers.append(ask(app, "PATCH", "/api/me", json={"display_name": text}, headers={"Cookie": wrong}))
            answers.append(_log_in(app, text, text))
        answers += [_log_in(app, WRONG) for _ in range(6)]
        answers += [_change(app, current, WRONG) for _ in range(6)]
        clock.now += 15 * MINUTE
        answers.append(ask(app, "PATCH", "/api/me", json={"display_name": SHOWN}, headers=current))
        answers.append(_change(app, current, PASSWORD))
        planted.append(cookie(answers[-1])["Cookie"].partition("=")[2])
        answers += _failures(app, database, monkeypatch, cookie(answers[-1]), " ".join(planted))
        said = console.getvalue()
    refused = [answer for answer in answers if answer.status_code >= 400]
    codes = Counter(answer.json()["error"]["code"] for answer in refused)
    assert set(codes) == {
        "AUTH_INVALID_CREDENTIALS",
        "AUTH_RATE_LIMITED",
        "AUTH_REQUIRED",
        "CSRF_REJECTED",
        "DB_ERROR",
        "FORBIDDEN",
        "HOST_REJECTED",
        "INTERNAL",
        "METHOD_NOT_ALLOWED",
        "NOT_FOUND",
        "REQUEST_INVALID",
    }
    in_answers = [told_in(f"{answer.headers} {answer.text}", planted) for answer in refused]
    in_lines = [told_in(line, planted) for line in said.splitlines()]
    hits = sum(map(len, in_answers)), sum(map(len, in_lines))
    print(f"{len(planted)} planted texts, {len(answers)} requests; by code {dict(sorted(codes.items()))}")
    print(f"{len(refused)} error answers, {hits[0]} hits; {len(in_lines)} log lines, {hits[1]} hits")
    assert not any(in_answers)
    assert not any(in_lines)
    # The search finds what is there: every text in a line of its own, written by the same log.
    with log_of(settings_for(tmp_path)) as console:
        for text in planted:
            auth.logger.info(text)
        assert all(
            text in told_in(line, planted) for text, line in zip(planted, console.getvalue().splitlines(), strict=True)
        )
    accounts = {line["fields"]["account"] for line in lines(said) if "account" in line["fields"]}
    assert accounts == {1}  # its number


def _failures(
    app: FastAPI, database: Database, monkeypatch: pytest.MonkeyPatch, login: dict[str, str], everything: str
) -> list[httpx2.Response]:
    """A fault of the program that holds every text in its message, and a database that refuses the row."""

    def fails(*_: object) -> str:
        raise RuntimeError(everything)

    with monkeypatch.context() as patch:
        patch.setattr(Sessions, "log_in", fails)
        answers = [_log_in(app)]
        patch.setattr(Sessions, "account", fails)
        answers.append(ask(app, "PATCH", "/api/me", json={"display_name": everything}, headers=login))
    with database.writing() as connection:
        connection.execute("DROP TABLE sessions")
    return [*answers, _log_in(app, NEW), ask(app, "GET", "/api/auth/state", headers=login), ask(app, "GET", "/api/me")]
