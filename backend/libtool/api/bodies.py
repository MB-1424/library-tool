"""How much of a request is taken in (S-20; CLAUDE_V3.md 4.9, 4.10): the innermost layer, behind the guards. It counts a
body while a route reads it, whatever length the sender names, and a body that no route reads it leaves alone.

Starlette 1.11.2 has such a limit of its own, but where the sender names a length it answers in plain text, for any
address and without a code or a reference (4.9)."""

from starlette.datastructures import Headers
from starlette.requests import Request
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from libtool.api.errors import ErrorCode, Refusal, refused


class BodyLimit:
    """Every body may have `most` bytes, but for a photo, which its route takes in with `photo_in`. One that is larger,
    and a sender who goes away halfway, end the request here, whatever the route makes of it."""

    def __init__(self, app: ASGIApp, most: int) -> None:
        self.app = app
        self._most = most

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        body = scope["state"]["body"] = _Body(Headers(scope=scope).get("content-length"), receive)
        body.allow(self._most, Refusal(ErrorCode.REQUEST_INVALID, f"the body is larger than {self._most:,} bytes"))

        async def sending(message: Message) -> None:
            if not body.broken_off:
                await send(message)

        try:
            await self.app(scope, body.receive, sending)
        except Exception:
            if not body.broken_off:
                raise
        if body.refusal is not None:
            await refused(scope, body.refusal)(scope, receive, send)


class _BrokenOff(Exception):
    """No more of the body is read. It only leads out of the route."""


class _Body:
    def __init__(self, named_length: str | None, receive: Receive) -> None:
        self.broken_off = False
        self.refusal: Refusal | None = None  # none for a sender who is gone: there is nobody to answer
        self._receive = receive
        self._named = int(named_length) if named_length and named_length.isdecimal() else 0
        self._taken, self._whole = 0, False

    def allow(self, most: int, otherwise: Refusal) -> None:
        self._most, self._otherwise = most, otherwise

    async def receive(self) -> Message:
        if self._whole:
            return await self._receive()
        if self._named > self._most:
            raise self._break_off(self._otherwise)
        message = await self._receive()
        if message["type"] != "http.request":
            raise self._break_off(None)
        self._taken += len(message.get("body", b""))
        if self._taken > self._most:
            raise self._break_off(self._otherwise)
        self._whole = not message.get("more_body", False)
        return message

    def _break_off(self, refusal: Refusal | None) -> _BrokenOff:
        self.broken_off, self.refusal = True, refusal
        return _BrokenOff()


async def photo_in(request: Request, most: int) -> bytes:
    """The whole body as one photo, which stays in memory (D-21)."""
    body: _Body = request.state.body
    body.allow(most, Refusal(ErrorCode.IMAGE_TOO_LARGE, f"the photo is larger than {most:,} bytes"))
    return await request.body()
