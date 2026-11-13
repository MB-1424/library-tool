"""The [extraction] table (S-11; CLAUDE_V3.md 4.4): each call's model, effort, thinking mode and output cap, §2's
language share and the flags' starting values (†), every one required and validated at load (R-23). libtool/settings.py
holds the table in Settings, which also checks each model against the price table; a module of its own keeps
settings.py within R-31's 400 lines. The call rules are the request contract's (4.5), imported, never restated."""

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from libtool.provider.contract import BETWEEN_TOOLS_EFFORTS, BETWEEN_TOOLS_MODELS, MAX_TOKENS_CEILING
from libtool.provider.types import Effort, Thinking


class ComponentSettings(BaseModel):
    """One call's model (an exact id with a price row, checked by Settings), effort, thinking mode and output cap,
    thinking included (4.5)."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    model: str
    effort: Effort
    thinking: Thinking
    max_tokens: int = Field(ge=1, le=MAX_TOKENS_CEILING)

    @model_validator(mode="after")
    def _between_tools_as_the_contract_allows(self) -> Self:
        if self.thinking == "between_tools" and (
            not self.model.startswith(BETWEEN_TOOLS_MODELS) or self.effort not in BETWEEN_TOOLS_EFFORTS
        ):
            raise ValueError("between_tools thinking is for a Sonnet model at effort low, medium or high only")
        return self


class FlagSettings(BaseModel):
    """The flags' starting values (†; 4.4), measured from S-04 on: an abstract page's normal length, what counts as a
    loop, the plausible years of each calendar (§2: a 4-digit year outside both ranges is year_implausible), and the
    smaller script's share of a page's letters that marks a page printed in two languages (two_languages_on_page)."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    page_min_chars: int = Field(ge=1)
    page_max_chars: int = Field(ge=1)
    repeat_words: int = Field(ge=2, le=50)
    repeat_times: int = Field(ge=2, le=20)
    hijri_years: list[int] = Field(min_length=2, max_length=2)
    gregorian_years: list[int] = Field(min_length=2, max_length=2)
    # The smaller of two counts is at most half of both, so a share above one half could never be reached.
    two_languages_min_share: float = Field(gt=0, le=0.5)

    @model_validator(mode="after")
    def _bounds_in_order(self) -> Self:
        if self.page_min_chars >= self.page_max_chars:
            raise ValueError("needs page_min_chars < page_max_chars")
        (hijri_low, hijri_high), (gregorian_low, gregorian_high) = self.hijri_years, self.gregorian_years
        # The calendar of a year printed without its marker is told by its range, so the two may not overlap.
        if not 1000 <= hijri_low < hijri_high < gregorian_low < gregorian_high <= 9999:
            raise ValueError("needs 4-digit year ranges, each low < high, the Hijri range wholly below the Gregorian")
        return self


class ExtractionSettings(BaseModel):
    """The [extraction] table: §2's share and the two components, metadata and abstract (D-13), and the flags."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    # A share of one half or less would let both scripts decide; 0.70 is §2's starting value (†).
    language_deciding_share: float = Field(gt=0.5, le=1)
    metadata: ComponentSettings
    abstract: ComponentSettings
    flags: FlagSettings
