"""The restore command, `python -m scripts.restore` (S-18 AC-9; CLAUDE_V3 §4.8), on synthetic data: what a person sees,
and that it prints no path and no value. `main` is called without an env file, so the owner's own is never read."""

import re
from pathlib import Path
from typing import Any

import pytest
from database_world import (
    DAY,
    MAY_BE,
    Clock,
    add_records,
    child,
    database_file,
    everything,
    everything_in,
    heard,
    started,
    v2_file,
)

from libtool.db import waiting
from libtool.db.backup import backups_in
from scripts.restore import main

TITLE = "a synthetic title"


@pytest.fixture
def folders(tmp_path: Path) -> tuple[Path, Path]:
    """A database with two backups in both folders and one record more than they hold."""
    data_dir, second = tmp_path / "data-dir", tmp_path / "second"
    data_dir.mkdir()
    second.mkdir()
    v2_file(database_file(data_dir))
    with started(data_dir, backup_dir=second) as database:
        database.back_up_daily(DAY)
        add_records(database, TITLE)
    return data_dir, second


def _run(folders: tuple[Path, Path], *arguments: str) -> int:
    return main(arguments, {"DATA_DIR": str(folders[0]), "BACKUP_DIR": str(folders[1])}, None)


def _said(capsys: pytest.CaptureFixture[str], folders: tuple[Path, Path]) -> list[str]:
    said = capsys.readouterr()
    assert said.err == ""
    for private in (str(folders[0].parent), TITLE, "عنوان"):
        assert private not in said.out
    return said.out.splitlines()


def test_without_a_name_it_lists_the_backups_and_says_which_are_damaged(
    folders: tuple[Path, Path], capsys: pytest.CaptureFixture[str]
) -> None:
    [daily] = backups_in(folders[0] / "backups", "daily")
    [upgrade] = backups_in(folders[1], "before-upgrade")
    daily.write_bytes(b"synthetic")
    (folders[0] / "backups" / upgrade.name).unlink()
    before = everything_in(folders[0].parent)
    assert _run(folders) == 0
    first, second, last = _said(capsys, folders)
    local = DAY.astimezone()
    assert first == f"{local:%Y-%m-%d %H:%M}  {daily.name}  DATA_DIR: DAMAGED, BACKUP_DIR: good"
    assert second.endswith(f"  {upgrade.name}  BACKUP_DIR: good")
    assert last == "2 backups, the newest first; to bring one back, give its name to the same command"
    assert everything_in(folders[0].parent) == before


def test_the_list_waits_once_for_all_the_files_that_are_in_use(
    folders: tuple[Path, Path], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    real = Path.open

    def refuses(self: Path, *arguments: Any, **keywords: Any) -> Any:
        if self.name.startswith("library-"):
            raise PermissionError(13, "synthetic")
        return real(self, *arguments, **keywords)

    clock = Clock(monkeypatch)
    monkeypatch.setattr(waiting, "ON_WINDOWS", True)
    monkeypatch.setattr(Path, "open", refuses)
    assert _run(folders) == 0
    unread = f"cannot be read (PermissionError: {MAY_BE})"
    states = [line.split("  ")[-1] for line in _said(capsys, folders)[:-1]]
    assert states == [f"DATA_DIR: {unread}, BACKUP_DIR: {unread}"] * 2
    assert 5 <= clock.now < 5.5  # as long as settings.toml says, for four files


@pytest.mark.parametrize("how", ["name", "path", "name, damaged here"])
def test_it_brings_one_back_by_its_name_or_its_path(
    folders: tuple[Path, Path], capsys: pytest.CaptureFixture[str], how: str
) -> None:
    [daily] = backups_in(folders[0] / "backups", "daily")
    then = everything(daily)
    if how == "name, damaged here":
        daily.write_bytes(b"synthetic")
    assert _run(folders, str(daily) if how == "path" else daily.name) == 0
    first, second, last = _said(capsys, folders)
    assert first == f"restored: {daily.name}, made {DAY.astimezone():%Y-%m-%d %H:%M}, 9 records"
    kept = re.fullmatch(r"the database it replaces is kept in DATA_DIR/(replaced-\d{8}T\d{12}Z)", second)
    assert last == "start the program again as usual; everyone logs in again"
    assert everything(database_file(folders[0])) == then
    assert kept
    assert len(everything(folders[0] / kept[1] / "library.db")["records"]) == 10


def test_what_it_cannot_do_it_says_and_changes_nothing(
    folders: tuple[Path, Path], capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    [daily] = backups_in(folders[0] / "backups", "daily")
    for backup in (daily, folders[1] / daily.name):
        backup.write_bytes(b"synthetic")
    before = everything_in(folders[0])
    assert _run(folders, daily.name) == 1
    why = "the backup is damaged or was renamed; nothing was changed"
    assert _said(capsys, folders) == [f"not restored: DATABASE_UNUSABLE: {why}"]
    assert _run(folders, "library-of-monday.db") == 1
    assert _said(capsys, folders) == ["not restored: DATABASE_UNUSABLE: the backup is not there; nothing was changed"]
    assert everything_in(folders[0]) == before
    with child("start", folders[0]) as process:
        assert heard(process) == "runs with 11"
        Clock(monkeypatch)  # it waits for as long as settings.toml says, on the test's own clock
        assert _run(folders, daily.name) == 1
        [said] = _said(capsys, folders)
        assert said == "not restored: INSTANCE_LOCKED: the program already runs on this DATA_DIR"


def test_settings_that_are_wrong_end_it_by_name(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([], {}, None) == 1
    assert main([], {"DATA_DIR": str(tmp_path / "missing")}, None) == 1
    assert main([], {"DATA_DIR": str(tmp_path), "BACKUP_DIR": str(tmp_path / "inside")}, None) == 1
    said = capsys.readouterr().out
    assert [line.split(": ")[:2] for line in said.splitlines()] == [
        ["CONFIG_INVALID", "DATA_DIR"],
        ["CONFIG_INVALID", "DATA_DIR"],
        ["CONFIG_INVALID", "backup_dir"],
    ]
    assert str(tmp_path) not in said
