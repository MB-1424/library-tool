"""A page as words (evals/words.py), by which the owner's sitting finds its places and a reference takes a chosen
reading: every word keeps the characters it came from, the page changed by all that another text reads otherwise is that
text, a majority needs more than half, and a stretch holds what touches it and nothing beside it. Made-up words (R-10).
"""

import itertools
import random
from collections import Counter
from collections.abc import Callable

import pytest

from evals.scoring import page_operand, strict_operand, word_tokens
from evals.words import Difference, Region, Wording, differences, majority, mixes, reading, regions, usual

CHARACTERS = (
    *"abcابتأآؤئىة0123٣٤.,،؛;:()\"'«»?!ـ-",
    *" \n  " * 2,
    *("\u066b", "\u064b", "\u0651", "\u0670", "و\u0654", "ا\u0653", "ى\u0654", "\u0615", "\u00a0", "\u200f", "\u2013"),
)
WORDS = ("alpha", "beta.", "gamma", "delta,", "eps", "zeta", "-", "ـ", "eta", "theta:")
MARKED = (*WORDS, "(alpha", "«gamma", "eta»", '"zeta"', "(", "beta (", "delta،eps", "eps[zeta]")  # words that touch
PARTS = ("header", "text", "keywords")


@pytest.fixture
def pick() -> Callable[[tuple[str, ...], int, str], str]:
    rng = random.Random(20261224)  # noqa: S311 - made-up words, nothing secret

    def words(found: tuple[str, ...], most: int, between: str) -> str:
        return between.join(rng.choice(found) for _ in range(rng.randrange(most)))

    return words


def _page(text: str, **parts: str) -> Wording:
    return Wording({"text": text, **parts})


def test_the_words_are_the_scorers_own_and_each_keeps_its_characters(
    pick: Callable[[tuple[str, ...], int, str], str],
) -> None:
    same = str.maketrans({"،": ",", "\u066b": ","})  # one between two digits is read as the other, alone it is not
    for _ in range(4_000):
        text = pick(CHARACTERS, 40, "")
        page = _page(text)
        assert page.tokens == word_tokens(strict_operand(text))
        assert strict_operand(page.written(0, len(page.words))) == strict_operand(text)
        for number, word in enumerate(page.words):
            own = strict_operand(page.written(number, number + 1))
            assert own.translate(same) == word.token.translate(same), text
            cut = page.cut(Region(number, len(page.words)))  # a stretch of the page alone has the same words
            assert [one.translate(same) for one in cut.tokens] == [
                one.translate(same) for one in page.tokens[number:]
            ], text


def test_a_page_changed_by_all_that_another_reads_otherwise_is_the_other(
    pick: Callable[[tuple[str, ...], int, str], str],
) -> None:
    for _ in range(4_000):
        mine, other = _page(pick(WORDS, 9, " ")), _page(pick(WORDS, 9, " "))
        assert Wording(mine.changed(differences(mine, other))).tokens == other.tokens
        mine, other = (Wording({part: pick(WORDS, 5, " ") for part in PARTS}) for _ in range(2))
        for one in differences(mine, other):  # never one reading over two parts of the page
            assert len({word.part for word in mine.words[one.start : one.end]}) < 2
        mine, other = (Wording({part: pick(MARKED, 5, " ") for part in PARTS}) for _ in range(2))
        made = mine.changed(differences(mine, other))  # wherever the other has each word, header, text or keywords
        assert strict_operand(page_operand(**made)) == strict_operand(page_operand(**other.parts))


@pytest.mark.parametrize(
    ("mine", "other"),
    [
        ("alpha (beta gamma)", "alpha beta gamma)"),  # the mark that ended "alpha" touched the next word
        ("alpha (beta gamma)", "alpha [beta gamma)"),
        ("alpha (beta gamma)", "alpha, beta gamma)"),
        ("alpha beta gamma", "alpha «beta gamma"),
        ("alpha (beta gamma", "alpha (gamma"),
        ("alpha (gamma", "alpha (beta gamma"),
        ("alpha،beta gamma", "alpha beta gamma"),
        ("alpha،beta gamma", "alphas،beta gamma"),
        ("alpha، beta gamma", "alphas، beta gamma"),
    ],
)
def test_a_chosen_reading_keeps_two_words_apart_and_a_bracket_at_its_word(mine: str, other: str) -> None:
    page = _page(mine)
    found = differences(page, _page(other))
    assert page.changed(found)["text"] == other
    assert reading(page, Region(0, len(page.words)), found) == other  # shown as it would be stored


def test_a_word_is_compared_with_its_own_and_not_with_its_neighbour() -> None:
    mine = _page("alpha beta gamma delta", header="Head", keywords="one; two")
    other = _page("alpha betas gamma-delta", header="Head line", keywords="one; two")
    found = [(one.part, one.start, one.end, one.text) for one in differences(mine, other)]
    assert found == [("header", 1, 1, "line"), ("text", 2, 3, "betas"), ("text", 3, 5, "gamma-delta")]
    assert mine.changed(differences(mine, other)) == other.parts
    assert mine.changed(()) == mine.parts and _page("").changed(()) == dict.fromkeys(PARTS)


def test_a_word_too_many_is_one_difference_on_a_long_page_of_common_words() -> None:
    words = "one two three four five six".split() * 40  # over 200 words: difflib would drop the common ones
    (found,) = differences(_page(" ".join(words)), _page(" ".join([*words[:121], "extra", *words[121:]])))
    assert (found.start, found.end, found.text) == (121, 121, "extra")


def test_a_majority_is_more_than_half_of_the_runs_failed_ones_among_them() -> None:
    mine, other, third = _page("alpha beta gamma"), _page("alpha  BETA  gamma"), _page("alpha Beta gamma")
    assert majority(mine, [other] * 4 + [mine] * 4) == ()
    (found,) = majority(mine, [other] * 5 + [mine] * 4)
    assert (found.start, found.end, found.tokens, found.text) == (1, 2, ("BETA",), "BETA")
    assert majority(mine, [other] * 4 + [None] * 4) == () and majority(mine, [other] * 4 + [None] * 3) == (found,)
    assert majority(mine, [other] * 4 + [third] * 4) == ()  # eight read otherwise, no reading has more than half
    assert usual(Counter("babac")) == "a"


def test_stretches_hold_what_touches_and_leave_neighbours_apart() -> None:
    def at(start: int, end: int) -> Difference:
        return Difference(start, end, "text", ("x",), "x")

    assert regions([[at(1, 2)], [at(2, 3)]]) == [Region(1, 2), Region(2, 3)]  # two words side by side
    assert regions([[at(1, 3)], [at(2, 4)]]) == [Region(1, 4)]  # a word in common
    assert regions([[at(2, 2)], [at(2, 3)]]) == [Region(2, 3)]  # read just before a word that is read otherwise
    assert regions([[at(2, 2)], [at(4, 5)]]) == [Region(2, 2), Region(4, 5)]
    assert regions([[at(1, 2), at(5, 6)], [at(3, 4)]]) == [Region(1, 6)]  # one reader's own stay together
    page = _page("a b c d e f")
    assert reading(page, Region(1, 6), [at(1, 2), at(5, 6)]) == "x c d e x" and Region(1, 2).own([at(1, 1)]) == (
        at(1, 1),
    )


def test_a_page_is_mixed_from_its_stretches_each_read_whole_one_way_or_the_other() -> None:
    page = _page("one two. three four. five six")
    both = differences(page, _page("one two - three four - five six"))  # one reader's two marks: one stretch
    last = differences(page, _page("one two. three four. five sixth"))
    texts = [parts["text"] for parts in mixes(page, (), [((), both), ((), last)])]
    assert texts == [
        "one two. three four. five six",
        "one two. three four. five sixth",
        "one two - three four - five six",
        "one two - three four - five sixth",
    ]
    made = differences(page, _page("one two. three four. five seven"))
    texts = [parts["text"] for parts in mixes(page, made, [((), last)])]  # changed where the stretch is: a third way
    assert texts == [f"one two. three four. five {word}" for word in ("seven", "six", "sixth")]
    with pytest.raises(ValueError, match="read two ways at once"):
        page.changed(itertools.chain(made, last))
