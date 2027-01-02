"""The outcome classifier (S-10 AC-4): each row of D-34's accepted table (CLAUDE_V3_HISTORY.md [DOC r20], owner,
2026-11-07) on recorded synthetic JSON, the envelope read before the schema, and each network failure kind told apart
by its exception chain (CLAUDE_V3.md 4.6). Synthetic bodies only (R-10)."""

import asyncio
import socket
import ssl
from typing import Any

import httpx2
import pytest

from libtool.provider.classify import (
    CANCELLED,
    UNBILLED,
    ClassifierError,
    classify_failure,
    classify_response,
    read_envelope,
    wants_schema_check,
)
from libtool.provider.types import Classification, Code, Outcome, Usage

USAGE = {
    "input_tokens": 812,
    "output_tokens": 204,
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 0,
    "service_tier": "standard",
    "inference_geo": "global",
}
THINKING = {"type": "thinking", "thinking": "", "signature": "c3ludGhldGlj"}
VALID = '{"word": "synthetic"}'


def text(value: str) -> dict[str, str]:
    return {"type": "text", "text": value}


def message(stop: str | None = "end_turn", content: list[Any] | None = None, details: Any = None) -> dict[str, Any]:
    return {
        "type": "message",
        "id": "msg_synthetic",
        "role": "assistant",
        "model": "claude-sonnet-5-5",
        "content": [text(VALID)] if content is None else content,
        "stop_reason": stop,
        "stop_sequence": None,
        "stop_details": details,
        "usage": USAGE,
    }


def error(error_type: str, text_: str = "synthetic", code: str | None = None) -> dict[str, Any]:
    body: dict[str, Any] = {"type": "error", "error": {"type": error_type, "message": text_}, "request_id": "req_syn"}
    if code is not None:
        body["error"]["details"] = {"error_code": code}
    return body


def classify(
    status: int, body: Any, headers: dict[str, str] | None = None, valid: bool | None = None
) -> Classification:
    return classify_response(status, headers or {}, body, schema_valid=valid, retry_after_max_s=20.0)


Expected = tuple[Outcome, Code | None, bool, str | None]
OK: Expected = (Outcome.OK, None, False, None)
INVALID: Expected = (Outcome.SCHEMA_INVALID, Code.OUTPUT_INVALID, True, "schema")
BLOCKS: Expected = (Outcome.SCHEMA_INVALID, Code.OUTPUT_INVALID, True, "text_blocks")
UNEXPECTED: Expected = (Outcome.SCHEMA_INVALID, Code.OUTPUT_INVALID, False, "unexpected_stop")
EMPTY: Expected = (Outcome.EMPTY, Code.OUTPUT_EMPTY, True, None)
TRUNCATED: Expected = (Outcome.TRUNCATED, Code.OUTPUT_TRUNCATED, False, None)
REFUSED: Expected = (Outcome.REFUSED, Code.OUTPUT_REFUSED, False, None)
NOT_API: Expected = (Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE, True, "not_api")
QUOTA: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_QUOTA_EXHAUSTED, False, "quota")
IMAGE: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_IMAGE_REJECTED, False, "image")
REJECTED: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_REQUEST_REJECTED, False, "rejected")
AUTH: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_AUTH, False, "auth")
MODEL: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_MODEL_UNAVAILABLE, False, "model")
LIMITED: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_RATE_LIMITED, True, "rate_limited")
LIMITED_FINAL: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_RATE_LIMITED, False, "rate_limited")
TIMEOUT: Expected = (Outcome.TIMEOUT, Code.PROVIDER_TIMEOUT, True, "timeout")
SERVER: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_SERVER_ERROR, True, "server")
SERVER_FINAL: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_SERVER_ERROR, False, "server")
OVERLOADED: Expected = (Outcome.PROVIDER_ERROR, Code.PROVIDER_OVERLOADED, True, "overloaded")
LIMIT = "You have reached your specified API usage limits. You will regain access on a synthetic date."
WORKSPACE_LIMIT = "You have reached your specified workspace API usage limits. You will regain access later."
CREDIT = "Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing."
CAP = "You have reached your API usage limits: your organization has crossed its monthly API usage threshold."
CAP_CODE = "enforced_spend_limit_reached"
IMAGE_TEXT = "The image is larger than the dimensions that fit."
# The API's own message for an oversized image under `oversized_image: "error"`, recorded by S-10 round 5's live
# check on a synthetic 3,000 x 3,000 card (CLAUDE_V3_HISTORY_2026Q4.md [DOC r26]).
LIVE_IMAGE_TEXT = (
    "messages.0.content.1: image dimensions 3000x3000 exceed the maximum image size of a model named on this request "
    "and would be downsized to 1932x1932; scale the image to at most 1932x1932 or set the image's oversized_image "
    'setting to "downsize"'
)
DATE = "Fri, 07 Nov 2026 07:00:00 GMT"
INVALID_REQUEST, RATE = "invalid_request_error", "rate_limit_error"
CYBER = {"type": "refusal", "category": "cyber"}

ROWS: list[tuple[str, int, Any, dict[str, str] | None, bool | None, Expected]] = [
    ("end_turn, valid against the schema", 200, message(), None, True, OK),
    ("a thinking block before the text", 200, message(content=[THINKING, text(VALID)]), None, True, OK),
    ("a schema failure", 200, message(), None, False, INVALID),
    ("two text blocks", 200, message(content=[text("a"), text(VALID)]), None, None, BLOCKS),
    ("a thinking-only response", 200, message(content=[THINKING]), None, None, EMPTY),
    ("an empty text", 200, message(content=[text("")]), None, None, EMPTY),
    ("a blank text", 200, message(content=[text(" \n\t ")]), None, None, EMPTY),
    ("max_tokens", 200, message("max_tokens", [text('{"wo')]), None, None, TRUNCATED),
    ("a refusal", 200, message("refusal", [text("")], CYBER), None, None, REFUSED),
    ("stop_sequence", 200, message("stop_sequence"), None, None, UNEXPECTED),
    ("tool_use", 200, message("tool_use"), None, None, UNEXPECTED),
    ("pause_turn", 200, message("pause_turn"), None, None, UNEXPECTED),
    ("model_context_window_exceeded", 200, message("model_context_window_exceeded"), None, None, UNEXPECTED),
    ("no stop reason", 200, message(None), None, None, UNEXPECTED),
    ("an unknown stop reason", 200, message("a_future_reason"), None, None, UNEXPECTED),
    ("200 with a body that is not JSON", 200, None, None, None, NOT_API),
    ("200 with JSON that is not a message", 200, {"ok": True}, None, None, NOT_API),
    ("a message without usage", 200, {**message(), "usage": None}, None, None, NOT_API),
    ("a redirect", 302, None, {"location": "https://portal.campus.test/"}, None, NOT_API),
    ("500 with a body that is not the API's", 500, None, None, None, NOT_API),
    ("403 from a firewall page", 403, None, None, None, NOT_API),
    ("400 at a spend limit you set", 400, error(INVALID_REQUEST, LIMIT), None, None, QUOTA),
    ("400 at a workspace spend limit", 400, error(INVALID_REQUEST, WORKSPACE_LIMIT), None, None, QUOTA),
    ("400 without credit", 400, error(INVALID_REQUEST, CREDIT), None, None, QUOTA),
    ("403 without credit", 403, error("permission_error", CREDIT), None, None, QUOTA),
    ("an image 400", 400, error(INVALID_REQUEST, IMAGE_TEXT), None, None, IMAGE),
    ("the API's own image 400 (the live check)", 400, error(INVALID_REQUEST, LIVE_IMAGE_TEXT), None, None, IMAGE),
    ("another 400", 400, error(INVALID_REQUEST, "messages: synthetic field is invalid"), None, None, REJECTED),
    ("401 expired key", 401, error("authentication_error"), None, None, AUTH),
    ("403 permission", 403, error("permission_error"), None, None, AUTH),
    ("402 billing", 402, error("billing_error"), None, None, QUOTA),
    ("404 model", 404, error("not_found_error"), None, None, MODEL),
    ("409 conflict", 409, error("conflict_error"), None, None, REJECTED),
    ("413 too large", 413, error("request_too_large"), None, None, REJECTED),
    ("418, another 4xx", 418, error(INVALID_REQUEST), None, None, REJECTED),
    ("429 at the spend cap, by its code", 429, error(RATE, "synthetic", CAP_CODE), None, None, QUOTA),
    ("429 at the spend cap, by its message", 429, error(RATE, CAP), None, None, QUOTA),
    ("429 with retry-after 5 s", 429, error(RATE), {"Retry-After": "5"}, None, LIMITED),
    ("429 with retry-after 20 s", 429, error(RATE), {"retry-after": "20"}, None, LIMITED),
    ("429 with retry-after 20.5 s", 429, error(RATE), {"retry-after": "20.5"}, None, LIMITED_FINAL),
    ("429 with retry-after as a date", 429, error(RATE), {"retry-after": DATE}, None, LIMITED_FINAL),
    ("429 with a negative retry-after", 429, error(RATE), {"retry-after": "-1"}, None, LIMITED_FINAL),
    ("429 with retry-after nan", 429, error(RATE), {"retry-after": "nan"}, None, LIMITED_FINAL),
    ("429 without retry-after", 429, error(RATE), None, None, LIMITED_FINAL),
    ("500 api_error", 500, error("api_error"), None, None, SERVER),
    ("500 timeout_error", 500, error("timeout_error"), None, None, TIMEOUT),
    ("504 timeout_error", 504, error("timeout_error"), None, None, TIMEOUT),
    ("504 with another type", 504, error("api_error"), None, None, TIMEOUT),
    ("529 overloaded", 529, error("overloaded_error"), None, None, OVERLOADED),
    ("500 overloaded_error", 500, error("overloaded_error"), None, None, OVERLOADED),
    ("502", 502, error("api_error"), None, None, SERVER_FINAL),
    ("503", 503, error("api_error"), None, None, SERVER_FINAL),
    # Never a second attempt, whatever the body says (D-34; I-75).
    ("502 overloaded_error", 502, error("overloaded_error"), None, None, SERVER_FINAL),
    ("503 overloaded_error", 503, error("overloaded_error"), None, None, SERVER_FINAL),
    ("502 timeout_error", 502, error("timeout_error"), None, None, SERVER_FINAL),
    ("503 timeout_error", 503, error("timeout_error"), None, None, SERVER_FINAL),
]


@pytest.mark.parametrize(
    ("status", "body", "headers", "valid", "expected"), [row[1:] for row in ROWS], ids=[row[0] for row in ROWS]
)
def test_each_row_of_the_d34_table(
    status: int,
    body: Any,
    headers: dict[str, str] | None,
    valid: bool | None,
    expected: tuple[Outcome, Code | None, bool, str | None],
) -> None:
    got = classify(status, body, headers, valid)
    assert (got.outcome, got.code, got.transient, got.kind) == expected
    assert got.http_status == status


def test_the_classification_keeps_what_the_attempt_log_needs() -> None:
    capped = classify(429, error("rate_limit_error", "synthetic", "enforced_spend_limit_reached"))
    assert (capped.error_type, capped.error_code, capped.retry_after_s) == (
        "rate_limit_error",
        "enforced_spend_limit_reached",
        None,
    )
    limited = classify(429, error("rate_limit_error"), {"retry-after": "20.5"})
    assert limited.retry_after_s == 20.5
    refused = classify(200, message("refusal", [text("")], {"type": "refusal", "category": "cyber"}))
    assert (refused.refusal_category, refused.stop_reason) == ("cyber", "refusal")
    uncategorized = classify(200, message("refusal", [text("")], {"type": "refusal", "category": None}))
    assert uncategorized.refusal_category is None


def test_the_envelope_is_read_before_the_schema() -> None:
    envelope = read_envelope(message(content=[THINKING, text(VALID)]))
    assert envelope is not None
    assert (envelope.model, envelope.stop_reason, envelope.text_blocks, envelope.nonblank_text_blocks) == (
        "claude-sonnet-5-5",
        "end_turn",
        1,
        1,
    )
    assert envelope.usage == Usage(812, 204, 0, 0, "standard", "global")
    assert wants_schema_check(envelope)
    without_cache = read_envelope({**message(), "usage": {"input_tokens": 1, "output_tokens": 2}})
    assert without_cache is not None
    assert (without_cache.usage.cache_creation_input_tokens, without_cache.usage.inference_geo) == (None, None)
    for body in (
        message("max_tokens"),
        message("refusal"),
        message(content=[THINKING]),
        message(content=[text("a"), text("b")]),
    ):
        envelope = read_envelope(body)
        assert envelope is not None
        assert not wants_schema_check(envelope)


def test_the_envelope_counts_thinking_and_never_reads_it() -> None:
    # Q2 (a) of [DOC r37]: `usage.output_tokens_details.thinking_tokens` when the API reports it (part of
    # `output_tokens`), and the thinking and redacted-thinking blocks counted, never their content.
    redacted = {"type": "redacted_thinking", "data": "c3ludGhldGlj"}
    usage = {**USAGE, "output_tokens_details": {"thinking_tokens": 150}}
    envelope = read_envelope({**message(content=[THINKING, redacted, text(VALID)]), "usage": usage})
    assert envelope is not None
    assert (envelope.thinking_blocks, envelope.text_blocks) == (2, 1)
    assert envelope.usage == Usage(812, 204, 0, 0, "standard", "global", 150)
    plain = read_envelope(message())
    assert plain is not None
    assert (plain.thinking_blocks, plain.usage.thinking_tokens) == (0, None)


@pytest.mark.parametrize("details", [None, {}, {"thinking_tokens": -1}, {"thinking_tokens": "150"}, True, [150]])
def test_an_unreadable_thinking_count_is_none_and_the_envelope_still_reads(details: Any) -> None:
    envelope = read_envelope({**message(), "usage": {**USAGE, "output_tokens_details": details}})
    assert envelope is not None
    assert (envelope.usage.thinking_tokens, envelope.usage.output_tokens) == (None, 204)


@pytest.mark.parametrize(
    "usage",
    [{"input_tokens": "812", "output_tokens": 1}, {"input_tokens": -1, "output_tokens": 1}, {"output_tokens": 1}],
    ids=["a count as text", "a negative count", "a missing count"],
)
def test_a_message_with_malformed_usage_is_not_the_apis(usage: dict[str, Any]) -> None:
    assert read_envelope({**message(), "usage": usage}) is None


def test_a_message_that_needs_its_schema_check_is_never_classified_without_it() -> None:
    with pytest.raises(ClassifierError, match="the schema check must run first"):
        classify(200, message(), valid=None)


def chained(outer: BaseException, *inner: BaseException) -> BaseException:
    """`outer` raised from the next exception, and so on, as httpx2 and the SDK chain theirs."""
    current = outer
    for item in inner:
        current.__cause__ = item
        current = item
    return outer


CERT = ssl.SSLCertVerificationError(1, "certificate verify failed: synthetic")
FAILURES: list[tuple[str, BaseException, bool, tuple[Outcome, str]]] = [
    ("TLS", chained(httpx2.ConnectError("synthetic"), CERT), False, (Outcome.UNREACHABLE, "tls")),
    ("TLS behind a proxy", chained(httpx2.ConnectError("synthetic"), CERT), True, (Outcome.UNREACHABLE, "tls")),
    (
        "DNS",
        chained(httpx2.ConnectError("synthetic"), socket.gaierror(8, "synthetic")),
        False,
        (Outcome.UNREACHABLE, "dns"),
    ),
    (
        "DNS for the proxy",
        chained(httpx2.ConnectError("synthetic"), socket.gaierror(8, "synthetic")),
        True,
        (Outcome.UNREACHABLE, "proxy"),
    ),
    ("a proxy failure", httpx2.ProxyError("synthetic"), True, (Outcome.UNREACHABLE, "proxy")),
    ("a connect timeout", httpx2.ConnectTimeout("synthetic"), False, (Outcome.UNREACHABLE, "connect_timeout")),
    ("a connect timeout to the proxy", httpx2.ConnectTimeout("synthetic"), True, (Outcome.UNREACHABLE, "proxy")),
    (
        "a refused connection",
        chained(httpx2.ConnectError("synthetic"), ConnectionRefusedError()),
        False,
        (Outcome.UNREACHABLE, "connect"),
    ),
    (
        "a refused proxy",
        chained(httpx2.ConnectError("synthetic"), ConnectionRefusedError()),
        True,
        (Outcome.UNREACHABLE, "proxy"),
    ),
    (
        "a reset connection",
        chained(httpx2.ReadError("synthetic"), ConnectionResetError()),
        False,
        (Outcome.UNREACHABLE, "connect"),
    ),
    ("a broken response", httpx2.RemoteProtocolError("synthetic"), False, (Outcome.UNREACHABLE, "connect")),
    (
        "the SDK's wrapper around DNS",
        chained(RuntimeError("wrapper"), httpx2.ConnectError("x"), socket.gaierror(8, "x")),
        False,
        (Outcome.UNREACHABLE, "dns"),
    ),
    ("a read timeout", httpx2.ReadTimeout("synthetic"), False, (Outcome.TIMEOUT, "timeout")),
    ("a write timeout", httpx2.WriteTimeout("synthetic"), False, (Outcome.TIMEOUT, "timeout")),
    ("a pool timeout", httpx2.PoolTimeout("synthetic"), False, (Outcome.TIMEOUT, "timeout")),
    ("the attempt's wall clock", TimeoutError(), False, (Outcome.TIMEOUT, "timeout")),
    # Python says by an SSLError that nothing has come yet over TLS: a wait, never a failure of TLS (I-63).
    (
        "a read timeout over TLS",
        chained(httpx2.ReadTimeout("synthetic"), TimeoutError(), asyncio.CancelledError(), ssl.SSLWantReadError()),
        False,
        (Outcome.TIMEOUT, "timeout"),
    ),
    (
        "the attempt's wall clock over TLS",
        chained(TimeoutError(), asyncio.CancelledError(), ssl.SSLWantWriteError()),
        False,
        (Outcome.TIMEOUT, "timeout"),
    ),
    (
        "a connection reset while waiting over TLS",
        chained(httpx2.ReadError("synthetic"), ConnectionResetError(), ssl.SSLWantReadError()),
        False,
        (Outcome.UNREACHABLE, "connect"),
    ),
    (
        "a TLS handshake that fails after a wait",
        chained(httpx2.ConnectError("synthetic"), ssl.SSLError(1, "synthetic"), ssl.SSLWantReadError()),
        False,
        (Outcome.UNREACHABLE, "tls"),
    ),
    ("a bare connection error", ConnectionResetError(), False, (Outcome.UNREACHABLE, "connect")),  # I-73
    (
        "a body that cannot be unpacked, in the SDK's wrapper",  # I-65
        chained(RuntimeError("wrapper"), httpx2.DecodingError("synthetic")),
        False,
        (Outcome.UNREACHABLE, "not_api"),
    ),
]


@pytest.mark.parametrize(
    ("error", "proxy", "expected"), [row[1:] for row in FAILURES], ids=[row[0] for row in FAILURES]
)
def test_each_network_failure_kind_is_told_apart(
    error: BaseException, proxy: bool, expected: tuple[Outcome, str]
) -> None:
    got = classify_failure(error, proxy_configured=proxy)
    assert got is not None
    assert (got.outcome, got.kind, got.transient) == (*expected, True)
    assert got.code is (Code.PROVIDER_TIMEOUT if expected[0] is Outcome.TIMEOUT else Code.PROVIDER_UNREACHABLE)


def test_a_failure_that_is_not_the_networks_is_left_to_the_caller() -> None:
    bug = ValueError("synthetic bug")
    loop_a, loop_b = KeyError("a"), KeyError("b")
    loop_a.__context__, loop_b.__context__ = loop_b, loop_a  # a cycle ends the walk, never loops
    assert classify_failure(bug, proxy_configured=False) is None
    assert classify_failure(loop_a, proxy_configured=False) is None


def test_every_kind_that_is_never_billed_is_one_the_classifier_gives() -> None:
    # A kind renamed there must not go on counting as free under its old name; the others may have been billed (I-66).
    given = {row[5][3] for row in ROWS if row[5][0] is not Outcome.OK} | {row[3][1] for row in FAILURES}
    assert given >= UNBILLED
    assert given - UNBILLED - {None, "schema", "text_blocks", "unexpected_stop"} == {
        "connect", "not_api", "overloaded", "server", "timeout", "tls",
    }  # fmt: skip


def test_a_cancelled_attempt_has_no_code_and_no_second_attempt() -> None:
    assert (CANCELLED.outcome, CANCELLED.code, CANCELLED.transient) == (Outcome.CANCELLED, None, False)


def test_a_second_attempt_only_for_transient_outcomes() -> None:
    # D-34 (owner, 2026-11-07): never on quota, auth, image, refusal or truncated.
    transient = {(row[5][1], row[5][3]) for row in ROWS if row[5][2]}
    assert {code for code, _ in transient} <= {
        Code.PROVIDER_TIMEOUT,
        Code.PROVIDER_UNREACHABLE,
        Code.PROVIDER_SERVER_ERROR,
        Code.PROVIDER_OVERLOADED,
        Code.PROVIDER_RATE_LIMITED,
        Code.OUTPUT_INVALID,
        Code.OUTPUT_EMPTY,
    }
    final = {row[5][1] for row in ROWS if not row[5][2]}
    assert {
        Code.PROVIDER_QUOTA_EXHAUSTED,
        Code.PROVIDER_AUTH,
        Code.PROVIDER_IMAGE_REJECTED,
        Code.OUTPUT_REFUSED,
    } <= final
    assert Code.OUTPUT_TRUNCATED in final
