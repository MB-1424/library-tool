"""
evals/sitting/answers.py — the sitting's two files, both in the raw/ folder of the step's first finished run
(gitignored, R-10): cards.json, written once and sealed as that run's own files are (evals/blind.py), since its texts
are what models read; and answers.jsonl, the save log, to which each answer is added at once and on the disk before the
page moves on, so that the owner can stop at any time. A line of it holds a card's code, the answer, the time and the
SHA-256 of the cards it was given on, and nothing else; a card's last line counts, so an answer can be changed.
"""

import hashlib
import json
import os
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from evals.blind import opened
from evals.sitting import ANSWERS_NAME, CARDS_NAME, SittingError
from evals.sitting.cards import Card, card_facts, card_of

KIND = "sitting cards"


@dataclass(frozen=True)
class Answer:
    card: str
    answer: str
    time: str
    cards: str


def cards_text(facts: Mapping[str, object], cards: Sequence[Card]) -> str:
    """What cards.json holds: the same for the same runs, so that a later search can be held against it."""
    held = {"kind": KIND, **facts, "cards": [card_facts(card) for card in cards]}
    return json.dumps(held, ensure_ascii=False, sort_keys=True) + "\n"


def sha256_of_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def read_cards(raw: Path) -> tuple[str, tuple[Card, ...]]:
    """cards.json's text and its cards."""
    try:
        text = opened((raw / CARDS_NAME).read_text(encoding="utf-8"))
        held = json.loads(text)
        if held["kind"] != KIND:
            raise ValueError
        return text, tuple(card_of(card) for card in held["cards"])
    except OSError, ValueError, KeyError, TypeError:  # its own text could quote a reading (R-10)
        raise SittingError(f"{raw.parent.name}/raw/{CARDS_NAME} cannot be read") from None


def read_answers(raw: Path) -> tuple[list[Answer], int]:
    """Every answer in the order it was given, and how many lines cannot be read."""
    path = raw / ANSWERS_NAME
    if not path.is_file():
        return [], 0
    found: list[Answer] = []
    lines = path.read_text(encoding="utf-8", errors="replace").split("\n")
    for line in filter(None, lines):
        try:
            held = json.loads(line)
            found.append(Answer(held["card"], held["answer"], held["time"], held["cards"]))
        except ValueError, KeyError, TypeError:
            continue
    return found, len(list(filter(None, lines))) - len(found)


def append_answer(raw: Path, answer: Answer) -> None:
    """One line, on the disk before this returns; after a line that a crash cut short, on a line of its own."""
    line = {"card": answer.card, "answer": answer.answer, "time": answer.time, "cards": answer.cards}
    with (raw / ANSWERS_NAME).open("a+b") as handle:
        if handle.tell():
            handle.seek(-1, os.SEEK_END)
            cut = handle.read(1) != b"\n"
        else:
            cut = False
        handle.write((("\n" if cut else "") + json.dumps(line) + "\n").encode("utf-8"))
        handle.flush()
        os.fsync(handle.fileno())


def standing(answers: Sequence[Answer], sha256: str, cards: Sequence[Card]) -> dict[str, Answer]:
    """Each card's last answer, of those given on these very cards and that such a card can have."""
    can_be = {card.code: card.answers for card in cards}
    return {a.card: a for a in answers if a.cards == sha256 and a.answer in can_be.get(a.card, ())}
