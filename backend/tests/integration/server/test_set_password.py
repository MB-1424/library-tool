"""The command for a forgotten password, `python -m scripts.set_password` (S-19 AC-11; CLAUDE_V3 §4.10), on synthetic
data: refused while the program runs, let in once it has ended, what a person sees, and that no password is shown.
`main` is called without an env file, so the owner's own is never read."""

import getpass
import io
import locale
import os
import sys
from collections.abc import Callable
from pathlib import Path

import pytest
from app_world import Running, settings_file
from database_world import (
    PATIENT,
    SHORT,
    child,
    database_file,
    everything_in,
    heard,
    left,
    names,
    started,
    tell,
    v2_file,
    v2_values,
)
from login_world import NAME, PASSWORD, SHOWN, T0, add_account, begun, cookie, logins

from libtool.db.backup import backups_in
from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.db.instance import LOCK_FILE, InstanceLock
from scripts import set_password as command

NEW = "سرّ جديد synthetic 4"
NOT_CHANGED, STOP_IT = "no password was changed: ", "stop it first, with Ctrl-C in its window; then run this again"
RUNNING = "INSTANCE_LOCKED: the program already runs on this DATA_DIR"
DONE = "the new password is set, and every login has ended; start the program again as usual"
NAMED = f"account: {NAME} ({SHOWN})"
SETUP = {"username": NAME, "password": PASSWORD, "display_name": SHOWN}


@pytest.fixture
def data_dir(tmp_path: Path) -> Path:
    (tmp_path / "data").mkdir()
    return tmp_path / "data"


def _run(data_dir: Path, ask: Callable[[str], str], wait_ms: int = PATIENT.busy_timeout_ms) -> int:
    environ = {"DATA_DIR": str(data_dir), "BACKUP_DIR": str(data_dir.parent / "second")}
    return command.main([], settings_file(data_dir.parent, wait_ms=wait_ms), None, environ, ask)


def _typed(*answers: str) -> Callable[[str], str]:
    given = list(answers)
    return lambda prompt: given.pop(0)


def _said(capsys: pytest.CaptureFixture[str], *more: str) -> list[str]:
    said = capsys.readouterr()
    assert said.err == ""
    for private in (NEW, PASSWORD, *more):
        assert private not in said.out
    return said.out.splitlines()


@pytest.mark.parametrize("ends", ["SIGTERM", "killed"])
def test_it_is_refused_while_the_program_runs_and_let_in_once_that_has_ended(
    data_dir: Path, capsys: pytest.CaptureFixture[str], ends: str
) -> None:
    """With the whole program as the other side. Nothing here waits for its end but the command itself."""
    file = settings_file(data_dir.parent)
    with child("serve", data_dir, str(file)) as process:
        program = Running(process)
        login = cookie(program.ask("POST", "/api/auth/setup", json=SETUP))
        before = names(data_dir), left(data_dir)
        assert _run(data_dir, _typed(), SHORT.busy_timeout_ms) == 1
        assert _said(capsys) == [NOT_CHANGED + RUNNING, STOP_IT]
        assert (names(data_dir), left(data_dir)) == before
        assert program.ask("GET", "/api/auth/state", login).json()["state"] == "logged_in"
        if ends == "killed":
            process.kill()
        else:
            tell(process, ends)
        assert _run(data_dir, _typed(NEW, NEW)) == 0
        assert _said(capsys) == [NAMED, DONE]
    with child("serve", data_dir, str(file)) as process:
        program = Running(process)
        assert program.ask("GET", "/api/auth/state", login).json()["state"] == "login"
        tries = [{"username": NAME, "password": password} for password in (PASSWORD, NEW)]
        assert [program.ask("POST", "/api/auth/login", json=sent).status_code for sent in tries] == [401, 200]


def test_a_file_of_v2_is_upgraded_and_only_the_password_differs(
    data_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    v2_file(database_file(data_dir))
    (data_dir.parent / "second").mkdir()
    before, prompts = v2_values(database_file(data_dir)), []

    def ask(prompt: str) -> str:
        prompts.append(prompt)
        with pytest.raises(DatabaseError) as caught:  # so no start can come between the two questions
            InstanceLock(data_dir, SHORT.busy_timeout_ms)
        assert caught.value.code is DatabaseErrorCode.INSTANCE_LOCKED
        return NEW

    assert _run(data_dir, ask) == 0
    assert _said(capsys) == ["account: synthetic-user (حساب تجريبي)", DONE]
    assert prompts == ["new password, 8 characters or more (nothing shows while you type): ", "the same again: "]
    after = v2_values(database_file(data_dir))
    assert after["records"] == before["records"]
    [was], [now] = before["users"], after["users"]
    assert [old == new for old, new in zip(was, now, strict=True)] == [True] * 5 + [False] + [True] * 4
    assert names(data_dir) == {LOCK_FILE, "library.db", "backups"}  # no -wal: it closed the database
    [backup] = backups_in(data_dir / "backups", "before-upgrade")
    assert names(data_dir.parent / "second") == {backup.name}
    assert v2_values(backup) == before
    with logins(data_dir) as (_, sessions):
        assert sessions.log_in("synthetic-user", NEW, T0)


def _stops(_: str) -> str:
    raise KeyboardInterrupt


def _ends(_: str) -> str:
    raise EOFError


BY_HAND = "it was stopped by hand"
TOO_SHORT = "it needs 8 characters or more, all of them valid text"
# What is there; what is typed; what it says after the account's name, if it comes to that.
NOTHING_CHANGES: dict[str, tuple[int | None, Callable[[str], str], list[str]]] = {
    "no database": (None, _typed(), ["DATA_DIR has no library.db; start the program, and it says what to do"]),
    "no account": (0, _typed(), ["there is no account yet; start the program and make it there"]),
    "two accounts": (2, _typed(), ["there are 2 accounts, and this command cannot choose between them"]),
    "7 characters": (1, _typed("1234567"), [NAMED, TOO_SHORT]),
    "half a character": (1, _typed("synthetic \udcff"), [NAMED, TOO_SHORT]),
    "not the same": (1, _typed(NEW, NEW + " "), [NAMED, "the two are not the same"]),
    "Ctrl-C": (1, _stops, [NAMED, "", BY_HAND]),
    "Ctrl-D": (1, _ends, [NAMED, "", BY_HAND]),
}


@pytest.mark.parametrize("what", NOTHING_CHANGES)
def test_what_it_cannot_do_it_says_and_changes_nothing(
    data_dir: Path, capsys: pytest.CaptureFixture[str], what: str
) -> None:
    accounts, ask, (*first, why) = NOTHING_CHANGES[what]
    if accounts is not None:
        with logins(data_dir) as (database, sessions):
            for name in (NAME, "another")[:accounts]:
                add_account(database, name)
            if accounts:
                begun(sessions)
    before = everything_in(data_dir)
    assert _run(data_dir, ask) == 1
    assert _said(capsys, "1234567") == [*first, NOT_CHANGED + why]
    assert everything_in(data_dir) == before
    InstanceLock(data_dir, SHORT.busy_timeout_ms).release()  # it is free


def test_an_argument_is_refused_and_not_repeated_and_wrong_settings_are_named(
    data_dir: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = settings_file(data_dir.parent)
    assert command.main([NEW], file, None, {"DATA_DIR": str(data_dir)}, _typed()) == 1
    [line] = _said(capsys, "synthetic")
    assert line.startswith(NOT_CHANGED + "it takes no argument, it asks for the password itself")
    assert command.main([], file, None, {}, _typed()) == 1
    assert command.main([], file, None, {"DATA_DIR": str(data_dir / "missing")}, _typed()) == 1
    assert [line.split(": ")[:2] for line in _said(capsys, str(data_dir))] == [["CONFIG_INVALID", "DATA_DIR"]] * 2
    assert names(data_dir) == set()


@pytest.mark.parametrize("encoding", [None, "utf-8", "cp1256", "cp1252", "ascii"])
def test_an_arabic_name_is_printed_whatever_the_code_page(data_dir: Path, encoding: str | None) -> None:
    """Into a pipe, by a process of its own; None is what this system gives one: on Windows its own code page."""
    with started(data_dir) as database:
        add_account(database)
    with child("set-password", data_dir, str(settings_file(data_dir.parent)), NEW, NEW, encoding=encoding) as process:
        said = [heard(process), heard(process)]
        assert process.wait() == 0
    used = encoding or locale.getencoding()
    assert said == [f"account: {NAME} ({SHOWN.encode(used, 'backslashreplace').decode(used)})", DONE]
    assert (SHOWN in said[0]) is (used.lower() in ("utf-8", "cp1256"))


# --- the hidden question --------------------------------------------------------------------------------------------


def test_without_a_terminal_it_asks_nothing(data_dir: Path) -> None:
    """A pipe in place of the keyboard."""
    with started(data_dir) as database:
        add_account(database)
    before = everything_in(data_dir)
    with child("set-password", data_dir, str(settings_file(data_dir.parent))) as process:
        said = [heard(process), heard(process)]
        assert process.wait() == 1
    why = "a password is typed by hand; run this in a terminal window of its own"
    assert said == [NAMED, NOT_CHANGED + why]
    assert everything_in(data_dir) == before


def test_a_window_that_cannot_hide_the_typing_is_refused(
    data_dir: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    class Window(io.StringIO):
        def isatty(self) -> bool:
            return True

    with started(data_dir) as database:
        add_account(database)
    monkeypatch.setattr(sys, "stdin", Window(f"{NEW}\n{NEW}\n"))
    monkeypatch.setattr(getpass, "getpass", getpass.fallback_getpass)  # type: ignore[attr-defined]
    assert _run(data_dir, command.hidden) == 1
    assert _said(capsys) == [NAMED, NOT_CHANGED + "this window cannot hide what is typed; use another terminal"]


@pytest.mark.skipif(sys.platform == "win32", reason="Windows has no such terminal for a test: S-32 tries it by hand")
def test_what_is_typed_at_a_real_terminal_is_not_shown(data_dir: Path) -> None:
    import pty  # which Windows does not have

    with started(data_dir) as database:
        add_account(database)
    screen, keyboard = pty.openpty()
    shown = b""

    def until(word: str) -> None:
        nonlocal shown
        while word.encode() not in shown:
            part = os.read(screen, 1024)  # an error, or nothing, once the other side has gone
            assert part, shown
            shown += part

    with child("set-password", data_dir, str(settings_file(data_dir.parent)), terminal=keyboard) as process:
        os.close(keyboard)
        for question in ("while you type): ", "the same again: "):
            until(question)
            os.write(screen, f"{NEW}\n".encode())
        until(DONE)
        assert process.wait() == 0
    os.close(screen)
    told = shown.decode().replace("\r\n", "\n")
    asked = "new password, 8 characters or more (nothing shows while you type): \nthe same again: \n"
    assert told.startswith(f"{NAMED}\n{asked}{DONE}")
    with logins(data_dir) as (_, sessions):
        assert sessions.log_in(NAME, NEW, T0)
