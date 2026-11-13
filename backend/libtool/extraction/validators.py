# Ported from V2 core/extraction.py at v2-final (4b243bb) in S-08 (R-25): _clean_text (V2 lines 615-622) unchanged;
# _validate_and_fill (567-612) adapted as validate_metadata to MetadataV1's keys (CLAUDE_V3 §4.4): no year_converted
# (NC-22), no abstract key (the abstract has its own calls, D-13), no language fallback to the model's value (K-60),
# and a TypeError for a non-dict, since V2's ExtractionError is not ported. S-11 adapts it to MetadataV1's draft v1
# (field-contract@v1): lists for the supervisors and the college and department forms, the printed date in place of
# the year, the separator kept verbatim, and the language moved to the compositions (compose.py); validate_page is new.
"""
libtool/extraction/validators.py — the shape of a call's output (CLAUDE_V3 §4.4). Pure: it never edits a value beyond
trimming it and turning a blank into None (R-17); a list keeps its order, its entries trimmed and blank ones dropped;
the title separator is kept verbatim, since its spaces and line breaks are printed text (§2). Nothing is derived here:
the title, the year, college, department and the language are the compositions' (compose.py).
"""

from __future__ import annotations

from typing import TypedDict, cast, get_args

from libtool.extraction.schemas import PageStatus

# MetadataV1's keys in its schema order; S-11's MetadataV1 is tested against this list (K-70).
METADATA_KEYS = (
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
# AbstractPageV1's keys in its schema order.
PAGE_KEYS = ("page_status", "header", "text", "keywords")


class CleanMetadata(TypedDict):
    """A metadata call's output, shaped: every MetadataV1 key, a string or None, or a list of strings."""

    title_main: str | None
    title_separator: str | None
    title_subtitle: str | None
    title_parallel: str | None
    author: str | None
    supervisors: list[str]
    date_printed: str | None
    college_forms: list[str]
    department_forms: list[str]


class CleanPage(TypedDict):
    """One abstract call's output, shaped: its status and three strings or None."""

    page_status: PageStatus
    header: str | None
    text: str | None
    keywords: str | None


def validate_metadata(data: object) -> CleanMetadata:
    """The 9 MetadataV1 keys: each string trimmed or None, each list cleaned, the separator verbatim.

    As in V2, a missing key becomes None (an empty list for a list) and a key the schema does not know is dropped; the
    printed date stays the literal string (R-17). A non-dict input, or anything but a list where a list belongs, is a
    programming error, never a model outcome (the schema has already checked the output), so it raises TypeError.
    """
    if not isinstance(data, dict):
        raise TypeError(f"metadata must be a dict, not {type(data).__name__}")
    return CleanMetadata(
        title_main=_clean_text(data.get("title_main")),
        title_separator=_verbatim(data.get("title_separator")),
        title_subtitle=_clean_text(data.get("title_subtitle")),
        title_parallel=_clean_text(data.get("title_parallel")),
        author=_clean_text(data.get("author")),
        supervisors=_clean_list(data.get("supervisors"), "supervisors"),
        date_printed=_clean_text(data.get("date_printed")),
        college_forms=_clean_list(data.get("college_forms"), "college_forms"),
        department_forms=_clean_list(data.get("department_forms"), "department_forms"),
    )


def validate_page(data: object) -> CleanPage:
    """AbstractPageV1's keys: the status as the schema gave it, the header, text and keywords trimmed or None."""
    if not isinstance(data, dict):
        raise TypeError(f"an abstract page must be a dict, not {type(data).__name__}")
    status = data.get("page_status")
    if status not in get_args(PageStatus):
        raise ValueError(f"page_status must be one of {', '.join(get_args(PageStatus))}")
    return CleanPage(
        page_status=cast(PageStatus, status),
        header=_clean_text(data.get("header")),
        text=_clean_text(data.get("text")),
        keywords=_clean_text(data.get("keywords")),
    )


def _verbatim(value: object) -> str | None:
    """The separator as printed: never trimmed; empty means nothing was printed."""
    if value is None:
        return None
    text = value if isinstance(value, str) else str(value)
    return text or None


def _clean_list(value: object, key: str) -> list[str]:
    """A list's entries trimmed and blank ones dropped, in their order; None is an empty list."""
    if value is None:
        return []
    if not isinstance(value, list | tuple):
        raise TypeError(f"{key} must be a list, not {type(value).__name__}")
    return [text for text in (_clean_text(entry) for entry in value) if text is not None]


def _clean_text(value: object) -> str | None:
    """Trim a text value; return None for empty/whitespace. Arabic is untouched."""
    if value is None:
        return None
    # Coerce non-strings (rare) to str so downstream code is uniform.
    text = value if isinstance(value, str) else str(value)
    text = text.strip()
    return text or None
