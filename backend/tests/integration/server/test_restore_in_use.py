"""The restore while another program has a file in use, as only Windows minds (S-18 AC-9; CLAUDE_V3 §4.8): it waits, for
as long as a write would, and when the file stays in use it says what is so and loses nothing."""

import mmap
import sys
from pathlib import Path

import pytest
from database_world import (
    PATIENT,
    REFUSES_TO_START,
    Clock,
    changed_later_and_crashed,
    copy_of_a_crash,
    daily_backup,
    database_file,
    everything,
    everything_in,
    never_opened,
    restored,
    started,
    windows_says_in_use,
    with_its_wal,
)

from libtool.db.backup import backups_in
from libtool.db.errors import DatabaseError

# What the restore renames or deletes, in its order.
CHANGES = ("library.db-shm", "library.db", "library.db-wal", "replacing", "library.restoring")
WAIT_S = PATIENT.busy_timeout_ms / 1000


def _after_a_crash(folder: Path) -> tuple[Path, Path]:
    """A DATA_DIR and the backup in it. A test that sets the clock itself needs files and a lock that no killed program
    may still hold: its waits take no time."""
    original = folder / "original"
    original.mkdir()
    daily_backup(original)
    changed_later_and_crashed(original)
    data_dir = never_opened(original, folder / "data-dir")
    return data_dir, backups_in(data_dir / "backups", "daily")[0]


@pytest.mark.parametrize("winerror", [5, 32, 33, 1224])
@pytest.mark.parametrize("name", CHANGES)
def test_a_restore_waits_while_windows_has_a_file_in_use(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str, winerror: int
) -> None:
    data_dir, backup = _after_a_crash(tmp_path)
    clock = Clock(monkeypatch)
    tries = windows_says_in_use(monkeypatch, name, 3, winerror)
    assert restored(data_dir, backup).records == 9
    assert tries[:4] == ["refused"] * 3 + ["done"]
    assert len(clock.waits) == 3
    assert everything(database_file(data_dir)) == everything(backup)


@pytest.mark.parametrize("name", CHANGES)
def test_a_file_that_stays_in_use_ends_the_restore_and_no_data_is_lost(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    data_dir, backup = _after_a_crash(tmp_path)
    old = with_its_wal(database_file(data_dir), tmp_path / "before")
    before = everything_in(data_dir)
    with monkeypatch.context() as windows:
        clock = Clock(windows)
        windows_says_in_use(windows, name, 10_000)
        with pytest.raises(DatabaseError) as refused:
            restored(data_dir, backup)
        assert WAIT_S <= clock.now < WAIT_S * 1.1
    assert refused.value.code == "DB_BUSY"
    if name in ("library.db-shm", "library.db"):
        assert str(refused.value).endswith("nothing was changed")
        assert everything_in(data_dir) | {"library.db-shm": ""} == before | {"library.db-shm": ""}
        assert with_its_wal(database_file(data_dir), tmp_path / "still") == old
    else:
        assert str(refused.value).endswith("it is not finished: run the same command again")
        with pytest.raises(DatabaseError, match=REFUSES_TO_START), started(data_dir):
            pass
    restored(data_dir, backup)
    assert everything(database_file(data_dir)) == everything(backup)
    [folder] = data_dir.glob("replac*")
    assert with_its_wal(folder / "library.db", tmp_path / "after") == old


def test_any_other_error_is_not_waited_for(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    backup = daily_backup(tmp_path)
    clock = Clock(monkeypatch)
    windows_says_in_use(monkeypatch, "library.db", 1, winerror=19)  # the disk is write-protected
    with pytest.raises(DatabaseError) as refused:
        restored(tmp_path, backup)
    assert str(refused.value) == "DB_ERROR: the files cannot be moved (PermissionError); nothing was changed"
    assert clock.waits == []


@pytest.mark.parametrize("name", ["library.db-shm", "library.db", "library.db-wal"])
def test_a_restore_waits_for_a_program_that_really_has_the_file_open(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    """The real thing, for CI's Windows job: there an open file is refused until the first wait lets it go; macOS and
    Linux refuse nothing."""
    data_dir = copy_of_a_crash(tmp_path)
    source = tmp_path / "source"
    source.mkdir()
    backup = daily_backup(source)
    waits = []
    with (data_dir / name).open("rb") as held:

        def let_go(seconds: float) -> None:
            waits.append(seconds)
            held.close()

        monkeypatch.setattr("libtool.db.waiting.sleep", let_go)
        assert restored(data_dir, backup).records == 9
    assert bool(waits) == (sys.platform == "win32")
    assert everything(database_file(data_dir)) == everything(backup)


def test_a_restore_ends_well_beside_a_mapped_shm_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """As a killed program that is still ending has it on Windows: in its memory, though no handle is open any more."""
    data_dir = copy_of_a_crash(tmp_path)
    source = tmp_path / "source"
    source.mkdir()
    backup = daily_backup(source)
    with (data_dir / "library.db-shm").open("r+b") as file:
        mapped = mmap.mmap(file.fileno(), 0)
    monkeypatch.setattr("libtool.db.waiting.sleep", lambda seconds: mapped.close())
    assert restored(data_dir, backup).records == 9
    mapped.close()
    with started(data_dir):
        pass
    assert everything(database_file(data_dir)) == everything(backup)
