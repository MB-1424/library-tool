"""
evals/ds_v2/review.py — the bulk acceptance's parts of the page (CLAUDE_V3 §9 S-12, "Bulk acceptance"; the owner,
2026-12-14; bulk.py classifies): on the overview, a card with the button «اعتمد الفروق التي تفسرها القواعد» and a link
to class B's table; the confirmation, which shows the count, then each unit with its rule, and saves them all on one
click (a POST to /bulk with this start's token and the basis of what it showed); and class B's table, one row per unit:
its field, the drafts' value and ds@v1's with their differences marked, the differing characters and its photos, and
on a second line under them the drafts', ds@v1's or a typed value, each a normal decision through /decide that returns
to the table. No script; every
value escaped (markup.py).
"""

import html
from collections import Counter
from urllib.parse import quote

from evals.ds_v2 import bulk
from evals.ds_v2.cards import char_detail, choice_label
from evals.ds_v2.compare import DS_V1, JSON
from evals.ds_v2.decisions import DRAFTS_CHOICE, State, drafts_value
from evals.ds_v2.markup import COPY, anchor, chip, esc, marked, tag, void

BACK = "review"  # a /decide form's `back`: return to the table, not to the item's page


def quick_card(state: State) -> str:
    """The overview's card: class A's button with its count, class B's link with its count."""
    found = bulk.classify(state)
    waiting = bulk.open_class_a(state)
    b = [c for c in found if not c.rule]
    b_open = sum(1 for c in b if state.is_open(state.units[c.unit]))
    counts = COPY["quick_counts"].format(a=len(found) - len(b), a_open=len(waiting), b=len(b), b_open=b_open)
    if waiting:
        action = tag("a", f"{COPY['bulk_button']} ({len(waiting)})", class_="button", href="/bulk")
    else:
        action = tag("span", COPY["bulk_none"], class_="chip blue")
    links = tag("p", action + " " + tag("a", COPY["review_link"].format(n=b_open), class_="pill", href="/review"))
    return tag("div", tag("h2", COPY["quick_title"]) + tag("p", counts, class_="meta") + links, class_="card")


def bulk_body(state: State, token: str) -> str:
    """The count first, then the one confirmation, then what it saves, unit by unit."""
    found = bulk.open_class_a(state)
    head = tag("h2", COPY["bulk_title"]) + tag("p", COPY["bulk_intro"])
    if not found:
        return tag("div", head + tag("p", COPY["bulk_none"], class_="meta"), class_="card done")
    by_rule = Counter(c.rule for c in found)
    rules = " · ".join(f"{COPY[f'rule-{rule}']} {by_rule[rule]}" for rule in bulk.RULES if by_rule[rule])
    count = tag("p", tag("b", COPY["bulk_count"].format(n=len(found))) + " · " + rules, class_="meta")
    hidden = void("input", type="hidden", name="token", value=token)
    hidden += void("input", type="hidden", name="basis", value=bulk.basis(found))
    confirm = tag("button", COPY["bulk_confirm"].format(n=len(found)), type="submit", class_="blue")
    form = tag("form", hidden + confirm, method="post", action="/bulk", class_="choice")
    rows = "".join(
        _row(
            [
                _unit_link(state.units[c.unit]),
                COPY[state.units[c.unit]["field"]],
                COPY[f"rule-{c.rule}"],
                *_values(state.units[c.unit]),
            ]
        )
        for c in found
    )
    head_row = _row([COPY["unit"], COPY["field"], COPY["rule"], COPY["drafts_value"], COPY[DS_V1]], cell="th")
    table = tag("table", tag("thead", head_row) + tag("tbody", rows), class_="review")
    return tag("div", head + count + form + table, class_="card open")


def review_body(state: State, token: str) -> str:
    """Class B's table: every unit, open or decided, each row with its choices."""
    units = [state.units[c.unit] for c in bulk.classify(state) if not c.rule]
    still = sum(1 for unit in units if state.is_open(unit))
    head = tag("h2", COPY["review_title"]) + tag("p", COPY["review_intro"])
    head += tag("p", tag("b", COPY["review_open"].format(open=still, total=len(units))), class_="meta")
    columns = ("unit", "field", "drafts_value", DS_V1, "by_char", "photo")
    rows = "".join(_review_row(state, unit, token) for unit in units)  # a <tbody> each: its values, then its choices
    table = tag("table", tag("thead", _row([COPY[c] for c in columns], cell="th")) + rows, class_="review units")
    return tag("div", head + tag("div", table, class_="scroll"), class_="card")


def next_row(state: State, after: str) -> str:
    """Where the table returns after a decision: the next open row, else the one just decided."""
    units = [c.unit for c in bulk.classify(state) if not c.rule]
    later = units[units.index(after) + 1 :] + units[: units.index(after)] if after in units else units
    following = next((unit for unit in later if state.is_open(state.units[unit])), after)
    return f"/review#{anchor(following)}"


def _review_row(state: State, unit: JSON, token: str) -> str:
    decision = state.current.get(unit["id"])
    status = chip(COPY["open"], "red") if decision is None else chip(choice_label(decision), "blue")
    known = {photo["name"]: photo for photo in state.comparison["photos"][unit["item"]]}
    photos = " · ".join(
        tag(
            "a",
            esc(name),
            href=f"/photo?unit={quote(unit['id'], safe='')}&n={number}&part=whole",
            target="_blank",
            rel="noopener",
            title=known[name]["path"],
            class_="path ltr",
        )
        for number, name in enumerate(unit["photos"])
    )
    cells = [_unit_link(unit) + " " + status, COPY[unit["field"]], *_values(unit)]
    cells += [tag("div", char_detail(unit), class_="cell-chars"), photos]
    info = tag("tr", "".join(tag("td", cell) for cell in cells))
    choices = tag("tr", tag("td", tag("div", _actions(unit, token), class_="row-actions"), colspan=str(len(cells))))
    mood = "open" if decision is None else "done"
    return tag("tbody", info + choices, class_=mood, id=anchor(unit["id"]))


def _actions(unit: JSON, token: str) -> str:
    accept = _form(
        token, unit["id"], DRAFTS_CHOICE, tag("button", COPY["accept_drafts"], type="submit", class_="fable")
    )
    if any(option["id"] == DS_V1 for option in unit["options"]):
        v1 = _form(token, unit["id"], DS_V1, tag("button", COPY["choose_v1"], type="submit", class_="ds-v1"))
    else:  # a title: ds@v1 holds no parts, which ds@v2 stores
        v1 = tag("button", COPY["choose_v1"], type="button", disabled="disabled", class_="ds-v1")
        v1 += tag("p", COPY["v1_no_parts"], class_="meta")
    if unit["field"] == "title":
        typed = tag("p", tag("a", COPY["type_on_card"], href=_card(unit)))
    elif unit["field"] == "language":  # derived, never typed (R-18): its card offers the two templates
        typed = tag("p", tag("a", COPY["card"], href=_card(unit)))
    else:
        prefill = drafts_value(unit)[1]
        if unit["field"] == "supervisors":
            box = tag("textarea", html.escape("\n".join(prefill or [])), name="value", rows="2", dir="auto")
        else:
            box = void("input", type="text", name="value", dir="auto", value=prefill or "")
        typed = _form(token, unit["id"], "typed", box + tag("button", COPY["typed"], type="submit", class_="blue"))
    return accept + v1 + typed


def _values(unit: JSON) -> list[str]:
    """The drafts' value and ds@v1's, each marked against the other."""
    shown = unit["shown"]
    agreed = shown["fable"]["composed"] if unit["field"] == "title" else shown["fable"]["value"]
    v1 = shown[DS_V1]["value"]
    if unit["field"] == "supervisors":  # lists: one entry each, shown on one line
        agreed, v1 = " | ".join(agreed) or None, " | ".join(v1) or None
    return [
        tag("div", marked(agreed, v1), dir="auto", class_="cell-value"),
        tag("div", marked(v1, agreed), dir="auto", class_="cell-value"),
    ]


def _form(token: str, unit_id: str, choice: str, content: str) -> str:
    hidden = "".join(
        void("input", type="hidden", name=name, value=value)
        for name, value in (("token", token), ("unit", unit_id), ("choice", choice), ("back", BACK))
    )
    return tag("form", hidden + content, method="post", action="/decide", class_="choice")


def _unit_link(unit: JSON) -> str:
    return tag("a", esc(unit["id"]), href=_card(unit), class_="ltr")


def _card(unit: JSON) -> str:
    return f"/item/{unit['item']}#{anchor(unit['id'])}"


def _row(cells: list[str], cell: str = "td") -> str:
    return tag("tr", "".join(tag(cell, content) for content in cells))
