"""
libtool/extraction/service.py — one item's extraction (CLAUDE_V3 §4.4; D-13): one metadata call and one call per
abstract page, run concurrently, since the job deadline holds one call deadline (§4.6), each through the provider
adapter with its own retries (D-34, R-24); then each output's shape, flags and compositions (validators, flags,
compose).

It knows no HTTP or database (§4.3), and the eval imports it as it is (R-22). A failed call never discards another's
result (K-162); a page with a repetition or empty flag is `suspect` (OUTPUT_SUSPECT), its text kept for diagnosis; an
all-null metadata result carries RESULT_ALL_NULL. A cancellation, or a bug in one call, cancels the others and
propagates (S-21 owns jobs), so each part and each attempt is told the moment it is final (I-99). Nothing extracted is
logged here; the adapter logs each attempt by its label only.
"""

import asyncio
import hashlib
import json
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Literal, Protocol

import pydantic

from libtool.extraction.compose import AbstractResult, MetadataResult, compose_abstract, compose_metadata
from libtool.extraction.flags import Flag, FlagName, is_suspect, page_flags
from libtool.extraction.language import Language
from libtool.extraction.prompts import Prompt, load_prompt
from libtool.extraction.schemas import AbstractPageV1, MetadataV1
from libtool.extraction.settings import ComponentSettings, ExtractionSettings
from libtool.extraction.validators import CleanMetadata, CleanPage, validate_metadata, validate_page
from libtool.images.normalize import EncodedImage, ImageRole
from libtool.provider.adapter import Adapter, Attempt, CallResult
from libtool.provider.client import output_schema
from libtool.provider.types import CallRequest, Code, ImagePart, Outcome

Component = Literal["metadata", "abstract"]
ComponentOutcome = Literal["ok", "failed", "suspect"]
# §2: at most two abstract pages, indexed 0 and 1.
PAGE_INDEXES = (0, 1)


class ResultCode(StrEnum):
    """The extraction's own §4.12 codes: a suspect page, and a metadata result with nothing in it."""

    OUTPUT_SUSPECT = "OUTPUT_SUSPECT"
    RESULT_ALL_NULL = "RESULT_ALL_NULL"


class ItemIncomplete(ValueError):
    """ITEM_INCOMPLETE (4.12): neither a title page nor a cover standing in for it (§2)."""

    code = "ITEM_INCOMPLETE"


class Photo(Protocol):
    """What a call needs of a photo: one that has just been made ready (`NormalizedImage`) has it, and so has one that
    an item keeps (libtool/readings/)."""

    @property
    def role(self) -> ImageRole: ...
    @property
    def image(self) -> EncodedImage: ...
    @property
    def visual_tokens(self) -> int: ...
    @property
    def source_sha256(self) -> str: ...


@dataclass(frozen=True)
class ItemImages:
    """One item's normalized photos by role, never by position (§2; NC-07): the abstract pages by their index."""

    title_page: Photo | None
    cover: Photo | None
    abstract_pages: Mapping[int, Photo]


@dataclass(frozen=True)
class ImageFacts:
    """An image's part of the fingerprint (§8): what Claude read, and the photo it came from by its SHA-256."""

    role: str
    index: int | None
    width: int
    height: int
    visual_tokens: int
    source_sha256: str


@dataclass(frozen=True)
class CallRecord:
    """A call's part of the fingerprint (§8; MF-10), its attempts with their usage and ids, and its cost."""

    label: str
    model: str
    returned_model: str | None
    effort: str
    thinking: str
    max_tokens: int
    prompt: str
    prompt_sha256: str
    schema: str
    schema_sha256: str
    images: tuple[ImageFacts, ...]
    attempts: tuple[Attempt, ...]
    cost_micro_usd: int  # what is known of it

    @property
    def unpriced_attempts(self) -> int:
        """The attempts that may have been billed at a price nobody knows (I-66)."""
        return sum(attempt.unpriced for attempt in self.attempts)


@dataclass(frozen=True)
class MetadataOutcome:
    """ok or failed; `code` is the call's code when failed, or RESULT_ALL_NULL on an ok result with nothing in it."""

    outcome: ComponentOutcome
    code: Code | ResultCode | None
    parts: CleanMetadata | None
    result: MetadataResult | None
    call: CallRecord


@dataclass(frozen=True)
class PageOutcome:
    """One abstract page: ok, failed (the call's code) or suspect (OUTPUT_SUSPECT, its output kept, never shown)."""

    index: int
    outcome: ComponentOutcome
    code: Code | ResultCode | None
    page: CleanPage | None
    flags: tuple[Flag, ...]
    call: CallRecord


@dataclass(frozen=True)
class AbstractOutcome:
    """ok when every page is, failed when any page failed, otherwise suspect; composed only when ok and the language
    is known (otherwise the reviewer's choice composes it, S-28)."""

    outcome: ComponentOutcome
    pages: tuple[PageOutcome, ...]
    result: AbstractResult | None


@dataclass(frozen=True)
class ItemResult:
    """The components asked for (None when not asked, or no abstract page given)."""

    metadata: MetadataOutcome | None
    abstract: AbstractOutcome | None

    @property
    def cost_micro_usd(self) -> int:
        return sum(call.cost_micro_usd for call in self._calls)

    @property
    def unpriced_attempts(self) -> int:
        return sum(call.unpriced_attempts for call in self._calls)

    @property
    def _calls(self) -> list[CallRecord]:
        pages = self.abstract.pages if self.abstract is not None else ()
        return ([self.metadata.call] if self.metadata is not None else []) + [page.call for page in pages]


class ExtractionService:
    """Extracts one item through `adapter`, with the [extraction] settings and the current prompts by default."""

    def __init__(
        self,
        adapter: Adapter,
        extraction: ExtractionSettings,
        *,
        metadata_prompt: Prompt | None = None,
        abstract_prompt: Prompt | None = None,
    ) -> None:
        self._adapter = adapter
        self._extraction = extraction
        self._metadata_prompt = metadata_prompt or load_prompt("metadata")
        self._abstract_prompt = abstract_prompt or load_prompt("abstract_page")
        self._schema_sha256: dict[type[pydantic.BaseModel], str] = {
            model: _schema_sha256(model) for model in (MetadataV1, AbstractPageV1)
        }

    async def extract(
        self,
        images: ItemImages,
        *,
        components: Collection[Component] = ("metadata", "abstract"),
        language: Language | None = None,
        on_part: Callable[[MetadataOutcome | PageOutcome], None] | None = None,
        on_attempt: Callable[[CallRecord], None] | None = None,
    ) -> ItemResult:
        """The components asked for, their calls concurrent. `language` composes the abstract when the metadata
        component is not asked for, failed or derived no language (an abstract retry, S-22; the reviewer's choice,
        S-28): a language the metadata derives wins, and one passed in is never dropped for none (decision 2 of
        CLAUDE_V3_HISTORY_2026Q4.md [DOC r30]).

        `on_part` is told the metadata and each page, `on_attempt` each attempt, as its call's record with that attempt
        alone: each once, on the event loop, the moment it is final, so none is lost with a cancel (I-99)."""
        _check(images)
        pages = sorted(images.abstract_pages.items()) if "abstract" in components else []

        def told[P: (MetadataOutcome, PageOutcome)](part: P) -> P:
            if on_part is not None:
                on_part(part)
            return part

        async def read_metadata() -> MetadataOutcome:
            return told(await self._metadata(images, on_attempt))

        async def read_page(index: int, image: Photo) -> PageOutcome:
            return told(await self._page(index, image, on_attempt))

        async with asyncio.TaskGroup() as group:
            metadata_task = group.create_task(read_metadata()) if "metadata" in components else None
            page_tasks = [group.create_task(read_page(index, image)) for index, image in pages]
        metadata = metadata_task.result() if metadata_task is not None else None
        if metadata is not None and metadata.result is not None and metadata.result.language is not None:
            language = metadata.result.language
        return ItemResult(metadata, self._abstract([task.result() for task in page_tasks], language))

    async def _metadata(self, images: ItemImages, on_attempt: Callable[[CallRecord], None] | None) -> MetadataOutcome:
        labelled = [("Title page", None, images.title_page), ("Cover", None, images.cover)]
        result, record = await self._call(
            "metadata", self._extraction.metadata, self._metadata_prompt, MetadataV1, labelled, on_attempt
        )
        if result.outcome is not Outcome.OK or not isinstance(result.parsed, MetadataV1):
            return MetadataOutcome("failed", result.code, None, None, record)
        parts = validate_metadata(result.parsed.model_dump())
        composed = compose_metadata(parts, extraction=self._extraction)
        empty = any(flag.name is FlagName.ALL_NULL_METADATA for flag in composed.flags)
        return MetadataOutcome("ok", ResultCode.RESULT_ALL_NULL if empty else None, parts, composed, record)

    async def _page(self, index: int, image: Photo, on_attempt: Callable[[CallRecord], None] | None) -> PageOutcome:
        labelled = [(f"Abstract page {index + 1}", index, image)]
        result, record = await self._call(
            f"abstract page {index}",
            self._extraction.abstract,
            self._abstract_prompt,
            AbstractPageV1,
            labelled,
            on_attempt,
        )
        if result.outcome is not Outcome.OK or not isinstance(result.parsed, AbstractPageV1):
            return PageOutcome(index, "failed", result.code, None, (), record)
        page = validate_page(result.parsed.model_dump())
        flags = tuple(page_flags(index, page, rules=self._extraction.flags))
        if is_suspect(flags):
            return PageOutcome(index, "suspect", ResultCode.OUTPUT_SUSPECT, page, flags, record)
        return PageOutcome(index, "ok", None, page, flags, record)

    def _abstract(self, pages: list[PageOutcome], language: Language | None) -> AbstractOutcome | None:
        if not pages:
            return None
        if any(page.outcome == "failed" for page in pages):
            return AbstractOutcome("failed", tuple(pages), None)
        if any(page.outcome == "suspect" for page in pages):
            return AbstractOutcome("suspect", tuple(pages), None)
        clean = {page.index: page.page for page in pages if page.page is not None}
        return AbstractOutcome("ok", tuple(pages), compose_abstract(clean, language, extraction=self._extraction))

    async def _call(
        self,
        label: str,
        component: ComponentSettings,
        prompt: Prompt,
        schema: type[pydantic.BaseModel],
        labelled: Sequence[tuple[str, int | None, Photo | None]],
        on_attempt: Callable[[CallRecord], None] | None,
    ) -> tuple[CallResult, CallRecord]:
        present = [(name, index, image) for name, index, image in labelled if image is not None]
        request = CallRequest(
            model=component.model,
            max_tokens=component.max_tokens,
            effort=component.effort,
            thinking=component.thinking,
            images=tuple(ImagePart(name, image.image.jpeg) for name, _, image in present),
            instruction=prompt.text,
            output_format=schema,
        )

        def record(attempts: tuple[Attempt, ...]) -> CallRecord:
            returned_models = [attempt.returned_model for attempt in attempts if attempt.returned_model]
            return CallRecord(
                label=label,
                model=component.model,
                returned_model=returned_models[-1] if returned_models else None,
                effort=component.effort,
                thinking=component.thinking,
                max_tokens=component.max_tokens,
                prompt=f"{prompt.name}.{prompt.version}",
                prompt_sha256=prompt.sha256,
                schema=schema.__name__,
                schema_sha256=self._schema_sha256[schema],
                images=tuple(_facts(image, index) for _, index, image in present),
                attempts=attempts,
                cost_micro_usd=sum(attempt.cost_micro_usd or 0 for attempt in attempts),
            )

        def final(attempt: Attempt) -> None:
            if on_attempt is not None:
                on_attempt(record((attempt,)))

        result = await self._adapter.call(request, label=label, on_attempt=final)
        return result, record(result.attempts)


def _check(images: ItemImages) -> None:
    """ITEM_INCOMPLETE without a title page or a cover standing in for it (§2); a photo in a slot not its own role, or
    an abstract page index other than 0 or 1, is a caller's bug."""
    if images.title_page is None and images.cover is None:
        raise ItemIncomplete("an item needs a title page, or a cover standing in for it")
    slots = [(images.title_page, ImageRole.TITLE_PAGE), (images.cover, ImageRole.COVER)]
    slots += [(image, ImageRole.ABSTRACT_PAGE) for image in images.abstract_pages.values()]
    if any(image is not None and image.role is not role for image, role in slots):
        raise ValueError("each photo must sit in the slot of its own role")
    if not set(images.abstract_pages) <= set(PAGE_INDEXES):
        raise ValueError("abstract pages are indexed 0 and 1 (at most two, §2)")


def _facts(image: Photo, index: int | None) -> ImageFacts:
    return ImageFacts(
        image.role.value, index, image.image.width, image.image.height, image.visual_tokens, image.source_sha256
    )


def _schema_sha256(model: type[pydantic.BaseModel]) -> str:
    """The SHA-256 of the schema as sent (the client's `output_schema`), in a canonical JSON form."""
    canonical = json.dumps(output_schema(model), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()
