"""scripts/migration_check.py on a synthetic V2 file (S-18 AC-6): it finds every difference and prints no value. The
real file is checked by hand on the owner's Mac, never here."""

import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from database_world import ACCOUNT, JSON_TEXTS, names, sha256, v2_file

from libtool.db.database import Database, open_database
from libtool.db.instance import InstanceLock
from libtool.server_settings import DatabaseSettings
from scripts import migration_check


def test_it_reports_a_lossless_upgrade_in_counts_and_leaves_the_original_alone(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = tmp_path / "library.db"
    v2_file(file)
    before = sha256(file)
    assert migration_check.main([str(file)]) == 0
    out = capsys.readouterr().out
    assert "records: 9 before, 9 after; V2's columns equal: 7 of 7;" in out
    assert "users: 1 before, 1 after; V2's columns equal: 5 of 5;" in out
    assert "records.extracted_json: 9 equal byte for byte" in out
    assert "records.final_json: 9 equal byte for byte" in out
    assert "now version 2; accounts with role admin: 1; records with an owner: 9; sound: yes" in out
    assert out.endswith("RESULT: everything equal\n")
    assert f"SHA-256 {before}; its bytes, size, time and folder unchanged: yes" in out
    assert (sha256(file), names(tmp_path)) == (before, {"library.db"})
    for value in (*ACCOUNT, "2026-08", *(text[12:24] for text in JSON_TEXTS)):
        assert value not in out


CHANGES = {
    "a space in one JSON text": "UPDATE records SET final_json = final_json || ' ' WHERE id = 3",
    "a type alone": "UPDATE records SET status = CAST(status AS BLOB) WHERE id = 3",
    "a record lost": "DELETE FROM records WHERE id = 3",
    "the account": "UPDATE users SET created_at = created_at || 'Z'",
}


@pytest.mark.parametrize("change", CHANGES)
def test_it_finds_a_change_and_names_the_column_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], change: str
) -> None:
    def and_changes(lock: InstanceLock, settings: DatabaseSettings) -> Database:
        opened = open_database(lock, settings)
        with closing(sqlite3.connect(database=lock.data_dir / "library.db", autocommit=True)) as file:
            file.execute(CHANGES[change])
        return opened

    monkeypatch.setattr(migration_check, "open_database", and_changes)
    file = tmp_path / "library.db"
    v2_file(file)
    assert migration_check.main([str(file)]) == 1
    out = capsys.readouterr().out
    assert "; different: " in out
    assert out.endswith("RESULT: NOT EQUAL\n")


def test_a_file_that_is_not_v2s_ends_with_1_and_no_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    file = tmp_path / "library.db"
    file.write_bytes(b"synthetic text\n" * 400)
    assert migration_check.main([str(file)]) == 1
    assert "RESULT: NOT EQUAL" in capsys.readouterr().out
    assert migration_check.main([]) == 1
