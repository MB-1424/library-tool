"""The retry policy and the deadlines (S-10; CLAUDE_V3.md 4.6, D-34 accepted 2026-11-07). Pure: the classifier says
whether an outcome is transient; this module says whether a second attempt follows, and after what wait.

At most two attempts per call. The second waits for `retry-after` when the classifier read one (it marks a 429
transient only when that wait is at most `retry_after_max_s`), otherwise a uniform random time between
`backoff_min_s` and `backoff_max_s`; it starts only if the call deadline still holds a whole attempt timeout after
that wait. The deadlines themselves are derived in settings (`call_deadline_s`, `job_deadline_s`), never set.
"""

import random

from libtool.provider.types import Classification
from libtool.settings import ProviderSettings

MAX_ATTEMPTS = 2


def second_attempt_wait(
    classification: Classification,
    *,
    attempt: int,
    elapsed_s: float,
    provider: ProviderSettings,
    rng: random.Random,
) -> float | None:
    """The seconds to wait before the next attempt, or None when the call ends with this attempt's outcome.

    `attempt` counts from 1; `elapsed_s` is the time since the call began, this attempt included."""
    if attempt >= MAX_ATTEMPTS or not classification.transient:
        return None
    if classification.retry_after_s is not None:
        wait = classification.retry_after_s
    else:
        wait = rng.uniform(provider.backoff_min_s, provider.backoff_max_s)
    if provider.call_deadline_s - (elapsed_s + wait) < provider.attempt_timeout_s:
        return None
    return wait
