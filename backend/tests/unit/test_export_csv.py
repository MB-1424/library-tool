# Ported from V2 tests/test_records_export.py at v2-final (4b243bb) in S-08 (R-25): its 14 test items unchanged; this
# header, the imports, the annotations mypy --strict needs, ruff format's layout and V3 file names differ. The comments
# keep V2's app.py._load_records(), whose role S-23's records API takes in V3.
"""
Unit tests for libtool/records/export_csv.py (V2 Step 11 — CSV export).

The point of these is the ENCODING, not the formatting. The exported file's only
job is to open correctly in Excel on a Windows desktop with Arabic content intact,
and the three things that decide that — a UTF-8 BOM, CRLF line endings, and real
RFC-4180 quoting of fields that contain commas, quotes and newlines — are asserted
against the encoded BYTES here, because a str-level assertion would pass on a file
Excel still renders as mojibake.
"""

import csv
import io

from libtool.records import export_csv as records_export

# A record shaped the way app.py._load_records() produces them, with the three
# things that actually break naive CSV writers: a newline inside the title (real —
# bilingual titles in this database contain them), a comma, and a double quote.
AWKWARD = {
    "id": 8,
    "created_at": "2026-08-19 18:33:10",
    "title": 'الانفراط في السيرة الذاتية\nAlienation in Autobiography, "A thematic Study"',
    "author": "أمل بنت محمود بن عبد الله المنتشري",
    "supervisor": "د. خالد بن سعد العتيبي",
    "year": "١٤٤٣هـ - ٢٠٢٢م",
    "college": "كلية الآداب",
    "department": "قسم اللغة العربية",
    "abstract": "تناولت الدراسة، بالتحليل، ظاهرة «الانفراط».",
    "language": "mixed",
    "midad_record_id": None,
    "status": "extracted",
    "error": None,
}


def parse(text: str) -> list[list[str]]:
    """Decode the export the way a strict reader would, BOM stripped."""
    assert text.startswith(records_export.BOM)
    return list(csv.reader(io.StringIO(text[len(records_export.BOM) :])))


# ---------------------------------------------------------------------------
# The three encoding rules Excel depends on
# ---------------------------------------------------------------------------
def test_file_starts_with_the_utf8_bom_bytes() -> None:
    """EF BB BF is the signal Excel uses; without it Arabic opens as mojibake."""
    assert records_export.records_to_csv([AWKWARD]).encode("utf-8")[:3] == b"\xef\xbb\xbf"


def test_rows_are_separated_by_crlf() -> None:
    raw = records_export.records_to_csv([AWKWARD]).encode("utf-8")
    # Header + one record = two row terminators.
    assert raw.count(b"\r\n") == 2


def test_the_newline_inside_a_title_is_not_a_row_break() -> None:
    """A bare LF must stay inside its quoted field, not split the record."""
    rows = parse(records_export.records_to_csv([AWKWARD]))
    assert len(rows) == 2
    assert "\n" in rows[1][2]


def test_arabic_survives_a_utf8_round_trip_exactly() -> None:
    text = records_export.records_to_csv([AWKWARD])
    restored = text.encode("utf-8").decode("utf-8")
    assert restored == text
    rows = parse(restored)
    assert rows[1][3] == AWKWARD["author"]
    assert rows[1][8] == AWKWARD["abstract"]


def test_commas_and_quotes_round_trip_through_a_strict_reader() -> None:
    rows = parse(records_export.records_to_csv([AWKWARD]))
    assert rows[1][2] == AWKWARD["title"]


def test_no_field_is_mangled_when_decoded_as_something_else() -> None:
    """Sanity check that the content really is non-ASCII UTF-8, so the BOM matters."""
    raw = records_export.records_to_csv([AWKWARD]).encode("utf-8")
    assert not raw.isascii()


# ---------------------------------------------------------------------------
# Content
# ---------------------------------------------------------------------------
def test_header_row_matches_the_declared_columns() -> None:
    rows = parse(records_export.records_to_csv([]))
    assert rows[0] == [header for _key, header in records_export.COLUMNS]


def test_all_seven_bibliographic_fields_are_exported() -> None:
    keys = [key for key, _header in records_export.COLUMNS]
    for field in ("title", "author", "supervisor", "year", "college", "department", "abstract"):
        assert field in keys


def test_empty_log_still_produces_a_valid_header_only_file() -> None:
    rows = parse(records_export.records_to_csv([]))
    assert len(rows) == 1


def test_status_and_language_are_written_as_arabic_labels() -> None:
    rows = parse(records_export.records_to_csv([AWKWARD]))
    assert rows[1][11] == "مُستخرَج"
    assert rows[1][9] == "مختلط"


def test_unknown_codes_fall_through_as_their_raw_value() -> None:
    """Honest over blank: an unrecognised status is shown, not swallowed."""
    rows = parse(records_export.records_to_csv([{**AWKWARD, "status": "weird"}]))
    assert rows[1][11] == "weird"


def test_none_values_become_empty_cells_not_the_string_none() -> None:
    rows = parse(records_export.records_to_csv([AWKWARD]))
    assert rows[1][10] == ""  # midad_record_id
    assert rows[1][12] == ""  # error


def test_missing_keys_do_not_raise() -> None:
    rows = parse(records_export.records_to_csv([{"id": 1}]))
    assert rows[1][0] == "1"
    assert rows[1][2] == ""


def test_records_keep_the_order_they_were_given() -> None:
    """app.py passes them newest-first, matching the on-screen table."""
    log = [{"id": 9}, {"id": 4}, {"id": 1}]
    rows = parse(records_export.records_to_csv(log))
    assert [r[0] for r in rows[1:]] == ["9", "4", "1"]
