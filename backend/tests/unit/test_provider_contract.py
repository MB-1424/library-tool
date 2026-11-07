"""The request contract (S-10 AC-3, unit part): the SDK's arguments field by field as CLAUDE_V3.md 4.5 states them, for
each call shape, every banned field absent, and every malformed request refused before any call (D-32). Synthetic
images, texts and schemas only (R-10); the schema function stands in for the client's `output_schema`, so no SDK
import here (R-24)."""

import base64
import io
from dataclasses import replace
from typing import Any

import pytest
from PIL import Image
from pydantic import BaseModel

from libtool.provider.contract import ContractError, build_arguments
from libtool.provider.types import CallRequest, ImagePart


class SyntheticOutput(BaseModel):
    word: str | None


def _jpeg(width: int = 56, height: int = 28) -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (width, height), (240, 240, 240)).save(buffer, format="JPEG", quality=90)
    return buffer.getvalue()


JPEG_A, JPEG_B = _jpeg(), _jpeg(28, 56)
ONE = CallRequest(
    model="claude-sonnet-5-5",
    max_tokens=16_000,
    effort="medium",
    thinking="adaptive",
    images=(ImagePart("Image 1: the title page", JPEG_A),),
    instruction="Return the synthetic word.",
    output_format=SyntheticOutput,
)
TWO = replace(
    ONE,
    model="claude-opus-5-5",
    effort="low",
    images=(ImagePart("Image 1: the title page", JPEG_A), ImagePart("Image 2: the cover", JPEG_B)),
)
BETWEEN_TOOLS = replace(ONE, thinking="between_tools", effort="high")


def _schema(model: type[BaseModel]) -> dict[str, object]:
    return {"synthetic schema of": model.__name__}


def _build(call: CallRequest) -> dict[str, object]:
    return build_arguments(call, json_schema=_schema)


def _output_config(effort: str) -> dict[str, object]:
    return {"effort": effort, "format": {"type": "json_schema", "schema": {"synthetic schema of": "SyntheticOutput"}}}


BANNED = {
    "temperature",
    "top_p",
    "top_k",
    "system",
    "tools",
    "tool_choice",
    "cache_control",
    "fallbacks",
    "stop_sequences",
    "metadata",
    "speed",
    "stream",
    "output_format",
    "extra_body",
}  # `output_format` is `parse`'s argument, which `create` does not take; nothing goes through `extra_body`


def _image_block(jpeg: bytes) -> dict[str, object]:
    return {
        "type": "image",
        "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.b64encode(jpeg).decode("ascii")},
        "transformations": {"oversized_image": "error"},
    }


def _keys(value: object) -> set[str]:
    """Every key at any depth of the arguments."""
    if isinstance(value, dict):
        return set(value) | {key for item in value.values() for key in _keys(item)}
    if isinstance(value, list):
        return {key for item in value for key in _keys(item)}
    return set()


def test_one_image_field_by_field() -> None:
    arguments = _build(ONE)
    assert set(arguments) == {
        "model",
        "max_tokens",
        "messages",
        "output_config",
        "thinking",
        "service_tier",
        "inference_geo",
    }
    assert arguments["model"] == "claude-sonnet-5-5"
    assert arguments["max_tokens"] == 16_000
    assert arguments["output_config"] == _output_config("medium")
    assert arguments["thinking"] == {"type": "adaptive"}
    assert arguments["service_tier"] == "standard_only"
    assert arguments["inference_geo"] == "global"  # `create`'s own parameter (decision 3 (b) of [DOC r25])
    assert arguments["messages"] == [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Image 1: the title page"},
                _image_block(JPEG_A),
                {"type": "text", "text": "Return the synthetic word."},
            ],
        }
    ]


def test_two_images_each_after_its_label_and_the_instruction_last() -> None:
    arguments = _build(TWO)
    assert (arguments["model"], arguments["output_config"]) == ("claude-opus-5-5", _output_config("low"))
    assert arguments["messages"] == [
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "Image 1: the title page"},
                _image_block(JPEG_A),
                {"type": "text", "text": "Image 2: the cover"},
                _image_block(JPEG_B),
                {"type": "text", "text": "Return the synthetic word."},
            ],
        }
    ]


def test_sonnets_between_tools_thinking() -> None:
    arguments = _build(BETWEEN_TOOLS)
    assert arguments["thinking"] == {"type": "between_tools"}
    assert arguments["output_config"] == _output_config("high")


def test_the_schema_comes_from_the_function_given_and_only_after_the_checks() -> None:
    asked: list[type[BaseModel]] = []

    def schema(model: type[BaseModel]) -> dict[str, object]:
        asked.append(model)
        return {"type": "object"}

    with pytest.raises(ContractError):
        build_arguments(_fields(model="claude sonnet"), json_schema=schema)
    assert asked == []
    arguments = build_arguments(ONE, json_schema=schema)
    assert asked == [SyntheticOutput]
    assert arguments["output_config"] == {
        "effort": "medium",
        "format": {"type": "json_schema", "schema": {"type": "object"}},
    }


@pytest.mark.parametrize("call", [ONE, TWO, BETWEEN_TOOLS], ids=["one image", "two images", "between_tools"])
def test_no_banned_field_and_no_prefill_in_any_shape(call: CallRequest) -> None:
    arguments = _build(call)
    assert _keys(arguments) & BANNED == set()
    messages = arguments["messages"]
    assert isinstance(messages, list)
    assert [message["role"] for message in messages] == ["user"]  # one user turn: no assistant prefill


def test_the_image_data_is_the_jpeg_exactly() -> None:
    messages = _build(ONE)["messages"]
    assert isinstance(messages, list)
    image = messages[0]["content"][1]
    assert base64.b64decode(image["source"]["data"]) == JPEG_A


def _fields(**changes: Any) -> CallRequest:
    return replace(ONE, **changes)


@pytest.mark.parametrize(
    ("call", "expected"),
    [
        (_fields(model="claude sonnet"), "the model must be an exact model id"),
        (_fields(model="Claude-Sonnet-5-5"), "the model must be an exact model id"),
        (_fields(model=""), "the model must be an exact model id"),
        (_fields(max_tokens=0), "max_tokens must be a whole number from 1 to 21333"),
        (_fields(max_tokens=21_334), "max_tokens must be a whole number from 1 to 21333"),
        (_fields(max_tokens=True), "max_tokens must be a whole number"),
        (_fields(max_tokens=16_000.0), "max_tokens must be a whole number"),
        (_fields(effort="minimal"), "the effort must be one of"),
        (_fields(thinking="disabled"), "the thinking mode must be adaptive or between_tools"),
        (_fields(thinking="enabled"), "the thinking mode must be adaptive or between_tools"),
        (_fields(model="claude-opus-5-5", thinking="between_tools"), "between_tools thinking is for a Sonnet model"),
        (_fields(thinking="between_tools", effort="xhigh"), "between_tools thinking is for a Sonnet model"),
        (_fields(thinking="between_tools", effort="max"), "between_tools thinking is for a Sonnet model"),
        (_fields(output_format=dict), "output_format must be a Pydantic model class"),
        (_fields(output_format=SyntheticOutput(word=None)), "output_format must be a Pydantic model class"),
        (_fields(images=()), "a call carries 1 to 20 images"),
        (_fields(images=(ImagePart("Image", JPEG_A),) * 21), "a call carries 1 to 20 images"),
        (_fields(images=(ImagePart("  ", JPEG_A),)), "every image needs a text label"),
        (_fields(images=(ImagePart("Image 1", b"\x89PNG\r\n\x1a\n"),)), "every image must be a JPEG"),
        (_fields(images=(ImagePart("Image 1", b""),)), "every image must be a JPEG"),
        (_fields(instruction=" \n"), "the instruction must not be blank"),
    ],
    ids=[
        "a model name with a space",
        "a model name in capitals",
        "no model",
        "max_tokens of zero",
        "max_tokens past the non-streaming ceiling",
        "max_tokens as a bool",
        "max_tokens as a float",
        "an unknown effort",
        "thinking disabled",
        "thinking enabled",
        "between_tools on Opus",
        "between_tools at xhigh",
        "between_tools at max",
        "a dict class for the schema",
        "a model instance for the schema",
        "no image",
        "21 images",
        "a blank label",
        "a PNG",
        "no bytes",
        "a blank instruction",
    ],
)
def test_a_malformed_request_is_refused_before_any_call(call: CallRequest, expected: str) -> None:
    with pytest.raises(ContractError, match=expected):
        _build(call)


def test_image_size_limits_count_base64_as_the_api_does() -> None:
    # 7,500,000 bytes are exactly 10,000,000 base64 characters, the most one image may hold; one byte more is refused.
    at_limit = b"\xff\xd8\xff" + bytes(7_500_000 - 3)
    _build(_fields(images=(ImagePart("Image 1", at_limit),)))
    with pytest.raises(ContractError, match="an image is over 10,000,000 bytes as base64"):
        _build(_fields(images=(ImagePart("Image 1", at_limit + b"\x00"),)))
    with pytest.raises(ContractError, match="the images are over 30,000,000 bytes as base64 together"):
        _build(_fields(images=(ImagePart("Image", at_limit),) * 4))
