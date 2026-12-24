"""
evals/item_scores.py — what an item-run's output is scored as, on either dataset (CLAUDE_V3 §3.2 and §3.3; the S-12
spec's Harness item: AC-11), for evals/report.py: a metadata result's fields by name; the abstract pages, on ds@v2 each
against its own photo's reference, on ds@v1, which holds the two pages of 05 and 12 as one text, joined as one page-run;
and edit_burden, which needs ds@v2's eight fields. A page scores whole: header, text and keywords (Q7 (a) of
[DOC r42]). Pure; nothing here prints or logs a value (R-10).
"""

from evals.references import DS_V1, Reference
from evals.scoring import (
    ABSTRACT_BURDEN,
    METADATA_BURDEN,
    EditBurden,
    PageScore,
    Value,
    edit_burden,
    page_operand,
    score_page,
)
from libtool.extraction.compose import MetadataResult, compose_abstract
from libtool.extraction.flags import FlagName
from libtool.extraction.service import AbstractOutcome, ItemResult, PageOutcome
from libtool.extraction.settings import ExtractionSettings


def record_values(found: MetadataResult) -> dict[str, Value]:
    """The metadata fields of a result by the field contract's names, the derived language with them."""
    return {
        "title": found.title,
        "author": found.author,
        "supervisors": list(found.supervisors),
        "year": found.year,
        "college": found.college,
        "department": found.department,
        "language": found.language,
    }


def page_scores(abstract: AbstractOutcome, reference: Reference, *, deciding_share: float) -> tuple[PageScore, ...]:
    """The pages of one abstract component; a page the model failed scores as an empty page-run (an infrastructure
    failure is never scored), a suspect one on the text it kept."""
    if reference.dataset == DS_V1:
        joined = "\n".join(_operand(page) for page in abstract.pages)
        looped = any(_looped(page) for page in abstract.pages)
        return (score_page(reference.abstract, joined, looped=looped, deciding_share=deciding_share),)
    by_photo = {page.sha256: page for page in reference.pages}
    scores = []
    for page in abstract.pages:
        (image,) = page.call.images  # one photo a call; the dataset's own, checked before any call or score
        expected = by_photo[image.source_sha256]
        whole = page_operand(expected.header, expected.text, expected.keywords)
        scores.append(score_page(whole, _operand(page), looped=_looped(page), deciding_share=deciding_share))
    return tuple(scores)


def output_values(result: ItemResult, reference: Reference, extraction: ExtractionSettings) -> dict[str, Value]:
    """The record as a librarian would find it, of the components the item-run asked for: the abstract and keywords
    composed by S-11's own rule from the pages that kept a text (a suspect page's too: its flag counts as a failure, not
    in the burden); what failed has no value."""
    output: dict[str, Value] = {}
    if result.metadata is not None and result.metadata.result is not None:
        output |= record_values(result.metadata.result)
    if result.abstract is not None:
        kept = {page.index: page.page for page in result.abstract.pages if page.page is not None}
        composed = compose_abstract(kept, reference.template, extraction=extraction)
        if composed is not None:
            output |= dict(zip(ABSTRACT_BURDEN, (composed.abstract, composed.keywords), strict=True))
    return output


def burden_of(result: ItemResult, reference: Reference, extraction: ExtractionSettings) -> EditBurden:
    """edit_burden of the components the item-run asked for, whatever failed typed in full."""
    expected: dict[str, Value] = {}
    if result.metadata is not None:
        expected |= {name: reference.fields[name] for name in METADATA_BURDEN}
    if result.abstract is not None:
        expected |= dict(zip(ABSTRACT_BURDEN, (reference.abstract, reference.keywords), strict=True))
    return edit_burden(expected, output_values(result, reference, extraction))


def _operand(page: PageOutcome) -> str:
    return "" if page.page is None else page_operand(page.page["header"], page.page["text"], page.page["keywords"])


def _looped(page: PageOutcome) -> bool:
    return any(flag.name is FlagName.ABSTRACT_REPETITION for flag in page.flags)
