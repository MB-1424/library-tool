"""
core/extraction.py — Stage 3 of the pipeline: vision-based field extraction.

Sends the preprocessed image(s) to the local Qwen2.5-VL model (through Ollama's
OpenAI-compatible endpoint) and returns a validated Python dict matching the
schema in CLAUDE.md §4. The model is small and occasionally wraps its JSON in
markdown fences or adds stray text, so the output is cleaned defensively before
parsing and then validated against the expected keys.

Design choices:
  - ONE model call per item. All available images (cover, inner page, abstract)
    are sent together in a single request and the model returns one JSON object.
    Fewer calls is better for the small model on the M1, and the abstract is
    captured in the same pass.
  - We rely on the prompt + defensive parsing to get clean JSON, rather than the
    OpenAI `response_format` flag, which is not guaranteed across Ollama versions.

Arabic text is preserved EXACTLY — never normalized or transliterated. Only the
numeric `year` is converted (Arabic-Indic digits → integer), which is safe.

STATUS: Implemented (build Step 2).
"""

from __future__ import annotations

import json
import re

from openai import OpenAI, OpenAIError

import config


class ExtractionError(Exception):
    """Raised when the model response cannot be parsed or validated.

    Carries a clear, human-readable message so the UI can show the operator
    what went wrong without ever exposing a raw stack trace.
    """


# Translation table to convert Arabic-Indic and Persian digits to ASCII digits.
# Used ONLY for the numeric `year` field — text fields are never altered.
_DIGIT_TRANSLATION = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

# String fields that must be cleaned (trimmed; empty → None). NOT `year`/`language`.
_TEXT_FIELDS = ("title", "author", "supervisor", "college", "department", "abstract")

# Years at or above this are treated as Gregorian (CE) and converted to Hijri.
# Modern Hijri (~1300–1500) and Gregorian (~1900–2100) ranges never overlap, so
# this threshold reliably tells the two calendars apart for our purposes.
_GREGORIAN_YEAR_MIN = 1700


def extract_fields(images_b64: list[str]) -> dict:
    """Extract the bibliographic fields from one item's image(s).

    Args:
        images_b64: One or more base64-encoded JPEGs (from image_processing).

    Returns:
        A validated dict with every key from config.EXPECTED_FIELDS.

    Raises:
        ExtractionError: If no images are given, the model is unreachable, or
            the response cannot be parsed/validated.
    """
    # Guard: there must be at least one image to send.
    if not images_b64:
        raise ExtractionError("No images were provided for extraction.")

    # Load the (file-based) extraction prompt and build the request payload.
    prompt = _load_prompt()
    client = _build_client()
    messages = _build_messages(images_b64, prompt)

    # Structured JSON output (Step 8): when enabled, ask Ollama to constrain
    # decoding to a valid JSON OBJECT. This guarantees parseable JSON STRUCTURE
    # (fixing the small model's malformed-JSON failures on long abstracts)
    # WITHOUT constraining field types or content — translation and year handling
    # are unchanged (those are Step 18). The defensive _parse_model_json below is
    # still always run, so it stays the parse path / fallback either way.
    structured_kwargs: dict = {}
    if config.USE_STRUCTURED_OUTPUT:
        structured_kwargs["response_format"] = {"type": "json_object"}

    # Call the local vision model. Any connection/timeout/API problem is wrapped
    # in a clear ExtractionError so the UI never sees a raw OpenAI exception.
    try:
        response = client.chat.completions.create(
            model=config.MODEL_NAME,
            messages=messages,
            temperature=config.MODEL_TEMPERATURE,
            **structured_kwargs,
            # extra_body carries Ollama-specific request fields the OpenAI schema
            # has no slot for:
            #   - keep_alive: how long Ollama keeps the model loaded AFTER this call
            #     (a TOP-LEVEL Ollama field, sibling of "options"), so the next item
            #     skips a multi-minute cold start. NOTE: verified on Ollama 0.30.0
            #     the /v1 endpoint IGNORES this (same as num_ctx below); the working
            #     path is the server-side OLLAMA_KEEP_ALIVE env var (see config.py).
            #     Sent here for forward-compatibility if a future /v1 honors it.
            #   - options.num_ctx: requests a larger context window. IMPORTANT:
            #     Ollama's OpenAI-compatible endpoint currently IGNORES a per-request
            #     num_ctx — the authoritative context size is set on the MODEL
            #     (Modelfile `PARAMETER num_ctx`) or the SERVER (OLLAMA_CONTEXT_LENGTH).
            #     This line is harmless and stays forward-compatible if/when the
            #     endpoint starts honoring it.
            extra_body={
                "keep_alive": config.OLLAMA_KEEP_ALIVE,
                "options": {"num_ctx": config.OLLAMA_NUM_CTX},
            },
        )
    except OpenAIError as exc:
        raise ExtractionError(
            "Could not reach the vision model. Make sure Ollama is running and "
            f"the model '{config.MODEL_NAME}' is installed. Details: {exc}"
        ) from exc

    # Pull the text content out of the response and make sure it is non-empty.
    raw = response.choices[0].message.content if response.choices else None
    if not raw or not raw.strip():
        raise ExtractionError("The model returned an empty response.")

    # Clean + parse the JSON, then validate it against the expected schema.
    data = _parse_model_json(raw)
    return _validate_and_fill(data)


def _load_prompt() -> str:
    """Read the extraction prompt, wrapping any file error as ExtractionError."""
    try:
        return config.load_extraction_prompt()
    except OSError as exc:
        raise ExtractionError(
            f"Could not read the extraction prompt at {config.EXTRACTION_PROMPT_PATH}: {exc}"
        ) from exc


def _build_client() -> OpenAI:
    """Create the OpenAI client pointed at the configured Ollama endpoint."""
    # base_url/api_key/timeout all come from config so migrating to a central
    # server is a one-line change there (see CLAUDE.md §6).
    #
    # max_retries=0 disables the OpenAI SDK's default silent retries (which is 2).
    # A local Ollama call gains nothing from retrying: if a call times out or
    # fails, retrying repeats the exact same work and only multiplies the wait —
    # worst case ~3x the timeout while the operator stares at a frozen spinner.
    # We want a single attempt that fails fast with a clear Arabic error instead.
    return OpenAI(
        base_url=config.OLLAMA_BASE_URL,
        api_key=config.OLLAMA_API_KEY,
        timeout=config.MODEL_TIMEOUT_SECONDS,
        max_retries=0,
    )


def _build_messages(images_b64: list[str], prompt: str) -> list[dict]:
    """Assemble the chat 'messages' payload: the images first, then the prompt.

    Each image is embedded as a base64 data URL (the model never reaches out to
    the network for it). The text instruction comes last.
    """
    content: list[dict] = []

    # Add every image as a data-URL image block.
    for img_b64 in images_b64:
        content.append(
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"},
            }
        )

    # Add the extraction instructions as the final text block.
    content.append({"type": "text", "text": prompt})

    return [{"role": "user", "content": content}]


def _parse_model_json(raw: str) -> dict:
    """Strip any markdown fences / stray text and json.loads the result.

    The small model sometimes wraps its JSON in ```json ... ``` fences or adds a
    sentence before/after it. We strip fences first, then fall back to slicing
    out the outermost {...} object if a direct parse fails.
    """
    text = raw.strip()

    # Remove a leading ```json (or ```) fence and a trailing ``` fence, if present.
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z0-9]*\s*", "", text)
        text = re.sub(r"\s*```$", "", text).strip()

    # First attempt: parse the cleaned text directly.
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Fallback: extract the substring from the first '{' to the last '}'.
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        snippet = text[start : end + 1]
        try:
            return json.loads(snippet)
        except json.JSONDecodeError as exc:
            raise ExtractionError(
                f"The model did not return valid JSON. Raw output:\n{raw[:500]}"
            ) from exc

    # No JSON object could be found at all.
    raise ExtractionError(
        f"The model did not return valid JSON. Raw output:\n{raw[:500]}"
    )


def _validate_and_fill(data: dict) -> dict:
    """Ensure all expected keys exist (missing → None) and coerce field types.

    Returns a clean dict containing every key in config.EXPECTED_FIELDS (any extra
    keys the model invented are dropped; any missing key becomes None), PLUS one
    non-bibliographic metadata key:
      - `year_converted` (bool): a UI-only signal that the year was converted from
        Gregorian to Hijri. It does NOT change any stored bibliographic value.
    """
    # The parsed value must be a JSON object, not a list/number/etc.
    if not isinstance(data, dict):
        raise ExtractionError("The model's JSON was not an object/dictionary.")

    # Start from the expected schema so the output keys are always exactly right.
    result: dict = {key: data.get(key) for key in config.EXPECTED_FIELDS}

    # Clean the free-text fields: trim whitespace; turn empty strings into None.
    for key in _TEXT_FIELDS:
        result[key] = _clean_text(result[key])

    # Year → integer (handles Arabic-Indic digits and strings like "2021م"). Also
    # capture whether it was converted from Gregorian, so the review UI can flag the
    # shown number as an approximation. The stored year value rule is unchanged.
    result["year"], result["year_converted"] = _coerce_year(result["year"])

    # Language → one of the allowed values, else None (UI can default it).
    result["language"] = _normalize_language(result["language"])

    return result


def _clean_text(value: object) -> str | None:
    """Trim a text value; return None for empty/whitespace. Arabic is untouched."""
    if value is None:
        return None
    # Coerce non-strings (rare) to str so downstream code is uniform.
    text = value if isinstance(value, str) else str(value)
    text = text.strip()
    return text or None


def _coerce_year(value: object) -> tuple[int | None, bool]:
    """Convert a year value to a HIJRI integer AND report whether it was converted.

    Returns a (year, converted_from_gregorian) pair:
      - year: the Hijri integer, or None if no number is present.
      - converted_from_gregorian: True ONLY when the printed value looked Gregorian
        (>= _GREGORIAN_YEAR_MIN) and was therefore converted to its (approximate,
        ±1-year) Hijri equivalent. False when the value was already Hijri or absent.

    The flag exists so the review UI can mark the shown year as an approximation
    that was never printed on the document — it does not change the year value.

    Accepts ints directly, and strings that may contain Arabic-Indic digits or
    trailing text (e.g. "٢٠١٥م", "١٤٣٦هـ", "1436/1437"). Extracts the first run
    of digits.
    """
    if value is None:
        return None, False
    if isinstance(value, bool):  # guard: bool is a subclass of int
        return None, False

    # Get a raw integer year, either directly or from digits inside a string.
    if isinstance(value, int):
        year = value
    else:
        # Normalize Arabic/Persian digits to ASCII, then find the first digit run.
        text = str(value).translate(_DIGIT_TRANSLATION)
        match = re.search(r"\d+", text)
        if not match:
            return None, False
        try:
            year = int(match.group())
        except ValueError:
            return None, False

    # Normalize to Hijri: convert a Gregorian-range year, keep an already-Hijri one.
    if year >= _GREGORIAN_YEAR_MIN:
        return _gregorian_to_hijri(year), True
    return year, False


def _gregorian_to_hijri(gregorian_year: int) -> int:
    """Approximate a Gregorian (CE) year as a Hijri (AH) year.

    Uses the standard year-only formula  AH = (CE - 622) * 33 / 32. Because one
    Gregorian year overlaps parts of two Hijri years, this is accurate to within
    ±1 year — acceptable here because a human reviews the value before submission.
    """
    return int((gregorian_year - 622) * 33 / 32)


def _normalize_language(value: object) -> str | None:
    """Map the language hint to one of config.LANGUAGE_VALUES, else None."""
    if value is None:
        return None

    text = str(value).strip().lower()
    if text in config.LANGUAGE_VALUES:
        return text

    # Accept a few common variants the model might emit.
    synonyms = {
        "ar": "arabic",
        "arab": "arabic",
        "العربية": "arabic",
        "en": "english",
        "eng": "english",
        "both": "mixed",
        "bilingual": "mixed",
        "arabic-english": "mixed",
        "arabic and english": "mixed",
    }
    return synonyms.get(text)
