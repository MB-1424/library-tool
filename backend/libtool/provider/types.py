"""The provider's plain data (S-10; CLAUDE_V3.md 4.5, 4.6, 4.12): a call as the caller states it, and an attempt's
outcome as the classifier states it. Nothing here is an SDK type; only the adapter's client module imports `anthropic`
(R-24)."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel

Effort = Literal["low", "medium", "high", "xhigh", "max"]
Thinking = Literal["adaptive", "between_tools"]


@dataclass(frozen=True)
class ImagePart:
    """One image of a call: the text label sent just before it, and S-09's normalized JPEG."""

    label: str
    jpeg: bytes


@dataclass(frozen=True)
class CallRequest:
    """One call as the caller states it (S-11 passes these in); `contract` turns it into the SDK's arguments."""

    model: str
    max_tokens: int
    effort: Effort
    thinking: Thinking
    images: tuple[ImagePart, ...]
    instruction: str
    output_format: type[BaseModel]


class Outcome(StrEnum):
    """An attempt's outcome (CLAUDE_V3.md 4.6)."""

    OK = "ok"
    TRUNCATED = "truncated"
    REFUSED = "refused"
    SCHEMA_INVALID = "schema_invalid"
    EMPTY = "empty"
    PROVIDER_ERROR = "provider_error"
    TIMEOUT = "timeout"
    UNREACHABLE = "unreachable"
    CANCELLED = "cancelled"


class Code(StrEnum):
    """The CLAUDE_V3.md 4.12 codes an attempt can end with; an ok or cancelled attempt has none."""

    PROVIDER_TIMEOUT = "PROVIDER_TIMEOUT"
    PROVIDER_UNREACHABLE = "PROVIDER_UNREACHABLE"
    PROVIDER_OVERLOADED = "PROVIDER_OVERLOADED"
    PROVIDER_SERVER_ERROR = "PROVIDER_SERVER_ERROR"
    PROVIDER_RATE_LIMITED = "PROVIDER_RATE_LIMITED"
    PROVIDER_QUOTA_EXHAUSTED = "PROVIDER_QUOTA_EXHAUSTED"
    PROVIDER_AUTH = "PROVIDER_AUTH"
    PROVIDER_MODEL_UNAVAILABLE = "PROVIDER_MODEL_UNAVAILABLE"
    PROVIDER_REQUEST_REJECTED = "PROVIDER_REQUEST_REJECTED"
    PROVIDER_IMAGE_REJECTED = "PROVIDER_IMAGE_REJECTED"
    OUTPUT_TRUNCATED = "OUTPUT_TRUNCATED"
    OUTPUT_INVALID = "OUTPUT_INVALID"
    OUTPUT_EMPTY = "OUTPUT_EMPTY"
    OUTPUT_REFUSED = "OUTPUT_REFUSED"


@dataclass(frozen=True)
class Usage:
    """A response's usage as the API reports it; thinking is part of `output_tokens`. A cache count the API leaves
    out stays None, never 0, so the live check sees what was sent back (CLAUDE_V3.md 4.5). `thinking_tokens` is
    `output_tokens_details.thinking_tokens`, the part of `output_tokens` spent thinking, None when the API reports none
    (Q2 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r37])."""

    input_tokens: int
    output_tokens: int
    cache_creation_input_tokens: int | None
    cache_read_input_tokens: int | None
    service_tier: str | None
    inference_geo: str | None
    thinking_tokens: int | None = None


@dataclass(frozen=True)
class Envelope:
    """A message response read before its schema (R-24): the counts of its text blocks and of its thinking and
    redacted-thinking blocks, never their text."""

    model: str
    stop_reason: str | None
    refusal_category: str | None
    text_blocks: int
    nonblank_text_blocks: int
    usage: Usage
    thinking_blocks: int = 0


@dataclass(frozen=True)
class Classification:
    """An attempt's outcome and §4.12 code, and whether D-34 allows a second attempt (`transient`)."""

    outcome: Outcome
    code: Code | None
    transient: bool
    kind: str | None = None
    http_status: int | None = None
    error_type: str | None = None
    error_code: str | None = None
    retry_after_s: float | None = None
    refusal_category: str | None = None
    stop_reason: str | None = None
