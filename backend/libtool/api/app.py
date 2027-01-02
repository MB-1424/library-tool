"""The app (S-18; CLAUDE_V3.md 4.1, 4.9): its routes, what surrounds them, and what it does on its own while it runs.
libtool/main.py starts it; a test calls it without a port."""

import asyncio
import logging
from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager
from datetime import UTC, datetime

from fastapi import FastAPI
from starlette.middleware import Middleware

from libtool.api.auth import auth_routes
from libtool.api.bodies import BodyLimit
from libtool.api.config import config_routes
from libtool.api.errors import HANDLERS, ErrorCode
from libtool.api.guards import Clock, LoginNeeded, OwnPage
from libtool.api.health import health_routes
from libtool.api.items import item_routes
from libtool.api.jobs import job_routes
from libtool.api.middleware import LastCatch, RequestLine, SecurityHeaders
from libtool.api.readings import reading_routes
from libtool.auth.sessions import Sessions
from libtool.db.database import Database
from libtool.items.items import Items
from libtool.jobs.jobs import Jobs
from libtool.observability.faults import fault
from libtool.readings.claude import Claude
from libtool.readings.readings import Readings
from libtool.settings import Settings

logger = logging.getLogger(__name__)


def _utc_now() -> datetime:
    return datetime.now(UTC)


def create_app(
    settings: Settings, database: Database, clock: Clock = _utc_now, claude: Claude | None = None
) -> FastAPI:
    """`clock` tells the logins, the throttle, the items and the jobs the time, and `claude` is whom the readings ask; a
    test passes its own."""
    sessions = Sessions(database, settings.login)
    items = Items(database, settings, database.data_dir)
    jobs = Jobs(database, settings, clock)
    readings = Readings(database, settings, items, jobs, claude or Claude(settings), clock)

    @asynccontextmanager
    async def running(_: FastAPI) -> AsyncIterator[None]:
        # Two, so that neither waits for the other. The start has just made today's backup.
        every = settings.server.backup_check_minutes
        looking = [
            asyncio.create_task(_keep_looking("photos", items.delete_due, every, clock, at_once=True)),
            asyncio.create_task(_keep_looking("backup", database.back_up_daily, every, clock, at_once=False)),
        ]
        try:
            yield
        finally:
            for task in looking:
                task.cancel()
            await jobs.close()
            await readings.close()
            await asyncio.gather(*looking, return_exceptions=True)

    app = FastAPI(
        title="Library Tool",
        lifespan=running,
        openapi_url=None,  # no schema, and so neither of the documentation pages that show it
        redirect_slashes=False,
        # Said outright: a variable in the environment (FASTAPI_OTEL_AUTO_CONFIGURE) would switch some of it on (4.11).
        telemetry={
            "tracing": False,
            "metrics": False,
            "logs": False,
            "operation_spans": False,
            "auto_configure": False,
        },
        exception_handlers=HANDLERS,
        middleware=[
            Middleware(LastCatch),
            Middleware(RequestLine),
            Middleware(SecurityHeaders),
            Middleware(OwnPage, address=settings.server.address),
            Middleware(LoginNeeded, sessions=sessions, clock=clock),
            Middleware(BodyLimit, most=settings.items.max_body_bytes),
        ],
    )
    app.state.jobs, app.state.readings = jobs, readings  # for the tests, which watch them
    app.include_router(health_routes(settings, database))
    app.include_router(auth_routes(settings, database, sessions, clock))
    app.include_router(config_routes(settings))
    app.include_router(item_routes(settings, items, jobs, clock))
    app.include_router(job_routes(jobs))
    app.include_router(reading_routes(readings, jobs))
    return app


async def _keep_looking(
    what: str, look: Callable[[datetime], None], every_minutes: int, clock: Clock, *, at_once: bool
) -> None:
    """What the days bring when nobody restarts the program: a new backup, and photos whose days are over."""
    while True:
        if not at_once:
            await asyncio.sleep(every_minutes * 60)
        at_once = False
        try:
            await asyncio.to_thread(look, clock())
        except Exception as error:  # a fault of this program, and the next look must come all the same
            told = {"look": what, "code": ErrorCode.INTERNAL, "fault": fault(error)}
            logger.error("a look failed by a fault of this program", extra=told)
