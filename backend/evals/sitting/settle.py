"""
evals/sitting/settle.py — what the owner's answers settle (the S-15 spec, definition 16; AC-7 and AC-8), and with it the
signal that lets the scoring start: `settled` gives evals/decision/ its Sitting only once every card has an answer, and
refuses before that without opening one stored output. It then finds the cards again in the stored runs, which must be
the ones that were answered, and holds eval/ds-v2.1/ against what the answers make of ds@v2.

- A reading other than ds@v2's own changes ds@v2.1; "neither" and "cannot tell" change nothing and are listed.
- item01's five spans alone: "cannot tell" accepts every reading shown, for each setup and for V2 alike (decision 2 of
  CLAUDE_V3_HISTORY_2026Q4.md [DOC r57]); the dataset stays as it is there too.
- A page event answered "no", and a wrong year or invented value that the reference holds once corrected, are no events:
  they count in no gate, on ds@v2.1 and on ds@v2 alike. "Yes" and "cannot tell" let a page event count.
"""

import hashlib
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from evals.dataset import reference_of, reference_path
from evals.decision.readings import PAGE_EVENTS, Event, Sitting
from evals.ds_v2.compare import JSON
from evals.references import DS_V2, DS_V2_1
from evals.sitting import ANSWERS_NAME, CARDS_NAME, SHOWN_AGAIN, SittingError
from evals.sitting.answers import Answer, read_answers, read_cards, sha256_of_text, standing
from evals.sitting.cards import NEITHER, NO, UNSURE, YES, Case
from evals.sitting.corrected import Changes, compose_corrected, problems_with
from evals.sitting.gather import Gathered, first_run, gather
from evals.sitting.search import held_events
from evals.words import Alternatives
from libtool.extraction.settings import ExtractionSettings


@dataclass(frozen=True)
class Settled:
    """What the sitting settled; ds@v2.1's files by their path below eval/, none when no value changes; and how many
    cards there are and how many of the answers change a value."""

    sitting: Sitting
    files: Mapping[str, bytes]
    cards: int
    changing: int


def settled(
    runs: Path, root: Path, step: str, extraction: ExtractionSettings, again: Sequence[str] = SHOWN_AGAIN
) -> Sitting:
    """For the scoring: raises SittingError while the sitting is not over, or while eval/ds-v2.1/ is not what its
    answers make."""
    found = settle(runs, root, step, extraction, again)
    problems = problems_with(root, found.files)
    if problems:
        raise SittingError(f"the sitting's answers and {DS_V2_1} differ: {'; '.join(problems)}: evals.sitting write")
    return found.sitting


def settle(
    runs: Path, root: Path, step: str, extraction: ExtractionSettings, again: Sequence[str] = SHOWN_AGAIN
) -> Settled:
    text, answers, made_from, unreadable = _over(runs, step)
    found = gather(runs, root, step, extraction, again)
    if found.text != text:
        raise SittingError(f"{step}'s stored runs do not give the cards that were answered")
    changes, cleared, accepted = Changes(), set[Event](), dict[str, list[Alternatives]]()
    for case in found.cases:
        card, given = case.card, answers[case.card.code]
        if card.kind in PAGE_EVENTS:
            cleared |= set(case.events) if given.answer == NO else set()
        elif given.answer == UNSURE and card.either:
            accepted.setdefault(card.photos[0], []).append(case.changes)
        elif given.answer not in (NEITHER, UNSURE) and card.answers.index(given.answer) != case.own:
            _change(changes, case, given)
    files = compose_corrected(root, changes, made_from, _decisions(answers, found.cases), extraction)
    cleared |= _no_longer(found, changes, files, extraction)
    sitting = Sitting(
        dataset=DS_V2_1 if files else DS_V2,
        cleared=frozenset(cleared),
        made={page: tuple(made) for page, made in changes.words.items()},
        accepted={page: tuple(spans) for page, spans in accepted.items()},
        made_from=made_from,
        lines=tuple(_lines(found, answers, unreadable)),
    )
    return Settled(sitting, files, len(found.cases), sum(map(len, changes.provenance.values())))


def _over(runs: Path, step: str) -> tuple[str, dict[str, Answer], dict[str, str], int]:
    """The cards' text, each card's answer, both files by their SHA-256, and the log's lines that cannot be read."""
    begins = f"the owner's blind sitting on {step}'s run is not over"
    folder = first_run(runs, step)
    if folder is None or not (folder / "raw" / CARDS_NAME).is_file():
        raise SittingError(f"{begins}: {'it has no cards yet' if folder else 'no run is finished'}")
    raw = folder / "raw"
    text, cards = read_cards(raw)
    sha256 = sha256_of_text(text)
    given, unreadable = read_answers(raw)
    answers = standing(given, sha256, cards)
    if len(answers) < len(cards):
        raise SittingError(f"{begins}: {len(cards) - len(answers)} of {len(cards)} cards have no answer")
    log = raw / ANSWERS_NAME
    answered = hashlib.sha256(log.read_bytes() if log.is_file() else b"").hexdigest()
    return text, answers, {"run": folder.name, "cards_sha256": sha256, "answers_sha256": answered}, unreadable


def _change(changes: Changes, case: Case, given: Answer) -> None:
    card, number = case.card, case.card.answers.index(given.answer)
    entry: JSON = {"choice": "sitting", "card": card.code, "time": given.time}
    if card.kind == "field":
        changes.fields[card.item, card.where] = card.readings[number]
        changes.provenance.setdefault(card.item, {})[card.where] = entry
    else:
        changes.words.setdefault(card.photos[0], []).extend(case.changes[number])
        photo = card.photos[0].removeprefix(f"{card.item}/")
        changes.provenance.setdefault(card.item, {})[f"{photo}/words/{card.code}"] = entry


def _no_longer(
    found: Gathered, changes: Changes, files: Mapping[str, bytes], extraction: ExtractionSettings
) -> set[Event]:
    """The wrong years and invented values that the corrected references no longer show. A page event that they show
    and ds@v2 did not has stood before nobody, so it stops the scoring."""
    gone: set[Event] = set()
    for item in changes.items:
        own = [run for run in found.feeding if run.item_run.item == item]
        data = files[reference_path(item, DS_V2_1)]
        corrected = reference_of(json.loads(data), hashlib.sha256(data).hexdigest(), found.dataset.photo_sha256)
        before, after = (
            {event for _, event in held_events(own, reference, extraction)}
            for reference in (found.dataset.references[item], corrected)
        )
        if any(event.kind in PAGE_EVENTS for event in after - before):
            raise SittingError(f"{item}: once corrected it shows a page event that no card asked about")
        gone |= {event for event in before - after if event.kind not in PAGE_EVENTS}
    return gone


def _decisions(answers: Mapping[str, Answer], cases: Sequence[Case]) -> JSON:
    """What the manifest keeps of the answers: counts and times."""
    times = sorted(given.time for given in answers.values())
    counts = Counter(_said(case, answers[case.card.code]) for case in cases)
    return {
        "decided_by": "the owner",
        "first": times[0] if times else None,
        "last": times[-1] if times else None,
        "cards": len(cases),
        "by_answer": dict(sorted(counts.items())),
    }


def _said(case: Case, given: Answer) -> str:
    if case.card.kind in PAGE_EVENTS:
        return {YES: "an error of the reading", NO: "printed so"}.get(given.answer, "an event that cannot be told")
    if given.answer in (NEITHER, UNSURE):
        return given.answer
    return f"{DS_V2}'s reading" if case.card.answers.index(given.answer) == case.own else "another reading"


def _lines(found: Gathered, answers: Mapping[str, Answer], unreadable: int) -> list[str]:
    """What the report says of the sitting: ids and counts, never a value (R-10)."""
    said: dict[str, list[str]] = {}
    for case in found.cases:
        card = case.card
        name = f"{card.item}/{card.where}" if card.kind == "field" else card.photos[0]
        kind = f"{card.kind} " if card.kind in PAGE_EVENTS else ""
        group = _said(case, answers[card.code])
        if card.either and group == UNSURE:
            group = "cannot tell, so every reading shown is accepted there"
        said.setdefault(group, []).append(f"{kind}{name} (card {card.code})")
    lines = [f"{len(found.cases)} cards answered"]
    lines += [f"{group}: {len(names)}: {', '.join(names)}" for group, names in sorted(said.items())]
    if unreadable:
        lines.append(f"lines of the save log that cannot be read and count as no answer: {unreadable}")
    return [*lines, f"places not shown because their readings look alike, still charged: {found.alike}"]
