"""A photo's two files (S-20; CLAUDE_V3.md 4.4; D-21): the JPEG that Claude reads and its thumbnail, in DATA_DIR/images
under one random name. The original never comes here.

A file is whole on the disk before `write` returns; only then does its row name it (items.py). So what a stop leaves
half written has no row, and nobody ever sees it. While another program has a file in use, on Windows, `write` and
`read` wait as a write to the database would; `delete` does not, since what it leaves can go later. All of it blocks
(R-32)."""

import os
import re
import secrets
from contextlib import suppress
from datetime import datetime
from functools import partial
from pathlib import Path

from libtool.db.waiting import until_free
from libtool.images.normalize import NormalizedImage

IMAGES_FOLDER = "images"
_OWN_FILE = re.compile(r"([0-9a-f]{32})(?:-small)?\.jpg")


class PhotoFiles:
    def __init__(self, data_dir: Path, timeout_ms: int) -> None:
        self._folder = data_dir / IMAGES_FOLDER
        self._timeout_ms = timeout_ms

    def paths(self, name: str) -> tuple[Path, Path]:
        """The photo and its thumbnail."""
        return self._folder / f"{name}.jpg", self._folder / f"{name}-small.jpg"

    def write(self, photo: NormalizedImage) -> str:
        """Both files, and the name they share; or an OSError and neither."""
        name = secrets.token_hex(16)
        until_free(partial(self._folder.mkdir, exist_ok=True), self._timeout_ms)
        try:
            for path, jpeg in zip(self.paths(name), (photo.image.jpeg, photo.thumbnail.jpeg), strict=True):
                until_free(partial(_write, path, jpeg), self._timeout_ms)
        except BaseException:
            with suppress(OSError):
                self.delete(name)
            raise
        return name

    def read(self, name: str, *, small: bool) -> bytes:
        """The photo or its thumbnail, whole and in memory: a file that is open while it is sent could not be deleted on
        Windows. A FileNotFoundError when it is gone."""
        return until_free(self.paths(name)[small].read_bytes, self._timeout_ms)

    def delete(self, name: str) -> None:
        """Both, as far as they are still there; an OSError when one cannot go now."""
        for path in self.paths(name):
            path.unlink(missing_ok=True)

    def last_written_by(self, limit: datetime) -> set[str]:
        """The names here whose files were all written by then. Only names of `write`'s own making count: a file of any
        other name is someone else's."""
        if not self._folder.exists():
            return set()
        newest: dict[str, float] = {}
        for path in self._folder.iterdir():
            if (own := _OWN_FILE.fullmatch(path.name)) and path.is_file():
                with suppress(FileNotFoundError):  # its photo has just been replaced
                    newest[own[1]] = max(newest.get(own[1], 0.0), path.stat().st_mtime)
        return {name for name, at in newest.items() if at <= limit.timestamp()}


def _write(path: Path, jpeg: bytes) -> None:
    with path.open("wb") as file:
        file.write(jpeg)
        file.flush()
        os.fsync(file.fileno())
