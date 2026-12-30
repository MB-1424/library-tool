"""The program's start (S-18; CLAUDE_V3.md 4.1). In backend/: `.venv/bin/python -m libtool.main`, on Windows
`.venv\\Scripts\\python -m libtool.main`. Ctrl-C stops it.

In this order: the settings, the log on the console, DATA_DIR, the instance lock, the log files, the database (checked,
backed up and upgraded), the jobs that an earlier run left, today's backup, and the port last. What fails on the way
ends the process with one log line that holds a stable code (4.12) and with exit code 1; whatever was open by then is
closed."""

import errno
import logging
import os
import signal
import socket
import sys
from collections.abc import Iterator, Mapping
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from pathlib import Path

import uvicorn

from libtool.api.app import create_app
from libtool.api.errors import ErrorCode
from libtool.db.database import open_database
from libtool.db.errors import DatabaseError, error_name
from libtool.db.instance import InstanceLock
from libtool.db.waiting import until_free
from libtool.jobs.rows import interrupt_left_over
from libtool.observability.faults import fault
from libtool.observability.logs import configure_logging, open_log_files, reset_logging, write_startup_error
from libtool.server_settings import ServerSettings
from libtool.settings import Settings, SettingsError, load_settings, require_data_dir

BACKEND = Path(__file__).resolve().parents[1]
logger = logging.getLogger("libtool.main")  # by name: this file runs as __main__


def main(settings_file: Path, env_file: Path | None, environ: Mapping[str, str]) -> int:
    try:
        settings = load_settings(settings_file, env_file, environ)
    except SettingsError as error:
        write_startup_error(error)  # no log yet: its level is one of the settings
        return 1
    configure_logging(settings)
    lock: InstanceLock | None = None
    try:
        with _until_stopped():
            data_dir = require_data_dir(settings)
            lock = InstanceLock(data_dir, settings.database.busy_timeout_ms)
            open_log_files(settings, data_dir)
            _run(settings, lock)
        logger.info("the program stopped")
        return 0
    except SettingsError as error:
        return _ended(error.code, problems=list(error.problems))
    except DatabaseError as error:
        return _ended(error.code, detail=error.detail)
    except (Exception, SystemExit) as error:  # uvicorn ends the process itself when the app does not come up
        return _ended(ErrorCode.INTERNAL, fault=fault(error))
    finally:
        reset_logging()  # before the lock: two programs must never turn over one log file
        if lock is not None:
            lock.release()


def _run(settings: Settings, lock: InstanceLock) -> None:
    second = None if settings.backup_dir is None else Path(settings.backup_dir)
    with closing(open_database(lock, settings.database, backup_dir=second)) as database:
        interrupt_left_over(database, datetime.now(UTC))
        database.back_up_daily(datetime.now(UTC))
        config = uvicorn.Config(
            create_app(settings, database),
            loop="asyncio",
            http="h11",
            ws="none",
            lifespan="on",
            workers=1,  # one process, one worker (D-18), whatever the environment says
            log_config=None,  # its warnings go to our log; the line per request is our own (4.11)
            log_level="warning",
            access_log=False,
            server_header=False,
            proxy_headers=False,
        )
        with open_port(settings.server, settings.database.busy_timeout_ms) as port:
            _Server(config).run(sockets=[port])


class _Server(uvicorn.Server):
    """Says that the program runs once it does, and no sooner (R-14)."""

    async def startup(self, sockets: list[socket.socket] | None = None) -> None:
        await super().startup(sockets)  # ends the process when the app does not come up
        for port in sockets or []:
            host, number = port.getsockname()[:2]
            address = f"http://{f'[{host}]' if ':' in host else host}:{number}"
            logger.info("the program runs; stop it with Ctrl-C", extra={"address": address})


def open_port(server: ServerSettings, timeout_ms: int) -> socket.socket:
    """Opened here, since uvicorn would end the process by itself and without a code. A program that is still ending may
    have the port for a moment longer."""
    family = socket.AF_INET6 if ":" in server.host else socket.AF_INET
    try:
        return until_free(
            lambda: socket.create_server((server.host, server.port), family=family), timeout_ms, _is_taken
        )
    except OSError as error:
        taken = "another program uses this port; stop that program or choose another port"
        why = taken if _is_taken(error) else f"this port cannot be opened ({error_name(error)}); choose another one"
        raise SettingsError([f"server.port: {why}"]) from None


def _is_taken(error: BaseException) -> bool:
    return isinstance(error, OSError) and error.errno == errno.EADDRINUSE


@contextmanager
def _until_stopped() -> Iterator[None]:
    """Ctrl-C ends what is inside. So do the other ways to ask a program to end, SIGTERM and, on Windows, Ctrl-Break,
    which would otherwise end it on the spot with the database open."""
    asked = [getattr(signal, name) for name in ("SIGTERM", "SIGBREAK") if hasattr(signal, name)]
    before = {number: signal.signal(number, signal.default_int_handler) for number in asked}
    try:
        yield
    except KeyboardInterrupt:
        pass
    finally:
        for number, handler in before.items():
            signal.signal(number, handler)


def _ended(code: str, **why: object) -> int:
    logger.critical("the program ended with an error", extra={"code": code, **why})
    return 1


if __name__ == "__main__":
    sys.exit(main(BACKEND / "settings.toml", BACKEND / ".env", os.environ))
