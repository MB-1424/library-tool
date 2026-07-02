"""
_step20_spotcheck.py — THROWAWAY Step 20 spot-check: item10, vlm_split, STREAMING.

Verifies the streaming change on BOTH model calls:
  Call 1 = cover + inner  -> 7 metadata fields (response_format=json_object + stream)
  Call 2 = abstract page  -> verbatim transcription (plain text + stream)

For each call it reports time-to-first-byte, token usage (stream_options), the
output, finish_reason, and — critically — whether ANY reasoning text arrived on
the separate channel (must be 0, proving no thinking leaks into the JSON). It also
checks structured-output + streaming compatibility (Call 1 must yield valid JSON),
scores the abstract vs ground truth, and finally runs the REAL wired core path
(extraction.extract_fields, which now streams) as an end-to-end integration check.

Not part of the app/eval. Single item only — does NOT run the eval.
"""

from __future__ import annotations

import difflib
import json
import re
import time
from pathlib import Path

import config
from core import extraction
from core.extraction import (
    _build_client,
    _build_extra_body,
    _build_messages,
    _clean_text,
    _load_abstract_prompt,
    _load_prompt,
    _parse_model_json,
    _validate_and_fill,
)
from core.image_processing import preprocess_image

ITEM_DIR = Path(__file__).resolve().parent / "eval" / "item10"
CTX = 8192


def _collapse_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _arabic_only(text: str) -> str:
    out = []
    for ch in text or "":
        code = ord(ch)
        if (0x0600 <= code <= 0x06FF) or (0x0750 <= code <= 0x077F) or \
           (0x08A0 <= code <= 0x08FF) or (0xFB50 <= code <= 0xFDFF) or \
           (0xFE70 <= code <= 0xFEFF):
            out.append(ch)
    return "".join(out)


def _ratio(a: str, b: str) -> float:
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b).ratio()


def stream_call(client, label: str, messages: list[dict], structured: bool):
    """Mirror core's streamed call, but instrument TTFB / usage / reasoning leak."""
    kwargs: dict = {}
    if structured:
        kwargs["response_format"] = {"type": "json_object"}

    t0 = time.perf_counter()
    stream = client.chat.completions.create(
        model=config.MODEL_NAME,
        messages=messages,
        temperature=config.MODEL_TEMPERATURE,
        stream=True,
        stream_options={"include_usage": True},
        **kwargs,
        extra_body=_build_extra_body(),
    )
    content: list[str] = []
    reasoning: list[str] = []  # MUST stay empty (thinking disabled)
    finish = usage = ttfb = None
    for chunk in stream:
        if ttfb is None:
            ttfb = time.perf_counter() - t0
        if not chunk.choices:
            usage = getattr(chunk, "usage", None) or usage
            continue
        delta = chunk.choices[0].delta
        if getattr(delta, "content", None):
            content.append(delta.content)
        for attr in ("reasoning_content", "reasoning"):
            if getattr(delta, attr, None):
                reasoning.append(getattr(delta, attr))
        if chunk.choices[0].finish_reason:
            finish = chunk.choices[0].finish_reason
    total = time.perf_counter() - t0

    raw = "".join(content)
    rtext = "".join(reasoning)
    tot = usage.total_tokens if usage else None
    print(f"  [{label}] ttfb={ttfb:.1f}s total_gen={total:.1f}s finish={finish} "
          f"structured+stream={'OK' if structured else 'n/a'}")
    if usage:
        print(f"  [{label}] prompt={usage.prompt_tokens} completion={usage.completion_tokens} "
              f"total={tot}/{CTX} headroom={CTX - tot}")
    print(f"  [{label}] reasoning chars leaked = {len(rtext)}  "
          f"({'NONE — clean' if not rtext else '!!! LEAK'})")
    return raw, rtext, total


def main() -> None:
    print("=" * 72)
    print("STEP 20 SPOT-CHECK — item10, vlm_split, STREAMING")
    print(f"  model                : {config.MODEL_NAME}")
    print(f"  USE_STREAMING        : {config.USE_STREAMING}")
    print(f"  USE_STRUCTURED_OUTPUT: {config.USE_STRUCTURED_OUTPUT}")
    print(f"  DISABLE_THINKING     : {config.DISABLE_THINKING}")
    print(f"  ABSTRACT_MODE        : {config.ABSTRACT_MODE}")
    print(f"  num_ctx / extra_body : {_build_extra_body()}")
    print("=" * 72)

    meta_imgs = [
        preprocess_image((ITEM_DIR / "cover.jpg").read_bytes()),
        preprocess_image((ITEM_DIR / "inner.jpg").read_bytes()),
    ]
    abs_imgs = [preprocess_image((ITEM_DIR / "abstract1.jpg").read_bytes())]

    print("Warming up the model...")
    extraction.warm_up_model()

    client = _build_client()
    t_all = time.perf_counter()

    # ---- Call 1: metadata, structured JSON + streaming -------------------
    print("\nCall 1 (cover + inner -> 7 metadata fields, response_format + stream):")
    raw1, _, call1_s = stream_call(client, "Call 1", _build_messages(meta_imgs, _load_prompt()),
                                   structured=config.USE_STRUCTURED_OUTPUT)
    try:
        metadata = _validate_and_fill(_parse_model_json(raw1))
        json_clean = True
    except Exception as exc:  # noqa: BLE001
        metadata, json_clean = {}, False
        print(f"  !!! Call 1 JSON parse FAILED: {exc}")

    # ---- Call 2: abstract, plain text + streaming ------------------------
    print("\nCall 2 (abstract page -> transcription, plain text + stream):")
    raw2, _, call2_s = stream_call(client, "Call 2",
                                   _build_messages(abs_imgs, _load_abstract_prompt()),
                                   structured=False)
    abstract = _clean_text(raw2)

    # ---- Metadata fields + JSON cleanliness ------------------------------
    print(f"\n---------- 7 METADATA FIELDS (Call 1)   JSON clean: {json_clean} ----------")
    for k in ("title", "author", "supervisor", "year", "college", "department", "language"):
        print(f"  {k:11s}: {metadata.get(k)!r}")

    # ---- Abstract + similarity vs ground truth ---------------------------
    expected = json.loads((ITEM_DIR / "expected.json").read_text(encoding="utf-8"))
    exp_abs = expected.get("abstract") or ""
    act_abs = abstract or ""
    print("\n---------- ABSTRACT (Call 2) ----------")
    print(act_abs)
    print("---------- end abstract ----------")
    off = _ratio(_collapse_ws(exp_abs), _collapse_ws(act_abs))
    ara = _ratio(_arabic_only(exp_abs), _arabic_only(act_abs))
    print(f"\n  chars returned vs expected : {len(act_abs)} vs {len(exp_abs)}")
    print(f"  official difflib ratio     : {off * 100:.1f}%  (non-stream run was 70.0%)")
    print(f"  Arabic-only ratio          : {ara * 100:.1f}%  (non-stream run was 48.6%)")

    print("\n---------- LATENCY ----------")
    print(f"  Call 1 : {call1_s:6.1f}s")
    print(f"  Call 2 : {call2_s:6.1f}s")
    print(f"  total  : {time.perf_counter() - t_all:6.1f}s")

    # ---- Integration: the REAL wired core path (now streaming) ----------
    print("\n---------- INTEGRATION: extraction.extract_fields() (real wired path) ----------")
    t_i = time.perf_counter()
    result = extraction.extract_fields(meta_imgs + abs_imgs)
    print(f"  extract_fields returned in {time.perf_counter() - t_i:.1f}s")
    print(f"  keys           : {sorted(result.keys())}")
    print(f"  title          : {result.get('title')!r}")
    print(f"  abstract chars : {len(result.get('abstract') or '')}")
    print(f"  language/year  : {result.get('language')!r} / {result.get('year')!r}")


if __name__ == "__main__":
    main()
