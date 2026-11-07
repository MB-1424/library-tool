"""A fake of the Messages API on httpx2's MockTransport (S-10; CLAUDE_V3.md 4.14): it answers a script of synthetic
responses or failures and keeps every request it receives, so a test reads the wire and counts the attempts. No
network; no SDK import (R-24)."""

import json
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from typing import Any

import httpx2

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


def message(text: str = OUTPUT, *, stop: str = "end_turn") -> dict[str, Any]:
    return {
        "type": "message",
        "id": "msg_synthetic",
        "role": "assistant",
        "model": "claude-sonnet-5-5",
        "content": [{"type": "text", "text": text}],
        "stop_reason": stop,
        "stop_sequence": None,
        "stop_details": None,
        "usage": USAGE,
    }


def ok(text: str = OUTPUT, *, stop: str = "end_turn", request_id: str = "req_synthetic_1") -> httpx2.Response:
    headers = {"request-id": request_id, "anthropic-workspace-id": "wrkspc_synthetic"}
    return httpx2.Response(200, json=message(text, stop=stop), headers=headers)


def error(
    status: int, error_type: str, text: str = "synthetic", *, headers: dict[str, str] | None = None
) -> httpx2.Response:
    body = {"type": "error", "error": {"type": error_type, "message": text}, "request_id": "req_synthetic_0"}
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
