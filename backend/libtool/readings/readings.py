"""One click reads an item (S-22; CLAUDE_V3.md 4.4, 4.7): its photos, each in its place, go to Claude, and each part is
in its job as soon as it is read. A start that is refused has begun nothing and called nobody."""

import asyncio
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any

from libtool.db.connection import Connection
from libtool.db.database import Database
from libtool.extraction.flags import Flag
from libtool.extraction.service import CallRecord, ItemImages, MetadataOutcome, PageOutcome
from libtool.images.normalize import EncodedImage, ImageRole
from libtool.images.sizing import count_image_tokens
from libtool.items.items import Items, Photo, Place
from libtool.jobs.jobs import Jobs
from libtool.jobs.rows import Begun, Start
from libtool.jobs.states import Part, PartResult
from libtool.readings.attempts import AttemptLog, row_of
from libtool.readings.claude import Claude
from libtool.settings import Settings

METADATA = Part("metadata")
_TITLE_PAGE, _COVER = Place(ImageRole.TITLE_PAGE), Place(ImageRole.COVER)


class ReadingErrorCode(StrEnum):
    INCOMPLETE = "ITEM_INCOMPLETE"
    NO_KEY = "PROVIDER_AUTH"


class ReadingError(Exception):
    """A stable code (CLAUDE_V3.md 4.12) and a safe English detail."""

    def __init__(self, code: ReadingErrorCode, detail: str) -> None:
        self.code, self.detail = code, detail
        super().__init__(f"{code}: {detail}")


@dataclass(frozen=True)
class StoredPhoto:
    """A photo that the item keeps, as the extraction takes it."""

    role: ImageRole
    image: EncodedImage
    visual_tokens: int
    source_sha256: str


class Readings:
    """One for each event loop."""

    def __init__(
        self,
        database: Database,
        settings: Settings,
        items: Items,
        jobs: Jobs,
        claude: Claude,
        clock: Callable[[], datetime],
    ) -> None:
        self._items, self._jobs, self._claude, self._clock = items, jobs, claude, clock
        self._attempts = AttemptLog(database, settings.jobs.store_again_s)

    async def start(self, item_id: int, account_id: int, key: str) -> Begun:
        """The reading that this click begins, or has begun before. An ItemError, a JobError, a ReadingError or a
        DatabaseError says that it has begun none."""
        known = await asyncio.to_thread(self._jobs.begun_by, account_id, key, item_id)
        if known is not None:  # first: whatever has become of the item since, this click is not read twice
            return Begun(known, new=False)
        photos = await asyncio.to_thread(self._items.photos_to_read, item_id)
        if not photos.keys() & {_TITLE_PAGE, _COVER}:
            raise ReadingError(ReadingErrorCode.INCOMPLETE, "the item needs a photo of its title page or of its cover")
        if not self._claude.has_key:
            raise ReadingError(ReadingErrorCode.NO_KEY, "PROVIDER_API_KEY is not set, and reading photos needs it")
        images = _by_place(await asyncio.to_thread(self._pictures, item_id, photos))

        async def work(job_id: int, final: Callable[[PartResult], None]) -> None:
            def told(attempt: CallRecord) -> None:
                part = _part(attempt.images[0].index)
                self._attempts.add(row_of(attempt, job_id, account_id, part, self._clock()))

            await self._claude.service().extract(
                images, on_part=lambda outcome: final(_result(outcome)), on_attempt=told
            )

        def also(connection: Connection) -> None:
            self._items.begins_reading(connection, item_id, self._clock())

        return await self._jobs.start(Start(item_id, account_id, key, _parts(photos)), work, also)

    async def close(self) -> None:
        """After the jobs: what their last attempts cost is told only when they stop."""
        await self._attempts.close()
        await self._claude.close()

    def _pictures(self, item_id: int, photos: Mapping[Place, Photo]) -> dict[Place, StoredPhoto]:
        """All of them in memory before the reading begins: a photo that is replaced meanwhile loses its file."""
        return {
            place: StoredPhoto(
                place.role,
                EncodedImage(self._items.picture(item_id, photo.id, small=False), photo.width, photo.height),
                count_image_tokens(photo.width, photo.height),
                photo.source_sha256,
            )
            for place, photo in photos.items()
        }


# The extraction counts the abstract's pages from 0, the items and the jobs from 1.
def _part(index: int | None) -> Part:
    return METADATA if index is None else Part("abstract", index + 1)


def _by_place(photos: Mapping[Place, StoredPhoto]) -> ItemImages:
    pages = {place.page - 1: photo for place, photo in photos.items() if place.page is not None}
    return ItemImages(photos.get(_TITLE_PAGE), photos.get(_COVER), pages)


def _parts(photos: Mapping[Place, Photo]) -> dict[Part, list[int]]:
    """What is read, the metadata first, and from which photos."""
    pages = sorted((place.page, photo.id) for place, photo in photos.items() if place.page is not None)
    both = [photos[place].id for place in (_TITLE_PAGE, _COVER) if place in photos]
    return {METADATA: both} | {Part("abstract", page): [photo] for page, photo in pages}


def _result(outcome: MetadataOutcome | PageOutcome) -> PartResult:
    """What was read, and its flags: of the metadata the record's fields and, as `printed`, the parts they come from."""
    read: dict[str, Any] | None = None
    if isinstance(outcome, MetadataOutcome):
        part = METADATA
        if outcome.result is not None:
            read = asdict(outcome.result) | {"flags": _flags(outcome.result.flags), "printed": outcome.parts}
    else:
        part = _part(outcome.index)
        if outcome.page is not None:
            read = {**outcome.page, "flags": _flags(outcome.flags)}
    return PartResult(part, outcome.outcome, outcome.code, read)


def _flags(flags: tuple[Flag, ...]) -> list[dict[str, str]]:
    return [{"name": flag.name, "field": flag.field} for flag in flags]  # the page is the part's
