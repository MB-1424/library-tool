"""The backend runs on Python 3.14 inside a virtual environment (D-24), never the V2 venv's 3.13 (I-43), and the
server's packages (S-18) answer a request on each system the CI runs."""

import asyncio
import sys

import httpx2
import uvicorn
from fastapi import FastAPI


def test_runs_on_python_314_inside_a_venv() -> None:
    assert sys.version_info[:2] == (3, 14)
    assert sys.prefix != sys.base_prefix


def test_the_servers_packages_answer_without_a_test_package_of_their_own() -> None:
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    @app.get("/synthetic")
    async def synthetic() -> dict[str, bool]:
        return {"ok": True}

    async def ask() -> list[tuple[int, object]]:
        transport = httpx2.ASGITransport(app=app)
        async with httpx2.AsyncClient(transport=transport, base_url="http://127.0.0.1") as client:
            answers = [await client.get("/synthetic"), await client.get("/docs")]
        return [(answer.status_code, answer.json()) for answer in answers]

    assert asyncio.run(ask()) == [(200, {"ok": True}), (404, {"detail": "Not Found"})]
    config = uvicorn.Config(app, host="127.0.0.1", port=0, log_config=None)  # its protocol modules load; no port opens
    config.load()
    assert config.loaded
