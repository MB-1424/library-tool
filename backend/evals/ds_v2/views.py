"""
evals/ds_v2/views.py — the comparison page's pages (CLAUDE_V3 §9 S-12, "The page"; the owner's design of 2026-11-21:
Arabic and right to left, a light cream background, cards with 16 px corners, red, gold and blue accents, bold
readable secondary text; page.css). The overview: the decisions file (the input of `write`), the units opened again,
the sample's 3 pages and one card per item with its counts. An item's page: its metadata units in field order, then
each abstract page's header, keywords, spans and full read; a unit that waits for the owner is an open card, an agreed
one a closed <details>. A bar at the top names every item (red while it has open units) and counts what is decided.
The bulk acceptance's confirmation and class B's table (review.py) are pages of their own. No script.
"""

from typing import Any

from evals.ds_v2 import review
from evals.ds_v2.cards import read_chip, state_chip, unit_card
from evals.ds_v2.decisions import State
from evals.ds_v2.markup import COPY, anchor, chip, esc, tag, void


def document(title: str, body: str, nav: str = "") -> str:
    head = void("meta", charset="utf-8") + void("meta", name="viewport", content="width=device-width, initial-scale=1")
    head += tag("title", esc(title)) + void("link", rel="stylesheet", href="/style.css")
    top = tag("header", tag("div", tag("h1", COPY["app"]) + nav, class_="wrap"), class_="top")
    return "<!doctype html>\n" + tag(
        "html", tag("head", head) + tag("body", top + tag("main", body, class_="wrap")), lang="ar", dir="rtl"
    )


def refused_page(reason: str) -> str:
    """A refusal, in the page's words; `reason` is the kit's own text, never a value."""
    return document(COPY["refused"], tag("div", tag("h2", COPY["refused"]) + tag("p", esc(reason)), class_="card open"))


def overview(state: State, files: dict[str, Any]) -> str:
    cards = []
    for item in state.comparison["photos"]:
        units = [u for u in state.comparison["units"] if u["item"] == item]
        still = sum(1 for u in units if state.is_open(u))
        done = sum(1 for u in units if state.needs(u) and not state.is_open(u))
        agreed = sum(1 for u in units if not state.needs(u) and u["kind"] != "page")
        counts = tag("p", COPY["item_counts"].format(open=still, done=done, agreed=agreed), class_="meta")
        cards.append(
            tag("a", tag("h3", item) + counts, class_=f"card tile {'open' if still else 'done'}", href=f"/item/{item}")
        )
    sample = "".join(
        tag(
            "li",
            tag("a", esc(page), href=f"/item/{page.split('/')[0]}#{anchor(page + '/page')}")
            + " "
            + read_chip(state, page),
        )
        for page in state.sample
    )
    lines = [COPY["in_file"].format(n=files["count"], current=len(state.current))]
    if state.stale:
        lines.append(COPY["stale"].format(n=state.stale))
    if files["unreadable"]:
        lines.append(COPY["unreadable"].format(n=files["unreadable"]))
    record = tag("h2", COPY["file"]) + tag("p", esc(files["path"]), class_="path ltr")
    record += tag("p", " · ".join(lines), class_="meta") + tag("p", COPY["file_note"])
    body = tag("div", record, class_="card") + _reopened_card(state) + review.quick_card(state)
    body += tag("div", tag("h2", COPY["sample_title"]) + tag("ul", sample, class_="sample"), class_="card")
    return document(COPY["app"], body + tag("div", "".join(cards), class_="grid"), _nav(state, None))


def _reopened_card(state: State) -> str:
    """The units `reopen` opened again, each with its state: the list of what the owner reads now."""
    units = [u for u in state.comparison["units"] if u["id"] in state.reopened]
    if not units:
        return ""
    count = COPY["review_open"].format(open=sum(map(state.is_open, units)), total=len(units))
    rows = "".join(
        tag(
            "li",
            tag("a", esc(u["id"]), href=f"/item/{u['item']}#{anchor(u['id'])}") + " " + state_chip(state.is_open(u)),
        )
        for u in units
    )
    head = tag("h2", COPY["reopened_title"]) + tag("p", count, class_="meta")
    return tag("div", head + tag("ul", rows, class_="sample"), class_="card")


def bulk_page(state: State, token: str) -> str:
    return document(f"{COPY['bulk_title']} · {COPY['app']}", review.bulk_body(state, token), _nav(state, None))


def review_page(state: State, token: str) -> str:
    return document(f"{COPY['review_title']} · {COPY['app']}", review.review_body(state, token), _nav(state, None))


def item_page(state: State, item: str, token: str) -> str:
    units = [u for u in state.comparison["units"] if u["item"] == item]
    parts = [tag("h2", f"{item} · {COPY['metadata']}")]
    if not state.open_units(item):
        parts.append(tag("div", tag("p", COPY["all_done"], class_="meta"), class_="card done"))
    parts += [unit_card(state, u, token) for u in units if u["kind"] == "metadata"]
    for page in (p for p in state.comparison["pages"] if p["item"] == item):
        statuses = " ".join(chip(f"{COPY[s]}: {COPY.get(v) or esc(str(v))}", s) for s, v in page["page_status"].items())
        badge = " " + chip(COPY["sample_badge"], "red") if page["id"] in state.sample else ""
        parts.append(tag("h2", f"{COPY['page_section']}: " + tag("span", esc(page["photo"]), class_="ltr") + badge))
        parts.append(tag("p", f"{COPY['status']}: {statuses}", class_="chips"))
        parts += [unit_card(state, u, token) for u in units if u.get("page") == page["id"]]
    return document(f"{item} · {COPY['app']}", "".join(parts), _nav(state, item))


def _nav(state: State, item: str | None) -> str:
    items = list(state.comparison["photos"])
    pills = "".join(
        tag(
            "a",
            i[-2:],
            class_="pill" + (" here" if i == item else "") + (" open" if state.open_units(i) else ""),
            href=f"/item/{i}",
        )
        for i in items
    )
    steps = ""
    if item is not None:
        at = items.index(item)
        for j, label in ((at - 1, "previous"), (at + 1, "next")):
            if 0 <= j < len(items):
                steps += tag("a", COPY[label], class_="pill", href=f"/item/{items[j]}")
    needed = [u for u in state.comparison["units"] if state.needs(u)]
    done = sum(1 for u in needed if not state.is_open(u))
    meter = tag("progress", "", value=str(done), max=str(len(needed) or 1)) + " "
    meter += tag("b", COPY["progress"].format(done=done, total=len(needed)))
    home = tag("a", COPY["index"], class_="pill", href="/")
    return tag("nav", home + steps + tag("span", pills, class_="pills") + tag("span", meter, class_="meter"))
