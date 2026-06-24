"""Unit tests for core.extraction._parse_model_json.

Tests the REAL behavior of the defensive JSON parser as currently implemented:
  1. strip a leading/trailing markdown fence (```json ... ``` or ``` ... ```),
  2. try json.loads on the cleaned text,
  3. on failure, slice the outermost {...} substring and try again,
  4. if nothing parses, raise the clear, catchable ExtractionError.

These are pure-function tests — no model call, no network.
"""

import pytest

from core.extraction import ExtractionError, _parse_model_json


def test_clean_valid_json_object_parses():
    # A plain, already-valid JSON object parses straight through.
    raw = '{"title": "Some Title", "year": "2022"}'
    assert _parse_model_json(raw) == {"title": "Some Title", "year": "2022"}


def test_json_fence_is_stripped_and_parsed():
    # The model often wraps output in a ```json ... ``` fence.
    raw = "```json\n{\"a\": 1, \"b\": 2}\n```"
    assert _parse_model_json(raw) == {"a": 1, "b": 2}


def test_bare_fence_is_stripped_and_parsed():
    # A bare ``` ... ``` fence (no language tag) is also handled.
    raw = "```\n{\"a\": 1}\n```"
    assert _parse_model_json(raw) == {"a": 1}


def test_prose_before_and_after_object_is_sliced_out():
    # Stray preamble/epilogue around the object: the direct parse fails, so the
    # parser slices from the first '{' to the last '}' and parses that.
    raw = 'Sure, here is the JSON you asked for: {"a": 1, "b": 2} hope this helps!'
    assert _parse_model_json(raw) == {"a": 1, "b": 2}


def test_prose_before_object_only_is_sliced_out():
    raw = 'Result:\n{"title": "x"}'
    assert _parse_model_json(raw) == {"title": "x"}


def test_malformed_json_raises_extraction_error():
    # Braces are present but the contents are not valid JSON -> the slice attempt
    # also fails -> a clear, catchable ExtractionError is raised (not a crash).
    with pytest.raises(ExtractionError):
        _parse_model_json('{"a": }')


def test_no_json_object_at_all_raises_extraction_error():
    # No '{' ... '}' to slice -> ExtractionError.
    with pytest.raises(ExtractionError):
        _parse_model_json('there is no json here at all')


def test_empty_string_raises_extraction_error():
    with pytest.raises(ExtractionError):
        _parse_model_json('')
