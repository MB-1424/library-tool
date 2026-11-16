"""ds@v1 as S-04 reads it (evals/references.py; CLAUDE_V3 §3.1; the S-04 spec's AC-4, Q7 (a) and Q8 (a) of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r33]), on synthetic datasets in a temporary folder, never eval/ (R-10): the photos by
role and the template-language pages, the reference side's three rules, each counted, the fields reported only, and a
dataset that loading and scoring leave byte for byte as it was (I-05). flags.py's public names keep its matching."""

import hashlib
import json
import shutil
from pathlib import Path

import pytest

from evals.references import (
    KEYWORDS_PRINTED,
    METADATA_FIELDS,
    REFERENCE_DEFECTS,
    REPORTED_ONLY,
    compose_reference_year,
    item_photos,
    keywords_expected,
    load_reference,
    scored,
    strip_keywords_label,
    strip_name_labels,
)
from evals.scoring import page_operand, score_field
from libtool.extraction.flags import KEYWORDS_LABELS, is_label_word, match_word

# Synthetic Arabic words (not names): «اسم» name, «تجريبي» trial, «نص» text, «كلمة» word.
NAME_AR = "اسم تجريبي"
KEYWORDS_AR = "الكلمات المفتاحية:"
TEXT_AR = "نص تجريبي"
WORD_AR = "كلمة"


# --- flags.py's public names --------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("token", "label"),
    [
        ("د.", True),  # «د.»
        ("أ.د.", True),  # «أ.د.»
        ("الدكتور", True),  # «الدكتور»
        ("Dr.", True),
        ("Professor", True),
        ("MSc", True),
        ("MA", True),  # a degree written in capitals
        ("Ma", False),  # a name too
        ("Alpha", False),
        ("اسم", False),
    ],
)
def test_is_label_word_reads_one_token_as_label_leak_does(token: str, label: bool) -> None:
    assert is_label_word(token) is label


def test_match_word_and_the_keywords_labels_are_flags_own() -> None:
    assert match_word("Keywords:") == "keywords"
    assert ("keywords",) in KEYWORDS_LABELS
    assert ("key", "words") in KEYWORDS_LABELS


# --- the reference side (Q8 (a)): each rule on synthetic references, counted -----------------------------------------


@pytest.mark.parametrize(
    ("reference", "expected", "removed"),
    [
        ("د. " + NAME_AR, NAME_AR, 1),
        ("أ.د. " + NAME_AR, NAME_AR, 1),
        ("الأستاذ الدكتور " + NAME_AR, NAME_AR, 2),
        ("Dr. Alpha Beta", "Alpha Beta", 1),
        ("Prof. Dr. Alpha Beta", "Alpha Beta", 2),
        ("Alpha Beta, MSc", "Alpha Beta", 1),
        ("Alpha Beta", "Alpha Beta", 0),
        (None, None, 0),
    ],
)
def test_strip_name_labels(reference: str | None, expected: str | None, removed: int) -> None:
    assert strip_name_labels(reference) == (expected, removed)


@pytest.mark.parametrize(
    ("reference", "expected", "changed"),
    [
        (
            "١٤٤٥هـ - ٢٠٢٤م",
            "١٤٤٥هـ / ٢٠٢٤م",
            True,
        ),
        ("2023 AD - 1444 AH", "2023 AD / 1444 AH", True),
        (2023, "2023", True),  # ds@v1 stores three years as numbers
        ("1445هَـ / 2024م", "1445هـ / 2024م", True),  # a fatha on the marker
        ("1445هـ / 2024م", "1445هـ / 2024م", False),  # already as §2 composes it
        ("undated", "undated", False),  # no 4-digit year: kept as it is
        (None, None, False),
    ],
)
def test_compose_reference_year(reference: str | int | None, expected: str | None, changed: bool) -> None:
    assert compose_reference_year(reference) == (expected, changed)


@pytest.mark.parametrize(
    ("reference", "expected", "removed"),
    [
        (f"Head {TEXT_AR} {KEYWORDS_AR} {WORD_AR}، {WORD_AR}", f"Head {TEXT_AR} {WORD_AR}، {WORD_AR}", 1),
        ("Abstract body text. Keywords: alpha, beta", "Abstract body text. alpha, beta", 1),
        ("Abstract body text. KEY WORDS: alpha", "Abstract body text. alpha", 1),
        ("Abstract body text without a label", "Abstract body text without a label", 0),
        (None, None, 0),
    ],
)
def test_strip_keywords_label(reference: str | None, expected: str | None, removed: int) -> None:
    assert strip_keywords_label(reference) == (expected, removed)


def test_the_fields_reported_only_and_the_keywords_survey() -> None:
    assert not scored("item01", "college")
    assert not scored("item07", "year")
    assert not scored("item06", "supervisors")
    assert not scored("item09", "supervisors")
    assert scored("item01", "title")
    assert scored("item06", "author")
    assert scored("item15", "supervisors")  # a book's null truth is scored
    assert not scored("item04", "keywords")  # no ds@v1 reference: reported only
    # AC-9 of [DOC r36] (owner, 2026-11-16): every metadata miss of the S-04 smoke is a reference defect.
    assert not any(scored("item04", name) for name in ("author", "title", "year"))
    assert not any(scored("item15", name) for name in ("college", "department", "year"))
    assert scored("item04", "college") and scored("item15", "title") and scored("item15", "author")
    assert set(REPORTED_ONLY) == {"item01", "item04", "item06", "item07", "item09", "item15"}
    assert sorted(REFERENCE_DEFECTS) == sorted(
        (item, name) for item, names in REPORTED_ONLY.items() for name in names
    )  # ten fields, each with its reason as a kind, never a value (R-10)
    assert len(REFERENCE_DEFECTS) == 10 and all(REFERENCE_DEFECTS.values())
    assert keywords_expected("item02")
    assert not keywords_expected("item04")
    assert KEYWORDS_PRINTED == {"item01", "item02", "item09", "item10"}


# --- the dataset: photos by role, references, read only ------------------------------------------------------------

# Synthetic expected.json files in ds@v1's shape (V2's eight keys); no value is real (R-10).
ITEMS: dict[str, tuple[dict[str, object], tuple[str, ...]]] = {
    "item04": (
        {
            "title": "Alpha title",
            "author": "Beta author",
            "supervisor": "د. " + NAME_AR,
            "year": "١٤٤٥هـ - ٢٠٢٤م",
            "college": "Gamma college",
            "department": "Delta department",
            "abstract": f"Head {TEXT_AR} {KEYWORDS_AR} {WORD_AR}",
            "language": "arabic",
        },
        ("inner.jpg", "cover.jpg", "abstract1.jpg"),
    ),
    "item05": (
        {
            "title": "Epsilon title",
            "author": "Zeta Eta, MSc",
            "supervisor": "Dr. Theta Iota",
            "year": 2023,
            "college": "Kappa college",
            "department": "Lambda department",
            "abstract": "First page text. Second page text.",
            "language": "english",
        },
        ("inner.jpg", "cover.jpg", "abstract1.jpg", "abstract2.jpg"),
    ),
    "item06": (
        {"title": "Mu title", "abstract": "English page text", "language": "english", "supervisor": "Dr. Nu Dr. Xi"},
        ("inner.jpg", "cover.jpg", "abstract1.jpg", "abstractEN.jpg"),
    ),
    "item09": (
        {"title": TEXT_AR, "abstract": TEXT_AR, "language": "arabic"},
        ("inner.jpg", "cover.jpg", "abstract1.jpg", "abstractEN.jpg"),
    ),
    "item15": (
        {"title": TEXT_AR, "author": "د. " + NAME_AR, "supervisor": None, "abstract": None, "language": "arabic"},
        ("inner.jpg", "cover.jpg"),
    ),
}


def _dataset(root: Path) -> Path:
    for item, (expected, photos) in ITEMS.items():
        folder = root / item
        folder.mkdir(parents=True)
        (folder / "expected.json").write_text(json.dumps(expected, ensure_ascii=False), encoding="utf-8")
        for photo in photos:
            (folder / photo).write_bytes(b"\xff\xd8\xff synthetic " + photo.encode())
    return root


def _hashes(root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in root.rglob("*")
        if path.is_file()
    }


@pytest.mark.parametrize(
    ("item", "language", "pages"),
    [
        ("item04", "arabic", ("abstract1.jpg",)),
        ("item05", "english", ("abstract1.jpg", "abstract2.jpg")),
        ("item06", "english", ("abstractEN.jpg",)),  # a two-language thesis: its template's page only
        ("item09", "arabic", ("abstract1.jpg",)),
        ("item15", "arabic", ()),  # a book: no abstract page
    ],
)
def test_photos_by_role_and_the_template_language_pages(
    tmp_path: Path, item: str, language: str, pages: tuple[str, ...]
) -> None:
    photos = item_photos(_dataset(tmp_path) / item, language)
    assert photos.title_page is not None and photos.title_page.name == "inner.jpg"
    assert photos.cover is not None and photos.cover.name == "cover.jpg"
    assert tuple(page.name for page in photos.abstract_pages) == pages


def test_a_two_language_thesis_needs_its_language(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="language"):
        item_photos(_dataset(tmp_path) / "item06", None)


def test_load_reference_applies_and_counts_each_rule(tmp_path: Path) -> None:
    root = _dataset(tmp_path)
    four = load_reference(root / "item04")
    assert four.item == "item04"
    assert four.language == "arabic"
    assert four.sha256 == hashlib.sha256((root / "item04" / "expected.json").read_bytes()).hexdigest()
    assert set(four.fields) == set(METADATA_FIELDS)
    assert four.fields["supervisors"] == NAME_AR
    assert four.fields["year"] == "١٤٤٥هـ / ٢٠٢٤م"
    assert four.abstract == f"Head {TEXT_AR} {WORD_AR}"
    assert dict(four.rules) == {"author_labels": 0, "supervisor_labels": 1, "year_composed": 1, "keywords_label": 1}
    five = load_reference(root / "item05")
    assert (five.fields["author"], five.fields["supervisors"], five.fields["year"]) == (
        "Zeta Eta",
        "Theta Iota",
        "2023",
    )
    assert dict(five.rules) == {"author_labels": 1, "supervisor_labels": 1, "year_composed": 1, "keywords_label": 0}
    fifteen = load_reference(root / "item15")
    assert (fifteen.fields["author"], fifteen.fields["supervisors"], fifteen.fields["year"]) == (NAME_AR, None, None)
    assert fifteen.abstract is None


def test_loading_and_scoring_leave_the_dataset_as_it_was(tmp_path: Path) -> None:
    source = _dataset(tmp_path / "source")
    copy = Path(shutil.copytree(source, tmp_path / "copy"))
    before = _hashes(copy)
    for item in ITEMS:
        reference = load_reference(copy / item)
        photos = item_photos(copy / item, reference.language)
        for name in METADATA_FIELDS:
            score_field(name, reference.fields[name], reference.fields[name], scored=scored(item, name))
        assert page_operand(None, reference.abstract, None) == (reference.abstract or "")
        assert all(page.is_file() for page in photos.abstract_pages)
    assert _hashes(copy) == before == _hashes(source)
