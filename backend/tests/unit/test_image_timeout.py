"""The decode timeout (S-09 AC-6): work that hangs ends as IMAGE_DECODE_TIMEOUT at `decode_timeout_s`, with one log
record, while the event loop stays free; work within it returns its result.

The test sets the event loop's clock itself and checks the order of events, never how fast the machine was: counting a
10 ms timer against a real 0.2 s failed on a busy Windows runner that took that long to start the thread. The clock
moves only when it is known what the photo's thread has said by then: a jump beside a running one failed on Linux.
"""

import asyncio
import io
import logging
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from PIL import Image

from libtool.images import normalize
from libtool.images.errors import ImageError, ImageErrorCode
from libtool.images.normalize import ImageRole, NormalizedImage, normalize_image_async
from libtool.settings import ImageSettings, load_settings

SETTINGS = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).images
LOGGER = "libtool.images.normalize"
pytestmark = pytest.mark.usefixtures("threads_that_pause")


async def _hung_upload(monkeypatch: pytest.MonkeyPatch) -> tuple[ImageErrorCode, float]:
    """One upload whose decode hangs, on a clock set here: the error it ends with, and the real seconds it all took."""
    loop, hanging, now = asyncio.get_running_loop(), asyncio.Event(), 0.0
    release, ended = threading.Event(), threading.Event()

    def stuck(data: bytes, role: ImageRole, settings: ImageSettings) -> None:
        loop.call_soon_threadsafe(hanging.set)  # only a free loop can act on this while the work hangs
        release.wait(30)  # a decode that hangs; only a fault waits this long, since the end below releases it
        ended.set()

    monkeypatch.setattr(normalize, "normalize_image", stuck)
    monkeypatch.setattr(loop, "time", lambda: now)  # from here on time passes only where `now` is set
    settings = SETTINGS.model_copy(update={"decode_timeout_s": 0.2})
    started = time.perf_counter()
    upload = asyncio.create_task(normalize_image_async(b"synthetic", ImageRole.COVER, settings))
    try:
        await asyncio.wait({upload, asyncio.create_task(hanging.wait())}, return_when=asyncio.FIRST_COMPLETED)
        assert hanging.is_set()
        assert not ended.is_set()  # the loop answered while the work hung (R-32)
        now = 0.18
        for _ in range(10):  # turns of the loop, not time: enough for a timeout that is due to end the upload
            await asyncio.sleep(0)
        assert not upload.done()
        now = 0.2
        with pytest.raises(ImageError) as caught:
            await upload
        assert not ended.is_set()  # it did not wait for the thread, which cannot be stopped
        return caught.value.code, time.perf_counter() - started
    finally:
        release.set()  # so the event loop can close its thread pool


@pytest.mark.parametrize("thread_start_s", [0.0, 0.3])  # 0.3: a busy machine, slower to start than the whole timeout
def test_hung_work_ends_at_the_timeout_with_one_log_record_while_the_loop_is_free(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture, thread_start_s: float
) -> None:
    start = threading.Thread.start

    def slow_start(thread: threading.Thread) -> None:
        time.sleep(thread_start_s)
        start(thread)

    monkeypatch.setattr(threading.Thread, "start", slow_start)
    with caplog.at_level(logging.WARNING, logger=LOGGER):
        code, _ = asyncio.run(_hung_upload(monkeypatch))
    assert code is ImageErrorCode.DECODE_TIMEOUT
    records = [record for record in caplog.records if record.name == LOGGER]
    assert len(records) == 1
    assert records[0].levelno == logging.WARNING
    fields = vars(records[0])  # the record's `extra` fields, which LogRecord does not declare
    assert (fields["role"], fields["source_bytes"], fields["timeout_s"]) == ("cover", 9, 0.2)


def test_the_function_never_pauses_the_loop_itself(monkeypatch: pytest.MonkeyPatch) -> None:
    """A pause in the code shows in every try and a busy machine's does not, so the shortest of five counts."""
    assert min(asyncio.run(_hung_upload(monkeypatch))[1] for _ in range(5)) < 0.5


def test_a_photo_needs_no_thread_of_the_shared_pool(monkeypatch: pytest.MonkeyPatch) -> None:
    """I-92: while all of the pool's threads were taken, a good photo's time ran out before anyone had opened it. Here
    its whole time passes before its own thread begins, and none once it has begun."""
    held: list[threading.Thread] = []
    start = threading.Thread.start

    def not_the_photos(thread: threading.Thread) -> None:
        held.append(thread) if thread.name == "photo" else start(thread)

    async def while_the_pool_is_busy() -> object:
        loop, now, release = asyncio.get_running_loop(), 0.0, threading.Event()
        loop.set_default_executor(ThreadPoolExecutor(1))
        taken = loop.run_in_executor(None, release.wait, 30)
        monkeypatch.setattr(loop, "time", lambda: now)
        photo = asyncio.create_task(normalize_image_async(b"good", ImageRole.COVER, SETTINGS))
        try:
            for now in (0.0, SETTINGS.decode_timeout_s):  # noqa: B007 - the loop's clock reads it
                for _ in range(10):  # turns enough to ask for a thread, and then for a timeout that is due
                    await asyncio.sleep(0)
            assert held or photo.done()  # it has a thread of its own, or it now waits for one of the pool's
            for thread in held:
                start(thread)
            return await photo
        finally:
            release.set()
            await taken

    monkeypatch.setattr(threading.Thread, "start", not_the_photos)
    monkeypatch.setattr(normalize, "normalize_image", lambda data, *_: data)
    assert asyncio.run(while_the_pool_is_busy()) == b"good"


def test_work_within_the_timeout_returns_its_result() -> None:
    buffer = io.BytesIO()
    Image.new("RGB", (640, 480), (200, 30, 30)).save(buffer, "JPEG")
    result = asyncio.run(normalize_image_async(buffer.getvalue(), ImageRole.TITLE_PAGE, SETTINGS))
    assert isinstance(result, NormalizedImage)
    assert (result.image.width, result.image.height) == (640, 480)
