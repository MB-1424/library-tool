"""
evals/ds_v2/sample.py — `sample` (CLAUDE_V3 §9 S-12 round 2: AC-7; the ds@v2 method's point 3 of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r41]; Q5 (a) of [DOC r42]): 3 of the 18 abstract pages, which the owner reads in full
against their photos whatever the sources say, to catch errors both drafts share.

No one picks the seed: it is the SHA-256 of the two sessions' draft sets (evals.ds_v2.set_sha256), taken once both pass
`check`, and recorded. The draw ranks every page by the SHA-256 of the seed and its id and takes the 3 lowest, so the
same drafts always give the same 3 distinct pages, with no dependence on a random generator's version. sample.json
holds page ids only, no value; once written it is never redrawn, and drafts that changed since are refused.

What a clean sample supports is bounded here at 95% (`bad_pages_at_most`, `rate_at_most`): of the 18 pages, and of
their characters if errors fell independently, which they do not, so the true uncertainty is wider.
"""

import hashlib
import json
import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from evals.ds_v2 import SESSIONS, drafts_sha256, index_path

SAMPLE_NAME = "sample.json"
KIND = "ds@v2 sample"
SIZE = 3
CHANCE = 0.05  # a clean sample this unlikely or less rules a number of bad pages out: the 95% bound
RULE = (
    "the 3 pages with the lowest SHA-256 of '<seed>\\n<page id>'; the seed the SHA-256 of 'fable <sha>\\nopus <sha>\\n'"
)


class SampleError(Exception):
    """A sample drawn for other drafts, or fewer pages than the sample's size."""


@dataclass(frozen=True)
class Sample:
    seed: str
    drafts: dict[str, str]
    pages: tuple[str, ...]


def seed_of(drafts: dict[str, str]) -> str:
    """The seed from the two draft sets' SHA-256, in the sessions' order."""
    return hashlib.sha256("".join(f"{s} {drafts[s]}\n" for s in SESSIONS).encode("utf-8")).hexdigest()


def draw(seed: str, pages: Sequence[str], size: int = SIZE) -> tuple[str, ...]:
    """`size` distinct pages: those whose SHA-256 of the seed and the page id is lowest, lowest first."""
    if len(set(pages)) < size:
        raise SampleError(f"{len(set(pages))} pages, fewer than the sample's {size}")
    rank = {page: hashlib.sha256(f"{seed}\n{page}".encode()).hexdigest() for page in set(pages)}
    return tuple(sorted(rank, key=lambda page: rank[page])[:size])


def bad_pages_at_most(pages: int, read: int) -> int:
    """The most of `pages` that can hold an error both drafts share while `read` of them, drawn at random, are clean."""
    ways = math.comb(pages, read)
    return max(bad for bad in range(pages - read + 1) if math.comb(pages - bad, read) / ways > CHANCE)


def rate_at_most(clean: int) -> float:
    """The highest error rate per character (or word) that still leaves `clean` of them without one; 1 when none is."""
    return float(1 - CHANCE ** (1 / clean)) if clean else 1.0


def page_ids(local: Path) -> list[str]:
    """Every abstract page of index.json as "itemNN/<photo>", in item and photo-name order."""
    index = json.loads(index_path(local).read_text(encoding="utf-8"))
    return [
        f"{item}/{photo['name']}"
        for item in sorted(index["items"])
        for photo in index["items"][item]["photos"]
        if photo["role"] == "abstract_page"
    ]


def take_sample(local: Path) -> Sample:
    """The sample for the drafts on disk: drawn and written once, read back after; refused for drafts that changed."""
    drafts = {session: drafts_sha256(local, session) for session in SESSIONS}
    path = local / SAMPLE_NAME
    if path.exists():
        found = load_sample(local)
        if found.drafts != drafts:
            raise SampleError(f"{SAMPLE_NAME} was drawn for other drafts: it is never redrawn (Q5 (a))")
        return found
    seed = seed_of(drafts)
    drawn = Sample(seed, drafts, draw(seed, page_ids(local)))
    record = {"kind": KIND, "rule": RULE, "seed": seed, "drafts": drafts, "pages": list(drawn.pages)}
    with path.open("x", encoding="utf-8") as handle:  # a new file only
        handle.write(json.dumps(record, indent=1, sort_keys=True) + "\n")
    return drawn


def load_sample(local: Path) -> Sample:
    raw = json.loads((local / SAMPLE_NAME).read_text(encoding="utf-8"))
    if not isinstance(raw, dict) or raw.get("kind") != KIND:
        raise SampleError(f"{SAMPLE_NAME} is not a sample")
    return Sample(raw["seed"], dict(raw["drafts"]), tuple(raw["pages"]))
