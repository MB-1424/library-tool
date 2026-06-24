"""Unit tests for core.extraction._normalize_language.

Tests the REAL behavior as currently implemented: the value is stringified,
stripped, and lower-cased; if it is one of config.LANGUAGE_VALUES it is returned
as-is; otherwise a fixed synonyms table is consulted; anything else maps to None.

IMPORTANT: these assert what the code ACTUALLY does today, not what one might
wish it did. In particular the misspelling "Engilsh" is NOT in the synonyms
table, so it falls through to None (see test_unrecognised_values_return_none).
"""

import pytest

from core.extraction import _normalize_language


@pytest.mark.parametrize(
    "value,expected",
    [
        # Canonical values (config.LANGUAGE_VALUES), case-insensitive + trimmed.
        ("arabic", "arabic"),
        ("Arabic", "arabic"),
        ("ARABIC", "arabic"),
        ("  arabic  ", "arabic"),
        ("english", "english"),
        ("English", "english"),
        ("mixed", "mixed"),
        ("Mixed", "mixed"),
        # Synonyms that the code actually maps.
        ("ar", "arabic"),
        ("arab", "arabic"),
        ("العربية", "arabic"),
        ("en", "english"),
        ("eng", "english"),
        ("both", "mixed"),
        ("bilingual", "mixed"),
        ("arabic-english", "mixed"),
        ("arabic and english", "mixed"),
    ],
)
def test_known_values_and_synonyms(value, expected):
    assert _normalize_language(value) == expected


def test_none_returns_none():
    assert _normalize_language(None) is None


@pytest.mark.parametrize(
    "value",
    [
        "Engilsh",          # a real typo seen in the data — NOT a synonym -> None
        "spanish",
        "xyz",
        "",
        "arabic/english",   # not the exact "arabic-english" synonym
    ],
)
def test_unrecognised_values_return_none(value):
    # Documents the REAL fallback: any unrecognised value normalises to None.
    assert _normalize_language(value) is None
