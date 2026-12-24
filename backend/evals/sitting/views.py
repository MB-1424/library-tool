"""
evals/sitting/views.py — the blind page's pages (the S-15 spec, definition 16; AC-7): Arabic and right to left, one card
a page, the photo beside its readings. COPY is its one copy table (R-09's copy catalog binds the staff-facing app; this
page is the owner's). Every value is escaped by the kit's own helpers (evals/ds_v2/markup.py), which show an invisible
character as its code. No script.

A page is made of its card alone, so it can say nothing the card does not hold; the words that differ are marked in each
reading by the same rule, and the marks that differ are named in words, since a dash and a quote are easily mistaken for
another. What "cannot tell" and "neither" lead to is said the same way on every card, but on those of item01's spans.
"""

import difflib
import re
import unicodedata
from collections import Counter
from collections.abc import Collection, Mapping, Sequence

from evals.ds_v2.markup import esc, tag, void
from evals.sitting.cards import NEITHER, NO, UNSURE, YES, Card, chosen

COPY = {
    "app": "جلسة الحكم على الصور",
    "all": "كل البطاقات",
    "intro": "في كل بطاقة موضع واحد أمام صورته. احكم من الصورة وحدها. القراءات مرتبة عشوائيا، ولا يذكر هنا من أين جاءت "
    "أي قراءة ولا أيها المحفوظة الآن.",
    "saved": "كل جواب يحفظ فورا. أوقف الخادم متى شئت وتابع لاحقا، ويمكنك تغيير أي جواب قبل حساب النتائج.",
    "progress": "أجبت عن {done} من {total}",
    "finished": "أجبت عن كل البطاقات. أوقف الخادم من نافذة الأوامر بالمفتاحين Ctrl-C ثم أبلغ أن الجلسة انتهت.",
    "card": "البطاقة {code}",
    "open": "تنتظر جوابك",
    "answered": "أجيب",
    "current": "جوابك الآن",
    "previous": "السابقة",
    "next": "التالية",
    "field": "من بيانات الرسالة",
    "words": "من صفحة الملخص",
    "event": "ملاحظة على صفحة كاملة",
    "title": "العنوان",
    "author": "المؤلف",
    "supervisors": "المشرفون",
    "year": "السنة",
    "college": "الكلية",
    "department": "القسم",
    "header": "رأس الصفحة",
    "text": "نص الملخص",
    "keywords": "الكلمات المفتاحية",
    "ask": "أي قراءة تطابق المطبوع في الصورة؟",
    "reading": "القراءة {n}",
    "choose": "هذه تطابق المطبوع",
    "not_printed": "غير مطبوع",
    "no_words": "لا شيء مطبوع في هذا الموضع",
    "around": "موضعها بين الكلمات",
    "place": "الموضع",
    "marks": "العلامات المختلفة فيها",
    "dash": "الشرطة المعروضة هنا هي الشرطة القصيرة (-). وعلامة المط المنفردة تعرض مثلها.",
    "hidden": "العلامة […] كلمات تسأل عنها بطاقة أخرى.",
    NEITHER: "ليست أيا منها",
    UNSURE: "لا أستطيع الحكم",
    "then": "إن اخترت «ليست أيا منها» أو «لا أستطيع الحكم» بقيت القيمة المحفوظة الآن كما هي، وسجل ذلك في التقرير.",
    "then_either": "إن اخترت «ليست أيا منها» بقيت القيمة المحفوظة الآن كما هي. وإن اخترت «لا أستطيع الحكم» قبلت هنا كل "
    "القراءات المعروضة، فلا تحسب أي منها خطأ.",
    "looped": "في قراءة لهذه الصفحة تكرر المقطع الآتي {n} مرات متتالية. هل هذا خطأ في القراءة؟",
    "translated": "جاءت قراءة لهذه الصفحة {script}. هل هذا خطأ في القراءة؟",
    "summarised": "جاءت قراءة لهذه الصفحة وعدد كلماتها كلها {n} فقط. هل هذا خطأ في القراءة؟",
    "arabic": "بالعربية",
    "english": "بالإنجليزية",
    YES: "نعم، خطأ في القراءة",
    NO: "لا، الصفحة مطبوعة هكذا",
    "then_event": "إن اخترت «لا أستطيع الحكم» حسبت الملاحظة خطأ في القراءة.",
    "whole": "الصورة كاملة",
    "top": "النصف الأعلى",
    "bottom": "النصف الأسفل",
    "refused": "رفض الطلب",
}
MARKS = {
    ".": "نقطة",
    "،": "فاصلة عربية",
    ",": "فاصلة لاتينية",
    "؛": "فاصلة منقوطة عربية",
    ";": "فاصلة منقوطة لاتينية",
    ":": "نقطتان",
    "-": "شرطة قصيرة",
    "\u2013": "شرطة متوسطة",
    "\u2014": "شرطة طويلة",
    "/": "شرطة مائلة",
    '"': "تنصيص مستقيم",
    "“": "تنصيص منحن يفتح",
    "”": "تنصيص منحن يغلق",
    "«": "تنصيص زاوي يفتح",
    "»": "تنصيص زاوي يغلق",
    "'": "فاصلة عليا مستقيمة",
    "\u2018": "فاصلة عليا منحنية تفتح",
    "\u2019": "فاصلة عليا منحنية تغلق",
    "(": "قوس يفتح",
    ")": "قوس يغلق",
    "[": "معقوف يفتح",
    "]": "معقوف يغلق",
    "؟": "علامة استفهام عربية",
    "?": "علامة استفهام لاتينية",
    "!": "علامة تعجب",
    "…": "نقاط حذف",
    "ـ": "علامة مط",
}
_PIECES = re.compile(r"\s+|\S+")


def document(title: str, body: str, nav: str = "") -> str:
    head = void("meta", charset="utf-8") + void("meta", name="viewport", content="width=device-width, initial-scale=1")
    head += tag("title", esc(title)) + void("link", rel="stylesheet", href="/style.css")
    top = tag("header", tag("div", tag("h1", COPY["app"]) + nav, class_="wrap"), class_="top")
    return "<!doctype html>\n" + tag(
        "html", tag("head", head) + tag("body", top + tag("main", body, class_="wrap")), lang="ar", dir="rtl"
    )


def refused_page(reason: str) -> str:
    """A refusal, in the page's words; `reason` is this kit's own text, never a value."""
    return document(COPY["refused"], tag("div", tag("h2", COPY["refused"]) + tag("p", esc(reason)), class_="card open"))


def overview(cards: Sequence[Card], answers: Mapping[str, str]) -> str:
    done = len(answers) == len(cards)
    intro = tag("p", COPY["finished"], class_="finished") if done else tag("p", COPY["intro"])
    tiles = [
        tag(
            "a",
            tag("h3", COPY["card"].format(code=card.code))
            + tag("p", f"{tag('bdi', esc(card.item))} · {_what(card)}")
            + tag("p", COPY["answered" if card.code in answers else "open"], class_="state"),
            class_=f"card tile {'done' if card.code in answers else 'open'}",
            href=f"/card/{card.code}",
        )
        for card in cards
    ]
    body = tag("div", intro + tag("p", COPY["saved"]), class_="card") + tag("div", "".join(tiles), class_="grid")
    return document(COPY["app"], body, _nav(cards, answers, None))


def card_page(
    cards: Sequence[Card], number: int, answers: Mapping[str, str], halves: Sequence[Collection[str]], token: str
) -> str:
    """The card at `number`; `halves` names the parts that each of its photos has a copy of."""
    card = cards[number]
    given = answers.get(card.code)
    name = COPY["card"].format(code=card.code)
    title = tag("h2", f"{name} · {tag('bdi', esc(card.item))} · {_what(card)}")
    asked = _place(card, given, token) if card.readings else _event(card, given, token)
    photos = "".join(_photo(card, at, parts) for at, parts in enumerate(halves))
    body = title + tag("div", tag("section", asked) + tag("section", photos, class_="photos"), class_="unit")
    return document(name, body, _nav(cards, answers, number))


def _what(card: Card) -> str:
    kind = "event" if not card.readings else card.kind
    return COPY[kind] if kind == "event" else f"{COPY[kind]}: {COPY[card.where]}"


def _nav(cards: Sequence[Card], answers: Mapping[str, str], number: int | None) -> str:
    links = [tag("a", COPY["all"], href="/")]
    if number is not None and number > 0:
        links.append(tag("a", COPY["previous"], href=f"/card/{cards[number - 1].code}"))
    if number is not None and number + 1 < len(cards):
        links.append(tag("a", COPY["next"], href=f"/card/{cards[number + 1].code}"))
    progress = COPY["progress"].format(done=len(answers), total=len(cards))
    return tag("nav", "".join(links)) + tag("p", progress, class_="progress")


def _place(card: Card, given: str | None, token: str) -> str:
    rows = [tag("p", COPY["ask"], class_="ask")]
    if card.kind == "words":
        place = tag("span", COPY["place"], class_="place")
        around = " ".join(part for part in (esc(card.before), place, esc(card.after)) if part)
        rows.append(tag("p", f"{COPY['around']}:", class_="label") + tag("p", around, class_="around", dir="auto"))
    for number, text in enumerate(card.readings):
        others = [other or "" for at, other in enumerate(card.readings) if at != number]
        empty = COPY["not_printed" if card.kind == "field" else "no_words"]
        lines = (
            [tag("p", line, dir="auto") for line in marked(text, others)] if text else [tag("p", empty, class_="none")]
        )
        inner = tag("p", COPY["reading"].format(n=number + 1), class_="label") + tag(
            "div", "".join(lines), class_="value"
        )
        inner += "".join(
            tag("p", f"{COPY['marks']}: {esc(found)}", class_="marks") for found in _marks(text or "", others)
        )
        rows.append(_choice(card, chosen(number), COPY["choose"], given, token, inner))
    rows += [_choice(card, answer, COPY[answer], given, token) for answer in (NEITHER, UNSURE)]
    rows.append(tag("p", COPY["then_either" if card.either else "then"], class_="note"))
    if any("-" in (text or "") for text in card.readings):
        rows.append(tag("p", COPY["dash"], class_="note"))
    if "[…]" in card.before + card.after:
        rows.append(tag("p", COPY["hidden"], class_="note"))
    return "".join(rows)


def _event(card: Card, given: str | None, token: str) -> str:
    said = COPY[card.kind].format(n=card.copies or card.words, script=COPY.get(card.script, ""))
    rows = [tag("p", said, class_="ask")]
    if card.passage:
        rows.append(tag("div", tag("p", esc(card.passage), dir="auto"), class_="value passage"))
    rows += [_choice(card, answer, COPY[answer], given, token) for answer in (YES, NO, UNSURE)]
    rows.append(tag("p", COPY["then_event"], class_="note"))
    if "[…]" in card.passage:
        rows.append(tag("p", COPY["hidden"], class_="note"))
    return "".join(rows)


def _choice(card: Card, answer: str, label: str, given: str | None, token: str, inner: str = "") -> str:
    fields = {"token": token, "card": card.code, "answer": answer}
    held = "".join(void("input", type="hidden", name=name, value=value) for name, value in fields.items())
    held += tag("button", esc(label), type="submit")
    now = tag("p", COPY["current"], class_="current") if given == answer else ""
    form = tag("form", held, method="post", action="/answer")
    return tag("div", inner + form + now, class_="choice" + (" chosen" if given == answer else ""))


def _photo(card: Card, at: int, parts: Collection[str]) -> str:
    """A photo with what it has copies of: of an abstract page first the half that the place stands in."""
    half = "bottom" if card.lower else "top"
    first = half if half in parts and card.kind == "words" else "whole"
    order = [first, *(part for part in ("whole", "top", "bottom") if part in parts and part != first)]
    links = [tag("a", COPY[part], href=f"/photo/{card.code}/{at}/{part}", target="_blank") for part in order]
    image = void("img", src=f"/photo/{card.code}/{at}/{first}", alt=COPY[first])
    return tag("figure", image + tag("figcaption", " · ".join(links)))


def marked(text: str, others: Sequence[str]) -> list[str]:
    """The reading's lines as HTML, each word or space marked that one of the others lacks at its place."""
    pieces = _PIECES.findall(text)
    apart: set[int] = set()
    for other in others:
        matcher = difflib.SequenceMatcher(None, pieces, _PIECES.findall(other), autojunk=False)
        apart |= {at for kind, i1, i2, _, _ in matcher.get_opcodes() if kind != "equal" for at in range(i1, i2)}
    lines = [""]
    for at, piece in enumerate(pieces):
        if "\n" in piece:
            lines.append("")
        elif piece.isspace():
            lines[-1] += " "
        else:
            lines[-1] += tag("mark", esc(piece)) if at in apart else esc(piece)
    return lines


def _marks(text: str, others: Sequence[str]) -> list[str]:
    """The punctuation that the readings do not hold equally often, by name, as this one has it."""

    def counted(reading: str) -> Counter[str]:
        return Counter(char for char in reading if char in MARKS or unicodedata.category(char).startswith("P"))

    own, rest = counted(text), [counted(other) for other in others]
    differ = sorted({mark for found in (own, *rest) for mark in found if any(own[mark] != one[mark] for one in rest)})
    named = [f"{MARKS.get(mark, f'U+{ord(mark):04X}')} ({own[mark]})" for mark in differ if own[mark]]
    return ["، ".join(named)] if named else []
