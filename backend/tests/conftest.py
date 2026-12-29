"""Session guards. An implicit text encoding must fail the run (R-27), so pytest refuses to start without the flag. And
a test whose name Windows cannot take fails on every system, not in the Windows job alone. `threads_that_pause` shows on
every system what a slower machine shows by chance."""

import asyncio
import sys
import threading
import time
from collections.abc import Callable
from contextvars import Context

import pytest

# Before each test pytest writes the test's name into this environment variable, and Python on Windows refuses to set
# more than 32,767 characters, the variable's own name and "=" included. A long value in `parametrize` becomes a part of
# the test's name, unless the case has an `id`.
_WINDOWS_LIMIT = 32_767
_LONGEST_FORM = "PYTEST_CURRENT_TEST={} (teardown)"
_PAUSE_S = 0.02  # an event loop with nothing to wait for makes hundreds of turns in it


def pytest_configure(config: pytest.Config) -> None:
    if not sys.flags.warn_default_encoding:
        raise pytest.UsageError("run the tests as `python -X warn_default_encoding -m pytest` (R-27)")


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item: pytest.Item) -> None:
    length = len(_LONGEST_FORM.format(item.nodeid))
    if length > _WINDOWS_LIMIT:
        pytest.fail(f"Windows cannot take this test's name ({length:,} characters): give the case an id", pytrace=False)


@pytest.fixture(params=[(0, 0), (_PAUSE_S, 0), (0, _PAUSE_S)], ids=["as it comes", "pause before", "pause after"])
def threads_that_pause(request: pytest.FixtureRequest, monkeypatch: pytest.MonkeyPatch) -> None:
    """The test three times: with threads as the machine runs them, and with a pause before or after each thing that a
    thread tells an event loop. A machine may stop a thread at any point; the Mac hardly ever does, the Linux job did
    (S-20, `[DOC r80]`). Every test that sets a loop's clock takes it: time that passes there between two words of a
    thread is a fault of the test. The pause makes no test wait for anything, and a right test never notices it."""
    before, after = request.param
    tell = asyncio.BaseEventLoop.call_soon_threadsafe

    def tell_with_pauses[*Ts](
        loop: asyncio.BaseEventLoop, say: Callable[[*Ts], object], *words: *Ts, context: Context | None = None
    ) -> asyncio.Handle:
        in_a_thread = threading.current_thread() is not threading.main_thread()
        time.sleep(before * in_a_thread)
        try:
            return tell(loop, say, *words, context=context)
        finally:
            time.sleep(after * in_a_thread)

    monkeypatch.setattr(asyncio.BaseEventLoop, "call_soon_threadsafe", tell_with_pauses)
