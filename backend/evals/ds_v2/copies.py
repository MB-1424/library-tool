"""
evals/ds_v2/copies.py — the photos' JPEG copies that a page shows (S-12's prepare made them: whole and, of an abstract
page, a top and a bottom half): the photos of the dataset are HEIC files, which most browsers do not open. Both drafting
sessions got the same bytes, so the first one's stand for both, each checked against the SHA-256 of index.json.
"""

import json
from pathlib import Path

from evals.dataset import sha256_of
from evals.ds_v2 import IMAGES, SESSIONS, index_path, session_dir


class CopyError(ValueError):
    """A copy that is not the one index.json recorded; names the file."""


def photo_copies(local: Path) -> dict[str, dict[str, Path]]:
    """Every photo's copies by part, whole, top or bottom, the photo as "itemNN/<name>"."""
    images = session_dir(local, SESSIONS[0]) / IMAGES
    found: dict[str, dict[str, Path]] = {}
    for item, entry in json.loads(index_path(local).read_text(encoding="utf-8"))["items"].items():
        for photo in entry["photos"]:
            for copy in photo["copies"]:
                path = images / item / copy["name"]
                if not path.is_file() or sha256_of(path) != copy["sha256"]:
                    raise CopyError(f"{item}/{copy['name']}: the copy is not the one index.json recorded")
                half = next((part for part in ("top", "bottom") if copy["name"].endswith(f"-{part}.jpg")), "whole")
                found.setdefault(f"{item}/{photo['name']}", {})[half] = path
    return found
