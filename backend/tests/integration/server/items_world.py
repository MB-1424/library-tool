"""What the tests of the items and their photos share (S-20): an item on a synthetic DATA_DIR, photos drawn here (R-10),
and what of a photo is there afterwards. Nobody waits for a time in them (the guard, database_world.py)."""

import asyncio
import hashlib
import io
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from app_world import settings_for
from database_world import NOW, PATIENT, started
from login_world import add_account, rows
from PIL import Image, ImageDraw

from libtool.db.database import Database
from libtool.images.normalize import ImageRole
from libtool.items.items import Items, Photo, Place
from libtool.server_settings import DatabaseSettings

TITLE, COVER = Place(ImageRole.TITLE_PAGE), Place(ImageRole.COVER)
PLACES = (TITLE, COVER, Place(ImageRole.ABSTRACT_PAGE, 1), Place(ImageRole.ABSTRACT_PAGE, 2))
RED, GREEN, BLUE = (200, 30, 30), (30, 160, 30), (30, 30, 200)
CAMERA = "Synthetic camera"


def photo(colour: tuple[int, int, int] = RED, fmt: str = "JPEG") -> bytes:
    """600 x 800 upright with its colour on top and white below, but stored lying on its side as a phone does: with the
    turn, a camera's name and a place in its EXIF. PNG and WEBP carry them too."""
    upright = Image.new("RGB", (600, 800), (255, 255, 255))
    ImageDraw.Draw(upright).rectangle((0, 0, 600, 300), fill=colour)
    exif = Image.Exif()
    exif[0x0112], exif[0x010F] = 6, CAMERA
    exif.get_ifd(0x8825)[1] = "N"
    more = {"save_all": True, "append_images": [Image.new("RGB", (800, 600))]} if fmt == "MPO" else {}
    data = io.BytesIO()
    upright.transpose(Image.Transpose.ROTATE_90).save(data, fmt, exif=exif.tobytes(), **more)
    return data.getvalue()


@contextmanager
def items_on(data_dir: Path, settings: DatabaseSettings = PATIENT) -> Iterator[tuple[Database, Items, int]]:
    """The program's items as far as they go without a route, and the number of one draft."""
    with started(data_dir, settings=settings) as database:
        found = rows(database, "SELECT max(id) FROM users") + rows(database, "SELECT max(id) FROM items")
        account, item = (value for (value,) in found)
        items = Items(database, settings_for(data_dir, database=settings), data_dir)
        begun = item or items.begin(int(str(account or add_account(database, stored="synthetic"))), NOW)
        yield database, items, int(str(begun))


def put(items: Items, item: int, place: Place, data: bytes, now: datetime = NOW) -> Photo:
    return asyncio.run(items.add_photo(item, place, data, now))


def files_in(data_dir: Path) -> set[str]:
    folder = data_dir / "images"
    return {path.name for path in folder.iterdir()} if folder.exists() else set()


def files_of(*photos: Photo) -> set[str]:
    return {f"{photo.file_name}{end}" for photo in photos for end in (".jpg", "-small.jpg")}


def colour_of(data_dir: Path, photo: Photo) -> str:
    """Which of the three it shows on top, after a look at both files: whole, upright and as the row says."""
    folder, seen = data_dir / "images", set()
    assert hashlib.sha256((folder / f"{photo.file_name}.jpg").read_bytes()).hexdigest() == photo.sha256
    for end, size in ((".jpg", (photo.width, photo.height)), ("-small.jpg", (360, 480))):
        with Image.open(folder / f"{photo.file_name}{end}") as picture:
            assert picture.size == size
            assert not picture.getexif()
            top, bottom = (picture.convert("RGB").getpixel((size[0] // 2, size[1] * at // 8)) for at in (1, 7))
            assert isinstance(top, tuple) and isinstance(bottom, tuple) and min(bottom) > 245
            seen.add(("red", "green", "blue")[top.index(max(top))])
    [colour] = seen
    return colour
