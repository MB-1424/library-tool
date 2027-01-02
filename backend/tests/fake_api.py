"""A fake of the Messages API on httpx2's MockTransport and one adapter call through it (S-10; CLAUDE_V3.md 4.14): it
answers a script of synthetic responses or failures and keeps every request it receives, so a test reads the wire and
counts the attempts. The wire tests and the fault scenarios share the synthetic request, settings and call below. No
network; no SDK import (R-24); synthetic key, image and texts (R-10, R-11)."""

import asyncio
import io
import json
import random
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx2
from PIL import Image
from pydantic import BaseModel

from libtool.provider.adapter import Adapter, CallResult
from libtool.provider.client import build_client
from libtool.provider.types import CallRequest, ImagePart
from libtool.settings import Settings, load_settings

Scripted = httpx2.Response | BaseException | Callable[[httpx2.Request], Awaitable[httpx2.Response]]
USAGE = {
    "input_tokens": 812,
    "output_tokens": 204,
    "cache_creation_input_tokens": 0,
    "cache_read_input_tokens": 0,
    "service_tier": "standard",
    "inference_geo": "global",
}
OUTPUT = '{"word": "synthetic output"}'
# tests/unit/test_provider_settings.py's synthetic CA certificate, copied: the two test folders import nothing from each
# other (each is its own import root under pytest and mypy).
SYNTHETIC_CA = """-----BEGIN CERTIFICATE-----
MIIBmDCCAT6gAwIBAgIUQ342Re31u0RGlqmVXDEhtackvbAwCgYIKoZIzj0EAwIw
KTEnMCUGA1UEAwweTGlicmFyeSBUb29sIHN5bnRoZXRpYyB0ZXN0IENBMCAXDTI2
MTEwNzA1NTQyMFoYDzIxMjYxMDE0MDU1NDIwWjApMScwJQYDVQQDDB5MaWJyYXJ5
IFRvb2wgc3ludGhldGljIHRlc3QgQ0EwWTATBgcqhkjOPQIBBggqhkjOPQMBBwNC
AAR01khKWZ6HCA2972g/CWsb+cXpDh+6+UJ1HxeJZtJJJy8vaMuGSlnDfPRP/80k
LanyLBgZ6SSVHGmRZerMyynro0IwQDAdBgNVHQ4EFgQUBRBrfPScrWviTIYrlRu4
+3HI3K0wDwYDVR0TAQH/BAUwAwEB/zAOBgNVHQ8BAf8EBAMCAQYwCgYIKoZIzj0E
AwIDSAAwRQIhAOocNXLRK/xfq79BS/hAVDAwUxamxg/y8bO9Z4gX3dfMAiB5LKQO
lZMbmWjXsSXwpRu4cuqQkObEEUju0luEPFA/VA==
-----END CERTIFICATE-----
"""


def message(
    text: str = OUTPUT,
    *,
    stop: str = "end_turn",
    content: list[dict[str, Any]] | None = None,
    stop_details: dict[str, Any] | None = None,
    model: str = "claude-sonnet-5-5",
) -> dict[str, Any]:
    """A message body: one text block, or the `content` given (a thinking block, say)."""
    return {
        "type": "message",
        "id": "msg_synthetic",
        "role": "assistant",
        "model": model,
        "content": content if content is not None else [{"type": "text", "text": text}],
        "stop_reason": stop,
        "stop_sequence": None,
        "stop_details": stop_details,
        "usage": USAGE,
    }


def ok(
    text: str = OUTPUT,
    *,
    stop: str = "end_turn",
    request_id: str = "req_synthetic_1",
    content: list[dict[str, Any]] | None = None,
    stop_details: dict[str, Any] | None = None,
    model: str = "claude-sonnet-5-5",
) -> httpx2.Response:
    headers = {"request-id": request_id, "anthropic-workspace-id": "wrkspc_synthetic"}
    body = message(text, stop=stop, content=content, stop_details=stop_details, model=model)
    return httpx2.Response(200, json=body, headers=headers)


class _Damaged(httpx2.AsyncByteStream):
    async def __aiter__(self) -> AsyncIterator[bytes]:
        yield b"synthetic, and no gzip"


def damaged() -> httpx2.Response:
    """An answer whose body says that it is packed and cannot be unpacked; that shows only when it is read (I-65)."""
    return httpx2.Response(200, headers={"content-encoding": "gzip"}, stream=_Damaged())


def error(
    status: int,
    error_type: str,
    text: str = "synthetic",
    *,
    headers: dict[str, str] | None = None,
    error_code: str | None = None,
) -> httpx2.Response:
    """The API's own error shape; `error_code` goes in `error.details`, as the spend-cap 429 carries it."""
    inner: dict[str, Any] = {"type": error_type, "message": text}
    if error_code is not None:
        inner["details"] = {"error_code": error_code}
    body = {"type": "error", "error": inner, "request_id": "req_synthetic_0"}
    return httpx2.Response(status, json=body, headers={"request-id": "req_synthetic_0", **(headers or {})})


@dataclass
class FakeAPI:
    script: list[Scripted]
    requests: list[httpx2.Request] = field(default_factory=list)

    async def handle(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(request)
        if not self.script:
            raise AssertionError("the fake API has no scripted response left")
        item = self.script.pop(0)
        if isinstance(item, BaseException):
            raise item
        if isinstance(item, httpx2.Response):
            return item
        return await item(request)

    def transport(self) -> httpx2.MockTransport:
        return httpx2.MockTransport(self.handle)

    def body(self, index: int = 0) -> dict[str, Any]:
        loaded: dict[str, Any] = json.loads(self.requests[index].content)
        return loaded


@dataclass
class RoutedAPI:
    """A fake for concurrent calls (S-11's service): each request is answered from the script of the label of its first
    image, since the calls arrive in no fixed order. With `together` set, no answer leaves until that many requests are
    in flight, which only calls that run at the same time can reach."""

    routes: dict[str, list[Scripted]]
    together: int = 0
    requests: list[tuple[str, dict[str, Any]]] = field(default_factory=list)
    raw: dict[str, bytes] = field(default_factory=dict)  # each label's last request, as its exact bytes
    _all_in: asyncio.Event = field(default_factory=asyncio.Event)

    async def handle(self, request: httpx2.Request) -> httpx2.Response:
        body: dict[str, Any] = json.loads(request.content)
        label = str(body["messages"][0]["content"][0]["text"])
        self.requests.append((label, body))
        self.raw[label] = request.content
        if len(self.requests) >= self.together:
            self._all_in.set()
        await self._all_in.wait()
        script = self.routes.get(label)
        if not script:
            raise AssertionError(f"the fake API has no scripted response left for {label!r}")
        item = script.pop(0)
        if isinstance(item, BaseException):
            raise item
        if isinstance(item, httpx2.Response):
            return item
        return await item(request)

    def transport(self) -> httpx2.MockTransport:
        return httpx2.MockTransport(self.handle)

    def counts(self) -> dict[str, int]:
        """Requests received per label."""
        counted: dict[str, int] = {}
        for label, _ in self.requests:
            counted[label] = counted.get(label, 0) + 1
        return counted


# --- one call through the fake ----------------------------------------------------------------------------------------

BACKEND = Path(__file__).resolve().parents[1]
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


class Clock:
    """A monotonic clock the test moves on, so an attempt can take 900 s without anyone waiting."""

    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def seeded_rng() -> random.Random:
    return random.Random(7)  # noqa: S311 - a seeded jitter, so a run repeats; nothing secret


def provider_settings(**environ: str) -> Settings:
    return load_settings(BACKEND / "settings.toml", None, {"PROVIDER_API_KEY": KEY, **environ})


def at_debug(settings: Settings) -> Settings:
    return settings.model_copy(update={"logging": settings.logging.model_copy(update={"level": "DEBUG"})})


def run_call(
    script: list[Scripted], settings: Settings | None = None, *, clock: Clock | None = None
) -> tuple[CallResult, FakeAPI, Sleeps]:
    """One adapter call with REQUEST on a fake that answers `script`: the result, the fake and the waits."""
    used = settings if settings is not None else provider_settings()
    fake, sleeps = FakeAPI(script), Sleeps()

    async def run() -> CallResult:
        client = build_client(used, transport=fake.transport(), environ={})
        adapter = Adapter(used, client, rng=seeded_rng(), sleep=sleeps, clock=clock)
        try:
            return await adapter.call(REQUEST, label="metadata")
        finally:
            await client.close()

    return asyncio.run(run()), fake, sleeps
