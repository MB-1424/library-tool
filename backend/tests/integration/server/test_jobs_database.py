"""A job while its database cannot take what was read (S-21 AC-6; CLAUDE_V3 §4.7): another program really holds the
file, or the disk is full. It is stored once that is over, and the rest of the program answers meanwhile. Nobody waits
for a time: the other program lets go when the test says so."""

import asyncio
from pathlib import Path

import pytest
from app_world import client
from database_world import PATIENT, SHORT, child, heard, tell
from items_world import error_of
from jobs_world import FIRST, METADATA, OPEN, PARTS, REFUSED, SECOND, STORED, TRYING, WAITS, Reading, World, ok, play
from jobs_world import seen as seen_in

from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.jobs import rows
from libtool.jobs.states import PartResult
from libtool.server_settings import DatabaseSettings

OK, CUT = ("ok", None), ("failed", "JOB_CANCELLED")
BUSY = "the file is not free now (SQLITE_BUSY)"


@pytest.mark.parametrize("busy", [PATIENT, SHORT], ids=["in one long wait", "try after try"])
@pytest.mark.parametrize("held", ["hold", "hold-to-write"])
def test_what_is_read_while_another_program_holds_the_database_is_stored_once_it_lets_go(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, held: str, busy: DatabaseSettings
) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        with child(held, tmp_path) as other:
            assert await asyncio.to_thread(heard, other) == "holds it"
            work.says(*map(ok, PARTS), None)
            await (w.hears(TRYING) if busy is PATIENT else w.hears(REFUSED, 3))
            async with client(w.app) as http:
                assert (await http.get("/api/health")).json() == {"status": "ok"}
            assert w.job(job) == ("running", None, [OPEN] * 3)  # and whoever asks is told no more than that
            if busy is SHORT:
                with pytest.raises(DatabaseError) as second:
                    await w.start(Reading())
                assert second.value.code is DatabaseErrorCode.BUSY
            assert STORED not in w.words
            tell(other, "let go")
            assert await asyncio.to_thread(heard, other) == "let go"
            assert seen_in(await w.ended(job)) == ("succeeded", None, [OK] * 3)

    log = play(tmp_path, monkeypatch, scene, busy)
    waits = [line for line in log if line["level"] != "INFO"]
    told = [("WARNING", WAITS, {"job": 1, "error": BUSY})]  # once, however many tries it takes
    assert [(line["level"], line["event"], line["fields"]) for line in waits] == (told if busy is SHORT else [])


def test_a_cancel_whose_end_cannot_be_stored_yet_says_so_and_holds_all_the_same(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        assert w.login  # begun while the database can still be written
        with child("hold", tmp_path) as other:
            assert await asyncio.to_thread(heard, other) == "holds it"
            work.says(ok(METADATA))
            await w.hears(REFUSED)
            with pytest.raises(DatabaseError) as late:
                await w.jobs.cancel(job)
            assert late.value.code is DatabaseErrorCode.BUSY
            assert late.value.detail == "the job has stopped, and its end is not stored yet"
            await work.stopped.wait()  # nobody pays for the wait
            by_address = await w.ask("POST", "/api/jobs/1/cancel")
            assert error_of(by_address) == (503, "DB_BUSY", "the database is in use; try again in a moment")
            assert by_address.json()["error"]["retryable"] is True
            assert (await w.ask("GET", "/api/jobs/1")).json()["state"] == "running"
            tell(other, "let go")
            assert await asyncio.to_thread(heard, other) == "let go"
            assert seen_in(await w.ended(job)) == ("cancelled", "JOB_CANCELLED", [OK, CUT, CUT])
            again = await w.ask("POST", "/api/jobs/1/cancel")
            assert (again.status_code, again.json()["state"]) == (200, "cancelled")

    play(tmp_path, monkeypatch, scene, SHORT)


def test_what_a_full_disk_refuses_is_stored_once_there_is_room(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """SQLite's own limit stands in for a full disk, so the refusal is SQLite's own."""
    long = {"abstract": "نص تجريبي " * 20_000}

    async def scene(w: World) -> None:
        work = Reading()
        job = await w.start(work)
        w.database._writer.execute("PRAGMA max_page_count = 1")  # SQLite takes the pages that the file has by now
        work.says(PartResult(FIRST, "ok", result=long))
        await w.hears(REFUSED, 2)
        work.says(ok(METADATA), PartResult(SECOND, "failed", "PROVIDER_TIMEOUT"), None)
        await w.hears(REFUSED, 4)
        assert w.job(job) == ("running", None, [OPEN] * 3)
        w.database._writer.execute("PRAGMA max_page_count = 1000000")
        done = await w.ended(job)
        assert seen_in(done) == ("partial", None, [OK, OK, ("failed", "PROVIDER_TIMEOUT")])
        assert done.parts[1].result == long
        assert rows.job(w.database, job) == done

    [line] = [line for line in play(tmp_path, monkeypatch, scene) if line["level"] != "INFO"]
    assert (line["event"], line["fields"]) == (WAITS, {"job": 1, "error": "SQLITE_FULL"})
