"""The program's start and end (S-18; CLAUDE_V3 §4.1): the order of its steps, one coded line for whatever stops it,
and the whole program as a process of its own, asked over a real port. backend/.env is never read: `main` gets no such
file here."""

import logging
import signal
import socket
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx2
import pytest
import uvicorn
from app_world import KEY, RUNS, Running, lines, logged, settings_file
from database_world import (
    LIMIT_S,
    MAY_BE,
    PATIENT,
    SHORT,
    child,
    database_file,
    heard,
    names,
    names_folder,
    sha256,
    tell,
    v2_file,
)
from login_world import NAME, PASSWORD, SHOWN, cookie

from libtool import main as program
from libtool.api import app
from libtool.db import waiting
from libtool.db.backup import backups_in
from libtool.db.instance import LOCK_FILE, InstanceLock
from libtool.server_settings import ServerSettings
from libtool.settings import SettingsError

HIDDEN = "/srv/synthetic folder"
STOPPED = "the program stopped"
SETUP = {"username": NAME, "password": PASSWORD, "display_name": SHOWN}
UPGRADED = "the database was brought to this version"
TAKEN = "server.port: another program uses this port; stop that program or choose another port"


# --- what stops a start ---------------------------------------------------------------------------------------------

type Undo = Callable[[], object]


def _in_use(data_dir: Path) -> Undo:
    return InstanceLock(data_dir, SHORT.busy_timeout_ms).release


def _no_logs(data_dir: Path) -> Undo:
    (data_dir / "logs").touch()  # a file where the folder belongs
    return (data_dir / "logs").unlink


def _damaged(data_dir: Path) -> Undo:
    whole = database_file(data_dir).read_bytes()
    database_file(data_dir).write_bytes(b"not a database " * 100)
    return lambda: database_file(data_dir).write_bytes(whole)


# In the order of the start: what is wrong; the line's code and what it says; what DATA_DIR holds then beside the lock.
FAILURES: dict[str, tuple[Callable[[Path], Undo] | None, str, dict[str, object], set[str]]] = {
    "another one runs": (
        _in_use,
        "INSTANCE_LOCKED",
        {"detail": "the program already runs on this DATA_DIR"},
        {"library.db"},
    ),
    "no log files": (
        _no_logs,
        "CONFIG_INVALID",
        {"problems": ["DATA_DIR: its logs folder cannot be written (FileExistsError)"]},
        {"library.db", "logs"},
    ),
    "the database is damaged": (
        _damaged,
        "DATABASE_UNUSABLE",
        {"detail": "the file cannot be used (SQLITE_NOTADB)"},
        {"library.db", "logs"},
    ),
    "the port is taken": (None, "CONFIG_INVALID", {"problems": [TAKEN]}, {"library.db", "logs", "backups"}),
}


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    (tmp_path / "data").mkdir()
    v2_file(database_file(tmp_path / "data"))
    return tmp_path / "data"


@pytest.fixture
def taken_port() -> Any:
    with socket.create_server(("127.0.0.1", 0)) as other:
        yield other.getsockname()[1]


@pytest.mark.parametrize("what", FAILURES)
def test_what_stops_a_start_is_one_coded_line_and_nothing_stays_open(
    data_dir: Path, taken_port: int, capsys: pytest.CaptureFixture[str], what: str
) -> None:
    """The port is taken throughout: a start that a step before it stops never gets that far."""
    breaks, code, why, there = FAILURES[what]
    undo = breaks(data_dir) if breaks is not None else None
    file = settings_file(data_dir.parent, taken_port, SHORT.busy_timeout_ms)
    before = _shared_state()
    assert program.main(file, None, {"DATA_DIR": str(data_dir), "PROVIDER_API_KEY": KEY}) == 1
    out, err = capsys.readouterr()
    *before_it, line = lines(err)
    assert {other["level"] for other in before_it} <= {"INFO"}
    assert (out, line["level"], line["event"]) == ("", "CRITICAL", "the program ended with an error")
    assert line["fields"] == {"code": code} | why
    assert not names_folder(err, data_dir) and not any(secret in err for secret in (KEY, "Traceback"))
    assert names(data_dir) == there | {LOCK_FILE}  # no -wal: a database that was open is closed
    if "logs" in there and what != "no log files":
        assert (data_dir / "logs" / "libtool.log").read_text(encoding="utf-8") == err
    assert _shared_state() == before
    if undo is not None:
        undo()
    InstanceLock(data_dir, SHORT.busy_timeout_ms).release()  # it is free


def test_the_second_folder_gets_its_copies_and_its_backups_stop_a_start_without_the_database(
    data_dir: Path, taken_port: int, capsys: pytest.CaptureFixture[str]
) -> None:
    second, empty = data_dir.parent / "second", data_dir.parent / "empty"
    second.mkdir()
    empty.mkdir()
    file = settings_file(data_dir.parent, taken_port, SHORT.busy_timeout_ms)
    said = []
    for folder in (data_dir, empty):
        assert program.main(file, None, {"DATA_DIR": str(folder), "BACKUP_DIR": str(second)}) == 1
        said.append(lines(capsys.readouterr().err)[-1]["fields"])
    assert said[0]["code"] == "CONFIG_INVALID"  # the port, after the upgrade's backup and today's
    assert names(second) == names(data_dir / "backups")
    assert [len(backups_in(second, kind)) for kind in ("before-upgrade", "daily")] == [1, 1]
    assert said[1]["code"] == "DATABASE_UNUSABLE"
    assert said[1]["detail"].startswith("library.db is missing, but BACKUP_DIR holds its backups")
    assert names(empty) == {LOCK_FILE, "logs"}


def _shared_state() -> tuple[object, ...]:
    """What a start changes for the whole process, and its end puts back."""
    root = logging.getLogger()
    return root.handlers[:], root.level, signal.getsignal(signal.SIGTERM), signal.getsignal(signal.SIGINT)


@pytest.mark.parametrize(
    ("environ", "problem"),
    [
        ({"PROVIDER_API_KEY": "a b\nc"}, "provider_api_key: Value error, must hold printable ASCII characters only"),
        ({}, "DATA_DIR: required by the server; it comes only from backend/.env or the environment"),
        ({"DATA_DIR": "gone"}, "DATA_DIR: must be an existing folder; create it first"),
    ],
)
def test_a_start_without_valid_settings_or_a_folder_makes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], environ: dict[str, str], problem: str
) -> None:
    file = settings_file(tmp_path)
    given = {name: str(tmp_path / value) if name == "DATA_DIR" else value for name, value in environ.items()}
    assert program.main(file, None, given) == 1
    [line] = lines(capsys.readouterr().err)
    assert (line["level"], line["fields"]) == ("CRITICAL", {"code": "CONFIG_INVALID", "problems": [problem]})
    assert names(tmp_path) == {file.name}


@pytest.mark.parametrize("ends", [RuntimeError(HIDDEN), SystemExit(3)])
def test_a_fault_of_the_program_is_told_by_its_type_and_place(
    data_dir: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, ends: BaseException
) -> None:
    def create_app(*_: object) -> None:
        raise ends

    monkeypatch.setattr(program, "create_app", create_app)
    assert program.main(settings_file(data_dir.parent), None, {"DATA_DIR": str(data_dir)}) == 1
    err = capsys.readouterr().err
    fields = lines(err)[-1]["fields"]
    assert (fields["code"], [told["error"] for told in fields["fault"]]) == ("INTERNAL", [type(ends).__name__])
    assert HIDDEN not in err
    assert names(data_dir) == {LOCK_FILE, "library.db", "logs", "backups"}


def test_a_fault_of_the_apps_own_start_leaves_no_text_in_the_log(
    data_dir: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    def fails(*_: object, **__: object) -> None:
        raise RuntimeError(HIDDEN)

    monkeypatch.setattr(app, "_keep_looking", fails)
    monkeypatch.setattr(program, "open_port", lambda server, timeout_ms: socket.create_server((server.host, 0)))
    assert program.main(settings_file(data_dir.parent), None, {"DATA_DIR": str(data_dir)}) == 1
    err = capsys.readouterr().err
    told = [line["fields"]["fault"][0]["error"] for line in lines(err) if "fault" in line["fields"]]
    assert told == ["RuntimeError", "SystemExit"]
    assert HIDDEN not in err
    assert RUNS not in err
    assert names(data_dir) == {LOCK_FILE, "library.db", "logs", "backups"}


def test_the_web_server_is_told_everything_it_would_otherwise_choose_itself(
    data_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    told: list[uvicorn.Config] = []

    class Server:
        def __init__(self, config: uvicorn.Config) -> None:
            told.append(config)

        def run(self, sockets: list[socket.socket]) -> None:
            assert len(sockets) == 1

    monkeypatch.setenv("WEB_CONCURRENCY", "4")  # what uvicorn reads for its number of processes
    monkeypatch.setattr(program, "_Server", Server)
    monkeypatch.setattr(program, "open_port", lambda server, timeout_ms: socket.create_server((server.host, 0)))
    assert program.main(settings_file(data_dir.parent), None, {"DATA_DIR": str(data_dir)}) == 0
    [config] = told
    assert (config.workers, config.loop, config.http, config.ws, config.lifespan) == (1, "asyncio", "h11", "none", "on")
    assert not any((config.access_log, config.server_header, config.proxy_headers, config.reload, config.log_config))


def test_ctrl_c_during_the_start_ends_it_like_any_other_time(
    data_dir: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(program, "create_app", lambda *_: signal.raise_signal(signal.SIGTERM))
    assert program.main(settings_file(data_dir.parent), None, {"DATA_DIR": str(data_dir)}) == 0
    assert lines(capsys.readouterr().err)[-1]["event"] == STOPPED
    assert names(data_dir) == {LOCK_FILE, "library.db", "logs", "backups"}


# --- the port -------------------------------------------------------------------------------------------------------


def _server(host: str, port: int) -> ServerSettings:
    return ServerSettings(host=host, port=port, backup_check_minutes=60)


def test_a_port_that_an_ending_program_still_has_is_waited_for(monkeypatch: pytest.MonkeyPatch) -> None:
    other = socket.create_server(("127.0.0.1", 0))
    port, waits = other.getsockname()[1], []

    def ends(seconds: float) -> None:
        waits.append(seconds)
        other.close()

    monkeypatch.setattr(waiting, "sleep", ends)
    with program.open_port(_server("127.0.0.1", port), PATIENT.busy_timeout_ms) as opened:
        assert opened.getsockname() == ("127.0.0.1", port)
    assert len(waits) == 1


@pytest.mark.parametrize(("host", "family"), [("127.0.0.1", socket.AF_INET), ("::1", socket.AF_INET6)])
def test_an_address_is_opened_as_its_kind_and_another_failure_is_not_waited_for(
    monkeypatch: pytest.MonkeyPatch, host: str, family: socket.AddressFamily
) -> None:
    asked = []

    def refuses(address: tuple[str, int], *, family: socket.AddressFamily) -> None:
        asked.append((address, family))
        raise PermissionError(13, "synthetic")

    monkeypatch.setattr(waiting, "ON_WINDOWS", True)
    monkeypatch.setattr(socket, "create_server", refuses)
    with pytest.raises(SettingsError) as caught:
        program.open_port(_server(host, 8000), PATIENT.busy_timeout_ms)
    assert asked == [((host, 8000), family)]
    why = f"this port cannot be opened (PermissionError: {MAY_BE}); choose another one"
    assert caught.value.problems == [f"server.port: {why}"]


# --- the whole program ----------------------------------------------------------------------------------------------


def _seen(data_dir: Path) -> tuple[object, ...]:
    return names(data_dir), names(data_dir / "backups"), sha256(database_file(data_dir))


@pytest.mark.parametrize("stop", ["SIGINT", "SIGTERM"])
def test_the_program_answers_refuses_a_second_one_ends_cleanly_and_starts_again(data_dir: Path, stop: str) -> None:
    file, hasty = settings_file(data_dir.parent), settings_file(data_dir.parent, wait_ms=SHORT.busy_timeout_ms)
    with child("serve", data_dir, str(file)) as first:
        address = logged(first, RUNS)["address"]
        with httpx2.Client(base_url=address, timeout=LIMIT_S, trust_env=False) as http:
            health = http.get("/api/health")
            assert (health.status_code, health.json()) == (200, {"status": "ok"})
            assert "server" not in health.headers
            ready = http.get("/api/health/ready")
            assert (ready.status_code, ready.json()["status"]) == (200, "attention")  # it has no key
            assert ready.json()["backup"] == {"ok": True, "problem": None, "age_hours": 0.0}
            asked = [logged(first, "request") for _ in range(2)]
            assert [line["ref"] for line in asked] == [answer.headers["x-request-id"] for answer in (health, ready)]
            before = _seen(data_dir)
            with child("serve", data_dir, str(hasty)) as second:
                [line] = lines(heard(second))
                assert second.wait(LIMIT_S) == 1
            told = {"code": "INSTANCE_LOCKED", "detail": "the program already runs on this DATA_DIR"}
            assert (line["level"], line["fields"]) == ("CRITICAL", told)
            assert _seen(data_dir) == before
        tell(first, stop)
        assert logged(first, STOPPED) == {}
        assert first.wait(LIMIT_S) == 0
    assert names(data_dir) == {LOCK_FILE, "library.db", "backups", "logs"}  # no -wal: it closed the database
    # Read only now: a line is on the console a moment before it is in the file. The second start left nothing there.
    log = lines((data_dir / "logs" / "libtool.log").read_text(encoding="utf-8"))
    assert [line["event"] for line in log] == [UPGRADED, RUNS, "request", "request", STOPPED]
    with child("serve", data_dir, str(file)) as again:
        assert logged(again, RUNS)["address"].startswith("http://127.0.0.1:")


def test_a_login_outlives_a_killed_program_and_a_logout_does_too(tmp_path: Path) -> None:
    """S-19 AC-12. Each kill comes right after an answer, with the last change in the WAL alone."""
    data_dir, file = tmp_path / "data", settings_file(tmp_path)
    data_dir.mkdir()
    renamed = {"state": "logged_in", "account": {"username": NAME, "display_name": "اسم جديد", "role": "admin"}}

    def asked(program: Running, login: dict[str, str] | None) -> tuple[Any, int]:
        """What it says about this browser, and how it answers a request that needs a login."""
        state = program.ask("GET", "/api/auth/state", login).json()
        return state, program.ask("PATCH", "/api/me", login, json={"display_name": "اسم جديد"}).status_code

    with child("serve", data_dir, str(file)) as process:
        first = Running(process)
        assert asked(first, None) == ({"state": "setup", "account": None}, 401)
        login = cookie(first.ask("POST", "/api/auth/setup", json=SETUP))
        assert asked(first, login)[1] == 200
        process.kill()
        process.wait()
    assert (data_dir / "library.db-wal").stat().st_size > 0
    with child("serve", data_dir, str(file)) as process:
        second = Running(process)
        assert asked(second, login) == (renamed, 200)
        assert asked(second, None) == ({"state": "login", "account": None}, 401)
        assert second.ask("POST", "/api/auth/logout", login).status_code == 200
        assert asked(second, login) == ({"state": "login", "account": None}, 401)
        process.kill()
        process.wait()
    with child("serve", data_dir, str(file)) as process:
        assert asked(Running(process), login) == ({"state": "login", "account": None}, 401)
