# Ported from V2 tests/test_validate_and_fill.py at v2-final (4b243bb) in S-08 (R-25): 13 of its 18 test items
# adapted to MetadataV1 (the V3 function name and keys, no year_converted or abstract key, TypeError instead of V2's
# ExtractionError); test_year_converted_flag_is_always_false (4 items, NC-22) and test_language_is_normalised (1,
# K-60) are dropped. The tests after them are new.
"""Unit tests for libtool/extraction/validators.py: validate_metadata.

The result always holds exactly MetadataV1's 8 keys plus the derived `language` (CLAUDE_V3 §2, §4.4): missing keys
become None, extra keys are dropped, blank strings become None, `year` stays the LITERAL printed string, `language`
comes from §2's binary rule and never from a model value, and a non-dict input raises TypeError.

Pure-function tests — no model call, no network.
"""

import pytest

from libtool.extraction.validators import METADATA_KEYS, validate_metadata

EXPECTED = set(METADATA_KEYS)  # MetadataV1's 8 keys


def test_returns_exactly_eight_keys_plus_language() -> None:
    # Even an empty object yields all 8 keys (None) + the derived language (None: nothing to judge).
    result = validate_metadata({})
    assert set(result.keys()) == EXPECTED | {"language"}
    for key in METADATA_KEYS:
        assert result[key] is None
    assert result["language"] is None


def test_missing_keys_become_none() -> None:
    result = validate_metadata({"title_main": "Some Title"})
    assert result["title_main"] == "Some Title"
    assert result["title_subtitle"] is None
    assert result["title_parallel"] is None
    assert result["author"] is None
    assert result["supervisor"] is None
    assert result["year"] is None
    assert result["college"] is None
    assert result["department"] is None
    # language is the one exception to "missing key -> None": §2 DERIVES it
    # from title_main's script (never from a model "language" key), so the English
    # title "Some Title" yields "english" even though no language key was supplied.
    assert result["language"] == "english"


def test_extra_keys_are_dropped() -> None:
    result = validate_metadata({"title_main": "T", "bogus": "x", "dewey": "123"})
    assert "bogus" not in result
    assert "dewey" not in result
    assert set(result.keys()) == EXPECTED | {"language"}


def test_blank_strings_become_none() -> None:
    result = validate_metadata({"title_main": "   ", "supervisor": "", "department": "\n\t "})
    assert result["title_main"] is None
    assert result["supervisor"] is None
    assert result["department"] is None


def test_year_kept_as_literal_arabic_string() -> None:
    # The headline Step-18 behavior: the year is stored verbatim.
    result = validate_metadata({"year": "١٤٤٣ه - ٢٠٢٢م"})
    assert result["year"] == "١٤٤٣ه - ٢٠٢٢م"
    assert isinstance(result["year"], str)


def test_year_gregorian_string_not_converted_to_hijri() -> None:
    # Old behavior converted "2022" to a Hijri int; new behavior keeps it verbatim.
    result = validate_metadata({"year": "2022"})
    assert result["year"] == "2022"
    assert isinstance(result["year"], str)


def test_year_numeric_input_becomes_trimmed_string() -> None:
    # A bare number from the model is coerced to a string, not kept as an int.
    result = validate_metadata({"year": 2022})
    assert result["year"] == "2022"
    assert isinstance(result["year"], str)


def test_year_whitespace_is_trimmed() -> None:
    result = validate_metadata({"year": "  ١٤٤٠ ه / ٢٠١٨ م  "})
    assert result["year"] == "١٤٤٠ ه / ٢٠١٨ م"


@pytest.mark.parametrize("bad", [None, [1, 2, 3], "a string", 42, 3.14])
def test_non_dict_input_raises_type_error(bad: object) -> None:
    with pytest.raises(TypeError):
        validate_metadata(bad)


# ---------------------------------------------------------------------------
# New in S-08: the language follows §2, V2's keys are gone, MetadataV1's key list
# ---------------------------------------------------------------------------
def test_language_follows_section_2() -> None:
    # The title decides first; college and department only when it does not; otherwise None for the reviewer.
    assert validate_metadata({"title_main": "Deep Learning", "college": "كلية العلوم"})["language"] == "english"
    assert validate_metadata({"title_main": "١٤٤٣", "college": "كلية العلوم"})["language"] == "arabic"
    assert validate_metadata({"title_main": "١٤٤٣"})["language"] is None


def test_v2_keys_and_the_model_language_are_ignored() -> None:
    result = validate_metadata({"title": "T", "abstract": "A", "year_converted": True, "language": "mixed"})
    assert not {"title", "abstract", "year_converted"} & set(result)
    assert result["language"] is None  # derived from title_main alone, never read from the model (K-60)


def test_metadata_keys_follow_the_schema_order() -> None:
    # S-11 tests its MetadataV1 against this list (K-70); short fields come first in the schema (§4.4).
    assert METADATA_KEYS == (
        "title_main",
        "title_subtitle",
        "title_parallel",
        "author",
        "supervisor",
        "year",
        "college",
        "department",
    )
