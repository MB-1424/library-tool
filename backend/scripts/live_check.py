"""The live check (S-10 round 5, AC-10; R-28, R-19): three calls to Claude through the adapter, run by hand on the
owner's Mac after the owner's Console check, never by pytest or CI. claude-sonnet-5-5 and claude-opus-5-5 each read a
small synthetic test card; claude-sonnet-5-5 then gets a synthetic card over Claude's 2,576-pixel edge, which must come
back PROVIDER_IMAGE_REJECTED with no second attempt (`oversized_image: "error"`; Q6, owner, 2026-11-07). Each call asks
for max_tokens 4,000 at effort low with adaptive thinking (decision 4 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r26]).

The app's settings load the key from backend/.env (R-11); this script never reads, prints or logs it, and shows request
and workspace ids by their prefix and length only. Before anything is printed, every line it would print and every log
line is searched for the key and for anything shaped like an `sk-` key; on a hit only the failure is printed.

Run in backend/: .venv/bin/python -X warn_default_encoding -m scripts.live_check
"""

import asyncio
import io
import json
import os
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pydantic import BaseModel

from libtool.observability.logs import configure_logging, reset_logging
from libtool.observability.redact import SK_KEY, redact_text
from libtool.provider.adapter import Adapter, CallResult
from libtool.provider.client import build_client
from libtool.provider.types import CallRequest, Code, Effort, ImagePart, Outcome
from libtool.settings import Settings, SettingsError, load_settings

BACKEND = Path(__file__).resolve().parents[1]
MAX_TOKENS = 4_000
EFFORT: Effort = "low"
WORD = "LANTERN"  # what the synthetic card says
LABEL = "Image 1: a synthetic test card"
INSTRUCTION = "Read the test card. Return the one word printed on it, exactly as printed, or null if there is none."
SMALL = (480, 160)  # 18 x 6 = 108 visual tokens
OVERSIZED = (3_000, 3_000)  # over the 2,576-pixel long edge and the 4,784-token cap (CLAUDE_V3.md 4.4)


class CardReading(BaseModel):
    word: str | None


@dataclass(frozen=True)
class Planned:
    model: str
    size: tuple[int, int]
    rejected: bool  # the oversized card must be refused, never downscaled


PLAN = (
    Planned("claude-sonnet-5-5", SMALL, rejected=False),
    Planned("claude-opus-5-5", SMALL, rejected=False),
    Planned("claude-sonnet-5-5", OVERSIZED, rejected=True),
)


def synthetic_card(width: int, height: int) -> bytes:
    """A white JPEG with WORD printed on it in black."""
    image = Image.new("RGB", (width, height), "white")
    font = ImageFont.load_default(size=min(height // 3, width // 8))
    ImageDraw.Draw(image).text((width // 10, height // 3), WORD, fill="black", font=font)
    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=90)
    return buffer.getvalue()


def request(planned: Planned) -> CallRequest:
    return CallRequest(
        model=planned.model,
        max_tokens=MAX_TOKENS,
        effort=EFFORT,
        thinking="adaptive",
        images=(ImagePart(LABEL, synthetic_card(*planned.size)),),
        instruction=INSTRUCTION,
        output_format=CardReading,
    )


def holds_no_key(text: str, key: str) -> bool:
    """Whether `text` holds neither the loaded key nor anything shaped like an `sk-` key."""
    return (not key or key not in text) and SK_KEY.search(text) is None


def masked(value: str | None) -> str:
    """An id by its prefix and length only: enough to show that it came back, nothing to look up."""
    if not value:
        return "missing"
    prefix = value.split("_", 1)[0] + "_" if "_" in value else value[:3]
    return f"{prefix}… ({len(value)} characters)"


def _attempt_fields(log: str, label: str) -> list[dict[str, object]]:
    lines = [json.loads(line) for line in log.splitlines() if line.strip()]
    return [
        line["fields"]
        for line in lines
        if line.get("event") == "provider attempt" and line.get("fields", {}).get("label") == label
    ]


def report(results: Sequence[CallResult], log: str) -> tuple[list[str], bool]:
    """The lines to print, and whether every expectation of AC-10 held."""
    lines: list[str] = []
    passed, total = True, 0
    for number, (planned, result) in enumerate(zip(PLAN, results, strict=True), 1):
        last = result.attempts[-1]
        usage, kind = last.usage, last.classification
        width, height = planned.size
        lines.append(f"call {number}: {planned.model}, a {width} x {height} synthetic card")
        lines.append(
            f"  outcome {result.outcome.value}, code {result.code.value if result.code else '-'}, "
            f"attempts {len(result.attempts)}, HTTP {kind.http_status}, duration {round(last.duration_s * 1000)} ms"
        )
        lines.append(
            f"  request id {masked(last.request_id)}, workspace id {masked(last.workspace_id)}, "
            f"returned model {last.returned_model or '-'}"
        )
        if usage is not None:
            lines.append(
                f"  usage: input {usage.input_tokens}, output {usage.output_tokens}, cache creation "
                f"{usage.cache_creation_input_tokens}, cache read {usage.cache_read_input_tokens}; service tier "
                f"{usage.service_tier}; inference geo {usage.inference_geo}; cost {result.cost_micro_usd} micro-USD"
            )
        total += result.cost_micro_usd
        if result.outcome is not Outcome.OK:  # the API's own words for any failure, the planned rejection included
            bodies = [fields.get("error_body") for fields in _attempt_fields(log, f"live check {number}")]
            error = bodies[-1].get("error") if bodies and isinstance(bodies[-1], dict) else None
            if isinstance(error, dict):
                lines.append(f"  the API's error: type {error.get('type')!r}, message {error.get('message')!r}")
        if planned.rejected:
            held = result.code is Code.PROVIDER_IMAGE_REJECTED and len(result.attempts) == 1
        else:
            reading = result.parsed.word if isinstance(result.parsed, CardReading) else None
            lines.append(f"  parsed output: word {reading!r} (the card says {WORD!r})")
            held = (
                result.outcome is Outcome.OK
                and isinstance(result.parsed, CardReading)
                and bool(last.request_id and last.workspace_id)
                and usage is not None
                and (usage.cache_creation_input_tokens, usage.cache_read_input_tokens) == (0, 0)
                and bool(usage.service_tier and usage.inference_geo)
                and last.cost_micro_usd is not None
            )
        lines.append(
            f"  expected {'PROVIDER_IMAGE_REJECTED after one attempt' if planned.rejected else 'ok'}: "
            f"{'held' if held else 'NOT HELD'}"
        )
        passed = passed and held
    lines.append(f"total cost: {total} micro-USD (${total / 1_000_000:.6f})")
    return lines, passed


async def _calls(settings: Settings) -> list[CallResult]:
    client = build_client(settings)
    adapter = Adapter(settings, client)
    try:
        return [await adapter.call(request(planned), label=f"live check {n}") for n, planned in enumerate(PLAN, 1)]
    finally:
        await client.close()


def main() -> int:
    try:
        settings = load_settings(BACKEND / "settings.toml", BACKEND / ".env", os.environ)
    except SettingsError as error:  # each problem names a setting, never a value (R-23)
        print("CONFIG_INVALID:", "; ".join(error.problems))
        return 2
    key = settings.provider_api_key.get_secret_value() if settings.provider_api_key is not None else ""
    log = io.StringIO()
    configure_logging(settings, stream=log)
    try:
        results = asyncio.run(_calls(settings))
    except Exception as error:  # no traceback: it would carry local paths (I-50); the message is redacted
        print(f"live check stopped: {type(error).__name__}: {redact_text(str(error), known_secrets=(key,))}")
        return 4
    finally:
        reset_logging()
    lines, passed = report(results, log.getvalue())
    searched = "\n".join(lines) + "\n" + log.getvalue()
    if not holds_no_key(searched, key):
        print("no-key check: FAILED; the output is withheld")
        return 3
    print("\n".join(lines))
    print(f"no-key check: pass ({len(lines)} printed lines and {len(log.getvalue().splitlines())} log lines searched)")
    print(f"AC-10 expectations: {'all held' if passed else 'NOT ALL HELD'}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
