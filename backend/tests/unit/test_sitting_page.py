"""The blind page's pages (AC-7; evals/sitting/views.py), each made from its card alone: a button posts the answer that
stands beside it, what the readings differ in is marked and named, a value is text and never markup, the photo shows
the half that the place stands in, and the notes say what "neither" and "cannot tell" do on this card. Made-up cards
(R-10)."""

import dataclasses
import re
from collections.abc import Mapping, Sequence

import pytest

from evals.sitting.cards import NEITHER, NO, UNSURE, YES, Card
from evals.sitting.views import card_page, marked, overview

SPAN = Card(
    code="01",
    kind="words",
    item="item01",
    photos=("item01/abstract1.jpg",),
    where="text",
    readings=("أولا. ثانيا.", "أولا - ثانيا -"),
    before="كلام […]",
    after="كلمات",
    either=True,
)
FIELD = Card(
    "02", "field", "item07", ("item07/inner.jpg", "item07/cover.jpg"), "author", ("A <b>One</b>", None, "A Two")
)
LOOPED = Card("03", "looped", "item05", ("item05/abstract1.jpg",), "text", passage="alpha <i>beta</i>", copies=3)
SHORT = Card("04", "summarised", "item05", ("item05/abstract2.jpg",), "text", words=7)
OTHER = Card("05", "translated", "item05", ("item05/abstract1.jpg",), "text", script="arabic")
CARDS = (SPAN, FIELD, LOOPED, SHORT, OTHER)
HALVES = ("whole", "top", "bottom")
NONE_OF_THEM, CANNOT_TELL = "ليست أيا منها", "لا أستطيع الحكم"


def _page(card: Card, answers: Mapping[str, str] | None = None, halves: Sequence[str] = HALVES) -> str:
    cards = [card if one.code == card.code else one for one in CARDS]
    parts = [halves if "abstract" in photo else ("whole",) for photo in card.photos]
    return card_page(cards, cards.index(card), answers or {}, parts, "this start's token")


def _choices(page: str) -> list[tuple[str, str]]:
    """What stands beside each button, or on it, with the answer that it posts for the card."""
    found = []
    for choice in page.split('<div class="choice')[1:]:
        choice = choice.partition("</form>")[0]
        (answer,) = re.findall(r'name="answer" value="([^"]+)"', choice)
        (button,) = re.findall(r"<button[^>]*>(.*?)</button>", choice)
        shown = re.findall(r'<p (?:dir="auto"|class="none")>(.*?)</p>', choice)
        found.append((re.sub(r"</?mark>", "", "\n".join(shown)) or button, answer))
    return found


def test_a_button_posts_the_answer_that_stands_beside_it() -> None:
    last = [(NONE_OF_THEM, NEITHER), (CANNOT_TELL, UNSURE)]
    assert _choices(_page(SPAN)) == [("أولا. ثانيا.", "reading 1"), ("أولا - ثانيا -", "reading 2"), *last]
    assert _choices(_page(FIELD)) == [
        ("A &lt;b&gt;One&lt;/b&gt;", "reading 1"),
        ("غير مطبوع", "reading 2"),
        ("A Two", "reading 3"),
        *last,
    ]
    judged = [("نعم، خطأ في القراءة", YES), ("لا، الصفحة مطبوعة هكذا", NO), (CANNOT_TELL, UNSURE)]
    assert all(_choices(_page(card)) == judged for card in (LOOPED, SHORT, OTHER))
    assert re.findall(r'name="card" value="(\d\d)"', _page(FIELD)) == ["02"] * 5
    assert "في هذا الموضع" in _page(dataclasses.replace(SPAN, readings=("كلمة", None)))  # no words, not "not printed"


def test_an_event_says_what_the_reading_did() -> None:
    asked = [re.findall(r'<p class="ask">(.*?)</p>', _page(card)) for card in (LOOPED, SHORT, OTHER)]
    assert asked == [
        ["في قراءة لهذه الصفحة تكرر المقطع الآتي 3 مرات متتالية. هل هذا خطأ في القراءة؟"],
        ["جاءت قراءة لهذه الصفحة وعدد كلماتها كلها 7 فقط. هل هذا خطأ في القراءة؟"],
        ["جاءت قراءة لهذه الصفحة بالعربية. هل هذا خطأ في القراءة؟"],
    ]


def test_what_the_readings_differ_in_is_marked_and_the_marks_are_named() -> None:
    page = _page(SPAN)
    assert "<mark>أولا.</mark> <mark>ثانيا.</mark>" in page and "أولا <mark>-</mark>" not in page
    assert re.findall(r'<p class="marks">.*?: (.*?)</p>', page) == ["نقطة (2)", "شرطة قصيرة (2)"]
    assert marked("one two three", ["one too three"]) == ["one <mark>two</mark> three"]
    assert marked("one two", ["one two"]) == ["one two"] and marked("one\ntwo", ["one"]) == ["one", "<mark>two</mark>"]
    unnamed = _page(dataclasses.replace(SPAN, readings=("one \u2039two\u203a", "one two")))
    assert re.findall(r'<p class="marks">.*?: (.*?)</p>', unnamed) == ["U+2039 (1)، U+203A (1)"]


def test_a_value_is_text_and_never_markup() -> None:
    field, looped = _page(FIELD), _page(LOOPED)
    assert "<b>" not in field and "<i>" not in looped and "alpha &lt;i&gt;beta&lt;/i&gt;" in looped
    around = dataclasses.replace(SPAN, before='<img src="x">', readings=("<u>1</u>", "\u200f2"))
    page = _page(around)
    assert "<u>" not in page and '<img src="x">' not in page and "U+200F" in page


@pytest.mark.parametrize(("lower", "first", "other"), [(False, "top", "bottom"), (True, "bottom", "top")])
def test_the_photo_shows_the_half_that_the_place_stands_in(lower: bool, first: str, other: str) -> None:
    card = dataclasses.replace(SPAN, lower=lower)
    page = _page(card)
    assert re.findall(r'<img src="([^"]+)"', page) == [f"/photo/01/0/{first}"]
    assert re.findall(r'<a href="(/photo/[^"]+)"', page) == [f"/photo/01/0/{part}" for part in (first, "whole", other)]
    assert re.findall(r'<img src="([^"]+)"', _page(card, halves=("whole",))) == ["/photo/01/0/whole"]
    # A title page has no halves, and a note on a page is about all of it.
    assert re.findall(r'<img src="([^"]+)"', _page(FIELD)) == ["/photo/02/0/whole", "/photo/02/1/whole"]
    assert re.findall(r'<img src="([^"]+)"', _page(LOOPED)) == ["/photo/03/0/whole"]


def test_the_notes_say_what_neither_and_cannot_tell_do_on_this_card() -> None:
    kept, accepted = "بقيت القيمة المحفوظة الآن كما هي، وسجل ذلك", "قبلت هنا كل القراءات المعروضة"
    dash, hidden = "وعلامة المط المنفردة تعرض مثلها", "تسأل عنها بطاقة أخرى"
    counted = "حسبت الملاحظة خطأ في القراءة"

    def said(card: Card) -> list[bool]:
        page = _page(card)
        return [note in page for note in (kept, accepted, dash, hidden, counted)]

    assert said(SPAN) == [False, True, True, True, False]
    assert said(dataclasses.replace(SPAN, either=False)) == [True, False, True, True, False]
    assert said(FIELD) == [True, False, False, False, False]
    assert said(LOOPED) == [False, False, False, False, True]
    assert said(dataclasses.replace(LOOPED, passage="alpha […] beta")) == [False, False, False, True, True]


def test_the_answer_given_is_shown_beside_its_button_and_the_overview_counts() -> None:
    page = _page(FIELD, {"02": "reading 3"})
    assert page.count("جوابك الآن") == 1 and page.index("<mark>Two</mark>") < page.index("جوابك الآن") < page.index(
        NONE_OF_THEM
    )
    assert "أجبت عن 1 من 5" in page and "جوابك الآن" not in _page(LOOPED, {"02": "reading 3"})
    some, every = (
        overview(CARDS, {"02": UNSURE}),
        overview(CARDS, dict.fromkeys(("01", "02", "03", "04", "05"), UNSURE)),
    )
    assert (some.count("تنتظر جوابك"), some.count("أجيب<"), every.count("أجيب<")) == (4, 1, 5)
    assert "أجبت عن كل البطاقات" in every and "أجبت عن كل البطاقات" not in some
    assert re.findall(r'href="(/card/\d\d)"', some) == [f"/card/{card.code}" for card in CARDS]
