"""
evals/sitting/events.py — the page events of the owner's sitting (the S-15 spec, definition 16 (ii)): each page that any
single run, of a second measurement too, reads as looped, translated or summarised, since one of them fails a setup.
A card says what the reading did and nothing of who did it: the passage and how often it stands in a row, the language,
or the number of words. Words of the passage that a place on the same page asks about are left out of it, since they
would tell which of that place's readings a run gave.
"""

from collections.abc import Collection, Mapping, Sequence

from evals.decision.readings import PAGE_EVENTS, Event, photo_of
from evals.references import Reference
from evals.runner import Execution
from evals.scoring import page_operand
from evals.sitting.cards import HIDDEN, Card, Case, Kind, looked
from evals.words import Wording, joined
from libtool.extraction.flags import match_word
from libtool.extraction.language import deciding_script
from libtool.extraction.settings import ExtractionSettings
from libtool.extraction.validators import CleanPage


def event_cases(
    reference: Reference,
    held: Sequence[tuple[Execution, Event]],
    told: Mapping[str, Collection[str]],
    extraction: ExtractionSettings,
) -> list[Case]:
    """A card for each page, kind and content; `told` holds per page the words that its places ask about."""
    found: dict[tuple[str, int, str], tuple[Card, list[Event]]] = {}
    kinds: tuple[Kind, ...] = ("looped", "translated", "summarised")
    for run, event in held:
        kind = next((kind for kind in kinds if kind == event.kind), None)
        if kind is None:
            continue
        card = _card(kind, _page(run, reference, event.where), reference.item, event.where, told, extraction)
        content = repr((card.passage, card.copies, card.script, card.words))
        found.setdefault((event.where, PAGE_EVENTS.index(kind), content), (card, []))[1].append(event)
    return [Case(card, events=tuple(events)) for _, (card, events) in sorted(found.items(), key=lambda entry: entry[0])]


def loop_of(text: str, size: int, times: int) -> tuple[str, int] | None:
    """The passage that libtool's loop flag finds in a page's text (flags.py: `times` copies back to back, `size` x
    `times` words or more in all) and how many copies stand in a row; the shortest such passage, its first place."""
    written = [token for token in text.split() if match_word(token)]
    words = [match_word(token) for token in written]
    for length in range(1, len(words) // times + 1):
        needed, alike = (max(times, -(-size * times // length)) - 1) * length, 0
        for place in range(len(words) - length + 1):
            if place < len(words) - length and words[place] == words[place + length]:
                alike += 1
                continue
            if alike >= needed:
                start = place - alike
                return " ".join(written[start : start + length]), alike // length + 1
            alike = 0
    return None


def _card(
    kind: Kind,
    page: CleanPage,
    item: str,
    name: str,
    told: Mapping[str, Collection[str]],
    extraction: ExtractionSettings,
) -> Card:
    whole = page_operand(page["header"], page["text"], page["keywords"])
    if kind == "translated":
        script = deciding_script(whole, deciding_share=extraction.language_deciding_share)
        return Card("", kind, item, (name,), "text", script=script or "")
    if kind == "summarised":
        return Card("", kind, item, (name,), "text", words=len(whole.split()))
    loop = loop_of(page["text"] or "", extraction.flags.repeat_words, extraction.flags.repeat_times)
    if loop is None:
        raise ValueError(f"{name}: a page flagged as a loop without one")
    return Card("", kind, item, (name,), "text", passage=_covered(loop[0], told.get(name, ())), copies=loop[1])


def _covered(passage: str, told: Collection[str]) -> str:
    """The passage without the words that a place on its page asks about, neighbouring ones left out as one."""
    page = Wording({"text": looked(passage)})
    pieces: list[str] = []
    for at, word in enumerate(page.words):
        piece = HIDDEN if word.token in told else page.written(at, at + 1)
        if piece != HIDDEN or pieces[-1:] != [HIDDEN]:
            pieces.append(piece)
    return joined(pieces)


def _page(run: Execution, reference: Reference, name: str) -> CleanPage:
    pages = run.result.abstract.pages if run.result.abstract is not None else ()
    (found,) = [outcome.page for outcome in pages if photo_of(outcome, reference) == name]
    if found is None:
        raise ValueError(f"{name}: an event on a page without a text")
    return found
