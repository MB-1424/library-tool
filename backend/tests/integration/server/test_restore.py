"""The restore (S-18 AC-9; CLAUDE_V3 §4.8) on synthetic data: the exact rows come back, whatever lies beside the file
and wherever the restore is stopped; a damaged backup changes nothing; and no older data is ever written over a restored
file, neither V2's nor another V3 file's."""

import sqlite3
from collections.abc import Callable
from contextlib import closing
from pathlib import Path

import pytest
from database_world import (
    DAY,
    NOW,
    PATIENT,
    REFUSES_TO_START,
    REPLACED,
    SHORT,
    add_records,
    changed_later_and_crashed,
    child,
    daily_backup,
    database_file,
    everything,
    everything_in,
    heard,
    left,
    names,
    restored,
    sha256,
    started,
    v2_file,
    v2_values,
    with_its_wal,
)

from libtool.db.backup import backups_in
from libtool.db.errors import DatabaseError
from libtool.db.instance import LOCK_FILE, InstanceLock
from libtool.db.restore import Restored, restore


def test_a_restore_brings_back_the_exact_rows_after_later_changes_and_a_crash(tmp_path: Path) -> None:
    data_dir = tmp_path / "data-dir"
    data_dir.mkdir()
    backup = daily_backup(data_dir)
    then = everything(database_file(data_dir))
    changed_later_and_crashed(data_dir)
    replaced, digests = with_its_wal(database_file(data_dir), tmp_path / "before"), left(data_dir)
    assert (len(replaced["records"]), len(then["records"])) == (11, 9)

    assert restored(data_dir, backup) == Restored(backup, 9, data_dir / REPLACED)
    assert sha256(database_file(data_dir)) == sha256(backup)
    assert everything(database_file(data_dir)) == then
    assert names(data_dir) == {"library.db", "backups", REPLACED, LOCK_FILE}  # neither the WAL nor the shm of before
    with started(data_dir) as database, database.reading() as connection:
        rows = connection.execute("SELECT count(*) FROM records").fetchall()
    assert rows == [(9,)]
    assert everything(database_file(data_dir)) == then  # and the start wrote no old data over it
    # What it replaced is whole, with the record that was in the WAL alone.
    assert left(data_dir / REPLACED) == digests
    assert with_its_wal(data_dir / REPLACED / "library.db", tmp_path / "after") == replaced


def test_the_backup_before_an_upgrade_brings_v2s_file_back_and_it_is_upgraded_again(tmp_path: Path) -> None:
    v2_file(database_file(tmp_path))
    v2 = everything(database_file(tmp_path))
    with started(tmp_path) as database:
        add_records(database, "after the upgrade")
    [backup] = backups_in(tmp_path / "backups", "before-upgrade")
    assert restored(tmp_path, backup).records == 9
    assert everything(database_file(tmp_path)) == v2
    values = v2_values(database_file(tmp_path))
    with started(tmp_path):
        pass
    assert v2_values(database_file(tmp_path)) == values
    assert len(backups_in(tmp_path / "backups", "before-upgrade")) == 2


def test_an_old_journal_is_never_written_into_a_restored_file(tmp_path: Path) -> None:
    """An upgrade that was cut off leaves a journal that SQLite would play back into any file of this name."""
    data_dir, other = tmp_path / "data-dir", tmp_path / "other"
    data_dir.mkdir()
    other.mkdir()
    backup = daily_backup(other, records=3)
    v2_file(database_file(data_dir), records=60, padding=2_000)
    with child("stop-halfway", data_dir) as process:
        assert heard(process) == "halfway"
        process.kill()
        process.wait()
    journal = data_dir / "library.db-journal"
    assert journal.read_bytes()[:8] == b"\xd9\xd5\x05\xf9\x20\xa1\x63\xd7"  # one that SQLite would play back
    before = everything_in(data_dir)
    assert restored(data_dir, backup).records == 3
    assert everything(database_file(data_dir)) == everything(backup)
    with started(data_dir):
        pass
    assert everything(database_file(data_dir)) == everything(backup)
    for name in ("library.db", "library.db-journal"):
        assert sha256(data_dir / REPLACED / name) == before[name]


def test_a_backup_copied_by_hand_beside_the_wal_of_a_crash_is_refused(tmp_path: Path) -> None:
    """Not every restore is made with the command. SQLite would write the old rows over the new file without a word."""
    backup = daily_backup(tmp_path)
    changed_later_and_crashed(tmp_path)
    database_file(tmp_path).write_bytes(backup.read_bytes())
    before = everything_in(tmp_path)
    with (
        pytest.raises(DatabaseError, match="-wal belongs to another database than library"),
        started(tmp_path),
    ):
        pass
    assert everything_in(tmp_path) == before
    assert restored(tmp_path, backup).records == 9  # the command brings it in order
    with started(tmp_path):
        pass
    assert everything(database_file(tmp_path)) == everything(backup)


# --- stopped, refused, damaged --------------------------------------------------------------------------------------


@pytest.mark.parametrize("stop_at", range(6))
def test_a_restore_killed_at_any_point_mixes_nothing_and_the_same_command_ends_it(tmp_path: Path, stop_at: int) -> None:
    data_dir = tmp_path / "data-dir"
    data_dir.mkdir()
    backup = daily_backup(data_dir)
    changed_later_and_crashed(data_dir)
    old = with_its_wal(database_file(data_dir), tmp_path / "before")
    digests = left(data_dir)
    with child("restore", data_dir, str(backup), str(stop_at)) as process:
        assert heard(process) == "stopped"
        process.kill()
        process.wait()
    if stop_at < 3:  # the old database still has its name, whole: it starts as if nothing had happened
        assert left(data_dir) == digests
        with started(data_dir):
            pass
        assert everything(database_file(data_dir)) == old
    else:
        stopped = everything_in(data_dir)
        with pytest.raises(DatabaseError, match=REFUSES_TO_START), started(data_dir):
            pass
        assert everything_in(data_dir) == stopped
    done = restored(data_dir, backup)
    assert everything(database_file(data_dir)) == everything(backup)
    with started(data_dir):
        pass
    assert everything(database_file(data_dir)) == everything(backup)
    [folder] = data_dir.glob("replac*")  # one, and the old database is whole in it, wherever the first try stopped
    assert with_its_wal(folder / "library.db", tmp_path / "after") == old
    assert done.replaced == (folder if stop_at < 5 else None)
    assert not (data_dir / "library.restoring").exists()


def test_the_other_process_makes_six_changes(tmp_path: Path) -> None:
    """So the six points above are all there are."""
    backup = daily_backup(tmp_path)
    changed_later_and_crashed(tmp_path)
    with child("restore", tmp_path, str(backup), "-1") as process:
        assert heard(process) == "restored after 6"


def test_a_file_put_there_after_a_stopped_restore_is_kept_as_well(tmp_path: Path) -> None:
    backup = daily_backup(tmp_path)
    first = sha256(database_file(tmp_path))
    with child("restore", tmp_path, str(backup), "3") as process:
        assert heard(process) == "stopped"
        process.kill()
        process.wait()
    v2_file(database_file(tmp_path), records=2)  # someone helps themselves with another file
    second = sha256(database_file(tmp_path))
    done = restored(tmp_path, backup)
    assert done.replaced == tmp_path / REPLACED
    assert sha256(tmp_path / REPLACED / "library.db") == second
    assert sha256(tmp_path / f"{REPLACED}-stopped" / "library.db") == first
    assert everything(database_file(tmp_path)) == everything(backup)


def test_no_restore_while_the_program_runs(tmp_path: Path) -> None:
    backup = daily_backup(tmp_path)
    with child("start", tmp_path) as process:
        assert heard(process) == "runs with 10"
        before = everything_in(tmp_path)
        with pytest.raises(DatabaseError) as refused:
            restored(tmp_path, backup, wait_ms=SHORT.busy_timeout_ms)
        assert refused.value.code == "INSTANCE_LOCKED"
        assert everything_in(tmp_path) == before
    let_go = InstanceLock(tmp_path, PATIENT.busy_timeout_ms)
    let_go.release()
    with pytest.raises(ValueError, match="the instance lock is not held"):
        restore(let_go, [backup], PATIENT.busy_timeout_ms, NOW)


def _a_letter(backup: Path) -> None:
    changed = backup.read_bytes().replace("عنوان".encode(), "عنوار".encode(), 1)
    backup.write_bytes(changed)
    with closing(sqlite3.connect(database=f"{backup.as_uri()}?mode=ro&immutable=1", uri=True)) as file:
        # SQLite's own checks find nothing wrong with it: only the digits in the name do.
        assert file.execute("PRAGMA integrity_check").fetchall() == [("ok",)]


def _cut(backup: Path) -> None:
    backup.write_bytes(backup.read_bytes()[:-1])


def _empty(backup: Path) -> None:
    backup.write_bytes(b"")


HARMS: tuple[Callable[[Path], None], ...] = (_a_letter, _cut, _empty)


@pytest.mark.parametrize("harm", HARMS)
def test_a_damaged_backup_is_refused_and_nothing_changes(tmp_path: Path, harm: Callable[[Path], None]) -> None:
    backup = daily_backup(tmp_path)
    changed_later_and_crashed(tmp_path)
    harm(backup)
    before = everything_in(tmp_path)
    with pytest.raises(DatabaseError) as refused:
        restored(tmp_path, backup)
    assert str(refused.value) == "DATABASE_UNUSABLE: the backup is damaged or was renamed; nothing was changed"
    assert everything_in(tmp_path) == before
    [upgrade] = backups_in(tmp_path / "backups", "before-upgrade")
    assert restored(tmp_path, upgrade).records == 9  # an older one still helps


@pytest.mark.parametrize("harm", HARMS)
def test_a_damaged_backup_with_a_good_second_copy_comes_from_there(
    tmp_path: Path, harm: Callable[[Path], None]
) -> None:
    data_dir, second = tmp_path / "data-dir", tmp_path / "second"
    data_dir.mkdir()
    second.mkdir()
    v2_file(database_file(data_dir))
    with started(data_dir, backup_dir=second) as database:
        database.back_up_daily(DAY)
    [first] = backups_in(data_dir / "backups", "daily")
    good = everything(first)
    harm(first)
    done = restored(data_dir, first, second / first.name)
    assert done.backup == second / first.name
    assert everything(database_file(data_dir)) == good


def test_a_backup_that_is_missing_renamed_or_from_a_newer_program_changes_nothing(tmp_path: Path) -> None:
    backup = daily_backup(tmp_path)
    renamed = backup.with_name("library-of-monday.db")
    renamed.write_bytes(backup.read_bytes())
    with closing(sqlite3.connect(database=backup, autocommit=True)) as file:
        file.execute("PRAGMA user_version = 99")
    newer = backup.rename(backup.with_name(f"{backup.name[:-19]}{sha256(backup)[:16]}.db"))
    before = everything_in(tmp_path)
    for place, says in (
        (backup, "DATABASE_UNUSABLE: the backup is not there; nothing was changed"),
        (renamed, "DATABASE_UNUSABLE: the backup is damaged or was renamed; nothing was changed"),
        (newer, "DATABASE_UNUSABLE: the backup cannot be used (the file has version 99, from a newer"),
    ):
        with pytest.raises(DatabaseError) as refused:
            restored(tmp_path, place)
        assert str(refused.value).startswith(says)
        assert str(refused.value).endswith("nothing was changed")
        assert everything_in(tmp_path) == before


@pytest.mark.parametrize("how", ["disk full", "harmed on the way"])
def test_a_copy_that_fails_changes_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, how: str) -> None:
    backup = daily_backup(tmp_path)
    changed_later_and_crashed(tmp_path)
    before = everything_in(tmp_path)

    def copy(source: Path, target: Path) -> None:
        target.write_bytes(source.read_bytes()[:-1])
        if how == "disk full":
            raise OSError(28, "synthetic")

    monkeypatch.setattr("libtool.db.backup.shutil.copyfile", copy)
    with pytest.raises(DatabaseError) as refused:
        restored(tmp_path, backup)
    why = "OSError ENOSPC" if how == "disk full" else "OSError"
    assert str(refused.value) == f"DB_ERROR: the backup cannot be used ({why}); nothing was changed"
    assert everything_in(tmp_path) == before


def test_a_data_folder_with_no_database_gets_one_from_the_second_folder(tmp_path: Path) -> None:
    """A new disk or a new machine: only BACKUP_DIR is left."""
    old, second, new = tmp_path / "old", tmp_path / "second", tmp_path / "new"
    for folder in (old, second, new):
        folder.mkdir()
    v2_file(database_file(old))
    with started(old, backup_dir=second) as database:
        database.back_up_daily(DAY)
    with (
        pytest.raises(DatabaseError, match="is missing, but BACKUP_DIR holds"),
        started(new, backup_dir=second),
    ):
        pass
    assert names(new) == {LOCK_FILE}
    [backup] = backups_in(second, "daily")
    assert restored(new, backup) == Restored(backup, 9, None)
    with started(new, backup_dir=second):
        pass
    assert everything(database_file(new)) == everything(database_file(old))


@pytest.mark.parametrize(
    "trace", ["backups", "library.db-wal", "library.db-journal", "library.restoring", "replacing", REPLACED]
)
def test_a_data_folder_that_had_a_database_is_not_begun_anew(tmp_path: Path, trace: str) -> None:
    if trace == "backups":
        daily_backup(tmp_path)
        for path in tmp_path.glob("library.*"):  # the file, and what SQLite may leave empty beside it
            path.unlink()
        assert names(tmp_path) == {"backups", LOCK_FILE}
    elif trace.startswith("library."):
        (tmp_path / trace).write_bytes(b"synthetic")
    else:
        (tmp_path / trace).mkdir()
    before = everything_in(tmp_path)
    with pytest.raises(DatabaseError) as refused, started(tmp_path):
        pass
    assert refused.value.code == "DATABASE_UNUSABLE"
    assert REFUSES_TO_START in str(refused.value)
    assert "python -m scripts.restore" in str(refused.value)
    assert (everything_in(tmp_path), database_file(tmp_path).exists()) == (before, False)


@pytest.mark.parametrize("others", [(), ("backups",), ("notes.txt", "photos")])
def test_a_data_folder_that_never_had_one_begins_anew(tmp_path: Path, others: tuple[str, ...]) -> None:
    for name in others:
        (tmp_path / name).mkdir()
    with started(tmp_path, backup_dir=tmp_path / "not-there"):
        pass
    assert database_file(tmp_path).exists()
