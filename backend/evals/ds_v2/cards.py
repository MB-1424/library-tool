"""
evals/ds_v2/cards.py — the comparison page's unit cards (CLAUDE_V3 §9 S-12, "The page"; the owner, 2026-11-21): per
unit the photo it comes from (the photo's path and its copy) beside each source's value, the differences marked, and
the owner's choices, each one click: a source's value, a typed value, or "not printed". An agreed unit is a closed
<details> the owner can open, and correct should both drafts share an error; a page's full read, which the sample's
3 pages need, opens once its units are decided. A unit `reopen` opened again is an open card with every choice it
offers, a full read's confirmation too, and shows no earlier decision. No script: every choice is a form posting to
/decide with the token.
"""

import difflib
import html
from typing import Any
from urllib.parse import quote

from evals.ds_v2.compare import DS_V1, JSON, TITLE_PARTS
from evals.ds_v2.decisions import DRAFTS_CHOICE, Decision, State
from evals.ds_v2.markup import COPY, anchor, chip, esc, marked, null, plain, tag, void

HALF_AT = 0.45  # a span this far into the text is shown on the bottom half (the text starts below the header)
LANGUAGES = ("arabic", "english")


def unit_card(state: State, unit: JSON, token: str) -> str:
    if unit["kind"] == "page":
        return _full_read(state, unit, token)
    if not state.needs(unit):
        return _agreed(state, unit, token)
    still = state.is_open(unit)
    reasons = "".join(chip(_reason(reason), "red") for reason in unit["reasons"])
    head = tag("h3", f"{COPY[unit['field']]} {state_chip(still)}") + tag("p", reasons, class_="chips")
    head += _reopened(state, unit)
    values = _context(unit) + _rows(unit, token, choose=True) + char_detail(unit) + _typed_form(unit, token)
    values += _null_button(unit, token) + _decision(state, unit)
    body = tag("div", tag("div", values, class_="values") + _photos(state, unit), class_="unit")
    return tag("section", head + body, class_=f"card {'open' if still else 'done'}", id=anchor(unit["id"]))


def read_chip(state: State, page_id: str) -> str:
    unit = state.units[f"{page_id}/page"]
    decision = state.current.get(unit["id"])
    if decision is not None and not state.is_open(unit):
        return chip(choice_label(decision), "blue")
    return chip(COPY["open"], "red")


def _reopened(state: State, unit: JSON) -> str:
    """The mark of a unit opened again and, while it waits, what that means for its earlier decision."""
    if unit["id"] not in state.reopened:
        return ""
    note = tag("p", COPY["reopened_note"], class_="meta") if state.is_open(unit) else ""
    return tag("p", chip(COPY["reopened"], "gold"), class_="chips") + note


def _agreed(state: State, unit: JSON, token: str) -> str:
    decision = state.current.get(unit["id"])
    value = decision.value if decision is not None else unit["value"]
    summary = f"{COPY[unit['field']]} {chip(COPY['agreed'], 'gold')} " + tag("span", plain(value), dir="auto")
    if unit["field"] == "language":
        fix = "".join(_source_row(unit, o, token, choose=True) for o in unit["options"] if o["source"] == "owner")
    else:
        fix = tag("p", COPY["correct_agreed"], class_="meta") + _typed_form(unit, token) + _null_button(unit, token)
    if decision is not None:
        fix += _button(token, unit["id"], "agreed", COPY["keep_agreed"], "plain")
    values = _rows(unit, token, choose=False) + fix + _decision(state, unit)
    body = tag("div", tag("div", values, class_="values") + _photos(state, unit), class_="unit")
    return tag("details", tag("summary", summary) + body, class_="card agreed", id=anchor(unit["id"]))


def _rows(unit: JSON, token: str, *, choose: bool) -> str:
    """Each source side by side; the title's ds@v1 row shown for comparison only (it has no parts to pick)."""
    options = [option for option in unit["options"] if choose or option["source"] != "owner"]
    rows = "".join(_source_row(unit, option, token, choose=choose) for option in options)
    if unit["field"] == "title":
        reference = {"id": DS_V1, "source": DS_V1, "value": unit["shown"][DS_V1]["value"]}
        rows += _source_row(unit, reference, token, choose=False)
    return rows


def _source_row(unit: JSON, option: JSON, token: str, *, choose: bool) -> str:
    source = option["source"]
    label = COPY[source] + (f" · {COPY['form'].format(n=option['form'])}" if "form" in option else "")
    value = tag("div", _value(unit, option), class_="value", dir="auto")
    button = _button(token, unit["id"], option["id"], COPY["choose"], source) if choose else ""
    return tag(
        "div", tag("p", chip(label, source), class_="chips") + value + _notes(unit, source) + button, class_="source"
    )


def _value(unit: JSON, option: JSON) -> str:
    field, source, value = unit["field"], option["source"], option["value"]
    other = _other(unit, source)
    if field == "title" and source != DS_V1:
        theirs = other.get("value") or {}
        rows = "".join(
            tag("tr", tag("th", COPY[part]) + tag("td", _part(part, value[part], theirs.get(part)), dir="auto"))
            for part in TITLE_PARTS
        )
        composed = unit["shown"][source]["composed"]
        return marked(composed, other.get("composed")) + tag("table", rows, class_="parts")
    if field == "title":
        return marked(value, other.get("composed"))
    if field == "supervisors":
        theirs = other.get("value") or []
        entries = "".join(
            tag("li", marked(name, theirs[i] if i < len(theirs) else None), dir="auto") for i, name in enumerate(value)
        )
        return tag("ol", entries) if entries else null()
    if field == "language":
        return esc(COPY[value]) if value in LANGUAGES else esc(str(value)) if value else null()
    if value == "":  # a span's side without words: a word the other draft has, this one has not
        return tag("span", COPY["no_words"], class_="null")
    return marked(value, None if "form" in option else other.get("value"))


def char_detail(unit: JSON) -> str:
    """The differing characters, each with its code point, so a difference that looks alike shows (a comma, a hamza
    or alef form, a tatweel, a space): D-F against D-O, or against ds@v1 when only ds@v1 differs."""
    if unit["field"] == "language":
        return ""
    flat: dict[str, Any] = {}
    for option in (o for o in unit["options"] if "form" not in o and o["source"] != "owner"):
        value = unit["shown"][option["source"]]["composed"] if unit["field"] == "title" else option["value"]
        flat[option["source"]] = " | ".join(value) if isinstance(value, list) else value
    if unit["field"] == "title":
        flat[DS_V1] = unit["shown"][DS_V1]["value"]
    other = "opus" if flat.get("opus") != flat.get("fable") else DS_V1
    first, second = flat.get("fable"), flat.get(other)
    if not isinstance(first, str) or not isinstance(second, str) or first == second:
        return ""
    names = {"fable": "D-F", "opus": "D-O", DS_V1: "ds@v1"}
    runs = [
        f"{names['fable']} {_chars(first[i1:i2])} ≠ {names[other]} {_chars(second[j1:j2])}"
        for kind, i1, i2, j1, j2 in difflib.SequenceMatcher(None, first, second, autojunk=False).get_opcodes()
        if kind != "equal"
    ]
    shown = tag("span", " · ".join(runs[:6]) + (" …" if len(runs) > 6 else ""), dir="ltr", class_="ltr")
    return tag("p", f"{COPY['by_char']}: {shown}", class_="meta chars")  # one left-to-right run: each side named


def _chars(text: str) -> str:
    if not text:
        return tag("span", COPY["nothing"], class_="code")
    if len(text) > 3:
        return tag("span", esc(text), class_="code", dir="auto")
    return " ".join(
        tag("span", ("␣" if char == " " else esc(char)) + f" U+{ord(char):04X}", class_="code") for char in text
    )


def _notes(unit: JSON, source: str) -> str:
    """What a draft shows beside its value: the printed date under the year, every printed form under a name."""
    shown = unit.get("shown", {}).get(source, {})
    if "date_printed" in shown:
        other = _other(unit, source).get("date_printed")
        printed = tag("span", marked(shown["date_printed"], other), dir="auto")
        return tag("p", f"{COPY['date_printed']}: {printed}", class_="meta")
    if "forms" in shown:
        forms = " · ".join(tag("span", esc(form), dir="auto") for form in shown["forms"]) or null()
        return tag("p", f"{COPY['forms_label']} ({len(shown['forms'])}): {forms}", class_="meta")
    return ""


def _other(unit: JSON, source: str) -> JSON:
    """What a source is marked against: the other draft; ds@v1 and the owner's options against D-F."""
    counterpart = "opus" if source == "fable" else "fable"
    shown = unit.get("shown")
    if shown is not None:
        return dict(shown.get(counterpart, {}))
    values = {option["source"]: option["value"] for option in unit["options"] if "form" not in option}
    return {"value": values.get(counterpart)}


def _part(part: str, value: str | None, other: str | None) -> str:
    if part != "title_separator" or value is None:
        return marked(value, other)
    shown = tag("span", esc(value).replace(" ", "␣"), class_="code ltr")  # its spaces are printed text: visible
    return shown + ("" if value == other else " " + tag("mark", "≠"))


def _context(unit: JSON) -> str:
    if unit["kind"] != "span":
        return ""
    before = tag("span", esc(unit["before"]) or "—", dir="auto")
    after = tag("span", esc(unit["after"]) or "—", dir="auto")
    return tag("p", f"{tag('b', COPY['before'])}: {before} · {tag('b', COPY['after'])}: {after}", class_="context")


def _typed_form(unit: JSON, token: str) -> str:
    field, prefill = unit["field"], _prefill(unit)
    if field == "language":
        return ""
    if field == "title":
        title = prefill or {}
        fields = "".join(
            tag("label", COPY[part] + void("input", type="text", name=part, dir="auto", value=title.get(part) or ""))
            for part in TITLE_PARTS
        )
    elif field == "supervisors":
        names = tag("textarea", html.escape("\n".join(prefill or [])), name="value", rows="3", dir="auto")
        fields = tag("label", COPY["supervisors_hint"] + names)
    elif field in {"header", "keywords"}:
        fields = tag("textarea", html.escape(prefill or ""), name="value", rows="3", dir="auto")
    else:
        fields = void("input", type="text", name="value", dir="auto", value=prefill or "")
    inner = tag("p", COPY["typed_label"], class_="meta") + _hidden(token, unit["id"], "typed") + fields
    return tag("form", inner + tag("button", COPY["typed"], type="submit", class_="blue"), **_post("typed"))


def _prefill(unit: JSON) -> Any:
    """D-F's value, else the first one there is: the owner edits it rather than typing it whole."""
    values = [o["value"] for o in unit["options"] if o["source"] == "fable"] + [o["value"] for o in unit["options"]]
    return next((value for value in values if value not in (None, "") and value not in LANGUAGES), None)


def _null_button(unit: JSON, token: str) -> str:
    if unit["field"] == "language":
        return ""
    return _button(token, unit["id"], "null", COPY["no_words" if unit["kind"] == "span" else "null"], "plain")


def _decision(state: State, unit: JSON) -> str:
    decision = state.current.get(unit["id"])
    if decision is None:
        return ""
    when = tag("span", esc(decision.time[:16].replace("T", " ")) + " UTC", class_="ltr")
    value = "" if unit["kind"] == "page" else " · " + tag("span", plain(decision.value), dir="auto")
    return tag("p", f"{COPY['current']}: {choice_label(decision)} · {when}{value}", class_="decision")


def choice_label(decision: Decision) -> str:
    """A decision's choice in the page's words; a bulk one with its rule."""
    named = {"typed": "typed", "null": "null", "agreed": "keep_agreed", "confirmed": "confirmed"}
    named |= {"corrected": "corrected", DRAFTS_CHOICE: "choice_drafts"}
    source, _, form = decision.choice.partition(":")
    label = COPY.get(named.get(decision.choice, source), decision.choice)
    label += f" · {COPY['form'].format(n=form)}" if form else ""
    if decision.bulk is not None:
        label += " · " + COPY["bulk_mark"].format(rule=COPY.get(f"rule-{decision.bulk}", decision.bulk))
    return esc(label)


def _full_read(state: State, unit: JSON, token: str) -> str:
    """The page whole, as `write` takes it: its units together, or the owner's correction, what that changed marked and
    the form starting from it. A confirmation then takes the units' text back, and its button says so."""
    page_id, required = unit["page"], state.needs(unit)
    parts, still = state.page_parts(page_id)
    decision, basis = state.current.get(unit["id"]), state.basis(page_id)
    stale = decision is not None and decision.value.get("basis") != basis
    corrected = decision.value if decision is not None and decision.choice == "corrected" and not stale else None
    saved = corrected or parts
    shown = "".join(
        tag("p", COPY[label], class_="meta") + tag("div", content, class_=f"value {css}", dir="auto")
        for label, content, css in (
            ("header", marked(saved["header"], parts["header"]), ""),
            ("full_text", marked(saved["text"], parts["text"]) if corrected else _units_text(state, page_id), "long"),
            ("keywords", marked(saved["keywords"], parts["keywords"]), ""),
        )
    )
    note = tag("p", COPY["stale_read"], class_="chip red") if stale else _decision(state, unit)
    actions = tag("p", COPY["sample_wait"].format(n=still), class_="chip red") if still else ""
    if basis is not None:
        if required:
            label, css = ("withdraw", "plain") if corrected else ("confirm", "blue")
            actions += _button(token, unit["id"], "confirmed", COPY[label], css, basis)
        areas = "".join(
            tag(
                "label", COPY[label] + tag("textarea", html.escape(saved[part] or ""), name=part, rows=rows, dir="auto")
            )
            for part, label, rows in (
                ("header", "header", "2"),
                ("text", "full_text", "12"),
                ("keywords", "keywords", "2"),
            )
        )
        hidden = _hidden(token, unit["id"], "corrected") + void("input", type="hidden", name="basis", value=basis)
        save = tag("button", COPY["save_correction"], type="submit", class_="plain")
        actions += tag("form", hidden + areas + save, **_post("typed"))
    inner = tag("div", tag("div", shown + note + actions, class_="values") + _photos(state, unit), class_="unit")
    head = COPY["page"] + (" " + read_chip(state, page_id) if required else "")
    if required:
        mood = "open" if state.is_open(unit) else "done"
        title = tag("h3", head) + _reopened(state, unit)
        return tag("section", title + inner, class_=f"card {mood}", id=anchor(unit["id"]))
    return tag("details", tag("summary", head) + inner, class_="card agreed", id=anchor(unit["id"]))


def _units_text(state: State, page_id: str) -> str:
    """The agreed words with each decided span marked, and a question mark where one still waits."""
    text = []
    for segment in state.pages[page_id]["segments"]:
        if "equal" in segment:
            text.append(esc(segment["equal"]))
            continue
        known, value = state.value(state.units[segment["span"]])
        if not known:
            text.append(tag("mark", "؟", class_="wait"))
        elif value:
            text.append(tag("mark", esc(value), class_="ok"))
    return " ".join(text)


def _photos(state: State, unit: JSON) -> str:
    known = {photo["name"]: photo for photo in state.comparison["photos"][unit["item"]]}
    figures = []
    for number, name in enumerate(unit["photos"]):
        photo = known[name]
        main = _main_copy(unit, photo["copies"])
        link = f"/photo?unit={quote(unit['id'], safe='')}&n={number}&part="
        others = [
            tag("a", COPY[part], href=link + part, target="_blank", rel="noopener")
            for part in photo["copies"]
            if part != main
        ]
        image = void("img", src=link + main, alt=photo["path"], loading="lazy")
        caption = " · ".join([tag("span", esc(photo["path"]), class_="path ltr"), COPY[main], *others])
        opened = tag("a", image, href=link + main, target="_blank", rel="noopener", title=COPY["open_full"])
        figures.append(tag("figure", opened + tag("figcaption", caption)))
    return tag("div", "".join(figures), class_="photo")


def _main_copy(unit: JSON, copies: JSON) -> str:
    """The copy beside a unit: the header on the top half, the keywords on the bottom one, a span where it falls."""
    if "top" not in copies or unit["kind"] in {"metadata", "page"}:
        return "whole"
    if unit["kind"] == "header":
        return "top"
    if unit["kind"] == "keywords":
        return "bottom"
    return "bottom" if unit.get("position", 0) >= HALF_AT else "top"


def _button(token: str, unit_id: str, choice: str, label: str, css: str, basis: str | None = None) -> str:
    extra = void("input", type="hidden", name="basis", value=basis) if basis is not None else ""
    button = tag("button", label, type="submit", class_=css)
    return tag("form", _hidden(token, unit_id, choice) + extra + button, **_post("choice"))


def _hidden(token: str, unit_id: str, choice: str) -> str:
    return "".join(
        void("input", type="hidden", name=name, value=value)
        for name, value in (("token", token), ("unit", unit_id), ("choice", choice))
    )


def _post(css: str) -> dict[str, str]:
    return {"method": "post", "action": "/decide", "class_": css}


def state_chip(still: bool) -> str:
    return chip(COPY["open"], "red") if still else chip(COPY["decided"], "blue")


def _reason(reason: str) -> str:
    if reason.startswith("forms:"):
        return COPY["forms"].format(source=COPY[reason.removeprefix("forms:")])
    return COPY["reason-ds-v1"] if reason == DS_V1 else COPY[reason]
