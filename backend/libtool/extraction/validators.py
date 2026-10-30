# Ported from V2 core/extraction.py at v2-final (4b243bb) in S-08 (R-25): _clean_text (V2 lines 615-622) unchanged;
# _validate_and_fill (567-612) adapted as validate_metadata to MetadataV1's keys (CLAUDE_V3 §4.4): no year_converted
# (NC-22), no abstract key (the abstract has its own calls, D-13), no language fallback to the model's value (K-60),
# `language` from §2's binary rule, and a TypeError for a non-dict, since V2's ExtractionError is not ported.
"""
libtool/extraction/validators.py — the shape of a metadata result (CLAUDE_V3 §4.4). Pure: it never edits a value beyond
trimming it and turning a blank into None (R-17). S-11 adds the flags and the title composition here.
"""

from __future__ import annotations

from libtool.extraction.language import derive_language

# MetadataV1's keys in its schema order, short fields first (§4.4); S-11 tests its MetadataV1 against this list (K-70).
METADATA_KEYS = (
    "title_main",
    "title_subtitle",
    "title_parallel",
    "author",
    "supervisor",
    "year",
    "college",
    "department",
)


def validate_metadata(data: object) -> dict[str, str | None]:
    """The 8 MetadataV1 keys, each trimmed text or None, plus `language` derived by §2's rule.

    As in V2, a missing key becomes None and a key the schema does not know is dropped; `year` stays the literal string
    as printed (R-17). A non-dict input is a programming error, never a model outcome, so it raises TypeError.
    """
    if not isinstance(data, dict):
        raise TypeError(f"metadata must be a dict, not {type(data).__name__}")
    result: dict[str, str | None] = {key: _clean_text(data.get(key)) for key in METADATA_KEYS}
    result["language"] = derive_language(result["title_main"], result["college"], result["department"]).language
    return result


def _clean_text(value: object) -> str | None:
    """Trim a text value; return None for empty/whitespace. Arabic is untouched."""
    if value is None:
        return None
    # Coerce non-strings (rare) to str so downstream code is uniform.
    text = value if isinstance(value, str) else str(value)
    text = text.strip()
    return text or None
