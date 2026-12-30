"""The program's end while a photo's thread hangs (S-20 AC-5; I-92): a real process, since only one can fail to end."""

from pathlib import Path

from database_world import LIMIT_S, child, heard


def test_the_program_ends_although_a_photos_thread_hangs(tmp_path: Path) -> None:
    with child("hang", tmp_path) as process:
        assert heard(process) == "ended with IMAGE_DECODE_TIMEOUT"
        assert process.wait(LIMIT_S) == 0
