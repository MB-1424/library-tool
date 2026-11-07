"""The adapter through the client on httpx2's MockTransport (S-10 round 3): AC-3's wire part, AC-8's log lines, the
attempt loop (the retry count per outcome), the attempt's wall clock and the network settings in use (a proxy from
settings only, trust_env off). Synthetic key, images and texts (R-10, R-11); no SDK import here (R-24); no network
beyond 127.0.0.1."""

import asyncio
import io
import json
import random
import re
import socket
import ssl
from pathlib import Path

import httpx2
import pytest
from fake_api import SYNTHETIC_CA, FakeAPI, Scripted, error, ok
from PIL import Image
from pydantic import BaseModel

from libtool.observability.logs import configure_logging, reset_logging
from libtool.provider.adapter import Adapter, CallResult
from libtool.provider.client import build_client, build_transport, output_schema, transport_options
from libtool.provider.contract import build_arguments
from libtool.provider.types import CallRequest, Code, ImagePart, Outcome
from libtool.settings import LoggingSettings, Settings, SettingsError, load_settings

BACKEND = Path(__file__).resolve().parents[2]
KEY = "-".join(["sk", "ant", "test", "y" * 24])  # synthetic, built at runtime (MF-47)
INSTRUCTION = "Return the synthetic word printed on the image."
LABEL = "Image 1: the title page"


class SyntheticOutput(BaseModel):
    word: str | None


def _jpeg() -> bytes:
    buffer = io.BytesIO()
    Image.effect_noise((96, 96), 64).convert("RGB").save(buffer, format="JPEG", quality=90)
    return buffer.getvalue()


REQUEST = CallRequest(
    model="claude-sonnet-5-5",
    max_tokens=16_000,
    effort="medium",
    thinking="adaptive",
    images=(ImagePart(LABEL, _jpeg()),),
    instruction=INSTRUCTION,
    output_format=SyntheticOutput,
)


class Sleeps(list[float]):
    """The policy's waits, recorded instead of slept."""

    async def __call__(self, seconds: float) -> None:
        self.append(seconds)


def _rng() -> random.Random:
    return random.Random(7)  # noqa: S311 - a seeded jitter, so a run repeats; nothing secret


def _settings(**environ: str) -> Settings:
    return load_settings(BACKEND / "settings.toml", None, {"PROVIDER_API_KEY": KEY, **environ})


def _call(script: list[Scripted], settings: Settings | None = None) -> tuple[CallResult, FakeAPI, Sleeps]:
    used = settings if settings is not None else _settings()
    fake, sleeps = FakeAPI(script), Sleeps()

    async def run() -> CallResult:
        client = build_client(used, transport=fake.transport(), environ={})
        try:
            return await Adapter(used, client, rng=_rng(), sleep=sleeps).call(REQUEST, label="metadata")
        finally:
            await client.close()

    return asyncio.run(run()), fake, sleeps


# --- AC-3, the wire ---------------------------------------------------------------------------------------------------

SDK_HEADERS = {"host", "accept", "accept-encoding", "connection", "user-agent", "content-length", "content-type"}
# The public `transform_schema` of SyntheticOutput (decision 1 (b)): the extra keys refused, every field required.
SCHEMA = {
    "type": "object",
    "title": "SyntheticOutput",
    "properties": {"word": {"anyOf": [{"type": "string"}, {"type": "null"}], "title": "Word"}},
    "additionalProperties": False,
    "required": ["word"],
}


def test_the_wire_body_and_headers_match_the_contract() -> None:
    _, fake, _ = _call([ok()])
    [request] = fake.requests
    assert (request.method, str(request.url)) == ("POST", "https://api.anthropic.com/v1/messages")
    body = fake.body()
    sent = {"model", "max_tokens", "messages", "output_config", "thinking", "service_tier", "inference_geo"}
    assert set(body) == sent
    assert body["messages"] == build_arguments(REQUEST, json_schema=output_schema)["messages"]
    assert (body["model"], body["max_tokens"], body["thinking"]) == ("claude-sonnet-5-5", 16_000, {"type": "adaptive"})
    assert (body["service_tier"], body["inference_geo"]) == ("standard_only", "global")
    assert body["output_config"] == {"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}}
    headers = request.headers
    assert headers["anthropic-version"] == "2026-10-21"
    assert headers["authorization"] == f"Bearer {KEY}"
    others = {name.lower() for name in headers} - SDK_HEADERS - {"anthropic-version", "authorization"}
    assert all(name.startswith("x-stainless-") for name in others), others  # nothing from the environment


def test_the_factory_refuses_an_anthropic_name_in_the_process_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ANTHROPIC_CUSTOM_HEADERS", "X-Synthetic: 1")  # the SDK would add it to every request
    with pytest.raises(SettingsError) as caught:
        build_client(_settings(), transport=FakeAPI([]).transport())
    assert caught.value.problems == [
        "ANTHROPIC_CUSTOM_HEADERS in the environment: the key is read only as PROVIDER_API_KEY and names starting "
        "ANTHROPIC_ are refused (R-11)"
    ]


def test_the_factory_requires_the_key() -> None:
    settings = load_settings(BACKEND / "settings.toml", None, {})
    with pytest.raises(SettingsError, match="PROVIDER_API_KEY: required for calls to Claude"):
        build_client(settings, transport=FakeAPI([]).transport(), environ={})


# --- the attempt loop: one call, the retry count per outcome ----------------------------------------------------------


def test_an_ok_call_returns_the_parsed_output_and_its_cost() -> None:
    result, fake, sleeps = _call([ok()])
    assert (result.outcome, result.code, result.parsed) == (Outcome.OK, None, SyntheticOutput(word="synthetic output"))
    [attempt] = result.attempts
    assert (attempt.request_id, attempt.workspace_id, attempt.returned_model) == (
        "req_synthetic_1",
        "wrkspc_synthetic",
        "claude-sonnet-5-5",
    )
    assert result.cost_micro_usd == 812 * 2 + 204 * 10  # the committed table's Sonnet prices
    assert (len(fake.requests), sleeps) == (1, [])


SPEND_LIMIT = "You have reached your specified API usage limits."


@pytest.mark.parametrize(
    ("first", "requests", "outcome", "code"),
    [
        (error(529, "overloaded_error"), 2, Outcome.OK, None),
        (error(500, "api_error"), 2, Outcome.OK, None),
        (error(504, "timeout_error"), 2, Outcome.OK, None),
        (error(429, "rate_limit_error", headers={"retry-after": "3"}), 2, Outcome.OK, None),
        (ok('{"wrong": 1}'), 2, Outcome.OK, None),
        (ok("not json"), 2, Outcome.OK, None),
        (ok(""), 2, Outcome.OK, None),
        (httpx2.ConnectError("synthetic"), 2, Outcome.OK, None),
        (error(401, "authentication_error"), 1, Outcome.PROVIDER_ERROR, Code.PROVIDER_AUTH),
        (error(400, "invalid_request_error", SPEND_LIMIT), 1, Outcome.PROVIDER_ERROR, Code.PROVIDER_QUOTA_EXHAUSTED),
        (error(429, "rate_limit_error"), 1, Outcome.PROVIDER_ERROR, Code.PROVIDER_RATE_LIMITED),
        (error(502, "api_error"), 1, Outcome.PROVIDER_ERROR, Code.PROVIDER_SERVER_ERROR),
        (ok('{"wo', stop="max_tokens"), 1, Outcome.TRUNCATED, Code.OUTPUT_TRUNCATED),
        (ok("", stop="refusal"), 1, Outcome.REFUSED, Code.OUTPUT_REFUSED),
        (httpx2.Response(403, text="<html>blocked</html>"), 2, Outcome.OK, None),
    ],
    ids=[
        "529, then ok",
        "500, then ok",
        "504, then ok",
        "429 with retry-after 3 s, then ok",
        "schema-invalid, then ok",
        "an output that is not JSON (schema-invalid), then ok",
        "empty, then ok",
        "unreachable, then ok",
        "401: no second attempt",
        "a spend limit: no second attempt",
        "429 without retry-after: no second attempt",
        "502: no second attempt",
        "max_tokens: no second attempt",
        "a refusal: no second attempt",
        "a firewall's HTML 403, then ok (decision 2)",
    ],
)
def test_the_retry_count_per_outcome(first: Scripted, requests: int, outcome: Outcome, code: Code | None) -> None:
    result, fake, sleeps = _call([first, ok()])
    assert (len(fake.requests), len(result.attempts)) == (requests, requests)
    assert (result.outcome, result.code) == (outcome, code)
    assert len(sleeps) == requests - 1 and all(2.0 <= wait <= 4.0 for wait in sleeps)  # 3.0 when retry-after said so


def test_retry_after_is_the_wait() -> None:
    _, fake, sleeps = _call([error(429, "rate_limit_error", headers={"retry-after": "3"}), ok()])
    assert (len(fake.requests), sleeps) == (2, [3.0])


@pytest.mark.parametrize("status", [200, 401, 403, 500, 504])
def test_a_body_that_is_not_the_apis_is_unreachable_whatever_its_status(status: int) -> None:
    # Decision 2 (a), owner, 2026-11-07: a firewall's or proxy's page means the network, one retry, never
    # PROVIDER_AUTH or a timeout.
    page = httpx2.Response(status, text="<html>synthetic</html>")
    result, fake, _ = _call([page, page])
    assert (len(fake.requests), result.outcome, result.code) == (2, Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE)
    assert {(a.classification.kind, a.classification.http_status) for a in result.attempts} == {("not_api", status)}


def test_two_failures_end_with_the_last_code_and_never_a_third_attempt() -> None:
    result, fake, sleeps = _call([error(529, "overloaded_error"), error(500, "api_error"), ok()])
    assert (len(fake.requests), result.outcome, result.code) == (2, Outcome.PROVIDER_ERROR, Code.PROVIDER_SERVER_ERROR)
    assert result.parsed is None and len(sleeps) == 1


def test_the_attempt_timeout_is_a_wall_clock() -> None:
    async def hang(request: httpx2.Request) -> httpx2.Response:
        await asyncio.Event().wait()  # never answers
        raise AssertionError("unreachable")

    fast = _settings()
    fast = fast.model_copy(update={"provider": fast.provider.model_copy(update={"attempt_timeout_s": 0.2})})
    result, fake, sleeps = _call([hang, hang], fast)
    assert (len(fake.requests), result.outcome, result.code) == (2, Outcome.TIMEOUT, Code.PROVIDER_TIMEOUT)
    assert all(attempt.duration_s < 2.0 for attempt in result.attempts) and len(sleeps) == 1


# --- the network settings in use (Q4): the proxy from settings, the environment ignored -------------------------------


def test_the_proxy_comes_from_settings_and_the_environments_is_ignored(monkeypatch: pytest.MonkeyPatch) -> None:
    async def scenario() -> tuple[CallResult, dict[str, list[bytes]]]:
        seen: dict[str, list[bytes]] = {"settings": [], "environment": []}

        async def serve(name: str) -> asyncio.Server:
            async def answer(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
                seen[name].append(await reader.readline())
                writer.write(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n")
                await writer.drain()
                writer.close()

            return await asyncio.start_server(answer, "127.0.0.1", 0)

        configured, other = await serve("settings"), await serve("environment")
        other_url = f"http://127.0.0.1:{other.sockets[0].getsockname()[1]}"
        for name in ("HTTPS_PROXY", "https_proxy", "ALL_PROXY", "all_proxy"):
            monkeypatch.setenv(name, other_url)
        settings = _settings(PROVIDER_PROXY_URL=f"http://127.0.0.1:{configured.sockets[0].getsockname()[1]}")
        client = build_client(settings, environ={})  # the real transport, built from settings
        try:
            return await Adapter(settings, client, rng=_rng(), sleep=Sleeps()).call(REQUEST, label="x"), seen
        finally:
            await client.close()
            for server in (configured, other):
                server.close()
                await server.wait_closed()

    result, seen = asyncio.run(scenario())
    assert (result.outcome, result.code) == (Outcome.UNREACHABLE, Code.PROVIDER_UNREACHABLE)
    assert {attempt.classification.kind for attempt in result.attempts} == {"proxy"}
    assert [line.split()[:2] for line in seen["settings"]] == [[b"CONNECT", b"api.anthropic.com:443"]] * 2
    assert seen["environment"] == []


def test_the_transport_is_built_from_settings_alone(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    ca = tmp_path / "ca.pem"
    ca.write_text(SYNTHETIC_CA, encoding="utf-8")
    settings = _settings(PROVIDER_CA_FILE=str(ca), PROVIDER_PROXY_URL="http://127.0.0.1:3128")
    options = transport_options(settings)
    assert isinstance(options.verify, ssl.SSLContext)
    assert (options.verify.verify_mode, options.verify.check_hostname) == (ssl.CERT_REQUIRED, True)
    subjects = [cert["subject"] for cert in options.verify.get_ca_certs()]
    assert subjects == [((("commonName", "Library Tool synthetic test CA"),),)]  # the file alone, no OS store
    assert (options.proxy, transport_options(_settings()).verify) == ("http://127.0.0.1:3128", True)
    received: dict[str, object] = {}
    monkeypatch.setattr(httpx2, "AsyncHTTPTransport", lambda **given: received.update(given))
    build_transport(settings)
    assert (received["trust_env"], received["proxy"], received["retries"]) == (False, "http://127.0.0.1:3128", 0)
    verify, sockets = received["verify"], received["socket_options"]
    assert isinstance(verify, ssl.SSLContext) and verify.get_ca_certs() == options.verify.get_ca_certs()
    assert isinstance(sockets, list) and (socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1) in sockets


# --- AC-8, the log lines ----------------------------------------------------------------------------------------------

LOGGED = {
    "label", "attempt", "model", "returned_model", "outcome", "code", "kind", "http_status", "error_type",
    "error_code", "stop_reason", "refusal_category", "request_id", "workspace_id", "service_tier", "inference_geo",
    "input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "cost_micro_usd",
    "duration_ms", "retry_after_s",
}  # fmt: skip


def test_a_body_that_is_not_json_is_logged_by_its_status_and_kind_only() -> None:
    # Decision 2 (a) of [DOC r24], owner, 2026-11-07: never the page's text, at DEBUG either.
    stream = io.StringIO()
    settings = _settings().model_copy(update={"logging": LoggingSettings(level="DEBUG")})
    configure_logging(settings, stream=stream)
    try:
        _call([httpx2.Response(403, text="<html>synthetic firewall page</html>"), ok()], settings)
    finally:
        reset_logging()
    lines = [json.loads(line) for line in stream.getvalue().splitlines()]
    [failed, _] = [line["fields"] for line in lines if line["event"] == "provider attempt"]
    assert (failed["http_status"], failed["kind"], failed["code"]) == (403, "not_api", "PROVIDER_UNREACHABLE")
    assert "error_body" not in failed and "synthetic firewall page" not in stream.getvalue()


def test_one_redacted_line_per_attempt_and_nothing_secret_even_at_debug() -> None:
    stream = io.StringIO()
    settings = _settings().model_copy(update={"logging": LoggingSettings(level="DEBUG")})
    configure_logging(settings, stream=stream)
    try:
        _call([error(529, "overloaded_error"), ok()], settings)
    finally:
        reset_logging()
    lines = [json.loads(line) for line in stream.getvalue().splitlines()]
    attempts = [line for line in lines if line["event"] == "provider attempt"]
    assert [(line["level"], line["logger"], line["fields"]["attempt"]) for line in attempts] == [
        ("WARNING", "libtool.provider", 1),
        ("INFO", "libtool.provider", 2),
    ]
    failed, succeeded = attempts[0]["fields"], attempts[1]["fields"]
    assert set(failed) == LOGGED | {"error_body"} and set(succeeded) == LOGGED
    assert (failed["code"], failed["request_id"], failed["error_body"]["error"]["type"]) == (
        "PROVIDER_OVERLOADED",
        "req_synthetic_0",
        "overloaded_error",
    )
    assert (succeeded["outcome"], succeeded["request_id"], succeeded["workspace_id"]) == (
        "ok",
        "req_synthetic_1",
        "wrkspc_synthetic",
    )
    assert (succeeded["input_tokens"], succeeded["output_tokens"], succeeded["cost_micro_usd"]) == (812, 204, 3664)
    assert (succeeded["service_tier"], succeeded["inference_geo"]) == ("standard", "global")
    assert {"anthropic._base_client", "httpx2"} <= {line["logger"] for line in lines}  # their own lines, redacted too
    text = stream.getvalue()
    assert KEY not in text
    assert not re.search(r"[A-Za-z0-9+/=]{256,}", text)  # the image's base64 never leaves
    for value in (INSTRUCTION, LABEL, "synthetic output"):
        assert value not in text
