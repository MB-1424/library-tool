"""The datasets by name (evals/dataset.py; S-12's AC-11), on synthetic data only (R-10): ds@v2 read through its
manifest, a changed or missing photo or reference refused with its file named, never a value; the references per field
and per page, the photos a librarian would upload; ds@v1 read as before."""

import json
from pathlib import Path

import pytest
from ds_v2_synthetic import ARABIC_TEXT, CHAIN, TEXT, Layout, written

from evals.dataset import DatasetError, load_dataset
from evals.references import DS_V1, DS_V2, METADATA_FIELDS, load_reference

ITEMS = tuple(CHAIN)


@pytest.fixture(scope="module")
def layout(tmp_path_factory: pytest.TempPathFactory) -> Layout:
    return written(tmp_path_factory.mktemp("ds-v2"))


def test_ds_v2_holds_every_field_and_every_page_of_its_references(layout: Layout) -> None:
    found = load_dataset(layout.dataset, DS_V2, ITEMS)
    thesis, two_pages, book = (found.references[item] for item in ("item01", "item05", "item13"))
    assert set(thesis.fields) == set(METADATA_FIELDS) and thesis.dataset == DS_V2
    assert thesis.fields["title"] == "عنوان اصطناعي : فرع اصطناعي"
    assert thesis.fields["supervisors"] == "زيد اصطناعي\nعمرو اصطناعي"  # §3.2: a list scored joined by a newline
    assert (thesis.language, thesis.keywords, thesis.prints_keywords) == ("arabic", "كلمة؛ أخرى", True)
    assert thesis.abstract == ARABIC_TEXT.replace("قليلة", "قليله")  # the template's page alone, as decided
    assert [(p.photo, p.index, p.lang) for p in thesis.pages] == [
        ("abstract1.jpg", 0, "arabic"),
        ("abstractEN.jpg", 1, "english"),
    ]
    assert two_pages.abstract == f"{TEXT}\n\nphi chi psi omega"
    assert two_pages.prints_keywords  # as its own reference says, not ds@v1's list of items
    assert (book.pages, book.abstract, book.prints_keywords, book.fields["college"]) == ((), None, False, None)


def test_the_six_typed_fields_are_pooled_and_the_language_is_reported_apart(layout: Layout) -> None:
    reference = load_dataset(layout.dataset, DS_V2, ITEMS).references["item07"]
    assert [name for name in METADATA_FIELDS if not reference.scores(name)] == ["language"]


def test_the_uploads_are_the_title_page_the_cover_and_the_template_languages_pages(layout: Layout) -> None:
    photos = load_dataset(layout.dataset, DS_V2, ITEMS).photos
    assert [path.name for path in photos["item01"].abstract_pages] == ["abstract1.jpg"]
    assert [path.name for path in photos["item05"].abstract_pages] == ["abstract1.jpg", "abstract2.jpg"]
    assert photos["item13"].abstract_pages == ()
    for item in ITEMS:
        assert photos[item].title_page == layout.dataset / item / "inner.jpg"
        assert photos[item].cover == layout.dataset / item / "cover.jpg"


@pytest.mark.parametrize("name", ["item05/abstract2.jpg", "item13/cover.jpg", "ds-v2/item07/expected.json"])
@pytest.mark.parametrize("change", ["changed", "missing"])
def test_a_changed_or_missing_file_is_refused_by_name(layout: Layout, name: str, change: str) -> None:
    path = layout.dataset / name
    before = path.read_bytes()
    try:
        path.unlink() if change == "missing" else path.write_bytes(before + b" ")
        with pytest.raises(DatasetError) as refused:
            load_dataset(
                layout.dataset, DS_V2, ("item01",)
            )  # whichever items the plan names: ds@v2 is whole or refused
        assert len(refused.value.problems) == 1 and refused.value.problems[0].startswith(f"{name}: ")
        assert "Sentinel" not in str(refused.value)
    finally:
        path.write_bytes(before)


def test_a_manifest_of_another_dataset_or_contract_or_none_is_refused(layout: Layout, tmp_path: Path) -> None:
    with pytest.raises(DatasetError, match="manifest"):
        load_dataset(tmp_path, DS_V2, ITEMS)
    raw = json.loads((layout.dataset / "manifest.json").read_text(encoding="utf-8"))
    for change in ({"dataset": "ds@v3"}, {"field_contract": "field-contract@v1"}, {"kind": "other"}):
        (tmp_path / "manifest.json").write_text(json.dumps(raw | change), encoding="utf-8")
        with pytest.raises(DatasetError, match="manifest"):
            load_dataset(tmp_path, DS_V2, ITEMS)
    with pytest.raises(DatasetError, match="item99"):
        load_dataset(layout.dataset, DS_V2, ("item99",))
    with pytest.raises(DatasetError, match="no such dataset"):
        load_dataset(layout.dataset, "ds@v9", ITEMS)


def test_ds_v1_is_read_as_s04_reads_it(layout: Layout) -> None:
    found = load_dataset(layout.dataset, DS_V1, ("item05", "item13"))
    assert found.references["item05"] == load_reference(layout.dataset / "item05")
    assert found.references["item05"].scores("language") and found.references["item05"].dataset == DS_V1
    assert not load_dataset(layout.dataset, DS_V1, ("item07",)).references["item07"].scores("year")  # a ds@v1 defect
    assert found.photos["item05"].abstract_pages[1].name == "abstract2.jpg"
    names = {"item05/inner.jpg", "item05/cover.jpg", "item05/abstract1.jpg", "item05/abstract2.jpg"}
    assert set(found.photo_sha256) == names | {"item13/inner.jpg", "item13/cover.jpg"}
