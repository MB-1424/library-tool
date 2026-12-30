"""A job's two addresses, the item that names its newest job, and the discard that ends one (S-21 AC-8; CLAUDE_V3 §4.7,
§4.9, §4.12), asked as the program's own page would, on the event loop where the job runs. What reads is `Reading`,
which says what the test tells it to, and each wait is for a word (jobs_world.py)."""

import asyncio
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import pytest
from app_world import lines, log_of
from database_world import LIMIT_S, SHORT, child, heard, tell
from items_world import RED, TITLE, error_of, files_in, page_on, photo
from jobs_world import FIRST, METADATA, PARTS, READ, SECOND, STORED, Reading, World, held_begin, ok, play
from login_world import SECOND as A_SECOND

from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.jobs import rows
from libtool.jobs.states import PartResult

pytestmark = pytest.mark.usefixtures("threads_that_pause")
Play = Callable[..., list[dict[str, object]]]
OK, CUT = {"outcome": "ok", "result": READ}, {"outcome": "failed", "code": "JOB_CANCELLED"}
SUSPECT, EMPTY = OK | {"outcome": "suspect", "code": "OUTPUT_SUSPECT"}, CUT | {"code": "OUTPUT_EMPTY"}


@pytest.fixture
def scene_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Play:
    return lambda scene, *busy: play(tmp_path, monkeypatch, scene, *busy)


def _job(number: int, state: str, *parts: Mapping[str, object], **more: object) -> dict[str, object]:
    """The answer about a job of item 1; `parts`: what each has to tell, the metadata first."""
    nothing: dict[str, object] = {"outcome": None, "code": None, "result": None}
    which = [{"component": part.component, "page": part.page} for part in PARTS]
    told = [{**one, **nothing, **part} for one, part in zip(which, parts, strict=True)]
    times = {"begun_at": "2027-03-01T08:00:00Z", "ended_at": None}
    return {"id": number, "item_id": 1, "state": state, "code": None} | times | {"parts": told} | more


async def _told(w: World, method: str, path: str) -> Any:
    answer = await w.ask(method, path)
    assert (answer.status_code, answer.headers["content-type"]) == (200, "application/json")
    return answer.json()


# --- how far it is --------------------------------------------------------------------------------------------------


def test_a_job_is_shown_part_by_part_and_a_page_that_is_loaded_anew_finds_it(scene_on: Play) -> None:
    async def scene(w: World) -> None:
        other = w.items.begin(1, w.clock.now)
        assert (await _told(w, "GET", "/api/items/1"))["newest_job_id"] is None
        work = Reading()
        job = await w.start(work)
        assert await _told(w, "GET", "/api/jobs/1") == _job(1, "running", {}, {}, {})
        work.says(ok(METADATA))
        await w.hears(STORED)
        assert await _told(w, "GET", "/api/jobs/1") == _job(1, "running", OK, {}, {})  # to the letter
        assert (await _told(w, "GET", "/api/items/1"))["newest_job_id"] == 1
        w.clock.now += 9 * A_SECOND
        work.says(PartResult(FIRST, "suspect", "OUTPUT_SUSPECT", READ), PartResult(SECOND, "failed", "OUTPUT_EMPTY"))
        work.says(None)
        await w.ended(job)
        ended = _job(1, "partial", OK, SUSPECT, EMPTY, ended_at="2027-03-01T08:00:09Z")
        assert await _told(w, "GET", "/api/jobs/1") == ended
        assert (await _told(w, "GET", "/api/items/1"))["newest_job_id"] == 1  # an ended one too
        assert await w.start(Reading(), other) == 2
        assert await w.start(Reading()) == 3
        newest = [(await _told(w, "GET", f"/api/items/{item}"))["newest_job_id"] for item in (1, other)]
        assert newest == [3, 2]
        assert await _told(w, "GET", "/api/jobs/1") == ended

    scene_on(scene)


def test_a_number_that_no_job_has_is_told_by_its_code_and_in_the_log(tmp_path: Path) -> None:
    with page_on(tmp_path) as page, log_of(page.settings) as console:
        for method, end in (("GET", ""), ("POST", "/cancel")):
            for number in ("1", str(2**63 - 1)):
                answer = page.ask(method, f"/api/jobs/{number}{end}")
                assert error_of(answer) == (404, "NOT_FOUND", "there is no such job")
                [line] = [one for one in lines(console.getvalue()) if one["event"] == "a request was refused"]
                told = {"ref": answer.headers["x-request-id"], "code": "NOT_FOUND", "detail": "there is no such job"}
                assert (line["level"], line["fields"]) == ("INFO", told)
                console.truncate(console.seek(0))
            for number, rule in (("0", "greater_than_equal"), (str(2**63), "less_than_equal"), ("x", "int_parsing")):
                refused = 422, "REQUEST_INVALID", f"path.job_id: {rule}"
                assert error_of(page.ask(method, f"/api/jobs/{number}{end}")) == refused


# --- cancel ---------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("first", ["the cancel", "the end"])
def test_a_cancel_answers_with_the_job_as_it_ended(scene_on: Play, first: str) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        work.says(ok(METADATA))
        await w.hears(STORED)
        ended = _job(1, "cancelled", OK, CUT, CUT, code="JOB_CANCELLED", ended_at="2027-03-01T08:00:00Z")
        if first == "the end":
            work.says(ok(FIRST), ok(SECOND), None)
            await w.ended(job)
            ended = _job(1, "succeeded", OK, OK, OK, ended_at="2027-03-01T08:00:00Z")
        for _ in range(2):  # a second click changes nothing
            assert await _told(w, "POST", "/api/jobs/1/cancel") == ended
        assert await _told(w, "GET", "/api/jobs/1") == ended
        if first == "the cancel":
            await work.stopped.wait()

    scene_on(scene)


# --- the discard ----------------------------------------------------------------------------------------------------


def test_a_discard_ends_the_items_job_and_no_other(scene_on: Play, tmp_path: Path) -> None:
    async def scene(w: World) -> None:
        await w.items.add_photo(w.item, TITLE, photo(RED), w.clock.now)
        other = w.items.begin(1, w.clock.now)
        work, others = Reading(), Reading()
        await w.start(work)
        work.says(ok(METADATA))
        await w.hears(STORED)
        await w.start(others, other)
        gone = await _told(w, "POST", "/api/items/1/discard")
        assert (gone["state"], gone["photos"], gone["newest_job_id"]) == ("discarded", [], 1)
        await work.stopped.wait()  # nobody pays for what nobody wants
        # What was read before stays: it was paid for.
        ended = _job(1, "cancelled", OK, CUT, CUT, code="JOB_CANCELLED", ended_at="2027-03-01T08:00:00Z")
        assert await _told(w, "GET", "/api/jobs/1") == ended
        assert files_in(tmp_path) == set()
        assert (w.job(2)[0], others.stopped.is_set()) == ("running", False)

    scene_on(scene)


@pytest.mark.parametrize("why", ["it is closed", "the database is in use"])
def test_a_discard_that_is_refused_leaves_the_job_alone(scene_on: Play, tmp_path: Path, why: str) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        await w.start(work)
        closed = 409, "ITEM_CLOSED", "the item is saved; only a draft can be changed"
        if why == "it is closed":
            with w.database.writing() as connection:
                connection.execute("UPDATE items SET state = 'saved'")
            assert error_of(await w.ask("POST", "/api/items/1/discard")) == closed
        else:
            assert w.login  # begun while the database can still be written
            with child("hold-to-write", tmp_path) as other:  # until the answer has come
                assert await asyncio.to_thread(heard, other) == "holds it"
                answer = await w.ask("POST", "/api/items/1/discard")
                tell(other, "let go")
                assert await asyncio.to_thread(heard, other) == "let go"
            assert error_of(answer) == (503, "DB_BUSY", "the database is in use; try again in a moment")
            assert (await _told(w, "GET", "/api/items/1"))["state"] == "draft"
        await w.turns()
        assert (w.job(1)[0], work.stopped.is_set()) == ("running", False)

    scene_on(scene, SHORT)


def test_a_discard_reaches_a_job_that_has_only_just_begun(scene_on: Play, monkeypatch: pytest.MonkeyPatch) -> None:
    there, go_on = held_begin(monkeypatch)

    async def scene(w: World) -> None:
        starting = asyncio.ensure_future(w.start(Reading()))
        await asyncio.to_thread(there.wait, LIMIT_S)
        discarding = asyncio.ensure_future(w.ask("POST", "/api/items/1/discard"))
        while (await _told(w, "GET", "/api/items/1"))["state"] == "draft":
            pass
        await w.turns()
        assert not discarding.done()
        go_on.set()
        assert ((await discarding).status_code, await starting) == (200, 1)
        assert w.job(1)[:2] == ("cancelled", "JOB_CANCELLED")

    scene_on(scene)


def test_a_discard_holds_though_the_jobs_end_cannot_be_stored_yet(
    scene_on: Play, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The item is given up by then. An error would say that it is not, and a second try that it is closed."""

    async def scene(w: World) -> None:
        def refuses(*_: object) -> None:
            raise DatabaseError(DatabaseErrorCode.BUSY, "synthetic")

        work, store = Reading(), rows.store
        await w.start(work)
        monkeypatch.setattr(rows, "store", refuses)
        gone = await _told(w, "POST", "/api/items/1/discard")
        assert (gone["state"], gone["newest_job_id"]) == ("discarded", 1)
        await work.stopped.wait()
        assert w.job(1)[0] == "running"  # the database knows no better yet
        monkeypatch.setattr(rows, "store", store)
        assert (await w.ended(1)).state == "cancelled"

    scene_on(scene, SHORT)
