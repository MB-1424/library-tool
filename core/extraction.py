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
      * "ocr" (V2 Step 21): SAME two-call split as "vlm_split", but call 2's ENGINE
        is swapped from the VLM to a dedicated PP-OCRv5 OCR server (POST /ocr per
        abstract page over HTTP). A detection+recognition OCR engine has no language
        model to "understand" with, so it is structurally incapable of translating
        or summarising — exactly the VLM failure it replaces. Call 1 is untouched.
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
import time
from collections.abc import Callable

import requests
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

    # Step 10/21: pick how the abstract is produced. "inline" is the original proven
    # single-call path; "vlm_split" and "ocr" share the SAME two-call split plumbing
    # (Call 1 = metadata, identical; Call 2 = abstract) and differ ONLY in Call 2's
    # engine — the same VLM ("vlm_split") vs. the dedicated PP-OCRv5 OCR server ("ocr").
    mode = config.ABSTRACT_MODE

    # "vlm_split" (Step 10): Call 2 is a focused plain-text transcription by the VLM.
    if mode == "vlm_split":
        return _extract_split(images_b64, _transcribe_abstract)

    # "ocr" (Step 21): Call 2 is the dedicated PP-OCRv5 OCR server over HTTP. A
    # traditional OCR engine cannot translate/summarise, which is the point.
    if mode == "ocr":
        return _extract_split(images_b64, _ocr_transcribe_abstract)

    # "inline" (default) and any unrecognised value fall back to the original,
    # proven single-call path: all images in one request, abstract included.
    return _extract_metadata_call(images_b64)


def warm_up_model(max_attempts: int = 3, per_attempt_timeout: int = 115) -> None:
    """Load the model into VRAM with a cheap, image-free request (V2 Step 20).

    On the GPU server it is the COLD START (loading the ~20GB 32B model), not
    generation, that risks the proxy's 120s read window. Firing one tiny text-only
    request at app startup pays that cold start ONCE, up front, so the operator's
    first real extraction runs warm.

    Because a cold load can itself exceed the 120s proxy window, this retries a few
    times with a sub-120s per-attempt timeout: the model keeps loading server-side
    between attempts, so a later attempt succeeds once it is resident. A genuinely
    unreachable server (e.g. the pod is stopped) fails every attempt and raises.

    Args:
        max_attempts: how many times to try before giving up.
        per_attempt_timeout: per-request timeout (seconds), kept below the proxy's
            120s cap so a stalled cold-load attempt fails fast and we retry.

    Raises:
        ExtractionError: if the model could not be reached after all attempts.
    """
    # Dedicated client with a SHORT timeout so each attempt fails within the proxy
    # window and we can retry, rather than burning a long wait on a single attempt.
    client = OpenAI(
        base_url=config.OLLAMA_BASE_URL,
        api_key=config.OLLAMA_API_KEY,
        timeout=per_attempt_timeout,
        max_retries=0,
    )
    last_error: Exception | None = None
    for attempt in range(1, max_attempts + 1):
        try:
            client.chat.completions.create(
                model=config.MODEL_NAME,
                messages=[{"role": "user", "content": "ping"}],
                max_tokens=1,
                temperature=config.MODEL_TEMPERATURE,
                # keep_alive keeps the freshly loaded model resident; think:false is
                # harmless on a one-token ping and keeps the warm-up consistent.
                extra_body=_build_extra_body(),
            )
            return  # model is resident and responding — warm-up done.
        except Exception as exc:  # noqa: BLE001 - any failure → retry, then raise
            last_error = exc
            # Brief back-off to let a cold load finish loading server-side.
            if attempt < max_attempts:
                time.sleep(5)

    raise ExtractionError(
        "Could not reach the vision model server. The GPU pod may be stopped. "
        f"Details: {last_error}"
    )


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

    # Call the local vision model (streaming when USE_STREAMING — Step 20). Any
    # connection/timeout/API/stream problem is wrapped in a clear ExtractionError so
    # the UI never sees a raw OpenAI exception. _run_completion reassembles the FULL
    # text from the stream BEFORE parsing and discards any reasoning channel.
    try:
        raw = _run_completion(client, messages, structured_kwargs)
    except OpenAIError as exc:
        raise ExtractionError(
            "Could not reach the vision model. Make sure Ollama is running and "
            f"the model '{config.MODEL_NAME}' is installed. Details: {exc}"
        ) from exc

    # An empty/broken stream (or empty response) leaves no usable text.
    if not raw or not raw.strip():
        raise ExtractionError("The model returned an empty response.")

    # Clean + parse the JSON, then validate it against the expected schema.
    data = _parse_model_json(raw)
    return _validate_and_fill(data)


def _extract_split(
    images_b64: list[str],
    transcribe_abstract: Callable[[list[str]], str | None],
) -> dict:
    """Shared two-call split plumbing for "vlm_split" (Step 10) and "ocr" (Step 21).

    The ARCHITECTURE is identical for both modes — only Call 2's engine differs,
    which is passed in as `transcribe_abstract`:
      - "vlm_split" → _transcribe_abstract (same VLM, focused plain-text call).
      - "ocr"       → _ocr_transcribe_abstract (dedicated PP-OCRv5 OCR server).

    Call 1 (metadata): the full extraction prompt over ONLY the cover + inner
    images → the 7 bibliographic fields, with the Step 19 language derivation run
    on the extracted title. This is IDENTICAL across modes (the property Step 21
    depends on — the metadata fields must not change when the abstract engine does).
    The abstract this call returns is expected to be empty (no abstract image was
    sent) and is discarded.

    Call 2 (abstract): `transcribe_abstract` over ONLY the abstract page image(s) →
    a verbatim transcription that OVERRIDES the abstract field. Splitting the long
    abstract into its own call keeps each call's token budget small (the inline
    call's bloat caused the JSON breakage and the item06/item08 timeouts).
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
        result["abstract"] = transcribe_abstract(abstract_images)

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

    # Plain-text transcription call (streaming when USE_STREAMING — Step 20), WITHOUT
    # response_format (the output is page text, not JSON). Streaming is what lets a
    # long 1–2 page abstract finish without tripping the proxy's ~120s read window.
    try:
        raw = _run_completion(client, messages)
    except OpenAIError as exc:
        raise ExtractionError(
            "Could not reach the vision model for the abstract transcription. "
            f"Make sure Ollama is running and '{config.MODEL_NAME}' is installed. "
            f"Details: {exc}"
        ) from exc

    # The abstract page should never be empty, but tolerate it: empty → None so the
    # review screen shows "not extracted" rather than a blank that looks intentional.
    return _clean_text(raw)


def _ocr_transcribe_abstract(abstract_images_b64: list[str]) -> str | None:
    """Transcribe the abstract page(s) with the PP-OCRv5 OCR server (Step 21, "ocr").

    ABSTRACT_MODE="ocr" Call 2. Each abstract image is sent to the OCR server's
    POST /ocr endpoint ONE AT A TIME (the endpoint takes a single image), and the
    per-page texts are joined in UPLOAD ORDER into the single abstract field — so a
    1-page or 2-page abstract both work, and a bilingual thesis whose Arabic and
    English abstracts sit on separate images keeps both in reading order.

    Unlike the VLM, a detection+recognition OCR engine has no language model to
    "understand" with, so it is structurally incapable of translating, summarising,
    or paraphrasing — it can only report the characters it sees.

    Error policy (Step 6 "honest UI"): if ANY page's OCR call fails or is rejected,
    _ocr_one_page raises ExtractionError, which propagates out of here so the abstract
    stays None and a clear Arabic error is shown. We NEVER return a partial join of
    only the pages that happened to succeed — an honest empty field beats the employee
    trusting half a page.
    """
    # Transcribe each page in order. A failed page raises (see _ocr_one_page), so we
    # only ever reach the join with a COMPLETE set of successfully transcribed pages.
    pages = [
        _ocr_one_page(img_b64, page_number)
        for page_number, img_b64 in enumerate(abstract_images_b64, start=1)
    ]

    # Join the pages (blank line between them) and clean: empty → None so an all-blank
    # result reads as "not extracted" rather than an intentional empty abstract.
    return _clean_text("\n\n".join(pages))


def _ocr_one_page(image_b64: str, page_number: int) -> str:
    """POST one abstract image to the OCR server and return its transcribed text.

    Sends the MANDATORY browser-like User-Agent (config.OCR_REQUEST_HEADERS): without
    it Cloudflare silently 403s a script-default User-Agent BEFORE the request reaches
    the pod, which looks exactly like a dead server. Any network, HTTP-status, or
    response-shape problem is raised as a clear Arabic ExtractionError so the caller
    keeps the abstract None rather than writing a partial page (Step 6 honest UI).

    Returns the page's text (possibly ""); the caller joins the pages together.
    """
    url = f"{config.OCR_BASE_URL}/ocr"

    # Send the image as raw base64 (the same string embedded as a data URL for the
    # VLM), which is exactly what the /ocr endpoint expects in "image_base64".
    try:
        response = requests.post(
            url,
            json={"image_base64": image_b64},
            headers=config.OCR_REQUEST_HEADERS,
            timeout=config.OCR_TIMEOUT_SECONDS,
        )
    except requests.RequestException as exc:
        raise ExtractionError(
            "تعذّر الوصول إلى خادم التعرّف الضوئي على الحروف (OCR) لاستخراج الملخّص. "
            "تأكّد من تشغيل الخادم وأعد المحاولة."
        ) from exc

    # Any non-200 (including the Cloudflare 403 above) → fail loudly, never partial.
    if response.status_code != 200:
        raise ExtractionError(
            "فشل خادم التعرّف الضوئي على الحروف (OCR) في معالجة صفحة الملخّص "
            f"(الرمز {response.status_code}). لم يُحفَظ ملخّص جزئي."
        )

    # The server returns JSON {"text": ..., "latency_seconds": ...}.
    try:
        payload = response.json()
    except ValueError as exc:
        raise ExtractionError(
            "استجابة خادم التعرّف الضوئي على الحروف (OCR) غير صالحة أثناء استخراج الملخّص."
        ) from exc

    # Trim the page text; a page with no text becomes "" (the caller handles empty).
    return _clean_text(payload.get("text")) or ""


# Qwen "soft-switch" appended to a prompt when thinking is disabled (Step 20).
# This is the text-level counterpart to the "think": false request flag set in
# _build_extra_body — belt and braces so the model does not spend a long reasoning
# pass on what is a pure structured-extraction task.
_NO_THINK_MARKER = "/no_think"


def _apply_no_think(prompt: str) -> str:
    """Append the /no_think soft-switch to a prompt when thinking is disabled.

    Gated on config.DISABLE_THINKING so the prompt files stay clean and the guard
    stays fully toggleable. (Hardcoding the marker in the .txt files would make it
    always-on and silently break the DISABLE_THINKING switch.)
    """
    if config.DISABLE_THINKING:
        return f"{prompt.rstrip()}\n\n{_NO_THINK_MARKER}"
    return prompt


def _load_prompt() -> str:
    """Read the extraction prompt, wrapping any file error as ExtractionError."""
    try:
        return _apply_no_think(config.load_extraction_prompt())
    except OSError as exc:
        raise ExtractionError(
            f"Could not read the extraction prompt at {config.EXTRACTION_PROMPT_PATH}: {exc}"
        ) from exc


def _load_abstract_prompt() -> str:
    """Read the abstract-transcription prompt (Step 10), wrapping file errors."""
    try:
        return _apply_no_think(config.load_abstract_prompt())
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


def _build_extra_body() -> dict:
    """Assemble Ollama-specific request fields not covered by the OpenAI schema.

    Always carries:
      - keep_alive: how long Ollama keeps the model resident AFTER the call, so the
        next item skips a cold start. (The /v1 endpoint historically IGNORES a
        per-request keep_alive — the authoritative control is the server-side
        OLLAMA_KEEP_ALIVE env var; sent here for forward-compatibility.)
      - options.num_ctx: the requested context window. On the Step 20 GPU server the
        context is fixed in the pod settings and capped at 8192 (config clamps it);
        sending more would spill the model to CPU. (/v1 also historically ignores a
        per-request num_ctx — kept within the cap as a belt-and-braces guard.)

    Step 20 thinking guard: when config.DISABLE_THINKING is set, also send
    "think": false — Ollama's native switch to turn OFF qwen3-vl's reasoning
    channel. This is structured extraction, not reasoning; the verbose thinking only
    adds latency and, in non-streaming mode, risks the proxy's 120s timeout.
    """
    extra_body: dict = {
        "keep_alive": config.OLLAMA_KEEP_ALIVE,
        "options": {"num_ctx": config.OLLAMA_NUM_CTX},
    }
    if config.DISABLE_THINKING:
        extra_body["think"] = False
    return extra_body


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


def _run_completion(
    client: OpenAI, messages: list[dict], structured_kwargs: dict | None = None
) -> str | None:
    """Run ONE chat completion and return its assembled text content.

    Streams when config.USE_STREAMING (V2 Step 20 — REQUIRED on the GPU server: a
    NON-streaming request makes the proxy wait for the ENTIRE generation before any
    byte returns, which a long abstract exceeds → a Cloudflare 524. Streaming sends
    the first token in seconds and keeps the chunked connection alive). When
    USE_STREAMING is False it makes the original single non-streaming call, so that
    path stays byte-for-byte revertible.

    In BOTH paths only the model's CONTENT channel is collected. In streaming mode
    the delta.content chunks are concatenated into ONE complete string BEFORE any
    parsing (we never parse partial chunks), and qwen3-vl's SEPARATE reasoning
    channel (delta.reasoning_content) is explicitly DISCARDED so no thinking text
    can ever leak into the JSON the caller parses.

    Returns the raw text (or None if nothing was produced — e.g. an empty/broken
    stream). Raises OpenAIError on a connection/API/stream failure; callers wrap it
    as a clear ExtractionError.
    """
    structured_kwargs = structured_kwargs or {}

    # Non-streaming path (USE_STREAMING=False): the original single call, unchanged.
    if not config.USE_STREAMING:
        response = client.chat.completions.create(
            model=config.MODEL_NAME,
            messages=messages,
            temperature=config.MODEL_TEMPERATURE,
            **structured_kwargs,
            extra_body=_build_extra_body(),
        )
        return response.choices[0].message.content if response.choices else None

    # Streaming path: the identical request plus stream=True. Bytes flow
    # continuously, so the proxy's ~120s read window is never tripped on a long
    # generation. We reassemble the FULL content here and return it for parsing.
    stream = client.chat.completions.create(
        model=config.MODEL_NAME,
        messages=messages,
        temperature=config.MODEL_TEMPERATURE,
        stream=True,
        **structured_kwargs,
        extra_body=_build_extra_body(),
    )
    parts: list[str] = []
    for chunk in stream:
        # A trailing usage/marker chunk can carry no choices — skip it safely.
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        # Collect ONLY the content channel. Explicitly IGNORE the reasoning channel
        # (delta.reasoning_content) so thinking text can never enter the JSON string.
        piece = getattr(delta, "content", None)
        if piece:
            parts.append(piece)
    return "".join(parts) if parts else None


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
