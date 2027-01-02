"""What the tests of the jobs share (S-21): the app's own jobs on one event loop, a reading that says what the test
tells it to, and the rows that a job leaves. Everything read here is synthetic (R-10).

The guard for tests that wait (database_world.py): each waits for a word, here of a try to store something, never for a
time; the limit only ends a test that would hang."""

import asyncio
import threading
from collections.abc import Callable, Coroutine, Sequence
from functools import cached_property
from pathlib import Path
from secrets import token_hex
from typing import Any

import httpx2
import pytest
from app_world import client, lines, log_of, settings_for
from database_world import LIMIT_S, PATIENT
from items_world import items_on, login_of
from login_world import Clock

from libtool.api.app import create_app
from libtool.db.connection import Connection
from libtool.db.database import Database
from libtool.items.items import Items
from libtool.jobs import rows
from libtool.jobs.jobs import Jobs
from libtool.jobs.rows import Begun, End, Job, Row, Start
from libtool.jobs.states import Part, PartResult
from libtool.readings.claude import Claude
from libtool.server_settings import DatabaseSettings, JobSettings
from libtool.settings import Settings

METADATA, FIRST, SECOND = Part("metadata"), Part("abstract", 1), Part("abstract", 2)
PARTS = (METADATA, FIRST, SECOND)
# What JSON escapes, what the log would show as it is, and half of a pair, which no UTF-8 text can hold.
READ = {"title": 'عنوان تجريبي "1"\n\u2028', "supervisors": ["أ", "ب"], "year": None, "odd": "\ud83d x"}
OPEN = (None, None)  # a part that is not final: its outcome and its code
STORED, REFUSED, TRYING = "stored", "refused", "trying"
WAITS = "a job waits for the database"


def ok(part: Part) -> PartResult:
    return PartResult(part, "ok", result=READ)


def a_click(item: int, parts: Sequence[Part] = PARTS) -> Start:
    """A start with a key that no other has, of parts without photos."""
    return Start(item, 1, token_hex(16), dict.fromkeys(parts, ()))


def nothing_more(_: Connection) -> None:
    """What belongs to the item is not asked where only its job matters."""


class Reading:
    """The work of a job: it tells the parts that the test tells it, raises what the test gives it, ends with None."""

    def __init__(self) -> None:
        self.began, self.stopped = 0, asyncio.Event()  # how often it began; it was stopped from outside
        self._words = asyncio.Queue[PartResult | BaseException | None]()

    async def __call__(self, job_id: int, final: Callable[[PartResult], None]) -> None:
        self.began += 1
        try:
            while (word := await self._words.get()) is not None:
                if isinstance(word, BaseException):
                    raise word
                final(word)
        except asyncio.CancelledError:
            self.stopped.set()
            raise

    def says(self, *words: PartResult | BaseException | None) -> None:
        for word in words:
            self._words.put_nowait(word)


class World:
    def __init__(
        self,
        database: Database,
        items: Items,
        item: int,
        data_dir: Path,
        busy: DatabaseSettings,
        claude: Callable[[Settings], Claude] = Claude,
    ) -> None:
        self.database, self.items, self.item, self.data_dir = database, items, item, data_dir
        self.clock, self.words, self.ends = Clock(), list[str](), 0
        self._loop, self._news = asyncio.get_running_loop(), asyncio.Event()
        again = JobSettings(at_once=2, store_again_s=0.001)
        self.settings = settings_for(data_dir, database=busy, jobs=again)
        self.app = create_app(self.settings, database, self.clock, claude(self.settings))
        self.jobs: Jobs = self.app.state.jobs

    def store(self, database: Database, job_id: int, finals: Sequence[Row], end: End | None) -> None:
        """In the place of `rows.store`: it stores, and says how that went."""
        self._loop.call_soon_threadsafe(self._say, TRYING)
        try:
            _store(database, job_id, finals, end)
        except BaseException:
            self._loop.call_soon_threadsafe(self._say, REFUSED)
            raise
        self.ends += end is not None
        self._loop.call_soon_threadsafe(self._say, STORED)

    def _say(self, word: str) -> None:
        self.words.append(word)
        self._news.set()

    async def hears(self, word: str, times: int = 1) -> None:
        while self.words.count(word) < times:
            self._news.clear()
            await self._news.wait()

    async def turns(self) -> None:
        """Enough turns of the loop for whatever is due now, no time."""
        for _ in range(10):
            await asyncio.sleep(0)

    async def start(self, work: Reading, item: int | None = None, parts: Sequence[Part] = PARTS) -> int:
        """By a click of its own."""
        return (await self.jobs.start(a_click(item or self.item, parts), work, nothing_more)).job_id

    async def ended(self, job_id: int) -> Job:
        """The job once its end is stored and the program is done with it."""
        while job_id in self.jobs._running:
            await asyncio.sleep(0)
        return rows.job(self.database, job_id)

    @cached_property
    def login(self) -> dict[str, str]:
        return login_of(self.database, 1, self.clock.now)

    async def ask(self, method: str, path: str, **more: str) -> httpx2.Response:
        """As the program's own page, logged in, on the loop where the jobs run; `more`: other headers."""
        async with client(self.app) as http:
            return await http.request(method, path, headers=self.login | more)

    def job(self, job_id: int) -> tuple[str, str | None, list[tuple[str | None, str | None]]]:
        """Its state and code, and those of its parts, as the database has them now."""
        return seen(rows.job(self.database, job_id))


_store = rows.store


def seen(job: Job) -> tuple[str, str | None, list[tuple[str | None, str | None]]]:
    return job.state, job.code, [(part.outcome, part.code) for part in job.parts]


def held_begin(monkeypatch: pytest.MonkeyPatch) -> tuple[threading.Event, threading.Event]:
    """A new job's row is in the database, and the program does not know it yet: until the test says so."""
    real, there, go_on = rows.begin, threading.Event(), threading.Event()

    def begin(*arguments: object) -> Begun:
        try:
            return real(*arguments)  # type: ignore[arg-type]
        finally:
            there.set()
            go_on.wait(LIMIT_S)

    monkeypatch.setattr(rows, "begin", begin)
    return there, go_on


Scene = Callable[[World], Coroutine[None, None, None]]


def play(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch, scene: Scene, busy: DatabaseSettings = PATIENT
) -> list[dict[str, Any]]:
    """One scene on an event loop of its own; the lines that the jobs logged meanwhile."""
    said = play_in(World, data_dir, monkeypatch, scene, busy)
    return [line for line in lines(said) if line["logger"].startswith("libtool.jobs")]


def play_in[W: World](
    make: Callable[[Database, Items, int, Path, DatabaseSettings], W],
    data_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
    scene: Callable[[W], Coroutine[None, None, None]],
    busy: DatabaseSettings = PATIENT,
) -> str:
    """The same in a world of the test's own; everything that the program logged meanwhile."""

    async def on_its_loop(database: Database, items: Items, item: int) -> None:
        world = make(database, items, item, data_dir, busy)
        monkeypatch.setattr(rows, "store", world.store)

        async def to_its_end() -> None:
            try:
                await scene(world)
            finally:
                await world.jobs.close()  # inside the limit too: it could be what hangs
                await world.app.state.readings.close()

        loop, running = asyncio.get_running_loop(), asyncio.ensure_future(to_its_end())
        limit = threading.Timer(LIMIT_S, lambda: loop.call_soon_threadsafe(running.cancel))
        limit.start()
        try:
            await running
        finally:
            limit.cancel()

    with log_of(settings_for(data_dir)) as console, items_on(data_dir, busy) as (database, items, item):
        asyncio.run(on_its_loop(database, items, item))
    return console.getvalue()
