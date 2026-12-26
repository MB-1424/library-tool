"""
evals/ds_v2/spans.py — where the two drafts read a page otherwise, as words of ds@v2's pages (CLAUDE_V3 §3.1; the S-15
spec, definition 16 and "Reported, deciding nothing"): each span in both drafts' readings, and a reference in every mix
of such readings, so that a score can accept either.

The spans come from the kit's own comparison and decisions (gitignored, on the Mac that made ds@v2); no draft is named
in what is returned. Texts stay in memory: nothing here is printed or written (R-10).
"""

import dataclasses
from collections.abc import Mapping, Sequence
from pathlib import Path

from evals.ds_v2 import SESSIONS
from evals.ds_v2.compare import JSON, agreement_form, load_comparison
from evals.ds_v2.decisions import DECISIONS_NAME, State, read_decisions
from evals.ds_v2.sample import load_sample
from evals.references import PageReference, Reference
from evals.words import Alternatives, Difference, Wording, differences, mixes

MOST_SPANS = 10  # of one page: 2 to this power readings of its abstract


def wording(page: PageReference) -> Wording:
    return Wording({"header": page.header, "text": page.text, "keywords": page.keywords})


def draft_spans(local: Path, references: Mapping[str, Reference]) -> dict[str, dict[str, Alternatives]]:
    """Per page of ds@v2 that a setup reads, each span on which its drafts differed, by its unit's id, in both drafts'
    readings; one that the scorers do not tell apart is none. A page that no longer reads as the decisions have it has
    no spans, nor has one with more than MOST_SPANS."""
    comparison, sha256 = load_comparison(local)
    decisions, _ = read_decisions(local / DECISIONS_NAME)
    state = State(comparison, sha256, decisions, load_sample(local).pages)
    found: dict[str, dict[str, Alternatives]] = {}
    for page in comparison["pages"]:
        item, photo = page["id"].split("/")
        reference = references.get(item)
        own = next((known for known in reference.pages if known.photo == photo), None) if reference else None
        if reference is None or own is None or own.lang not in (reference.language, None):
            continue  # the other language's page: no setup reads it
        if agreement_form(_text(state, page, {})) != own.text:
            continue
        mine = wording(own)
        spans: dict[str, Alternatives] = {}
        for unit in (state.units[segment["span"]] for segment in page["segments"] if "span" in segment):
            values = [option["value"] for option in unit["options"] if option["id"] in SESSIONS]
            read = [Wording(mine.parts | {"text": _text(state, page, {unit["id"]: value})}) for value in values]
            if len({tuple(other.tokens) for other in read}) > 1:
                spans[unit["id"]] = tuple(differences(mine, other) for other in read)
        if 0 < len(spans) <= MOST_SPANS:
            found[page["id"]] = spans
    return found


def variants(
    reference: Reference, before: PageReference, made: Sequence[Difference], spans: Sequence[Alternatives]
) -> tuple[Reference, ...]:
    """The reference in every mix of the spans' alternatives on one of its pages, itself first. `before` is that page as
    ds@v2 has it, whose words the spans and the changes `made` since are told by."""
    (now,) = [page for page in reference.pages if page.photo == before.photo]
    found: list[Reference] = []
    for parts in mixes(wording(before), made, spans):
        page = dataclasses.replace(now, header=parts["header"], text=parts["text"], keywords=parts["keywords"])
        if not found and page != now:
            raise ValueError(f"{reference.item}/{now.photo}: not ds@v2's page with the changes made")
        pages = tuple(page if known is now else known for known in reference.pages)
        abstract = (reference.abstract or "").replace(now.text or "", page.text or "", 1) or None
        found.append(dataclasses.replace(reference, pages=pages, abstract=abstract))
    return tuple(found)


def _text(state: State, page: JSON, instead: Mapping[str, str]) -> str:
    """The page's text as the kit joins it (`State.page_parts`), with these spans read otherwise."""
    words = [
        segment["equal"]
        if "equal" in segment
        else instead.get(segment["span"], state.value(state.units[segment["span"]])[1])
        for segment in page["segments"]
    ]
    return " ".join(word for word in words if word)
