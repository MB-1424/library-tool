"""Who may ask (S-19; D-20; CLAUDE_V3.md 4.10): two layers between the headers and the routes. Both refuse before a
route is looked for and before a body is read, so an upload that nobody may make is never taken in."""

from collections.abc import Callable
from datetime import datetime
from typing import Annotated

from fastapi import Depends, Request
from starlette.concurrency import run_in_threadpool
from starlette.datastructures import Headers
from starlette.requests import HTTPConnection
from starlette.types import ASGIApp, Receive, Scope, Send

from libtool.api.errors import ErrorCode, Refusal, database_failed, refused
from libtool.auth.accounts import Account
from libtool.auth.sessions import Sessions
from libtool.db.errors import DatabaseError

type Clock = Callable[[], datetime]

# A browser sends a cookie to every port of one address, so its name says whose it is.
COOKIE = "library_tool_login"
# What answers without a login (R-30). Everything else under /api needs one, a route that a later step adds included.
OPEN = {
    ("GET", "/api/health"),
    ("GET", "/api/health/ready"),
    ("GET", "/api/config/public"),
    ("GET", "/api/auth/state"),
    ("POST", "/api/auth/login"),
    ("POST", "/api/auth/setup"),
}


class OwnPage:
    """Lets in only what is sent to the app's own address and, when it could change something, by the app's own page.
    A page of another site, or of another program on this machine (another port), can send a request too; it cannot add
    a header to it unasked, and a browser says where it comes from."""

    def __init__(self, app: ASGIApp, address: str) -> None:
        self.app = app
        self._address = address
        self._ours = {"origin": f"http://{address}", "sec-fetch-site": "same-origin"}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and (code := self._refuses(scope["method"], Headers(scope=scope))):
            await refused(scope, Refusal(code))(scope, receive, send)
            return
        await self.app(scope, receive, send)

    def _refuses(self, method: str, headers: Headers) -> ErrorCode | None:
        if headers.getlist("host") != [self._address]:
            return ErrorCode.HOST_REJECTED
        if method == "GET":
            return None
        foreign = any(sent != own for name, own in self._ours.items() for sent in headers.getlist(name))
        return ErrorCode.CSRF_REJECTED if foreign or not headers.get("x-requested-with") else None


class LoginNeeded:
    """Closed by default: it goes by the address and not by the route, so that no route can be forgotten."""

    def __init__(self, app: ASGIApp, sessions: Sessions, clock: Clock) -> None:
        self.app = app
        self._sessions, self._clock = sessions, clock

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and _is_closed(scope["method"], scope["path"]):
            try:
                account = await run_in_threadpool(login_of, HTTPConnection(scope), self._sessions, self._clock())
            except DatabaseError as error:
                await database_failed(scope, error)(scope, receive, send)
                return
            if account is None:
                await refused(scope, Refusal(ErrorCode.AUTH_REQUIRED))(scope, receive, send)
                return
            scope["state"]["account"] = account
        await self.app(scope, receive, send)


def _is_closed(method: str, path: str) -> bool:
    return (path == "/api" or path.startswith("/api/")) and (method, path) not in OPEN


def login_of(request: HTTPConnection, sessions: Sessions, now: datetime) -> Account | None:
    token = request.cookies.get(COOKIE)
    return sessions.account(token, now) if token else None


async def _asking(request: Request) -> Account:
    account: Account = request.state.account
    return account


Asking = Annotated[Account, Depends(_asking)]  # in a route: the account that asks, which `LoginNeeded` found
