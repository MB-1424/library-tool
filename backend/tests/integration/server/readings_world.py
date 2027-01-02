"""What the tests of the readings share (S-22): an item with its four photos, the program asked by its own page, and a
Claude made up on this machine, whose answers come when the test says so. Nothing leaves this machine: the key is made
up, and what is read is synthetic (R-10, R-11). Each wait is for a word or a row, never for a time (jobs_world.py)."""

import asyncio
import json
from collections.abc import Awaitable, Callable, Coroutine, Iterable, Mapping, Sequence
from contextlib import closing
from functools import partial
from pathlib import Path
from secrets import token_hex
from typing import Any

import httpx2
import pytest
from app_world import KEY, told_in
from database_world import PATIENT
from fake_api import RoutedAPI, Scripted, Sleeps, ok
from items_world import BLUE, GREEN, PLACES, RED, photo
from jobs_world import World, play_in
from login_world import NAME, SHOWN

from libtool.db.database import Database
from libtool.items.items import Items, Place
from libtool.readings.claude import Claude
from libtool.server_settings import DatabaseSettings

# A call goes by the name of its first photo.
TITLE_PAGE, COVER_ALONE, PAGE_1, PAGE_2 = "Title page", "Cover", "Abstract page 1", "Abstract page 2"
COLOURS = dict(zip(PLACES, (RED, GREEN, BLUE, (200, 200, 30)), strict=True))
MODEL = "claude-opus-5-5"
COST = 7328  # of one attempt at the fake's usage: 812 x $4 + 204 x $20 per million tokens, in micro-dollars

METADATA: dict[str, Any] = {
    "title_main": "عنوان_مقروء\nعلى سطرين",
    "title_separator": " : ",
    "title_subtitle": "دراسة_مقروءة",
    "title_parallel": "Parallelsynthetic title",
    "author": "مؤلف_مقروء الأول",
    "supervisors": ["مشرف_مقروء", "مشرفة_مقروءة"],
    "date_printed": "١٤٤٥هـ - ٢٠٢٤م",
    "college_forms": ["كلية_مقروءة"],
    "department_forms": ["قسم_مقروء"],
}
NOTHING = dict.fromkeys(METADATA) | {"supervisors": [], "college_forms": [], "department_forms": []}
TEXTS = [" ".join(f"{word}{number}" for number in range(40)) for word in ("فقرة", "تتمة")]
PAGES: list[dict[str, Any]] = [
    {"page_status": "transcribed", "header": "رأس_مقروء", "text": TEXTS[0], "keywords": None},
    {"page_status": "transcribed", "header": None, "text": TEXTS[1], "keywords": "مفتاح_مقروء، آخر"},
]
LOOP = " ".join(["جملة_تدور مرة بعد مرة في النص نفسه"] * 4)
# What no log line, no row of the attempt log and no refusal may hold; the login's token comes with each test.
PRIVATE = [
    *(METADATA[name] for name in ("title_main", "title_subtitle", "title_parallel", "author", "date_printed")),
    *(METADATA[name][0] for name in ("supervisors", "college_forms", "department_forms")),
    *(METADATA["supervisors"][1], PAGES[0]["header"], *TEXTS, PAGES[1]["keywords"], LOOP),
    *(KEY, NAME, SHOWN),
]


def answer(payload: Mapping[str, Any], **more: Any) -> httpx2.Response:
    return ok(json.dumps(payload, ensure_ascii=False), model=MODEL, **more)


def good() -> dict[str, list[Scripted]]:
    """An answer for each call of an item with all four photos."""
    return {TITLE_PAGE: [answer(METADATA)], PAGE_1: [answer(PAGES[0])], PAGE_2: [answer(PAGES[1])]}


class Later:
    """An answer that comes when the test lets it; until then the call waits."""

    def __init__(self, what: httpx2.Response) -> None:
        self._what, self.asked, self.comes = what, asyncio.Event(), asyncio.Event()

    async def __call__(self, request: httpx2.Request) -> httpx2.Response:
        self.asked.set()
        await self.comes.wait()
        return self._what


def all_wait() -> dict[str, Later]:
    return {label: Later(one) for label, [one] in good().items() if isinstance(one, httpx2.Response)}


class Desk(World):
    """The librarian's: an item, its photos, and the click that reads it."""

    def __init__(
        self,
        database: Database,
        items: Items,
        item: int,
        data_dir: Path,
        busy: DatabaseSettings,
        script: Mapping[str, Sequence[Scripted]],
    ) -> None:
        self.api = RoutedAPI({label: list(answers) for label, answers in script.items()})
        transport, waits = self.api.transport(), Sleeps()
        super().__init__(
            *(database, items, item, data_dir, busy),
            lambda settings: Claude(settings, transport=transport, environ={}, sleep=waits),
        )

    async def puts(self, places: Iterable[Place] = PLACES, item: int | None = None) -> None:
        for place in places:
            await self.items.add_photo(item or self.item, place, photo(COLOURS[place]), self.clock.now)

    async def clicks(self, key: str | None = None, item: int | None = None) -> httpx2.Response:
        """A click of its own, or the one with this key."""
        path = f"/api/items/{item or self.item}/extractions"
        return await self.ask("POST", path, **{"Idempotency-Key": key or token_hex(16)})

    async def sees(self, job: int = 1) -> Any:
        """The job as the page gets it."""
        seen = await self.ask("GET", f"/api/jobs/{job}")
        assert seen.status_code == 200
        return seen.json()

    async def sees_final(self, *which: int) -> Any:
        """The job once exactly these of its parts are final."""
        while True:
            seen = await self.sees()
            if [at for at, part in enumerate(seen["parts"]) if part["outcome"]] == [*which]:
                return seen

    async def attempts(self, number: int) -> list[dict[str, Any]]:
        """The rows of the attempt log in the order of the parts, once there are so many."""
        while len(found := await asyncio.to_thread(table, self.database, "provider_calls")) < number:
            pass
        assert len(found) == number
        return sorted(found, key=lambda row: (row["job_id"], row["page"] or 0, row["attempt"]))

    def private(self) -> list[str]:
        return [*PRIVATE, self.login["Cookie"].partition("=")[2]]


def table(database: Database, name: str) -> list[dict[str, Any]]:
    with database.reading() as connection, closing(connection.execute(f"SELECT * FROM {name}")) as found:  # noqa: S608 - the tests' own names
        columns = [column[0] for column in found.description]
        return [dict(zip(columns, row, strict=True)) for row in found]


def nothing_private_in(desk: Desk, *said: str) -> None:
    """Counted for the step's evidence: how much was searched, for how many texts, and how many were found."""
    found = [text for one in said for text in told_in(one, desk.private())]
    print(f"searched {len(said)} places, {sum(map(len, said)):,} characters, for {len(desk.private())} texts: {found}")
    assert found == []


Scene = Callable[[Desk], Coroutine[None, None, None]]


def at_the_desk(
    data_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
    scene: Scene,
    script: Mapping[str, Sequence[Scripted]],
    busy: DatabaseSettings = PATIENT,
) -> str:
    """One scene, with these answers of Claude's; everything that the program logged meanwhile."""
    return play_in(partial(Desk, script=script), data_dir, monkeypatch, scene, busy)


async def at_once[T](*asked: Awaitable[T]) -> list[T]:
    return list(await asyncio.gather(*asked))
