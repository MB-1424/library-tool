"""What a job and its parts can be, and how a job ends (S-21; CLAUDE_V3.md 4.4, 4.7, 4.12). Pure."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Literal

Component = Literal["metadata", "abstract"]
Outcome = Literal["ok", "failed", "suspect"]


class JobState(StrEnum):
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    PARTIAL = "partial"
    FAILED = "failed"
    CANCELLED = "cancelled"
    INTERRUPTED = "interrupted"


class JobCode(StrEnum):
    """Why a job stopped before all its parts were final. Those that were not get it too (4.12)."""

    DEADLINE = "JOB_DEADLINE_EXCEEDED"
    CANCELLED = "JOB_CANCELLED"
    INTERRUPTED = "JOB_INTERRUPTED"
    INTERNAL = "INTERNAL"


@dataclass(frozen=True)
class Part:
    """The metadata, or one abstract page by its number, 1 or 2."""

    component: Component
    page: int | None = None


@dataclass(frozen=True)
class PartResult:
    """A part that is final. `code` says why it is not ok, or warns; `result` is what was read, as JSON can hold it."""

    part: Part
    outcome: Outcome
    code: str | None = None
    result: Mapping[str, Any] | None = None


def end_of(outcomes: Mapping[Part, Outcome], stopped: JobCode | None) -> JobState:
    """How a job ends whose parts came out so; `stopped`: why some of them could not be read to their end. A component
    is ok only when each of its parts is: half an abstract is none (§2)."""
    if stopped is JobCode.CANCELLED:
        return JobState.CANCELLED
    good = {
        component: all(outcome == "ok" for part, outcome in outcomes.items() if part.component == component)
        for component in {part.component for part in outcomes}
    }
    if all(good.values()):
        return JobState.SUCCEEDED
    return JobState.PARTIAL if any(good.values()) else JobState.FAILED
