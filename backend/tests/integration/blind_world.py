"""S-15's plan on the fake Messages API, for the tests of the blind run and of the scoring command: ds_v2_synthetic's
four items, one setup of each model and component, every answer what the reference holds but where a test plants
another. Synthetic photos, references and answers only (R-10); no network."""

import asyncio
import base64
import itertools
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx2
import pytest
from ds_v2_synthetic import CHAIN, Layout, chain_drafts, written
from fake_api import RoutedAPI, Sleeps, ok, provider_settings, seeded_rng

from evals.dataset import load_dataset
from evals.named import named_plan
from evals.references import DS_V2
from evals.run import run_plan
from evals.runner import PlanKind, PreparedItem, item_run_costs, prepare
from libtool.provider.adapter import Adapter
from libtool.provider.client import ProviderClient
from libtool.settings import Settings

SETTINGS = provider_settings()
SEED = 20261224
ITEMS = tuple(CHAIN)
SETUPS = ("metadata sonnet low v1", "metadata opus low v1", "abstract sonnet low v1", "abstract opus low v1")
ITEM_RUNS, CALLS = 42, 48  # 3 runs x 2 models x (4 title pages, and 3 abstracts of 4 pages)
SONNET_CALL, OPUS_CALL = 3_664, 7_328  # the fake's 812 tokens in and 204 out, at $2 and $10 or $4 and $20 a million
TITLE = "inner.jpg"  # the photo that names a metadata call
LOOP = " ".join(["one two three four five six seven eight"] * 4)  # a page that repeats itself, so a suspect one
Asked = tuple[str, str, str]  # a request's model, item and photo
Answer = httpx2.Response | BaseException | dict[str, Any]  # a dict: what differs from the reference
Planted = Mapping[Asked, Sequence[Answer]]


@dataclass(frozen=True)
class Said:
    """What a command printed: `plan`, before any call, its dry run and its paid run alike; `then`, all that the paid
    run printed after it."""

    code: int
    plan: list[str]
    then: list[str]


@dataclass(frozen=True)
class World:
    layout: Layout
    prepared: Mapping[str, PreparedItem]
    sent: Mapping[str, tuple[str, str]]  # an image as the request holds it: its item and photo
    answers: Mapping[tuple[str, str], dict[str, Any]]

    def key(self, body: Mapping[str, Any]) -> Asked:
        images = [block["source"]["data"] for block in body["messages"][0]["content"] if block["type"] == "image"]
        return (body["model"].split("-")[1], *self.sent[images[0]])

    def asked(self, fake: RoutedAPI) -> Counter[Asked]:
        """How often each model was asked for each photo."""
        return Counter(self.key(body) for _, body in fake.requests)

    @property
    def each_call(self) -> Counter[Asked]:
        """The plan's calls, each once per run."""
        return Counter({(model, *photo): 3 for model in ("sonnet", "opus") for photo in self.answers})

    @property
    def worst(self) -> int:
        """What the plan's dearest item-run can cost: both attempts at their token cap."""
        order = named_plan("S-15", ITEMS, SETUPS, 3).build(self.prepared)
        return 2 * max(item_run_costs(run, self.prepared, SETTINGS.provider.prices).ceiling for run in order)

    def fake(self, planted: Planted | None = None, events: Mapping[int, Answer] | None = None) -> RoutedAPI:
        """Every request answered with what the reference holds, but for the first ones of a model on a photo, which
        `planted` answers one by one, and those that `events` names by their number over the whole test."""
        seen: Counter[Asked] = Counter()

        async def answer(request: httpx2.Request) -> httpx2.Response:
            key = self.key(json.loads(request.content))
            given = (planted or {}).get(key, ())
            change: Answer = given[seen[key]] if seen[key] < len(given) else {}
            seen[key] += 1
            change = (events or {}).get(len(fake.requests), change)
            if isinstance(change, BaseException):
                raise change
            return change if isinstance(change, httpx2.Response) else ok(json.dumps(self.answers[key[1:]] | change))

        fake = RoutedAPI({label: [answer] * 1000 for label in ("Title page", "Abstract page 1", "Abstract page 2")})
        return fake

    def command(self, runs: Path, fake: RoutedAPI, *, kind: PlanKind | None = None, cap: int | None = None) -> Said:
        """The command as the owner gives it: the dry run, then the paid run with the id that the dry run printed."""

        def once(identity: str | None) -> tuple[int, list[str]]:
            lines: list[str] = []
            run = run_plan(
                SETTINGS,
                kind or named_plan("S-15", ITEMS, SETUPS, 3),
                dataset=self.layout.dataset,
                runs=runs,
                seed=SEED,
                confirm=identity,
                cap_micro_usd=cap,
                transport=fake.transport(),
                environ={},
                emit=lines.append,
            )
            return asyncio.run(run), lines

        made = len(fake.requests)
        code, dry = once(None)
        assert (code, len(fake.requests)) == (0, made)
        plan = list(itertools.takewhile(lambda line: not line.startswith("dry run: "), dry))
        code, paid = once(plan[0].split("plan ", 1)[1].split()[0])
        assert paid[: len(plan)] == plan
        return Said(code, plan, paid[len(plan) :])


def world(tmp: Path, drafts: Mapping[str, Mapping[str, dict[str, Any]]] | None = None) -> World:
    """The synthetic dataset, from chain_drafts() or these, with V2's outputs beside it: V2 has every author and title
    wrong and cuts each page, so the bars are §3.4's lowest, 80% and 92%."""
    drafts = drafts or chain_drafts()
    layout = written(tmp, drafts)
    prepared = asyncio.run(prepare(layout.dataset, ITEMS, SETTINGS.images, DS_V2))
    uploads = load_dataset(layout.dataset, DS_V2, ITEMS).photos
    sent: dict[str, tuple[str, str]] = {}
    answers: dict[tuple[str, str], dict[str, Any]] = {}
    for item, draft in drafts["opus"].items():  # what CHAIN's references hold
        ready = prepared[item]
        assert ready.title_page is not None
        images = [(ready.title_page, TITLE)]
        images += [(page, path.name) for page, path in zip(ready.pages, uploads[item].abstract_pages, strict=True)]
        sent |= {base64.b64encode(image.image.jpeg).decode("ascii"): (item, photo) for image, photo in images}
        pages = {page["photo"]: {k: v for k, v in page.items() if k != "photo"} for page in draft["pages"]}
        answers |= {(item, photo): draft["metadata"] if photo == TITLE else pages[photo] for _, photo in images}
        _write_v2(layout.dataset, item)
    return World(layout, prepared, sent, answers)


def _write_v2(root: Path, item: str) -> None:
    reference = json.loads((root / "ds-v2" / item / "expected.json").read_text(encoding="utf-8"))
    pages = [" ".join(page["text"].split()[:-3]) for page in reference["abstract_pages"]]
    result = reference | {"supervisor": "\n".join(reference["supervisors"]), "abstract": "\n\n".join(pages) or None}
    result |= {"author": "V2 author", "title": "V2 title"}
    output = {"result": result, "model_name": "synthetic", "saved_at": "2026-07-20T00:00:00"}
    (root / item / "actual").mkdir()
    (root / item / "actual" / "ocr.json").write_text(json.dumps(output), encoding="utf-8")


def quicken(monkeypatch: pytest.MonkeyPatch) -> None:
    """No test waits: a run's folder is named by the second it starts in, and a second attempt waits for some."""

    class Clock:
        time = datetime(2026, 12, 24, tzinfo=UTC)

        def now(self, zone: object) -> datetime:
            self.time += timedelta(seconds=1)
            return self.time

    def adapter(settings: Settings, client: ProviderClient) -> Adapter:
        return Adapter(settings, client, rng=seeded_rng(), sleep=Sleeps())

    clock = Clock()
    monkeypatch.setattr("evals.run.datetime", clock)
    monkeypatch.setattr("evals.decision.__main__.datetime", clock)
    monkeypatch.setattr("evals.rescore.datetime", clock)
    monkeypatch.setattr("evals.run.Adapter", adapter)
