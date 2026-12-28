"""The throttle (S-19 AC-8; CLAUDE_V3 §4.10), alone and told the time; the same through the login and the form that
changes the password: tests/integration/server/test_auth_routes.py."""

from collections.abc import Callable
from datetime import UTC, datetime, timedelta

import pytest

from libtool.auth.throttle import Throttle, TooManyTries
from libtool.server_settings import LoginSettings

T0 = datetime(2027, 3, 1, 8, 0, tzinfo=UTC)
MINUTE, SECOND = timedelta(minutes=1), timedelta(seconds=1)


@pytest.fixture
def throttle() -> Throttle:
    return Throttle(LoginSettings(idle_hours=8, longest_days=7, wrong_tries=5, wrong_tries_minutes=15))


def _wrong() -> None:
    return None


def _held(throttle: Throttle, who: str | int, now: datetime) -> int | None:
    """The seconds to wait, or None when a right try goes through; which never counts."""
    try:
        assert throttle.counted(who, now, lambda: "right") == "right"
    except TooManyTries as held:
        return held.seconds
    return None


def test_the_sixth_try_waits_until_the_oldest_of_five_wrong_ones_is_fifteen_minutes_old(throttle: Throttle) -> None:
    for number in range(5):
        assert _held(throttle, "one", T0 + number * MINUTE) is None
        assert throttle.counted("one", T0 + number * MINUTE, _wrong) is None
    last = T0 + 4 * MINUTE
    assert _held(throttle, "one", last) == 11 * 60
    assert _held(throttle, "two", last) is None
    assert _held(throttle, "one", T0 + 15 * MINUTE - timedelta(milliseconds=1)) == 1  # never 0, which would say "now"
    assert _held(throttle, "one", T0 + 15 * MINUTE) is None
    # Four are left of the five, so one more wrong try, and it waits for the second one's fifteen minutes.
    assert throttle.counted("one", T0 + 15 * MINUTE, _wrong) is None
    assert _held(throttle, "one", T0 + 15 * MINUTE + SECOND) == 59


def test_a_refused_try_is_not_checked_and_does_not_lengthen_the_wait(throttle: Throttle) -> None:
    def never() -> None:
        pytest.fail("it was checked")

    for _ in range(5):
        throttle.counted("one", T0, _wrong)
    for minute in range(1, 15):
        with pytest.raises(TooManyTries):
            throttle.counted("one", T0 + minute * MINUTE, never)
    assert _held(throttle, "one", T0 + 15 * MINUTE) is None


def test_a_try_counts_before_it_is_checked(throttle: Throttle) -> None:
    """Each one here begins while the one before it is being checked, as when several come at once."""
    checked: list[int] = []

    def within(number: int) -> Callable[[], None]:
        def check() -> None:
            checked.append(number)
            throttle.counted("one", T0, within(number + 1))

        return check

    with pytest.raises(TooManyTries):
        throttle.counted("one", T0, within(1))
    assert checked == [1, 2, 3, 4, 5]


def test_right_tries_and_those_that_an_error_stops_do_not_count(throttle: Throttle) -> None:
    def fails() -> None:
        raise OSError("synthetic")

    for _ in range(9):
        assert throttle.counted(1, T0, lambda: "right") == "right"
        with pytest.raises(OSError, match="synthetic"):
            throttle.counted(1, T0, fails)
    for _ in range(5):
        assert throttle.counted(1, T0, _wrong) is None
    assert _held(throttle, 1, T0) == 900


def test_a_clock_that_is_set_back_does_not_hold_a_name_for_longer(throttle: Throttle) -> None:
    for _ in range(5):
        throttle.counted("one", T0, _wrong)
    assert _held(throttle, "one", T0 - 5 * MINUTE) == 600
    assert _held(throttle, "one", T0 - 60 * MINUTE) is None


def test_it_forgets_names_whose_tries_are_old(throttle: Throttle) -> None:
    for number in range(50):
        throttle.counted(f"name {number}", T0, _wrong)
    throttle.counted("another", T0 + 15 * MINUTE, _wrong)
    assert list(throttle._wrong) == ["another"]
