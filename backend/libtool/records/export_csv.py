# Ported from V2 core/records_export.py at v2-final (4b243bb) in S-08 (R-25). Unchanged except this header, the
# `typing` import, the `dict` type arguments mypy --strict needs and V3 file names. The docstrings keep V2's other
# names: in V3 the CSV route of S-23 reads the records and passes them in (V2's app.py and database.get_all_records()).
# The labels keep "mixed" for V2's stored rows, although V3 derives only arabic or english (§2, R-17, I-46).
"""
libtool/records/export_csv.py — V2 Step 11: export the records log as a CSV file.

PURE FUNCTIONS ONLY — no database, no Streamlit, no file writing. It takes rows
that app.py has already read via database.get_all_records() and returns the exact
text of the file. Keeping it pure is what lets the encoding rules below be
asserted in unit tests instead of being assumed.

WHY THE ENCODING DETAILS MATTER MORE THAN USUAL HERE
----------------------------------------------------
The whole file is Arabic, and the people who open it will open it in Excel on a
university Windows desktop. Excel does not sniff UTF-8: handed a CSV with no byte
order mark it decodes using the machine's legacy ANSI code page, and every Arabic
title arrives as mojibake ("Ø¯ÙˆØ±..."). The file is not corrupt in that case —
it is read wrongly — which is worse, because it looks like the tool produced
garbage. Three rules prevent it, and all three are asserted in tests:

  1. UTF-8 WITH a BOM (EF BB BF). This is the signal Excel actually looks for.
     Written here as a literal U+FEFF at the start of the returned string; the
     caller encodes the whole thing as UTF-8, which turns it into those 3 bytes.
  2. CRLF line endings — what Excel on Windows expects.
  3. Real CSV quoting, from the standard-library csv module rather than string
     concatenation. This matters for actual data in this database: bilingual
     titles contain NEWLINES, and an abstract is a full transcribed page that can
     contain commas and quotation marks. csv handles all three correctly; a
     hand-rolled join does not.

The separator stays a plain comma: the Arabic (Saudi Arabia) Windows locale uses
comma as its list separator, so no "sep=,"" preamble is needed (and adding one
would show up as a junk row in every non-Excel reader).
"""

from __future__ import annotations

import csv
import io
from typing import Any

# Excel's UTF-8 marker. Prepended to the text; becomes the EF BB BF byte sequence
# once the caller encodes as UTF-8. Without it Arabic opens as mojibake.
BOM = "﻿"

# Excel/Windows line ending, passed to csv.writer explicitly rather than relying
# on its default so the intent is visible at the call site.
LINE_TERMINATOR = "\r\n"

# Human-facing labels for the two coded fields, so the exported file reads the way
# the app does rather than exposing internal enum values. Anything unrecognised
# falls through as its raw stored value — honest, not blank.
STATUS_LABELS = {
    "extracted": "مُستخرَج",
    "submitted": "مُرسَل",
    "failed": "فشل",
}
LANGUAGE_LABELS = {
    "arabic": "عربي",
    "english": "إنجليزي",
    "mixed": "مختلط",
}

# (record key, Arabic column header) in file order. Headers are Arabic because the
# reader is the library employee, matching CLAUDE_V1.md section 9's rule that strings
# shown to employees are Arabic. The 7 bibliographic fields are all included —
# CLAUDE_V1.md's stated purpose for this log is "tracking and analysis", which the
# status columns alone would not support.
COLUMNS = [
    ("id", "رقم السجل"),
    ("created_at", "تاريخ الإضافة"),
    ("title", "العنوان"),
    ("author", "المؤلف"),
    ("supervisor", "المشرف"),
    ("year", "السنة"),
    ("college", "الكلية"),
    ("department", "القسم"),
    ("abstract", "الملخّص"),
    ("language", "اللغة"),
    ("midad_record_id", "رقم مداد"),
    ("status", "الحالة"),
    ("error", "الخطأ"),
]


def _cell(record: dict[str, Any], key: str) -> str:
    """One record's value for one column, as display text.

    Missing and None values become an empty cell rather than the string "None",
    and the two coded columns are mapped to their Arabic labels.
    """
    value = record.get(key)
    if value is None:
        return ""
    if key == "status":
        return STATUS_LABELS.get(value, str(value))
    if key == "language":
        return LANGUAGE_LABELS.get(value, str(value))
    return str(value)


def records_to_csv(records: list[dict[str, Any]]) -> str:
    """Build the complete CSV text, BOM included, ready to be encoded as UTF-8.

    Args:
        records: Records in the order they should appear (app.py passes them
            newest-first, matching the on-screen table).

    Returns:
        The file's full text, starting with the U+FEFF BOM. A header row is always
        written, so an export with no records is a valid one-line file rather than
        an empty one that Excel refuses to open.
    """
    buffer = io.StringIO()
    writer = csv.writer(buffer, lineterminator=LINE_TERMINATOR)
    writer.writerow([header for _key, header in COLUMNS])
    for record in records:
        writer.writerow([_cell(record, key) for key, _header in COLUMNS])
    return BOM + buffer.getvalue()
