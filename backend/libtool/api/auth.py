"""The account's routes (S-19; CLAUDE_V3.md 4.9, 4.10): the first setup, login, logout, the name and the password. What
they decide is in libtool/auth/; here it gets its codes, and the cookie that alone holds the token. The log names an
account by its number, never by its name (4.3)."""

import asyncio
import logging
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from ipaddress import ip_address
from typing import Annotated, Literal

from fastapi import APIRouter, Request, Response
from pydantic import AfterValidator, BaseModel, ConfigDict
from pydantic_core import PydanticCustomError
from starlette.concurrency import run_in_threadpool

from libtool.api.errors import ErrorCode, Refusal, ref_of
from libtool.api.guards import COOKIE, Asking, Clock, login_of
from libtool.auth.accounts import Account, any_account, is_valid_display_name, rename
from libtool.auth.passwords import is_valid_password, is_valid_username
from libtool.auth.sessions import Sessions
from libtool.auth.throttle import TooManyTries
from libtool.db.database import Database
from libtool.settings import Settings

logger = logging.getLogger(__name__)


def _that(rule: Callable[[str], bool]) -> AfterValidator:
    def check(value: str) -> str:
        if not rule(value):
            raise PydanticCustomError("not_allowed", "not allowed")
        return value

    return AfterValidator(check)


class _Sent(BaseModel):
    model_config = ConfigDict(extra="forbid")


DisplayName = Annotated[str, _that(is_valid_display_name)]
NewPassword = Annotated[str, _that(is_valid_password)]


class Setup(_Sent):
    username: Annotated[str, _that(is_valid_username)]
    password: NewPassword
    display_name: DisplayName


class Login(_Sent):
    """Without rules: a name or a password that cannot be anyone's gets the same answer as a wrong one."""

    username: str
    password: str


class NameChange(_Sent):
    display_name: DisplayName


class PasswordChange(_Sent):
    current_password: str
    new_password: NewPassword


class Me(BaseModel):
    username: str
    display_name: str
    role: str | None


class AuthState(BaseModel):
    """`setup`: there is no account yet. `login`: there is one, and this browser is not logged in."""

    state: Literal["setup", "login", "logged_in"]
    account: Me | None = None


def auth_routes(settings: Settings, database: Database, sessions: Sessions, clock: Clock) -> APIRouter:
    router = APIRouter()
    # Every hash is worked out in this one thread: each takes 128 MiB, so two at once never happen, whoever asks and
    # whoever gives up waiting. Those who wait stand in its queue and hold no thread that another request could use.
    hashing = ThreadPoolExecutor(1, "password")

    async def begin(work: Callable[[], str | None], otherwise: Refusal, response: Response) -> Account:
        """Do the work that begins a login, put its token into the cookie and say whose it is."""
        try:
            token = await asyncio.get_running_loop().run_in_executor(hashing, work)
        except TooManyTries as held:
            raise Refusal(ErrorCode.AUTH_RATE_LIMITED, headers={"Retry-After": str(held.seconds)}) from None
        if token is None:
            raise otherwise
        account = await run_in_threadpool(sessions.account, token, clock())
        if account is None:  # it has ended in the meantime, by a new password from another browser
            raise Refusal(ErrorCode.AUTH_REQUIRED)
        response.set_cookie(
            COOKIE, token, max_age=settings.login.longest_days * 86_400, path="/", httponly=True, samesite="strict"
        )
        return account

    @router.get("/api/auth/state", operation_id="get_auth_state")
    def state(request: Request) -> AuthState:
        account = login_of(request, sessions, clock())
        if account is not None:
            return _logged_in(account)
        return AuthState(state="login" if any_account(database) else "setup")

    @router.post("/api/auth/setup", operation_id="set_up")
    async def set_up(sent: Setup, request: Request, response: Response) -> AuthState:
        if not ip_address(settings.server.host).is_loopback:  # else whoever comes first from the network is the admin
            raise Refusal(ErrorCode.FORBIDDEN, "the account is made while the program serves this machine alone")
        account = await begin(
            lambda: sessions.set_up(sent.username, sent.password, sent.display_name, clock()),
            Refusal(ErrorCode.FORBIDDEN, "there is an account already"),
            response,
        )
        logger.info("the account was made", extra={"ref": ref_of(request.scope), "account": account.id})
        return _logged_in(account)

    @router.post("/api/auth/login", operation_id="log_in")
    async def log_in(sent: Login, request: Request, response: Response) -> AuthState:
        account = await begin(
            lambda: sessions.log_in(sent.username, sent.password, clock()),
            Refusal(ErrorCode.AUTH_INVALID_CREDENTIALS),
            response,
        )
        logger.info("a login began", extra={"ref": ref_of(request.scope), "account": account.id})
        return _logged_in(account)

    @router.post("/api/auth/logout", operation_id="log_out")
    def log_out(asking: Asking, request: Request, response: Response) -> AuthState:
        sessions.log_out(request.cookies[COOKIE])
        response.delete_cookie(COOKIE, path="/", httponly=True, samesite="strict")
        logger.info("a login ended", extra={"ref": ref_of(request.scope), "account": asking.id})
        return AuthState(state="login")

    @router.patch("/api/me", operation_id="change_name")
    def change_name(sent: NameChange, asking: Asking) -> Me:
        return _shown(rename(database, asking.id, sent.display_name))

    @router.post("/api/me/password", operation_id="change_password")
    async def change_password(sent: PasswordChange, asking: Asking, request: Request, response: Response) -> AuthState:
        account = await begin(
            lambda: sessions.change_password(asking.id, sent.current_password, sent.new_password, clock()),
            Refusal(ErrorCode.AUTH_INVALID_CREDENTIALS, "the current password is wrong"),
            response,
        )
        logger.info("a password was changed", extra={"ref": ref_of(request.scope), "account": account.id})
        return _logged_in(account)

    return router


def _shown(account: Account) -> Me:
    return Me(username=account.username, display_name=account.display_name, role=account.role)


def _logged_in(account: Account) -> AuthState:
    return AuthState(state="logged_in", account=_shown(account))
