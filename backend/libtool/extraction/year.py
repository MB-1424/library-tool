"""
libtool/extraction/year.py — the year field from the date as printed (field-contract@v1, CLAUDE_V3 §2; Q6 of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r28]): the 4-digit year numbers, each with the calendar marker printed right after it,
in printed order, joined with " / " as in the owner's example «1445هـ / 2024م»; a day, a month or any other word is
dropped. Mechanical, so code does it, never the model (R-18). Pure: digits stay in their own script and nothing is
converted between calendars (R-17); the model's printed date stays in the job result as it came.
"""

import re
from dataclasses import dataclass

# A 4-digit year in any digit script (`\d` matches Arabic-Indic and other decimal digits), then, after at most one
# space, an optional calendar marker as printed: Hijri ه or U+06BE (tatweel allowed after it), Gregorian م, the words
# هجري and ميلادي, feminine too (with ة or ه), or AH, AD, CE, H or G. The space may be a no-break one, and marks of
# direction, which nobody sees, may stand around it (I-68). A marker never runs on into a word, so the first letter of a
# month name such as مايو is not taken for م.
_DIRECTION = "[\u061c\u200e\u200f\u202a-\u202e\u2066-\u2069]*"
_YEAR = re.compile(
    "(?<!\\d)(\\d{4})(?!\\d)"
    f"({_DIRECTION}[ \u00a0\u202f]?{_DIRECTION}"
    "(?:(?:هجري|ميلادي)[\u0629\u0647]?|[\u0647\u06be]\u0640*|\u0645"
    "|A\\.?H\\.?|A\\.?D\\.?|C\\.?E\\.?|[HG]\\.?)(?![^\\W\\d_]))?"
)
JOINER = " / "


@dataclass(frozen=True)
class PrintedYear:
    """One year as printed: its digits in their own script, its marker with what stands before it ("" when none)."""

    digits: str
    marker: str
    value: int


def printed_years(date_printed: str | None) -> list[PrintedYear]:
    """The 4-digit years in the printed date, in printed order."""
    if date_printed is None:
        return []
    return [PrintedYear(m.group(1), m.group(2) or "", int(m.group(1))) for m in _YEAR.finditer(date_printed)]


def compose_year(date_printed: str | None) -> str | None:
    """The year field: the printed years with their markers, joined; None when the date holds no 4-digit year."""
    return JOINER.join(year.digits + year.marker for year in printed_years(date_printed)) or None
