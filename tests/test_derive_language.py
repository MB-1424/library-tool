"""Unit tests for core.extraction._derive_language.

_derive_language decides the work's language from its TITLE's script (Step 19),
deterministically in code, instead of trusting the model's holistic guess. It
counts Arabic-script vs Latin-script LETTERS (digits/spaces/punctuation ignored)
and labels by the dominant script, returning "mixed" only when BOTH scripts are
present in substantial amounts, and None when the title has no letters to judge
(so the caller can fall back to the model's own language value).
"""

import pytest

from core.extraction import _derive_language


@pytest.mark.parametrize(
    "title,expected",
    [
        # Pure Arabic title → "arabic".
        ("إدارة تمويل الأنشطة الطلابية بجامعة الملك خالد", "arabic"),
        ("العنوان", "arabic"),
        # Pure English title → "english".
        ("Machine Learning for Arabic Text", "english"),
        ("Title", "english"),
        # A genuinely bilingual title (both scripts substantial) → "mixed".
        ("Machine Learning التعلم الآلي", "mixed"),
        # A mostly-English title with a single stray Arabic letter → still "english".
        ("Machine Learning for Arabic Text ا", "english"),
        # A mostly-Arabic title with a single stray Latin letter → still "arabic".
        ("إدارة تمويل الأنشطة الطلابية X", "arabic"),
        # Digits/markers are ignored: an Arabic title with Arabic-Indic digits/year.
        ("العنوان ١٤٤٣هـ", "arabic"),
        # An English title with Western digits stays "english".
        ("Deep Learning 2024", "english"),
    ],
)
def test_language_derived_from_title_script(title, expected):
    assert _derive_language(title) == expected


@pytest.mark.parametrize(
    "title",
    [
        None,          # missing title
        "",            # empty
        "   ",         # whitespace only
        "123",         # Western digits only
        "٢٠٢٤",        # Arabic-Indic digits only (no letters)
        "-- 12.3 --",  # punctuation + digits, no letters
    ],
)
def test_no_letters_returns_none(title):
    # No script letters to judge → None, so the caller falls back to the model value.
    assert _derive_language(title) is None
