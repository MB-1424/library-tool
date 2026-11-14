# Ported from V2 tests/test_validate_and_fill.py at v2-final (4b243bb) in S-08 (R-25): 13 of its 18 test items
# adapted to MetadataV1 (the V3 function name and keys, no year_converted or abstract key, TypeError instead of V2's
# ExtractionError); test_year_converted_flag_is_always_false (4 items, NC-22) and test_language_is_normalised (1,
# K-60) are dropped. S-11 adapts them again to MetadataV1's draft v1 (field-contract@v1, CLAUDE_V3 §2): `supervisors`,
# `college_forms` and `department_forms` are lists, `date_printed` takes `year`'s place (Q6 of [DOC r28]: code keeps
# the year), `title_separator` is new, and the language moved to the compositions (test_extraction_compose.py). The
# tests after them are new.
"""Unit tests for libtool/extraction/validators.py: validate_metadata and validate_page.

The result always holds exactly MetadataV1's 9 keys (CLAUDE_V3 §4.4): missing keys become None or an empty list, extra
keys are dropped, blank strings become None, list entries are trimmed with blank ones dropped and their order kept,
the date stays the LITERAL printed string, the separator is kept verbatim, nothing is derived here, and a non-dict input
raises TypeError. No value is ever edited beyond that (R-17).

Pure-function tests — no model call, no network.
"""

import pytest

from libtool.extraction.validators import METADATA_KEYS, PAGE_KEYS, validate_metadata, validate_page

EXPECTED = set(METADATA_KEYS)  # MetadataV1's 9 keys
LISTS = ("supervisors", "college_forms", "department_forms")


def test_returns_exactly_the_metadata_keys() -> None:
    # Even an empty object yields all 9 keys: None, or an empty list for the three lists.
    result: dict[str, object] = dict(validate_metadata({}))
    assert set(result.keys()) == EXPECTED
    for key in METADATA_KEYS:
        assert result[key] == ([] if key in LISTS else None)


def test_missing_keys_become_none() -> None:
    result = validate_metadata({"title_main": "Some Title"})
    assert result["title_main"] == "Some Title"
    assert result["title_separator"] is None
    assert result["title_subtitle"] is None
    assert result["title_parallel"] is None
    assert result["author"] is None
    assert result["supervisors"] == []
    assert result["date_printed"] is None
    assert result["college_forms"] == []
    assert result["department_forms"] == []
    # S-11: nothing is derived here; §2's language comes from the compositions (R-18), never from a model value.
    assert "language" not in result


def test_extra_keys_are_dropped() -> None:
    result = validate_metadata({"title_main": "T", "bogus": "x", "dewey": "123"})
    assert "bogus" not in result
    assert "dewey" not in result
    assert set(result.keys()) == EXPECTED


def test_blank_strings_become_none() -> None:
    result = validate_metadata({"title_main": "   ", "supervisors": ["", "  "], "department_forms": ["\n\t "]})
    assert result["title_main"] is None
    assert result["supervisors"] == []
    assert result["department_forms"] == []


def test_year_kept_as_literal_arabic_string() -> None:
    # The headline Step-18 behavior: the printed date is stored verbatim (code keeps the year from it, Q6).
    result = validate_metadata({"date_printed": "١٤٤٣ه - ٢٠٢٢م"})
    assert result["date_printed"] == "١٤٤٣ه - ٢٠٢٢م"
    assert isinstance(result["date_printed"], str)


def test_year_gregorian_string_not_converted_to_hijri() -> None:
    # Old behavior converted "2022" to a Hijri int; new behavior keeps it verbatim.
    result = validate_metadata({"date_printed": "2022"})
    assert result["date_printed"] == "2022"
    assert isinstance(result["date_printed"], str)


def test_year_numeric_input_becomes_trimmed_string() -> None:
    # A bare number is coerced to a string, not kept as an int.
    result = validate_metadata({"date_printed": 2022})
    assert result["date_printed"] == "2022"
    assert isinstance(result["date_printed"], str)


def test_year_whitespace_is_trimmed() -> None:
    result = validate_metadata({"date_printed": "  ١٤٤٠ ه / ٢٠١٨ م  "})
    assert result["date_printed"] == "١٤٤٠ ه / ٢٠١٨ م"


@pytest.mark.parametrize("bad", [None, [1, 2, 3], "a string", 42, 3.14])
def test_non_dict_input_raises_type_error(bad: object) -> None:
    with pytest.raises(TypeError):
        validate_metadata(bad)


# ---------------------------------------------------------------------------
# New in S-08 (adapted in S-11): V2's keys are gone, MetadataV1's key list
# ---------------------------------------------------------------------------
def test_v2_keys_and_the_model_language_are_ignored() -> None:
    result = validate_metadata({"title": "T", "abstract": "A", "year_converted": True, "language": "mixed"})
    assert not {"title", "abstract", "year_converted", "language"} & set(result)
    # V2's one-text supervisor, its year and its single college and department are not MetadataV1 keys any more.
    assert not {"supervisor", "year", "college", "department"} & set(validate_metadata({"supervisor": "S"}))


def test_metadata_keys_follow_the_schema_order() -> None:
    # S-11 tests its MetadataV1 against this list (K-70); every property is required, so the output keeps this order.
    assert METADATA_KEYS == (
        "title_main",
        "title_separator",
        "title_subtitle",
        "title_parallel",
        "author",
        "supervisors",
        "date_printed",
        "college_forms",
        "department_forms",
    )


# ---------------------------------------------------------------------------
# New in S-11: lists, the verbatim separator, no value edited, the page
# ---------------------------------------------------------------------------
def test_list_entries_are_trimmed_blanks_dropped_and_order_kept() -> None:
    result = validate_metadata({"supervisors": [" B Name ", "", "A Name", "  "], "college_forms": ("كلية العلوم ",)})
    assert result["supervisors"] == ["B Name", "A Name"]
    assert result["college_forms"] == ["كلية العلوم"]


@pytest.mark.parametrize("key", LISTS)
@pytest.mark.parametrize("bad", ["one name", 3, {"a": 1}])
def test_a_list_key_with_anything_but_a_list_raises_type_error(key: str, bad: object) -> None:
    with pytest.raises(TypeError, match=key):
        validate_metadata({key: bad})


@pytest.mark.parametrize(
    ("printed", "kept"), [(" : ", " : "), (":\n", ":\n"), (" \u2013 ", " \u2013 "), ("", None), (None, None)]
)
def test_the_separator_is_kept_verbatim(printed: str | None, kept: str | None) -> None:
    # Its spaces and line breaks are printed text (§2); only an empty one means nothing was printed.
    assert validate_metadata({"title_separator": printed})["title_separator"] == kept


@pytest.mark.parametrize(
    "value",
    ["Some Title", "  عنوان تجريبي  ", "\tA\nB\t", "   ", "", "x", " ١٤٤٥هـ / ٢٠٢٤م ", "Name  With  Spaces"],
)
def test_no_value_is_edited(value: str) -> None:
    # AC-3: every output equals its input trimmed, or None for a blank one, whatever the key (R-17).
    expected = value.strip() or None
    keys = [key for key in METADATA_KEYS if key not in LISTS and key != "title_separator"]
    result: dict[str, object] = dict(validate_metadata(dict.fromkeys(keys, value) | {k: [value, value] for k in LISTS}))
    for key in keys:
        assert result[key] == expected
    for key in LISTS:
        assert result[key] == ([expected, expected] if expected is not None else [])


def test_page_values_are_trimmed_and_blanks_become_none() -> None:
    page = validate_page({"page_status": "transcribed", "header": "  ", "text": " نص الصفحة \n", "keywords": None})
    assert dict(page) == {"page_status": "transcribed", "header": None, "text": "نص الصفحة", "keywords": None}
    assert tuple(page) == PAGE_KEYS


def test_a_page_needs_a_known_status_and_a_dict() -> None:
    with pytest.raises(ValueError, match="page_status"):
        validate_page({"page_status": "complete", "header": None, "text": None, "keywords": None})
    with pytest.raises(TypeError):
        validate_page(["transcribed"])
