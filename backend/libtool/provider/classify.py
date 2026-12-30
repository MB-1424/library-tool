"""The outcome classifier (S-10; CLAUDE_V3.md 4.6 and 4.12; D-34 with the table of CLAUDE_V3_HISTORY.md [DOC r20],
accepted 2026-11-07): an attempt's response or failure becomes its outcome, its §4.12 code and whether a second
attempt may follow (`transient`). Pure: plain data in, plain data out, no SDK import (R-24).

Reading order (R-24): the HTTP status and `error.type` first; for a message, its envelope (stop reason, refusal
category, text blocks, usage) before its schema, so a truncated or refused output never reaches a schema check
(`wants_schema_check`). A body that is not the API's JSON, or a redirect, means something else answered: unreachable.
Message texts are matched by their start and never kept; an image 400 is matched by the word "image", which the API's
own message carries, as S-10 round 5's live check recorded it ("messages.0.content.1: image dimensions 3000x3000 exceed
the maximum image size ...", CLAUDE_V3_HISTORY_2026Q4.md [DOC r26]; Q6, owner, 2026-11-07).
"""

import math
import re
import socket
import ssl
from collections.abc import Mapping

import httpx2

from libtool.provider.types import Classification, Code, Envelope, Outcome, Usage

SPEND_CAP_CODE = "enforced_spend_limit_reached"
SPEND_CAP_MESSAGE = "You have reached your API usage limits"
LIMIT_MESSAGES = (
    "You have reached your specified API usage limits",
    "You have reached your specified workspace API usage limits",
)
CREDIT_MESSAGE = "Your credit balance is too low"
_IMAGE = re.compile(r"\bimage\b", re.IGNORECASE)
_THINKING = frozenset({"thinking", "redacted_thinking"})
# How Python says that nothing has come yet over TLS: every wait there carries one of the two, so neither is a failure
# of TLS (I-63).
_TLS_WAITS = (ssl.SSLWantReadError, ssl.SSLWantWriteError)
# The kinds of an attempt that cannot have been billed: it never reached the API, or the API refused the request itself,
# before any model read it. Every other attempt without a price may have been billed: nobody knows (I-66).
UNBILLED = frozenset(
    {"dns", "proxy", "connect_timeout", "auth", "image", "model", "quota", "rate_limited", "rejected"},
)

CANCELLED = Classification(Outcome.CANCELLED, None, transient=False)


class ClassifierError(RuntimeError):
    """A classifier called out of order: a bug in the caller, never an outcome."""


def read_envelope(body: object) -> Envelope | None:
    """A message response's envelope, or None when the body is not the API's message JSON."""
    if not isinstance(body, Mapping) or body.get("type") != "message":
        return None
    content, usage, model = body.get("content"), body.get("usage"), body.get("model")
    if not isinstance(content, list) or not isinstance(usage, Mapping) or not isinstance(model, str):
        return None
    input_tokens, output_tokens = _count(usage.get("input_tokens")), _count(usage.get("output_tokens"))
    raw_caches = (usage.get("cache_creation_input_tokens"), usage.get("cache_read_input_tokens"))
    caches = [_count(raw) for raw in raw_caches]
    if input_tokens is None or output_tokens is None:
        return None
    if any(raw is not None and cache is None for raw, cache in zip(raw_caches, caches, strict=True)):
        return None
    texts = [block.get("text") for block in content if isinstance(block, Mapping) and block.get("type") == "text"]
    details = body.get("stop_details")
    # Thinking is counted, never read (Q2 (a) of [DOC r37]): the blocks by their type alone, and the API's own count of
    # the output tokens spent thinking, a breakdown for observability whose absence or unreadable value is None, never
    # a reason to doubt the message.
    thinking_blocks = sum(1 for block in content if isinstance(block, Mapping) and block.get("type") in _THINKING)
    output_details = usage.get("output_tokens_details")
    thinking_tokens = _count(output_details.get("thinking_tokens")) if isinstance(output_details, Mapping) else None
    return Envelope(
        model=model,
        stop_reason=_text(body.get("stop_reason")),
        refusal_category=_text(details.get("category")) if isinstance(details, Mapping) else None,
        text_blocks=len(texts),
        nonblank_text_blocks=sum(1 for text in texts if isinstance(text, str) and text.strip()),
        usage=Usage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cache_creation_input_tokens=caches[0],
            cache_read_input_tokens=caches[1],
            service_tier=_text(usage.get("service_tier")),
            inference_geo=_text(usage.get("inference_geo")),
            thinking_tokens=thinking_tokens,
        ),
        thinking_blocks=thinking_blocks,
    )


def wants_schema_check(envelope: Envelope) -> bool:
    """Whether the output may be parsed against its schema: end_turn with exactly one text block, not blank."""
    return envelope.stop_reason == "end_turn" and envelope.text_blocks == 1 and envelope.nonblank_text_blocks == 1


def classify_response(
    status: int, headers: Mapping[str, str], body: object, *, schema_valid: bool | None, retry_after_max_s: float
) -> Classification:
    """An HTTP response's classification. `schema_valid` is the schema check's result, needed exactly when
    `wants_schema_check` is true; `retry_after_max_s` is the longest `retry-after` that still allows a second
    attempt (settings.toml's `[provider]`)."""
    if 200 <= status < 300:
        return _message(status, body, schema_valid)
    if 300 <= status < 400:
        return _unreachable("not_api", status)
    error = body.get("error") if isinstance(body, Mapping) and body.get("type") == "error" else None
    if not isinstance(error, Mapping) or not isinstance(error.get("type"), str):
        return _unreachable("not_api", status)
    error_type: str = error["type"]
    message = _text(error.get("message")) or ""
    details = error.get("details")
    error_code = _text(details.get("error_code")) if isinstance(details, Mapping) else None
    names = {name.lower(): value for name, value in headers.items()}

    def failed(code: Code, kind: str, *, transient: bool = False, after: float | None = None) -> Classification:
        return Classification(
            Outcome.PROVIDER_ERROR, code, transient, kind, status, error_type, error_code, retry_after_s=after
        )

    if status in (502, 503):  # tried once, whatever the body says (D-34; I-75)
        return failed(Code.PROVIDER_SERVER_ERROR, "server")
    if error_type == "timeout_error":
        return Classification(Outcome.TIMEOUT, Code.PROVIDER_TIMEOUT, True, "timeout", status, error_type, error_code)
    if 400 <= status < 500 and message.startswith(CREDIT_MESSAGE):
        return failed(Code.PROVIDER_QUOTA_EXHAUSTED, "quota")
    if status == 429:
        if error_code == SPEND_CAP_CODE or message.startswith(SPEND_CAP_MESSAGE):
            return failed(Code.PROVIDER_QUOTA_EXHAUSTED, "quota")
        after = _seconds(names.get("retry-after"))
        allowed = after is not None and after <= retry_after_max_s
        return failed(Code.PROVIDER_RATE_LIMITED, "rate_limited", transient=allowed, after=after)
    if status == 400:
        if message.startswith(LIMIT_MESSAGES):
            return failed(Code.PROVIDER_QUOTA_EXHAUSTED, "quota")
        if _IMAGE.search(message):
            return failed(Code.PROVIDER_IMAGE_REJECTED, "image")
        return failed(Code.PROVIDER_REQUEST_REJECTED, "rejected")
    if status in (401, 403):
        return failed(Code.PROVIDER_AUTH, "auth")
    if status == 402:
        return failed(Code.PROVIDER_QUOTA_EXHAUSTED, "quota")
    if status == 404:
        return failed(Code.PROVIDER_MODEL_UNAVAILABLE, "model")
    if 400 <= status < 500:
        return failed(Code.PROVIDER_REQUEST_REJECTED, "rejected")
    if status == 529 or error_type == "overloaded_error":
        return failed(Code.PROVIDER_OVERLOADED, "overloaded", transient=True)
    if status == 500:
        return failed(Code.PROVIDER_SERVER_ERROR, "server", transient=True)
    if status == 504:
        return Classification(Outcome.TIMEOUT, Code.PROVIDER_TIMEOUT, True, "timeout", status, error_type, error_code)
    if status > 500:  # every other 5xx: not retried (D-34)
        return failed(Code.PROVIDER_SERVER_ERROR, "server")
    return _unreachable("not_api", status)


def classify_failure(error: BaseException, *, proxy_configured: bool) -> Classification | None:
    """A failure without a response, told apart by the exceptions in its chain (CLAUDE_V3.md 4.6: DNS, proxy and TLS
    apart); None when nothing in the chain is a network failure, so the caller re-raises it as a bug. With a proxy
    configured, a failure to resolve or reach a host is the proxy's."""
    chain = _chain(error)

    def has(*kinds: type[BaseException]) -> bool:
        return any(isinstance(item, kinds) for item in chain)

    if any(isinstance(item, ssl.SSLError) and not isinstance(item, _TLS_WAITS) for item in chain):
        return _unreachable("tls")
    if has(httpx2.ProxyError):
        return _unreachable("proxy")
    if has(socket.gaierror):
        return _unreachable("proxy" if proxy_configured else "dns")
    if has(httpx2.ConnectTimeout):
        return _unreachable("proxy" if proxy_configured else "connect_timeout")
    if has(httpx2.TimeoutException, TimeoutError):
        return Classification(Outcome.TIMEOUT, Code.PROVIDER_TIMEOUT, transient=True, kind="timeout")
    if has(httpx2.ConnectError):
        return _unreachable("proxy" if proxy_configured else "connect")
    if has(httpx2.NetworkError, httpx2.RemoteProtocolError, ConnectionError):
        return _unreachable("connect")
    if has(httpx2.DecodingError):  # a body that cannot be unpacked is not the API's JSON (D-34; I-65)
        return _unreachable("not_api")
    return None


def _message(status: int, body: object, schema_valid: bool | None) -> Classification:
    envelope = read_envelope(body)
    if envelope is None:
        return _unreachable("not_api", status)
    stop, category = envelope.stop_reason, envelope.refusal_category

    def output(outcome: Outcome, code: Code | None, transient: bool, kind: str | None = None) -> Classification:
        return Classification(outcome, code, transient, kind, status, refusal_category=category, stop_reason=stop)

    if stop == "end_turn":
        if envelope.nonblank_text_blocks == 0:
            return output(Outcome.EMPTY, Code.OUTPUT_EMPTY, True)
        if envelope.text_blocks > 1:
            return output(Outcome.SCHEMA_INVALID, Code.OUTPUT_INVALID, True, "text_blocks")
        if schema_valid is None:
            raise ClassifierError("the schema check must run first (wants_schema_check)")
        if schema_valid:
            return output(Outcome.OK, None, False)
        return output(Outcome.SCHEMA_INVALID, Code.OUTPUT_INVALID, True, "schema")
    if stop == "max_tokens":
        return output(Outcome.TRUNCATED, Code.OUTPUT_TRUNCATED, False)
    if stop == "refusal":
        return output(Outcome.REFUSED, Code.OUTPUT_REFUSED, False)
    return output(Outcome.SCHEMA_INVALID, Code.OUTPUT_INVALID, False, "unexpected_stop")


def _unreachable(kind: str, status: int | None = None) -> Classification:
    return Classification(Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE, True, kind, status)


def _seconds(value: str | None) -> float | None:
    # A number of seconds; an HTTP date, text or a negative or non-finite number counts as unreadable.
    try:
        seconds = float(value) if value is not None else None
    except ValueError:
        return None
    return seconds if seconds is not None and math.isfinite(seconds) and seconds >= 0 else None


def _chain(error: BaseException) -> list[BaseException]:
    found: list[BaseException] = []
    seen: set[int] = set()
    pending = [error]
    while pending:
        item = pending.pop()
        if id(item) in seen:
            continue
        seen.add(id(item))
        found.append(item)
        pending += [linked for linked in (item.__cause__, item.__context__) if linked is not None]
    return found


def _count(value: object) -> int | None:
    # A token count: a whole, non-negative int (a bool is not one); anything else is None.
    return value if type(value) is int and value >= 0 else None


def _text(value: object) -> str | None:
    return value if isinstance(value, str) else None
