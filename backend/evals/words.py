"""
evals/words.py — a page as words (CLAUDE_V3 §3.1; the S-15 spec, definition 16): each word as it is written beside the
word the scorers compare, where another text of the page reads otherwise, what most of a model's runs read alike there,
and the page with chosen readings in its words' place.

The comparison is edit_burden@v3's own (strict_operand and its words, evals/scoring.py), so nothing is found that is not
charged; what is shown or stored keeps the text's own letters, as ds@v2 holds them (compare.agreement_form; R-17). Pure:
no file, nothing printed (R-10).
"""

import dataclasses
import difflib
import functools
import itertools
import unicodedata
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass

from evals.ds_v2.compare import agreement_form
from evals.scoring import distance, strict_operand, word_tokens

PARTS = ("header", "text", "keywords")  # a page's, in the order page_operand joins them
Parts = dict[str, str | None]


@dataclass(frozen=True)
class Word:
    """A word as the scorers compare it, and where it stands in its part's text."""

    part: str
    start: int
    end: int
    token: str


class Wording:
    """A page's header, text and keywords as words, top to bottom; a part that is null has none."""

    def __init__(self, parts: Mapping[str, str | None]) -> None:
        self.parts = {part: agreement_form(parts.get(part)) or "" for part in PARTS}
        self.words = [word for part, text in self.parts.items() for word in _words(part, text)]
        self.tokens = [word.token for word in self.words]

    def written(self, start: int, end: int) -> str:
        """The words from `start` up to `end` as the page has them, two parts' with a space between."""
        pieces = []
        for part, found in itertools.groupby(self.words[start:end], key=lambda word: word.part):
            words = list(found)
            pieces.append(self.parts[part][words[0].start : words[-1].end].strip())
        return " ".join(pieces)

    def changed(self, differences: Iterable[Difference]) -> Parts:
        """The page's parts with these read in place of its own words, as ds@v2 holds a text; an empty one is null."""
        parts = dict(self.parts)
        ordered = sorted(differences, key=lambda one: (one.start, one.end))
        if any(one.end > after.start for one, after in itertools.pairwise(ordered)):
            raise ValueError("a word read two ways at once")
        for found in reversed(ordered):
            text = parts[found.part]
            if found.start == found.end:
                before = [word.end for word in self.words[: found.start] if word.part == found.part]
                at = before[-1] if before else 0
                parts[found.part] = joined((text[:at], found.text, text[at:].lstrip()))
            else:
                first, last = self.words[found.start], self.words[found.end - 1]
                left, right = text[: first.start] + found.text, text[last.end :]
                # A word ends with the mark after it, which may touch the next one ("one (two"): the page's own spacing
                # stays while the word ends as it did, else "one two" would become one word.
                same = found.text[-1:] == text[last.end - 1]
                parts[found.part] = left + right if same else joined((left, right.lstrip()))
        return {part: agreement_form(text) for part, text in parts.items()}

    def cut(self, region: Region) -> Wording:
        """The region as a page of its own."""
        parts: dict[str, str | None] = {}
        for part, found in itertools.groupby(self.words[region.start : region.end], key=lambda word: word.part):
            words = list(found)
            parts[part] = self.parts[part][words[0].start : words[-1].end]
        return Wording(parts)


@dataclass(frozen=True)
class Difference:
    """Another reading of a page's words from `start` up to `end` (none of them: words read between two of its own): as
    the scorers compare it, as it is written, empty where nothing is read, and the part of the page it stands in."""

    start: int
    end: int
    part: str
    tokens: tuple[str, ...]
    text: str


@dataclass(frozen=True)
class Region:
    """A stretch of the page's words that somebody reads otherwise."""

    start: int
    end: int

    def own(self, read: Iterable[Difference]) -> tuple[Difference, ...]:
        """Those of a reader's differences that stand in it; none begins in it and ends after it (`regions`)."""
        return tuple(one for one in read if self.start <= one.start and one.end <= self.end)


def differences(mine: Wording, other: Wording) -> tuple[Difference, ...]:
    """Every run of words that `other` reads otherwise than `mine`, in page order."""
    matcher = difflib.SequenceMatcher(None, mine.tokens, other.tokens, autojunk=False)  # autojunk drops common words
    found = []
    for kind, i1, i2, j1, j2 in matcher.get_opcodes():
        for a, b, c, d in _pieces(mine, other, i1, i2, j1, j2) if kind != "equal" else ():
            if mine.tokens[a:b] != other.tokens[c:d]:
                part = mine.words[a].part if b > a else _part_between(mine, a, other.words[c].part)
                found.append(Difference(a, b, part, tuple(other.tokens[c:d]), other.written(c, d)))
    return tuple(found)


def majority(mine: Wording, runs: Sequence[Wording | None]) -> tuple[Difference, ...]:
    """What more than half of the runs read otherwise and alike, as most of those write it; a run that gave no text
    counts among the runs and reads nothing."""
    found: dict[tuple[int, int, tuple[str, ...]], Counter[tuple[str, str]]] = {}
    for run in runs:
        for one in differences(mine, run) if run is not None else ():
            found.setdefault((one.start, one.end, one.tokens), Counter())[one.part, one.text] += 1
    kept = []
    for (start, end, tokens), forms in sorted(found.items()):
        if 2 * forms.total() > len(runs):
            part, text = usual(forms)
            kept.append(Difference(start, end, part, tokens, text))
    return tuple(kept)


def usual[Form: (str, tuple[str, str])](forms: Counter[Form]) -> Form:
    """The most frequent form; of two as frequent the first in their own order, whoever gave it."""
    return min(forms, key=lambda form: (-forms[form], form))


def regions(groups: Iterable[Sequence[Difference]]) -> list[Region]:
    """The stretches of the page that hold these differences, in page order: a group's own stay in one stretch, with the
    words between them, and so do two groups that touch a word in common or, for words read between two of the page's,
    one beside them; two neighbouring words read otherwise by groups of their own stay two."""
    extents = [
        (min(low), max(high), min(one.start for one in group), max(one.end for one in group))
        for group in groups
        if group
        for low, high in [zip(*map(_reach, group), strict=True)]
    ]
    found: list[tuple[int, Region]] = []
    for low, high, start, end in sorted(extents):
        if found and low <= found[-1][0]:
            furthest, last = found.pop()
            high, start, end = max(high, furthest), min(start, last.start), max(end, last.end)
        found.append((high, Region(start, end)))
    return [region for _, region in found]


def reading(mine: Wording, region: Region, own: Iterable[Difference]) -> str:
    """The region as a reader with these differences there has it, and as the page would hold it (`changed`)."""
    moved = (dataclasses.replace(one, start=one.start - region.start, end=one.end - region.start) for one in own)
    return joined(text or "" for text in mine.cut(region).changed(moved).values())


def joined(pieces: Iterable[str]) -> str:
    """Texts that follow one another on a page, as one: a space between two, but none after a mark that opens."""
    whole = ""
    for piece in filter(None, pieces):
        whole += piece if not whole or unicodedata.category(whole[-1]) in {"Ps", "Pi"} else f" {piece}"
    return whole


# One stretch of a page's words in each way it may be read, by its differences from the page; () is the page's own way.
Alternatives = tuple[tuple[Difference, ...], ...]


def mixes(mine: Wording, made: Sequence[Difference], spans: Sequence[Alternatives]) -> list[Parts]:
    """The page with the changes `made`, in every mix of the spans' alternatives: its parts, those of the changes alone
    first. A span is read whole one way or the other; one that a change touches may be read as changed too."""
    together = [tuple(itertools.chain(*span)) for span in spans]
    choices = []
    for region in regions([*((one,) for one in made), *together]):
        here = [span for span, all_of_it in zip(spans, together, strict=True) if region.own(all_of_it)]
        ways = [tuple(itertools.chain(*mix)) for mix in itertools.product(*here)] if here else []
        choices.append(list(dict.fromkeys([region.own(made), *ways])))
    return [mine.changed(itertools.chain(*mix)) for mix in itertools.product(*choices)]


def _words(part: str, text: str) -> Iterator[Word]:
    """The scorers' words of the text, each with the characters it came from: strict_operand drops a mark or a space or
    replaces one character by one, so its characters stand in the text's own order."""
    if not text:
        return
    starts = [at for at, char in enumerate(text) if at == 0 or unicodedata.category(char) != "Mn"]
    places = [
        (start, end)
        for start, end in zip(starts, [*starts[1:], len(text)], strict=True)
        for _ in _operand(text[start:end])
    ]
    tokens = word_tokens(strict_operand(text))
    if sum(map(len, tokens)) != len(places):
        raise ValueError("a text whose words cannot be told in it")
    at = 0
    for token in tokens:
        yield Word(part, places[at][0], places[at + len(token) - 1][1], token)
        at += len(token)


@functools.lru_cache(maxsize=4_096)
def _operand(character: str) -> str:
    return strict_operand(character)


def _pieces(mine: Wording, other: Wording, i1: int, i2: int, j1: int, j2: int) -> Iterator[tuple[int, int, int, int]]:
    """A run of words read otherwise, cut wherever a space of the one lines up with a space of the other, so that a word
    is compared with its own and never judged with its neighbour; and cut between two parts of either page."""
    left, right = " ".join(mine.tokens[i1:i2]), " ".join(other.tokens[j1:j2])
    a, c = i1, j1
    for i, j, size in difflib.SequenceMatcher(None, left, right, autojunk=False).get_matching_blocks():
        for at in range(size):
            if left[i + at] == " ":
                b, d = i1 + left[: i + at].count(" ") + 1, j1 + right[: j + at].count(" ") + 1
                yield from _by_part(mine, other, a, b, c, d)
                a, c = b, d
    yield from _by_part(mine, other, a, i2, c, j2)


def _by_part(mine: Wording, other: Wording, a: int, b: int, c: int, d: int) -> Iterator[tuple[int, int, int, int]]:
    """Words of two parts, the page's own or the other's, cut between them where the two sides fit best."""

    def misfit(cut: tuple[int, int]) -> int:
        at, there = cut
        sides = ((mine.tokens[a:at], other.tokens[c:there]), (mine.tokens[at:b], other.tokens[there:d]))
        return sum(distance(" ".join(own), " ".join(read)) for own, read in sides)

    own_end, end = _part_end(mine, a, b), _part_end(other, c, d)
    if own_end < b:
        cut = min(((own_end, there) for there in range(c, d + 1)), key=misfit)
    elif end < d:
        cut = min(((at, end) for at in range(a, b + 1)), key=misfit)
    else:
        yield a, b, c, d
        return
    yield from _by_part(mine, other, a, cut[0], c, cut[1])
    yield from _by_part(mine, other, cut[0], b, cut[1], d)


def _part_end(page: Wording, start: int, end: int) -> int:
    """Where the part that the word at `start` stands in ends, at most `end`."""
    return next((at for at in range(start, end) if page.words[at].part != page.words[start].part), end)


def _part_between(mine: Wording, at: int, read_in: str) -> str:
    """The part that words read between two of the page's own stand in: the one they were read in, as far as the words
    beside them leave the page's order as it is."""
    first = PARTS.index(mine.words[at - 1].part) if at > 0 else 0
    last = PARTS.index(mine.words[at].part) if at < len(mine.words) else len(PARTS) - 1
    return PARTS[min(max(PARTS.index(read_in), first), last)]


def _reach(one: Difference) -> tuple[int, int]:
    """The words a difference touches, as odd numbers with the gaps between them even: its own, or the two beside words
    read between them."""
    return (2 * one.start - 1, 2 * one.start + 1) if one.start == one.end else (2 * one.start + 1, 2 * one.end - 1)
