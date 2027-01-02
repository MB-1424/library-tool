"""The other process of the database tests: `python database_child.py <job> <DATA_DIR>`. It says one word per line and
goes on when a line comes in, so neither side waits for a time."""

import asyncio
import json
import os
import signal
import socket
import sqlite3
import sys
import threading
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from pathlib import Path

from fastapi import FastAPI

from libtool import main as program
from libtool.api.app import create_app
from libtool.db import database as module
from libtool.db import restore as restoring
from libtool.db.connection import Mode, connect
from libtool.db.errors import DatabaseError
from libtool.db.instance import InstanceLock
from libtool.db.migrations import Migration, load_migrations
from libtool.images import normalize
from libtool.images.errors import ImageError
from libtool.items import store
from libtool.items.items import Items, Place
from libtool.jobs.states import PartResult
from libtool.server_settings import DatabaseSettings, ServerSettings
from libtool.settings import Settings, load_settings
from scripts import set_password as command

# A wait that should end well, as `PATIENT` in database_world.py.
SETTINGS = DatabaseSettings(busy_timeout_ms=60_000, daily_backups_kept=30, upgrade_backups_kept=10)


def say(word: str) -> None:
    print(word, flush=True)


def start(data_dir: Path, wait_ms: str = "60000") -> None:
    """The program: starts, stores one record and runs until a line comes in, or says the code that ended it."""
    try:
        with InstanceLock(data_dir, int(wait_ms)) as lock:
            database = module.open_database(lock, SETTINGS)
            with database.writing() as connection:
                insert = "INSERT INTO records (extracted_json, final_json, status) VALUES ('{}', '{}', 'extracted')"
                connection.execute(insert)
                count = connection.execute("SELECT count(*) FROM records").fetchone()[0]
            say(f"runs with {count}")
            sys.stdin.readline()
            database.close()
    except DatabaseError as error:
        say(f"ended with {error.code}")
        sys.exit(1)


def hold(data_dir: Path, how: str = "EXCLUSIVE") -> None:
    """Any other program that has the file open and is in the middle of a change, or about to begin one (IMMEDIATE)."""
    other = sqlite3.connect(database=data_dir / module.DATABASE_FILE, autocommit=True)
    other.execute(f"BEGIN {how}")
    say("holds it")
    sys.stdin.readline()
    other.execute("ROLLBACK")
    other.close()
    say("let go")


def stop_halfway(data_dir: Path) -> None:
    """An upgrade that has already written into the file when it stops for good, for the test to kill it there."""

    def halfway() -> None:
        say("halfway")
        sys.stdin.readline()

    def small(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
        connection = connect(path, mode, busy_timeout_ms)
        connection.execute("PRAGMA cache_size = 1")  # so little memory that SQLite must write before the end
        connection.create_function("halfway", 0, halfway)
        return connection

    module.connect = small  # type: ignore[attr-defined]
    stops = Migration(7, "0007_stops.sql", "UPDATE records SET extracted_json = 'lost'; SELECT halfway();")
    with InstanceLock(data_dir, SETTINGS.busy_timeout_ms) as lock:
        module.open_database(lock, SETTINGS, [*load_migrations(), stops])


def stop_before(data_dir: Path, statement: str) -> None:
    """A start that stops for good just before it runs `statement` for the first time, for the test to kill it there."""

    def stop(running: str) -> None:
        if running.startswith(statement):
            say("stopped")
            sys.stdin.readline()

    def watched(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
        connection = connect(path, mode, busy_timeout_ms)
        connection.set_trace_callback(stop)
        return connection

    module.connect = watched  # type: ignore[attr-defined]
    with InstanceLock(data_dir, SETTINGS.busy_timeout_ms) as lock:
        module.open_database(lock, SETTINGS)
    say("never stopped")


def restore(data_dir: Path, backup: str, stop_at: str) -> None:
    """The restore, which stops for good before change number `stop_at` in DATA_DIR, for the test to kill it."""
    changes = 0

    def counted[T](action: Callable[[], T], timeout_ms: int, waited_for: object = None) -> T:
        nonlocal changes
        if changes == int(stop_at):
            say("stopped")
            sys.stdin.readline()
        changes += 1
        return action()

    restoring.until_free = counted  # type: ignore[attr-defined]
    with InstanceLock(data_dir, SETTINGS.busy_timeout_ms) as lock:
        restoring.restore(lock, [Path(backup)], SETTINGS.busy_timeout_ms, datetime.now(UTC))
    say(f"restored after {changes}")


def serve(data_dir: Path, settings_file: str, stop_in_file: str = "0") -> None:
    """The whole program (libtool/main.py) on a port that the system picks, its log on stdout. The line that comes in
    names the signal that ends it. Its settings name that port, since it answers to its own address alone. It stops for
    good in the middle of the photos' file number `stop_in_file`, for the test to kill it there; 0: in none."""
    port, files = socket.create_server(("127.0.0.1", 0)), 0
    whole = store._write

    def write(path: Path, jpeg: bytes) -> None:
        nonlocal files
        files += 1
        if files == int(stop_in_file):
            path.write_bytes(jpeg[: len(jpeg) // 2])
            say(json.dumps({"level": "INFO", "event": "stopped in a file", "fields": {}}))  # among the log's lines
            threading.Event().wait()
        whole(path, jpeg)

    def end() -> None:
        signal.raise_signal(getattr(signal, sys.stdin.readline().strip()))

    def open_port(server: ServerSettings, timeout_ms: int) -> socket.socket:
        threading.Thread(target=end, daemon=True).start()  # only now: a start that is refused ends with no one waiting
        return port

    def load(settings_file: Path, env_file: Path | None, environ: Mapping[str, str]) -> Settings:
        settings = load_settings(settings_file, env_file, environ)
        there = settings.server.model_copy(update={"port": port.getsockname()[1]})
        return settings.model_copy(update={"server": there})

    store._write = write
    program.open_port = open_port
    program.load_settings = load  # type: ignore[attr-defined]
    sys.stderr = sys.stdout
    sys.exit(program.main(Path(settings_file), None, {"DATA_DIR": str(data_dir)}))


def serve_reading(data_dir: Path, settings_file: str) -> None:
    """The whole program with one address more, since its own needs photos and Claude: POST /api/items/1/read begins a
    job whose metadata is final at once and whose abstract pages never are. It answers with the job's number once the
    metadata is in the database: from then on the program is in the middle of the job."""
    from jobs_world import METADATA, a_click, nothing_more, ok

    async def work(job_id: int, final: Callable[[PartResult], None]) -> None:
        final(ok(METADATA))
        await asyncio.Event().wait()

    def with_a_reading(settings: Settings, database: module.Database) -> FastAPI:
        app = create_app(settings, database)

        @app.post("/api/items/{item_id}/read")
        async def read(item_id: int) -> int:
            job: int = (await app.state.jobs.start(a_click(item_id), work, nothing_more)).job_id
            while (await asyncio.to_thread(app.state.jobs.job, job)).parts[0].outcome is None:
                pass
            return job

        return app

    program.create_app = with_a_reading  # type: ignore[attr-defined,assignment]
    serve(data_dir, settings_file)


def hang(data_dir: Path) -> None:
    """A photo whose thread hangs for good and passes its time; then nothing is left to do but to end."""
    normalize.normalize_image = lambda *_: threading.Event().wait()  # type: ignore[assignment]
    settings = load_settings(Path(__file__).parents[3] / "settings.toml", None, {}).images
    short = settings.model_copy(update={"decode_timeout_s": 0.05})
    try:
        asyncio.run(normalize.normalize_image_async(b"synthetic", normalize.ImageRole.COVER, short))
    except ImageError as error:
        say(f"ended with {error.code}")


def in_steps(data_dir: Path, stop_at: str, work: Callable[[Items], object]) -> None:
    """Work on the photos which stops for good before step number `stop_at`, for the test to kill it. A step is each
    statement of the database, each file or folder that is made or deleted, and the second half of each file."""
    steps, counting = 0, False

    def step(*_: object) -> None:
        nonlocal steps
        if counting:
            if steps == int(stop_at):
                say("stopped")
                sys.stdin.readline()
            steps += 1

    def watched(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
        connection = connect(path, mode, busy_timeout_ms)
        connection.set_trace_callback(step)
        return connection

    def in_halves(path: Path, jpeg: bytes) -> None:
        step()
        path.write_bytes(jpeg[: len(jpeg) // 2])
        step()
        whole(path, jpeg)

    def before(action: Callable[..., None]) -> Callable[..., None]:
        def stops_first(*arguments: object, **keywords: object) -> None:
            step()
            action(*arguments, **keywords)

        return stops_first

    whole, module.connect, store._write = store._write, watched, in_halves  # type: ignore[attr-defined]
    for name in ("mkdir", "unlink"):
        setattr(Path, name, before(getattr(Path, name)))
    settings = load_settings(Path(__file__).parents[3] / "settings.toml", None, {})
    with InstanceLock(data_dir, SETTINGS.busy_timeout_ms) as lock:
        items = Items(module.open_database(lock, SETTINGS), settings, data_dir)
        counting = True
        work(items)
    say(f"done after {steps}")


def store_photo(data_dir: Path, stop_at: str, photo: str) -> None:
    """A title page for item 1."""
    place, data = Place(normalize.ImageRole.TITLE_PAGE), Path(photo).read_bytes()
    in_steps(data_dir, stop_at, lambda items: asyncio.run(items.add_photo(1, place, data, datetime.now(UTC))))


def delete_photos(data_dir: Path, stop_at: str, now: str) -> None:
    """The look at the photos whose days are over."""
    in_steps(data_dir, stop_at, lambda items: items.delete_due(datetime.fromisoformat(now)))


def set_password(data_dir: Path, settings_file: str, *answers: str) -> None:
    """The command for a forgotten password. It is given `answers` in place of what a person types; without any it
    asks by itself, as at a terminal."""
    given = list(answers)
    ask = (lambda prompt: given.pop(0)) if answers else command.hidden
    sys.exit(command.main([], Path(settings_file), None, {"DATA_DIR": str(data_dir)}, ask))


if __name__ == "__main__":
    jobs: dict[str, Callable[..., None]] = {
        "start": start,
        "hold": hold,
        "hold-to-write": lambda data_dir: hold(data_dir, "IMMEDIATE"),
        "stop-halfway": stop_halfway,
        "stop-before": stop_before,
        "restore": restore,
        "serve": serve,
        "serve-reading": serve_reading,
        "set-password": set_password,
        "hang": hang,
        "store-photo": store_photo,
        "delete-photos": delete_photos,
        "who": lambda data_dir: say(str(os.getpid())),
    }
    jobs[sys.argv[1]](Path(sys.argv[2]), *sys.argv[3:])
