"""
core/extraction.py — Stage 3 of the pipeline: vision-based field extraction.

Sends the preprocessed image(s) to the local Qwen2.5-VL model (through Ollama's
OpenAI-compatible endpoint) and returns a validated Python dict matching the
schema in CLAUDE.md §4. The model is small and occasionally wraps its JSON in
markdown fences or adds stray text, so the output is cleaned defensively before
parsing and then validated against the expected keys.

Design choices:
  - The abstract is produced according to config.ABSTRACT_MODE (V2 Step 10):
      * "inline" (default): ONE model call. All available images (cover, inner
        page, abstract) are sent together and the model returns one JSON object,
        abstract included. Fewer calls is better for the small model on the M1.
      * "vlm_split": TWO calls to the SAME model — call 1 (cover + inner) for the 7
        metadata fields, call 2 (abstract page only) for a focused plain-text
        transcription that overrides the abstract. Same weights = no extra memory.
      * "ocr": reserved for a dedicated OCR model (Step 10 Phase 2) — not built yet.
  - Structured JSON output (response_format) is applied to the metadata call when
    config.USE_STRUCTURED_OUTPUT is on; the defensive parser is always the fallback.

All extracted text is preserved EXACTLY as written — never normalized, transliterated,
or translated. The `year` is kept as the literal string printed on the document, with no
Hijri/Gregorian conversion (Step 18).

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


# String fields that must be cleaned (trimmed; empty → None). NOT `language`.
# `year` is cleaned the same way but handled separately (see Step 18 note in
# _validate_and_fill): it is kept as the literal printed string, never converted.
_TEXT_FIELDS = ("title", "author", "supervisor", "college", "department", "abstract")

# How many leading images are the "metadata" images (cover + inner) in vlm_split
# mode (Step 10). The whole codebase already orders images as
# [cover, inner, abstract...] — app.py's upload slots and eval/gather_images both
# produce that order — so the first two images drive the 7 metadata fields and any
# image after them is an abstract page. Named here so that one rule lives in one
# place. (Only consulted for ABSTRACT_MODE="vlm_split"; "inline" sends all images.)
_METADATA_IMAGE_COUNT = 2


def extract_fields(images_b64: list[str]) -> dict:
    """Extract the bibliographic fields from one item's image(s).

    The abstract is handled per config.ABSTRACT_MODE (Step 10); the 7 metadata
    fields and the language derivation are identical across modes.

    Args:
        images_b64: One or more base64-encoded JPEGs (from image_processing), in
            the project-wide order [cover, inner, abstract...].

    Returns:
        A validated dict with every key from config.EXPECTED_FIELDS.

    Raises:
        ExtractionError: If no images are given, the selected ABSTRACT_MODE is not
            implemented, the model is unreachable, or the response cannot be
            parsed/validated.
    """
    # Guard: there must be at least one image to send.
    if not images_b64:
        raise ExtractionError("No images were provided for extraction.")

    # Step 10: pick how the abstract is produced. "inline" is the default proven
    # path; "vlm_split" adds a focused second call; "ocr" is reserved for Phase 2.
    mode = config.ABSTRACT_MODE

    # "ocr" is recognised but intentionally not built this phase — fail clearly
    # rather than silently doing something else.
    if mode == "ocr":
        raise ExtractionError(
            "ABSTRACT_MODE='ocr' is not implemented yet (Step 10 Phase 2). "
            "Use 'inline' (default) or 'vlm_split'."
        )

    # "vlm_split": two focused calls to the same model (metadata, then abstract).
    if mode == "vlm_split":
        return _extract_vlm_split(images_b64)

    # "inline" (default) and any unrecognised value fall back to the original,
    # proven single-call path: all images in one request, abstract included.
    return _extract_metadata_call(images_b64)


def _extract_metadata_call(images_b64: list[str]) -> dict:
    """Run ONE model call over the given image(s) → a validated schema dict.

    This is the original inline extraction path, unchanged: it sends the images
    with the full extraction prompt, optionally constrains the output to a JSON
    object (Step 8), parses defensively, and validates against the schema — which
    also runs the Step 19 language derivation on the extracted title.

    It is reused for both modes:
      - ABSTRACT_MODE="inline": called with ALL images (abstract included), so the
        single returned JSON already carries the abstract — byte-for-byte the old
        behavior.
      - ABSTRACT_MODE="vlm_split": called with cover + inner ONLY (Call 1); the
        abstract it returns is empty/ignored and replaced by Call 2.
    """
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


def _extract_vlm_split(images_b64: list[str]) -> dict:
    """ABSTRACT_MODE="vlm_split": two focused calls to the same qwen2.5vl:3b.

    Call 1 (metadata): the full extraction prompt over ONLY the cover + inner
    images → the 7 bibliographic fields, with the Step 19 language derivation run
    on the extracted title. The abstract this call returns is expected to be empty
    (no abstract image was sent) and is discarded.

    Call 2 (abstract): the firm transcription prompt over ONLY the abstract page
    image(s) → a plain-text verbatim transcription that OVERRIDES the abstract
    field. Splitting the long abstract into its own call keeps each call's token
    budget small (the inline call's bloat caused the JSON breakage and the
    item06/item08 timeouts) and gives the abstract a focused "transcribe, don't
    rewrite" instruction.
    """
    # Cover + inner drive the 7 metadata fields; anything after them is an abstract
    # page (see _METADATA_IMAGE_COUNT for the ordering convention).
    metadata_images = images_b64[:_METADATA_IMAGE_COUNT]
    abstract_images = images_b64[_METADATA_IMAGE_COUNT:]

    # Call 1: the 7 metadata fields (and language) from cover + inner only.
    result = _extract_metadata_call(metadata_images)

    # Call 2: override the abstract with a faithful transcription of its own
    # page(s). If no abstract image was provided (e.g. a plain book with just
    # cover + inner), keep Call 1's value (None) and skip the extra call.
    if abstract_images:
        result["abstract"] = _transcribe_abstract(abstract_images)

    return result


def _transcribe_abstract(abstract_images_b64: list[str]) -> str | None:
    """Transcribe the abstract page(s) as plain text (Step 10, vlm_split Call 2).

    Sends ONLY the abstract image(s) with the firm transcription prompt and returns
    the model's raw text, trimmed (empty → None). Deliberately does NOT set the JSON
    response_format: this call returns free-form transcribed text, not a JSON object.
    Reuses the same client, timeout, keep_alive, and context as the metadata call.
    """
    prompt = _load_abstract_prompt()
    client = _build_client()
    messages = _build_messages(abstract_images_b64, prompt)

    # Plain-text transcription call — same Ollama tuning as the metadata call, but
    # WITHOUT response_format (the output is page text, not JSON).
    try:
        response = client.chat.completions.create(
            model=config.MODEL_NAME,
            messages=messages,
            temperature=config.MODEL_TEMPERATURE,
            extra_body={
                "keep_alive": config.OLLAMA_KEEP_ALIVE,
                "options": {"num_ctx": config.OLLAMA_NUM_CTX},
            },
        )
    except OpenAIError as exc:
        raise ExtractionError(
            "Could not reach the vision model for the abstract transcription. "
            f"Make sure Ollama is running and '{config.MODEL_NAME}' is installed. "
            f"Details: {exc}"
        ) from exc

    # The abstract page should never be empty, but tolerate it: empty → None so the
    # review screen shows "not extracted" rather than a blank that looks intentional.
    raw = response.choices[0].message.content if response.choices else None
    return _clean_text(raw)


def _load_prompt() -> str:
    """Read the extraction prompt, wrapping any file error as ExtractionError."""
    try:
        return config.load_extraction_prompt()
    except OSError as exc:
        raise ExtractionError(
            f"Could not read the extraction prompt at {config.EXTRACTION_PROMPT_PATH}: {exc}"
        ) from exc


def _load_abstract_prompt() -> str:
    """Read the abstract-transcription prompt (Step 10), wrapping file errors."""
    try:
        return config.load_abstract_prompt()
    except OSError as exc:
        raise ExtractionError(
            f"Could not read the abstract prompt at {config.ABSTRACT_PROMPT_PATH}: {exc}"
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
    """Ensure all expected keys exist (missing → None) and clean field values.

    Returns a clean dict containing every key in config.EXPECTED_FIELDS (any extra
    keys the model invented are dropped; any missing key becomes None), PLUS one
    non-bibliographic metadata key:
      - `year_converted` (bool): VESTIGIAL since Step 18 — always False now that the
        year is stored verbatim (no Gregorian→Hijri conversion). Kept only so the
        Step 6 UI hint in app.py keeps working unchanged (it simply never fires);
        its removal is a separate, pending decision.
    """
    # The parsed value must be a JSON object, not a list/number/etc.
    if not isinstance(data, dict):
        raise ExtractionError("The model's JSON was not an object/dictionary.")

    # Start from the expected schema so the output keys are always exactly right.
    result: dict = {key: data.get(key) for key in config.EXPECTED_FIELDS}

    # Clean the free-text fields: trim whitespace; turn empty strings into None.
    for key in _TEXT_FIELDS:
        result[key] = _clean_text(result[key])

    # Year (Step 18): store the year EXACTLY as printed — a literal string with NO
    # Hijri/Gregorian conversion (this supersedes the old _coerce_year). It is cleaned
    # like the other text fields (trim; empty → None) but never reshaped or reformatted.
    result["year"] = _clean_text(result["year"])

    # year_converted is now ALWAYS False: with conversion removed there is nothing to
    # flag. The key is kept ONLY so the Step 6 "converted from Gregorian" hint in app.py
    # keeps working without change (it just never fires). That hint is obsolete now; its
    # removal is a separate decision — do NOT delete it here (see Step 18).
    result["year_converted"] = False

    # Language (Step 19): DERIVE it from the title's script rather than trusting the
    # model's holistic guess. The 3B model mislabels English theses as "mixed"/"arabic"
    # because every cover carries the Arabic university seal (e.g. جامعة الملك خالد);
    # cataloguing practice keys the language off the main title instead. The model's own
    # value is kept only as a fallback for the rare case where the title has no letters
    # to judge (then it is normalised to one of the allowed values, else None).
    derived_language = _derive_language(result["title"])
    if derived_language is not None:
        result["language"] = derived_language
    else:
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


# Unicode blocks that hold Arabic-SCRIPT letters. Combined with str.isalpha()
# below, this counts only real letters — Arabic-Indic DIGITS (U+0660–U+0669,
# U+06F0–U+06F9) and Arabic punctuation are excluded from the language decision.
_ARABIC_LETTER_RANGES = (
    (0x0600, 0x06FF),  # Arabic
    (0x0750, 0x077F),  # Arabic Supplement
    (0x08A0, 0x08FF),  # Arabic Extended-A
    (0xFB50, 0xFDFF),  # Arabic Presentation Forms-A
    (0xFE70, 0xFEFF),  # Arabic Presentation Forms-B
)

# Latin letter blocks: basic ASCII A–Z/a–z plus the Latin-1/Extended ranges that
# cover accented European letters. The same isalpha() gate excludes digits/symbols.
_LATIN_LETTER_RANGES = (
    (0x0041, 0x005A),  # A–Z
    (0x0061, 0x007A),  # a–z
    (0x00C0, 0x024F),  # Latin-1 Supplement + Latin Extended-A/B
)

# A minority script must make up at least this fraction of the title's letters to
# count as "substantial". Below it, a few stray characters (e.g. an English acronym
# inside an Arabic title, or one stray Arabic glyph in an English title) are ignored
# so the title is labelled by its dominant script rather than called "mixed".
_SUBSTANTIAL_SCRIPT_RATIO = 0.15


def _in_ranges(code: int, ranges: tuple[tuple[int, int], ...]) -> bool:
    """True if a codepoint falls inside any (low, high) range in `ranges`."""
    return any(low <= code <= high for low, high in ranges)


def _count_scripts(text: str) -> tuple[int, int]:
    """Count Arabic-script and Latin-script LETTERS in `text` → (arabic, latin).

    Only characters that are alphabetic AND fall in the Arabic/Latin blocks are
    counted; digits (including Arabic-Indic), spaces, and punctuation are ignored,
    so the language decision rests on letters alone.
    """
    arabic = latin = 0
    for ch in text:
        if not ch.isalpha():
            continue
        code = ord(ch)
        if _in_ranges(code, _ARABIC_LETTER_RANGES):
            arabic += 1
        elif _in_ranges(code, _LATIN_LETTER_RANGES):
            latin += 1
    return arabic, latin


def _derive_language(title: str | None) -> str | None:
    """Derive the work's language from its TITLE's script (Step 19).

    Standard cataloguing practice keys a work's language off its main title, and
    that is the most reliable signal here: an Arabic title means an Arabic work, an
    English title an English work. We decide deterministically from the title's
    letters (digits/punctuation ignored):

      - only Arabic (or Latin below the "substantial" threshold) → "arabic"
      - only Latin  (or Arabic below the "substantial" threshold) → "english"
      - both scripts present in substantial amounts               → "mixed"
      - no letters at all (empty / digits-only / None)            → None

    Returning None lets the caller fall back to the model's own language value.
    """
    # No title (or only whitespace) → nothing to judge; let the caller fall back.
    if not title or not title.strip():
        return None

    # Count letters of each script; if there are none (e.g. a digits-only title),
    # there is nothing to decide on.
    arabic, latin = _count_scripts(title)
    total = arabic + latin
    if total == 0:
        return None

    # A script counts as "substantial" only if it clears the ratio threshold; this
    # is what stops a single stray character from flipping the label to "mixed".
    arabic_substantial = (arabic / total) >= _SUBSTANTIAL_SCRIPT_RATIO
    latin_substantial = (latin / total) >= _SUBSTANTIAL_SCRIPT_RATIO

    if arabic_substantial and latin_substantial:
        return "mixed"
    # Otherwise label by the dominant script (ties can only happen when both are
    # substantial, which is handled above).
    return "arabic" if arabic >= latin else "english"
