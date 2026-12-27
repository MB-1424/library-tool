"""One connection writes and every other one only reads (S-18 AC-7; CLAUDE_V3 §4.8). Who waits here waits for another
side's word, never for a time (the guard in database_world.py)."""

import sqlite3
import threading
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from database_world import LIMIT_S, SHORT, child, heard, names, started, tell

from libtool.db.database import DATABASE_FILE, Database
from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.db.instance import LOCK_FILE

ADD = "INSERT INTO records (extracted_json, final_json, status) VALUES (?, ?, 'extracted')"
COUNT = "SELECT count(*) FROM records"


@pytest.fixture
def database(tmp_path: Path) -> Iterator[Database]:
    with started(tmp_path, settings=SHORT) as opened:
        yield opened


def _count(database: Database) -> int:
    with database.reading() as connection:
        return int(connection.execute(COUNT).fetchone()[0])


def test_eight_threads_that_write_while_others_read_lose_nothing_and_never_overlap(tmp_path: Path) -> None:
    inside: list[int] = []
    together: set[int] = set()
    over = threading.Event()

    def write(who: int) -> None:
        for number in range(25):
            with shared.writing() as connection:
                inside.append(who)
                together.add(len(inside))
                # Read, then write by it: a second writer in between would give two records the same number.
                count = connection.execute(COUNT).fetchone()[0]
                connection.execute(ADD, (str(count), f"{who}-{number}"))
                inside.remove(who)

    def read() -> int:
        seen = 0
        while not over.is_set():
            with shared.reading() as connection:
                count = connection.execute(COUNT).fetchone()[0]
                last = connection.execute("SELECT max(CAST(extracted_json AS INTEGER)) FROM records").fetchone()[0]
                assert count == (0 if last is None else last + 1)  # one state of the file, never half a write
                assert count >= seen
                seen = count
        return seen

    # Each thread's 25 writes may have to wait for the other 175.
    with started(tmp_path) as shared, ThreadPoolExecutor(12) as pool:
        try:
            readers = [pool.submit(read) for _ in range(4)]
            for writer in [pool.submit(write, who) for who in range(8)]:
                writer.result(LIMIT_S)
        finally:
            over.set()
        assert all(reader.result(LIMIT_S) <= 200 for reader in readers)
        with shared.reading() as connection:
            rows = connection.execute("SELECT extracted_json, final_json FROM records ORDER BY id").fetchall()
    assert [int(number) for number, _ in rows] == list(range(200))
    assert {text for _, text in rows} == {f"{who}-{number}" for who in range(8) for number in range(25)}
    assert together == {1}


def test_a_read_during_a_write_is_answered_at_once_and_sees_the_state_before_it(database: Database) -> None:
    with ThreadPoolExecutor(1) as pool:
        with database.writing() as connection:
            connection.execute(ADD, ("{}", "{}"))
            assert pool.submit(_count, database).result(LIMIT_S) == 0  # the write stays open until this has come
        assert _count(database) == 1
        with database.reading() as connection:
            assert connection.execute(COUNT).fetchone()[0] == 1
            with database.writing() as writer:
                writer.execute(ADD, ("{}", "{}"))
            assert connection.execute(COUNT).fetchone()[0] == 1  # what began on one state ends on it
    assert _count(database) == 2


def test_a_second_write_begins_only_after_the_first_has_ended(tmp_path: Path) -> None:
    order = []
    comes = threading.Event()

    def second() -> None:
        comes.set()
        with shared.writing():
            order.append("the second begins")

    with started(tmp_path) as shared:
        with ThreadPoolExecutor(1) as pool, shared.writing():
            waiting = pool.submit(second)
            assert comes.wait(LIMIT_S)
            order.append("the first ends")
            # Leaving the `with` ends the first write, then waits for the second one's thread.
        waiting.result(LIMIT_S)
    assert order == ["the first ends", "the second begins"]


def test_a_file_that_another_program_holds_gives_db_busy_and_reads_go_on(tmp_path: Path) -> None:
    with started(tmp_path, settings=SHORT) as database:
        with database.writing() as connection:
            connection.execute(ADD, ("{}", "{}"))
        with child("hold", tmp_path) as other:
            assert heard(other) == "holds it"  # and until it is told otherwise, below
            with pytest.raises(DatabaseError) as caught, database.writing():
                pytest.fail("a write began while another program held the file")
            assert caught.value.code is DatabaseErrorCode.BUSY
            assert _count(database) == 1
            tell(other, "go on")
            assert heard(other) == "let go"
        with database.writing() as connection:
            connection.execute(ADD, ("{}", "{}"))
        assert _count(database) == 2


def test_a_write_that_gets_no_turn_gives_db_busy_and_not_a_program_that_hangs(database: Database) -> None:
    with database.writing() as connection:
        connection.execute(ADD, ("{}", "{}"))
        with pytest.raises(DatabaseError, match="DB_BUSY: another write of this program"), database.writing():
            pytest.fail("a write began inside another")
    assert _count(database) == 1  # and the first one is whole


def test_a_write_that_fails_stores_nothing_and_the_next_one_works(database: Database) -> None:
    with pytest.raises(DatabaseError) as caught, database.writing() as connection:
        connection.execute(ADD, ("{}", "{}"))
        connection.execute(ADD, ("{}", None))
    assert (caught.value.code, caught.value.detail) == (DatabaseErrorCode.ERROR, "SQLITE_CONSTRAINT_NOTNULL")
    with pytest.raises(ZeroDivisionError), database.writing() as connection:
        connection.execute(ADD, ("{}", "{}"))
        _ = 1 / 0
    with pytest.raises(sqlite3.ProgrammingError), database.writing() as connection:  # a bug, so no database error
        connection.execute(ADD, ("{}", "{}"))
        connection.execute(ADD, ("{}",))
    assert _count(database) == 0
    with database.writing() as connection:
        connection.execute(ADD, ("{}", "{}"))
    assert _count(database) == 1


def test_a_run_that_only_read_leaves_no_wal_behind(tmp_path: Path) -> None:
    """A WAL that stays after the end says that the program crashed. A reader cannot take it away, so the writer must be
    the first to open it and the last to let go."""
    with started(tmp_path) as database:
        assert _count(database) == 0
    assert names(tmp_path) == {LOCK_FILE, DATABASE_FILE}


def test_a_reader_cannot_write_and_every_connection_has_the_plans_settings(database: Database) -> None:
    with pytest.raises(DatabaseError, match="SQLITE_READONLY"), database.reading() as connection:
        connection.execute(ADD, ("{}", "{}"))
    with pytest.raises(DatabaseError, match="SQLITE_CONSTRAINT_FOREIGNKEY"), database.writing() as connection:
        connection.execute("INSERT INTO records (extracted_json, final_json, status, user_id) VALUES ('', '', '', 77)")
    with database.reading() as reader, database.writing() as writer:
        for connection in (reader, writer):
            found = [
                connection.execute(f"PRAGMA {name}").fetchone()[0]
                for name in ("journal_mode", "synchronous", "foreign_keys", "busy_timeout")
            ]
            assert found == ["wal", 2, 1, 50]  # synchronous 2 is FULL
