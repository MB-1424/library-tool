"""The road to Claude that all readings share (S-22; CLAUDE_V3.md 4.5): one client for the whole program, made when the
first reading needs it, so that a program without a key starts all the same."""

import asyncio
from collections.abc import Awaitable, Callable, Mapping

import httpx2

from libtool.extraction.service import ExtractionService
from libtool.provider.adapter import Adapter
from libtool.provider.client import ProviderClient, build_client
from libtool.settings import Settings


class Claude:
    """`transport`, `environ` and `sleep` are for the tests: an answer made up on this machine, and no wait between two
    attempts."""

    def __init__(
        self,
        settings: Settings,
        *,
        transport: httpx2.AsyncBaseTransport | None = None,
        environ: Mapping[str, str] | None = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self.has_key = settings.provider_api_key is not None
        self._settings, self._transport, self._environ, self._sleep = settings, transport, environ, sleep
        self._client: ProviderClient | None = None
        self._service: ExtractionService | None = None

    def service(self) -> ExtractionService:
        """The same one each time; it needs the key."""
        if self._service is None:
            self._client = build_client(self._settings, transport=self._transport, environ=self._environ)
            adapter = Adapter(self._settings, self._client, sleep=self._sleep)
            self._service = ExtractionService(adapter, self._settings.extraction)
        return self._service

    async def close(self) -> None:
        if self._client is not None:
            await self._client.close()
