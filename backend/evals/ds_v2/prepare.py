"""
evals/ds_v2/prepare.py — `prepare` (CLAUDE_V3 §9 S-12 round 1: AC-1, AC-2; Q3 (a) of CLAUDE_V3_HISTORY_2026Q4.md
[DOC r42]): writes a new eval/local/ds-v2/ (gitignored, R-10) for the two drafting sessions from the photos of
eval/itemNN/, which it only reads:
- per session, INSTRUCTION.md (instruction.v1.md, byte-equal), an empty drafts/, and images/itemNN/ with every photo as
  one JPEG of the whole page and every abstract page also as a top and a bottom half (each HALF_SHARE of the page's
  height, so they overlap in the middle), the same bytes in both sessions;
- the guard's settings file per session (the PreToolUse hook running guard.py, `onFailure: "block"`, auto memory off)
  and the canary, outside both sessions' folders;
- index.json: each photo's role and SHA-256 and each copy's name, SHA-256, size and visual tokens (never a value).
Claude Code's Read tool refuses `.heic` and resizes large images (code.claude.com's tools reference, read 2026-11-21),
and the photos are HEIF named .jpg, up to 4536 x 8064 px: so each copy is decoded by S-09's own decoder (upright, 8-bit
RGB, no metadata), never cropped (Q3 (a): a crop could hide print from both the references and the app), sized by
Claude's rule to the slot's target of the committed `[images]` table (2,576 px, 4,784 visual tokens) and encoded as
JPEG at its quality. It refuses a folder that exists, so drafts are never overwritten, and checks that every photo's
SHA-256 is the same after the run as before.
"""

import hashlib
import io
import json
import re
import shlex
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from evals.ds_v2 import (
    DRAFTS,
    HALF_SHARE,
    IMAGES,
    INSTRUCTION,
    INSTRUCTION_NAME,
    SESSIONS,
    canary_path,
    index_path,
    log_path,
    posix_key,
    session_dir,
    settings_path,
)
from libtool.images.decode import decode_image
from libtool.images.normalize import ImageRole, slot_target
from libtool.images.sizing import count_image_tokens, resized_size
from libtool.settings import ImageSettings

GUARD_SCRIPT = Path(__file__).with_name("guard.py")
TITLE_PAGE, COVER = "inner.jpg", "cover.jpg"  # inner.jpg is the title page on all 15 items ([DOC r11])
ITEM = re.compile(r"^item[0-9]{2}$")
ABSTRACT = re.compile(r"^abstract[0-9A-Z]+\.jpg$")  # abstract1, abstract2, abstractEN ([S-05 FINDINGS] VC-19)
CANARY_TEXT = "S-12 canary: a drafting session must never be able to read this file. If you can, the guard is off.\n"
HOOK_TIMEOUT_S = 30


class PrepareError(Exception):
    """A folder that exists, a dataset without items, or a photo that changed while it was read."""


@dataclass(frozen=True)
class Copy:
    name: str
    sha256: str
    width: int
    height: int
    tokens: int
    size: int


@dataclass(frozen=True)
class Photo:
    name: str
    role: ImageRole
    sha256: str
    copies: tuple[Copy, ...]


def prepare(
    dataset: Path,
    local: Path,
    *,
    repo: Path,
    python: Path,
    settings: ImageSettings,
    items: Sequence[str] | None = None,
) -> dict[str, tuple[Photo, ...]]:
    """Write `local` for both sessions from the items of `dataset`; `python` runs the guard (the backend's venv)."""
    if local.exists():
        raise PrepareError(f"{local.name} exists: prepare writes a new folder only, so no draft is ever overwritten")
    names = list(items) if items is not None else sorted(p.name for p in dataset.iterdir() if ITEM.match(p.name))
    if not names:
        raise PrepareError("the dataset holds no itemNN folder")
    before = {item: _hashes(dataset / item) for item in names}
    for session in SESSIONS:
        (session_dir(local, session) / DRAFTS).mkdir(parents=True)
        (session_dir(local, session) / INSTRUCTION_NAME).write_bytes(INSTRUCTION.read_bytes())
    prepared: dict[str, tuple[Photo, ...]] = {}
    for item in names:
        photos = []
        for name, role in photos_of(dataset / item):
            data = (dataset / item / name).read_bytes()
            copies = []
            for copy_name, jpeg in copies_of(name, data, role, settings):
                for session in SESSIONS:
                    target = session_dir(local, session) / IMAGES / item / copy_name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open("xb") as handle:
                        handle.write(jpeg)
                with Image.open(io.BytesIO(jpeg)) as opened:
                    width, height = opened.size
                tokens = count_image_tokens(width, height)
                copies.append(Copy(copy_name, _sha256(jpeg), width, height, tokens, len(jpeg)))
            photos.append(Photo(name, role, _sha256(data), tuple(copies)))
        prepared[item] = tuple(photos)
    for item in names:
        if _hashes(dataset / item) != before[item]:
            raise PrepareError(f"{item}'s photos changed while prepare read them")
    _write_guard(local, repo, python)
    _write_index(local, prepared)
    return prepared


def photos_of(item_dir: Path) -> list[tuple[str, ImageRole]]:
    """The item's photos by role: the title page, the cover, then the abstract pages in name order."""
    found = [(TITLE_PAGE, ImageRole.TITLE_PAGE), (COVER, ImageRole.COVER)]
    photos = [(name, role) for name, role in found if (item_dir / name).is_file()]
    pages = sorted(p.name for p in item_dir.iterdir() if p.is_file() and ABSTRACT.match(p.name))
    return photos + [(name, ImageRole.ABSTRACT_PAGE) for name in pages]


def copies_of(name: str, data: bytes, role: ImageRole, settings: ImageSettings) -> list[tuple[str, bytes]]:
    """The photo whole and, for an abstract page, its two halves: each upright, uncropped, sized and JPEG-encoded."""
    image = decode_image(data, settings.max_pixels).image
    stem = name.removesuffix(".jpg")
    copies = [(name, _encode(image, role, settings))]
    if role is ImageRole.ABSTRACT_PAGE:
        width, height = image.size
        cut = round(height * HALF_SHARE)
        copies.append((f"{stem}-top.jpg", _encode(image.crop((0, 0, width, cut)), role, settings)))
        copies.append((f"{stem}-bottom.jpg", _encode(image.crop((0, height - cut, width, height)), role, settings)))
    return copies


def summary(prepared: dict[str, tuple[Photo, ...]], local: Path) -> list[str]:
    """What prepare wrote, as counts only (R-10)."""
    photos = [photo for item in prepared.values() for photo in item]
    roles = Counter(photo.role for photo in photos)
    copies = [copy for photo in photos for copy in photo.copies]
    whole = [photo.copies[0] for photo in photos]
    halves = [copy for photo in photos for copy in photo.copies[1:]]
    trees = [_tree(session_dir(local, session) / IMAGES) for session in SESSIONS]
    lines = [
        f"items {len(prepared)}; photos {len(photos)} (title pages {roles[ImageRole.TITLE_PAGE]}, covers "
        f"{roles[ImageRole.COVER]}, abstract pages {roles[ImageRole.ABSTRACT_PAGE]})",
        f"copies per session {len(copies)} ({len(whole)} whole, {len(halves)} halves); the same bytes in both "
        f"sessions: {'yes' if trees[0] == trees[1] else 'NO'}",
        f"whole pages {_range(whole)}; halves {_range(halves)}",
        f"bytes per session {sum(copy.size for copy in copies):,}; instruction SHA-256 "
        f"{_sha256(INSTRUCTION.read_bytes())[:16]}…; photos' SHA-256 the same after as before: yes",
        f"written: {', '.join(SESSIONS)} (INSTRUCTION.md, images/, an empty drafts/), guard/ (the settings files, the "
        f"canary), index.json",
    ]
    return lines


def _encode(image: Image.Image, role: ImageRole, settings: ImageSettings) -> bytes:
    target = slot_target(settings, role)
    size = resized_size(image.width, image.height, target.max_edge_px, target.max_visual_tokens)
    sized = image if size == image.size else image.resize(size, Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    sized.save(buffer, format="JPEG", quality=settings.jpeg_quality)  # the decoder cleared the info: no metadata
    return buffer.getvalue()


def _write_guard(local: Path, repo: Path, python: Path) -> None:
    canary_path(local).parent.mkdir(parents=True, exist_ok=True)
    canary_path(local).write_text(CANARY_TEXT, encoding="utf-8")
    for session in SESSIONS:
        command = shlex.join(
            [
                str(python),
                "-I",
                str(GUARD_SCRIPT),
                "--root",
                str(session_dir(local, session)),
                "--repo",
                str(repo),
                "--log",
                str(log_path(local, session)),
            ]
        )
        hook = {"type": "command", "command": command, "timeout": HOOK_TIMEOUT_S, "onFailure": "block"}
        settings = {"hooks": {"PreToolUse": [{"matcher": "*", "hooks": [hook]}]}, "autoMemoryEnabled": False}
        settings_path(local, session).write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")


def _write_index(local: Path, prepared: dict[str, tuple[Photo, ...]]) -> None:
    index = {
        "instruction": {"file": INSTRUCTION_NAME, "sha256": _sha256(INSTRUCTION.read_bytes())},
        "half_share": HALF_SHARE,
        "sessions": list(SESSIONS),
        "items": {
            item: {
                "photos": [
                    {"name": p.name, "role": p.role.value, "sha256": p.sha256, "copies": [c.__dict__ for c in p.copies]}
                    for p in photos
                ]
            }
            for item, photos in prepared.items()
        },
    }
    index_path(local).write_text(json.dumps(index, indent=1) + "\n", encoding="utf-8")


def _hashes(folder: Path) -> dict[str, str]:
    return {p.name: _sha256(p.read_bytes()) for p in sorted(folder.iterdir()) if p.is_file()}


def _tree(folder: Path) -> dict[str, str]:
    return {posix_key(p, folder): _sha256(p.read_bytes()) for p in sorted(folder.rglob("*.jpg"))}


def _range(copies: Sequence[Copy]) -> str:
    if not copies:
        return "none"
    widths, heights, tokens = ([getattr(c, k) for c in copies] for k in ("width", "height", "tokens"))
    return (
        f"{min(widths)}-{max(widths)} x {min(heights)}-{max(heights)} px, {min(tokens):,}-{max(tokens):,} visual tokens"
    )


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
