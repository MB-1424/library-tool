"""A job's life (S-21 AC-2 to AC-5; CLAUDE_V3 §4.7): its parts one by one, one reading for an item and two at once,
cancel, the limit and the faults. The database is real; what reads is `Reading`, which says what the test tells it to.

Time passes only where a test sets the event loop's clock, and each wait is for a word (jobs_world.py)."""

import asyncio
import gc
import json
import threading
from collections.abc import Callable
from pathlib import Path

import pytest
from database_world import LIMIT_S, NOW
from jobs_world import (
    FIRST,
    METADATA,
    OPEN,
    PARTS,
    READ,
    SECOND,
    STORED,
    Reading,
    Scene,
    World,
    ok,
    play,
    seen,
)
from login_world import SECOND as A_SECOND
from login_world import rows as values

from libtool.db.errors import DatabaseError
from libtool.jobs import rows
from libtool.jobs.rows import End, JobError, JobErrorCode
from libtool.jobs.states import JobCode, JobState, Part, PartResult

pytestmark = pytest.mark.usefixtures("threads_that_pause")
OK, CUT, LATE, FAULT = ("ok", None), ("failed", "JOB_CANCELLED"), ("failed", "JOB_DEADLINE_EXCEEDED"), "INTERNAL"
LIMIT = 310.0  # §4.6: two attempts of 130 s, the longest wait between them, and the margin


@pytest.fixture
def scene_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[Scene], list[dict[str, object]]]:
    return lambda scene: play(tmp_path, monkeypatch, scene)


Play = Callable[[Scene], list[dict[str, object]]]


async def _code(asked: asyncio.Future[int]) -> tuple[JobErrorCode, int | None]:
    with pytest.raises(JobError) as caught:
        await asked
    return caught.value.code, caught.value.job_id


# --- its parts and its end (AC-2) -----------------------------------------------------------------------------------


def test_each_part_is_in_the_database_while_the_others_are_still_read(scene_on: Play) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        assert w.job(job) == ("running", None, [OPEN, OPEN, OPEN])
        work.says(ok(SECOND))
        await w.hears(STORED)
        assert w.job(job) == ("running", None, [OPEN, OPEN, OK])
        work.says(PartResult(FIRST, "suspect", "OUTPUT_SUSPECT", READ))
        await w.hears(STORED, 2)
        assert w.job(job) == ("running", None, [OPEN, ("suspect", "OUTPUT_SUSPECT"), OK])
        w.clock.now += 9 * A_SECOND
        work.says(PartResult(METADATA, "ok", "RESULT_ALL_NULL", READ), None)
        done = await w.ended(job)
        assert seen(done) == ("partial", None, [("ok", "RESULT_ALL_NULL"), ("suspect", "OUTPUT_SUSPECT"), OK])
        assert [part.result for part in done.parts] == [READ] * 3  # to the letter
        assert [(part.component, part.page) for part in done.parts] == [(part.component, part.page) for part in PARTS]
        assert (done.item_id, done.begun_at, done.ended_at) == (w.item, "2027-03-01T08:00:00Z", "2027-03-01T08:00:09Z")
        assert values(w.database, "SELECT user_id FROM jobs") == [(1,)]
        assert (w.ends, work.stopped.is_set()) == (1, False)

    log = scene_on(scene)
    assert [(line["level"], line["event"]) for line in log] == [("INFO", "a job began"), ("INFO", "a job ended")]
    began, ended = (line["fields"] for line in log)
    assert began == {"job": 1, "item": 1, "parts": 3}
    assert isinstance(ended, dict) and isinstance(ended.pop("ms"), int)
    assert ended == {"job": 1, "state": "partial", "code": None, "parts": 3, "parts_ok": 2}


@pytest.mark.parametrize("how", ["succeeded", "failed", "cancelled", "at its limit", "interrupted"])
def test_an_end_never_changes(scene_on: Play, how: str) -> None:
    """Not by a reading that goes on although it was stopped, nor by a cancel, a second end or the next start."""

    class Deaf(Reading):
        async def __call__(self, final: Callable[[PartResult], None]) -> None:
            try:
                await super().__call__(final)
            except asyncio.CancelledError:
                final(ok(SECOND))
                self.stopped.set()

    async def scene(w: World) -> None:
        work = Deaf()
        job = await w.start(work)
        work.says(ok(METADATA))
        await w.hears(STORED)
        if how == "succeeded":
            work.says(ok(FIRST), ok(SECOND), None)
        elif how == "failed":
            work.says(PartResult(FIRST, "failed", "PROVIDER_TIMEOUT"), PartResult(SECOND, "suspect"), None)
        elif how == "cancelled":
            await w.jobs.cancel(job)
        elif how == "at its limit":
            w.jobs._cut(w.jobs._running[job], JobCode.DEADLINE)
        else:
            await w.jobs.close()
            rows.interrupt_left_over(w.database, NOW)
        before = await w.ended(job)
        if how in ("cancelled", "at its limit", "interrupted"):
            await work.stopped.wait()
        await w.turns()
        assert await w.jobs.cancel(job) == before
        again = End(JobState.SUCCEEDED, None, NOW)
        w.store(w.database, job, [("ok", None, "{}", part.component, part.page) for part in PARTS], again)
        rows.interrupt_left_over(w.database, NOW)
        assert rows.job(w.database, job) == before

    assert {line["level"] for line in scene_on(scene)} == {"INFO"}  # and what comes too late is no fault


# --- one for an item, two at once (AC-3) ----------------------------------------------------------------------------


def test_of_20_starts_at_once_for_one_item_one_runs_and_19_are_told_its_number(scene_on: Play) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        asked = [asyncio.ensure_future(w.start(work)) for _ in range(20)]
        await asyncio.wait(asked)
        [job] = [one.result() for one in asked if one.exception() is None]
        told = [await _code(one) for one in asked if one.exception() is not None]
        assert told == [(JobErrorCode.IN_PROGRESS, job)] * 19
        await w.turns()
        assert work.began == 1
        assert values(w.database, "SELECT id FROM jobs") == [(job,)]
        with pytest.raises(DatabaseError, match="SQLITE_CONSTRAINT_UNIQUE"), w.database.writing() as connection:
            connection.execute("INSERT INTO jobs (item_id, user_id, state, begun_at) VALUES (1, 1, 'running', '')")

    scene_on(scene)


def test_two_items_are_read_at_once_and_a_third_one_only_when_one_of_them_is_done(scene_on: Play) -> None:
    async def scene(w: World) -> None:
        second, third = (w.items.begin(1, NOW) for _ in range(2))
        works = [Reading() for _ in range(3)]
        first_job, second_job = await w.start(works[0]), await w.start(works[1], second)
        with pytest.raises(JobError) as refused:
            await w.start(works[2], third)
        assert (refused.value.code, refused.value.job_id) == (JobErrorCode.LIMIT, None)
        assert refused.value.detail == "2 items are being read; begin when one of them is done"
        # One that is read already is told so all the same: its page joins that job.
        assert await _code(asyncio.ensure_future(w.start(works[2]))) == (JobErrorCode.IN_PROGRESS, first_job)
        works[1].says(*map(ok, PARTS), None)
        assert (await w.ended(second_job)).state == "succeeded"
        third_job = await w.start(works[2], third)
        await w.turns()
        assert [work.began for work in works] == [1, 1, 1]
        assert {w.job(job)[0] for job in (first_job, third_job)} == {"running"}

    scene_on(scene)


def test_a_job_needs_a_part_and_an_unknown_number_is_told(scene_on: Play) -> None:
    async def scene(w: World) -> None:
        with pytest.raises(ValueError, match="one part at least"):
            await w.start(Reading(), parts=())
        for asked in (w.jobs.cancel(7), asyncio.to_thread(rows.job, w.database, 7)):
            with pytest.raises(JobError) as unknown:
                await asked
            assert unknown.value.code is JobErrorCode.NOT_FOUND
        assert values(w.database, "SELECT count(*) FROM jobs") == [(0,)]

    scene_on(scene)


# --- cancel (AC-4) --------------------------------------------------------------------------------------------------


def test_a_cancel_stops_the_reading_keeps_what_is_final_and_marks_the_rest(scene_on: Play) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        work.says(ok(METADATA))
        await w.hears(STORED)
        both = await asyncio.gather(w.jobs.cancel(job), w.jobs.cancel(job))
        assert seen(both[0]) == ("cancelled", "JOB_CANCELLED", [OK, CUT, CUT])
        assert both[0].parts[0].result == READ
        assert both[0] == both[1] == await w.jobs.cancel(job)  # each later one changes nothing
        await work.stopped.wait()
        assert w.ends == 1
        assert await w.start(Reading()) == job + 1  # and the item can be read again

    assert [line["event"] for line in scene_on(scene)] == ["a job began", "a job ended", "a job began"]


@pytest.mark.parametrize("first", ["the last part", "the cancel"])
def test_a_cancel_that_meets_the_end_leaves_the_one_that_came_first(scene_on: Play, first: str) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        await w.turns()
        work.says(*map(ok, PARTS), None)
        if first == "the last part":
            await asyncio.sleep(0)  # one turn: the reading has told all of it, and nothing of it is stored yet
        assert w.words == []
        done = await w.jobs.cancel(job)
        end = ("succeeded", None, [OK] * 3) if first == "the last part" else ("cancelled", "JOB_CANCELLED", [CUT] * 3)
        assert seen(done) == end
        await w.turns()
        assert (seen(rows.job(w.database, job)), w.ends) == (end, 1)

    scene_on(scene)


def _held_begin(monkeypatch: pytest.MonkeyPatch) -> tuple[threading.Event, threading.Event]:
    """A new job's row is in the database, and the program does not know it yet: until the test says so."""
    real, there, go_on = rows.begin, threading.Event(), threading.Event()

    def begin(*arguments: object) -> int:
        try:
            return real(*arguments)  # type: ignore[arg-type]
        finally:
            there.set()
            go_on.wait(LIMIT_S)

    monkeypatch.setattr(rows, "begin", begin)
    return there, go_on


def test_a_cancel_reaches_a_job_that_has_only_just_begun(scene_on: Play, monkeypatch: pytest.MonkeyPatch) -> None:
    there, go_on = _held_begin(monkeypatch)

    async def scene(w: World) -> None:
        work = Reading()
        starting = asyncio.ensure_future(w.start(work))
        await asyncio.to_thread(there.wait, LIMIT_S)
        cancelling = asyncio.ensure_future(w.jobs.cancel(1))  # its number, as a second click was told it
        await w.turns()
        assert not cancelling.done()
        go_on.set()
        assert seen(await cancelling) == ("cancelled", "JOB_CANCELLED", [CUT] * 3)
        assert await starting == 1

    scene_on(scene)


@pytest.mark.parametrize("begins", [True, False], ids=["it begins", "it is refused"])
def test_a_job_goes_on_when_the_page_that_asked_for_it_goes_away(
    scene_on: Play, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, begins: bool
) -> None:
    there, go_on = _held_begin(monkeypatch)

    async def scene(w: World) -> None:
        work = Reading()
        parts = PARTS if begins else (METADATA, METADATA)  # which the table refuses
        page = asyncio.ensure_future(w.start(work, parts=parts))
        await asyncio.to_thread(there.wait, LIMIT_S)
        page.cancel()
        await asyncio.wait({page})
        go_on.set()
        while w.jobs._beginning:
            await asyncio.sleep(0)
        if begins:
            work.says(*map(ok, PARTS), None)
            assert (await w.ended(1)).state == "succeeded"
        else:
            assert values(w.database, "SELECT count(*) FROM jobs") == [(0,)]

    scene_on(scene)
    gc.collect()
    assert [record for record in caplog.records if record.name == "asyncio"] == []  # no error that nobody looked at


# --- the limit and the faults (AC-5) --------------------------------------------------------------------------------


def test_a_moment_before_its_limit_a_job_runs_and_at_its_limit_it_has_ended(
    scene_on: Play, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def scene(w: World) -> None:
        loop, now = asyncio.get_running_loop(), [1000.0]
        monkeypatch.setattr(loop, "time", lambda: now[0])
        work, other = Reading(), Reading()
        job = await w.start(work)
        work.says(ok(METADATA), ok(FIRST))
        await w.hears(STORED)
        now[0] += LIMIT - 0.1
        second_job = await w.start(other, w.items.begin(1, NOW))  # which has its own 310 s
        await w.turns()
        assert (w.job(job), work.stopped.is_set()) == (("running", None, [OK, OK, OPEN]), False)
        now[0] = 1000 + LIMIT
        done = await w.ended(job)
        assert seen(done) == ("partial", "JOB_DEADLINE_EXCEEDED", [OK, OK, LATE])
        await work.stopped.wait()
        assert await w.start(Reading()) == second_job + 1
        now[0] += LIMIT - 0.1
        assert seen(await w.ended(second_job)) == ("failed", "JOB_DEADLINE_EXCEEDED", [LATE] * 3)

    ends = [line["fields"] for line in scene_on(scene) if line["event"] == "a job ended"]
    assert isinstance(ends[0], dict)
    assert ends[0] == {
        "job": 1,
        "state": "partial",
        "code": "JOB_DEADLINE_EXCEEDED",
        "parts": 3,
        "parts_ok": 2,
        "ms": 310_000,
    }


PRIVATE = "synthetic: عنوان"
FAULTS: dict[str, tuple[PartResult | BaseException | None, str]] = {
    "an error": (RuntimeError(PRIVATE), "RuntimeError"),
    "several at once": (ExceptionGroup(PRIVATE, [ValueError(PRIVATE), OSError(PRIVATE)]), "ExceptionGroup"),
    "an end before its parts": (None, "RuntimeError"),
    "a part it does not have": (ok(Part("abstract", 3)), "ValueError"),
    "a part twice": (ok(METADATA), "ValueError"),
    "a result that is no JSON": (PartResult(FIRST, "ok", result={PRIVATE: {1}}), "TypeError"),
    "a cancel of its own": (asyncio.CancelledError(PRIVATE), "CancelledError"),
}


@pytest.mark.parametrize("fault", FAULTS)
def test_a_fault_ends_the_job_and_only_its_kind_and_place_are_logged(scene_on: Play, fault: str) -> None:
    says, error = FAULTS[fault]

    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        work.says(ok(METADATA))
        await w.hears(STORED)
        work.says(says)
        done = await w.ended(job)
        assert seen(done) == ("partial", FAULT, [OK, ("failed", FAULT), ("failed", FAULT)])
        assert [part.result for part in done.parts] == [READ, None, None]
        assert await w.start(Reading()) == job + 1

    log = scene_on(scene)
    [line] = [line for line in log if line["level"] == "ERROR"]
    told = line["fields"]
    assert isinstance(told, dict) and (line["event"], told["job"]) == ("a job failed by a fault of this program", 1)
    assert (told["code"], told["fault"][0]["error"]) == (FAULT, error)
    place = told["fault"][0]["at"][0].replace("\\", "/")  # Windows writes a path with backslashes
    assert place.startswith("libtool/jobs/jobs.py:")
    assert "synthetic" not in json.dumps(log) and "عنوان" not in json.dumps(log, ensure_ascii=False)


def test_a_fault_after_the_last_part_costs_nothing_that_was_read(scene_on: Play) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        work.says(*map(ok, PARTS), RuntimeError(PRIVATE))
        assert seen(await w.ended(job)) == ("succeeded", None, [OK] * 3)

    assert [line["level"] for line in scene_on(scene)] == ["INFO", "ERROR", "INFO"]
