"""The routes of an item and its photos (S-20 AC-7; CLAUDE_V3 §4.9, §4.12), asked as the program's own page would: what
each one answers, both pictures byte for byte, and every refusal with its code, its reference and its log line."""

import asyncio
import errno
import io
from pathlib import Path
from typing import Any

import pytest
from app_world import OWN, lines, log_of, settings_for
from database_world import MAY_BE, Clock
from items_world import BLUE, GREEN, RED, Page, error_of, files_in, page_on, photo
from login_world import MINUTE, rows
from PIL import Image

from libtool.db import waiting
from libtool.images import normalize
from libtool.images.errors import ImageError, ImageErrorCode
from libtool.items.store import PhotoFiles

AT = "2027-03-01T08:00:00Z"  # the clock's first time
PICTURE = {
    "content-type": "image/jpeg",
    "cache-control": "private, no-store",
    "x-content-type-options": "nosniff",
    "content-security-policy": "default-src 'self'; frame-ancestors 'none'",
}
# Of an item without photos (D-21), which nobody has read yet.
BARE = {"photos_kept_until": None, "photos_deleted_at": None, "newest_job_id": None}
NO_ITEM, NO_PHOTO = (404, "NOT_FOUND", "there is no such item"), (404, "NOT_FOUND", "the item has no such photo")


def _on_the_disk(page: Page, data_dir: Path, photo_id: int) -> tuple[bytes, bytes]:
    [(name,)] = rows(page.database, "SELECT file_name FROM item_images WHERE id = ?", (photo_id,))
    folder = data_dir / "images"
    return (folder / f"{name}.jpg").read_bytes(), (folder / f"{name}-small.jpg").read_bytes()


def _pictures(page: Page, photo_id: int) -> tuple[Any, Any]:
    full, small = (page.ask("GET", f"{page.item}/images/{photo_id}/{which}") for which in ("full", "thumb"))
    return full, small


def test_a_photo_goes_in_and_comes_out_again_upright_in_both_sizes(tmp_path: Path) -> None:
    kinds = {
        "role=title_page": "HEIF",
        "role=cover": "PNG",
        "role=abstract_page&page=2": "WEBP",
        "role=abstract_page&page=1": "MPO",
    }
    with page_on(tmp_path) as page:
        made = page.ask("POST", "/api/items")
        empty = {"id": 2, "state": "draft", "created_at": AT, "changed_at": AT, "photos": []} | BARE
        assert (made.status_code, made.json()) == (201, empty)
        page.clock.now += MINUTE
        stored = []
        for number, (place, fmt) in enumerate(kinds.items(), start=1):
            answer = page.upload(photo(GREEN, fmt), place, headers={"Content-Type": "text/plain"})  # nobody reads it
            role, _, page_number = place.removeprefix("role=").partition("&page=")
            where = {"id": number, "role": role, "page": int(page_number) if page_number else None}
            size = {"width": 600, "height": 800, "stored_at": "2027-03-01T08:01:00Z"}
            assert (answer.status_code, answer.json()) == (201, where | size)
            stored.append(answer.json())
        item = page.ask("GET", page.item).json()
        days = {"photos_kept_until": "2027-03-31T08:01:00Z"}  # 30 from the last change
        assert item == empty | {"id": 1, "changed_at": "2027-03-01T08:01:00Z", "photos": stored} | days
        for one in stored:
            answers = _pictures(page, one["id"])
            assert tuple(answer.content for answer in answers) == _on_the_disk(page, tmp_path, one["id"])
            for answer, size_shown in zip(answers, ((600, 800), (360, 480)), strict=True):
                assert answer.status_code == 200 and PICTURE.items() <= dict(answer.headers).items()
                with Image.open(io.BytesIO(answer.content)) as picture:
                    assert picture.size == size_shown
                    top = picture.convert("RGB").getpixel((size_shown[0] // 2, size_shown[1] // 8))
                    assert isinstance(top, tuple) and top[1] == max(top)  # green, so it is upright
        assert page.ask("GET", "/api/items/2").json() == empty  # another item has none of it
        assert error_of(page.ask("GET", "/api/items/2/images/1/full")) == NO_PHOTO


def test_a_photo_is_replaced_and_removed_and_a_draft_is_discarded(tmp_path: Path) -> None:
    with page_on(tmp_path) as page:
        page.upload(photo(RED))
        page.upload(photo(BLUE), "role=cover")
        page.upload(photo(GREEN))
        assert [one["id"] for one in page.photos()] == [2, 3]
        assert [error_of(answer) for answer in _pictures(page, 1)] == [NO_PHOTO] * 2
        page.clock.now += MINUTE
        left = page.ask("DELETE", f"{page.item}/images/3")
        assert (left.status_code, [one["id"] for one in left.json()["photos"]]) == (200, [2])
        assert left.json()["changed_at"] == "2027-03-01T08:01:00Z"
        assert len(files_in(tmp_path)) == 2
        for address in (f"{page.item}/images/3", f"{page.item}/images/9", "/api/items/9/images/2"):
            assert error_of(page.ask("DELETE", address)) == (NO_ITEM if "/9/" in address else NO_PHOTO)
        page.clock.now += MINUTE
        gone = page.ask("POST", f"{page.item}/discard")
        discarded = {
            "id": 1,
            "state": "discarded",
            "created_at": AT,
            "changed_at": "2027-03-01T08:02:00Z",
            "photos": [],
        } | BARE
        assert (gone.status_code, gone.json()) == (200, discarded)
        assert files_in(tmp_path) == set()
        assert [error_of(answer) for answer in _pictures(page, 2)] == [NO_PHOTO] * 2
        closed = (409, "ITEM_CLOSED", "the item is discarded; only a draft can be changed")
        again = page.ask("POST", f"{page.item}/discard"), page.ask("DELETE", f"{page.item}/images/2")
        assert [error_of(answer) for answer in (*again, page.upload(photo()))] == [closed] * 3
        assert page.ask("GET", page.item).json() == discarded
        kept = rows(page.database, "SELECT count(*) FROM item_images WHERE purged_at IS NOT NULL AND sha256 <> ''")
        assert kept == [(3,)]  # what the photos were stays (D-21)


def _gif() -> bytes:
    data = io.BytesIO()
    Image.new("RGB", (60, 80), RED).save(data, "GIF")
    return data.getvalue()


GOOD, NOT_A_PAGE = "role=cover", (422, "REQUEST_INVALID", "query.page: not_allowed")
NOT_A_KIND = (415, "IMAGE_UNSUPPORTED_TYPE", "not a JPEG, PNG, WEBP or HEIC file")
SMALL_LIMITS = {"max_photo_bytes": 20_000, "max_pixels": 480_000}  # of the settings; `photo()` has these pixels
REFUSED: dict[str, tuple[bytes, str, tuple[int, str, str]]] = {
    "a text file": ("نص synthetic".encode(), GOOD, NOT_A_KIND),
    "an empty file": (b"", GOOD, NOT_A_KIND),
    "a GIF": (_gif(), GOOD, NOT_A_KIND),
    "a cut-off JPEG": (photo()[:2000], GOOD, (422, "IMAGE_UNREADABLE", "the image data could not be decoded")),
    "too many pixels": (
        photo().replace(b"\x02\x58\x03\x20", b"\x02\x58\x03\x21"),  # in the JPEG's own header: 801 pixels wide
        GOOD,
        (422, "IMAGE_TOO_MANY_PIXELS", "801x600 is 480,600 pixels, above 480,000"),
    ),
    "too large": (bytes(20_001), GOOD, (413, "IMAGE_TOO_LARGE", "the photo is larger than 20,000 bytes")),
    "a role that nobody has": (photo(), "role=back", (422, "REQUEST_INVALID", "query.role: enum")),
    "no role": (photo(), "", (422, "REQUEST_INVALID", "query.role: missing")),
    "a third abstract page": (photo(), "role=abstract_page&page=3", NOT_A_PAGE),
    "an abstract page without its number": (photo(), "role=abstract_page", NOT_A_PAGE),
    "a cover with a number": (photo(), "role=cover&page=1", NOT_A_PAGE),
    "a page in words": (photo(), "role=abstract_page&page=one", (422, "REQUEST_INVALID", "query.page: int_parsing")),
}


@pytest.mark.parametrize("what", REFUSED)
def test_what_is_refused_says_why_and_leaves_the_place_as_it_was(tmp_path: Path, what: str) -> None:
    data, place, refusal = REFUSED[what]
    settings = settings_for(tmp_path)
    limits = {
        "items": settings.items.model_copy(update={"max_photo_bytes": SMALL_LIMITS["max_photo_bytes"]}),
        "images": settings.images.model_copy(update={"max_pixels": SMALL_LIMITS["max_pixels"]}),
    }
    with log_of(settings) as console, page_on(tmp_path, **limits) as page:
        assert page.upload(photo(), GOOD).status_code == 201
        before, files = page.photos(), files_in(tmp_path)
        console.truncate(0)
        console.seek(0)
        answer = page.upload(data, place)
        told = lines(console.getvalue())
        assert (page.photos(), files_in(tmp_path)) == (before, files)
    assert error_of(answer) == refusal
    status, code, detail = refusal
    stage = "request" if code == "REQUEST_INVALID" else "upload"
    assert (answer.json()["error"]["stage"], answer.json()["error"]["retryable"]) == (stage, False)
    ref = answer.headers["x-request-id"]
    assert [line["fields"]["ref"] for line in told] == [ref] * len(told)
    assert told[-1]["fields"]["status"] == status
    if stage == "upload":
        assert (told[0]["level"], told[0]["event"]) == ("INFO", "a request was refused")
        assert told[0]["fields"] == {"ref": ref, "code": code, "detail": detail}


def test_an_item_that_nobody_has_and_a_number_that_none_can_have(tmp_path: Path) -> None:
    with page_on(tmp_path) as page:
        for method, path in (
            ("GET", ""),
            ("POST", "/discard"),
            ("POST", "/images?role=cover"),
            ("DELETE", "/images/1"),
        ):
            assert error_of(page.ask(method, f"/api/items/9{path}", content=photo())) == NO_ITEM, path
            for number, rule in (("0", "greater_than_equal"), (str(2**63), "less_than_equal"), ("x", "int_parsing")):
                answer = page.ask(method, f"/api/items/{number}{path}")
                assert error_of(answer) == (422, "REQUEST_INVALID", f"path.item_id: {rule}"), (path, number)
        for which in ("thumb", "full"):
            assert error_of(page.ask("GET", f"/api/items/9/images/1/{which}")) == NO_PHOTO
        assert files_in(tmp_path) == set()


FAILS = {
    ImageErrorCode.DECODE_TIMEOUT: (422, "INFO"),
    ImageErrorCode.DECODER_STUCK: (503, "ERROR"),  # no fault of the photo: somebody has to look
}


@pytest.mark.parametrize("code", FAILS)
def test_a_photo_that_is_not_made_ready_is_told_by_its_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, code: ImageErrorCode
) -> None:
    def fails(*_: object) -> None:
        raise ImageError(code, "synthetic")

    monkeypatch.setattr(normalize, "normalize_image", fails)
    status, level = FAILS[code]
    with log_of(settings_for(tmp_path)) as console, page_on(tmp_path) as page:
        assert error_of(page.upload(photo())) == (status, code, "synthetic")
        assert lines(console.getvalue())[-2]["level"] == level


def test_a_full_disk_is_told_and_the_next_upload_works(tmp_path: Path) -> None:
    def full(*_: object) -> None:
        raise OSError(errno.ENOSPC, f"synthetic {tmp_path}")

    detail = "the photo's files cannot be written (OSError ENOSPC)"
    with log_of(settings_for(tmp_path)) as console, page_on(tmp_path) as page:
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(PhotoFiles, "write", full)
            answer = page.upload(photo())
        assert error_of(answer) == (500, "IMAGE_NOT_STORED", detail)
        why = lines(console.getvalue())[-2]
        assert (why["level"], why["fields"]["code"], why["fields"]["detail"]) == ("ERROR", "IMAGE_NOT_STORED", detail)
        assert (page.photos(), page.upload(photo()).status_code) == ([], 201)


def test_a_photo_whose_file_is_lost_is_told_and_not_a_fault(tmp_path: Path) -> None:
    with page_on(tmp_path) as page:
        page.upload(photo())
        for path in (tmp_path / "images").iterdir():
            path.unlink()
        lost = (404, "NOT_FOUND", "the photo's file is not there")
        assert [error_of(answer) for answer in _pictures(page, 1)] == [lost] * 2


def test_a_photo_that_another_program_holds_is_told_as_something_to_try_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """As on Windows, until the answer has come. The time is the test's own."""
    real, waited = Path.read_bytes, Clock(monkeypatch)

    def held(path: Path) -> bytes:
        if path.suffix == ".jpg":
            raise PermissionError(13, f"synthetic {tmp_path}")
        return real(path)

    monkeypatch.setattr(waiting, "ON_WINDOWS", True)
    detail = f"the photo's file cannot be read now (PermissionError: {MAY_BE})"
    with log_of(settings_for(tmp_path)) as console, page_on(tmp_path) as page:
        page.upload(photo())
        whole = _on_the_disk(page, tmp_path, 1)
        for which, bytes_of_it in zip(("full", "thumb"), whole, strict=True):
            began = waited.now
            with pytest.MonkeyPatch.context() as patch:
                patch.setattr(Path, "read_bytes", held)
                answer = page.ask("GET", f"{page.item}/images/1/{which}")
            assert 5 <= waited.now - began < 5.5
            assert error_of(answer) == (503, "IMAGE_IN_USE", detail)
            assert (answer.json()["error"]["stage"], answer.json()["error"]["retryable"]) == ("view", True)
            why = lines(console.getvalue())[-2]
            assert (why["level"], why["fields"]["code"], why["fields"]["detail"]) == ("ERROR", "IMAGE_IN_USE", detail)
            assert page.ask("GET", f"{page.item}/images/1/{which}").content == bytes_of_it


def test_a_photo_that_cannot_be_read_though_nobody_holds_it_stays_a_fault(tmp_path: Path) -> None:
    def broken(_: Path) -> bytes:
        raise OSError(errno.EIO, f"synthetic {tmp_path}")

    with page_on(tmp_path) as page:
        page.upload(photo())
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(Path, "read_bytes", broken)
            assert error_of(page.ask("GET", f"{page.item}/images/1/full")) == (500, "INTERNAL", None)


def test_a_photo_that_is_replaced_while_it_is_sent_arrives_whole_and_its_files_go(tmp_path: Path) -> None:
    """On Windows a file that somebody has open cannot be deleted, so no file may be open while a picture is sent."""
    with page_on(tmp_path) as page:
        page.upload(photo(RED))
        before, old_files = _on_the_disk(page, tmp_path, 1), files_in(tmp_path)
        assert page.ask("GET", f"{page.item}/images/1/full").content == before[0]
        sent = _replaced_during(page, f"{page.item}/images/1/full")
        assert sent == before[0]
        assert not files_in(tmp_path) & old_files
        assert rows(page.database, "SELECT id, purged_at IS NOT NULL FROM item_images ORDER BY id") == [(1, 1), (2, 0)]


def _replaced_during(page: Page, path: str) -> bytes:
    """What a browser gets that has the answer's beginning when another photo takes the place, and then the rest."""
    parts: list[bytes] = []

    async def receive() -> dict[str, Any]:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: Any) -> None:
        if message["type"] == "http.response.start":
            assert message["status"] == 200
            answer = await asyncio.to_thread(page.upload, photo(GREEN))
            assert answer.status_code == 201
        else:
            parts.append(message["body"])

    named = [(b"host", OWN.encode()), (b"cookie", page.login["Cookie"].encode())]
    scope = {"type": "http", "method": "GET", "path": path, "headers": named, "query_string": b""}
    asyncio.run(page.app(scope, receive, send))
    return b"".join(parts)
