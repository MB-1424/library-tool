"""How long photos stay (S-20; D-21; CLAUDE_V3.md 4.4): until so many days after the item was saved or, when it is not,
after its last change. Then their files go, and their rows stay with what the photos were.

Always in this order: the row is marked `removed_at`, the files go, the row is marked `purged_at`. So no item shows a
photo that is on its way out, and what a stop leaves, or a program that has a file in use, the next look ends."""

import logging
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime, timedelta

from libtool.db.database import Database
from libtool.db.errors import DatabaseError, error_name
from libtool.items.store import PhotoFiles

logger = logging.getLogger(__name__)


def text(at: datetime) -> str:
    """A time as the rows hold it: in UTC, and so that a later one sorts later."""
    return at.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def purge(database: Database, files: PhotoFiles, removed: Sequence[tuple[int, str]], now: datetime) -> int:
    """Delete the files of photos whose rows are marked as removed, each by its number and name; how many are gone. What
    cannot go now is left, by its mark, for the next look: whatever removed it holds all the same."""
    gone = _deleted(files, [name for _, name in removed])
    marks = [(text(now), photo_id) for photo_id, name in removed if name in gone]
    if marks:
        try:
            with database.writing() as connection:
                connection.executemany("UPDATE item_images SET purged_at = ? WHERE id = ?", marks)
        except DatabaseError as error:
            logger.warning("deleted photos are not marked yet", extra={"photos": len(marks), "error": error.detail})
    return len(marks)


def _deleted(files: PhotoFiles, names: Iterable[str]) -> set[str]:
    """The names whose files are gone; a log line says how many are not, and why the last of them is not."""
    gone, left, why = set(), 0, ""
    for name in names:
        try:
            files.delete(name)
            gone.add(name)
        except OSError as error:
            left, why = left + 1, error_name(error)
    if left:
        logger.warning("removed photos are left for the next look", extra={"photos": left, "error": why})
    return gone


def delete_due(database: Database, files: PhotoFiles, days: int, now: datetime) -> None:
    """One look: the photos whose days are over, what earlier looks and changes left, and files that no row names, as a
    kill or a restore leaves them. Those stay for as many days too, from when they were written, so that a wrong restore
    can be taken back. It never raises for a disk or a database that fails: the next look comes."""
    limit = now - timedelta(days=days)
    try:
        with database.writing() as connection:
            connection.execute(
                "UPDATE item_images SET removed_at = ? WHERE removed_at IS NULL"
                " AND item_id IN (SELECT id FROM items WHERE ifnull(saved_at, changed_at) <= ?)",
                (text(now), text(limit)),
            )
        old = files.last_written_by(limit)  # before the rows are read, so that no photo stored meanwhile is among them
        with database.reading() as connection:
            query = "SELECT id, file_name, removed_at IS NOT NULL FROM item_images WHERE purged_at IS NULL"
            rows = connection.execute(query).fetchall()
        photos = purge(database, files, [(photo_id, name) for photo_id, name, removed in rows if removed], now)
        without_a_row = _deleted(files, old - {name for _, name, _ in rows})
    except (OSError, DatabaseError) as error:
        logger.warning("the look at the photos was cut short", extra={"error": error_name(error)})
        return
    if photos or without_a_row:
        logger.info("photos were deleted", extra={"photos": photos, "without_a_row": len(without_a_row)})
