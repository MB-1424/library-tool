"""MetadataV1 and AbstractPageV1 (S-11 AC-2): the keys, and the schema the client sends (`output_schema`, the SDK's
`transform_schema`) within the structured-outputs limits (Anthropic's page, read 2026-11-13: every property required,
no extra keys, no numeric or length constraint, `minItems` only 0 or 1, at most 16 union-typed parameters);
`page_status` compared case-insensitively (Q4 (a) of [DOC r28]; I-51); and both schemas as S-14 froze them (AC-13)."""

import hashlib
import json
from collections.abc import Iterator

import pydantic
import pytest

from libtool.extraction.schemas import AbstractPageV1, MetadataV1
from libtool.extraction.validators import METADATA_KEYS, PAGE_KEYS
from libtool.provider.client import output_schema

# Keywords the API refuses or the SDK would move into a description (numeric, string-length and array constraints).
UNSUPPORTED = {"minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf", "minLength", "maxLength"}
UNSUPPORTED |= {"maxItems", "uniqueItems", "pattern", "format"}
PAGE = {"page_status": "transcribed", "header": None, "text": "Synthetic text.", "keywords": None}
# v1 as S-14 froze it: the SHA-256 of each schema as sent, the one every call of S-37's run and of S-14's A/B recorded.
# An SDK that sends another schema for the same model fails here too: a new version, measured again (R-21).
FROZEN: dict[type[pydantic.BaseModel], str] = {
    MetadataV1: "4f41161b84da420dc827f74efb7ecf35fcc5a37da62385edddd22296312119db",
    AbstractPageV1: "5451451f0a0f4ef2ce8d7bbd2cba92aac8f8681166f9d76f10aba0e5728368e6",
}


def _nodes(node: object) -> Iterator[dict[str, object]]:
    if isinstance(node, dict):
        yield node
        for value in node.values():
            yield from _nodes(value)
    elif isinstance(node, list):
        for value in node:
            yield from _nodes(value)


def _is_union(node: dict[str, object]) -> bool:
    return "anyOf" in node or isinstance(node.get("type"), list)


def test_the_keys_are_the_validators_lists() -> None:
    assert tuple(MetadataV1.model_fields) == METADATA_KEYS  # K-70
    assert tuple(AbstractPageV1.model_fields) == PAGE_KEYS


@pytest.mark.parametrize(("model", "unions"), [(MetadataV1, 6), (AbstractPageV1, 3)])
def test_the_schema_sent_stays_within_the_limits(model: type[pydantic.BaseModel], unions: int) -> None:
    schema = output_schema(model)
    properties = schema["properties"]
    assert isinstance(properties, dict)
    assert schema["type"] == "object"
    assert schema["additionalProperties"] is False
    # Every property required and in the model's order, so the output keeps that order (no optional parameters).
    assert schema["required"] == list(properties) == list(model.model_fields)
    assert sum(1 for prop in properties.values() if _is_union(prop)) == unions
    for node in _nodes(schema):
        assert not UNSUPPORTED & node.keys()
        assert node.get("minItems", 0) in (0, 1)
        if node.get("type") == "object":
            assert node.get("additionalProperties") is False
    # No field asks for reasoning, which can draw a reasoning_extraction refusal (F15 of [S-36 FINDINGS]).
    assert not any("reason" in str(prop.get("description", "")).casefold() for prop in properties.values())


@pytest.mark.parametrize("model", FROZEN)
def test_the_schema_sent_is_the_frozen_v1(model: type[pydantic.BaseModel]) -> None:
    canonical = json.dumps(output_schema(model), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    assert hashlib.sha256(canonical.encode("utf-8")).hexdigest() == FROZEN[model]


def test_page_status_is_an_enum_of_three() -> None:
    status = output_schema(AbstractPageV1)["properties"]
    assert isinstance(status, dict)
    assert status["page_status"]["enum"] == ["transcribed", "partly_illegible", "no_text"]


@pytest.mark.parametrize(
    "sent", ["transcribed", "Transcribed", "TRANSCRIBED", "Partly_Illegible", "No_Text", "NO_TEXT"]
)
def test_page_status_in_any_letter_case_is_accepted(sent: str) -> None:
    page = AbstractPageV1.model_validate_json(json.dumps(PAGE | {"page_status": sent}))
    assert page.page_status == sent.casefold()


@pytest.mark.parametrize("sent", ["complete", "transcribed ", "no text", "", "illegible", 1, None])
def test_an_unknown_page_status_is_refused(sent: object) -> None:
    with pytest.raises(pydantic.ValidationError):
        AbstractPageV1.model_validate_json(json.dumps(PAGE | {"page_status": sent}))


def test_every_key_is_required_and_no_other_is_allowed() -> None:
    metadata = dict.fromkeys(METADATA_KEYS) | {"supervisors": [], "college_forms": [], "department_forms": []}
    assert MetadataV1.model_validate_json(json.dumps(metadata)).supervisors == []
    for key in METADATA_KEYS:
        with pytest.raises(pydantic.ValidationError):
            MetadataV1.model_validate_json(json.dumps({k: v for k, v in metadata.items() if k != key}))
    with pytest.raises(pydantic.ValidationError):
        MetadataV1.model_validate_json(json.dumps(metadata | {"classification": None}))  # I-53: never extracted
    with pytest.raises(pydantic.ValidationError):
        MetadataV1.model_validate_json(json.dumps(metadata | {"supervisors": None}))  # a list, empty when none
    with pytest.raises(pydantic.ValidationError):
        AbstractPageV1.model_validate_json(json.dumps(PAGE | {"language": "arabic"}))
