"""An item and its photos (S-20; CLAUDE_V3.md 2, 4.4, 4.8): one thesis or book, with a place for each photo of §2.

A photo is made ready for Claude, its two files are stored, and last its row, which alone makes it the item's: so a stop
at any point leaves a whole photo or none (R-15). Of the original only facts are kept, its SHA-256 among them (D-21).
Whose item it is stands in its row, and nothing here asks for it yet (I-95). The time comes from the caller."""

import asyncio
import hashlib
import logging
from contextlib import suppress
from dataclasses import dataclass, fields
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path

from libtool.db.connection import Connection
from libtool.db.database import Database
from libtool.db.errors import DatabaseError, error_name
from libtool.images.normalize import ImageRole, NormalizedImage, Normalizer
from libtool.items.store import PhotoFiles
from libtool.settings import Settings

logger = logging.getLogger(__name__)


class ItemErrorCode(StrEnum):
    NOT_FOUND = "NOT_FOUND"
    CLOSED = "ITEM_CLOSED"
    NOT_STORED = "IMAGE_NOT_STORED"


class ItemError(Exception):
    """A stable code (CLAUDE_V3.md 4.12) and a safe English detail, never a path (R-16)."""

    def __init__(self, code: ItemErrorCode, detail: str) -> None:
        self.code = code
        self.detail = detail
        super().__init__(f"{code}: {detail}")


@dataclass(frozen=True)
class Place:
    """Where a photo belongs in its item, by its role and never by its order (§2): one title page, one cover and the
    abstract pages 1 and 2. A ValueError for any other."""

    role: ImageRole
    page: int | None = None

    def __post_init__(self) -> None:
        if self.page not in ((1, 2) if self.role is ImageRole.ABSTRACT_PAGE else (None,)):
            raise ValueError("an item has no such place")


@dataclass(frozen=True)
class Photo:
    """A photo that an item has: these columns of its row (db/sql/0004_items.sql), in this order."""

    id: int
    role: str
    page: int | None
    file_name: str
    sha256: str  # of the JPEG that Claude reads, as are the next two
    width: int
    height: int
    crop_box: str | None  # left, top, right, bottom in the upright original; None: it stayed whole
    source_sha256: str
    source_format: str
    source_bytes: int
    source_width: int
    source_height: int
    stored_at: str


_COLUMNS = ", ".join(field.name for field in fields(Photo))


class Items:
    """One for each event loop, since one photo is made ready at a time (`Normalizer`)."""

    def __init__(self, database: Database, settings: Settings, data_dir: Path) -> None:
        self._database = database
        self._normalizer = Normalizer(settings.images)
        self._files = PhotoFiles(data_dir, settings.database.busy_timeout_ms)

    def begin(self, account_id: int, now: datetime) -> int:
        """A new draft; its number."""
        with self._database.writing() as connection:
            insert = "INSERT INTO items (user_id, state, created_at, changed_at) VALUES (?, 'draft', ?, ?) RETURNING id"
            [(item_id,)] = connection.execute(insert, (account_id, _text(now), _text(now))).fetchall()
        return int(item_id)

    def photos(self, item_id: int) -> list[Photo]:
        """The ones it has now, the oldest first."""
        query = f"SELECT {_COLUMNS} FROM item_images WHERE item_id = ? AND removed_at IS NULL ORDER BY id"  # noqa: S608 - fixed names
        with self._database.reading() as connection:
            return [Photo(*row) for row in connection.execute(query, (item_id,))]

    async def add_photo(self, item_id: int, place: Place, data: bytes, now: datetime) -> Photo:
        """Put a photo in its place. The one that was there goes only once the new one is stored. An ImageError, an
        ItemError or a DatabaseError says that nothing has changed."""
        await asyncio.to_thread(self._look, item_id)  # first, so that a closed item costs no work
        ready = await self._normalizer.normalize(data, place.role)
        return await asyncio.to_thread(self._store, item_id, place, ready, now)

    def _look(self, item_id: int) -> None:
        with self._database.reading() as connection:
            _require_draft(connection, item_id)

    def _store(self, item_id: int, place: Place, ready: NormalizedImage, now: datetime) -> Photo:
        try:
            name = self._files.write(ready)
        except OSError as error:
            detail = f"the photo's files cannot be written ({error_name(error)})"
            raise ItemError(ItemErrorCode.NOT_STORED, detail) from error
        try:
            photo, replaced = self._name_it(item_id, place, ready, name, now)
        except BaseException:
            with suppress(OSError):  # they have no row
                self._files.delete(name)
            raise
        for old in replaced:
            self._purge(*old, now)
        return photo

    def _name_it(
        self, item_id: int, place: Place, ready: NormalizedImage, name: str, now: datetime
    ) -> tuple[Photo, list[tuple[int, str]]]:
        """The new photo's row, and the number and the name of the one whose place it takes: together or not at all."""
        at, where = _text(now), (item_id, place.role.value, place.page)
        row = {
            "file_name": name,
            "sha256": hashlib.sha256(ready.image.jpeg).hexdigest(),
            "width": ready.image.width,
            "height": ready.image.height,
            "crop_box": ready.crop.box and ",".join(map(str, ready.crop.box)),
            "source_sha256": ready.source_sha256,
            "source_format": ready.source_format,
            "source_bytes": ready.source_bytes,
            "source_width": ready.source_width,
            "source_height": ready.source_height,
            "stored_at": at,
        }
        with self._database.writing() as connection:
            _require_draft(connection, item_id)  # it may have been closed since `_look`
            replaced = connection.execute(
                "UPDATE item_images SET removed_at = ? WHERE item_id = ? AND role = ? AND page IS ?"
                " AND removed_at IS NULL RETURNING id, file_name",
                (at, *where),
            ).fetchall()
            [stored] = connection.execute(
                f"INSERT INTO item_images (item_id, role, page, {', '.join(row)})"  # noqa: S608 - fixed names
                f" VALUES (?, ?, ?{', ?' * len(row)}) RETURNING {_COLUMNS}",
                (*where, *row.values()),
            ).fetchall()
            connection.execute("UPDATE items SET changed_at = ? WHERE id = ?", (at, item_id))
        return Photo(*stored), replaced

    def _purge(self, photo_id: int, name: str, now: datetime) -> None:
        """Delete the files of a photo that no item has any more. What cannot go now is left, by its mark `removed_at`:
        the new photo is stored all the same."""
        try:
            self._files.delete(name)
            with self._database.writing() as connection:
                connection.execute("UPDATE item_images SET purged_at = ? WHERE id = ?", (_text(now), photo_id))
        except (OSError, DatabaseError) as error:
            told = {"photo": photo_id, "error": error_name(error)}
            logger.warning("a removed photo's files are still there", extra=told)


def _require_draft(connection: Connection, item_id: int) -> None:
    row = connection.execute("SELECT state FROM items WHERE id = ?", (item_id,)).fetchone()
    if row is None:
        raise ItemError(ItemErrorCode.NOT_FOUND, "there is no such item")
    if row != ("draft",):
        raise ItemError(ItemErrorCode.CLOSED, f"the item is {row[0]}; only a draft takes photos")


def _text(at: datetime) -> str:
    return at.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
