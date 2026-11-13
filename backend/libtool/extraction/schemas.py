"""
libtool/extraction/schemas.py — the output schemas of S-11's two calls (CLAUDE_V3 §4.4; field-contract@v1, §2): drafts
until S-14 freezes them as v1, run records telling drafts apart by SHA-256. The provider client sends each as
`output_config.format` and checks the output against it (D-32; decision 1 (b) of CLAUDE_V3_HISTORY.md [DOC r24]).

Every property is required, so the output keeps the schema's order; no extra keys; strings or null, and lists of
strings; no numeric or length constraint and no field that asks for reasoning (Anthropic's structured-outputs page,
read 2026-11-13). Each value is what is printed; code composes the record's fields from them (compose.py, R-18).
Classification is in neither schema (I-53). MetadataV1's keys are validators.METADATA_KEYS (K-70).
"""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

PageStatus = Literal["transcribed", "partly_illegible", "no_text"]


class MetadataV1(BaseModel):
    """What the metadata call reads from the title page and the cover (§2)."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    title_main: str | None = Field(description="The main title as printed; a printed line break as a newline.")
    title_separator: str | None = Field(
        description="What is printed between the main title and the subtitle, its spaces included; null when the "
        "subtitle starts on its own line with nothing printed between."
    )
    title_subtitle: str | None = Field(description="The subtitle as printed, with any punctuation printed around it.")
    title_parallel: str | None = Field(description="The same title as printed in the other language.")
    author: str | None = Field(
        description="The student's or author's name as printed, without any title, rank, label or position line."
    )
    supervisors: list[str] = Field(
        description="Each supervisor's name as printed, in printed order, without any title, rank, label or position "
        "line; empty when none is printed."
    )
    date_printed: str | None = Field(description="The date as printed, any day and month included.")
    college_forms: list[str] = Field(description="Every printed form of the college's name, the title page's first.")
    department_forms: list[str] = Field(
        description="Every printed form of the department's name, the title page's first."
    )


class AbstractPageV1(BaseModel):
    """What one abstract call reads from one abstract page (§2): the page as printed, split into its parts."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    page_status: PageStatus = Field(description="transcribed, partly_illegible or no_text.")
    header: str | None = Field(description="Every line above the abstract's own text, its heading included.")
    text: str | None = Field(description="The abstract's own text as printed, top to bottom.")
    keywords: str | None = Field(
        description="The keywords as printed after their label, with the printed separators; null when none."
    )

    @field_validator("page_status", mode="before")
    @classmethod
    def _any_letter_case(cls, value: object) -> object:
        # Structured outputs do not guarantee an enum value's capitalization, and Anthropic's page advises comparing
        # case-insensitively (I-51; Q4 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r28]); any other value is still refused.
        return value.casefold() if isinstance(value, str) else value
