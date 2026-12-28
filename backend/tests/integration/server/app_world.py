"""What the app's tests share (S-18 round 4): the app on a synthetic DATA_DIR, asked as its own page would ask it but
without an open port, and its log as it is written, redacted. No test reads backend/.env: the settings come from
settings.toml and what a test says itself."""

import asyncio
import io
import json
import logging
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import httpx2
from database_world import BACKEND, PATIENT, started
from fastapi import FastAPI

from libtool.api.app import create_app
from libtool.db.database import Database
from libtool.observability.logs import configure_logging, reset_logging
from libtool.server_settings import DatabaseSettings
from libtool.settings import Settings, load_settings

# Synthetic, and built at runtime, so that no committed text looks like a key.
KEY = "-".join(["sk", "ant", "test", "y" * 24])
OWN = "127.0.0.1:8000"  # the address in settings.toml, which every request must name (S-19)


def settings_for(data_dir: Path, /, **changes: object) -> Settings:
    environ = {"DATA_DIR": str(data_dir), "PROVIDER_API_KEY": KEY}
    return load_settings(BACKEND / "settings.toml", None, environ).model_copy(update=changes)


@contextmanager
def app_on(
    data_dir: Path, settings: DatabaseSettings = PATIENT, backup_dir: Path | None = None
) -> Iterator[tuple[FastAPI, Database]]:
    with started(data_dir, settings=settings, backup_dir=backup_dir) as database:
        yield create_app(settings_for(data_dir), database), database


def client(app: FastAPI) -> httpx2.AsyncClient:
    """An error that leaves the app reaches the test, as it would reach uvicorn."""
    transport, ours = httpx2.ASGITransport(app=app), {"X-Requested-With": "synthetic page"}
    return httpx2.AsyncClient(transport=transport, base_url=f"http://{OWN}", headers=ours)


def ask(app: FastAPI, method: str, address: str, **more: Any) -> httpx2.Response:
    async def once() -> httpx2.Response:
        async with client(app) as http:
            return await http.request(method, address, **more)

    return asyncio.run(once())


@contextmanager
def log_of(settings: Settings) -> Iterator[io.StringIO]:
    console, asking = io.StringIO(), logging.getLogger("httpx2")
    configure_logging(settings, stream=console)
    asking.setLevel(logging.WARNING)  # the tests' own client: it logs each address it asks
    try:
        yield console
    finally:
        asking.setLevel(logging.NOTSET)
        reset_logging()


def lines(text: str) -> list[dict[str, Any]]:
    return [json.loads(line) for line in text.splitlines()]


def told_in(said: str, texts: Iterable[str]) -> list[str]:
    """Which of the texts are in what was said, whole or by their first word; the log writes Arabic as escapes."""
    said = said.encode("ascii", "backslashreplace").decode("unicode_escape")
    return [text for text in texts if text in said or text.split()[0] in said]
