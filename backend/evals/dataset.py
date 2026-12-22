"""
evals/dataset.py — the dev set by its version (CLAUDE_V3 §3.1; the S-12 spec's Harness item: AC-11): ds@v1, V2's
references through S-04's reference side (evals/references.py), and ds@v2, read only through eval/manifest.json, which
holds the SHA-256 of every photo and every eval/ds-v2/itemNN/expected.json. ds@v2 is whole or refused: whatever items a
plan names, every file of the manifest is checked first, and one that is missing or differs is named and stops the run
before any call or score.

It reads and never writes; what it raises names files, never a value (R-10).
"""

import hashlib
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evals.references import (
    COVER,
    DS_V1,
    DS_V2,
    METADATA_FIELDS,
    TITLE_PAGE,
    ItemPhotos,
    PageReference,
    Reference,
    item_photos,
    load_reference,
)

MANIFEST_NAME = "manifest.json"
MANIFEST_KIND = "eval dataset manifest"
REFERENCES_DIR = "ds-v2"  # beside ds@v1's eval/itemNN/ (Q6 (a) of [DOC r42])
FIELD_CONTRACT = "field-contract@v1"


class DatasetError(ValueError):
    """The dataset is not the one its manifest describes; each problem names a file or an item."""

    def __init__(self, problems: Sequence[str]) -> None:
        super().__init__("; ".join(problems))
        self.problems = tuple(problems)


@dataclass(frozen=True)
class Dataset:
    """Per item asked for, its reference and the photos a librarian would upload; `photo_sha256` is every photo's, by
    "itemNN/<name>" (on ds@v2 the whole manifest's)."""

    name: str
    references: Mapping[str, Reference]
    photos: Mapping[str, ItemPhotos]
    photo_sha256: Mapping[str, str]


def load_dataset(root: Path, name: str, items: Sequence[str]) -> Dataset:
    """`items` of the dataset under `root` (eval/); raises DatasetError for a dataset that is not whole."""
    if name == DS_V1:
        references = {item: load_reference(root / item) for item in items}
        photos = {item: item_photos(root / item, reference.language) for item, reference in references.items()}
        hashes = {f"{item}/{p.name}": sha256_of(p) for item in items for p in sorted((root / item).glob("*.jpg"))}
        return Dataset(name, references, photos, hashes)
    if name != DS_V2:
        raise DatasetError([f"{name}: no such dataset"])
    manifest = _manifest(root)
    files: dict[str, str] = manifest["photos"] | manifest["references"]
    problems = [problem for path, sha256 in sorted(files.items()) if (problem := _mismatch(root, path, sha256))]
    problems += [f"{item}: not in the manifest" for item in items if reference_path(item) not in files]
    if problems:
        raise DatasetError(problems)
    references = {item: _reference(root, item, files) for item in items}
    uploads = {item: _uploads(root, reference, files) for item, reference in references.items()}
    return Dataset(name, references, uploads, manifest["photos"])


def reference_path(item: str) -> str:
    """An item's ds@v2 reference as the manifest names it, below eval/."""
    return f"{REFERENCES_DIR}/{item}/expected.json"


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _manifest(root: Path) -> dict[str, Any]:
    try:
        manifest = json.loads((root / MANIFEST_NAME).read_text(encoding="utf-8"))
    except OSError, ValueError:
        raise DatasetError([f"{MANIFEST_NAME}: the manifest is missing or unreadable"]) from None
    expected = {"kind": MANIFEST_KIND, "dataset": DS_V2, "field_contract": FIELD_CONTRACT}
    if not isinstance(manifest, dict) or any(manifest.get(key) != value for key, value in expected.items()):
        raise DatasetError([f"{MANIFEST_NAME}: not a manifest of {DS_V2} on {FIELD_CONTRACT}"])
    return manifest


def _mismatch(root: Path, path: str, sha256: str) -> str | None:
    if not (root / path).is_file():
        return f"{path}: missing"
    return None if sha256_of(root / path) == sha256 else f"{path}: not the file the manifest records"


def _reference(root: Path, item: str, files: Mapping[str, str]) -> Reference:
    path = reference_path(item)
    raw = json.loads((root / path).read_text(encoding="utf-8"))
    pages = tuple(
        PageReference(
            photo=page["photo"],
            sha256=files[f"{item}/{page['photo']}"],
            index=page["index"],
            lang=page["lang"],
            header=page["header"],
            text=page["text"],
            keywords=page["keywords"],
        )
        for page in raw["abstract_pages"]
    )
    fields = {name: raw[name] for name in METADATA_FIELDS} | {"supervisors": "\n".join(raw["supervisors"]) or None}
    return Reference(item, files[path], raw["language"], fields, raw["abstract"], {}, DS_V2, raw["keywords"], pages)


def _uploads(root: Path, reference: Reference, files: Mapping[str, str]) -> ItemPhotos:
    """The title page, the cover and the template language's pages in order (Q7 (a) of [DOC r33]); a page no script
    decides goes with them, since a librarian cannot tell it apart either."""

    def present(name: str) -> Path | None:
        return root / reference.item / name if f"{reference.item}/{name}" in files else None

    own = tuple(root / reference.item / p.photo for p in reference.pages if p.lang in (reference.language, None))
    return ItemPhotos(present(TITLE_PAGE), present(COVER), own)
