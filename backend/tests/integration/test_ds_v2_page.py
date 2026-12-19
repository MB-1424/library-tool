"""The comparison page through its WSGI app (S-12 AC-8): 127.0.0.1 only; a value holding markup shown as text; a POST
with the token appends one decision, one without it or from a foreign origin writes nothing; a later decision counts
last; photos served by unit, never by a path from the request; no value logged. Also the typed and null choices, a full
read's wait for its page's units, and `compare` and `sample` needing `check`. Every draft, reference and photo here is
synthetic, in a temporary folder (R-10)."""

import http.client
import io
import json
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any
from urllib.parse import quote, urlencode
from wsgiref.types import StartResponse

import pytest
from ds_v2_synthetic import Layout, build, clean_trails, draft, edited, page

from evals.ds_v2.__main__ import main
from evals.ds_v2.compare import build as compare
from evals.ds_v2.compare import load_comparison, write_comparison
from evals.ds_v2.decisions import DECISIONS_NAME, State, read_decisions
from evals.ds_v2.page import PageApp, PageError, build_server
from evals.ds_v2.sample import SAMPLE_NAME, take_sample
from libtool.settings import load_settings

EXTRACTION = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction
PORT = 8765
MARKUP = "<script>alert('Sentinel')</script>"
PHOTOS = {
    "item01": ["inner.jpg", "cover.jpg", "abstract1.jpg", "abstractEN.jpg"],
    "item02": ["inner.jpg", "cover.jpg", "abstract1.jpg"],
    "item03": ["inner.jpg", "cover.jpg", "abstract1.jpg"],
}
Response = tuple[str, dict[str, str], bytes]


@pytest.fixture
def layout(tmp_path: Path) -> Layout:
    opus = {
        "item01": draft("opus", "item01", PHOTOS["item01"], author=MARKUP),
        "item02": edited(draft("opus", "item02", PHOTOS["item02"]), pages=[page("abstract1.jpg", text="alpha BETA")]),
    }
    fable = {
        "item02": edited(draft("fable", "item02", PHOTOS["item02"]), pages=[page("abstract1.jpg", text="alpha beta")])
    }
    found = build(tmp_path, PHOTOS, {"fable": fable, "opus": opus})
    write_comparison(found.local, compare(found.local, found.dataset, EXTRACTION))
    take_sample(found.local)
    _sample(found, ["item02/abstract1.jpg", "item01/abstract1.jpg", "item03/abstract1.jpg"])
    return found


@pytest.fixture
def app(layout: Layout) -> PageApp:
    return PageApp(layout.local, PORT, io.StringIO())


def _sample(layout: Layout, pages: list[str]) -> None:
    """The sample with these pages (the draw is AC-7's): a page with a span among them, for the full-read tests."""
    path = layout.local / SAMPLE_NAME
    record = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(record | {"pages": pages}), encoding="utf-8")


def _call(app: PageApp, path: str = "/", *, method: str = "GET", body: bytes = b"", **headers: str) -> Response:
    route, _, query = path.partition("?")
    environ: dict[str, Any] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": route,
        "QUERY_STRING": query,
        "HTTP_HOST": f"127.0.0.1:{PORT}",
        "REMOTE_ADDR": "127.0.0.1",
        "CONTENT_LENGTH": str(len(body)),
        "wsgi.input": io.BytesIO(body),
    } | headers
    seen: dict[str, Any] = {}

    def start(status: str, sent: list[tuple[str, str]], exc_info: Any = None) -> Callable[[bytes], object]:
        seen["status"], seen["headers"] = status, dict(sent)
        return lambda data: None

    starter: StartResponse = start
    chunks = app(environ, starter)
    return seen["status"], seen["headers"], b"".join(chunks)


def _post(app: PageApp, unit: str, choice: str, token: str | None = None, **fields: str) -> Response:
    form = {"unit": unit, "choice": choice, **fields} | ({"token": token} if token is not None else {})
    origin = {"HTTP_ORIGIN": f"http://127.0.0.1:{PORT}", "HTTP_SEC_FETCH_SITE": "same-origin"}
    return _call(app, "/decide", method="POST", body=urlencode(form).encode(), **origin)


def _decisions(layout: Layout) -> list[Any]:
    return read_decisions(layout.local / DECISIONS_NAME)[0]


def test_the_server_binds_127_0_0_1_and_answers_as_it_only(app: PageApp) -> None:
    with build_server(app, 0) as server:
        assert server.server_address[0] == "127.0.0.1"
    assert _call(app)[0] == "200 OK"
    assert _call(app, HTTP_HOST="localhost:8765")[0] == "403 Forbidden"
    assert _call(app, HTTP_HOST="attacker.example")[0] == "403 Forbidden"  # DNS rebinding finds no page
    assert _call(app, REMOTE_ADDR="192.0.2.7")[0] == "403 Forbidden"
    assert _call(app, HTTP_SEC_FETCH_SITE="cross-site")[0] == "403 Forbidden"  # loading it from another site
    link = _call(app, "/item/item01", HTTP_SEC_FETCH_SITE="cross-site", HTTP_SEC_FETCH_MODE="navigate")
    assert link[0] == "200 OK"  # a link from elsewhere opens the page, reading nothing
    assert (
        _call(app, "/photo?unit=item01%2Ftitle&n=0&part=whole", HTTP_SEC_FETCH_SITE="cross-site")[0] == "403 Forbidden"
    )


def test_a_value_holding_markup_is_shown_as_text_and_no_script_runs(app: PageApp) -> None:
    status, headers, body = _call(app, "/item/item01")
    html = body.decode("utf-8")
    assert status == "200 OK" and "<script" not in html
    assert "&lt;script&gt;alert(&#x27;Sentinel&#x27;)&lt;/script&gt;" in html
    assert "default-src 'none'" in headers["Content-Security-Policy"] and headers["Cache-Control"] == "no-store"
    assert 'dir="rtl"' in html and 'lang="ar"' in html
    assert '<details class="card agreed"' in html and '<section class="card open"' in html


def test_a_post_with_the_token_appends_one_decision_and_returns_to_the_next_unit(layout: Layout, app: PageApp) -> None:
    status, headers, _ = _post(app, "item01/author", "opus", app.token)
    assert status == "303 See Other" and headers["Location"].startswith("/item/item01#u-item01-")
    (decision,) = _decisions(layout)
    assert (decision.unit, decision.choice, decision.value) == ("item01/author", "opus", MARKUP)
    assert decision.comparison == app.sha256 and decision.time.endswith("Z")


def test_a_form_posted_from_the_page_by_a_browser_is_saved(layout: Layout, app: PageApp) -> None:
    """The Origin a browser sends on a same-origin form POST follows the page's Referrer-Policy (the Fetch standard's
    request-origin serialization): "null" under no-referrer, which Chrome sent to round 2's page, so every click was
    refused ([DOC r47]); the page's own origin under same-origin."""
    _, headers, _ = _call(app, "/item/item01")
    origin = "null" if headers["Referrer-Policy"] == "no-referrer" else f"http://127.0.0.1:{PORT}"
    form = urlencode({"token": app.token, "unit": "item01/author", "choice": "opus"}).encode()
    sent = {"HTTP_ORIGIN": origin, "HTTP_SEC_FETCH_SITE": "same-origin"}
    assert _call(app, "/decide", method="POST", body=form, **sent)[0] == "303 See Other"
    assert headers["Referrer-Policy"] == "same-origin" and len(_decisions(layout)) == 1  # no referrer leaves the page


@pytest.mark.parametrize(
    "headers",
    [
        {},
        {"HTTP_ORIGIN": "http://attacker.example"},
        {"HTTP_ORIGIN": "null"},
        {"HTTP_SEC_FETCH_SITE": "cross-site"},
        {"HTTP_SEC_FETCH_SITE": "same-site"},
    ],
)
def test_a_post_without_the_token_or_from_elsewhere_writes_nothing(
    layout: Layout, app: PageApp, headers: dict[str, str]
) -> None:
    token = None if not headers else app.token
    form = urlencode({"unit": "item01/author", "choice": "opus"} | ({"token": token} if token else {})).encode()
    assert _call(app, "/decide", method="POST", body=form, **headers)[0] == "403 Forbidden"
    assert _post(app, "item01/author", "opus", "a-token-from-an-earlier-start")[0] == "403 Forbidden"
    assert not (layout.local / DECISIONS_NAME).exists()


def test_a_later_decision_counts_last(layout: Layout, app: PageApp) -> None:
    for choice in ("opus", "fable"):
        assert _post(app, "item01/author", choice, app.token)[0] == "303 See Other"
    state, _ = app.state()
    assert state.current["item01/author"].choice == "fable" and len(_decisions(layout)) == 2
    assert state.current["item01/author"].value == "Sentinel Author"


def test_typed_null_and_refused_choices(layout: Layout, app: PageApp) -> None:
    assert _post(app, "item01/author", "typed", app.token, value="  Typed  Name ")[0] == "303 See Other"
    assert _post(app, "item01/author", "null", app.token)[0] == "303 See Other"
    assert _post(app, "item01/author", "typed", app.token, value=" ")[0] == "400 Bad Request"
    assert _post(app, "item01/author", "ds-v2", app.token)[0] == "400 Bad Request"
    assert _post(app, "item99/author", "opus", app.token)[0] == "400 Bad Request"
    title = {"title_main": "", "title_separator": " : "}
    assert _post(app, "item01/title", "typed", app.token, **title)[0] == "400 Bad Request"
    title["title_main"] = "Typed Title"
    assert _post(app, "item01/title", "typed", app.token, **title)[0] == "303 See Other"
    assert _post(app, "item01/supervisors", "typed", app.token, value="One Name\r\n\r\nTwo Name")[0] == "303 See Other"
    values = [d.value for d in _decisions(layout)]
    assert values[:2] == ["Typed  Name", None] and values[2]["title_separator"] == " : " and values[2]["title_main"]
    assert values[3] == ["One Name", "Two Name"]


def test_photos_are_served_by_unit_never_by_a_path_from_the_request(layout: Layout, app: PageApp) -> None:
    status, headers, data = _call(app, f"/photo?unit={quote('item01/title', safe='')}&n=0&part=whole")
    assert status == "200 OK" and headers["Content-Type"] == "image/jpeg"
    assert data == (layout.local / "fable" / "images" / "item01" / "inner.jpg").read_bytes()
    half = _call(app, f"/photo?unit={quote('item02/abstract1.jpg/text/1', safe='')}&n=0&part=bottom")[2]
    assert half == (layout.local / "fable" / "images" / "item02" / "abstract1-bottom.jpg").read_bytes()
    for query in (
        "unit=..%2F..%2Fguard%2Fcanary.txt&n=0&part=whole",
        f"unit={quote('item01/title', safe='')}&n=0&part=..%2F..%2Fguard%2Fcanary.txt",
        f"unit={quote('item01/title', safe='')}&n=0&part=top",
        f"unit={quote('item01/title', safe='')}&n=9&part=whole",
        "unit=item01&n=0&part=whole",
    ):
        assert _call(app, f"/photo?{query}")[0] == "404 Not Found", query


def test_no_value_is_logged(layout: Layout, app: PageApp, capsys: pytest.CaptureFixture[str]) -> None:
    _call(app, "/item/item01")
    _post(app, "item01/author", "opus", app.token)
    _post(app, "item01/author", "typed", app.token, value="Sentinel Typed")
    assert isinstance(app.out, io.StringIO)
    assert app.out.getvalue().splitlines() == ["saved: item01/author (opus)", "saved: item01/author (typed)"]
    with build_server(app, 0) as server:  # a real request through the real server: no request line on stderr
        thread = threading.Thread(target=server.handle_request)
        thread.start()
        connection = http.client.HTTPConnection("127.0.0.1", server.server_address[1], timeout=10)
        connection.request("GET", "/item/item01?" + quote(MARKUP))
        connection.getresponse().read()
        connection.close()
        thread.join(10)
    assert capsys.readouterr() == ("", "")


def test_a_full_read_waits_for_its_units_and_goes_stale_when_they_change(layout: Layout, app: PageApp) -> None:
    unit = "item02/abstract1.jpg/page"
    assert _post(app, unit, "confirmed", app.token, basis="")[0] == "400 Bad Request"
    assert "item02/abstract1.jpg/page" in [u["id"] for u in app.state()[0].open_units("item02")]
    _post(app, "item02/abstract1.jpg/text/1", "opus", app.token)
    state, _ = app.state()
    parts, still = state.page_parts("item02/abstract1.jpg")
    assert still == 0 and parts["text"] == "alpha BETA"
    assert _post(app, unit, "confirmed", app.token, basis="another")[0] == "400 Bad Request"
    assert (
        _post(app, unit, "confirmed", app.token, basis=state.basis("item02/abstract1.jpg") or "")[0] == "303 See Other"
    )
    assert not app.state()[0].is_open(app.state()[0].units[unit])
    _post(app, "item02/abstract1.jpg/text/1", "fable", app.token)
    state, _ = app.state()
    assert state.is_open(state.units[unit]) and "item02/abstract1.jpg/page" in [u["id"] for u in state.open_units()]


def test_serve_refuses_drafts_that_changed_after_compare(layout: Layout) -> None:
    path = layout.local / "fable" / "drafts" / "item03.json"
    path.write_text(
        json.dumps(edited(json.loads(path.read_text(encoding="utf-8")), model="Claude Fable 5.2 (b)")), "utf-8"
    )
    with pytest.raises(PageError, match="changed since compare"):
        PageApp(layout.local, PORT, io.StringIO())


def test_compare_and_sample_need_check_to_pass(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    found = build(tmp_path, PHOTOS)
    args = ["--local", str(found.local), "--repo", str(found.repo), "--dataset", str(found.dataset)]
    args += ["--projects", str(found.projects)]
    assert main(["compare", *args]) == 1 and main(["sample", *args]) == 1  # no guard log, no transcript
    assert not (found.local / "comparison.json").exists()
    clean_trails(found)
    assert main(["compare", *args]) == 0 and main(["sample", *args]) == 0
    out = capsys.readouterr().out
    assert "refused: `check` must pass first" in out and "comparison.json written" in out and "Sentinel" not in out
    assert State(*load_comparison(found.local), [], []).open_units() == []


def test_a_look_alike_difference_shows_its_code_points_and_an_empty_side_says_so(tmp_path: Path) -> None:
    texts = {"fable": "alpha، beta", "opus": "alpha, beta gamma"}
    drafts = {
        session: {
            "item03": edited(draft(session, "item03", PHOTOS["item03"]), pages=[page("abstract1.jpg", text=text)])
        }
        for session, text in texts.items()
    }
    found = build(tmp_path, PHOTOS, drafts)
    write_comparison(found.local, compare(found.local, found.dataset, EXTRACTION))
    take_sample(found.local)
    html = _call(PageApp(found.local, PORT, io.StringIO()), "/item/item03")[2].decode("utf-8")
    assert 'D-F <span class="code">، U+060C</span> ≠ D-O <span class="code">, U+002C</span>' in html
    assert '<span class="null">بلا كلمات</span>' in html  # D-F has no word where D-O has "gamma"
