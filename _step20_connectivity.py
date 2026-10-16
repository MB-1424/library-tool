"""
_step20_connectivity.py — THROWAWAY streaming connectivity probe for V2 Step 20.

Runs ONE fast item (item13: cover + inner, no abstract) against the GPU server /
Qwen3-VL 32B with stream=True and prints the COMPLETE RAW streamed output —
every chunk, including any <think> / thinking text — BEFORE any parsing, so we
can see exactly what the model emits.

It mirrors the real pipeline's `inline` metadata call (same preprocessing, same
extraction prompt, same request params incl. response_format when configured),
but streamed and UN-parsed. Not part of the app/eval.
"""

from __future__ import annotations

import time
from pathlib import Path

from openai import OpenAI, OpenAIError

import config
from core.extraction import _build_client, _build_messages, _load_prompt
from core.image_processing import preprocess_image

ITEM_DIR = Path(__file__).resolve().parent / "eval" / "item13"


def warm_up(max_attempts: int = 8, per_attempt_timeout: int = 115) -> bool:
    """Load the 32B model into VRAM before the real (image) probe.

    A cold 32B load + first inference exceeds the RunPod proxy's 120s window, so
    the image probe 524s before its first token. This fires a CHEAP text-only
    request (max_tokens=1) whose only slow part is the model LOAD itself. Ollama
    keeps loading server-side even after a 524, so we retry with a short
    per-attempt timeout until one returns — at which point the model is resident
    and warm. Never raises; returns True if the model came up.
    """
    # Own client with a SUB-120s timeout so a stalled attempt fails fast and we
    # retry, rather than burning the full proxy window each time.
    client = OpenAI(
        base_url=config.OLLAMA_BASE_URL,
        api_key=config.OLLAMA_API_KEY,
        timeout=per_attempt_timeout,
        max_retries=0,
    )
    t0 = time.perf_counter()
    for attempt in range(1, max_attempts + 1):
        try:
            client.chat.completions.create(
                model=config.MODEL_NAME,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=1,
                temperature=0.0,
                extra_body={"keep_alive": config.OLLAMA_KEEP_ALIVE},
            )
            print(f"  warm-up OK on attempt {attempt} "
                  f"(model resident after ~{time.perf_counter() - t0:.0f}s).\n")
            return True
        except (OpenAIError, Exception) as exc:  # noqa: BLE001 - best-effort warm-up
            short = str(exc).splitlines()[0][:90]
            print(f"  warm-up attempt {attempt}/{max_attempts} not ready yet: {short}")
            time.sleep(12)
    print("  warm-up did not complete — model still not responding.\n")
    return False


def main() -> None:
    # Show exactly what we are connecting to and what we are sending.
    print("=" * 70)
    print("STEP 20 STREAMING CONNECTIVITY PROBE")
    print(f"  base_url             : {config.OLLAMA_BASE_URL}")
    print(f"  model                : {config.MODEL_NAME}")
    print(f"  USE_STRUCTURED_OUTPUT: {config.USE_STRUCTURED_OUTPUT}")
    print(f"  ABSTRACT_MODE        : {config.ABSTRACT_MODE}")
    print(f"  num_ctx sent         : {config.OLLAMA_NUM_CTX}   (server cap = 8192)")
    print(f"  timeout (s)          : {config.MODEL_TIMEOUT_SECONDS}")
    print("=" * 70)

    # Stage 2: preprocess item13's cover + inner (no abstract — fast).
    images_b64 = [
        preprocess_image((ITEM_DIR / "cover.jpg").read_bytes()),
        preprocess_image((ITEM_DIR / "inner.jpg").read_bytes()),
    ]
    print(f"Preprocessed {len(images_b64)} images (cover + inner).")

    # Warm the model first so the image probe's first token arrives inside the
    # proxy's 120s window (a cold 32B load alone exceeds it).
    print("Warming up the model (text-only) before the image probe...")
    warm_up()

    # Build the SAME request the real inline metadata call makes.
    prompt = _load_prompt()
    client = _build_client()
    messages = _build_messages(images_b64, prompt)

    structured_kwargs: dict = {}
    if config.USE_STRUCTURED_OUTPUT:
        structured_kwargs["response_format"] = {"type": "json_object"}

    print("Calling the model with stream=True ...\n")
    stream = client.chat.completions.create(
        model=config.MODEL_NAME,
        messages=messages,
        temperature=config.MODEL_TEMPERATURE,
        stream=True,
        # Ask for usage stats in the final streamed chunk (Ollama may ignore it).
        stream_options={"include_usage": True},
        **structured_kwargs,
        extra_body={
            "keep_alive": config.OLLAMA_KEEP_ALIVE,
            "options": {"num_ctx": config.OLLAMA_NUM_CTX},
        },
    )

    # Accumulators so we can show the full assembled output at the end.
    content_parts: list[str] = []
    reasoning_parts: list[str] = []
    chunk_count = 0
    content_chunks = 0
    reasoning_chunks = 0
    finish_reason = None
    usage = None

    print("===== LIVE STREAM — content channel (printed verbatim as it arrives) =====")
    for chunk in stream:
        chunk_count += 1

        # The final usage-only chunk (when include_usage works) has no choices.
        if not chunk.choices:
            usage = getattr(chunk, "usage", None) or usage
            continue

        choice = chunk.choices[0]
        delta = choice.delta

        # The normal content channel.
        piece = getattr(delta, "content", None)
        if piece:
            content_chunks += 1
            content_parts.append(piece)
            print(piece, end="", flush=True)

        # Any SEPARATE reasoning/thinking channel some servers expose.
        for attr in ("reasoning_content", "reasoning", "thinking"):
            rpiece = getattr(delta, attr, None)
            if rpiece:
                reasoning_chunks += 1
                reasoning_parts.append(rpiece)

        if choice.finish_reason:
            finish_reason = choice.finish_reason

    print("\n===== END LIVE STREAM =====\n")

    # Full reasoning channel, if anything came through it.
    if reasoning_parts:
        full_reasoning = "".join(reasoning_parts)
        print("########## SEPARATE reasoning/thinking channel (assembled) ##########")
        print(full_reasoning)
        print("########## END reasoning channel ##########\n")
    else:
        print("(No separate reasoning/thinking channel was emitted by the API.)\n")

    # Full assembled content as a repr so <think> tags / newlines are visible.
    full_content = "".join(content_parts)
    print("########## FULL ASSEMBLED content channel (repr, unparsed) ##########")
    print(repr(full_content))
    print("########## END content (repr) ##########\n")

    # Diagnostics.
    print(f"chunks total           : {chunk_count}")
    print(f"content chunks         : {content_chunks}")
    print(f"reasoning chunks       : {reasoning_chunks}")
    print(f"content length (chars) : {len(full_content)}")
    print(f"finish_reason          : {finish_reason}")
    print(f"usage                  : {usage}")


if __name__ == "__main__":
    main()
