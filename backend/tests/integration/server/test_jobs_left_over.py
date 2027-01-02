"""The jobs that a program leaves when it ends (S-21 AC-7, AC-9; CLAUDE_V3 §4.7): the next start calls them interrupted
before it answers, keeps what was final and reads nothing again. The start is the whole program in a second process; in
AC-9 so is the one that was in the middle of a job. Each kill comes after a word (the guard, database_world.py)."""

import asyncio
from pathlib import Path

import pytest
from app_world import RUNS, Running, logged, settings_file
from database_world import DAY, LIMIT_S, NOW, SHORT, child, heard, restored, sha256, started, tell
from items_world import items_on
from jobs_world import METADATA, READ, STORED, Reading, World, a_click, nothing_more, ok, play, seen
from login_world import NAME, PASSWORD, SHOWN, cookie
from login_world import rows as values

from libtool.db.backup import backups_in
from libtool.db.database import Database
from libtool.jobs import rows
from libtool.jobs.rows import End, Job
from libtool.jobs.states import JobState

LEFT = "jobs that an earlier run left were interrupted"
OK, CUT = ("ok", None), ("failed", "JOB_INTERRUPTED")


def _left_running(database: Database, item: int) -> int:
    """What a program that is killed in the middle of a job leaves: one part is final."""
    job = rows.begin(database, a_click(item), 2, NOW, nothing_more).job_id
    rows.store(database, job, [rows.row_of(ok(METADATA))], None)
    return job


def _all(data_dir: Path) -> list[Job]:
    with started(data_dir) as database:
        return [rows.job(database, int(str(job))) for (job,) in values(database, "SELECT id FROM jobs ORDER BY id")]


@pytest.mark.parametrize("how", ["left by a kill", "from a restored backup"])
def test_a_start_ends_every_running_job_before_it_answers_and_keeps_what_was_final(tmp_path: Path, how: str) -> None:
    data_dir, file = tmp_path / "data", settings_file(tmp_path)
    data_dir.mkdir()
    with items_on(data_dir) as (database, items, item):
        done = _left_running(database, item)
        rows.store(database, done, [], End(JobState.PARTIAL, None, NOW))
        ended = rows.job(database, done)
        jobs = [_left_running(database, one) for one in (item, items.begin(1, NOW))]
        if how == "from a restored backup":  # there they still run, though both have ended since
            database.back_up_daily(DAY)
            for job in jobs:
                rows.store(database, job, [], End(JobState.SUCCEEDED, None, NOW))
    if how == "from a restored backup":
        restored(data_dir, *backups_in(data_dir / "backups", "daily"))
    with child("serve", data_dir, str(file)) as process:
        assert logged(process, LEFT) == {"jobs": 2}
        logged(process, RUNS)  # only now: the program says so once it answers
        tell(process, "SIGINT")
        assert process.wait(LIMIT_S) == 0
    after = _all(data_dir)
    assert after[0] == ended
    assert [seen(job) for job in after[1:]] == [("interrupted", "JOB_INTERRUPTED", [OK, CUT, CUT])] * 2
    assert after[1].parts[0].result == ok(METADATA).result
    with child("serve", data_dir, str(file)) as again:
        logged(again, RUNS)
        tell(again, "SIGINT")
        assert again.wait(LIMIT_S) == 0
    assert _all(data_dir) == after  # nothing was read again, and an end stays


def test_a_second_program_that_is_refused_leaves_the_firsts_job_alone(tmp_path: Path) -> None:
    data_dir, hasty = tmp_path / "data", settings_file(tmp_path, wait_ms=SHORT.busy_timeout_ms)
    data_dir.mkdir()
    with items_on(data_dir) as (database, _, item):
        job = _left_running(database, item)
        before, files = rows.job(database, job), [data_dir / name for name in ("library.db", "library.db-wal")]
        marks = [sha256(file) for file in files]
        with child("serve", data_dir, str(hasty)) as second:
            assert "INSTANCE_LOCKED" in heard(second)
            assert second.wait(LIMIT_S) == 1
        assert [sha256(file) for file in files] == marks
        assert rows.job(database, job) == before
        assert before.state == "running"


def test_the_programs_end_waits_for_no_reading_and_the_next_start_ends_its_job(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        async with w.app.router.lifespan_context(w.app):
            job = await w.start(work)
            work.says(ok(METADATA))
            await w.hears(STORED)
        assert work.stopped.is_set()  # and nobody asked for its end
        assert (w.ends, w.job(job)[0]) == (0, "running")
        await asyncio.to_thread(rows.interrupt_left_over, w.database, NOW)
        assert w.job(job) == ("interrupted", "JOB_INTERRUPTED", [OK, CUT, CUT])

    events = [line["event"] for line in play(tmp_path, monkeypatch, scene)]
    assert events == ["a job began", LEFT]


@pytest.mark.parametrize("how", ["killed", "stopped by Ctrl-C"])
def test_a_program_that_goes_in_the_middle_of_a_job_says_so_when_it_is_back_and_reads_again(
    tmp_path: Path, how: str
) -> None:
    data_dir, file = tmp_path / "data", str(settings_file(tmp_path))
    data_dir.mkdir()
    account = {"username": NAME, "password": PASSWORD, "display_name": SHOWN}
    with child("serve-reading", data_dir, file) as process:
        program = Running(process)
        login = cookie(program.ask("POST", "/api/auth/setup", json=account))
        assert program.ask("POST", "/api/items", login).status_code == 201
        assert program.ask("POST", "/api/items/1/read", login).json() == 1
        before = program.ask("GET", "/api/jobs/1", login).json()
        assert (before["state"], [part["outcome"] for part in before["parts"]]) == ("running", ["ok", None, None])
        if how == "killed":
            process.kill()
            process.wait()
            assert (data_dir / "library.db-wal").stat().st_size > 0  # it closed nothing
        else:
            tell(process, "SIGINT")  # the reading would never end, and nobody waits for it
            logged(process, "the program stopped")
            assert process.wait(LIMIT_S) == 0
            assert not (data_dir / "library.db-wal").exists()
    with child("serve-reading", data_dir, file) as process:
        assert logged(process, LEFT) == {"jobs": 1}
        program = Running(process)
        after = program.ask("GET", "/api/jobs/1", login).json()
        cut = {"outcome": "failed", "code": "JOB_INTERRUPTED"}
        parts = [before["parts"][0], *(part | cut for part in before["parts"][1:])]
        ended = {"state": "interrupted", "code": "JOB_INTERRUPTED", "ended_at": after["ended_at"], "parts": parts}
        assert (after, after["parts"][0]["result"]) == (before | ended, READ)
        assert after["ended_at"] >= before["begun_at"]
        assert program.ask("GET", "/api/items/1", login).json()["newest_job_id"] == 1
        assert program.ask("POST", "/api/items/1/read", login).json() == 2
        gone = program.ask("POST", "/api/items/1/discard", login).json()
        assert (gone["state"], gone["newest_job_id"]) == ("discarded", 2)
        assert program.ask("GET", "/api/jobs/2", login).json()["state"] == "cancelled"
        assert program.ask("POST", "/api/jobs/1/cancel", login).json() == after  # an end never changes
        tell(process, "SIGINT")
        logged(process, "the program stopped")
        assert process.wait(LIMIT_S) == 0
