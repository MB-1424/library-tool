"""The bulk acceptance on the comparison page through its WSGI app (S-12; the owner's decision of 2026-12-14,
[DOC r47]): the overview's button shows class A's count; /bulk shows the count, then saves every open class-A unit on
one confirmed POST with this start's token and the basis it showed, each line marked with its rule, and refuses
anything else; /review lists class B only, one row per unit, whose choices save normal decisions and return to the
table; values shown as text; counts and ids only logged and printed. Every draft, reference and photo is synthetic,
in a temporary folder (R-10)."""

import io
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import urlencode
from wsgiref.types import StartResponse

import pytest
from ds_v2_synthetic import Layout, build, draft, reference

from evals.ds_v2.__main__ import main
from evals.ds_v2.compare import build as compare
from evals.ds_v2.compare import write_comparison
from evals.ds_v2.decisions import DECISIONS_NAME, read_decisions
from evals.ds_v2.page import PageApp
from evals.ds_v2.sample import take_sample
from libtool.settings import load_settings

EXTRACTION = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction
PORT = 8765
NAMES = ["inner.jpg", "cover.jpg", "abstract1.jpg"]
MARKUP = "<b>Sentinel</b>"
ORIGIN = {"HTTP_ORIGIN": f"http://127.0.0.1:{PORT}", "HTTP_SEC_FETCH_SITE": "same-origin"}
Response = tuple[str, dict[str, str], str]


@pytest.fixture
def layout(tmp_path: Path) -> Layout:
    """item01: class A (year-marker, title-separator); item02: class B (an author, a title ds@v1 cuts short, a
    department holding markup, a language); item07: forced."""
    meta: dict[str, dict[str, Any]] = {
        "item01": {"date_printed": "1445هـ"},
        "item02": {"department_forms": [MARKUP]},
        "item07": {},
    }
    changes: dict[str, dict[str, Any]] = {
        "item01": {"year": "1445 ه", "title": "Sentinel Main Title: Sentinel Subtitle"},
        "item02": {
            "author": "Sentinel Auther",
            "title": "Sentinel Main Title",
            "department": "Sentinel Department",
            "language": "arabic",
        },
        "item07": {"college": "Sentinel Other College"},
    }
    drafts = {s: {item: draft(s, item, NAMES, **values) for item, values in meta.items()} for s in ("fable", "opus")}
    references = {item: reference(**found) for item, found in changes.items()}
    layout = build(tmp_path, dict.fromkeys(meta, NAMES), drafts, references)
    write_comparison(layout.local, compare(layout.local, layout.dataset, EXTRACTION))
    take_sample(layout.local)
    return layout


@pytest.fixture
def app(layout: Layout) -> PageApp:
    return PageApp(layout.local, PORT, io.StringIO())


def _call(app: PageApp, path: str = "/", form: dict[str, str] | None = None, **headers: str) -> Response:
    body = urlencode(form).encode() if form is not None else b""
    environ: dict[str, Any] = (
        {
            "REQUEST_METHOD": "POST" if form is not None else "GET",
            "PATH_INFO": path,
            "QUERY_STRING": "",
            "HTTP_HOST": f"127.0.0.1:{PORT}",
            "REMOTE_ADDR": "127.0.0.1",
            "CONTENT_LENGTH": str(len(body)),
            "wsgi.input": io.BytesIO(body),
        }
        | (ORIGIN if form is not None else {})
        | headers
    )
    seen: dict[str, Any] = {}

    def start(status: str, sent: list[tuple[str, str]], exc_info: Any = None) -> Callable[[bytes], object]:
        seen["status"], seen["headers"] = status, dict(sent)
        return lambda data: None

    starter: StartResponse = start
    text = b"".join(app(environ, starter)).decode("utf-8")
    return seen["status"], seen["headers"], text


def _basis(html: str) -> str:
    found = re.search(r'name="basis" value="([0-9a-f]{64})"', html)
    assert found is not None
    return found.group(1)


def _decisions(layout: Layout) -> list[Any]:
    return read_decisions(layout.local / DECISIONS_NAME)[0]


def test_the_overview_shows_the_button_with_class_as_count(app: PageApp) -> None:
    status, _, html = _call(app)
    assert status == "200 OK"
    assert 'href="/bulk">اعتمد الفروق التي تفسرها القواعد (2)</a>' in html
    assert "تفسرها القواعد 2 (مفتوحة 2) · يحسمها المالك 4 (مفتوحة 4)" in html and 'href="/review"' in html


def test_the_confirmation_shows_the_count_then_saves_every_unit_on_one_click(layout: Layout, app: PageApp) -> None:
    status, _, html = _call(app, "/bulk")
    assert status == "200 OK" and "عدد الوحدات التي ستعتمد: 2" in html and 'action="/bulk"' in html
    assert html.index("عدد الوحدات التي ستعتمد") < html.index("item01/title") and "item02/author" not in html
    assert not (layout.local / DECISIONS_NAME).exists()  # showing saves nothing
    status, headers, _ = _call(app, "/bulk", {"token": app.token, "basis": _basis(html)})
    assert status == "303 See Other" and headers["Location"] == "/"
    saved = _decisions(layout)
    assert [(d.unit, d.choice, d.bulk) for d in saved] == [
        ("item01/title", "drafts", "title-separator"),
        ("item01/year", "drafts", "year-marker"),
    ]
    assert saved[1].value == "1445هـ" and saved[0].value["title_main"] == "Sentinel Main Title"
    assert isinstance(app.out, io.StringIO)
    assert app.out.getvalue() == "saved in bulk: 2 units (title-separator 1, year-marker 1)\n"
    assert "لا وحدة مفتوحة تفسرها القواعد" in _call(app)[2]
    assert "اعتماد جماعي: علامة التقويم كما طبعت" in _call(app, "/item/item01")[2]
    assert _call(app, "/bulk", {"token": app.token, "basis": _basis(html)})[0] == "400 Bad Request"
    assert len(_decisions(layout)) == 2


@pytest.mark.parametrize(
    ("form", "headers", "status"),
    [
        ({"token": ""}, {}, "403 Forbidden"),
        ({"token": "an-earlier-start"}, {}, "403 Forbidden"),
        ({"basis": "another"}, {}, "400 Bad Request"),  # a set other than the one shown
        ({}, {"HTTP_ORIGIN": "http://attacker.example"}, "403 Forbidden"),
        ({}, {"HTTP_SEC_FETCH_SITE": "cross-site"}, "403 Forbidden"),
    ],
)
def test_a_bulk_post_without_the_token_from_elsewhere_or_for_another_set_saves_nothing(
    layout: Layout, app: PageApp, form: dict[str, str], headers: dict[str, str], status: str
) -> None:
    sent = {"token": app.token, "basis": _basis(_call(app, "/bulk")[2])} | form
    assert _call(app, "/bulk", sent, **headers)[0] == status
    assert not (layout.local / DECISIONS_NAME).exists()


def test_the_review_table_lists_class_b_only_and_its_choices_return_to_it(layout: Layout, app: PageApp) -> None:
    status, _, html = _call(app, "/review")
    rows = re.findall(r'<tbody class="open" id="u-([^"]+)"', html)
    assert status == "200 OK" and rows == ["item02-title", "item02-author", "item02-department", "item02-language"]
    language = re.search(r'id="u-item02-language">(.*?)</tbody>', html, re.S)
    assert language is not None and 'value="typed"' not in language.group(1)  # derived, never typed (R-18)
    assert 'href="/item/item02#u-item02-language"' in language.group(1)
    assert "<b>Sentinel</b>" not in html and "&lt;b&gt;Sentinel&lt;/b&gt;" in html
    assert 'disabled="disabled"' in html and 'href="/item/item02#u-item02-title"' in html  # a title is typed there
    assert "/photo?unit=item02%2Fauthor&amp;n=0&amp;part=whole" in html
    form = {"token": app.token, "unit": "item02/author", "choice": "drafts", "back": "review"}
    status, headers, _ = _call(app, "/decide", form)
    assert status == "303 See Other" and headers["Location"] == "/review#u-item02-department"
    _call(app, "/decide", form | {"unit": "item02/department", "choice": "ds-v1"})
    _call(app, "/decide", form | {"unit": "item02/department", "choice": "typed", "value": " Sentinel Typed "})
    assert _call(app, "/decide", form | {"unit": "item02/title", "choice": "ds-v1"})[0] == "400 Bad Request"
    saved = _decisions(layout)
    assert [(d.choice, d.value, d.bulk) for d in saved] == [
        ("drafts", "Sentinel Author", None),
        ("ds-v1", "Sentinel Department", None),
        ("typed", "Sentinel Typed", None),
    ]
    assert re.findall(r'<tbody class="done" id="u-([^"]+)"', _call(app, "/review")[2]) == [
        "item02-author",
        "item02-department",
    ]


def test_the_classify_command_prints_counts_and_ids_only(layout: Layout, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["classify", "--local", str(layout.local)]) == 0
    out = capsys.readouterr().out
    assert "classify: class A, year-marker: 1 (item01/year)" in out
    assert "classify: class A 2, open 2; class B 4, open 4" in out and "Sentinel" not in out
