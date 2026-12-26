"""
evals/sitting/places.py — the places of the owner's sitting (the S-15 spec, definition 16 (i)): a field, or a stretch of
a page's words, where more than half of the runs one model has give one reading and ds@v2 another, as edit_burden@v3
compares them, whatever the other model or V2 reads; a stretch stroke and a hyphen are one dash in that vote as they
are on the page (cards.looked). Runs that disagree among themselves, no reading having more than half, make no place. A
lost item-run is no run here; a call the model failed counts among the runs and reads nothing, while a null field of an
answered call is a reading.

Beside those readings stands, whoever gave it, every value that could fail a setup in one run, a wrong year or a value
that is not printed (definition 16 (ii)), and item01's five spans stand in both drafts' readings.
"""

import dataclasses
import itertools
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass

from evals.decision.readings import Event, photo_of
from evals.ds_v2.compare import agreement_form
from evals.ds_v2.spans import wording
from evals.item_scores import record_values
from evals.references import PageReference, Reference
from evals.runner import Execution
from evals.scoring import METADATA_BURDEN, strict_operand, word_tokens
from evals.sitting.cards import HIDDEN, Card, Case, Reading, looked, place_case, shown, told_apart
from evals.words import PARTS, Alternatives, Difference, Region, Wording, joined, majority, reading, regions, usual

CONTEXT = 5  # words on each side of a place, as many as the kit's page gives a span
Held = Sequence[tuple[Execution, Event]]  # what could fail a setup, each with its run


def by_model(runs: Iterable[Execution]) -> list[list[Execution]]:
    """One model's runs together, whatever their effort: 9 of an item, or 6 of Opus's metadata."""
    found: dict[str, list[Execution]] = {}
    for run in runs:
        found.setdefault(run.item_run.setup.model, []).append(run)
    return list(found.values())


def field_cases(
    reference: Reference, runs: Sequence[Execution], held: Held, photos: tuple[str, ...], seed: int
) -> list[Case]:
    """The places among an item's fields; no lone stroke can stand in one, since compose.py drops it."""
    cases = []
    for name in METADATA_BURDEN:
        others = [value for group in by_model(runs) for value in _most_read([_value(run, name) for run in group])]
        others += [_value(run, name) or "" for run, event in held if event.where == name]
        told = told_apart(Reading(shown(reference.fields[name])), [Reading(shown(value)) for value in others])
        if len(told) > 1:
            card = Card("", "field", reference.item, photos, name)
            cases.append(place_case(card, f"{reference.item}/{name}", told, seed))
    return cases


def _value(run: Execution, name: str) -> str | None:
    """The field as the run gives it, a list one entry a line, "" for null; None for a call that gave none at all."""
    metadata = run.result.metadata
    if metadata is None or metadata.result is None:
        return None
    value = record_values(metadata.result)[name]
    return value if isinstance(value, str) else "\n".join(value or ())


def _most_read(values: Sequence[str | None]) -> list[str]:
    """The value that more than half of the runs give, as most of those write it; empty when there is none."""
    forms: dict[str, Counter[str]] = {}
    for value in values:
        if value is not None:
            forms.setdefault(strict_operand(value), Counter())[value] += 1
    return [usual(found) for found in forms.values() if 2 * found.total() > len(values)]


@dataclass(frozen=True)
class _Place:
    region: Region
    part: str
    readings: tuple[Reading, ...]


def page_cases(
    reference: Reference,
    page: PageReference,
    runs: Sequence[Execution],
    held: Held,
    again: Sequence[Alternatives],
    seed: int,
) -> tuple[list[Case], int]:
    """The places on a page, top to bottom, and how many are left out because their readings look alike. `again` are
    item01's spans; keywords where the item prints none are words read at the page's end."""
    name, mine = f"{reference.item}/{page.photo}", wording(page)
    readers, exact = (
        [majority(mine, [_read(run, reference, name, form) for run in group]) for group in by_model(runs)]
        for form in (looked, str)
    )
    readers += [
        found for run, event in held if event.where == "keywords" for found in _added(mine, run, name, reference)
    ]
    spans = [tuple(map(_shown, span)) for span in again]
    whole = [tuple(itertools.chain(*span)) for span in spans]
    shown_here = [*((one,) for reader in readers for one in reader), *whole]
    # A stretch that only the exact characters tell from ds@v2's looks the same: counted here, and charged as ever.
    apart = regions([*shown_here, *((one,) for reader in exact for one in reader)])
    places, alike = [], sum(not any(map(region.own, shown_here)) for region in apart)
    for region in regions(shown_here):
        found = [own for read in (*readers, *itertools.chain(*spans)) if (own := region.own(read))]
        told = told_apart(_as_read(mine, region, ()), [_as_read(mine, region, own) for own in found])
        if len(told) > 1:
            parts = [word.part for word in mine.words[region.start : region.end]] or [
                one.part for own in found for one in own
            ]
            places.append(_Place(region, min(parts, key=PARTS.index), told))
        else:
            alike += 1
    cases = []
    for number, (place, (before, after, lower)) in enumerate(zip(places, _around(mine, places), strict=True), start=1):
        either = any(place.region.own(span) for span in whole)
        card = Card("", "words", reference.item, (name,), place.part, (), before, after, lower, either)
        cases.append(place_case(card, f"{name}#{number}", place.readings, seed))
    return cases, alike


def _read(run: Execution, reference: Reference, name: str, form: Callable[[str], str]) -> Wording | None:
    """The page as the run reads it, its texts in this form; None when its call failed or gave no text."""
    pages = run.result.abstract.pages if run.result.abstract is not None else ()
    (found,) = [outcome.page for outcome in pages if photo_of(outcome, reference) == name]
    if found is None:
        return None
    parts = {"header": found["header"], "text": found["text"], "keywords": found["keywords"]}
    read = Wording({part: form(text or "") for part, text in parts.items()})
    return read if read.words else None


def _added(mine: Wording, run: Execution, name: str, reference: Reference) -> list[tuple[Difference, ...]]:
    """The keywords that the run gives the page, though the item prints none."""
    read = _read(run, reference, name, looked)
    text = read.parts["keywords"] if read is not None else ""
    if not text:
        return []
    end = len(mine.words)
    return [(Difference(end, end, "keywords", tuple(word_tokens(strict_operand(text))), text),)]


def _shown(found: Iterable[Difference]) -> tuple[Difference, ...]:
    """A draft's differences as they are shown and, once chosen, stored (`looked`)."""
    texts = [(one, looked(one.text)) for one in found]
    return tuple(
        dataclasses.replace(one, text=text, tokens=tuple(word_tokens(strict_operand(text)))) for one, text in texts
    )


def _as_read(mine: Wording, region: Region, own: tuple[Difference, ...]) -> Reading:
    return Reading(looked(agreement_form(reading(mine, region, own)) or ""), own)


def _around(mine: Wording, places: Sequence[_Place]) -> list[tuple[str, str, bool]]:
    """Of each place the words before and after it in its part, every other place there as one HIDDEN, and whether more
    of the page's other words stand before it than after it: nothing here tells one of its readings from another."""
    units: list[tuple[str, str | _Place]] = []
    at = 0
    for place in places:
        units += [(mine.words[i].part, looked(mine.written(i, i + 1))) for i in range(at, place.region.start)]
        units.append((place.part, place))
        at = place.region.end
    units += [(mine.words[i].part, looked(mine.written(i, i + 1))) for i in range(at, len(mine.words))]
    words = [isinstance(unit, str) for _, unit in units]

    def beside(found: Iterable[tuple[str, str | _Place]], part: str) -> list[str]:
        same = itertools.takewhile(lambda unit: unit[0] == part, found)
        return [unit if isinstance(unit, str) else HIDDEN for _, unit in itertools.islice(same, CONTEXT)]

    around = []
    for number, (part, unit) in enumerate(units):
        if not isinstance(unit, str):
            before = beside(reversed(units[:number]), part)[::-1]
            lower = 2 * sum(words[:number]) > sum(words)
            around.append((joined(before), joined(beside(units[number + 1 :], part)), lower))
    return around


def contested(cases: Iterable[Case]) -> dict[str, frozenset[str]]:
    """Per page the words, as the scorers compare them, that tell the readings of its places apart."""
    found: dict[str, frozenset[str]] = {}
    for case in cases:
        if case.card.kind == "words":
            read = [frozenset(word_tokens(strict_operand(text))) for text in case.card.readings]
            name = case.card.photos[0]
            found[name] = found.get(name, frozenset()) | (frozenset.union(*read) - frozenset.intersection(*read))
    return found


def forced(spans: Mapping[str, Mapping[str, Alternatives]], page: str, ids: Sequence[str]) -> list[Alternatives]:
    return [span for unit, span in spans.get(page, {}).items() if unit in ids]
