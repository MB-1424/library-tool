"""
evals/records.py — what the committed run record keeps (CLAUDE_V3 §3.5; the S-04 and S-37 specs' Data item): each
execution (with its run, for S-37's repeats) and each photo as numbers, codes, flag names, prompt and schema names with
their SHA-256, request and workspace ids by prefix and length, and each attempt's thinking counts (Q2 (a) of [DOC r37]),
never an extracted or reference value or a thinking text (R-10); the values go to raw/ alone (evals/run.py). `Guard`
stands in front of all of it, printed or written: nothing that holds the key leaves a run (R-11).
"""

import dataclasses
import hashlib
import os
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import IO

from evals.blind import sealed
from evals.runner import Execution, PreparedItem
from libtool.extraction.flags import Flag
from libtool.extraction.service import CallRecord
from libtool.provider.adapter import Attempt
from scripts.live_check import holds_no_key, masked


class KeyInOutput(Exception):
    """A line or file about to leave the run holds the key or something shaped like one."""


class Guard:
    """The key search in front of every printed line and written file (R-11); a blind run's files it also seals, every
    one of them (evals/blind.py)."""

    def __init__(self, key: str, emit: Callable[[str], None], *, blind: bool = False) -> None:
        self._key, self._emit, self._blind = key, emit, blind

    def check(self, text: str) -> str:
        if not holds_no_key(text, self._key):
            raise KeyInOutput
        return text

    def line(self, text: str) -> None:
        self._emit(self.check(text))

    def write(self, path: Path, text: str) -> None:
        with path.open("x", encoding="utf-8") as file:  # a run's file is never overwritten (§3.5)
            self.append(file, text)

    def append(self, file: IO[str], text: str) -> None:
        """On the disk before the run goes on: what a crash leaves is what `evals/stored.py` goes on from."""
        checked = self.check(text)
        file.write(sealed(checked) if self._blind else checked)
        file.flush()
        os.fsync(file.fileno())


def execution_facts(execution: Execution) -> dict[str, object]:
    """An execution as the committed run record keeps it: numbers, codes, flag names, ids by prefix and length."""
    run, result = execution.item_run, execution.result
    facts: dict[str, object] = {
        "item": run.item,
        "setup": run.setup.name,
        "variant": run.variant,
        "repeat": run.repeat,
        "repeated": execution.repeated,
        "verdict": execution.verdict,
        "seconds": round(execution.seconds, 3),
        "charged_micro_usd": execution.charged_micro_usd,
        "carried_from": execution.carried_from,
    }
    if result.metadata is not None:
        metadata = result.metadata
        flags = metadata.result.flags if metadata.result is not None else ()
        facts["metadata"] = {
            "outcome": metadata.outcome,
            "code": metadata.code,
            "flags": _flags(flags),
            "call": _call_facts(metadata.call),
        }
    if result.abstract is not None:
        pages = [
            {
                "index": page.index,
                "outcome": page.outcome,
                "code": page.code,
                "flags": _flags(page.flags),
                "call": _call_facts(page.call),
            }
            for page in result.abstract.pages
        ]
        facts["abstract"] = {"outcome": result.abstract.outcome, "pages": pages}
    return facts


@dataclass(frozen=True)
class PhotoFact:
    """A photo as sent: its source's format, size and SHA-256, the crop (box, sides cut, share of the photo kept), the
    size and visual tokens sent and the sent bytes' SHA-256, for the run record and the owner's look at the crops."""

    item: str
    role: str
    index: int
    source_format: str
    source_px: tuple[int, int]
    source_sha256: str
    crop_box: tuple[int, int, int, int] | None
    sides_cut: tuple[str, ...]
    kept_share: float
    sent_px: tuple[int, int]
    visual_tokens: int
    sent_sha256: str


def photo_facts(prepared: Mapping[str, PreparedItem]) -> list[PhotoFact]:
    facts = []
    for item, ready in prepared.items():
        for index, image in enumerate(ready.all_images()):
            box = image.crop.box
            area = image.source_width * image.source_height
            kept = 1.0 if box is None else (box[2] - box[0]) * (box[3] - box[1]) / area
            facts.append(
                PhotoFact(
                    item=item,
                    role=image.role.value,
                    index=index,
                    source_format=image.source_format,
                    source_px=(image.source_width, image.source_height),
                    source_sha256=image.source_sha256,
                    crop_box=box,
                    sides_cut=tuple(side.value for side in image.crop.cropped),
                    kept_share=round(kept, 3),
                    sent_px=(image.image.width, image.image.height),
                    visual_tokens=image.visual_tokens,
                    sent_sha256=_sha256(image.image.jpeg),
                )
            )
    return facts


def _flags(flags: Sequence[Flag]) -> list[list[object]]:
    return [[flag.name.value, flag.field, flag.page] for flag in flags]


def _call_facts(call: CallRecord) -> dict[str, object]:
    return {
        "label": call.label,
        "model": call.model,
        "returned_model": call.returned_model,
        "effort": call.effort,
        "thinking": call.thinking,
        "max_tokens": call.max_tokens,
        "prompt": call.prompt,
        "prompt_sha256": call.prompt_sha256,
        "schema": call.schema,
        "schema_sha256": call.schema_sha256,
        "images": [dataclasses.asdict(image) for image in call.images],
        "attempts": [_attempt_facts(attempt) for attempt in call.attempts],
        "cost_micro_usd": call.cost_micro_usd,
    }


def _attempt_facts(attempt: Attempt) -> dict[str, object]:
    kind = attempt.classification
    return {
        "number": attempt.number,
        "outcome": kind.outcome.value,
        "code": kind.code,
        "kind": kind.kind,
        "http_status": kind.http_status,
        "error_type": kind.error_type,
        "error_code": kind.error_code,
        "retry_after_s": kind.retry_after_s,
        "refusal_category": kind.refusal_category,
        "stop_reason": kind.stop_reason,
        "duration_s": round(attempt.duration_s, 3),
        "request_id": masked(attempt.request_id),
        "workspace_id": masked(attempt.workspace_id),
        "returned_model": attempt.returned_model,
        "usage": dataclasses.asdict(attempt.usage) if attempt.usage is not None else None,  # thinking_tokens with it
        "thinking_blocks": attempt.thinking_blocks,
        "cost_micro_usd": attempt.cost_micro_usd,
    }


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
