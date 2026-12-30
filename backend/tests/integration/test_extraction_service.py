"""The extraction service on the fake Messages API (S-11 AC-6, AC-7; CLAUDE_V3 §4.4): each call's request, the calls in
flight together, every component and page outcome, the compositions, the fingerprint, usage and cost, exactly the
requests each scenario needs, a cancel, and nothing extracted in the log even at DEBUG. Synthetic photos and values only
(R-10); no network, no SDK import (R-24)."""

import asyncio
import base64
import dataclasses
import hashlib
import io
import json
import logging
import re
from collections.abc import Callable, Collection, Sequence
from typing import Any

import httpx2
import pytest
from fake_api import KEY, RoutedAPI, Scripted, Sleeps, at_debug, damaged, error, ok, provider_settings, seeded_rng
from PIL import Image

from libtool.extraction.compose import AbstractResult
from libtool.extraction.flags import Flag, FlagName
from libtool.extraction.language import Language
from libtool.extraction.prompts import load_prompt
from libtool.extraction.schemas import AbstractPageV1, MetadataV1
from libtool.extraction.service import (
    CallRecord,
    Component,
    ExtractionService,
    ImageFacts,
    ItemImages,
    ItemIncomplete,
    ItemResult,
    MetadataOutcome,
    PageOutcome,
    ResultCode,
)
from libtool.images.crop import CropDecision
from libtool.images.normalize import EncodedImage, ImageRole, NormalizedImage, normalize_image
from libtool.observability.logs import configure_logging, reset_logging
from libtool.provider.adapter import Adapter
from libtool.provider.client import build_client, output_schema
from libtool.provider.types import Code
from libtool.settings import Settings

SETTINGS = provider_settings()
# What a call records of the schema it sent, frozen as v1 in S-14 (AC-13; test_extraction_schemas.py pins the schemas).
METADATA_SCHEMA_SHA256 = "4f41161b84da420dc827f74efb7ecf35fcc5a37da62385edddd22296312119db"
PAGE_SCHEMA_SHA256 = "5451451f0a0f4ef2ce8d7bbd2cba92aac8f8681166f9d76f10aba0e5728368e6"


def _photo(role: ImageRole, size: tuple[int, int]) -> NormalizedImage:
    buffer = io.BytesIO()
    Image.effect_noise(size, 48).convert("RGB").save(buffer, format="JPEG", quality=85)
    return normalize_image(buffer.getvalue(), role, SETTINGS.images)


TITLE = _photo(ImageRole.TITLE_PAGE, (420, 600))
COVER = _photo(ImageRole.COVER, (400, 580))
PAGES = {0: _photo(ImageRole.ABSTRACT_PAGE, (410, 590)), 1: _photo(ImageRole.ABSTRACT_PAGE, (430, 610))}
ITEM = ItemImages(title_page=TITLE, cover=COVER, abstract_pages=PAGES)
ONE_PAGE = ItemImages(title_page=TITLE, cover=COVER, abstract_pages={0: PAGES[0]})

# Synthetic values (R-10): an Arabic thesis, its two abstract pages, and an English page.
METADATA: dict[str, Any] = {
    "title_main": "عنوان تجريبي\nعلى سطرين",
    "title_separator": None,
    "title_subtitle": "(دراسة تجريبية)",
    "title_parallel": "A Synthetic Title",
    "author": "اسم تجريبي",
    "supervisors": ["اسم أول", "اسم ثان"],
    "date_printed": "١٤٤٥هـ - ٢٠٢٤م",
    "college_forms": ["كلية تجريبية"],
    "department_forms": ["قسم تجريبي"],
}
FIRST = " ".join(f"نص{i}" for i in range(40))
SECOND = " ".join(f"تتمة{i}" for i in range(40))
ENGLISH = " ".join(f"text{i}" for i in range(40))
PAGE_0: dict[str, Any] = {"page_status": "transcribed", "header": "رأس تجريبي", "text": FIRST, "keywords": None}
PAGE_1: dict[str, Any] = {"page_status": "transcribed", "header": None, "text": SECOND, "keywords": "مفتاح، تجريبي"}
LOOP = " ".join(["حلقة تتكرر مرة بعد مرة في النص نفسه"] * 3)
CYBER = {"type": "refusal", "category": "cyber"}
EMPTY_METADATA = dict.fromkeys(METADATA) | {"supervisors": [], "college_forms": [], "department_forms": []}
ABSTRACT_ONLY: tuple[Component, ...] = ("abstract",)
COST = 7328  # one call at the fake's usage on Opus: 812 x $4 + 204 x $20 per million tokens, in micro-USD


def answer(payload: dict[str, Any], **kwargs: Any) -> httpx2.Response:
    return ok(json.dumps(payload, ensure_ascii=False), **kwargs)


def routes(metadata: Sequence[Scripted] | None = None, *pages: Sequence[Scripted]) -> dict[str, list[Scripted]]:
    default: tuple[list[Scripted], ...] = ([answer(PAGE_0)], [answer(PAGE_1)])
    answered = [list(metadata or [answer(METADATA)]), *(list(page) for page in (pages or default))]
    labels = ["Title page", *(f"Abstract page {index + 1}" for index in range(len(answered) - 1))]
    return dict(zip(labels, answered, strict=True))


def run_item(
    script: dict[str, list[Scripted]],
    images: ItemImages = ITEM,
    *,
    together: int = 0,
    components: Collection[Component] = ("metadata", "abstract"),
    language: Language | None = None,
    settings: Settings = SETTINGS,
    on_part: Callable[[MetadataOutcome | PageOutcome], None] | None = None,
    on_attempt: Callable[[CallRecord], None] | None = None,
) -> tuple[ItemResult, RoutedAPI]:
    fake = RoutedAPI(script, together=together)

    async def run() -> ItemResult:
        client = build_client(settings, transport=fake.transport(), environ={})
        adapter = Adapter(settings, client, rng=seeded_rng(), sleep=Sleeps())
        service = ExtractionService(adapter, settings.extraction)
        try:
            # A bound, so calls that waited for each other in turn would fail here instead of hanging.
            asked = service.extract(
                images, components=components, language=language, on_part=on_part, on_attempt=on_attempt
            )
            return await asyncio.wait_for(asked, 20)
        finally:
            await client.close()

    return asyncio.run(run()), fake


def _b64(image: NormalizedImage) -> str:
    return base64.b64encode(image.image.jpeg).decode("ascii")


def test_an_ok_item_its_requests_its_fingerprint_and_its_cost() -> None:
    result, fake = run_item(routes())
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1, "Abstract page 2": 1}
    bodies = dict(fake.requests)
    # The metadata call: the title page, then the cover, each after its label; the instruction last (4.4).
    content = bodies["Title page"]["messages"][0]["content"]
    assert [block["type"] for block in content] == ["text", "image", "text", "image", "text"]
    assert (content[0]["text"], content[2]["text"]) == ("Title page", "Cover")
    assert (content[1]["source"]["data"], content[3]["source"]["data"]) == (_b64(TITLE), _b64(COVER))
    assert content[-1]["text"] == load_prompt("metadata").text
    assert bodies["Title page"]["output_config"]["format"]["schema"] == output_schema(MetadataV1)
    page = bodies["Abstract page 2"]
    assert [block.get("text") for block in page["messages"][0]["content"][::2]] == [
        "Abstract page 2",
        load_prompt("abstract_page").text,
    ]
    assert page["messages"][0]["content"][1]["source"]["data"] == _b64(PAGES[1])
    assert page["output_config"]["format"]["schema"] == output_schema(AbstractPageV1)
    for body in bodies.values():
        assert (body["model"], body["max_tokens"], body["output_config"]["effort"], body["thinking"]) == (
            "claude-opus-5-5",
            4_000,
            "low",
            {"type": "adaptive"},
        )
    # The metadata component, composed (§2): the title on one line, the year's numbers, the template's forms.
    assert result.metadata is not None
    assert (result.metadata.outcome, result.metadata.code) == ("ok", None)
    composed = result.metadata.result
    assert composed is not None
    assert composed.title == "عنوان تجريبي على سطرين (دراسة تجريبية)"
    assert (composed.year, composed.language, composed.college) == ("١٤٤٥هـ / ٢٠٢٤م", "arabic", "كلية تجريبية")
    assert (composed.supervisors, composed.flags) == (("اسم أول", "اسم ثان"), ())
    # The abstract component: both pages ok, joined in page order; the keywords where they are printed.
    assert result.abstract is not None
    assert result.abstract.outcome == "ok"
    assert result.abstract.result == AbstractResult(FIRST + "\n\n" + SECOND, "مفتاح، تجريبي", (0, 1), (), ())
    # The fingerprint's call parts (§8; MF-10), the usage and the cost. The fake answers as Sonnet: the returned
    # model is what the response names, never a copy of the one asked for.
    call = result.metadata.call
    assert (call.label, call.model, call.returned_model, call.effort, call.thinking, call.max_tokens) == (
        "metadata",
        "claude-opus-5-5",
        "claude-sonnet-5-5",
        "low",
        "adaptive",
        4_000,
    )
    assert (call.prompt, call.prompt_sha256) == ("metadata.v1", load_prompt("metadata").sha256)
    assert (call.schema, call.schema_sha256) == ("MetadataV1", METADATA_SCHEMA_SHA256)
    assert call.images == (
        ImageFacts("title_page", None, TITLE.image.width, TITLE.image.height, TITLE.visual_tokens, TITLE.source_sha256),
        ImageFacts("cover", None, COVER.image.width, COVER.image.height, COVER.visual_tokens, COVER.source_sha256),
    )
    usage = call.attempts[0].usage
    assert len(call.attempts) == 1 and usage is not None and (usage.input_tokens, usage.output_tokens) == (812, 204)
    assert call.cost_micro_usd == COST
    pages = result.abstract.pages
    assert [(p.index, p.call.label, p.call.prompt, p.call.schema, p.call.schema_sha256) for p in pages] == [
        (0, "abstract page 0", "abstract_page.v1", "AbstractPageV1", PAGE_SCHEMA_SHA256),
        (1, "abstract page 1", "abstract_page.v1", "AbstractPageV1", PAGE_SCHEMA_SHA256),
    ]
    second = PAGES[1]
    facts = ImageFacts(
        "abstract_page", 1, second.image.width, second.image.height, second.visual_tokens, second.source_sha256
    )
    assert pages[1].call.images == (facts,)
    assert result.cost_micro_usd == 3 * COST


def test_the_calls_are_in_flight_together() -> None:
    # No answer leaves until all three requests have arrived: calls made one after another would never get there.
    result, fake = run_item(routes(), together=3)
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1, "Abstract page 2": 1}
    assert result.metadata is not None and result.abstract is not None
    assert (result.metadata.outcome, result.abstract.outcome) == ("ok", "ok")


def test_a_failed_metadata_call_keeps_the_abstract() -> None:
    result, fake = run_item(routes([error(400, "invalid_request_error")]))
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1, "Abstract page 2": 1}  # a 400 is never retried
    assert result.metadata is not None and result.abstract is not None
    assert (result.metadata.outcome, result.metadata.code, result.metadata.result) == (
        "failed",
        Code.PROVIDER_REQUEST_REJECTED,
        None,
    )
    # Both pages ok, but no language yet: the abstract waits for the reviewer's choice (S-28).
    assert (result.abstract.outcome, result.abstract.result) == ("ok", None)
    chosen, _ = run_item(routes([error(400, "invalid_request_error")]), language="arabic")
    assert chosen.abstract is not None and chosen.abstract.result is not None
    assert chosen.abstract.result.abstract == FIRST + "\n\n" + SECOND


@pytest.mark.parametrize(
    "metadata",
    [EMPTY_METADATA, METADATA | {"title_main": "١٤٤٣", "college_forms": [], "department_forms": []}],
    ids=["all null", "no script decides"],
)
def test_a_language_passed_in_is_the_fallback_when_the_metadata_yields_none(metadata: dict[str, Any]) -> None:
    # Decision 2 of [DOC r30]: an ok metadata call that derives no language never drops the reviewer's template choice.
    result, fake = run_item(routes([answer(metadata)]), language="arabic")
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1, "Abstract page 2": 1}
    assert result.metadata is not None and result.metadata.result is not None
    assert (result.metadata.outcome, result.metadata.result.language) == ("ok", None)
    assert result.abstract is not None and result.abstract.result is not None
    assert result.abstract.result.abstract == FIRST + "\n\n" + SECOND


def test_a_language_the_metadata_derives_wins_over_one_passed_in() -> None:
    result, _ = run_item(routes(), language="english")
    assert result.abstract is not None and result.abstract.result is not None
    assert (result.abstract.result.entered, result.abstract.result.left_out) == ((0, 1), ())


def test_a_page_in_two_languages_is_entered_and_flagged() -> None:
    # Decision 1 of [DOC r30]: code cannot split such a page, so it enters it and flags it for the reviewer, who removes
    # the other language's part (S-28); the abstract prompt stays as written.
    both = PAGE_1 | {"text": SECOND + "\n\n" + ENGLISH}
    result, _ = run_item(routes(None, [answer(PAGE_0)], [answer(both)]))
    assert result.abstract is not None and result.abstract.result is not None
    page = result.abstract.pages[1]
    assert (page.outcome, page.flags) == ("ok", (Flag(FlagName.TWO_LANGUAGES_ON_PAGE, "abstract", 1),))
    assert result.abstract.result.entered == (0, 1)


def test_keywords_in_two_languages_change_neither_the_outcome_nor_what_is_composed() -> None:
    # I-54 (S-14 round 1's AC-3): the flag is new, on the keywords; the page is ok and enters as it did.
    both = "مفتاح، تجريبي؛ keyword, synthetic"
    result, _ = run_item(routes(None, [answer(PAGE_0)], [answer(PAGE_1 | {"keywords": both})]))
    assert result.abstract is not None and result.abstract.result is not None
    page = result.abstract.pages[1]
    assert (page.outcome, page.code) == ("ok", None)
    assert page.flags == (Flag(FlagName.TWO_LANGUAGES_ON_PAGE, "keywords", 1),)
    assert (result.abstract.outcome, result.abstract.result) == (
        "ok",
        AbstractResult(f"{FIRST}\n\n{SECOND}", both, (0, 1), (), ()),
    )


def test_the_record_fields_lose_tashkeel_while_the_parts_keep_it() -> None:
    # The tashkeel rule (a) of [DOC r31]: code removes it from the catalogued fields; the parts stay as returned.
    printed = "".join(char if char == " " else char + chr(0x064E) for char in "عنوان تجريبي")
    result, _ = run_item(routes([answer(METADATA | {"title_main": printed, "title_subtitle": None})]))
    assert result.metadata is not None and result.metadata.parts is not None and result.metadata.result is not None
    assert (result.metadata.parts["title_main"], result.metadata.result.title) == (printed, "عنوان تجريبي")


def test_the_record_fields_lose_tatweel_while_the_parts_and_the_pages_keep_it() -> None:
    # field-contract@v2 ([DOC r50]): code removes it from the five text fields; a page is as printed.
    printed, page = "عن\u0640وان تجريبي", PAGE_0 | {"text": FIRST + " ن\u0640ص"}
    metadata = METADATA | {"title_main": printed, "title_subtitle": None}
    result, _ = run_item(routes([answer(metadata)], [answer(page)]), ONE_PAGE)
    assert result.metadata is not None and result.metadata.parts is not None and result.metadata.result is not None
    assert (result.metadata.parts["title_main"], result.metadata.result.title) == (printed, "عنوان تجريبي")
    assert result.abstract is not None and result.abstract.result is not None
    assert result.abstract.result.abstract == page["text"]


def test_a_failed_page_keeps_the_metadata() -> None:
    server = [error(500, "api_error"), error(500, "api_error")]
    result, fake = run_item(routes(None, [answer(PAGE_0)], server))
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1, "Abstract page 2": 2}  # one retry (D-34)
    assert result.metadata is not None and result.abstract is not None
    assert result.metadata.outcome == "ok" and result.metadata.result is not None
    assert [(p.outcome, p.code) for p in result.abstract.pages] == [
        ("ok", None),
        ("failed", Code.PROVIDER_SERVER_ERROR),
    ]
    assert (result.abstract.outcome, result.abstract.result) == ("failed", None)


@pytest.mark.parametrize(
    ("page", "flag"),
    [
        (PAGE_0 | {"text": FIRST + " " + LOOP}, FlagName.ABSTRACT_REPETITION),
        ({"page_status": "no_text", "header": None, "text": None, "keywords": None}, FlagName.ABSTRACT_EMPTY),
    ],
)
def test_a_suspect_page(page: dict[str, Any], flag: FlagName) -> None:
    result, fake = run_item(routes(None, [answer(page)]), ONE_PAGE)
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1}
    assert result.abstract is not None
    suspect = result.abstract.pages[0]
    assert (suspect.outcome, suspect.code) == ("suspect", ResultCode.OUTPUT_SUSPECT)
    assert Flag(flag, "abstract", 0) in suspect.flags
    assert suspect.page is not None  # kept in the result for diagnosis, never shown (4.4)
    assert (result.abstract.outcome, result.abstract.result) == ("suspect", None)


def test_a_page_with_keywords_alone_never_withholds_the_abstract() -> None:
    # Decision 4 of [DOC r65] (I-70); `no_text` is what the frozen prompt tells the model to answer there.
    alone = {"page_status": "no_text", "header": None, "text": None, "keywords": "مفتاح، تجريبي"}
    result, _ = run_item(routes(None, [answer(PAGE_0)], [answer(alone)]))
    assert result.abstract is not None and result.abstract.outcome == "ok"
    assert result.abstract.pages[1].flags == (Flag(FlagName.KEYWORDS_ALONE, "abstract", 1),)
    assert result.abstract.result == AbstractResult(FIRST, "مفتاح، تجريبي", (0, 1), (), ())


def test_all_null_metadata_is_never_a_silent_success() -> None:
    images = ItemImages(title_page=TITLE, cover=None, abstract_pages={})
    result, fake = run_item({"Title page": [answer(EMPTY_METADATA)]}, images)
    assert fake.counts() == {"Title page": 1}
    assert result.metadata is not None and result.metadata.result is not None
    assert (result.metadata.outcome, result.metadata.code) == ("ok", ResultCode.RESULT_ALL_NULL)
    assert Flag(FlagName.ALL_NULL_METADATA, "metadata") in result.metadata.result.flags
    assert result.abstract is None


def test_a_truncated_page_and_a_refused_page() -> None:
    truncated = [ok('{"page_status": "transcri', stop="max_tokens")]
    refused = [ok("", stop="refusal", stop_details=CYBER)]
    result, fake = run_item(routes(None, truncated, refused))
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1, "Abstract page 2": 1}  # neither is retried
    assert result.abstract is not None
    assert [(p.outcome, p.code) for p in result.abstract.pages] == [
        ("failed", Code.OUTPUT_TRUNCATED),
        ("failed", Code.OUTPUT_REFUSED),
    ]


def test_an_other_language_page_is_left_out_and_flagged() -> None:
    english = {"page_status": "transcribed", "header": "Abstract", "text": ENGLISH, "keywords": "word, other"}
    result, fake = run_item(routes(None, [answer(PAGE_0)], [answer(english)]))
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1, "Abstract page 2": 1}
    assert result.abstract is not None
    assert result.abstract.result == AbstractResult(
        FIRST, None, (0,), (1,), (Flag(FlagName.OTHER_LANGUAGE, "abstract", 1),)
    )


def test_schema_invalid_output_is_retried_once() -> None:
    result, fake = run_item(routes([ok("not the schema"), answer(METADATA)]))
    assert fake.counts() == {"Title page": 2, "Abstract page 1": 1, "Abstract page 2": 1}
    assert result.metadata is not None and result.metadata.outcome == "ok"
    assert len(result.metadata.call.attempts) == 2
    assert result.metadata.call.cost_micro_usd == 2 * COST  # both attempts are billed


def test_a_call_names_the_model_of_its_last_answer() -> None:
    # I-73: what a part says comes from the last attempt, so the model beside it is that one's too.
    result, _ = run_item(
        routes([ok("not the schema", model="synthetic-first"), answer(METADATA, model="synthetic-last")])
    )
    assert result.metadata is not None and result.metadata.outcome == "ok"
    assert result.metadata.call.returned_model == "synthetic-last"


def test_a_damaged_answer_fails_its_own_part_alone() -> None:
    # I-65: it got no code and no line in the log, and took the other parts, read and paid for, with it.
    stream = io.StringIO()
    configure_logging(SETTINGS, stream=stream)
    try:
        result, fake = run_item(routes([damaged(), damaged()]))
    finally:
        reset_logging()
    assert fake.counts() == {"Title page": 2, "Abstract page 1": 1, "Abstract page 2": 1}
    assert result.metadata is not None and result.abstract is not None
    assert (result.metadata.outcome, result.metadata.code) == ("failed", Code.PROVIDER_UNREACHABLE)
    assert [page.outcome for page in result.abstract.pages] == ["ok", "ok"]
    assert (result.cost_micro_usd, result.unpriced_attempts) == (2 * COST, 2)  # I-66: both may have been billed
    kinds = [
        json.loads(line)["fields"]["kind"] for line in stream.getvalue().splitlines() if "provider attempt" in line
    ]
    assert sorted(kinds, key=str) == [None, None, "not_api", "not_api"]


def test_a_cover_stands_in_for_a_missing_title_page() -> None:
    images = ItemImages(title_page=None, cover=COVER, abstract_pages={})
    result, fake = run_item({"Cover": [answer(METADATA)]}, images)
    assert fake.counts() == {"Cover": 1}
    assert result.metadata is not None and result.metadata.outcome == "ok"
    assert [image.role for image in result.metadata.call.images] == ["cover"]
    assert dict(fake.requests)["Cover"]["messages"][0]["content"][0]["text"] == "Cover"


def test_one_component_alone() -> None:
    result, fake = run_item(
        {"Abstract page 1": [answer(PAGE_0)], "Abstract page 2": [answer(PAGE_1)]},
        components=ABSTRACT_ONLY,
        language="arabic",
    )
    assert fake.counts() == {"Abstract page 1": 1, "Abstract page 2": 1}  # no metadata call
    assert result.metadata is None and result.abstract is not None and result.abstract.result is not None


@pytest.mark.parametrize(
    ("images", "refusal"),
    [
        (ItemImages(title_page=None, cover=None, abstract_pages=PAGES), ItemIncomplete),  # ITEM_INCOMPLETE (4.12)
        (ItemImages(title_page=COVER, cover=None, abstract_pages={}), ValueError),  # a cover in the title page's slot
        (ItemImages(title_page=TITLE, cover=None, abstract_pages={0: TITLE}), ValueError),
        (ItemImages(title_page=TITLE, cover=None, abstract_pages={2: PAGES[0]}), ValueError),  # only indexes 0 and 1
    ],
)
def test_an_item_is_refused_before_any_call(images: ItemImages, refusal: type[Exception]) -> None:
    with pytest.raises(refusal) as raised:
        run_item({}, images)
    assert refusal is ValueError or getattr(raised.value, "code", None) == "ITEM_INCOMPLETE"


def _ends(calls: Sequence[CallRecord]) -> list[tuple[str, int, str]]:
    """Each attempt that was told: its call, its number, its outcome. Each comes alone, in its call's record."""
    assert all(len(call.attempts) == 1 for call in calls)
    return [(call.label, call.attempts[0].number, call.attempts[0].classification.outcome.value) for call in calls]


def test_every_part_and_attempt_is_told_once_and_is_the_results_own() -> None:
    # I-99. Page 1's first attempt is silent; the second one is asked only when the first has been told.
    parts: list[MetadataOutcome | PageOutcome] = []
    calls: list[CallRecord] = []

    async def second(request: httpx2.Request) -> httpx2.Response:
        assert ("abstract page 0", 1, "timeout") in _ends(calls)
        return answer(PAGE_0)

    script = routes(None, [httpx2.ReadTimeout("synthetic"), second], [answer(PAGE_1)])
    result, _ = run_item(script, on_part=parts.append, on_attempt=calls.append)
    assert result.metadata is not None and result.abstract is not None
    whole: list[MetadataOutcome | PageOutcome] = [result.metadata, *result.abstract.pages]
    assert len(parts) == 3 and all(any(told is part for told in parts) for part in whole)
    for part in whole:
        told = [call for call in calls if call.label == part.call.label]
        assert tuple(attempt for call in told for attempt in call.attempts) == part.call.attempts
        # What a row of the attempt log needs beside the attempt (S-22): the call's model, prompt, schema and photos.
        last = dataclasses.replace(
            part.call, attempts=part.call.attempts[-1:], cost_micro_usd=part.call.attempts[-1].cost_micro_usd or 0
        )
        assert told[-1] == last
    assert len(calls) == 4


def test_what_was_read_is_told_while_the_pages_wait_and_is_kept_after_a_cancel() -> None:
    # I-99: a cancel threw away the metadata that had been read and paid for; and nobody saw it before the last page.
    parts: list[MetadataOutcome | PageOutcome] = []
    calls: list[CallRecord] = []

    async def hang(request: httpx2.Request) -> httpx2.Response:
        await asyncio.Event().wait()
        raise AssertionError("never answered")

    fake = RoutedAPI({"Title page": [answer(METADATA)], "Abstract page 1": [hang], "Abstract page 2": [hang]}, 3)

    async def run() -> None:
        first = asyncio.Event()

        def told(part: MetadataOutcome | PageOutcome) -> None:
            parts.append(part)
            first.set()

        client = build_client(SETTINGS, transport=fake.transport(), environ={})
        service = ExtractionService(Adapter(SETTINGS, client, sleep=Sleeps()), SETTINGS.extraction)
        reading = asyncio.create_task(service.extract(ITEM, on_part=told, on_attempt=calls.append))
        try:
            await asyncio.wait_for(first.wait(), 20)  # only a fault waits this long
            assert not reading.done() and _ends(calls) == [("metadata", 1, "ok")]
            reading.cancel()
            with pytest.raises(asyncio.CancelledError):
                await reading
        finally:
            await client.close()

    asyncio.run(run())
    [metadata] = parts
    assert isinstance(metadata, MetadataOutcome) and metadata.result is not None
    assert (metadata.outcome, metadata.result.author) == ("ok", METADATA["author"])
    cancelled = [("abstract page 0", 1, "cancelled"), ("abstract page 1", 1, "cancelled")]
    assert sorted(_ends(calls)[1:]) == cancelled
    assert [call.unpriced_attempts for call in calls] == [0, 1, 1]  # a cancelled call may still be billed (I-66)


def test_a_cancel_between_two_attempts_tells_the_first_and_no_other() -> None:
    calls: list[CallRecord] = []

    async def run() -> None:
        waits = asyncio.Event()

        async def wait(seconds: float) -> None:
            waits.set()
            await asyncio.Event().wait()

        fake = RoutedAPI({"Title page": [error(500, "api_error")]})
        client = build_client(SETTINGS, transport=fake.transport(), environ={})
        service = ExtractionService(Adapter(SETTINGS, client, sleep=wait), SETTINGS.extraction)
        images = ItemImages(title_page=TITLE, cover=None, abstract_pages={})
        reading = asyncio.create_task(service.extract(images, on_attempt=calls.append))
        try:
            await asyncio.wait_for(waits.wait(), 20)  # only a fault waits this long
            reading.cancel()
            with pytest.raises(asyncio.CancelledError):
                await reading
        finally:
            await client.close()

    asyncio.run(run())
    assert _ends(calls) == [("metadata", 1, "provider_error")]


def test_a_cancel_stops_every_call() -> None:
    async def hang(request: httpx2.Request) -> httpx2.Response:
        await asyncio.Event().wait()
        raise AssertionError("never answered")

    fake = RoutedAPI({"Title page": [hang], "Abstract page 1": [hang], "Abstract page 2": [hang]})

    async def run() -> None:
        client = build_client(SETTINGS, transport=fake.transport(), environ={})
        service = ExtractionService(Adapter(SETTINGS, client, sleep=Sleeps()), SETTINGS.extraction)
        task = asyncio.create_task(service.extract(ITEM))
        while len(fake.requests) < 3:
            await asyncio.sleep(0.01)
        task.cancel()
        try:
            with pytest.raises(asyncio.CancelledError):
                await task
        finally:
            await client.close()

    asyncio.run(run())
    assert fake.counts() == {"Title page": 1, "Abstract page 1": 1, "Abstract page 2": 1}  # and no retry after it


# The exact bytes of both requests for the synthetic item below, as they were before S-18 (measured at 0a7e991). A step
# that means to change a request (its prompt, schema, model, effort, limit or images) measures it first (R-21) and
# writes the new values here.
WIRE_SHA256 = {
    "Title page": "a630137b0f6e710c7a49fec1f40d48c53fcc5312739052d8e7b220c7c5e80033",
    "Abstract page 1": "c94b2ef890f6b2df2ffacfe6a53ed9ae21feb82541896569ddf25d31cf0344d4",
}


def test_the_requests_on_the_wire_are_byte_for_byte_the_measured_ones() -> None:
    # Fixed bytes, not a real image: how Pillow encodes one is another test's business and could differ by system.
    def fixed(role: ImageRole, text: bytes) -> NormalizedImage:
        image = EncodedImage(b"\xff\xd8\xff" + text, 28, 28)
        whole = CropDecision(None, None, (), "synthetic")
        return NormalizedImage(role, whole, image, 1, image, "JPEG", 28, 28, len(image.jpeg), "0" * 64, 0.0, 0.0)

    item = ItemImages(
        title_page=fixed(ImageRole.TITLE_PAGE, b"synthetic title"),
        cover=fixed(ImageRole.COVER, b"synthetic cover"),
        abstract_pages={0: fixed(ImageRole.ABSTRACT_PAGE, b"synthetic page")},
    )
    _, fake = run_item(routes(None, [answer(PAGE_0)]), item)
    _, told = run_item(routes(None, [answer(PAGE_0)]), item, on_part=lambda part: None, on_attempt=lambda call: None)
    for sent in (fake, told):  # to be told of each part and attempt changes nothing of what is asked (I-99)
        assert {label: hashlib.sha256(raw).hexdigest() for label, raw in sent.raw.items()} == WIRE_SHA256


def test_nothing_extracted_reaches_the_log_even_at_debug() -> None:
    stream = io.StringIO()
    debug = at_debug(SETTINGS)
    configure_logging(debug, stream=stream)
    try:
        run_item(routes(), settings=debug)
        # A record naming an abstract page's header and keywords keeps their lengths only (Q12 of [DOC r28]).
        logging.getLogger("libtool.test").info("page", extra={"header": "رأس تجريبي", "keywords": "مفتاح، تجريبي"})
    finally:
        reset_logging()
    text = stream.getvalue()
    lines = [json.loads(line) for line in text.splitlines()]
    assert len([line for line in lines if line["event"] == "provider attempt"]) == 3
    assert {"anthropic._base_client", "httpx2"} <= {line["logger"] for line in lines}
    values = [str(value) for value in METADATA.values() if value] + ["اسم أول", FIRST, SECOND, "رأس تجريبي", "مفتاح"]
    assert [value for value in values if value in text] == []
    page = next(line for line in lines if line["event"] == "page")
    assert page["fields"] == {"header": "[redacted: 10 characters]", "keywords": "[redacted: 13 characters]"}
    assert KEY not in text and not re.search(r"[A-Za-z0-9+/=]{256,}", text)
