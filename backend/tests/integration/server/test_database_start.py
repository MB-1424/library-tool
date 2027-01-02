"""The upgrade at the start (S-18 AC-5; CLAUDE_V3 §4.8): a new file and V2's reach the same tables, a second start
changes nothing, and a file that is refused, or whose upgrade fails or is cut off, stays as it was."""

import json
import logging
import mmap
import re
import sqlite3
import sys
import time
from collections.abc import Callable
from contextlib import closing
from pathlib import Path

import pytest
from database_world import (
    MAY_BE,
    PATIENT,
    SHORT,
    V2_RECORDS,
    V2_USERS,
    Clock,
    child,
    copy_of_a_crash,
    crashed,
    database_file,
    everything,
    heard,
    left,
    names,
    sha256,
    started,
    tell,
    v2_file,
    v2_values,
)

from libtool.db import database, waiting
from libtool.db.connection import Mode, connect
from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.db.instance import InstanceLock
from libtool.db.migrations import KNOWN_SHA256, SQL, Migration, load_migrations
from libtool.observability.logs import JsonFormatter
from libtool.server_settings import DatabaseSettings

FAILS = Migration(
    7,
    "0007_fails.sql",
    "ALTER TABLE records ADD COLUMN extra TEXT; UPDATE records SET final_json = 'lost'; DELETE FROM users;"
    " INSERT INTO nowhere VALUES (1);",
)
BREAKS_A_REFERENCE = Migration(
    7, "0007_reference.sql", "PRAGMA defer_foreign_keys = ON; UPDATE records SET user_id = 77;"
)


def _tables(path: Path) -> list[tuple[str, ...]]:
    with closing(connect(path, "ro&immutable=1", 0)) as file:
        return file.execute("SELECT type, name, tbl_name, sql FROM sqlite_schema ORDER BY name").fetchall()


def _rows(path: Path, query: str) -> list[tuple[object, ...]]:
    with closing(connect(path, "ro&immutable=1", 0)) as file:
        return file.execute(query).fetchall()


def _refused(
    data_dir: Path, migrations: list[Migration] | None = None, settings: DatabaseSettings = PATIENT
) -> DatabaseError:
    with pytest.raises(DatabaseError) as caught, started(data_dir, migrations, settings):
        pass
    assert str(data_dir) not in str(caught.value)
    return caught.value


def _backups(data_dir: Path) -> list[Path]:
    folder = data_dir / "backups"
    return sorted(folder.iterdir()) if folder.exists() else []


def test_a_new_file_v2s_and_an_older_versions_reach_the_same_tables(tmp_path: Path) -> None:
    kinds = ("new", "v2", "v2-before-accounts", "s-18", "s-19", "s-20", "s-21")
    for name in kinds:
        (tmp_path / name).mkdir()
    v2_file(database_file(tmp_path / "v2"))
    v2_file(database_file(tmp_path / "v2-before-accounts"), accounts=-1)
    for name, known in (("s-18", 2), ("s-19", 3), ("s-20", 4), ("s-21", 5)):
        with started(tmp_path / name, load_migrations()[:known]):
            pass
    found = []
    for name in kinds:
        with started(tmp_path / name):
            pass
        file = database_file(tmp_path / name)
        assert _rows(file, "SELECT migration, sha256 FROM schema_meta") == [*enumerate(KNOWN_SHA256.values(), start=1)]
        assert _rows(file, "PRAGMA user_version") == [(6,)]
        found.append(_tables(file))
    assert found == [found[0]] * len(kinds)
    assert not _backups(tmp_path / "new")  # nothing was there to lose


def test_every_value_of_v2_stays_and_its_account_owns_its_records(tmp_path: Path) -> None:
    file = database_file(tmp_path)
    v2_file(file)
    before = v2_values(file)
    assert (len(before["records"]), len(before["users"])) == (9, 1)
    with started(tmp_path):
        pass
    assert v2_values(file) == before
    [backup] = _backups(tmp_path)
    assert re.fullmatch(r"library-\d{8}T\d{12}Z-before-upgrade-[0-9a-f]{16}\.db", backup.name)
    assert v2_values(backup) == before
    assert _rows(backup, "PRAGMA user_version") == [(0,)]
    owned = "SELECT DISTINCT user_id, version, created_at_utc, updated_at_utc FROM records"
    assert _rows(file, owned) == [(1, 1, None, None)]
    assert _rows(file, "SELECT role, disabled_at, password_changed_at FROM users") == [("admin", None, None)]


A_JOB = (
    "INSERT INTO items (user_id, state, created_at, changed_at) VALUES (1, 'draft', 'T', 'T')",
    "INSERT INTO jobs (item_id, user_id, state, begun_at, ended_at) VALUES (1, 1, 'partial', 'T', 'T')",
    "INSERT INTO job_parts (job_id, component, outcome, result) VALUES (1, 'metadata', 'ok', '{\"author\": null}')",
    "INSERT INTO job_parts (job_id, component, page, outcome, code) VALUES (1, 'abstract', 2, 'failed', 'INTERNAL')",
)


@pytest.mark.parametrize(
    ("known", "new", "grown"),
    [
        (2, {"sessions"}, set()),
        (3, {"items", "item_images"}, set()),
        (4, {"jobs", "job_parts"}, set()),
        (5, {"job_part_images", "provider_calls"}, {"jobs", "job_parts"}),
    ],
    ids=["s-18", "s-19", "s-20", "s-21"],
)
def test_the_file_of_the_version_before_gets_the_new_tables_and_a_backup_first(
    tmp_path: Path, known: int, new: set[str], grown: set[str]
) -> None:
    """As an earlier step's program left it: every value stays, V3's own columns too, and nothing else is new. A table
    that has `grown` has one column more, at its end and empty."""
    file = database_file(tmp_path)
    v2_file(file)
    with started(tmp_path, load_migrations()[:known]) as database, database.writing() as connection:
        for statement in A_JOB if grown else ():
            connection.execute(statement)
    before, [first] = everything(file), _backups(tmp_path)
    with started(tmp_path, load_migrations()[: known + 1]):
        pass
    after = everything(file)
    [backup] = set(_backups(tmp_path)) - {first}
    assert everything(backup) == before
    assert before["version"] == [(known,)]
    assert [after.pop(table) for table in new] == [[]] * len(new)
    added = {row[1:3] for row in set(after["schema"]) - set(before["schema"])}
    indexes = {("jobs_key", "jobs")} if grown else set()
    assert added == {row[1:3] for row in after["schema"] if row[2] in new} | {(name, name) for name in grown} | indexes
    assert {row[1:3] for row in set(before["schema"]) - set(after["schema"])} == {(name, name) for name in grown}
    for table in set(before) - {"schema", "version", "schema_meta"}:
        more = ("null", None) if table in grown else ()
        assert after[table] == [(*row, *more) for row in before[table]]
    assert after["schema_meta"][:known] == before["schema_meta"]
    once = sha256(file)
    with started(tmp_path, load_migrations()[: known + 1]):
        pass
    assert (sha256(file), len(_backups(tmp_path))) == (once, 2)


@pytest.mark.parametrize("accounts", [-1, 0, 2])
def test_without_the_one_account_nobody_gets_a_right_or_a_record(tmp_path: Path, accounts: int) -> None:
    v2_file(database_file(tmp_path), accounts=accounts)
    with started(tmp_path):
        pass
    assert _rows(database_file(tmp_path), "SELECT DISTINCT user_id FROM records") == [(None,)]
    assert _rows(database_file(tmp_path), "SELECT role FROM users") == [(None,)] * max(accounts, 0)


def test_a_second_start_changes_nothing(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    with started(tmp_path):
        pass
    before, backups = sha256(database_file(tmp_path)), _backups(tmp_path)
    with started(tmp_path):
        pass
    assert (sha256(database_file(tmp_path)), _backups(tmp_path)) == (before, backups)
    assert names(tmp_path) == {"library.db", "instance.lock", "backups"}


def test_an_upgrade_is_logged_by_its_versions_and_its_backups_name_only(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.INFO)
    v2_file(database_file(tmp_path))
    for _ in range(2):  # the second start changes nothing, so it says nothing
        with started(tmp_path):
            pass
    [line] = [json.loads(JsonFormatter().format(record)) for record in caplog.records]
    [backup] = _backups(tmp_path)
    assert line["fields"] == {"from_version": 0, "to_version": 6, "backup": backup.name}


@pytest.mark.parametrize("start_from", ["V2's file", "this version's file"])
@pytest.mark.parametrize("bad", [FAILS, BREAKS_A_REFERENCE], ids=lambda bad: bad.name)
def test_an_upgrade_that_fails_halfway_leaves_the_file_as_it_was(
    tmp_path: Path, start_from: str, bad: Migration
) -> None:
    file = database_file(tmp_path)
    v2_file(file)
    if start_from == "this version's file":
        with started(tmp_path):
            pass
        [first] = _backups(tmp_path)
        first.unlink()
    before, values, tables = sha256(file), v2_values(file), _tables(file)
    error = _refused(tmp_path, [*load_migrations(), bad])
    [backup] = _backups(tmp_path)
    assert error.code is DatabaseErrorCode.UNUSABLE
    assert error.detail.startswith(f"{bad.name} failed; the file is as it was, its backup is {backup.name}")
    assert sha256(file) == before
    assert (v2_values(backup), _tables(backup)) == (values, tables)
    with started(tmp_path):  # and the program that made it still starts on it
        pass
    assert v2_values(file) == values


def test_an_upgrade_that_is_cut_off_halfway_is_undone_by_the_next_start(tmp_path: Path) -> None:
    file = database_file(tmp_path)
    v2_file(file, records=60, padding=20_000)
    before, values = sha256(file), v2_values(file)
    with child("stop-halfway", tmp_path) as process:
        assert heard(process) == "halfway"
        process.kill()
        process.wait()
    assert sha256(file) != before  # it had written into the file, or this would show nothing
    with started(tmp_path):
        pass
    assert v2_values(file) == values
    assert _rows(file, "PRAGMA user_version") == [(6,)]
    assert all(v2_values(backup) == values for backup in _backups(tmp_path))


def test_no_upgrade_without_its_backup(tmp_path: Path) -> None:
    file = database_file(tmp_path)
    v2_file(file)
    before = sha256(file)
    (tmp_path / "backups").touch()  # a file where the folder belongs
    expected = "the backup before the upgrade failed, so nothing was changed (FileExistsError)"
    assert _refused(tmp_path).detail == expected
    assert sha256(file) == before


def _forgets_a_record(copy: Path) -> None:
    _change(copy, "DELETE FROM records WHERE id = 1")


def _is_damaged(copy: Path) -> None:
    with copy.open("r+b") as file:
        file.seek(36)
        file.write(b"\0\0\0\5")  # as "with a wrong count", below: every record still reads


@pytest.mark.parametrize("harm", [_forgets_a_record, _is_damaged])
def test_no_upgrade_with_a_backup_that_is_not_the_database(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, harm: Callable[[Path], None]
) -> None:
    file = database_file(tmp_path)
    v2_file(file)
    before = sha256(file)

    def harmed(path: Path, mode: Mode, busy_timeout_ms: int) -> sqlite3.Connection:
        if mode != "rwc":  # the copy is written; now it is opened to be checked
            harm(path)
        return connect(path, mode, busy_timeout_ms)

    monkeypatch.setattr("libtool.db.backup.connect", harmed)
    assert _refused(tmp_path).detail == "the backup before the upgrade failed, so nothing was changed (DatabaseError)"
    assert (sha256(file), _backups(tmp_path)) == (before, [])


def _change(path: Path, *statements: str) -> None:
    with closing(sqlite3.connect(database=path, autocommit=True)) as file:
        for statement in statements:
            file.execute(statement)


def _this_version(path: Path) -> None:
    with started(path.parent):
        pass


def _other_program(path: Path) -> None:
    _change(path, "CREATE TABLE bookmarks (url TEXT)", "INSERT INTO bookmarks VALUES ('synthetic')")


def _extra_column(path: Path) -> None:
    v2_file(path)
    _change(path, "ALTER TABLE records ADD COLUMN mine TEXT")


def _extra_table(path: Path) -> None:
    v2_file(path)
    _change(path, "CREATE TABLE mine (x)")


def _other_type(path: Path) -> None:
    _change(path, V2_RECORDS.replace("midad_record_id  TEXT", "midad_record_id  BLOB"), V2_USERS)


def _no_database(path: Path) -> None:
    path.write_bytes(b"synthetic text\n" * 400)


def _damaged(path: Path, start: int, damage: bytes) -> None:
    v2_file(path, records=60, padding=500)
    data = bytearray(path.read_bytes())
    data[start : start + len(damage)] = damage
    path.write_bytes(data)


REFUSED: dict[str, tuple[Callable[[Path], None], str]] = {
    "another program's": (_other_program, "the file's tables are not the ones of version 0"),
    "V2's with one more column": (_extra_column, "the file's tables are not the ones of version 0"),
    "V2's with one more table": (_extra_table, "the file's tables are not the ones of version 0"),
    "V2's with another type": (_other_type, "the file's tables are not the ones of version 0"),
    "no database at all": (_no_database, "the file cannot be used (SQLITE_NOTADB)"),
    "with a page lost": (lambda path: _damaged(path, 4096, b"\xff" * 4096), "the file cannot be used (SQLITE_CORRUPT)"),
    # Its header counts 5 free pages and there are none: every record still reads, only the check sees it.
    "with a wrong count": (lambda path: _damaged(path, 36, b"\0\0\0\5"), "the file is damaged (problems found: 1)"),
}
CHANGED: dict[str, tuple[str, str]] = {
    "from a newer program": (
        "PRAGMA user_version = 9",
        "the file has version 9, from a newer program; this one knows up",
    ),
    "with a version below zero": ("PRAGMA user_version = -1", "the file's tables are not the ones of version -1"),
    "without a table": ("DROP TABLE users", "the file's tables are not the ones of version 6"),
    "with an index of someone's": (
        "CREATE INDEX mine ON records (status)",
        "the file's tables are not the ones of vers",
    ),
    "from other migrations": (
        "UPDATE schema_meta SET sha256 = 'x' WHERE migration = 1",
        "the file was upgraded by other",
    ),
    "with a migration missing": (
        "DELETE FROM schema_meta WHERE migration = 2",
        "the file was upgraded by other migrat",
    ),
}


@pytest.mark.parametrize("kind", REFUSED)
def test_a_file_that_is_not_ours_is_refused_and_keeps_every_byte(tmp_path: Path, kind: str) -> None:
    make, detail = REFUSED[kind]
    file = database_file(tmp_path)
    make(file)
    before = sha256(file)
    error = _refused(tmp_path)
    assert (error.code, error.detail[: len(detail)]) == (DatabaseErrorCode.UNUSABLE, detail)
    assert sha256(file) == before
    assert names(tmp_path) == {"library.db", "instance.lock"}  # no backup either: nothing was going to change


@pytest.mark.parametrize("kind", CHANGED)
def test_a_file_of_ours_that_was_changed_is_refused_and_keeps_every_byte(tmp_path: Path, kind: str) -> None:
    statement, detail = CHANGED[kind]
    file = database_file(tmp_path)
    _this_version(file)
    _change(file, statement)
    before = sha256(file)
    error = _refused(tmp_path)
    assert (error.code, error.detail[: len(detail)]) == (DatabaseErrorCode.UNUSABLE, detail)
    assert sha256(file) == before
    assert not _backups(tmp_path)


def test_what_a_crash_left_beside_a_refused_file_stays_too(tmp_path: Path) -> None:
    before = crashed(tmp_path)
    newer = load_migrations()[:1]  # to a program that knows only the first migration, this file is from a newer one
    assert "from a newer program" in _refused(tmp_path, list(newer)).detail
    assert left(tmp_path) == before


def test_a_start_after_a_crash_waits_while_a_program_has_the_shared_memory_file_mapped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The real thing: Windows refuses to empty a file that is mapped, macOS and Linux do not. The map ends only when
    the start has met it and waits, so no speed matters."""
    data_dir = copy_of_a_crash(tmp_path)
    before = left(data_dir)
    waits = []
    with (data_dir / "library.db-shm").open("rb") as file:
        held = mmap.mmap(file.fileno(), 0, access=mmap.ACCESS_READ)
    with held:
        if sys.platform == "win32":
            assert _refused(data_dir, settings=SHORT).code is DatabaseErrorCode.BUSY
            assert left(data_dir) == before

        def wait(seconds: float) -> None:
            waits.append(seconds)
            held.close()
            time.sleep(seconds)

        monkeypatch.setattr(waiting, "sleep", wait)
        with started(data_dir) as opened, opened.reading() as connection:
            assert connection.execute("SELECT count(*) FROM records").fetchone() == (1,)
    assert bool(waits) == (sys.platform == "win32")


def _windows_refuses(
    monkeypatch: pytest.MonkeyPatch, times: int, name: str = "SQLITE_IOERR_TRUNCATE", first_opens: bool = True
) -> list[str]:
    """As on Windows, whatever this system is: `times` tries fail at the statement that opens the WAL. The first of them
    has really opened it (`first_opens`), so closing could write it back; the rest touch no file, so nothing on this
    machine has a say. The list tells which tries failed."""
    tries: list[str] = []

    class Refused(sqlite3.Connection):
        def execute(self, sql: str, *values: object) -> sqlite3.Cursor:
            if sql == "PRAGMA synchronous = FULL":
                tries.append("failed" if len(tries) < times else "opened")
                if tries[-1] == "failed":
                    if first_opens and len(tries) == 1:
                        super().execute(sql)
                    error = sqlite3.OperationalError("disk I/O error")
                    error.sqlite_errorname, error.sqlite_errorcode = name, getattr(sqlite3, name)
                    raise error
            return super().execute(sql, *values)  # type: ignore[arg-type]

    real = sqlite3.connect
    monkeypatch.setattr("libtool.db.connection.sqlite3.connect", lambda **how: real(**how, factory=Refused))
    monkeypatch.setattr(waiting, "ON_WINDOWS", True)
    return tries


def test_a_start_that_windows_refuses_for_a_moment_goes_on_and_has_every_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_dir = copy_of_a_crash(tmp_path)
    clock = Clock(monkeypatch)
    tries = _windows_refuses(monkeypatch, 3, first_opens=False)
    with started(data_dir) as opened:
        assert (tries, len(clock.waits)) == (["failed"] * 3 + ["opened"], 3)
        with opened.reading() as connection:
            assert connection.execute("SELECT count(*) FROM records").fetchone() == (1,)


def test_a_start_that_windows_refuses_throughout_is_busy_and_keeps_every_byte(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_dir = copy_of_a_crash(tmp_path)
    before = left(data_dir)
    clock = Clock(monkeypatch)
    tries = _windows_refuses(monkeypatch, 10_000)
    error = _refused(data_dir)
    assert error.code is DatabaseErrorCode.BUSY
    assert error.detail == f"the file is not free now (SQLITE_IOERR_TRUNCATE: {MAY_BE})"
    assert clock.now == pytest.approx(PATIENT.busy_timeout_ms / 1000, rel=0.05)
    assert len(tries) == len(clock.waits) + 1
    assert left(data_dir) == before


def test_another_failure_of_the_disk_is_not_waited_for_and_keeps_every_byte(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    data_dir = copy_of_a_crash(tmp_path)
    before = left(data_dir)
    clock = Clock(monkeypatch)
    tries = _windows_refuses(monkeypatch, 10_000, "SQLITE_IOERR_READ")
    error = _refused(data_dir)
    assert (error.code, error.detail) == (DatabaseErrorCode.UNUSABLE, "the file cannot be used (SQLITE_IOERR_READ)")
    assert (tries, clock.waits) == (["failed"], [])
    assert left(data_dir) == before


def test_v2s_file_copied_beside_the_wal_of_a_crashed_one_is_refused(tmp_path: Path) -> None:
    file = database_file(tmp_path)
    crashed(tmp_path)
    file.unlink()
    v2_file(tmp_path / "v2.db")
    (tmp_path / "v2.db").rename(file)
    before = v2_values(file)
    assert "library.db-wal belongs to another database" in _refused(tmp_path).detail
    assert v2_values(file) == before


def test_v2s_own_file_and_any_link_are_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    v2, data_dir = tmp_path / "v2", tmp_path / "data-dir"  # synthetic stand-ins: the real one is never touched
    v2.mkdir()
    data_dir.mkdir()
    v2_file(database_file(v2))
    before = sha256(database_file(v2))
    monkeypatch.setattr(database, "V2_DATA", v2)
    database_file(data_dir).hardlink_to(database_file(v2))
    assert _refused(data_dir).detail == "library.db must be a file of its own, not a link"
    database_file(data_dir).unlink()
    monkeypatch.setattr(database, "V2_DATA", tmp_path / "elsewhere")
    try:
        database_file(data_dir).symlink_to(database_file(v2))
    except OSError:
        pytest.skip("this Windows account may not make links")
    assert _refused(data_dir).detail == "library.db must be a file of its own, not a link"
    assert sha256(database_file(v2)) == before


@pytest.mark.parametrize("on_windows", [True, False])
def test_a_file_that_cannot_be_written_ends_the_start_and_not_the_first_save(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, on_windows: bool
) -> None:
    file = database_file(tmp_path)
    _this_version(file)
    clock = Clock(monkeypatch)
    monkeypatch.setattr(waiting, "ON_WINDOWS", on_windows)
    file.chmod(0o400)
    try:
        assert _refused(tmp_path).detail == "library.db cannot be written (PermissionError)"
        assert clock.waits == []  # marked read-only, which no wait takes away
    finally:
        file.chmod(0o600)


@pytest.mark.parametrize("job", ["hold", "hold-to-write"])
def test_a_file_that_another_program_holds_at_the_start_is_busy(tmp_path: Path, job: str) -> None:
    file = database_file(tmp_path)
    v2_file(file)
    before, values = sha256(file), v2_values(file)
    with child(job, tmp_path) as other:
        assert heard(other) == "holds it"
        assert (
            _refused(tmp_path, settings=SHORT).code is DatabaseErrorCode.BUSY
        )  # it holds the file until this has come
        tell(other, "go on")
        assert heard(other) == "let go"
    assert sha256(file) == before
    # Who only means to write lets others read: the backup is made and stays, the upgrade is not.
    assert [v2_values(backup) for backup in _backups(tmp_path)] == ([values] if job == "hold-to-write" else [])


def test_the_database_opens_only_with_the_lock_held(tmp_path: Path) -> None:
    lock = InstanceLock(tmp_path, PATIENT.busy_timeout_ms)
    lock.release()
    with pytest.raises(ValueError, match="not held"):
        database.open_database(lock, PATIENT)
    assert not database_file(tmp_path).exists()


def test_the_migrations_are_the_known_files_and_only_add(tmp_path: Path) -> None:
    assert sorted(path.name for path in SQL.iterdir()) == list(KNOWN_SHA256)
    for migration in load_migrations():
        assert migration.sha256 == KNOWN_SHA256[migration.name]
        # One transaction holds them all, and V2's columns stay until S-35 (R-29).
        words = {word.upper() for word in re.findall(r"\w+", re.sub(r"--.*", "", migration.sql))}
        assert not words & {"BEGIN", "COMMIT", "END", "ROLLBACK", "SAVEPOINT", "RELEASE", "PRAGMA", "VACUUM", "ATTACH"}
        assert not words & {"DROP", "RENAME", "DELETE", "REPLACE"}
    for name in KNOWN_SHA256:
        (tmp_path / name).write_bytes((SQL / name).read_bytes())
    last = tmp_path / list(KNOWN_SHA256)[-1]
    last.write_bytes(last.read_bytes().replace(b"\n", b"\r\n"))  # a Windows checkout without .gitattributes (I-62)
    with pytest.raises(DatabaseError, match=r"0006_readings\.sql is not the file this version"):
        load_migrations(tmp_path)
