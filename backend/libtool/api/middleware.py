"""What surrounds every request (S-18; CLAUDE_V3.md 4.9 to 4.11), from the outside in: `LastCatch`, `RequestLine`,
`SecurityHeaders`, then the routes.

S-19's checks of the host and of X-Requested-With, and S-20's limit on a body, go inside these three: a request they
refuse then has a reference, a log line and the headers like any other."""

import logging
import secrets
from time import perf_counter

from starlette.datastructures import MutableHeaders
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from libtool.api.errors import ErrorCode, error_answer
from libtool.observability.faults import fault

REF_HEADER = "X-Request-ID"
# Only the app's own files load in its pages, no other page may show it in a frame, and no link tells where it led from.
HEADERS = {
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
    "Referrer-Policy": "no-referrer",
}
logger = logging.getLogger(__name__)


class LastCatch:
    """An error that nothing else caught becomes INTERNAL with the reference alone, and one log line that holds its type
    and places, not its text; so does one of the app's own start or end, which has no answer."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        begun = False

        async def sending(message: Message) -> None:
            nonlocal begun
            begun = True
            if scope["type"] == "lifespan":
                message.pop("message", None)  # the error's whole text, which uvicorn would write into the log
            await send(message)

        try:
            await self.app(scope, receive, sending)
        except Exception as error:
            told = {"code": ErrorCode.INTERNAL, "fault": fault(error)}
            if scope["type"] != "http":
                logger.error("the app's own start or end failed by a fault of this program", extra=told)
                raise
            ref = scope.get("state", {}).get("ref") or secrets.token_hex(6)
            logger.error("a request failed by a fault of this program", extra=told | {"ref": ref})
            if not begun:  # else the answer stays cut off, and uvicorn closes the connection
                await error_answer(ErrorCode.INTERNAL, ref, headers=HEADERS | {REF_HEADER: ref})(scope, receive, send)


class RequestLine:
    """Gives the request its reference, never the client's own, and writes its one log line: the route's pattern, not
    the address, which may hold anything, as may the query and the body."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        ref = secrets.token_hex(6)
        scope.setdefault("state", {})["ref"] = ref
        began = perf_counter()
        status: int | None = None  # nobody was answered, as when the browser is gone

        async def sending(message: Message) -> None:
            nonlocal status
            if message["type"] == "http.response.start":
                status = message["status"]
                MutableHeaders(scope=message)[REF_HEADER] = ref
            await send(message)

        try:
            await self.app(scope, receive, sending)
        except Exception:
            status = status or 500  # what the last catch answers
            raise
        finally:
            route = getattr(scope.get("route"), "path_format", None)
            line = {"ref": ref, "method": scope["method"], "route": route, "status": status}
            logger.info("request", extra=line | {"ms": round((perf_counter() - began) * 1000, 1)})


class SecurityHeaders:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        async def sending(message: Message) -> None:
            if message["type"] == "http.response.start":
                MutableHeaders(scope=message).update(HEADERS)
            await send(message)

        await self.app(scope, receive, sending)
