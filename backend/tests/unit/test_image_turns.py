"""One photo at a time (S-20 AC-5; I-92; CLAUDE_V3 §4.4): each has its turn and its 20 seconds, counted from the moment
its thread takes it. The photos are words, and a test says when each one's work ends.

The guard for tests that wait (decision 3 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r68]): time passes only where a test sets
the event loop's clock, each wait is for a word from a photo's thread, and what counts is the order of the words."""

import asyncio
import gc
import threading
from collections.abc import Awaitable, Callable, Coroutine
from pathlib import Path

import pytest

from libtool.images import normalize
from libtool.images.errors import ImageError, ImageErrorCode
from libtool.images.normalize import ImageRole, Normalizer
from libtool.settings import ImageSettings, load_settings

SETTINGS = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).images
PHOTOS = [b"photo %d" % number for number in range(8)]
BAD = PHOTOS[3]  # its work ends with a refusal
LIMIT_S = 30.0  # only ends a test that would hang
pytestmark = pytest.mark.usefixtures("threads_that_pause")


class Work:
    """In the place of `normalize_image`: it says when it begins with a photo, and ends when the test says so."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.now = 0.0
        self.began: list[bytes] = []
        self.most_at_once = 0
        self._at_once, self._count = 0, threading.Lock()
        self._ends = {photo: threading.Event() for photo in PHOTOS}
        self._loop, self._word = asyncio.get_running_loop(), asyncio.Event()
        monkeypatch.setattr(normalize, "normalize_image", self._work)
        monkeypatch.setattr(self._loop, "time", lambda: self.now)

    def _work(self, photo: bytes, role: ImageRole, settings: ImageSettings) -> bytes:
        with self._count:
            self._at_once += 1
            self.most_at_once = max(self.most_at_once, self._at_once)
        self._loop.call_soon_threadsafe(self._begin, photo)
        self._ends[photo].wait(LIMIT_S)
        with self._count:
            self._at_once -= 1
        if photo == BAD:
            raise ImageError(ImageErrorCode.UNREADABLE, "synthetic")
        return photo

    def _begin(self, photo: bytes) -> None:
        self.began.append(photo)
        self._word.set()

    async def begins(self, photo: bytes) -> None:
        while photo not in self.began:
            self._word.clear()
            await self._word.wait()
        await self.turns()

    async def turns(self) -> None:
        """Enough turns of the loop for whatever is due now, no time."""
        for _ in range(10):
            await asyncio.sleep(0)

    def ends(self, *photos: bytes) -> None:
        for photo in photos:
            self._ends[photo].set()


Scene = Callable[[Work, Normalizer], Coroutine[None, None, None]]


@pytest.fixture
def play(monkeypatch: pytest.MonkeyPatch) -> Callable[[Scene], None]:
    async def on_its_loop(scene: Scene) -> None:
        loop, running = (
            asyncio.get_running_loop(),
            asyncio.ensure_future(scene(Work(monkeypatch), Normalizer(SETTINGS))),
        )
        limit = threading.Timer(LIMIT_S, lambda: loop.call_soon_threadsafe(running.cancel))
        limit.start()
        try:
            await running
        finally:
            limit.cancel()

    return lambda scene: asyncio.run(on_its_loop(scene))


def _sent(normalizer: Normalizer, photo: bytes) -> asyncio.Task[object]:
    return asyncio.create_task(normalizer.normalize(photo, ImageRole.COVER))


async def _code(photo: Awaitable[object]) -> ImageErrorCode:
    with pytest.raises(ImageError) as caught:
        await photo
    return caught.value.code


def test_of_eight_at_once_never_two_are_normalized_together(play: Callable[[Scene], None]) -> None:
    async def scene(work: Work, normalizer: Normalizer) -> None:
        sent = [_sent(normalizer, photo) for photo in PHOTOS]
        for number, photo in enumerate(PHOTOS):
            await work.begins(photo)
            assert work.began == PHOTOS[: number + 1]  # in the order they came, the next one not yet
            work.ends(photo)
            if photo == BAD:
                assert await _code(sent[number]) is ImageErrorCode.UNREADABLE  # and it gives its turn away
            else:
                assert await sent[number] == photo
        assert work.most_at_once == 1

    play(scene)


def test_the_wait_for_a_turn_costs_a_photo_none_of_its_time(play: Callable[[Scene], None]) -> None:
    async def scene(work: Work, normalizer: Normalizer) -> None:
        sent = [_sent(normalizer, photo) for photo in PHOTOS[:3]]
        for photo, answer in zip(PHOTOS, sent, strict=False):
            await work.begins(photo)
            work.now += SETTINGS.decode_timeout_s - 1  # the third has then waited for almost twice its own time
            await work.turns()
            work.ends(photo)
            assert await answer == photo

    play(scene)


def test_a_photo_that_hangs_passes_its_time_and_the_next_one_goes_on(play: Callable[[Scene], None]) -> None:
    async def scene(work: Work, normalizer: Normalizer) -> None:
        hangs, good, last = (_sent(normalizer, photo) for photo in PHOTOS[:3])
        await work.begins(PHOTOS[0])
        work.now = SETTINGS.decode_timeout_s - 0.1
        await work.turns()
        assert not hangs.done() and work.began == PHOTOS[:1]
        work.now = SETTINGS.decode_timeout_s
        assert await _code(hangs) is ImageErrorCode.DECODE_TIMEOUT
        await work.begins(PHOTOS[1])
        work.ends(PHOTOS[0])  # late: nobody waits for it, and it neither ends nor shortens the turn of another
        await work.turns()
        assert not good.done() and work.began == PHOTOS[:2]
        work.ends(PHOTOS[1], PHOTOS[2])
        assert [await good, await last] == PHOTOS[1:3]

    play(scene)


def test_with_two_hanging_the_next_one_is_told_at_once_until_one_of_them_ends(play: Callable[[Scene], None]) -> None:
    async def scene(work: Work, normalizer: Normalizer) -> None:
        first, second, waits = (_sent(normalizer, photo) for photo in PHOTOS[:3])
        for photo, answer in ((PHOTOS[0], first), (PHOTOS[1], second)):
            await work.begins(photo)
            work.now += SETTINGS.decode_timeout_s
            assert await _code(answer) is ImageErrorCode.DECODE_TIMEOUT
        assert await _code(waits) is ImageErrorCode.DECODER_STUCK
        assert await _code(normalizer.normalize(PHOTOS[4], ImageRole.COVER)) is ImageErrorCode.DECODER_STUCK
        assert work.began == PHOTOS[:2]
        work.ends(PHOTOS[0], PHOTOS[5])
        while normalizer._hanging > 1:  # until the thread's last word has come
            await asyncio.sleep(0)
        assert await normalizer.normalize(PHOTOS[5], ImageRole.COVER) == PHOTOS[5]  # type: ignore[comparison-overlap]
        work.ends(PHOTOS[1])

    play(scene)


def test_when_the_sender_goes_away_the_turn_lasts_until_the_thread_ends(
    play: Callable[[Scene], None], caplog: pytest.LogCaptureFixture
) -> None:
    async def scene(work: Work, normalizer: Normalizer) -> None:
        gone, waits, last = (_sent(normalizer, photo) for photo in (BAD, PHOTOS[0], PHOTOS[1]))
        await work.begins(BAD)
        for left in (gone, waits):
            left.cancel()
        await work.turns()
        assert gone.cancelled() and waits.cancelled()
        assert work.began == [BAD]  # its thread still works, so nobody else has a turn
        work.ends(BAD, PHOTOS[1])
        assert await last == PHOTOS[1]
        assert work.began == [BAD, PHOTOS[1]]  # and who went away while waiting is never begun
        assert work.most_at_once == 1

    play(scene)
    gc.collect()
    assert not caplog.records  # asyncio logs an error that nobody has looked at
