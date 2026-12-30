"""The two status pages and what the app does on its own (S-18 AC-9, AC-10, AC-11; CLAUDE_V3 §4.8, §4.9): readiness with
each of its checks made to fail, /api/health while a backup and a write are open, and the next day's backup.

Who waits here waits for another side's word, never for a time (the guard in database_world.py)."""

import asyncio
import sqlite3
import statistics
import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from pathlib import Path
from time import perf_counter
from typing import Any

import httpx2
import pytest
from app_world import app_on, ask, client, lines, log_of, settings_for
from database_world import DAY, LIMIT_S, add_records, database_file, names_folder, started, v2_file

from libtool.api.app import create_app
from libtool.api.health import readiness
from libtool.db import backup
from libtool.db.backup import backups_in
from libtool.db.database import Database
from libtool.items.items import Items

GOOD = {"ok": True, "problem": None}
THREADS = 40  # as many requests as anyio lets run in worker threads at once


def _ready(data_dir: Path, database: Database, /, **changes: object) -> tuple[int, dict[str, Any]]:
    answer = ask(create_app(settings_for(data_dir, **changes), database), "GET", "/api/health/ready")
    assert not names_folder(answer.text, data_dir)
    return answer.status_code, answer.json()


def test_a_program_that_lacks_nothing_is_ready(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    with started(tmp_path) as database:
        database.back_up_daily(datetime.now(UTC))
        good = dict.fromkeys(("database", "migrations", "settings", "provider_key"), GOOD)
        assert _ready(tmp_path, database) == (200, {"status": "ready", **good, "backup": GOOD | {"age_hours": 0.0}})


def _damage(data_dir: Path, _: Database) -> None:
    with database_file(data_dir).open("r+b") as file:  # as a disk that goes bad under the running program
        file.write(b"not a database " * 10)


def _another_version(_: Path, database: Database) -> None:
    with database.writing() as connection:
        connection.execute("PRAGMA user_version = 1")


def _no_backup(data_dir: Path, database: Database) -> None:
    (data_dir / "backups").touch()  # a file where the folder belongs
    add_records(database, "one")
    database.back_up_daily(DAY)


UNREAD, UNKNOWN = "it cannot be read: SQLITE_NOTADB", "unknown while the database cannot be read"
# What breaks it: something done to the running database, or a setting that points to what is not there (any more).
FAILING: dict[str, tuple[Any, dict[str, str | None], int, dict[str, str]]] = {
    "the database": (_damage, {}, 503, {"database": UNREAD, "migrations": UNKNOWN}),
    "the migrations": (_another_version, {}, 503, {"migrations": "the database has another version than this program"}),
    "the data folder": (
        None,
        {"data_dir": "gone"},
        503,
        {"settings": "DATA_DIR: must be an existing folder; create it first"},
    ),
    "a file of the settings": (
        None,
        {"provider_ca_file": "gone.pem"},
        503,
        {"settings": "no longer valid: provider_ca_file"},
    ),
    "the key": (
        None,
        {"provider_api_key": None},
        200,
        {"provider_key": "PROVIDER_API_KEY is not set, and reading photos needs it"},
    ),
    "the backup": (_no_backup, {}, 200, {"backup": "the daily backup failed (FileExistsError)"}),
}


@pytest.mark.parametrize("what", FAILING)
def test_each_check_that_fails_is_named_and_the_others_stay_good(tmp_path: Path, what: str) -> None:
    breaks, changes, status, problems = FAILING[what]
    with started(tmp_path) as database:
        if breaks is not None:
            breaks(tmp_path, database)
        gone = {name: value and str(tmp_path / value) for name, value in changes.items()}
        answered, ready = _ready(tmp_path, database, **gone)
    assert (answered, ready.pop("status")) == (status, "not_ready" if status == 503 else "attention")
    assert ready.pop("backup") == {
        "ok": "backup" not in problems,
        "problem": problems.pop("backup", None),
        "age_hours": None,
    }
    assert ready == {name: {"ok": name not in problems, "problem": problems.get(name)} for name in ready}


def test_a_second_copy_that_fails_and_the_age_of_the_newest_backup_are_shown(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    with started(tmp_path, backup_dir=tmp_path / "not connected") as database:
        now = datetime.now(UTC)
        database.back_up_daily(now)
        settings = settings_for(tmp_path)
        shown = [readiness(settings, database, now + timedelta(hours=hours)).backup for hours in (0, 30.04, -5)]
    assert [found.age_hours for found in shown] == [0.0, 30.0, 0.0]  # a clock that was set back makes no age below 0
    assert {found.problem for found in shown} == {"the second copy of a backup failed (FileNotFoundError)"}


def test_health_answers_during_a_backup_and_a_long_write(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Both are open before the first question and stay open until the twentieth answer has come (R-32)."""
    v2_file(database_file(tmp_path))
    under_way = {"backup": threading.Event(), "write": threading.Event()}
    answered = threading.Event()
    real = backup._contents

    def contents(connection: sqlite3.Connection) -> tuple[object, ...]:
        under_way["backup"].set()
        assert answered.wait(LIMIT_S)
        return real(connection)

    def write(database: Database) -> None:
        with database.writing() as connection:
            connection.execute("UPDATE records SET final_json = '{}' WHERE id = 1")
            under_way["write"].set()
            assert answered.wait(LIMIT_S)

    async def times(database: Database) -> list[float]:
        settings = settings_for(tmp_path)
        at_once = settings.server.model_copy(update={"backup_check_minutes": 0})
        app = create_app(settings.model_copy(update={"server": at_once}), database)
        async with app.router.lifespan_context(app), client(app) as http:
            try:
                assert all([await asyncio.to_thread(event.wait, LIMIT_S) for event in under_way.values()])
                taken = []
                for _ in range(20):
                    began = perf_counter()
                    assert (await http.get("/api/health")).json() == {"status": "ok"}
                    taken.append(perf_counter() - began)
                assert backups_in(tmp_path / "backups", "daily") == []
                assert writing.running()
            finally:
                answered.set()
        return taken

    with started(tmp_path) as database, ThreadPoolExecutor(1) as pool:
        monkeypatch.setattr(backup, "_contents", contents)
        writing = pool.submit(write, database)
        taken = asyncio.run(times(database))
        writing.result(LIMIT_S)
        assert len(backups_in(tmp_path / "backups", "daily")) == 1  # the app's end waited for it
    print(f"/api/health: the middle one of 20 {statistics.median(taken):.4f} s, the slowest {max(taken):.4f} s")
    assert statistics.median(taken) < 0.2


def test_health_answers_while_every_worker_thread_hangs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """As when a disk does not answer: more readiness questions than the app has threads, none answered yet."""
    inside = threading.Semaphore(0)
    answered = threading.Event()

    def is_current(_: Database) -> bool:
        inside.release()
        return answered.wait(LIMIT_S)

    async def run() -> list[httpx2.Response]:
        async with client(app) as http:
            hanging = [asyncio.create_task(http.get("/api/health/ready")) for _ in range(THREADS + 5)]
            try:
                assert all([await asyncio.to_thread(inside.acquire, timeout=LIMIT_S) for _ in range(THREADS)])
                assert (await http.get("/api/health")).json() == {"status": "ok"}
                assert not any(task.done() for task in hanging)
            finally:
                answered.set()
            return await asyncio.gather(*hanging)

    monkeypatch.setattr(Database, "is_current", is_current)
    with app_on(tmp_path) as (app, _):
        assert {answer.status_code for answer in asyncio.run(run())} == {200}


@pytest.mark.parametrize(
    ("what", "owner", "name"), [("backup", Database, "back_up_daily"), ("photos", Items, "delete_due")]
)
def test_the_running_app_looks_for_the_days_backup_and_at_the_photos_every_hour_and_survives_a_fault(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, what: str, owner: type, name: str
) -> None:
    looked: list[datetime] = []
    slept: set[float] = set()
    third = threading.Event()
    at_once = asyncio.sleep

    def look(_: object, now: datetime) -> None:
        looked.append(now)
        if len(looked) == 3:
            third.set()
        raise RuntimeError("synthetic: a record")

    async def sleep(seconds: float) -> None:
        slept.add(seconds)
        await at_once(0)

    async def run() -> None:
        async with app.router.lifespan_context(app):
            assert await asyncio.to_thread(third.wait, LIMIT_S)

    began = datetime.now(UTC)
    with log_of(settings_for(tmp_path)) as console, app_on(tmp_path) as (app, _):
        monkeypatch.setattr(owner, name, look)
        monkeypatch.setattr(asyncio, "sleep", sleep)
        asyncio.run(run())
    assert slept == {3600}
    assert began <= looked[0] <= looked[1] <= looked[2] <= datetime.now(UTC)
    faults = [line["fields"] for line in lines(console.getvalue()) if line["level"] == "ERROR"]
    assert len(faults) >= 3
    seen = {(told["look"], told["code"], told["fault"][0]["error"]) for told in faults}
    assert seen == {(what, "INTERNAL", "RuntimeError")}
    assert "synthetic: a record" not in console.getvalue()
