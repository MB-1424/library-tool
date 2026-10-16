"""Unit tests for core.extraction._validate_and_fill.

Tests the REAL behavior as currently implemented (post-Step-18):
  - the output always contains exactly the 8 schema keys (config.EXPECTED_FIELDS)
    PLUS the vestigial `year_converted` flag,
  - missing keys default to None, extra keys are dropped, blank strings -> None,
  - `year` is kept as the LITERAL printed string (NOT converted to a Hijri int),
  - `language` is DERIVED from the title's script (Step 19), falling back to
    normalising the model's own value only when the title has no letters, and
  - non-dict input raises the catchable ExtractionError.

Pure-function tests — no model call, no network.
"""

import pytest

import config
from core.extraction import ExtractionError, _validate_and_fill

EXPECTED = set(config.EXPECTED_FIELDS)  # the 8 bibliographic schema keys


def test_returns_exactly_eight_keys_plus_year_converted():
    # Even an empty object yields all 8 keys (None) + the year_converted flag.
    result = _validate_and_fill({})
    assert set(result.keys()) == EXPECTED | {"year_converted"}
    for key in config.EXPECTED_FIELDS:
        assert result[key] is None
    assert result["year_converted"] is False


def test_missing_keys_become_none():
    result = _validate_and_fill({"title": "Some Title"})
    assert result["title"] == "Some Title"
    assert result["author"] is None
    assert result["supervisor"] is None
    assert result["year"] is None
    assert result["college"] is None
    assert result["department"] is None
    assert result["abstract"] is None
    # language is the one exception to "missing key -> None": Step 19 DERIVES it
    # from the title's script (not from a model "language" key), so the English
    # title "Some Title" yields "english" even though no language key was supplied.
    assert result["language"] == "english"


def test_extra_keys_are_dropped():
    result = _validate_and_fill({"title": "T", "bogus": "x", "dewey": "123"})
    assert "bogus" not in result
    assert "dewey" not in result
    assert set(result.keys()) == EXPECTED | {"year_converted"}


def test_blank_strings_become_none():
    result = _validate_and_fill(
        {"title": "   ", "supervisor": "", "abstract": "\n\t "}
    )
    assert result["title"] is None
    assert result["supervisor"] is None
    assert result["abstract"] is None


def test_year_kept_as_literal_arabic_string():
    # The headline Step-18 behavior: the year is stored verbatim.
    result = _validate_and_fill({"year": "١٤٤٣ه - ٢٠٢٢م"})
    assert result["year"] == "١٤٤٣ه - ٢٠٢٢م"
    assert isinstance(result["year"], str)


def test_year_gregorian_string_not_converted_to_hijri():
    # Old behavior converted "2022" to a Hijri int; new behavior keeps it verbatim.
    result = _validate_and_fill({"year": "2022"})
    assert result["year"] == "2022"
    assert isinstance(result["year"], str)


def test_year_numeric_input_becomes_trimmed_string():
    # A bare number from the model is coerced to a string, not kept as an int.
    result = _validate_and_fill({"year": 2022})
    assert result["year"] == "2022"
    assert isinstance(result["year"], str)


def test_year_whitespace_is_trimmed():
    result = _validate_and_fill({"year": "  ١٤٤٠ ه / ٢٠١٨ م  "})
    assert result["year"] == "١٤٤٠ ه / ٢٠١٨ م"


@pytest.mark.parametrize("year_value", ["2022", "١٤٤٣ه", None, 1443])
def test_year_converted_flag_is_always_false(year_value):
    result = _validate_and_fill({"year": year_value})
    assert result["year_converted"] is False


def test_language_is_normalised():
    # No title is supplied here, so derivation (Step 19) returns None and the code
    # falls back to normalising the model's own "language" value — the path tested.
    assert _validate_and_fill({"language": "Arabic"})["language"] == "arabic"
    assert _validate_and_fill({"language": "English"})["language"] == "english"


@pytest.mark.parametrize("bad", [None, [1, 2, 3], "a string", 42, 3.14])
def test_non_dict_input_raises_extraction_error(bad):
    with pytest.raises(ExtractionError):
        _validate_and_fill(bad)
