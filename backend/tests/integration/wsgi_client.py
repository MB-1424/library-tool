"""A request to one of the owner's local pages (evals/local_page.py) through its WSGI app, for the tests of the ds@v2
kit's page and of the blind sitting's."""

import io
from collections.abc import Callable
from typing import Any
from wsgiref.types import StartResponse

from evals.local_page import LocalApp

PORT = 8765
Response = tuple[str, dict[str, str], bytes]


def call(app: LocalApp, path: str = "/", *, method: str = "GET", body: bytes = b"", **headers: str) -> Response:
    route, _, query = path.partition("?")
    environ: dict[str, Any] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": route,
        "QUERY_STRING": query,
        "HTTP_HOST": f"127.0.0.1:{PORT}",
        "REMOTE_ADDR": "127.0.0.1",
        "CONTENT_LENGTH": str(len(body)),
        "wsgi.input": io.BytesIO(body),
    } | headers
    seen: dict[str, Any] = {}

    def start(status: str, sent: list[tuple[str, str]], exc_info: Any = None) -> Callable[[bytes], object]:
        seen["status"], seen["headers"] = status, dict(sent)
        return lambda data: None

    starter: StartResponse = start
    chunks = app(environ, starter)
    return seen["status"], seen["headers"], b"".join(chunks)
