"""The live smoke's offline parts (S-11 round 3): the plan as [DOC r29] prepared it, each planned request through the
contract, the printed lines (lengths, never a value), the result file (every value, in the gitignored folder), each
expectation of AC-8 and the key search. The calls run only by hand (scripts/smoke.py), never in pytest or CI (R-19);
synthetic values, and keys built at runtime (R-10, R-11)."""

import io
import json
from datetime import UTC, datetime

import pytest
from PIL import Image

from libtool.extraction.compose import AbstractResult, MetadataResult
from libtool.extraction.flags import Flag, FlagName
from libtool.extraction.prompts import load_prompt
from libtool.extraction.schemas import AbstractPageV1, MetadataV1
from libtool.extraction.service import AbstractOutcome, CallRecord, ItemResult, MetadataOutcome, PageOutcome
from libtool.extraction.validators import validate_metadata, validate_page
from libtool.provider.adapter import Attempt
from libtool.provider.client import output_schema
from libtool.provider.contract import build_arguments
from libtool.provider.types import CallRequest, Classification, Code, ImagePart, Outcome, Usage
from libtool.settings import load_settings
from scripts.smoke import BACKEND, MODELS, PHOTOS, REPO, document, extraction_for, holds_none, report, result_path

SETTINGS = load_settings(BACKEND / "settings.toml", None, {})
SONNET = MODELS[0]
# Synthetic values (R-10), each distinct, so any one found in the printed lines is a leak.
TITLE = "عنوان تجريبي للفحص"
AUTHOR = "اسم الطالب التجريبي"
SUPERVISOR = "اسم المشرف التجريبي"
DATE = "١٥ شعبان ١٤٤٥هـ"
YEAR = "١٤٤٥هـ"
COLLEGE = "كلية الفحص التجريبية"
DEPARTMENT = "قسم الفحص التجريبي"
HEADER = "رأس الصفحة التجريبي"
TEXT = " ".join(f"نصتجريبي{i}" for i in range(30))
KEYWORDS = "مفتاحتجريبي، آخرتجريبي"
VALUES = (TITLE, AUTHOR, SUPERVISOR, DATE, YEAR, COLLEGE, DEPARTMENT, HEADER, TEXT, KEYWORDS)
REQUEST_ID = "req_" + "a" * 24
WORKSPACE_ID = "wrkspc_" + "b" * 24


def _attempt(
    returned: str = SONNET,
    *,
    outcome: Outcome = Outcome.OK,
    request_id: str | None = REQUEST_ID,
    cache_read: int | None = 0,
    tier: str | None = "standard",
    usage: bool = True,
) -> Attempt:
    counts = Usage(11_000, 1_500, 0, cache_read, tier, "global") if usage else None
    code = None if outcome is Outcome.OK else Code.PROVIDER_SERVER_ERROR
    kind = Classification(outcome, code, transient=False, http_status=200)
    return Attempt(1, kind, 12.5, request_id, WORKSPACE_ID, returned, counts, 37_000 if usage else None)


def _call(label: str, attempt: Attempt) -> CallRecord:
    prompt, schema = ("metadata.v0", "MetadataV1") if label == "metadata" else ("abstract_page.v0", "AbstractPageV1")
    cost, model = attempt.cost_micro_usd or 0, attempt.returned_model
    return CallRecord(
        label, SONNET, model, "low", "adaptive", 16_000, prompt, "0" * 64, schema, "1" * 64, (), (attempt,), cost
    )


def _result(metadata_attempt: Attempt | None = None) -> ItemResult:
    parts = validate_metadata(
        {
            "title_main": TITLE,
            "author": AUTHOR,
            "supervisors": [SUPERVISOR],
            "date_printed": DATE,
            "college_forms": [COLLEGE],
            "department_forms": [DEPARTMENT],
        }
    )
    composed = MetadataResult(TITLE, AUTHOR, (SUPERVISOR,), YEAR, COLLEGE, DEPARTMENT, "arabic", 1, ())
    metadata = MetadataOutcome("ok", None, parts, composed, _call("metadata", metadata_attempt or _attempt()))
    page = validate_page({"page_status": "transcribed", "header": HEADER, "text": TEXT, "keywords": KEYWORDS})
    flags = (Flag(FlagName.TWO_LANGUAGES_ON_PAGE, "abstract", 0),)
    pages = (PageOutcome(0, "ok", None, page, flags, _call("abstract page 0", _attempt())),)
    return ItemResult(metadata, AbstractOutcome("ok", pages, AbstractResult(TEXT, KEYWORDS, (0,), (), ())))


def test_the_plan_is_the_one_prepared() -> None:
    # [DOC r29]: item04's title page, cover and first abstract page; both models; effort low, adaptive, 16,000.
    assert MODELS == ("claude-sonnet-5-5", "claude-opus-5-5")
    assert [(name, role.value) for name, role in PHOTOS] == [
        ("inner.jpg", "title_page"),
        ("cover.jpg", "cover"),
        ("abstract1.jpg", "abstract_page"),
    ]
    committed = SETTINGS.extraction
    for model in MODELS:
        planned = extraction_for(committed, model)
        for component in (planned.metadata, planned.abstract):
            assert (component.model, component.effort, component.thinking, component.max_tokens) == (
                model,
                "low",
                "adaptive",
                16_000,
            )
        assert (planned.language_deciding_share, planned.flags) == (committed.language_deciding_share, committed.flags)
        assert model in SETTINGS.provider.prices.models  # priced, so the adapter never refuses it


def test_each_planned_request_passes_the_contract() -> None:
    buffer = io.BytesIO()
    Image.new("RGB", (64, 96), "white").save(buffer, format="JPEG")
    for model in MODELS:
        component = extraction_for(SETTINGS.extraction, model).metadata
        for prompt, schema in ((load_prompt("metadata"), MetadataV1), (load_prompt("abstract_page"), AbstractPageV1)):
            image = ImagePart("Title page", buffer.getvalue())
            request = CallRequest(
                model, component.max_tokens, component.effort, component.thinking, (image,), prompt.text, schema
            )
            arguments = build_arguments(request, json_schema=output_schema)
            effort = arguments["output_config"]["effort"]  # type: ignore[index]
            assert (arguments["model"], arguments["max_tokens"], effort) == (model, 16_000, "low")
            assert arguments["thinking"] == {"type": "adaptive"}


def test_no_value_is_printed_and_every_value_is_in_the_file() -> None:
    runs = [(model, _result()) for model in MODELS]
    lines, passed = report(runs)
    printed = "\n".join(lines)
    assert passed
    assert [value for value in VALUES if value in printed] == []
    assert f"title {len(TITLE)}, author {len(AUTHOR)}, supervisors [{len(SUPERVISOR)}], year {len(YEAR)}" in printed
    assert f"header {len(HEADER)}, text {len(TEXT)}, keywords {len(KEYWORDS)}" in printed
    assert "two_languages_on_page (abstract, page 0)" in printed
    assert "req_… (28 characters)" in printed
    assert REQUEST_ID not in printed and WORKSPACE_ID not in printed
    assert lines[-1] == "total: 4 calls, 4 attempts, cost 148,000 micro-USD ($0.148000)"
    text = json.dumps(document(runs, [], datetime(2026, 11, 13, tzinfo=UTC)), ensure_ascii=False)
    assert [value for value in VALUES if value not in text] == []
    assert REQUEST_ID in text  # the file keeps whole ids; only the printed lines mask them


@pytest.mark.parametrize(
    "attempt",
    [
        _attempt(cache_read=5),
        _attempt(cache_read=None),  # a count the API left out is not 0
        _attempt(tier="priority"),
        _attempt(outcome=Outcome.PROVIDER_ERROR),
        _attempt(request_id=None),
        _attempt(MODELS[1]),  # a model other than the one asked
        _attempt(usage=False),
    ],
    ids=["cache read", "cache count missing", "tier", "failed", "no request id", "another model", "no usage"],
)
def test_each_expectation_of_ac_8_is_checked(attempt: Attempt) -> None:
    assert report([(SONNET, _result())])[1] is True
    assert report([(SONNET, _result(attempt))])[1] is False


def test_a_missing_component_fails_the_expectations() -> None:
    result = _result()
    assert report([(SONNET, ItemResult(result.metadata, None))])[1] is False


def test_the_result_file_goes_to_the_gitignored_folder() -> None:
    path = result_path(datetime(2026, 11, 13, 20, 15, 30, tzinfo=UTC))
    assert path == REPO / "eval" / "local" / "smoke" / "smoke-20261113T201530Z.json"
    assert "eval/local/" in (REPO / ".gitignore").read_text(encoding="utf-8").splitlines()


def test_the_key_search_covers_the_lines_the_log_and_the_file() -> None:
    key = "-".join(["sk", "ant", "test", "z" * 24])
    assert holds_none(["a line"], "a log line", "{}", key)
    assert not holds_none([f"a line with {key}"], "", "{}", key)
    assert not holds_none([], f"a log line with {key}", "{}", key)
    assert not holds_none([], "", json.dumps({"value": key}), key)
    assert not holds_none([], "", "-".join(["sk", "x" * 24]), key)  # any sk- key, not only the loaded one
