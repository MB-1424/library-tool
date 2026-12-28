"""The throttle (S-19; CLAUDE_V3.md 4.10): after so many wrong tries within so much time no further one is checked, the
right password's either, until the oldest of them is that old.

In memory alone: there is one process (D-18), a restart clears it, and each wrong try costs a hash, so the list stays
short. It has no lock of its own: only one password is checked at a time (libtool/api/auth.py)."""

import math
from collections.abc import Callable
from datetime import datetime, timedelta

from libtool.server_settings import LoginSettings


class TooManyTries(Exception):
    def __init__(self, seconds: int) -> None:
        super().__init__("too many wrong tries")
        self.seconds = seconds  # until the next one is checked


class Throttle:
    def __init__(self, settings: LoginSettings) -> None:
        self._most = settings.wrong_tries
        self._within = timedelta(minutes=settings.wrong_tries_minutes)
        self._wrong: dict[str | int, list[datetime]] = {}

    def counted[T](self, who: str | int, now: datetime, check: Callable[[], T | None]) -> T | None:
        """What `check` finds, None being a wrong try. The try counts before it is checked, so that several at once
        cannot slip past, and is taken back when it was right, or when an error kept it from being checked."""
        self._forget(now)
        wrong = self._wrong.setdefault(who, [])
        if len(wrong) >= self._most:
            oldest = max(abs(now - at) for at in wrong)
            raise TooManyTries(math.ceil((self._within - oldest).total_seconds()))
        wrong.append(now)
        try:
            found = check()
        except BaseException:
            wrong.remove(now)
            raise
        if found is not None:
            wrong.remove(now)
        return found

    def _forget(self, now: datetime) -> None:
        # Without the sign, as for a login: a clock that was set back would else hold a name until it has caught up.
        for who, tries in list(self._wrong.items()):
            tries[:] = [at for at in tries if abs(now - at) < self._within]
            if not tries:
                del self._wrong[who]
