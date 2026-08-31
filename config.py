"""
config.py — Central configuration for the University Library Cataloging Tool.

This is the SINGLE SOURCE OF TRUTH for every configurable value in the project:
the vision-model connection, file paths, the database location, Midad settings,
and the location of the extraction prompt. No other module is allowed to
hardcode these values — every module imports them from here.

MIGRATION NOTE (important):
    The prototype runs against a local Ollama instance today. When the vision
    model later moves to a central university server, the ONLY change required
    is the OLLAMA_BASE_URL value below (or the matching environment variable).
    Nothing else in the codebase should need to change.
"""

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Project root
# ---------------------------------------------------------------------------
# All paths are derived from the location of THIS file, so the tool behaves the
# same no matter which working directory it is launched from.
BASE_DIR = Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# Vision model connection (Ollama, via its OpenAI-compatible endpoint)
# ---------------------------------------------------------------------------
# This is the one line to change when migrating to a central server, e.g.:
#   OLLAMA_BASE_URL = "http://192.168.1.50:11434/v1"
# It can also be overridden at runtime with the OLLAMA_BASE_URL env var.
#
# V2 Step 20 (GPU server migration): point inference at the rented RunPod GPU
# server instead of the local M1 Ollama. Old local value kept commented above:
# OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
#
# V2 Step 21: the RunPod pod was redeployed, which mints a BRAND-NEW <pod-id> every
# time (On-Demand releases the physical GPU whenever the pod stops, so a fresh Deploy
# gets a new id — there is no fixed IP). ALWAYS confirm the live value from RunPod's
# Connect tab before a work session. The previous pod is DEAD, kept only as a marker:
# OLLAMA_BASE_URL = "https://brwik3h08vriwf-11434.proxy.runpod.net/v1"
OLLAMA_BASE_URL = "https://nwdil06kvmq4di-11434.proxy.runpod.net/v1"

# The OpenAI SDK requires an api_key to be set, but Ollama ignores its value.
OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY", "ollama")

# The local vision model. This is a DERIVED build of qwen2.5vl:3b with a 16384
# context window baked in (see ./Modelfile) — the SAME 3B weights, just a larger
# context so 3 images (~8k tokens) plus the JSON response fit. Do NOT upgrade to a
# heavier model; the M1 Air's limited memory is why the 3B model was chosen.
# Build it once with:  ollama create qwen2.5vl-3b-ctx16k -f Modelfile
#
# V2 Step 20 (GPU server migration): the GPU server lifts the 3B/8GB ceiling, so
# upgrade to the much stronger Qwen3-VL 32B. Old local 3B build kept commented:
# MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5vl-3b-ctx16k")
MODEL_NAME = "qwen3-vl:32b"


# ---------------------------------------------------------------------------
# Model request tuning
# ---------------------------------------------------------------------------
# Cap the longest edge of an image before sending it to the model. Phone photos
# are huge; shrinking them keeps extraction latency reasonable on the M1.
#
# HARD CONSTRAINT (Step 20): this cap protects the VLM's Call 1 — 3 images inline at
# a higher resolution were MEASURED to overflow the 8192-token context. It must NOT
# be raised globally. The metadata images (cover, inner) always use this value.
MAX_IMAGE_EDGE_PX = 1600

# Longest-edge cap for the ABSTRACT page(s) in ABSTRACT_MODE="ocr" ONLY (V2 Step 21).
# In ocr mode the abstract no longer goes to the VLM — it goes to PP-OCRv5, which has
# NO token budget and is STARVED at 1600px. An item10 resolution sweep measured
# Arabic-letter accuracy climbing ~35% (1600px) → ~92% (3200px); above ~4000px the
# OCR server's hardcoded max_side_limit=4000 re-clamps and accuracy degrades again.
# 3200 is the sweep peak and, being the LONGEST edge, guarantees BOTH dimensions stay
# under 4000 so the server never re-clamps. Applied only by image_processing.
# preprocess_for_extraction, and only in ocr mode; inline/vlm_split keep the abstract
# at MAX_IMAGE_EDGE_PX because there it still reaches the VLM (same 8192 constraint).
OCR_IMAGE_EDGE_PX = 3200

# Temperature 0.0: we want faithful, deterministic extraction — not creativity.
MODEL_TEMPERATURE = 0.0

# Generous timeout for a single model call. Extraction already takes 2–3 minutes
# on the M1, so this sits comfortably above the communicated expectation. Combined
# with max_retries=0 on the client (see extraction.py), one slow call fails once
# and fast — it never silently retries into a multi-minute hang.
MODEL_TIMEOUT_SECONDS = 360

# Ollama context window (num_ctx) sent with each request.
#
# V2 Step 20 (GPU server): the pod serves qwen3-vl:32b with its context CAPPED at
# 8192, configured in the POD settings — NOT here. HARD CONSTRAINT: never send a
# num_ctx LARGER than the server cap. Exceeding 8192 spills the model to CPU and
# becomes very slow. If more context is ever needed, it is raised on the POD
# first, then this default is bumped to match. The value is clamped to 8192 below
# so an env override can never push a request past the server cap by accident.
#
# OLD (local M1, 3B build): 16384, applied to the MODEL via ./Modelfile
# (`PARAMETER num_ctx`) because 3 images (~8k tokens) plus the JSON response
# needed the room. That 16k value was for the M1 and must NOT be sent to the GPU
# server. (The /v1 endpoint historically ignores a per-request num_ctx, but we
# still keep what we send within the cap as a belt-and-braces guarantee.)
# OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "16384"))
OLLAMA_NUM_CTX = min(int(os.getenv("OLLAMA_NUM_CTX", "8192")), 8192)


def _parse_keep_alive(value: str) -> "str | int":
    """Normalize an OLLAMA_KEEP_ALIVE value for Ollama.

    Ollama accepts either a duration STRING ("30m", "1h") or an INTEGER number of
    seconds (where -1 means "keep the model loaded until the server stops"). A bare
    numeric string like "-1" must be sent as a real int, otherwise Ollama tries to
    parse it as a duration and fails. So: numeric strings → int; everything else is
    passed through unchanged as a duration string.
    """
    try:
        return int(value)
    except ValueError:
        return value


# How long Ollama keeps the model resident in memory after a request finishes.
# By default Ollama unloads an idle model after ~5 minutes — but the real workflow
# (extract → review for several minutes → handle the physical book → next item)
# would then hit a multi-minute COLD START on almost every item, roughly doubling
# perceived latency. Keeping the model warm across a work session removes that.
#
# Accepted values: a duration string ("30m", "1h"), an integer of SECONDS, or -1
# to never unload. Default "30m": long enough to bridge per-item review, short
# enough that the M1's limited memory is released once the session is clearly over
# (do NOT pin it to -1 by default — that strains memory on the M1).
#
# HOW THIS IS APPLIED (verified on Ollama 0.30.0): the OpenAI-compatible /v1
# endpoint this tool uses IGNORES a per-request keep_alive — exactly like it
# ignores a per-request num_ctx (see the note above). The native /api endpoint
# honors it, but CLAUDE.md mandates the OpenAI SDK against /v1. So the
# AUTHORITATIVE way to keep the model warm is to set this same env var on the
# Ollama SERVER, e.g.:
#   OLLAMA_KEEP_ALIVE=30m ollama serve
# On a macOS menubar install (no terminal `ollama serve`), set it globally and
# restart the Ollama app:
#   launchctl setenv OLLAMA_KEEP_ALIVE 30m
# The value is ALSO sent per-request (see core/extraction.py) for forward
# compatibility: harmless today, and it will simply start working if a future
# Ollama version honors keep_alive on the /v1 endpoint.
#
# PRODUCTION (future central server): keep_alive will be set via the server's own
# OLLAMA_KEEP_ALIVE environment variable — e.g. `-1` (never unload) in the systemd
# unit that runs Ollama — so the model stays resident for all staff. That makes the
# /v1 per-request limitation above irrelevant in production: the server-side env var
# is the real control, and this tool needs no change to benefit from it.
OLLAMA_KEEP_ALIVE = _parse_keep_alive(os.getenv("OLLAMA_KEEP_ALIVE", "30m"))


# ---------------------------------------------------------------------------
# Structured JSON output (V2 Step 8)
# ---------------------------------------------------------------------------
# When True, the extraction request asks Ollama to constrain decoding to a valid
# JSON OBJECT (OpenAI `response_format={"type": "json_object"}`). This guarantees
# structurally valid JSON and is meant to fix the small 3B model's malformed-JSON
# failures on long abstracts (the Step 7 eval baseline: ~7/15 items failed to
# parse with default decoding — see eval/).
#
# SCOPE — JSON STRUCTURE ONLY: json_object constrains the OUTPUT to be a valid
# JSON object, but does NOT constrain field types or content. So translation
# behavior and year handling are deliberately UNCHANGED (those are Step 18). We
# intentionally do NOT use a typed json_schema here, because forcing e.g.
# year:integer would alter year emission — out of scope for this step.
#
# The defensive parser (extraction._parse_model_json) remains the parse path and
# fallback whether this is on or off, so setting this back to False restores the
# exact previous behavior. Default ON: the Step 8 A/B eval (eval/run_eval.py)
# confirmed it is equal-or-better — invalid-JSON failures dropped to zero (JSON
# validity 7/11 -> 14/14 on completed items), per-field accuracy was equal-or-
# better on every field, and mean latency dropped ~4x (~262s -> ~56s) because
# constrained decoding stops the model rambling on long abstracts. Override per
# run with the USE_STRUCTURED_OUTPUT env var (e.g. =false to A/B again).
USE_STRUCTURED_OUTPUT = os.getenv("USE_STRUCTURED_OUTPUT", "true").lower() == "true"


# ---------------------------------------------------------------------------
# Abstract extraction mode (V2 Step 10)
# ---------------------------------------------------------------------------
# The abstract is the worst field. In the single inline VLM call the model
# UNDERSTANDS and REWRITES the page (translating to English, summarising) instead
# of TRANSCRIBING it; its length also bloats the token budget (the reason the 16k
# Modelfile exists) and is where the small 3B model breaks JSON or times out. This
# toggle selects HOW the abstract is produced:
#   - "inline"    : current behavior — ONE call over all images returns the 7
#                   fields AND the abstract together. Default; fully proven.
#   - "vlm_split" : TWO calls to the SAME qwen2.5vl:3b. Call 1 (cover + inner)
#                   returns the 7 metadata fields; Call 2 (abstract page only) is a
#                   focused PLAIN-TEXT transcription that OVERRIDES the abstract.
#                   Same model = no extra memory; a focused prompt + smaller per-call
#                   token budget targets the transcription, JSON, and timeout issues.
#   - "ocr"       : V2 Step 21 — Call 1 (metadata) stays on the VLM, but Call 2
#                   (abstract) is transcribed by the dedicated PP-OCRv5 OCR server
#                   over HTTP (POST /ocr per abstract page, joined in upload order).
#                   A traditional OCR engine CANNOT translate or summarise, which is
#                   exactly the VLM failure it replaces. See OCR_BASE_URL above.
# Override per run with the ABSTRACT_MODE env var.
#
# V2 Step 20 — TEMPORARY default "vlm_split": abstract via VLM is unreliable
# (~16–70% similarity, run-to-run — the 32B sometimes transcribes the abstract
# faithfully and sometimes collapses into a repetition loop that fills the 8192
# context). The REAL abstract fix is Step 21 (a dedicated PP-OCRv5 OCR model).
# Call 1 metadata is SOLID; Call 2 abstract is a KNOWN WEAK POINT until Step 21.
#
# Why vlm_split is nonetheless the default now (not "inline"): on the GPU server's
# 8192-token context a single inline call over 3 images OVERFLOWS the window (~8178
# prompt tokens on item10 → the JSON is truncated to nothing, finish_reason
# "length"). Splitting keeps each prompt well under 8192 with output headroom:
# Call 1 (cover + inner) ≈ 5–6k tokens for the metadata; Call 2 (abstract page
# alone) transcribes into the remaining budget. "inline" stays available via the
# env var. (See [[step20-gpu-server-findings]].)
#
# V2 Step 21 adoption (shipped): the dedicated PP-OCRv5 OCR engine now answers Call 2,
# validated on the full 15-item eval (clean single-language items: mean CER 94.2%,
# 6/7 ≥ 90%). This SUPERSEDES the "vlm_split default" rationale above — the default is
# now "ocr". Old default kept commented, per the migration pattern:
# ABSTRACT_MODE = os.getenv("ABSTRACT_MODE", "vlm_split")
ABSTRACT_MODE = os.getenv("ABSTRACT_MODE", "ocr")


# ---------------------------------------------------------------------------
# Thinking / reasoning mode (V2 Step 20)
# ---------------------------------------------------------------------------
# qwen3-vl:32b is a "thinking" model: by default it emits a long chain-of-thought
# on a SEPARATE reasoning channel BEFORE the answer. For structured field
# extraction we want the JSON, not the deliberation — and the verbose thinking is
# actively harmful here: in NON-streaming mode (the path the app uses) the server
# must finish ALL of that thinking before returning a single byte, which on a cold
# or heavy item can blow the GPU proxy's 120s read window (a Cloudflare 524). The
# connectivity probe confirmed the content channel is already clean JSON (thinking
# never leaks into it), so turning thinking OFF only removes wasted latency.
#
# When True, core/extraction.py applies TWO belt-and-braces guards on EVERY model
# call:
#   1. sends "think": false in the request (Ollama's native thinking switch), and
#   2. appends "/no_think" to the prompt text (Qwen's soft-switch counterpart).
# Both guards are gated on this flag, so setting it False restores the model's
# default thinking behavior (e.g. to A/B compare). Override per run with the
# DISABLE_THINKING env var.
DISABLE_THINKING = os.getenv("DISABLE_THINKING", "true").lower() == "true"


# ---------------------------------------------------------------------------
# Streaming responses (V2 Step 20)
# ---------------------------------------------------------------------------
# REQUIRED on the GPU server, not a nicety. The RunPod proxy enforces a ~120s read
# timeout, and a NON-streaming request makes the proxy wait for the ENTIRE response
# before a single byte returns — a long abstract transcription (the library's
# abstracts run 1–2 pages, Arabic + English) can exceed that and fail with a
# Cloudflare 524 (observed on item10's abstract call). With streaming the first
# token arrives in seconds (~2.6s measured) and the chunked connection stays alive
# for the whole generation.
#
# core/extraction.py assembles the streamed delta.content chunks into ONE complete
# string and then runs the SAME defensive parser on it (no partial-chunk parsing),
# so the schema, parser, and validation are unchanged. The model's separate
# reasoning channel (delta.reasoning_content) is explicitly discarded while
# assembling, so no thinking text can leak into the JSON. Set False to restore the
# original single non-streaming call (fully revertible). Override with USE_STREAMING.
USE_STREAMING = os.getenv("USE_STREAMING", "true").lower() == "true"


# ---------------------------------------------------------------------------
# OCR server for the abstract (V2 Step 21, ABSTRACT_MODE="ocr")
# ---------------------------------------------------------------------------
# When ABSTRACT_MODE="ocr", Call 2 (the abstract transcription) is answered by a
# dedicated PP-OCRv5 OCR engine — NOT the VLM. It runs as a small FastAPI server on
# the SAME GPU pod as Ollama, exposed through the RunPod proxy on port 8000:
#   GET  /health -> {"status": "ok"}
#   POST /ocr    -> body {"image_base64": "<base64 jpeg>"}
#                -> response {"text": "<full text>", "latency_seconds": <float>}
#
# WHY a traditional OCR engine and not a bigger VLM (see Step 20/21): the abstract is
# a VERBATIM-TRANSCRIPTION task, not a layout task. A detection+recognition OCR engine
# has no language model to "understand" with, so it is STRUCTURALLY incapable of
# translating or summarising the page — which is exactly the failure a VLM keeps
# making. Call 1 (metadata) stays on qwen3-vl:32b because it IS a layout task.
#
# Like OLLAMA_BASE_URL, this URL is pod-specific and CHANGES ON EVERY REDEPLOY (a new
# <pod-id> each time). ALWAYS confirm the live value from RunPod's Connect tab; it
# lives here (the single source of truth) and nowhere else.
OCR_BASE_URL = "https://nwdil06kvmq4di-8000.proxy.runpod.net"

# MANDATORY browser-like User-Agent for the /ocr POST (V2 Step 21). The request path
# is Client -> Cloudflare -> RunPod LB -> Pod, and Cloudflare's bot/WAF layer BLOCKS a
# POST whose User-Agent looks like a script default (e.g. "python-requests",
# "Python-urllib/3.13") with a SILENT 403 BEFORE the request ever reaches the pod — it
# never appears in the server log and looks exactly like a dead server while the server
# is perfectly healthy. GET /health is unaffected; only a POST with a body triggers it.
# So every /ocr request MUST send a real browser User-Agent. (Harmless on GET too.)
OCR_REQUEST_HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
}

# Per-request timeout (seconds) for one /ocr POST. Real round-trip is ~15-20s/page
# (network + base64 payload from Saudi Arabia to the EU-SE pod; only ~3s of that is
# the server-side OCR). The RunPod proxy cuts long-idle requests at ~100s, so this
# sits comfortably under that: a stalled call fails FAST with a clear Arabic error
# instead of hanging. Override per run with the OCR_TIMEOUT_SECONDS env var.
OCR_TIMEOUT_SECONDS = int(os.getenv("OCR_TIMEOUT_SECONDS", "90"))


# ---------------------------------------------------------------------------
# Database (SQLite, local file)
# ---------------------------------------------------------------------------
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "library.db"  # Auto-created by database.init_db().


# ---------------------------------------------------------------------------
# Prompts (kept in plain-text files so they can be tuned without code changes)
# ---------------------------------------------------------------------------
PROMPTS_DIR = BASE_DIR / "prompts"
EXTRACTION_PROMPT_PATH = PROMPTS_DIR / "extraction_prompt.txt"

# Abstract-only transcription prompt (V2 Step 10, "vlm_split" mode). Used by the
# SECOND model call, which transcribes the abstract page(s) verbatim as plain text.
ABSTRACT_PROMPT_PATH = PROMPTS_DIR / "abstract_prompt.txt"


# ---------------------------------------------------------------------------
# Screenshots (failure captures from the Midad browser automation)
# ---------------------------------------------------------------------------
SCREENSHOTS_DIR = BASE_DIR / "screenshots"


# ---------------------------------------------------------------------------
# Midad (the browser-automation target)
# ---------------------------------------------------------------------------
# Placeholder URL until the real Midad address is confirmed; override via env.
MIDAD_URL = os.getenv("MIDAD_URL", "http://localhost/midad")

# Credentials are NEVER hardcoded — they are read from the environment only.
# Set them before running, e.g.:  export MIDAD_USERNAME=... MIDAD_PASSWORD=...
MIDAD_USERNAME = os.getenv("MIDAD_USERNAME")
MIDAD_PASSWORD = os.getenv("MIDAD_PASSWORD")

# Run the browser visibly (headless=False) during development so the operator
# can watch the automation; flip to headless on the server later.
MIDAD_HEADLESS = os.getenv("MIDAD_HEADLESS", "false").lower() == "true"


# ---------------------------------------------------------------------------
# Extraction schema (single source for validation across the codebase)
# ---------------------------------------------------------------------------
# The exact JSON keys the vision model must return (see CLAUDE.md §4). The
# extraction module validates the model's output against this list and fills any
# missing key with None rather than inventing data.
EXPECTED_FIELDS = (
    "title",
    "author",
    "supervisor",
    "year",
    "college",
    "department",
    "abstract",
    "language",
)

# Allowed values for the helper "language" field (decides the Midad template).
LANGUAGE_VALUES = ("arabic", "english", "mixed")


# ---------------------------------------------------------------------------
# Prompt loader
# ---------------------------------------------------------------------------
def load_extraction_prompt() -> str:
    """Read the extraction prompt from disk.

    Kept as a function (rather than a constant read at import time) so the
    prompt text can be edited and reloaded without restarting on every change,
    and so a missing file fails loudly only when extraction is actually used.

    Returns:
        The full extraction prompt text.
    """
    return EXTRACTION_PROMPT_PATH.read_text(encoding="utf-8")


def load_abstract_prompt() -> str:
    """Read the abstract-transcription prompt (Step 10, "vlm_split" mode).

    Kept separate from the main extraction prompt so the abstract's firm
    "transcribe, never rewrite" instructions can be tuned without touching the
    extraction logic or the metadata prompt.

    Returns:
        The full abstract-transcription prompt text.
    """
    return ABSTRACT_PROMPT_PATH.read_text(encoding="utf-8")
