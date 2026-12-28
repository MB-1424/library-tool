"""The one shape of every error answer (S-18; CLAUDE_V3.md 4.9, 4.12): {"error": {code, stage, retryable, ref, detail}}.

`ref` is the answer's X-Request-ID, and the log lines of that request hold it too. `detail` is a fixed text or the names
of fields, never a path, a value or an exception's own text (R-16): those who may see more read the log."""

import logging
import re
from collections.abc import Callable, Coroutine, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException
from starlette.requests import Request
from starlette.responses import Response
from starlette.types import Scope

from libtool.db.errors import DatabaseError, DatabaseErrorCode

_MAX_FIELDS = 20
_OUR_NAMES = re.compile(r"[a-z][a-z0-9_]{0,39}")
logger = logging.getLogger(__name__)


class ErrorCode(StrEnum):
    """The codes that an answer can hold so far; each step adds its own (4.12)."""

    REQUEST_INVALID = "REQUEST_INVALID"
    FORBIDDEN = "FORBIDDEN"
    NOT_FOUND = "NOT_FOUND"
    METHOD_NOT_ALLOWED = "METHOD_NOT_ALLOWED"
    PRECONDITION_REQUIRED = "PRECONDITION_REQUIRED"
    AUTH_REQUIRED = "AUTH_REQUIRED"
    AUTH_INVALID_CREDENTIALS = "AUTH_INVALID_CREDENTIALS"
    AUTH_RATE_LIMITED = "AUTH_RATE_LIMITED"
    CSRF_REJECTED = "CSRF_REJECTED"
    HOST_REJECTED = "HOST_REJECTED"
    DB_BUSY = "DB_BUSY"
    DB_ERROR = "DB_ERROR"
    INTERNAL = "INTERNAL"


@dataclass(frozen=True)
class _Kind:
    status: int
    stage: str | None  # what failed; None when only the log can say
    detail: str | None
    retryable: bool = False  # whether the same request may well succeed in a moment


_KINDS: Mapping[ErrorCode, _Kind] = {
    ErrorCode.REQUEST_INVALID: _Kind(422, "request", "the request cannot be read"),
    ErrorCode.FORBIDDEN: _Kind(403, "request", "this account may not do that"),
    ErrorCode.NOT_FOUND: _Kind(404, "request", "there is nothing at this address"),
    ErrorCode.METHOD_NOT_ALLOWED: _Kind(405, "request", "this address does not take this method"),
    ErrorCode.PRECONDITION_REQUIRED: _Kind(428, "request", "the request must name the version it changes (If-Match)"),
    ErrorCode.AUTH_REQUIRED: _Kind(401, "auth", "this needs a login, and there is none or it has ended"),
    ErrorCode.AUTH_INVALID_CREDENTIALS: _Kind(401, "auth", "the name or the password is wrong"),
    ErrorCode.AUTH_RATE_LIMITED: _Kind(429, "auth", "too many wrong tries; Retry-After gives the seconds to wait"),
    ErrorCode.CSRF_REJECTED: _Kind(403, "auth", "this request does not come from the program's own page"),
    ErrorCode.HOST_REJECTED: _Kind(400, "auth", "this is not the program's own address; use the one its start names"),
    ErrorCode.DB_BUSY: _Kind(503, "database", "the database is in use; try again in a moment", retryable=True),
    ErrorCode.DB_ERROR: _Kind(500, "database", "the database reported an error"),
    ErrorCode.INTERNAL: _Kind(500, None, None),
}
_BY_STATUS = {
    403: ErrorCode.FORBIDDEN,
    404: ErrorCode.NOT_FOUND,
    405: ErrorCode.METHOD_NOT_ALLOWED,
    428: ErrorCode.PRECONDITION_REQUIRED,
}


class ErrorBody(BaseModel):
    code: ErrorCode
    stage: str | None
    retryable: bool
    ref: str
    detail: str | None


class ErrorEnvelope(BaseModel):
    error: ErrorBody


def error_answer(
    code: ErrorCode, ref: str, detail: str | None = None, headers: Mapping[str, str] | None = None
) -> JSONResponse:
    kind = _KINDS[code]
    body = ErrorBody(code=code, stage=kind.stage, retryable=kind.retryable, ref=ref, detail=detail or kind.detail)
    return JSONResponse(ErrorEnvelope(error=body).model_dump(mode="json"), kind.status, headers)


def ref_of(scope: Scope) -> str:
    """The request's reference, which `RequestLine` gave it."""
    return str(scope["state"]["ref"])


class Refusal(Exception):
    """A route or a guard refuses the request, by a code of its own."""

    def __init__(self, code: ErrorCode, detail: str | None = None, headers: Mapping[str, str] | None = None) -> None:
        super().__init__(code)
        self.code, self.detail, self.headers = code, detail, headers


def refused(scope: Scope, refusal: Refusal) -> JSONResponse:
    ref = ref_of(scope)
    logger.info("a request was refused", extra={"ref": ref, "code": refusal.code})  # its status alone would not say why
    return error_answer(refusal.code, ref, refusal.detail, refusal.headers)


def database_failed(scope: Scope, error: DatabaseError) -> JSONResponse:
    if error.code not in (DatabaseErrorCode.BUSY, DatabaseErrorCode.ERROR):
        raise error  # the other two belong to the start alone
    ref = ref_of(scope)
    logger.error("the database failed a request", extra={"ref": ref, "code": error.code, "detail": error.detail})
    return error_answer(ErrorCode(error.code), ref)


async def _by_status(request: Request, error: HTTPException) -> JSONResponse:
    """No route, the wrong method, or a route that refuses by its status. The exception's own text goes no further."""
    if error.status_code >= 500:
        raise error  # a fault like any other: the last catch answers it
    code = _BY_STATUS.get(error.status_code, ErrorCode.REQUEST_INVALID)
    return error_answer(code, ref_of(request.scope), headers=error.headers)


async def _invalid(request: Request, error: RequestValidationError) -> JSONResponse:
    fields = [f"{_field(item)}: {item['type']}" for item in error.errors()[:_MAX_FIELDS]]
    return error_answer(ErrorCode.REQUEST_INVALID, ref_of(request.scope), "; ".join(fields))


def _field(item: Mapping[str, Any]) -> str:
    """Where the problem is, by the app's own names. Only a body can bring names that the client made up, and those may
    hold anything."""
    where = list(item["loc"])
    if item["type"] == "extra_forbidden":
        where[-1] = "?"
    if where[0] == "body":
        where[1:] = [part if isinstance(part, int) or _OUR_NAMES.fullmatch(part) else "?" for part in where[1:]]
    return ".".join(str(part) for part in where)


async def _by_code(request: Request, refusal: Refusal) -> JSONResponse:
    return refused(request.scope, refusal)


async def _database(request: Request, error: DatabaseError) -> JSONResponse:
    return database_failed(request.scope, error)


HANDLERS: dict[int | type[Exception], Callable[[Request, Any], Coroutine[Any, Any, Response]]] = {
    HTTPException: _by_status,
    Refusal: _by_code,
    RequestValidationError: _invalid,
    DatabaseError: _database,
}
