"""What an attempt cost is known whatever becomes of its reading (S-22 AC-9; I-99; CLAUDE_V3 §4.7, §4.8): its row comes
after a cancel, after the limit, when the program ends, and once a database that another program really holds is free.
And the program answers while a reading waits, a large photo is taken in and a password is checked (R-32)."""

import asyncio
import statistics
import threading
from pathlib import Path
from time import perf_counter
from typing import Any

import pytest
from app_world import client, lines
from database_world import LIMIT_S, PATIENT, SHORT, child, heard, tell
from items_world import of_48_megapixels
from login_world import PASSWORD, add_account, remembered
from PIL import Image
from readings_world import COST, PAGE_1, PAGE_2, Desk, all_wait, at_once, at_the_desk, good, table

from libtool.db.database import Database
from libtool.images import normalize
from libtool.images.crop import CropDecision, decide_crop
from libtool.readings import attempts
from libtool.server_settings import DatabaseSettings

WAITS, MISSING = "the attempt log waits for the database", "attempts are missing in the attempt log"
PAID, CUT = ("ok", None, COST, 0), ("cancelled", None, None, 1)  # cut off: it may have been billed, nobody knows
LATE = ("failed", "JOB_DEADLINE_EXCEEDED")


def _told(rows: list[dict[str, Any]]) -> list[tuple[object, ...]]:
    return [(row["outcome"], row["code"], row["cost_micro_usd"], row["unpriced"]) for row in rows]


def _not_information(log: str) -> list[tuple[str, str, dict[str, object]]]:
    """The lines of the attempt log itself: a cancelled attempt has a warning of its own too."""
    ours = [line for line in lines(log) if line["logger"] == "libtool.readings.attempts"]
    return [(line["level"], line["event"], line["fields"]) for line in ours]


async def _one_is_read_and_two_wait(d: Desk) -> None:
    claude = all_wait()
    d.api.routes |= {PAGE_1: [claude[PAGE_1]], PAGE_2: [claude[PAGE_2]]}
    await d.puts()
    assert (await d.clicks()).status_code == 202
    await at_once(claude[PAGE_1].asked.wait(), claude[PAGE_2].asked.wait())
    await d.sees_final(0)
    await d.attempts(1)


def test_what_a_cancelled_reading_cost_is_in_the_log(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    async def scene(d: Desk) -> None:
        await _one_is_read_and_two_wait(d)
        stopped = await d.ask("POST", "/api/jobs/1/cancel")
        assert (stopped.status_code, stopped.json()["state"]) == (200, "cancelled")
        rows = await d.attempts(3)
        assert _told(rows) == [PAID, CUT, CUT]
        assert [(row["component"], row["page"], row["attempt"]) for row in rows] == [
            *(("metadata", None, 1), ("abstract", 1, 1), ("abstract", 2, 1)),
        ]
        assert d.job(1)[2] == [("ok", None), *[("failed", "JOB_CANCELLED")] * 2]  # the part says why, the row what

    assert _not_information(at_the_desk(tmp_path, monkeypatch, scene, good())) == []


@pytest.mark.usefixtures("threads_that_pause")
def test_what_a_reading_cost_that_reached_its_limit_is_in_the_log(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def scene(d: Desk) -> None:
        loop, now = asyncio.get_running_loop(), [1000.0]
        monkeypatch.setattr(loop, "time", lambda: now[0])
        d.jobs._limit_s = 100.0  # shorter than an attempt, which ends by itself before the real limit comes
        await _one_is_read_and_two_wait(d)
        now[0] += 100
        await d.ended(1)
        assert d.job(1) == ("partial", "JOB_DEADLINE_EXCEEDED", [("ok", None), LATE, LATE])
        assert _told(await d.attempts(3)) == [PAID, CUT, CUT]

    at_the_desk(tmp_path, monkeypatch, scene, good())


def _tries(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    """How many rows each try to store them had."""
    real, tried = attempts.store, list[int]()

    def store(database: Database, rows: list[attempts.Row]) -> None:
        tried.append(len(rows))
        real(database, rows)

    monkeypatch.setattr(attempts, "store", store)
    return tried


@pytest.mark.parametrize("busy", [PATIENT, SHORT], ids=["in one long wait", "try after try"])
@pytest.mark.parametrize("held", ["hold", "hold-to-write"])
def test_an_attempt_that_ends_while_another_program_holds_the_database_is_stored_once_it_lets_go(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, held: str, busy: DatabaseSettings
) -> None:
    claude, tried = all_wait(), _tries(monkeypatch)

    async def scene(d: Desk) -> None:
        await d.puts()
        await d.clicks()
        await at_once(*(one.asked.wait() for one in claude.values()))
        with child(held, tmp_path) as other:
            assert await asyncio.to_thread(heard, other) == "holds it"
            for one in claude.values():
                one.comes.set()
            while len(tried) < (1 if busy is PATIENT else 3):
                await asyncio.sleep(0)
            assert table(d.database, "provider_calls") == []
            tell(other, "let go")
            assert await asyncio.to_thread(heard, other) == "let go"
            assert _told(await d.attempts(3)) == [PAID] * 3
            assert (await d.ended(1)).state == "succeeded"

    said = _not_information(at_the_desk(tmp_path, monkeypatch, scene, {at: [one] for at, one in claude.items()}, busy))
    # Once, however many tries it takes. What it waits for is that program or the job's own rows, which wait for it too.
    assert [(level, event) for level, event, _ in said] == ([("WARNING", WAITS)] if busy is SHORT else [])


def test_what_was_under_way_when_the_program_ends_is_in_the_log(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def scene(d: Desk) -> None:
        await _one_is_read_and_two_wait(d)
        await d.jobs.close()
        await d.app.state.readings.close()
        assert _told(table(d.database, "provider_calls")) == [PAID, CUT, CUT]  # at once: nothing runs any more
        assert d.job(1)[0] == "running"  # the next start ends it, as after a kill

    assert _not_information(at_the_desk(tmp_path, monkeypatch, scene, good())) == []


def test_a_program_that_ends_while_its_database_is_held_says_what_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """It waits no longer than a write may, and the log says how many rows there should be."""

    async def scene(d: Desk) -> None:
        await _one_is_read_and_two_wait(d)
        with child("hold", tmp_path) as other:
            assert await asyncio.to_thread(heard, other) == "holds it"
            await d.jobs.close()
            await d.app.state.readings.close()
            tell(other, "let go")
            assert await asyncio.to_thread(heard, other) == "let go"
        assert _told(table(d.database, "provider_calls")) == [PAID]

    said = _not_information(at_the_desk(tmp_path, monkeypatch, scene, good(), SHORT))
    assert said[-1] == ("ERROR", MISSING, {"attempts": 2})
    assert [event for _, event, _ in said[:-1]] == [WAITS]


# --- the program answers meanwhile (R-32) ---------------------------------------------------------------------------


class Held:
    """Something in a thread of its own that has begun, and ends when the test says so."""

    def __init__(self) -> None:
        self.begun, self.go_on = threading.Event(), threading.Event()

    def here(self) -> None:
        self.begun.set()
        assert self.go_on.wait(LIMIT_S)


def test_the_program_answers_while_a_reading_waits_a_photo_is_taken_in_and_a_password_is_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    claude, a_photo, a_password = all_wait(), Held(), Held()
    sizes: list[tuple[int, int]] = []

    def crops(image: Image.Image, *more: Any) -> CropDecision:
        sizes.append(image.size)
        a_photo.here()
        return decide_crop(image, *more)

    async def scene(d: Desk) -> None:
        await d.puts()
        add_account(d.database, "synthetic.other")
        other, photo = d.items.begin(1, d.clock.now), of_48_megapixels()
        assert (await d.clicks()).status_code == 202
        await at_once(*(one.asked.wait() for one in claude.values()))
        monkeypatch.setattr(normalize, "decide_crop", crops)
        hashes = remembered(monkeypatch, a_password.here)
        async with client(d.app) as http:
            path, right = f"/api/items/{other}/images?role=cover", {"username": "synthetic.other", "password": PASSWORD}
            upload = asyncio.create_task(http.post(path, headers=d.login, content=photo))
            login = asyncio.create_task(http.post("/api/auth/login", json=right))
            try:
                for held in (a_photo, a_password):
                    assert await asyncio.to_thread(held.begun.wait, LIMIT_S)
                taken = []
                for _ in range(20):
                    began = perf_counter()
                    assert (await http.get("/api/health")).json() == {"status": "ok"}
                    taken.append(perf_counter() - began)
                assert (d.job(1)[0], upload.done(), login.done(), len(hashes)) == ("running", False, False, 1)
            finally:
                a_photo.go_on.set()
                a_password.go_on.set()
            assert ((await upload).status_code, (await login).status_code) == (201, 200)
        for one in claude.values():
            one.comes.set()
        assert (await d.ended(1)).state == "succeeded"
        print(f"/api/health: the middle one of 20 {statistics.median(taken):.4f} s, the slowest {max(taken):.4f} s")
        assert statistics.median(taken) < 0.2

    at_the_desk(tmp_path, monkeypatch, scene, {label: [one] for label, one in claude.items()})
    assert sizes == [(8064, 6048)]
