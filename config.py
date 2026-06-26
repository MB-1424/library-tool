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
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")

# The OpenAI SDK requires an api_key to be set, but Ollama ignores its value.
OLLAMA_API_KEY = os.getenv("OLLAMA_API_KEY", "ollama")

# The local vision model. This is a DERIVED build of qwen2.5vl:3b with a 16384
# context window baked in (see ./Modelfile) — the SAME 3B weights, just a larger
# context so 3 images (~8k tokens) plus the JSON response fit. Do NOT upgrade to a
# heavier model; the M1 Air's limited memory is why the 3B model was chosen.
# Build it once with:  ollama create qwen2.5vl-3b-ctx16k -f Modelfile
MODEL_NAME = os.getenv("MODEL_NAME", "qwen2.5vl-3b-ctx16k")


# ---------------------------------------------------------------------------
# Model request tuning
# ---------------------------------------------------------------------------
# Cap the longest edge of an image before sending it to the model. Phone photos
# are huge; shrinking them keeps extraction latency reasonable on the M1.
MAX_IMAGE_EDGE_PX = 1600

# Temperature 0.0: we want faithful, deterministic extraction — not creativity.
MODEL_TEMPERATURE = 0.0

# Generous timeout for a single model call. Extraction already takes 2–3 minutes
# on the M1, so this sits comfortably above the communicated expectation. Combined
# with max_retries=0 on the client (see extraction.py), one slow call fails once
# and fast — it never silently retries into a multi-minute hang.
MODEL_TIMEOUT_SECONDS = 360

# Desired Ollama context window (num_ctx). The model default (4096) is too small:
# 3 images alone are ~8k tokens, and the model's JSON response needs room on top,
# so we use 16384. NOTE: Ollama's OpenAI endpoint ignores a per-request num_ctx,
# so this value is applied to the MODEL via ./Modelfile (`PARAMETER num_ctx`); it
# could also be set on the server via OLLAMA_CONTEXT_LENGTH.
OLLAMA_NUM_CTX = int(os.getenv("OLLAMA_NUM_CTX", "16384"))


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
#   - "ocr"       : RESERVED for Step 10 Phase 2 (a dedicated OCR model). Recognised
#                   but NOT implemented yet — selecting it raises a clear error.
# Override per run with the ABSTRACT_MODE env var (e.g. =vlm_split to A/B on the
# eval set). Default "inline" keeps the proven path until vlm_split is measured.
ABSTRACT_MODE = os.getenv("ABSTRACT_MODE", "inline")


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
