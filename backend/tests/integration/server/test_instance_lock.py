"""One process per DATA_DIR (S-18 AC-8; CLAUDE_V3 §4.1), shown with real processes: the second one ends with
INSTANCE_LOCKED and changes nothing, and after the first is killed a new one starts."""

from pathlib import Path

import pytest
from database_world import PATIENT, SHORT, child, database_file, heard, names, sha256

from libtool.db.errors import DatabaseError, DatabaseErrorCode
from libtool.db.instance import LOCK_FILE, InstanceLock
from libtool.settings_files import SettingsError


def _bytes(data_dir: Path) -> tuple[str, str]:
    return sha256(database_file(data_dir)), sha256(data_dir / "library.db-wal")


def test_the_process_that_a_test_kills_is_the_program_itself(tmp_path: Path) -> None:
    """Every test that kills one and goes on at once rests on this (`child`)."""
    with child("who", tmp_path) as process:
        assert heard(process) == str(process.pid)


def test_a_second_process_is_refused_and_after_a_kill_a_new_one_starts(tmp_path: Path) -> None:
    with child("start", tmp_path) as first:
        assert heard(first) == "runs with 1"  # it holds the lock from here until it is killed, below
        before = _bytes(tmp_path)
        with child("start", tmp_path, str(SHORT.busy_timeout_ms)) as second:
            assert heard(second) == "ended with INSTANCE_LOCKED"
            assert second.wait() == 1
        assert _bytes(tmp_path) == before
        assert first.poll() is None
        first.kill()
        first.wait()
    with child("start", tmp_path) as third:
        assert heard(third) == "runs with 2"  # what the first had stored is there, though it never closed the file


def test_the_lock_is_one_per_folder_and_ends_with_its_holder(tmp_path: Path) -> None:
    (tmp_path / "other").mkdir()
    patient = PATIENT.busy_timeout_ms
    with InstanceLock(tmp_path, patient) as lock, InstanceLock(tmp_path / "other", patient):
        assert lock.held
        with pytest.raises(DatabaseError) as caught:
            InstanceLock(tmp_path, SHORT.busy_timeout_ms)
        assert caught.value.code is DatabaseErrorCode.INSTANCE_LOCKED
        assert str(tmp_path) not in str(caught.value)
    assert not lock.held
    with InstanceLock(tmp_path, patient):
        assert names(tmp_path) == {LOCK_FILE, "other"}  # the file stays, and it is what the next one locks
    lock.release()  # a second release does nothing


def test_a_folder_that_takes_no_file_is_named_without_its_path(tmp_path: Path) -> None:
    with pytest.raises(SettingsError) as caught:
        InstanceLock(tmp_path / "missing", PATIENT.busy_timeout_ms)
    assert caught.value.problems == [f"DATA_DIR: its {LOCK_FILE} cannot be opened (FileNotFoundError)"]
