"""S-15's runs as the owner's sitting and the scoring read them, made without a call: ds_v2_synthetic's four items (one
an Arabic page whose word the two drafts read differently, one of two pages, one Arabic thesis page, one book), the 11
setups of the real plan with 3 runs each, every output what ds@v2 holds but where a test plants another. So Sonnet has 9
runs of each photo, Opus 9 of a page and 6 of a title page. Everything made up (R-10)."""

import dataclasses
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from ds_v2_synthetic import CHAIN, EXTRACTION, Layout, chain_drafts

from evals.dataset import Dataset, load_dataset
from evals.ds_v2.spans import draft_spans
from evals.named import setup_named
from evals.references import DS_V2, Reference
from evals.runner import PAGES, WITH_COVER, Execution, ItemRun, Setup
from evals.sitting.search import Found, search
from evals.words import Alternatives
from libtool.extraction.compose import compose_abstract, compose_metadata
from libtool.extraction.flags import is_suspect, page_flags
from libtool.extraction.service import (
    AbstractOutcome,
    CallRecord,
    ComponentOutcome,
    ImageFacts,
    ItemResult,
    MetadataOutcome,
    PageOutcome,
    ResultCode,
)
from libtool.extraction.validators import validate_metadata, validate_page
from libtool.provider.types import Code

ELEVEN = (
    *(f"metadata sonnet {effort} v1" for effort in ("low", "medium", "high")),
    *(f"metadata opus {effort} v1" for effort in ("low", "medium")),
    *(f"abstract sonnet {effort} v1" for effort in ("low", "medium", "high")),
    *(f"abstract opus {effort} v1" for effort in ("low", "medium", "high")),
)
ITEMS = tuple(CHAIN)
TITLE = "inner.jpg"
SPAN = "item01/abstract1.jpg/text/1"  # the one word that the two synthetic drafts read otherwise
STOPS = (
    "أولا. ثانيا. كلام اصطناعي. كلمات أولى. كلمات ثانية. كلمات ثالثة. ختام كتب للاختبار وحده ولا وجود له في أي رسالة"
)
DASHES = STOPS.replace(".", " -")
SEED = 20261224
FAILED, LOST = "failed", "lost"  # a call that the model failed; an item-run lost to the network
Planted = Mapping[tuple[str, str, str], Sequence[Mapping[str, Any] | str]]  # by model, item and photo


@dataclass
class Runs:
    """The runs over a written layout; `planted` holds, for a model's runs of a photo in the plan's order, what each
    reads otherwise."""

    layout: Layout
    planted: Planted = field(default_factory=dict)

    def __post_init__(self) -> None:
        self.dataset: Dataset = load_dataset(self.layout.dataset, DS_V2, ITEMS)
        self.spans = draft_spans(self.layout.local, self.dataset.references)
        self.setups: list[Setup] = [setup for name in ELEVEN if (setup := setup_named(name)) is not None]
        drafts = chain_drafts()["opus"]  # what CHAIN's references hold
        self._held = {(item, TITLE): draft["metadata"] for item, draft in drafts.items()}
        self._held |= {(item, page["photo"]): page for item, draft in drafts.items() for page in draft["pages"]}

    def executions(self, repeats: Iterable[int] = (1, 2, 3), planted: Planted | None = None) -> list[Execution]:
        given = {key: list(changes) for key, changes in (self.planted if planted is None else planted).items()}
        found = []
        for setup in self.setups:
            for item, reference in self.dataset.references.items():
                uploads = [path.name for path in self.dataset.photos[item].abstract_pages]
                for repeat in repeats if setup.component == "metadata" or uploads else ():
                    photos = [TITLE] if setup.component == "metadata" else uploads
                    asked = [given.get((setup.model.split("-")[1], item, photo), []) for photo in photos]
                    changes = [changes.pop(0) if changes else {} for changes in asked]
                    found.append(self._execution(setup, reference, repeat, dict(zip(photos, changes, strict=True))))
        return found

    def _execution(
        self, setup: Setup, reference: Reference, repeat: int, changes: Mapping[str, Mapping[str, Any] | str]
    ) -> Execution:
        item, metadata, abstract = reference.item, None, None
        if setup.component == "metadata":
            ((_, change),) = changes.items()
            call = _call(setup, "metadata", [self.dataset.photo_sha256[f"{item}/{TITLE}"]])
            if isinstance(change, str):
                metadata = MetadataOutcome("failed", Code.OUTPUT_REFUSED, None, None, call)
            else:
                parts = validate_metadata(self._held[item, TITLE] | change)
                metadata = MetadataOutcome("ok", None, parts, compose_metadata(parts, extraction=EXTRACTION), call)
        else:
            pages = [self._page(setup, item, index, *entry) for index, entry in enumerate(changes.items())]
            outcomes: set[ComponentOutcome] = {page.outcome for page in pages}
            clean = {page.index: page.page for page in pages if page.page is not None}
            composed = (
                compose_abstract(clean, reference.template, extraction=EXTRACTION) if outcomes == {"ok"} else None
            )
            whole: ComponentOutcome = "failed" if "failed" in outcomes else "suspect" if "suspect" in outcomes else "ok"
            abstract = AbstractOutcome(whole, tuple(pages), composed)
        lost = LOST in changes.values()
        run = ItemRun(item, setup, WITH_COVER if setup.component == "metadata" else PAGES, repeat)
        return Execution(run, ItemResult(metadata, abstract), "infrastructure" if lost else "scored", lost, 10.0)

    def _page(self, setup: Setup, item: str, index: int, photo: str, change: Mapping[str, Any] | str) -> PageOutcome:
        call = _call(setup, f"abstract page {index}", [self.dataset.photo_sha256[f"{item}/{photo}"]])
        if isinstance(change, str):
            return PageOutcome(index, "failed", Code.OUTPUT_REFUSED, None, (), call)
        page = validate_page(self._held[item, photo] | change)
        flags = tuple(page_flags(index, page, rules=EXTRACTION.flags))
        if is_suspect(flags):
            return PageOutcome(index, "suspect", ResultCode.OUTPUT_SUSPECT, page, flags, call)
        return PageOutcome(index, "ok", None, page, flags, call)

    def found(
        self,
        planted: Planted | None = None,
        *,
        dataset: Dataset | None = None,
        spans: Mapping[str, Mapping[str, Alternatives]] | None = None,
        again: Sequence[str] = (),
        extra: Sequence[Execution] = (),
        replaced: Sequence[str] = (),
    ) -> Found:
        """What the search finds; without `again`, the drafts' span is a place only when a model reads it otherwise."""
        runs = [*self.executions(planted=planted), *extra]
        held = self.spans if spans is None else spans
        return search(runs, replaced, dataset or self.dataset, held, again, SEED, EXTRACTION)


def dashed_drafts() -> dict[str, dict[str, dict[str, Any]]]:
    """chain_drafts() with a page of item01 as the real one is: five spans, six marks, the draft that ds@v2 follows
    reading a full stop there and the other a dash."""
    drafts = chain_drafts()
    for session, page in (("opus", STOPS), ("fable", DASHES)):
        drafts[session]["item01"]["pages"][0]["text"] = page
    return drafts


def corrected(dataset: Dataset, item: str, **fields: str | None) -> Dataset:
    """The dataset with other values in an item's fields; `page` holds the text of its first page instead."""
    reference = dataset.references[item]
    page = fields.pop("page", None)
    changed = dataclasses.replace(reference, fields={**reference.fields, **fields})
    if page is not None:
        first, *rest = reference.pages
        abstract = (reference.abstract or "").replace(first.text or "", page, 1)
        changed = dataclasses.replace(changed, pages=(dataclasses.replace(first, text=page), *rest), abstract=abstract)
    return dataclasses.replace(dataset, references={**dataset.references, item: changed})


def _call(setup: Setup, label: str, photos: Sequence[str]) -> CallRecord:
    images = tuple(ImageFacts("photo", None, 1, 1, 1, sha256) for sha256 in photos)
    names = (setup.model, setup.model, setup.effort, setup.thinking, 16_000)
    return CallRecord(label, *names, "prompt.v1", "0" * 64, "Schema", "0" * 64, images, (), 1_000)
