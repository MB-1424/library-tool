"""The decode timeout (S-09 AC-6): work slower than `decode_timeout_s` ends as IMAGE_DECODE_TIMEOUT within the timeout,
with one log record, while the event loop stays free; work within it returns its result."""

import asyncio
import io
import logging
import threading
import time
from pathlib import Path

import pytest
from PIL import Image

from libtool.images import normalize
from libtool.images.errors import ImageError, ImageErrorCode
from libtool.images.normalize import ImageRole, NormalizedImage, normalize_image_async
from libtool.settings import ImageSettings, load_settings

SETTINGS = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).images
LOGGER = "libtool.images.normalize"


def test_slow_work_times_out_within_the_timeout_with_one_log_record(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    release = threading.Event()

    def stuck(data: bytes, role: ImageRole, settings: ImageSettings) -> None:
        release.wait(10)  # a decode that hangs; released below so the event loop can close its thread pool

    monkeypatch.setattr(normalize, "normalize_image", stuck)
    settings = SETTINGS.model_copy(update={"decode_timeout_s": 0.2})

    async def attempt() -> tuple[ImageErrorCode, float, float]:
        started = time.perf_counter()
        ticks = 0.0

        async def ticker() -> None:  # proves the event loop keeps running during the wait (R-32)
            nonlocal ticks
            while True:
                await asyncio.sleep(0.01)
                ticks += 1

        task = asyncio.create_task(ticker())
        with pytest.raises(ImageError) as caught:
            await normalize_image_async(b"synthetic", ImageRole.COVER, settings)
        elapsed = time.perf_counter() - started
        task.cancel()
        release.set()
        return caught.value.code, elapsed, ticks

    with caplog.at_level(logging.WARNING, logger=LOGGER):
        code, elapsed, ticks = asyncio.run(attempt())
    assert code is ImageErrorCode.DECODE_TIMEOUT
    assert 0.2 <= elapsed < 1.0
    assert ticks >= 5
    records = [record for record in caplog.records if record.name == LOGGER]
    assert len(records) == 1
    assert records[0].levelno == logging.WARNING
    fields = vars(records[0])  # the record's `extra` fields, which LogRecord does not declare
    assert (fields["role"], fields["source_bytes"], fields["timeout_s"]) == ("cover", 9, 0.2)


def test_work_within_the_timeout_returns_its_result() -> None:
    buffer = io.BytesIO()
    Image.new("RGB", (640, 480), (200, 30, 30)).save(buffer, "JPEG")
    result = asyncio.run(normalize_image_async(buffer.getvalue(), ImageRole.TITLE_PAGE, SETTINGS))
    assert isinstance(result, NormalizedImage)
    assert (result.image.width, result.image.height) == (640, 480)
