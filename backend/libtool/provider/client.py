"""The client (S-10; CLAUDE_V3.md 4.5): the one module that imports the `anthropic` SDK (R-24), and only its public
names (decision 1 (b) of CLAUDE_V3_HISTORY.md [DOC r24]). It builds the SDK's async client on the app's own httpx2
transport and sends one attempt through `messages.with_raw_response.create`, returning plain data; the rest of the
provider package never sees an SDK type. The output schema is the SDK's public `transform_schema` of the caller's
model (`output_schema`); the answer's one text block is validated against that model here, with pydantic, and only
after the classifier's envelope check allows it, so a truncated or refused output never reaches the schema.

The SDK gets everything explicitly: the key and the base URL from settings, `max_retries=0`, the attempt and connect
timeouts, OpenTelemetry off (traces and propagation, so no `ANTHROPIC_OPEN_TELEMETRY*` name applies), and an httpx2
client with `trust_env` and redirects off over a transport built from settings alone: a proxy only from
`PROVIDER_PROXY_URL`, a CA file only from `PROVIDER_CA_FILE`, otherwise the OS trust store, never the environment's or
the OS's proxy settings (Q4, owner, 2026-11-07). The factory refuses an `ANTHROPIC_` name in the process environment,
since the SDK reads os.environ itself (`ANTHROPIC_CUSTOM_HEADERS` would add headers to every request).
"""

import os
import socket
import ssl
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, cast

import httpx2
import pydantic
from anthropic import APIStatusError, AsyncAnthropic, transform_schema

from libtool.provider.classify import read_envelope, wants_schema_check
from libtool.settings import Settings, SettingsError, refused_names, require_provider_key


@dataclass(frozen=True)
class Reply:
    """One attempt's HTTP response as plain data: lower-case header names, the body's JSON (None when it is not JSON),
    the schema check's result (None when it did not apply) and the parsed output when the check passed."""

    status: int
    headers: dict[str, str]
    body: object
    schema_valid: bool | None
    parsed: pydantic.BaseModel | None


@dataclass(frozen=True)
class TransportOptions:
    """What the transport is built from: settings only."""

    verify: ssl.SSLContext | bool
    proxy: str | None


class ProviderClient:
    """The SDK's client and one attempt through it; nothing here retries (the adapter decides, D-34)."""

    def __init__(self, sdk: AsyncAnthropic) -> None:
        self._sdk = sdk

    async def send(self, arguments: Mapping[str, object], output_format: type[pydantic.BaseModel]) -> Reply:
        """One attempt with `contract.build_arguments`' arguments; `output_format` is the model the output must
        match. An HTTP error comes back as a Reply; a failure without a response (network, timeout) propagates for
        the classifier."""
        try:
            raw = await self._sdk.messages.with_raw_response.create(**cast(dict[str, Any], arguments))
        except APIStatusError as error:
            return Reply(error.status_code, _headers(error.response.headers), _json(error.response), None, None)
        response = raw.http_response
        body = _json(response)
        envelope = read_envelope(body)
        if envelope is None or not wants_schema_check(envelope):
            return Reply(response.status_code, _headers(response.headers), body, None, None)
        parsed = _validated(body, output_format)
        return Reply(response.status_code, _headers(response.headers), body, parsed is not None, parsed)

    async def close(self) -> None:
        await self._sdk.close()


def output_schema(output_format: type[pydantic.BaseModel]) -> dict[str, object]:
    """The JSON schema sent as `output_config.format`: the SDK's public `transform_schema` of the caller's model, the
    shaping the SDK's own `parse` applies (decision 1 (b))."""
    schema: dict[str, object] = transform_schema(output_format)
    return schema


def transport_options(settings: Settings) -> TransportOptions:
    proxy = settings.provider_proxy_url.get_secret_value() if settings.provider_proxy_url is not None else None
    if settings.provider_ca_file is None:
        return TransportOptions(verify=True, proxy=proxy)
    return TransportOptions(verify=ssl.create_default_context(cafile=settings.provider_ca_file), proxy=proxy)


def build_transport(settings: Settings) -> httpx2.AsyncHTTPTransport:
    options = transport_options(settings)
    return httpx2.AsyncHTTPTransport(
        verify=options.verify, trust_env=False, proxy=options.proxy, retries=0, socket_options=_keepalive()
    )


def build_client(
    settings: Settings,
    *,
    transport: httpx2.AsyncBaseTransport | None = None,
    environ: Mapping[str, str] | None = None,
) -> ProviderClient:
    """The provider client for a process that calls Claude: it requires the key (Q5) and a clean environment (Q3).
    Tests pass a mock transport; the app passes none and gets `build_transport(settings)`."""
    problems = refused_names(os.environ if environ is None else environ, "the environment")
    if problems:
        raise SettingsError(problems)
    key = require_provider_key(settings)
    provider = settings.provider
    timeout = httpx2.Timeout(provider.attempt_timeout_s, connect=provider.connect_timeout_s)
    http = httpx2.AsyncClient(
        transport=transport if transport is not None else build_transport(settings),
        timeout=timeout,
        trust_env=False,
        follow_redirects=False,
    )
    sdk = AsyncAnthropic(
        api_key=key.get_secret_value(),
        base_url=provider.base_url,
        max_retries=0,
        timeout=timeout,
        http_client=http,
        open_telemetry={"traces": False, "propagation": False},
    )
    return ProviderClient(sdk)


def _keepalive() -> list[tuple[int, int, int]]:
    # TCP keep-alive as the SDK's own default client sets it, which the app does not use (Q4): a long call's idle
    # connection survives NATs and proxies (Anthropic's errors page, "Long requests").
    options = [(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)]
    idle = getattr(socket, "TCP_KEEPIDLE", None) or getattr(socket, "TCP_KEEPALIVE", None)  # TCP_KEEPALIVE: macOS
    interval, count = getattr(socket, "TCP_KEEPINTVL", None), getattr(socket, "TCP_KEEPCNT", None)
    for option, value in ((idle, 60), (interval, 60), (count, 5)):
        if option is not None:
            options.append((socket.IPPROTO_TCP, option, value))
    return options


def _validated(body: object, output_format: type[pydantic.BaseModel]) -> pydantic.BaseModel | None:
    # The one text block against the caller's model, in our own code (decision 1 (b)): the parsed output, or None when
    # the text fails the schema (schema_invalid). `wants_schema_check` has already counted exactly one text block.
    content = body.get("content") if isinstance(body, Mapping) else None
    blocks = content if isinstance(content, list) else []
    texts = [block.get("text") for block in blocks if isinstance(block, Mapping) and block.get("type") == "text"]
    if len(texts) != 1 or not isinstance(texts[0], str):
        return None
    try:
        return output_format.model_validate_json(texts[0])
    except pydantic.ValidationError:
        return None


def _headers(headers: httpx2.Headers) -> dict[str, str]:
    return {name.lower(): value for name, value in headers.items()}


def _json(response: httpx2.Response) -> object:
    try:
        return response.json()
    except ValueError:  # json.JSONDecodeError and a body that is not UTF-8 are both ValueErrors
        return None
