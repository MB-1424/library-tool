"""Each way that a call can end (S-22 AC-8; CLAUDE_V3 §4.6, §4.12), by the address of a reading: the part says why, the
other parts stay (K-162), the attempt log has a row for each attempt with its price or with the word that nobody knows
it, and no row, no log line and no refusal holds a text, a name or the key (MF-26)."""

import json
import socket
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx2
import pytest
from app_world import KEY, lines, told_in
from fake_api import Scripted, damaged, error, ok
from items_world import PLACES
from readings_world import (
    COST,
    LOOP,
    METADATA,
    MODEL,
    NOTHING,
    PAGE_1,
    PAGE_2,
    PAGES,
    TITLE_PAGE,
    Desk,
    all_wait,
    answer,
    at_the_desk,
    good,
    nothing_private_in,
    table,
)

from libtool.extraction.service import ResultCode
from libtool.provider.types import Code, Outcome

Play = Callable[..., str]
UNKNOWN = "unknown"  # the price: it may have been billed, and nobody knows how much
FREE = None  # it was not billed
Seen = tuple[str, str | None, str | None, int | str | None]  # an attempt: its outcome, code, failure and price


@dataclass(frozen=True)
class Case:
    """What Claude does at one call; the part's outcome and code then; each attempt."""

    label: str
    script: Callable[[], list[Scripted]]
    part: tuple[str, str | None]
    attempts: Sequence[Seen]


def _refusal() -> httpx2.Response:
    details = {"type": "refusal", "category": "cyber"}
    return ok("", stop="refusal", content=[], stop_details=details, model=MODEL)


def _one(outcome: str, code: str, failure: str | None, cost: int | str | None) -> tuple[Seen, ...]:
    return ((outcome, code, failure, cost),)


GOOD: Seen = ("ok", None, None, COST)
DNS = httpx2.ConnectError("synthetic")
DNS.__cause__ = socket.gaierror(8, "synthetic")
CASES: dict[str, Case] = {
    "busy, then good": Case(
        PAGE_1,
        lambda: [error(529, "overloaded_error"), answer(PAGES[0])],
        ("ok", None),
        [("provider_error", "PROVIDER_OVERLOADED", "overloaded", UNKNOWN), GOOD],
    ),
    "busy twice": Case(
        TITLE_PAGE,
        lambda: [error(529, "overloaded_error"), error(529, "overloaded_error")],
        ("failed", "PROVIDER_OVERLOADED"),
        _one("provider_error", "PROVIDER_OVERLOADED", "overloaded", UNKNOWN) * 2,
    ),
    "a silence, twice": Case(
        PAGE_2,
        lambda: [httpx2.ReadTimeout("synthetic"), httpx2.ReadTimeout("synthetic")],
        ("failed", "PROVIDER_TIMEOUT"),
        _one("timeout", "PROVIDER_TIMEOUT", "timeout", UNKNOWN) * 2,
    ),
    "no such address, twice": Case(
        TITLE_PAGE,
        lambda: [DNS, DNS],
        ("failed", "PROVIDER_UNREACHABLE"),
        _one("unreachable", "PROVIDER_UNREACHABLE", "dns", FREE) * 2,
    ),
    "a damaged answer, then good": Case(
        PAGE_1,
        lambda: [damaged(), answer(PAGES[0])],
        ("ok", None),
        [("unreachable", "PROVIDER_UNREACHABLE", "not_api", UNKNOWN), GOOD],
    ),
    "a fault at Claude's": Case(
        PAGE_1,
        lambda: [error(503, "api_error")],
        ("failed", "PROVIDER_SERVER_ERROR"),
        _one("provider_error", "PROVIDER_SERVER_ERROR", "server", UNKNOWN),
    ),
    "too many requests": Case(
        PAGE_2,
        lambda: [error(429, "rate_limit_error")],
        ("failed", "PROVIDER_RATE_LIMITED"),
        _one("provider_error", "PROVIDER_RATE_LIMITED", "rate_limited", FREE),
    ),
    "no credit left": Case(
        TITLE_PAGE,
        lambda: [error(400, "invalid_request_error", "Your credit balance is too low to access the API.")],
        ("failed", "PROVIDER_QUOTA_EXHAUSTED"),
        _one("provider_error", "PROVIDER_QUOTA_EXHAUSTED", "quota", FREE),
    ),
    "a key that Claude refuses, and that the answer repeats": Case(
        TITLE_PAGE,
        lambda: [error(401, "authentication_error", f"invalid x-api-key: {KEY}")],
        ("failed", "PROVIDER_AUTH"),
        _one("provider_error", "PROVIDER_AUTH", "auth", FREE),
    ),
    "a model that is gone": Case(
        PAGE_1,
        lambda: [error(404, "not_found_error")],
        ("failed", "PROVIDER_MODEL_UNAVAILABLE"),
        _one("provider_error", "PROVIDER_MODEL_UNAVAILABLE", "model", FREE),
    ),
    "a request that Claude refuses": Case(
        PAGE_1,
        lambda: [error(413, "request_too_large")],
        ("failed", "PROVIDER_REQUEST_REJECTED"),
        _one("provider_error", "PROVIDER_REQUEST_REJECTED", "rejected", FREE),
    ),
    "a photo that Claude refuses": Case(
        PAGE_2,
        lambda: [error(400, "invalid_request_error", "messages.0.content.1: image cannot be read")],
        ("failed", "PROVIDER_IMAGE_REJECTED"),
        _one("provider_error", "PROVIDER_IMAGE_REJECTED", "image", FREE),
    ),
    "an output cut off at its cap": Case(
        PAGE_1,
        lambda: [ok(json.dumps(PAGES[0], ensure_ascii=False)[:90], stop="max_tokens", model=MODEL)],
        ("failed", "OUTPUT_TRUNCATED"),
        _one("truncated", "OUTPUT_TRUNCATED", None, COST),
    ),
    "an output of another shape, twice": Case(
        TITLE_PAGE,
        lambda: [answer({"author": METADATA["author"]}), answer({"author": METADATA["author"]})],
        ("failed", "OUTPUT_INVALID"),
        _one("schema_invalid", "OUTPUT_INVALID", "schema", COST) * 2,
    ),
    "an empty output, twice": Case(
        PAGE_2,
        lambda: [ok(" ", model=MODEL), ok(" ", model=MODEL)],
        ("failed", "OUTPUT_EMPTY"),
        _one("empty", "OUTPUT_EMPTY", None, COST) * 2,
    ),
    "an answer that Claude refuses": Case(
        PAGE_1, lambda: [_refusal()], ("failed", "OUTPUT_REFUSED"), _one("refused", "OUTPUT_REFUSED", None, COST)
    ),
    "a page that turns in a loop": Case(
        PAGE_2, lambda: [answer(PAGES[1] | {"text": LOOP})], ("suspect", "OUTPUT_SUSPECT"), [GOOD]
    ),
    "a title page with nothing on it": Case(TITLE_PAGE, lambda: [answer(NOTHING)], ("ok", "RESULT_ALL_NULL"), [GOOD]),
}

FLAGS: dict[str | None, list[dict[str, str]]] = {
    "OUTPUT_SUSPECT": [{"name": "abstract_repetition", "field": "abstract"}],
    "RESULT_ALL_NULL": [{"name": "all_null_metadata", "field": "metadata"}],
}


def _price(row: dict[str, Any]) -> int | str | None:
    return UNKNOWN if row["unpriced"] else row["cost_micro_usd"]


@pytest.mark.parametrize("what", CASES)
def test_a_call_that_ends_in_any_way_is_told_by_its_part_and_kept_with_its_price(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, what: str
) -> None:
    case, places = CASES[what], {TITLE_PAGE: 0, PAGE_1: 1, PAGE_2: 2}
    at = places[case.label]
    said: list[str] = []

    async def scene(d: Desk) -> None:
        await d.puts(PLACES)
        begun = await d.clicks()
        await d.ended(1)
        seen = await d.sees()
        told = [(part["outcome"], part["code"]) for part in seen["parts"]]
        assert told.pop(at) == case.part
        assert told == [("ok", None)] * 2
        assert seen["parts"][at]["result"] is None or case.part[0] != "failed"
        read = [part["result"] for part in seen["parts"] if part["result"]]
        assert [flag for result in read for flag in result["flags"]] == FLAGS.get(case.part[1], [])
        # The abstract is one thing of two pages, so half of it is none (§2).
        assert (seen["state"], seen["code"]) == ("succeeded" if case.part[0] == "ok" else "partial", None)
        rows = await d.attempts(2 + len(case.attempts))
        mine = [row for row in rows if (row["page"] or 0) == at]
        assert [(row["outcome"], row["code"], row["failure"], _price(row)) for row in mine] == list(case.attempts)
        assert [row["attempt"] for row in mine] == list(range(1, len(mine) + 1))
        others = [row for row in rows if row not in mine]
        assert [(row["outcome"], row["cost_micro_usd"]) for row in others] == [("ok", COST)] * 2
        assert d.api.counts()[case.label] == len(mine)
        texts = [json.dumps(row, ensure_ascii=False) for row in rows]
        nothing_private_in(d, *texts, begun.headers["location"])
        assert KEY not in json.dumps(seen)  # the job's own answer has the texts, that is what it is for
        said.extend(d.private())

    log = at_the_desk(tmp_path, monkeypatch, scene, good() | {case.label: case.script()})
    attempts = [line["fields"] for line in lines(log) if line["event"] == "provider attempt"]
    assert len(attempts) == 2 + len(case.attempts)
    found = told_in(log, said)
    print(f"searched {len(lines(log))} log lines, {len(log):,} characters, for {len(said)} texts: {found}")
    assert found == []


def test_the_cases_are_all_there_are() -> None:
    """A code that a later step adds needs a case here; what ends a whole job is in test_reading_attempts.py."""
    assert {case.part[1] for case in CASES.values()} - {None} == {*Code, *ResultCode}
    outcomes = {attempt[0] for case in CASES.values() for attempt in case.attempts}
    assert outcomes == {*Outcome} - {Outcome.CANCELLED}


def test_an_attempts_row_says_what_was_asked_and_what_the_answer_said_of_itself(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    async def scene(d: Desk) -> None:
        await d.puts()
        await d.clicks()
        await d.ended(1)
        rows = await d.attempts(4)
        first, last = rows[0], rows[-1]
        duration, hashes = first.pop("duration_ms"), (first.pop("prompt_sha256"), first.pop("output_schema_sha256"))
        assert duration >= 0
        assert [len(one) for one in hashes] == [64, 64]
        assert first == {
            **{"id": first["id"], "user_id": 1, "job_id": 1, "component": "metadata", "page": None, "attempt": 1},
            **{"model": MODEL, "returned_model": MODEL, "effort": "low", "thinking": "adaptive", "max_tokens": 4000},
            **{"prompt": "metadata.v1", "output_schema": "MetadataV1", "ended_at": "2027-03-01T08:00:00Z"},
            **{"outcome": "ok", "code": None, "failure": None, "http_status": 200, "error_type": None},
            **{"error_code": None, "stop_reason": "end_turn", "refusal_category": None},
            **{"request_id": "req_synthetic_1", "workspace_id": "wrkspc_synthetic"},
            **{"service_tier": "standard", "inference_geo": "global", "input_tokens": 812, "output_tokens": 204},
            **{"thinking_tokens": None, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0},
            **{"cost_micro_usd": COST, "unpriced": 0},
        }
        asked = (last["component"], last["page"], last["prompt"], last["output_schema"])
        assert asked == ("abstract", 2, "abstract_page.v1", "AbstractPageV1")
        refused = rows[1]
        assert (refused["http_status"], refused["error_type"], refused["request_id"]) == (
            *(529, "overloaded_error", "req_synthetic_0"),
        )
        # The crop and the size of what was sent stand with the photos of the attempt's part.
        query = (
            "SELECT role, item_images.page, width, height, crop_box FROM provider_calls"
            " JOIN job_parts USING (job_id, component) JOIN job_part_images ON job_part_id = job_parts.id"
            " JOIN item_images ON item_images.id = image_id WHERE provider_calls.id = ?"
        )
        with d.database.reading() as connection:
            sent = connection.execute(query, (first["id"],)).fetchall()
        photos = d.items.item(1).photos[:2]
        assert sent == [(one.role, one.page, one.width, one.height, one.crop_box) for one in photos]

    script = good() | {PAGE_1: [error(529, "overloaded_error"), answer(PAGES[0])]}
    at_the_desk(tmp_path, monkeypatch, scene, script)


def test_a_fault_of_this_program_in_one_call_ends_the_job_and_what_was_read_stays(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Something that the classifier does not know (§4.6) is a fault: told by its type and its place, never its text.
    That one attempt has no row, since nobody can say how it ended; the one that it cuts off has."""
    waits = all_wait()[PAGE_2]

    async def scene(d: Desk) -> None:
        async def fails(_: httpx2.Request) -> httpx2.Response:
            await waits.asked.wait()
            while table(d.database, "job_parts")[0]["outcome"] is None:  # the metadata is stored by then
                await d.turns()
            raise RuntimeError(METADATA["author"])

        d.api.routes |= {PAGE_1: [fails], PAGE_2: [waits]}
        await d.puts()
        await d.clicks()
        await d.ended(1)
        cut = ("failed", "INTERNAL")
        assert d.job(1) == ("partial", "INTERNAL", [("ok", None), cut, cut])
        rows = await d.attempts(2)
        assert [(row["page"], row["outcome"], _price(row)) for row in rows] == [
            (None, "ok", COST),
            (2, "cancelled", UNKNOWN),
        ]

    log = at_the_desk(tmp_path, monkeypatch, scene, good())
    [line] = [line for line in lines(log) if line["level"] == "ERROR"]
    assert (line["event"], line["fields"]["job"]) == ("a job failed by a fault of this program", 1)
    assert told_in(log, [METADATA["author"]]) == []
