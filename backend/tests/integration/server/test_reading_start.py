"""One click reads an item (S-22 AC-6, AC-7; CLAUDE_V3 §4.4, §4.7, §4.9, §4.12), by its address, against a Claude made
up on this machine: each photo reaches the call of its place, each part is there as soon as it is read, a start that is
refused calls nobody, and a click that is sent again is not read again."""

import asyncio
import base64
import hashlib
import threading
from collections.abc import Callable, Sequence
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
from app_world import lines
from database_world import LIMIT_S, MAY_BE, PATIENT, SHORT, Clock, held_by_another
from fake_api import RoutedAPI
from items_world import COVER, PLACES, TITLE, error_of, login_of, photo
from jobs_world import held_begin
from login_world import add_account
from readings_world import (
    COLOURS,
    COVER_ALONE,
    METADATA,
    PAGE_1,
    PAGE_2,
    TEXTS,
    TITLE_PAGE,
    Desk,
    all_wait,
    answer,
    at_once,
    at_the_desk,
    good,
    nothing_private_in,
    table,
)

from libtool.db import waiting
from libtool.extraction.service import ItemImages
from libtool.images.normalize import normalize_image
from libtool.items.items import Items, Photo, Place
from libtool.readings.claude import Claude

ONE, TWO = "a-click-of-its-own", "another-click-of-its-own"
DAY = timedelta(days=1)
FIRST_PAGE, SECOND_PAGE = PLACES[2:]
Play = Callable[..., str]


@pytest.fixture
def scene_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Play:
    return lambda scene, script=None, *busy: at_the_desk(tmp_path, monkeypatch, scene, script or good(), *busy)


def _part(component: str, page: int | None, **told: object) -> dict[str, object]:
    return {"component": component, "page": page, "outcome": None, "code": None, "result": None} | told


def _sent(api: RoutedAPI) -> dict[str, list[str]]:
    """The SHA-256 of each photo that each call sent, in its order."""
    return {
        label: [
            hashlib.sha256(base64.b64decode(block["source"]["data"])).hexdigest()
            for block in body["messages"][0]["content"]
            if block["type"] == "image"
        ]
        for label, body in api.requests
    }


def _nothing_begun(desk: Desk) -> None:
    assert (desk.api.requests, table(desk.database, "jobs"), table(desk.database, "provider_calls")) == ([], [], [])


# --- one click (AC-6) -----------------------------------------------------------------------------------------------


def test_each_photo_reaches_the_call_of_its_place_and_each_part_is_there_while_the_others_wait(scene_on: Play) -> None:
    claude = all_wait()

    async def scene(d: Desk) -> None:
        await d.puts(reversed(PLACES))  # by their places, not by their order
        before, d.clock.now = d.items.item(1), d.clock.now + 29 * DAY
        begun = await d.clicks()
        parts = [_part("metadata", None), _part("abstract", 1), _part("abstract", 2)]
        times = {"begun_at": "2027-03-30T08:00:00Z", "ended_at": None}
        running = {"id": 1, "item_id": 1, "state": "running", "code": None} | times
        assert (begun.status_code, begun.headers["location"]) == (202, "/api/jobs/1")
        assert begun.json() == running | {"parts": parts}
        # Read on day 29, its photos stay 30 days from then (D-21).
        after = d.items.item(1)
        assert (before.changed_at, after.changed_at) == ("2027-03-01T08:00:00Z", "2027-03-30T08:00:00Z")
        assert (after.state, after.photos_kept_until) == ("draft", "2027-04-29T08:00:00Z")
        await at_once(*(one.asked.wait() for one in claude.values()))  # the three run at the same time
        read: dict[str, object] = {
            "page_status": "transcribed",
            "header": None,
            "text": TEXTS[1],
            "keywords": "مفتاح_مقروء، آخر",
            "flags": [],
        }
        parts[2] |= {"outcome": "ok", "result": read}
        claude[PAGE_2].comes.set()
        assert await d.sees_final(2) == running | {"parts": parts}
        claude[TITLE_PAGE].comes.set()
        seen = (await d.sees_final(0, 2))["parts"][0]
        assert (seen["outcome"], seen["code"], seen["result"]["printed"]) == ("ok", None, METADATA)
        assert {name: seen["result"][name] for name in ("title", "author", "year", "language", "flags")} == {
            "title": "عنوان_مقروء على سطرين : دراسة_مقروءة",
            "author": "مؤلف_مقروء الأول",
            "year": "١٤٤٥هـ / ٢٠٢٤م",
            "language": "arabic",
            "flags": [],
        }
        claude[PAGE_1].comes.set()
        await d.ended(1)
        ended = await d.sees()
        assert (ended["state"], ended["code"], ended["parts"][1]["result"]["text"]) == ("succeeded", None, TEXTS[0])
        photos = {(one.role, one.page): one for one in after.photos}
        title, cover, first, second = (photos[place.role, place.page] for place in PLACES)
        assert _sent(d.api) == {
            TITLE_PAGE: [title.sha256, cover.sha256],
            PAGE_1: [first.sha256],
            PAGE_2: [second.sha256],
        }
        assert d.api.counts() == {TITLE_PAGE: 1, PAGE_1: 1, PAGE_2: 1}
        # And each part knows what it was read from, and by which job.
        assert [(row["id"], row["read_by"]) for row in table(d.database, "job_parts")] == [(1, 1), (2, 1), (3, 1)]
        of_which = {(row["job_part_id"], row["image_id"]) for row in table(d.database, "job_part_images")}
        assert of_which == {(1, title.id), (1, cover.id), (2, first.id), (3, second.id)}

    log = scene_on(scene, {label: [one] for label, one in claude.items()})
    assert {line["level"] for line in lines(log)} == {"INFO"}


@pytest.mark.parametrize(
    ("places", "calls"),
    [
        ((TITLE,), {TITLE_PAGE: 1}),
        ((COVER,), {COVER_ALONE: 1}),
        ((COVER, FIRST_PAGE), {COVER_ALONE: 1, PAGE_1: 1}),
        ((TITLE, SECOND_PAGE), {TITLE_PAGE: 1, PAGE_2: 1}),
    ],
    ids=["a title page", "a cover", "a cover and page 1", "a title page and page 2"],
)
def test_only_what_is_there_is_read(scene_on: Play, places: Sequence[Place], calls: dict[str, int]) -> None:
    async def scene(d: Desk) -> None:
        await d.puts(places)
        assert (await d.clicks()).status_code == 202
        await d.ended(1)
        seen = await d.sees()
        pages = [place.page for place in places if place.page]
        assert seen["state"] == "succeeded"
        assert [(part["component"], part["page"]) for part in seen["parts"]] == [
            ("metadata", None),
            *(("abstract", page) for page in pages),
        ]
        assert d.api.counts() == calls

    scene_on(scene, good() | {COVER_ALONE: [answer(METADATA)]})


def test_a_stored_photo_is_sent_byte_for_byte_as_the_evaluation_sends_it(scene_on: Play) -> None:
    async def scene(d: Desk) -> None:
        await d.puts()
        await d.clicks()
        await d.ended(1)
        other = RoutedAPI(good())
        images = d.items._normalizer._settings
        ready = {place: normalize_image(photo(COLOURS[place]), place.role, images) for place in PLACES}
        claude = Claude(d.settings, transport=other.transport(), environ={})
        pages = {0: ready[FIRST_PAGE], 1: ready[SECOND_PAGE]}
        await claude.service().extract(ItemImages(ready[TITLE], ready[COVER], pages))
        await claude.close()
        assert d.api.raw == other.raw
        assert len(other.raw) == 3

    scene_on(scene)


# --- what refuses a start (AC-6) ------------------------------------------------------------------------------------


async def _nothing(_: Desk) -> None:
    pass


async def _a_page_alone(d: Desk) -> None:
    await d.puts([FIRST_PAGE])


def _closed(state: str) -> Callable[[Desk], Any]:
    async def close(d: Desk) -> None:
        await d.puts()
        with d.database.writing() as connection:
            connection.execute("UPDATE items SET state = ?", (state,))

    return close


async def _a_file_gone(d: Desk) -> None:
    await d.puts()
    lost = d.items.item(1).photos[-1]
    (d.data_dir / "images" / f"{lost.file_name}.jpg").unlink()


async def _no_key(d: Desk) -> None:
    await d.puts()
    d.app.state.readings._claude.has_key = False


TOO_FEW = (422, "ITEM_INCOMPLETE", "the item needs a photo of its title page or of its cover")
# What is wrong; the answer; its stage.
REFUSED: dict[str, tuple[Callable[[Desk], Any], tuple[int, str, str], str]] = {
    "no photo": (_nothing, TOO_FEW, "extract"),
    "an abstract page alone": (_a_page_alone, TOO_FEW, "extract"),
    "a saved item": (
        _closed("saved"),
        (409, "ITEM_CLOSED", "the item is saved; only a draft can be changed"),
        "extract",
    ),
    "an item given up": (
        _closed("discarded"),
        (409, "ITEM_CLOSED", "the item is discarded; only a draft can be changed"),
        "extract",
    ),
    "a photo's file gone": (_a_file_gone, (404, "NOT_FOUND", "the photo's file is not there"), "request"),
    "no key": (_no_key, (503, "PROVIDER_AUTH", "PROVIDER_API_KEY is not set, and reading photos needs it"), "extract"),
}


@pytest.mark.parametrize("what", REFUSED)
def test_a_start_that_is_refused_says_why_and_calls_nobody(scene_on: Play, what: str) -> None:
    spoils, refusal, stage = REFUSED[what]
    told: list[str] = []

    async def scene(d: Desk) -> None:
        await spoils(d)
        d.clock.now += timedelta(hours=1)
        before = d.items.item(1)
        refused = await d.clicks()
        assert error_of(refused) == refusal
        error = refused.json()["error"]
        assert (error["stage"], error["retryable"], "location" in refused.headers) == (stage, False, False)
        assert d.items.item(1) == before  # which is no change of it
        _nothing_begun(d)
        nothing_private_in(d, refused.text)
        told.append(error["ref"])

    [line] = [line for line in lines(scene_on(scene)) if line["event"] == "a request was refused"]
    assert line["fields"] == {"ref": told[0], "code": refusal[1], "detail": refusal[2]}
    assert line["level"] == ("ERROR" if refusal[0] >= 500 else "INFO")


def test_an_item_that_nobody_has_is_not_found(scene_on: Play) -> None:
    async def scene(d: Desk) -> None:
        assert error_of(await d.clicks(item=77)) == (404, "NOT_FOUND", "there is no such item")
        _nothing_begun(d)

    scene_on(scene)


@pytest.mark.parametrize(
    ("headers", "rule"),
    [
        ({}, "missing"),
        ({"Idempotency-Key": "x" * 15}, "string_pattern_mismatch"),
        ({"Idempotency-Key": "x" * 65}, "string_pattern_mismatch"),
        ({"Idempotency-Key": "sixteen and more, with spaces"}, "string_pattern_mismatch"),
    ],
    ids=["none", "too short", "too long", "other characters"],
)
def test_a_start_needs_a_key_of_its_click(scene_on: Play, headers: dict[str, str], rule: str) -> None:
    async def scene(d: Desk) -> None:
        await d.puts([TITLE])
        refused = await d.ask("POST", "/api/items/1/extractions", **headers)
        assert error_of(refused) == (422, "REQUEST_INVALID", f"header.Idempotency-Key: {rule}")
        _nothing_begun(d)

    scene_on(scene)


def test_a_third_item_is_refused_while_two_are_read_and_read_once_one_of_them_is_done(scene_on: Play) -> None:
    claude = [all_wait()[TITLE_PAGE] for _ in range(3)]

    async def scene(d: Desk) -> None:
        for item in (1, d.items.begin(1, d.clock.now), d.items.begin(1, d.clock.now)):
            await d.puts([TITLE], item)
        assert [(await d.clicks(item=item)).status_code for item in (1, 2)] == [202, 202]
        await claude[1].asked.wait()
        before, refused = d.items.item(3), await d.clicks(item=3)
        full = "2 items are being read; begin when one of them is done"
        assert error_of(refused) == (429, "JOBS_LIMIT_REACHED", full)
        assert refused.json()["error"] | {"ref": "", "detail": ""} == {
            **{"code": "JOBS_LIMIT_REACHED", "stage": "extract", "retryable": True},
            **{"ref": "", "detail": ""},
        }
        assert (len(d.api.requests), len(table(d.database, "jobs")), d.items.item(3)) == (2, 2, before)
        claude[0].comes.set()
        claude[1].comes.set()
        await at_once(d.ended(1), d.ended(2))
        assert (await d.clicks(item=3)).headers["location"] == "/api/jobs/3"
        claude[2].comes.set()
        await d.ended(3)
        assert [row["job_id"] for row in await d.attempts(3)] == [1, 2, 3]  # each attempt with its own job

    scene_on(scene, {TITLE_PAGE: claude})


def test_a_photo_that_another_program_holds_is_waited_for_and_then_told(
    scene_on: Play, monkeypatch: pytest.MonkeyPatch
) -> None:
    """As on Windows, until the answer has come. The time of the wait is the test's own."""

    async def scene(d: Desk) -> None:
        await d.puts()
        assert d.login
        last = d.items.item(1).photos[-1].file_name
        real, waited = Path.read_bytes, Clock(monkeypatch)

        def held(path: Path) -> bytes:
            if path.name.startswith(last):
                raise PermissionError(13, "synthetic")
            return real(path)

        monkeypatch.setattr(waiting, "ON_WINDOWS", True)
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(Path, "read_bytes", held)
            refused = await d.clicks(ONE)
        detail = f"the photo's file cannot be read now (PermissionError: {MAY_BE})"
        assert error_of(refused) == (503, "IMAGE_IN_USE", detail)
        assert (refused.json()["error"]["stage"], refused.json()["error"]["retryable"]) == ("extract", True)
        assert 60 <= waited.now < 61  # as long as a write may wait
        _nothing_begun(d)
        assert (await d.clicks(ONE)).status_code == 202  # the same click, sent again, is read now

    scene_on(scene)


def test_a_photo_that_a_program_really_holds_is_told_or_read(scene_on: Play) -> None:
    """Only Windows refuses it: there the start says so, and begins once the file is free."""

    async def scene(d: Desk) -> None:
        await d.puts([TITLE])
        let_go = held_by_another(d.data_dir / "images" / f"{d.items.item(1).photos[0].file_name}.jpg", "open")
        first = await d.clicks(ONE)
        let_go()
        if waiting.ON_WINDOWS:
            assert error_of(first)[:2] == (503, "IMAGE_IN_USE")
            _nothing_begun(d)
            first = await d.clicks(ONE)
        assert first.status_code == 202
        assert (await d.ended(1)).state == "succeeded"

    scene_on(scene, None, SHORT)


# --- a click is read once (AC-7) ------------------------------------------------------------------------------------


@pytest.mark.parametrize("keys", ["one key", "a key each"])
def test_of_twenty_starts_at_once_one_reads_and_the_others_are_told_its_number(scene_on: Play, keys: str) -> None:
    claude = all_wait()

    async def scene(d: Desk) -> None:
        await d.puts()
        assert d.login
        answers = await at_once(*(d.clicks(ONE if keys == "one key" else None) for _ in range(20)))
        again = 200 if keys == "one key" else 409
        assert sorted(answer.status_code for answer in answers) == sorted([202, *[again] * 19])
        assert {answer.headers["location"] for answer in answers} == {"/api/jobs/1"}
        if keys == "one key":
            assert {answer.json()["id"] for answer in answers} == {1}
        else:
            busy = (409, "EXTRACTION_IN_PROGRESS", "the item is being read already")
            assert {error_of(answer) for answer in answers if answer.status_code == 409} == {busy}
        for one in claude.values():
            one.comes.set()
        assert (await d.ended(1)).state == "succeeded"
        assert len(table(d.database, "jobs")) == 1
        assert d.api.counts() == {TITLE_PAGE: 1, PAGE_1: 1, PAGE_2: 1}
        assert len(await d.attempts(3)) == 3

    scene_on(scene, {label: [one] for label, one in claude.items()})


@pytest.mark.parametrize("since", ["nothing", "a photo was replaced", "the item was given up", "the key is gone"])
def test_a_click_that_is_sent_again_after_the_end_shows_the_same_job(scene_on: Play, since: str) -> None:
    async def scene(d: Desk) -> None:
        await d.puts()
        await d.clicks(ONE)
        await d.ended(1)
        ended = await d.sees()
        if since == "a photo was replaced":
            await d.puts([TITLE])
        elif since == "the item was given up":
            assert (await d.ask("POST", "/api/items/1/discard")).status_code == 200
        elif since == "the key is gone":
            d.app.state.readings._claude.has_key = False
        before = d.items.item(1)
        again = await d.clicks(ONE)
        assert (again.status_code, again.headers["location"], again.json()) == (200, "/api/jobs/1", ended)
        assert (sum(d.api.counts().values()), d.items.item(1)) == (3, before)

    scene_on(scene)


def test_a_key_belongs_to_one_item_and_to_one_account(scene_on: Play) -> None:
    async def scene(d: Desk) -> None:
        other = d.items.begin(1, d.clock.now)
        await d.puts([TITLE])
        await d.puts([TITLE], other)
        await d.clicks(ONE)
        mismatch = (422, "IDEMPOTENCY_MISMATCH", "this key began the reading of another item")
        for _ in ("while it is read", "after its end"):
            refused = await d.clicks(ONE, other)
            assert error_of(refused) == mismatch
            assert (refused.json()["error"]["stage"], "location" in refused.headers) == ("extract", False)
            await d.ended(1)
        assert (len(d.api.requests), len(table(d.database, "jobs"))) == (1, 1)
        d.login = login_of(d.database, add_account(d.database, "synthetic.other", "synthetic"), d.clock.now)
        assert (await d.clicks(ONE, other)).headers["location"] == "/api/jobs/2"  # two accounts may pick the same one
        await d.ended(2)

    scene_on(scene, {TITLE_PAGE: [answer(METADATA), answer(METADATA)]})


def test_an_item_that_is_given_up_just_before_its_reading_begins_is_not_read(
    scene_on: Play, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The start has looked at the item and has its photos in memory; the discard comes, then the start goes on."""
    looked, go_on, real = threading.Event(), threading.Event(), Items.picture

    def picture(*arguments: Any, **how: Any) -> bytes:
        jpeg = real(*arguments, **how)
        looked.set()
        go_on.wait(LIMIT_S)
        return jpeg

    async def scene(d: Desk) -> None:
        await d.puts([TITLE])
        monkeypatch.setattr(Items, "picture", picture)
        starting = asyncio.ensure_future(d.clicks())
        await asyncio.to_thread(looked.wait, LIMIT_S)
        assert (await d.ask("POST", "/api/items/1/discard")).status_code == 200
        go_on.set()
        gone = (409, "ITEM_CLOSED", "the item is discarded; only a draft can be changed")
        assert error_of(await starting) == gone
        _nothing_begun(d)

    scene_on(scene)


def test_an_item_that_is_given_up_just_after_its_reading_began_is_cancelled(
    scene_on: Play, monkeypatch: pytest.MonkeyPatch
) -> None:
    there, go_on = held_begin(monkeypatch)
    claude = all_wait()  # which never answers

    async def scene(d: Desk) -> None:
        await d.puts()
        starting = asyncio.ensure_future(d.clicks())
        await asyncio.to_thread(there.wait, LIMIT_S)
        giving_up = asyncio.ensure_future(d.ask("POST", "/api/items/1/discard"))
        while d.items.item(1).state == "draft":
            await asyncio.sleep(0)
        go_on.set()
        assert ((await giving_up).status_code, (await starting).status_code) == (200, 202)
        cut = ("failed", "JOB_CANCELLED")
        assert d.job(1) == ("cancelled", "JOB_CANCELLED", [cut] * 3)
        # An attempt that had begun is cut off, whether its request had gone out by then or not, and the log says so.
        while len(rows := table(d.database, "provider_calls")) < len(d.api.requests):
            await asyncio.sleep(0)
        assert {row["outcome"] for row in rows} <= {"cancelled"}

    scene_on(scene, {label: [one] for label, one in claude.items()})


def test_a_photo_that_is_replaced_while_it_is_read_leaves_what_was_read_with_the_older_one(scene_on: Play) -> None:
    claude = all_wait()

    async def scene(d: Desk) -> None:
        await d.puts()
        await d.clicks()
        await claude[TITLE_PAGE].asked.wait()
        before: list[Photo] = d.items.item(1).photos
        await d.puts([TITLE])
        for one in claude.values():
            one.comes.set()
        assert (await d.ended(1)).state == "succeeded"
        read_from = {row["image_id"] for row in table(d.database, "job_part_images")}
        assert read_from == {one.id for one in before}
        assert read_from - {one.id for one in d.items.item(1).photos} == {1}

    scene_on(scene, {label: [one] for label, one in claude.items()}, PATIENT)
