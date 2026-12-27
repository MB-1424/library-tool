"""GET /api/health and GET /api/health/ready (S-18; CLAUDE_V3.md 4.9). Both are open without a session (R-30), so what
they say names the thing that is wrong, never a path or a value."""

from datetime import UTC, datetime
from typing import Literal

from fastapi import APIRouter, Response
from pydantic import BaseModel, ValidationError

from libtool.db.backup import Backups
from libtool.db.database import Database
from libtool.db.errors import DatabaseError
from libtool.settings import Settings, SettingsError, require_data_dir


class Health(BaseModel):
    status: Literal["ok"]


class Check(BaseModel):
    ok: bool
    problem: str | None


class BackupCheck(Check):
    age_hours: float | None  # of the newest one; none while the database is new


class Readiness(BaseModel):
    """`not_ready` (503): the app cannot work, by one of the first three. `attention`: it works, but one of the last two
    needs a look."""

    status: Literal["ready", "attention", "not_ready"]
    database: Check
    migrations: Check
    settings: Check
    provider_key: Check
    backup: BackupCheck


def health_routes(settings: Settings, database: Database) -> APIRouter:
    router = APIRouter()

    @router.get("/api/health", operation_id="get_health")
    async def health() -> Health:
        """The program runs. It touches nothing else, so nothing can hold it up (R-32)."""
        return Health(status="ok")

    @router.get("/api/health/ready", operation_id="get_readiness", responses={503: {"model": Readiness}})
    def ready(response: Response) -> Readiness:  # not async: it reads the disk, so it runs in a worker thread (R-32)
        found = readiness(settings, database, datetime.now(UTC))
        if found.status == "not_ready":
            response.status_code = 503
        return found

    return router


def readiness(settings: Settings, database: Database, now: datetime) -> Readiness:
    unread = other_version = None
    try:
        if not database.is_current():
            other_version = "the database has another version than this program"
    except DatabaseError as error:
        unread, other_version = f"it cannot be read: {error.detail}", "unknown while the database cannot be read"
    no_key = None if settings.provider_api_key else "PROVIDER_API_KEY is not set, and reading photos needs it"
    needed = _check(unread), _check(other_version), _check(_settings_problem(settings))
    wanted = _check(no_key), _backup(database.backups, now)
    status: Literal["ready", "attention", "not_ready"] = "ready"
    if not all(check.ok for check in needed):
        status = "not_ready"
    elif not all(check.ok for check in wanted):
        status = "attention"
    return Readiness(
        status=status,
        database=needed[0],
        migrations=needed[1],
        settings=needed[2],
        provider_key=wanted[0],
        backup=wanted[1],
    )


def _check(problem: str | None) -> Check:
    return Check(ok=problem is None, problem=problem)


def _settings_problem(settings: Settings) -> str | None:
    """They were valid at the start; what they point to on this machine, a folder or a certificate file, may be gone
    since. Checked again from memory: backend/.env is not read a second time."""
    try:
        Settings.model_validate(settings.model_dump())
        require_data_dir(settings)
    except ValidationError as error:
        names = {".".join(map(str, item["loc"])) for item in error.errors(include_url=False, include_input=False)}
        return f"no longer valid: {', '.join(sorted(names))}"
    except SettingsError as error:
        return "; ".join(error.problems)
    return None


def _backup(backups: Backups, now: datetime) -> BackupCheck:
    last = backups.last()
    age = None if last is None else round(max(0.0, (now - last).total_seconds() / 3600), 1)
    return BackupCheck(ok=backups.problem is None, problem=backups.problem, age_hours=age)
