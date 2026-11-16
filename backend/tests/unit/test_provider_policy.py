"""The retry policy (S-10 round 3, AC-5; D-34): at most two attempts, a second only for a transient outcome, after
`retry-after` when the API sent one within the cap or a 2-4 s jitter, and only while the call deadline still holds a
whole attempt; the deadlines are derived from settings."""

import random
from pathlib import Path

import pytest

from libtool.provider.classify import CANCELLED
from libtool.provider.policy import MAX_ATTEMPTS, second_attempt_wait
from libtool.provider.types import Classification, Code, Outcome
from libtool.settings import load_settings

BACKEND = Path(__file__).resolve().parents[2]
PROVIDER = load_settings(BACKEND / "settings.toml", None, {}).provider

OVERLOADED = Classification(Outcome.PROVIDER_ERROR, Code.PROVIDER_OVERLOADED, transient=True, kind="overloaded")
AUTH = Classification(Outcome.PROVIDER_ERROR, Code.PROVIDER_AUTH, transient=False, kind="auth")


def _rate_limited(after: float) -> Classification:
    return Classification(
        Outcome.PROVIDER_ERROR, Code.PROVIDER_RATE_LIMITED, transient=True, kind="rate_limited", retry_after_s=after
    )


def _rng(seed: int = 7) -> random.Random:
    return random.Random(seed)  # noqa: S311 - a seeded jitter, so a run repeats; nothing secret


def _wait(classification: Classification, *, attempt: int = 1, elapsed_s: float = 0.0, seed: int = 7) -> float | None:
    return second_attempt_wait(classification, attempt=attempt, elapsed_s=elapsed_s, provider=PROVIDER, rng=_rng(seed))


def test_the_committed_deadlines() -> None:
    # Q3 (a) of [DOC r37] (owner, 2026-11-16): 280 s, the largest of the S-04 smoke's proposals ([DOC r35]).
    assert (PROVIDER.attempt_timeout_s, PROVIDER.connect_timeout_s, PROVIDER.retry_after_max_s) == (280.0, 10.0, 20.0)
    assert (PROVIDER.backoff_min_s, PROVIDER.backoff_max_s, PROVIDER.job_margin_s) == (2.0, 4.0, 30.0)
    assert (PROVIDER.call_deadline_s, PROVIDER.job_deadline_s) == (580.0, 610.0)  # 2 x 280 + 20; + 30
    assert MAX_ATTEMPTS == 2


def test_a_final_outcome_gets_no_second_attempt() -> None:
    assert _wait(AUTH) is None
    assert _wait(CANCELLED) is None


def test_a_transient_outcome_waits_a_jitter_within_the_bounds() -> None:
    waits = [_wait(OVERLOADED, seed=seed) for seed in range(200)]
    assert all(wait is not None and 2.0 <= wait <= 4.0 for wait in waits)
    assert len(set(waits)) > 100  # a jitter, not a constant
    assert _wait(OVERLOADED, seed=7) == _rng(7).uniform(2.0, 4.0)


@pytest.mark.parametrize("after", [0.0, 3.0, 20.0])
def test_retry_after_is_the_wait_when_the_api_sent_one(after: float) -> None:
    assert _wait(_rate_limited(after)) == after


def test_never_a_third_attempt() -> None:
    assert _wait(OVERLOADED, attempt=2) is None
    assert _wait(_rate_limited(1.0), attempt=2) is None


@pytest.mark.parametrize(
    ("elapsed_s", "after", "allowed"),
    [
        (0.0, 20.0, True),
        (280.0, 20.0, True),  # the first attempt used its whole timeout: 580 - 300 = 280 still fits
        (280.5, 20.0, False),
        (296.0, 4.0, True),  # the boundary: exactly one attempt timeout left
        (296.1, 4.0, False),
        (560.0, 0.0, False),
    ],
)
def test_the_second_attempt_starts_only_if_a_whole_attempt_fits(elapsed_s: float, after: float, allowed: bool) -> None:
    wait = _wait(_rate_limited(after), elapsed_s=elapsed_s)
    assert (wait is not None) is allowed


def test_the_rule_reads_the_settings_it_is_given() -> None:
    short = PROVIDER.model_copy(update={"attempt_timeout_s": 60.0})
    assert short.call_deadline_s == 140.0

    def wait(after: float) -> float | None:
        return second_attempt_wait(_rate_limited(after), attempt=1, elapsed_s=75.0, provider=short, rng=_rng())

    assert wait(5.0) == 5.0  # 140 - (75 + 5) = 60: one whole attempt still fits
    assert wait(6.0) is None
