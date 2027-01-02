"""The fault scenarios of CLAUDE_V3.md 4.14 that reach the adapter (S-10 round 4, AC-7), each on httpx2's MockTransport:
its outcome, code and attempt count, with exactly that many requests reaching the transport (D-34). The scenarios of
the abstract, the job and the database (a looping or translated abstract, all-null metadata, a process kill mid-job,
SQLite busy on save, an unwritable DATA_DIR) belong to S-11, S-21 and S-22 (4.14). Synthetic answers only (R-10)."""

import asyncio
import io
import json
import socket
import ssl
from collections.abc import Callable
from dataclasses import dataclass

import httpx2
import pytest
from fake_api import (
    REQUEST,
    Clock,
    FakeAPI,
    Scripted,
    Sleeps,
    damaged,
    error,
    ok,
    provider_settings,
    run_call,
    seeded_rng,
)

from libtool.observability.logs import configure_logging, reset_logging
from libtool.provider import client as provider_client
from libtool.provider.adapter import Adapter
from libtool.provider.client import build_client
from libtool.provider.types import Code, Outcome
from libtool.settings import Settings

THINKING = {"type": "thinking", "thinking": "", "signature": "c3ludGhldGlj"}
CYBER = {"type": "refusal", "category": "cyber"}
WORKSPACE_LIMIT = "You have reached your specified workspace API usage limits."
KNOWN = 3664  # one answer of the fake's, on Sonnet: 812 x $2 + 204 x $10 per million tokens, in micro-USD


def _connect_error(cause: BaseException) -> httpx2.ConnectError:
    # httpx2 raises a connect error from the socket's or TLS's own exception; the classifier reads the chain.
    failure = httpx2.ConnectError("synthetic")
    failure.__cause__ = cause
    return failure


@dataclass(frozen=True)
class Fault:
    script: Callable[[], list[Scripted]]  # built per run, so no exception or response is used twice
    requests: int
    outcome: Outcome
    code: Code | None
    kinds: tuple[str | None, ...]
    waits: tuple[float, ...] | None = None  # None: any jitter from 2 to 4 s


def _twice(make: Callable[[], Scripted]) -> Callable[[], list[Scripted]]:
    return lambda: [make(), make()]


FAULTS = {
    "429 with retry-after, then success": Fault(
        lambda: [error(429, "rate_limit_error", headers={"retry-after": "2"}), ok()],
        2, Outcome.OK, None, ("rate_limited", None), (2.0,),
    ),
    "the spend-cap 429 by its code": Fault(
        lambda: [error(429, "rate_limit_error", error_code="enforced_spend_limit_reached"), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_QUOTA_EXHAUSTED, ("quota",),
    ),
    "the spend-cap 429 by its message": Fault(
        lambda: [error(429, "rate_limit_error", "You have reached your API usage limits. Synthetic."), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_QUOTA_EXHAUSTED, ("quota",),
    ),
    "402": Fault(
        lambda: [error(402, "billing_error"), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_QUOTA_EXHAUSTED, ("quota",),
    ),
    "the spend-limit 400": Fault(
        lambda: [error(400, "invalid_request_error", "You have reached your specified API usage limits."), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_QUOTA_EXHAUSTED, ("quota",),
    ),
    "the workspace spend-limit 400": Fault(
        lambda: [error(400, "invalid_request_error", WORKSPACE_LIMIT), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_QUOTA_EXHAUSTED, ("quota",),
    ),
    "the credit-balance 400": Fault(
        lambda: [error(400, "invalid_request_error", "Your credit balance is too low to access the API."), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_QUOTA_EXHAUSTED, ("quota",),
    ),
    "529, then success": Fault(
        lambda: [error(529, "overloaded_error"), ok()], 2, Outcome.OK, None, ("overloaded", None)
    ),
    "502, though it says overloaded": Fault(
        lambda: [error(502, "overloaded_error"), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_SERVER_ERROR, ("server",),
    ),
    "a body that cannot be unpacked, then success": Fault(
        lambda: [damaged(), ok()], 2, Outcome.OK, None, ("not_api", None)
    ),
    "500 twice": Fault(
        _twice(lambda: error(500, "api_error")),
        2, Outcome.PROVIDER_ERROR, Code.PROVIDER_SERVER_ERROR, ("server", "server"),
    ),
    "504 twice": Fault(
        _twice(lambda: error(504, "timeout_error")), 2, Outcome.TIMEOUT, Code.PROVIDER_TIMEOUT, ("timeout", "timeout")
    ),
    "a connect timeout twice": Fault(
        _twice(lambda: httpx2.ConnectTimeout("synthetic")),
        2, Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE, ("connect_timeout", "connect_timeout"),
    ),
    "a read timeout, then success": Fault(
        lambda: [httpx2.ReadTimeout("synthetic"), ok()], 2, Outcome.OK, None, ("timeout", None)
    ),
    "DNS failing twice": Fault(
        _twice(lambda: _connect_error(socket.gaierror(socket.EAI_NONAME, "synthetic"))),
        2, Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE, ("dns", "dns"),
    ),
    "TLS failing twice": Fault(
        _twice(lambda: _connect_error(ssl.SSLCertVerificationError(1, "synthetic certificate verify failed"))),
        2, Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE, ("tls", "tls"),
    ),
    "a proxy failing twice": Fault(
        _twice(lambda: httpx2.ProxyError("synthetic")),
        2, Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE, ("proxy", "proxy"),
    ),
    "max_tokens": Fault(
        lambda: [ok('{"wo', stop="max_tokens"), ok()], 1, Outcome.TRUNCATED, Code.OUTPUT_TRUNCATED, (None,)
    ),
    "a refusal with its category": Fault(
        lambda: [ok("", stop="refusal", stop_details=CYBER), ok()], 1, Outcome.REFUSED, Code.OUTPUT_REFUSED, (None,)
    ),
    "schema-invalid twice": Fault(
        _twice(lambda: ok('{"wrong": 1}')), 2, Outcome.SCHEMA_INVALID, Code.OUTPUT_INVALID, ("schema", "schema")
    ),
    "empty twice": Fault(_twice(lambda: ok(" ")), 2, Outcome.EMPTY, Code.OUTPUT_EMPTY, (None, None)),
    "thinking-only twice": Fault(
        _twice(lambda: ok(content=[THINKING])), 2, Outcome.EMPTY, Code.OUTPUT_EMPTY, (None, None)
    ),
    "401, an expired key": Fault(
        lambda: [error(401, "authentication_error", "synthetic expired key"), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_AUTH, ("auth",),
    ),
    "404, an unknown model": Fault(
        lambda: [error(404, "not_found_error", "model: synthetic"), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_MODEL_UNAVAILABLE, ("model",),
    ),
    "an image 400": Fault(
        lambda: [error(400, "invalid_request_error", "messages.0.content.1.image: synthetic, too large"), ok()],
        1, Outcome.PROVIDER_ERROR, Code.PROVIDER_IMAGE_REJECTED, ("image",),
    ),
}  # fmt: skip


@pytest.mark.parametrize("name", list(FAULTS))
def test_each_fault_gives_its_outcome_code_and_attempt_count(name: str) -> None:
    fault = FAULTS[name]
    result, fake, sleeps = run_call(fault.script())
    assert (result.outcome, result.code) == (fault.outcome, fault.code)
    assert len(result.attempts) == len(fake.requests) == fault.requests  # every attempt is one request, no more
    assert tuple(attempt.classification.kind for attempt in result.attempts) == fault.kinds
    assert len(sleeps) == fault.requests - 1
    if fault.waits is not None:
        assert tuple(sleeps) == fault.waits
    else:
        assert all(2.0 <= wait <= 4.0 for wait in sleeps)
    assert (result.parsed is not None) is (fault.outcome is Outcome.OK)


def test_a_refusal_keeps_its_category() -> None:
    result, _, _ = run_call(FAULTS["a refusal with its category"].script())
    assert (result.attempts[0].classification.refusal_category, result.attempts[0].classification.stop_reason) == (
        "cyber",
        "refusal",
    )


def test_a_read_timeout_past_the_deadline_gets_no_second_attempt() -> None:
    # The first attempt takes 260 s of the 280 s call deadline, so no whole 130 s attempt fits after it (D-34).
    clock = Clock()

    async def slow_timeout(request: httpx2.Request) -> httpx2.Response:
        clock.now += 260.0
        raise httpx2.ReadTimeout("synthetic")

    result, fake, sleeps = run_call([slow_timeout, ok()], clock=clock)
    assert (len(fake.requests), result.outcome, result.code, sleeps) == (1, Outcome.TIMEOUT, Code.PROVIDER_TIMEOUT, [])
    assert result.attempts[0].duration_s == 260.0


@pytest.mark.parametrize(
    ("script", "cost", "unpriced"),
    [
        (lambda: [ok()], KNOWN, 0),
        (lambda: [httpx2.ReadTimeout("synthetic"), ok()], KNOWN, 1),
        (lambda: [httpx2.ReadTimeout("synthetic"), httpx2.ReadTimeout("synthetic")], 0, 2),
        (lambda: [error(401, "authentication_error")], 0, 0),
        (lambda: [_connect_error(socket.gaierror(socket.EAI_NONAME, "synthetic")), ok()], KNOWN, 0),
    ],
    ids=["an answer", "a silence, then an answer", "two silences", "refused", "never reached, then an answer"],
)
def test_a_price_that_nobody_knows_is_counted_and_never_taken_for_nothing(
    script: Callable[[], list[Scripted]], cost: int, unpriced: int
) -> None:
    # I-66: Claude may bill an attempt that got no answer; one that never reached it, or was refused, is not billed.
    result, _, _ = run_call(script())
    assert (result.cost_micro_usd, result.unpriced_attempts) == (cost, unpriced)


def test_a_fault_of_our_own_is_never_taken_for_a_cancel(monkeypatch: pytest.MonkeyPatch) -> None:
    # I-73: a cancel says nothing and a job ends quietly, so a fault taken for one would be found by nobody.
    def broken(response: object) -> object:
        raise KeyError("a synthetic fault")

    monkeypatch.setattr(provider_client, "_json", broken)
    stream = io.StringIO()
    configure_logging(provider_settings(), stream=stream)
    try:
        with pytest.raises(KeyError, match="a synthetic fault"):
            run_call([ok()])
    finally:
        reset_logging()
    assert "cancelled" not in stream.getvalue()


async def _cancel_a_hung_call(settings: Settings) -> int:
    reached = asyncio.Event()

    async def hang(request: httpx2.Request) -> httpx2.Response:
        reached.set()
        await asyncio.Event().wait()  # never answers
        raise AssertionError("unreachable")

    fake = FakeAPI([hang, ok()])
    client = build_client(settings, transport=fake.transport(), environ={})
    adapter = Adapter(settings, client, rng=seeded_rng(), sleep=Sleeps())
    task = asyncio.create_task(adapter.call(REQUEST, label="metadata"))
    try:
        await reached.wait()
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
    finally:
        await client.close()
    return len(fake.requests)


def test_a_hung_call_cancelled_is_logged_once_and_never_retried() -> None:
    stream = io.StringIO()
    settings = provider_settings()
    configure_logging(settings, stream=stream)
    try:
        requests = asyncio.run(_cancel_a_hung_call(settings))
    finally:
        reset_logging()
    lines = [json.loads(line) for line in stream.getvalue().splitlines() if '"provider attempt"' in line]
    assert requests == 1
    fields = [
        (line["level"], line["fields"]["attempt"], line["fields"]["outcome"], line["fields"]["code"]) for line in lines
    ]
    assert fields == [("WARNING", 1, "cancelled", None)]
