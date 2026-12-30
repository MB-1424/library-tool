"""What the program tells before anything is sent (S-20 AC-9; CLAUDE_V3 §4.9; K-143): the limits, the kinds and the
places that /api/config/public names are the ones that an upload is held to. And while one large photo is worked on, the
program still answers (R-32). Nobody waits for a time (the guard, database_world.py)."""

import asyncio
import io
import statistics
import threading
import tomllib
from itertools import product
from pathlib import Path
from time import perf_counter
from typing import Any

import pytest
from app_world import ask, client, settings_for
from database_world import BACKEND, LIMIT_S
from items_world import Page, error_of, page_on, photo
from PIL import Image

import libtool
from libtool.images import normalize
from libtool.images.crop import CropDecision, decide_crop

TOLD = {
    "version": libtool.VERSION,
    "provider": "Anthropic",
    "photo": {
        "kinds": ["JPEG", "PNG", "WEBP", "HEIF"],
        "max_bytes": 25_000_000,
        "max_pixels": 64_000_000,
        "kept_days": 30,
    },
    "places": [
        {"role": "title_page", "pages": []},
        {"role": "cover", "pages": []},
        {"role": "abstract_page", "pages": [1, 2]},
    ],
}


def _told(page: Page) -> Any:
    """As somebody without a login gets it."""
    answer = ask(page.app, "GET", "/api/config/public")
    assert answer.status_code == 200
    return answer.json()


def test_it_answers_without_a_login_and_its_version_is_the_packages(tmp_path: Path) -> None:
    with page_on(tmp_path) as page:
        assert _told(page) == TOLD
    project = tomllib.loads((BACKEND / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["version"] == libtool.VERSION


@pytest.mark.parametrize(("most_bytes", "most_pixels"), [(20_000, 480_000), (30_000, 479_999)])
def test_a_changed_limit_changes_what_it_says_and_what_is_refused(
    tmp_path: Path, most_bytes: int, most_pixels: int
) -> None:
    settings = settings_for(tmp_path)
    changed = {
        "items": settings.items.model_copy(update={"max_photo_bytes": most_bytes}),
        "images": settings.images.model_copy(update={"max_pixels": most_pixels}),
    }
    with page_on(tmp_path, **changed) as page:
        said = _told(page)["photo"]
        assert (said["max_bytes"], said["max_pixels"]) == (most_bytes, most_pixels)
        one_more = page.upload(photo().ljust(said["max_bytes"] + 1, b"\0"))
        assert error_of(one_more)[:2] == (413, "IMAGE_TOO_LARGE")
        fits = page.upload(photo().ljust(said["max_bytes"], b"\0"))  # of 600 x 800 pixels
        if said["max_pixels"] >= 600 * 800:
            assert fits.status_code == 201
        else:
            assert error_of(fits)[:2] == (422, "IMAGE_TOO_MANY_PIXELS")


def _saved(fmt: str) -> bytes:
    data = io.BytesIO()
    Image.new("RGB", (60, 80), (200, 30, 30)).save(data, fmt)
    return data.getvalue()


def test_every_kind_and_every_place_it_names_is_taken_and_no_other(tmp_path: Path) -> None:
    with page_on(tmp_path) as page:
        said = _told(page)
        taken = {kind for kind in ("JPEG", "PNG", "WEBP", "HEIF") if page.upload(photo(fmt=kind)).status_code == 201}
        assert taken == set(said["photo"]["kinds"])
        for kind in ("GIF", "TIFF", "BMP", "PDF", "AVIF"):
            assert error_of(page.upload(_saved(kind)))[:2] == (415, "IMAGE_UNSUPPORTED_TYPE"), kind
        named = {(place["role"], number) for place in said["places"] for number in place["pages"] or [None]}
        roles = ("title_page", "cover", "abstract_page", "spine", "")
        for role, number in product(roles, (None, 0, 1, 2, 3)):
            where = f"role={role}" + ("" if number is None else f"&page={number}")
            status = page.upload(photo(), where).status_code
            assert status == (201 if (role, number) in named else 422), where
        assert len(page.photos()) == len(named) == 4


def _of_48_megapixels() -> bytes:
    """As large as the largest that an iPhone takes, blank, and made in under a second."""
    data = io.BytesIO()
    Image.new("RGB", (8064, 6048), (250, 250, 250)).save(data, "HEIF", quality=50, enc_params={"preset": "ultrafast"})
    return data.getvalue()


def test_the_program_answers_while_a_photo_of_48_megapixels_is_worked_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Its thread has decoded it and holds it until the last answer has come."""
    held, answered = threading.Event(), threading.Event()
    seen: list[tuple[str, tuple[int, int]]] = []

    def holds(image: Image.Image, *more: Any) -> CropDecision:
        seen.append((threading.current_thread().name, image.size))
        held.set()
        assert answered.wait(LIMIT_S)
        return decide_crop(image, *more)

    async def run(page: Page) -> tuple[list[float], Any]:
        async with client(page.app) as http:
            asking = http.post(f"{page.item}/images?role=cover", headers=page.login, content=_of_48_megapixels())
            upload = asyncio.create_task(asking)
            try:
                assert await asyncio.to_thread(held.wait, LIMIT_S)
                taken = []
                for _ in range(20):
                    began = perf_counter()
                    assert (await http.get("/api/health")).json() == {"status": "ok"}
                    taken.append(perf_counter() - began)
                assert (await http.get(page.item, headers=page.login)).json()["photos"] == []
                assert not upload.done()
            finally:
                answered.set()
            return taken, await upload

    monkeypatch.setattr(normalize, "decide_crop", holds)
    images = settings_for(tmp_path).images.model_copy(update={"decode_timeout_s": LIMIT_S})  # held is not hanging
    with page_on(tmp_path, images=images) as page:
        taken, stored = asyncio.run(run(page))
    assert seen == [("photo", (8064, 6048))]
    assert stored.status_code == 201
    print(f"/api/health: the middle one of 20 {statistics.median(taken):.4f} s, the slowest {max(taken):.4f} s")
    assert statistics.median(taken) < 0.2
