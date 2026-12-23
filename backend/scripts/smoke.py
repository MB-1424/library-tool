"""The S-11 live smoke (AC-8; R-28, R-19; CLAUDE_V3.md 4.14 and §9 S-11): item04 through the extraction service on
claude-sonnet-5-5 and claude-opus-5-5, each with one metadata call (the title page, then the cover) and one abstract
call (abstract1.jpg as page 0) at effort low, adaptive thinking and max_tokens 16,000, the current prompts: 4 calls, at
most 8 attempts. Run by hand on the owner's Mac after the owner's Console check (§3.4), never by pytest or CI; sending
these three photos to Anthropic is approved (D-05; decision 3 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r30]).

The app's settings load the key from backend/.env (R-11); this script never reads, prints or logs it. It prints, per
call, the outcome and code, attempts, HTTP status, duration, request and workspace ids by prefix and length, the
returned model, the four usage counts, tier, geo and cost; per component its outcome, code, flag names and each value's
length; then the totals. The values go only into a new JSON file in the gitignored eval/local/smoke/ (R-10), never
overwritten. Before anything is printed or written, the printed lines, the log lines and the file's text are searched
for the key and for anything shaped like an `sk-` key; on a hit only the failure is printed and nothing is written.

Run in backend/: .venv/bin/python -X warn_default_encoding -m scripts.smoke
"""

import asyncio
import dataclasses
import io
import json
import os
import sys
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from libtool.extraction.flags import Flag
from libtool.extraction.service import (
    AbstractOutcome,
    CallRecord,
    ExtractionService,
    ItemImages,
    ItemResult,
    MetadataOutcome,
)
from libtool.extraction.settings import ComponentSettings, ExtractionSettings
from libtool.images.normalize import ImageRole, NormalizedImage, normalize_image_async
from libtool.observability.logs import configure_logging, reset_logging
from libtool.observability.redact import redact_text
from libtool.provider.adapter import Adapter
from libtool.provider.client import build_client
from libtool.provider.types import Effort, Outcome, Thinking
from libtool.settings import Settings, SettingsError, load_settings
from scripts.live_check import holds_no_key, masked

BACKEND = Path(__file__).resolve().parents[1]
REPO = BACKEND.parent
ITEM = REPO / "eval" / "item04"
RESULTS = REPO / "eval" / "local" / "smoke"  # gitignored (R-10)
MODELS = ("claude-sonnet-5-5", "claude-opus-5-5")
EFFORT: Effort = "low"
THINKING: Thinking = "adaptive"
MAX_TOKENS = 16_000
# The photos sent, by role (§2): the title page, the cover, and the abstract's first page as page 0.
PHOTOS = (
    ("inner.jpg", ImageRole.TITLE_PAGE),
    ("cover.jpg", ImageRole.COVER),
    ("abstract1.jpg", ImageRole.ABSTRACT_PAGE),
)
# What every call must report back (4.5, 4.14): the standard tier, global inference, both cache counts 0.
TIER, GEO = "standard", "global"

Run = tuple[str, ItemResult]  # a model and its item's result


def extraction_for(base: ExtractionSettings, model: str) -> ExtractionSettings:
    """The committed [extraction] settings with both calls on `model` at the smoke's effort, thinking and output cap;
    the language share and the flags stay as committed."""
    component = ComponentSettings(model=model, effort=EFFORT, thinking=THINKING, max_tokens=MAX_TOKENS)
    return base.model_copy(update={"metadata": component, "abstract": component})


def _length(value: str | None) -> str:
    return "null" if value is None else str(len(value))


def _code(code: object) -> str:
    return "-" if code is None else str(code)


def _flags(flags: Sequence[Flag]) -> str:
    named = [f"{flag.name.value} ({flag.field}{'' if flag.page is None else f', page {flag.page}'})" for flag in flags]
    return ", ".join(named) or "none"


def _call(model: str, call: CallRecord) -> tuple[list[str], bool]:
    """A call's lines, and whether it held AC-8: ok, both ids, the model asked, cache counts 0, tier, geo, a cost."""
    last = call.attempts[-1]
    kind, usage = last.classification, last.usage
    lines = [
        f"{model} · {call.label} call: outcome {kind.outcome.value}, code {_code(kind.code)}, attempts "
        f"{len(call.attempts)}, HTTP {kind.http_status or '-'}, duration {round(last.duration_s * 1000):,} ms"
    ]
    lines += [
        f"  attempt {earlier.number}: outcome {earlier.classification.outcome.value}, code "
        f"{_code(earlier.classification.code)}, HTTP {earlier.classification.http_status or '-'}, duration "
        f"{round(earlier.duration_s * 1000):,} ms"
        for earlier in call.attempts[:-1]
    ]
    lines.append(
        f"  request id {masked(last.request_id)}, workspace id {masked(last.workspace_id)}, "
        f"returned model {last.returned_model or '-'}"
    )
    if usage is not None:
        lines.append(
            f"  usage: input {usage.input_tokens:,}, output {usage.output_tokens:,}, cache creation "
            f"{usage.cache_creation_input_tokens}, cache read {usage.cache_read_input_tokens}; service tier "
            f"{usage.service_tier}; inference geo {usage.inference_geo}; cost {call.cost_micro_usd:,} micro-USD"
        )
    held = (
        kind.outcome is Outcome.OK
        and bool(last.request_id and last.workspace_id)
        and last.returned_model == call.model
        and usage is not None
        and (usage.cache_creation_input_tokens, usage.cache_read_input_tokens) == (0, 0)
        and (usage.service_tier, usage.inference_geo) == (TIER, GEO)
        and last.cost_micro_usd is not None
    )
    return lines, held


def _metadata_line(model: str, metadata: MetadataOutcome) -> str:
    head = f"{model} · metadata component: {metadata.outcome}, code {_code(metadata.code)}"
    result = metadata.result
    if result is None:
        return f"{head}, no result"
    supervisors = "[" + ", ".join(str(len(name)) for name in result.supervisors) + "]"
    return (
        f"{head}, flags {_flags(result.flags)}; lengths: title {_length(result.title)}, author "
        f"{_length(result.author)}, supervisors {supervisors}, year {_length(result.year)}, college "
        f"{_length(result.college)}, department {_length(result.department)}"
    )


def _abstract_lines(model: str, abstract: AbstractOutcome) -> list[str]:
    lines = [f"{model} · abstract component: {abstract.outcome}"]
    for page in abstract.pages:
        parts = page.page
        sizes = "no output"
        if parts is not None:
            sizes = (
                f"lengths: header {_length(parts['header'])}, text {_length(parts['text'])}, keywords "
                f"{_length(parts['keywords'])}"
            )
        lines.append(
            f"  page {page.index}: {page.outcome}, code {_code(page.code)}, flags {_flags(page.flags)}; {sizes}"
        )
    composed = abstract.result
    if composed is None:
        lines.append("  composed: none (a page not ok, or no language)")
    else:
        lines.append(
            f"  composed: flags {_flags(composed.flags)}; lengths: abstract {_length(composed.abstract)}, keywords "
            f"{_length(composed.keywords)}"
        )
    return lines


def report(runs: Sequence[Run]) -> tuple[list[str], bool]:
    """The lines to print, lengths in place of values, and whether every expectation of AC-8 held."""
    lines: list[str] = []
    passed = True
    calls = attempts = total = 0
    for model, result in runs:
        metadata, abstract = result.metadata, result.abstract
        if metadata is None or abstract is None or [page.index for page in abstract.pages] != [0]:
            lines.append(f"{model}: a component or the abstract page is missing")
            passed = False
            continue
        for call in (metadata.call, abstract.pages[0].call):
            call_lines, held = _call(model, call)
            lines += call_lines
            passed = passed and held
            calls, attempts = calls + 1, attempts + len(call.attempts)
        lines.append(_metadata_line(model, metadata))
        lines += _abstract_lines(model, abstract)
        passed = passed and metadata.parts is not None and abstract.pages[0].page is not None  # parsed outputs
        total += result.cost_micro_usd
    lines.append(f"total: {calls} calls, {attempts} attempts, cost {total:,} micro-USD (${total / 1_000_000:.6f})")
    return lines, passed


def document(
    runs: Sequence[Run], photos: Sequence[tuple[str, NormalizedImage]], started: datetime
) -> dict[str, object]:
    """The whole result, values included, for the gitignored file only (R-10)."""
    return {
        "smoke": "S-11 round 3, AC-8",
        "started_utc": started.isoformat(),
        "item": "eval/item04",
        "effort": EFFORT,
        "thinking": THINKING,
        "max_tokens": MAX_TOKENS,
        "photos": [
            {
                "photo": name,
                "role": image.role.value,
                "source_format": image.source_format,
                "source_px": [image.source_width, image.source_height],
                "source_sha256": image.source_sha256,
                "crop_box": image.crop.box,
                "sides_cut": [side.value for side in image.crop.cropped],
                "sent_px": [image.image.width, image.image.height],
                "visual_tokens": image.visual_tokens,
            }
            for name, image in photos
        ],
        "runs": [
            {"model": model, "cost_micro_usd": result.cost_micro_usd, "result": dataclasses.asdict(result)}
            for model, result in runs
        ],
        "total_cost_micro_usd": sum(result.cost_micro_usd for _, result in runs),
    }


def result_path(started: datetime) -> Path:
    return RESULTS / f"smoke-{started:%Y%m%dT%H%M%SZ}.json"


def holds_none(lines: Sequence[str], log: str, text: str, key: str) -> bool:
    """Whether the printed lines, the log and the file's text hold neither the key nor anything like an `sk-` key."""
    return holds_no_key("\n".join([*lines, log, text]), key)


async def _smoke(settings: Settings) -> tuple[list[tuple[str, NormalizedImage]], list[Run]]:
    """Normalizes the three photos as S-09 does for every upload, then runs each model's item, one after the other."""
    photos = [
        (name, await normalize_image_async((ITEM / name).read_bytes(), role, settings.images)) for name, role in PHOTOS
    ]
    loaded = dict(photos)
    images = ItemImages(loaded["inner.jpg"], loaded["cover.jpg"], {0: loaded["abstract1.jpg"]})
    client = build_client(settings)
    try:
        adapter = Adapter(settings, client)
        runs: list[Run] = []
        for model in MODELS:
            service = ExtractionService(adapter, extraction_for(settings.extraction, model))
            runs.append((model, await service.extract(images)))
        return photos, runs
    finally:
        await client.close()


def main() -> int:
    started = datetime.now(UTC)
    try:
        settings = load_settings(BACKEND / "settings.toml", BACKEND / ".env", os.environ)
    except SettingsError as error:  # each problem names a setting, never a value (R-23)
        print("CONFIG_INVALID:", "; ".join(error.problems))
        return 2
    key = settings.provider_api_key.get_secret_value() if settings.provider_api_key is not None else ""
    log = io.StringIO()
    configure_logging(settings, stream=log)
    try:
        photos, runs = asyncio.run(_smoke(settings))
    except Exception as error:  # no traceback: it would carry local paths (I-50); the message is redacted
        print(f"smoke stopped: {type(error).__name__}: {redact_text(str(error), known_secrets=(key,))}")
        return 4
    finally:
        reset_logging()
    lines, passed = report(runs)
    path = result_path(started)
    lines.append(f"result file (values; gitignored): {path.relative_to(REPO)}")
    text = json.dumps(document(runs, photos, started), ensure_ascii=False, indent=2) + "\n"
    if not holds_none(lines, log.getvalue(), text, key):
        print("no-key check: FAILED; nothing is printed or written")
        return 3
    RESULTS.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as file:  # a run's file is never overwritten (3.5)
        file.write(text)
    print("\n".join(lines))
    searched = f"{len(lines)} printed lines, {len(log.getvalue().splitlines())} log lines and the result file"
    print(f"no-key check: pass ({searched} searched)")
    print(f"AC-8 expectations: {'all held' if passed else 'NOT ALL HELD'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
