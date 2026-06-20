"""
eval/eval_common.py — shared helpers for the Step 7 eval tooling.

Both the Part B draft generator (generate_drafts.py) and the Part C scorer
(run_eval.py) need to do the same three things for one item:
  1. find the item's images in a deterministic ORDER (cover, inner, abstracts),
  2. preprocess them with the real core.image_processing pipeline, and
  3. run the real core.extraction pipeline over them.

Keeping that here means the draft we score against and the run we score are
produced by EXACTLY the same code path. This module is pure eval tooling: it
imports from core/ and config, but never touches app.py.
"""

from __future__ import annotations

import re
import sys
import time
from dataclasses import dataclass
from pathlib import Path

# Make the project root importable so `import config` and `core...` resolve no
# matter where this is launched from (this file lives one level down in eval/).
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import config  # noqa: E402  (after sys.path tweak)
from core import extraction  # noqa: E402  (for draft-only salvage internals)
from core.extraction import extract_fields  # noqa: E402
from core.image_processing import preprocess_image  # noqa: E402

EVAL_DIR = Path(__file__).resolve().parent

# Extensions we treat as item images. NOTE: in this set the ".jpg" files are
# actually HEIC (verified in Part A) — Pillow + pillow-heif open them regardless.
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}


@dataclass
class ItemRun:
    """The result of running the pipeline over one item's images.

    Fields:
        item: the folder name, e.g. "item07".
        image_paths: the images that were sent, in the order sent.
        result: the validated extraction dict (config.EXPECTED_FIELDS + flags).
        preprocess_seconds: time spent in Stage 2 (image preprocessing).
        extract_seconds: time spent in Stage 3 (the model call).
    """

    item: str
    image_paths: list[Path]
    result: dict
    preprocess_seconds: float
    extract_seconds: float

    @property
    def total_seconds(self) -> float:
        """Total per-item latency (preprocess + extract)."""
        return self.preprocess_seconds + self.extract_seconds

    @property
    def image_summary(self) -> str:
        """A short human label of which images were sent, e.g. 'cover+inner+2 abstract'."""
        names = [p.stem.lower() for p in self.image_paths]
        n_abstract = sum(1 for n in names if n.startswith("abstract"))
        parts = []
        if any(n == "cover" for n in names):
            parts.append("cover")
        if any(n == "inner" for n in names):
            parts.append("inner")
        if n_abstract:
            parts.append(f"{n_abstract} abstract")
        # Fall back to raw names for anything unexpected.
        leftover = [n for n in names if n not in {"cover", "inner"} and not n.startswith("abstract")]
        parts.extend(leftover)
        return "+".join(parts) if parts else "(none)"


def warm_up_model(timeout_seconds: int = 900) -> float:
    """Best-effort: load the model into memory BEFORE the first real item.

    Why this exists: a cold start (loading the 3.2 GB model with --no-mmap, then
    its first inference) can exceed the per-call MODEL_TIMEOUT_SECONDS (360s) and
    make the very first item fail with a timeout — observed in testing. Priming
    the model with one trivial request here means every real item runs WARM and
    well within the timeout.

    It builds its OWN client with a generous timeout (the cold load itself can be
    slow) so it never trips the production 360s limit, and it NEVER raises — a
    failed warm-up just means the first item pays the cold start as before.

    Returns the seconds spent warming (0.0 if the warm-up request failed).
    """
    from openai import OpenAI  # local import: only the eval tooling needs this

    client = OpenAI(
        base_url=config.OLLAMA_BASE_URL,
        api_key=config.OLLAMA_API_KEY,
        timeout=timeout_seconds,
        max_retries=0,
    )
    t0 = time.perf_counter()
    try:
        client.chat.completions.create(
            model=config.MODEL_NAME,
            messages=[{"role": "user", "content": "ping"}],
            max_tokens=1,
            temperature=0.0,
            # Ask Ollama to keep the freshly loaded model resident for the batch.
            extra_body={"keep_alive": config.OLLAMA_KEEP_ALIVE},
        )
        return time.perf_counter() - t0
    except Exception:
        return 0.0


def iter_item_dirs() -> list[Path]:
    """Return the eval/itemNN/ folders that exist, sorted by name."""
    return sorted(p for p in EVAL_DIR.glob("item*") if p.is_dir())


def gather_images(item_dir: Path) -> list[Path]:
    """Return the item's images in the order they should be sent to the model.

    Order is deterministic: cover first, then inner, then abstract pages sorted
    by name (abstract1, abstract2, abstractEN → Arabic abstracts before English),
    then any other image last. Items with no abstract image (e.g. item13–15) just
    yield [cover, inner], so the caller naturally "sends only cover + inner".
    """
    images = [p for p in item_dir.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES]

    def sort_key(path: Path) -> tuple[int, str]:
        name = path.stem.lower()
        if name == "cover":
            return (0, name)
        if name == "inner":
            return (1, name)
        if name.startswith("abstract"):
            return (2, name)
        return (3, name)

    return sorted(images, key=sort_key)


def run_item(item_dir: Path) -> ItemRun:
    """Preprocess + extract one item, timing each stage.

    Raises whatever core.image_processing / core.extraction raise (the caller is
    responsible for catching per-item so one bad item doesn't abort a batch).
    """
    image_paths = gather_images(item_dir)
    if not image_paths:
        raise FileNotFoundError(f"No images found in {item_dir}")

    # Stage 2: preprocess every image to a base64 JPEG, timed as a group.
    t0 = time.perf_counter()
    images_b64 = [preprocess_image(path.read_bytes()) for path in image_paths]
    t1 = time.perf_counter()

    # Stage 3: one model call over all the item's images.
    result = extract_fields(images_b64)
    t2 = time.perf_counter()

    return ItemRun(
        item=item_dir.name,
        image_paths=image_paths,
        result=result,
        preprocess_seconds=t1 - t0,
        extract_seconds=t2 - t1,
    )


# A spurious orphan `",` (or `-",`, etc.) fragment the 3B model occasionally
# emits between two fields after a long abstract, e.g.:
#     "abstract": "....data protection.",
#     ",
#       "language": "arabic"
# The orphan line breaks json.loads even though finish_reason == "stop". This
# regex removes an orphan `<junk>",` wedged between a value-closing `",` and the
# next `"key"`. It is deliberately narrow and SAFE: valid JSON never contains two
# consecutive string-closes (`",` then `...",`) with nothing structural between.
_ORPHAN_QUOTE_RE = re.compile(r'(",\s*\n)\s*[^"\n{}\[\]:,]*",\s*\n(\s*")')


def _repair_model_json(text: str) -> str:
    """Repair the specific orphan-quote malformation described above.

    DRAFT-ONLY robustness aid: used solely to recover a near-valid model output
    into a correctable draft. The real pipeline (core.extraction) is NOT touched,
    so run_item / run_eval still measure the unrepaired behaviour honestly.
    """
    # Apply repeatedly in case more than one orphan slipped in.
    previous = None
    repaired = text
    while previous != repaired:
        previous = repaired
        repaired = _ORPHAN_QUOTE_RE.sub(r"\1\2", repaired)
    return repaired


def _raw_model_response(images_b64: list[str], structured: bool = False) -> str:
    """Make ONE model call and return its raw text (no parsing).

    Mirrors the request core.extraction.extract_fields builds (same client,
    messages, options) but hands back the raw content so the draft path can try
    the normal parse first and only then fall back to the orphan-quote repair —
    all from a single model call (no double inference).

    When `structured` is True, ask Ollama for JSON-object output
    (`response_format={"type": "json_object"}`). Ollama then uses grammar-
    constrained decoding, which GUARANTEES structurally valid JSON — this is the
    only reliable cure for the 3B model's "premature abstract-close" defect on
    long abstracts. This path is DRAFT-ONLY: it is never used by run_item /
    run_eval, so the real pipeline (and Part C's measurement) is unaffected. It
    is the same technique V2 Step 8 will evaluate for core; here it only
    bootstraps ground-truth drafts that a human reviews anyway.
    """
    client = extraction._build_client()
    messages = extraction._build_messages(images_b64, extraction._load_prompt())
    kwargs: dict = {}
    if structured:
        kwargs["response_format"] = {"type": "json_object"}
    response = client.chat.completions.create(
        model=config.MODEL_NAME,
        messages=messages,
        temperature=config.MODEL_TEMPERATURE,
        extra_body={
            "keep_alive": config.OLLAMA_KEEP_ALIVE,
            "options": {"num_ctx": config.OLLAMA_NUM_CTX},
        },
        **kwargs,
    )
    raw = response.choices[0].message.content if response.choices else None
    if not raw or not raw.strip():
        raise extraction.ExtractionError("The model returned an empty response.")
    return raw


def run_item_draft(item_dir: Path, structured: bool = False) -> tuple[ItemRun, bool]:
    """Run one item for DRAFT generation, tolerant of the orphan-quote bug.

    Does a single model call, tries the normal defensive parse first (so a draft
    that parses cleanly is identical to the real pipeline's output), and only on
    a parse failure applies the narrow orphan-quote repair. Returns the ItemRun
    plus a `salvaged` flag (True when the repair was needed).

    When `structured` is True the model is asked for constrained JSON output,
    which reliably fixes items the defensive parser + repair cannot (see
    _raw_model_response). This is DRAFT-ONLY and never affects the real pipeline.

    Raises if even the repaired text cannot be parsed — the caller reports that
    item as a genuine failure rather than guessing.
    """
    image_paths = gather_images(item_dir)
    if not image_paths:
        raise FileNotFoundError(f"No images found in {item_dir}")

    # Stage 2: preprocess, timed.
    t0 = time.perf_counter()
    images_b64 = [preprocess_image(path.read_bytes()) for path in image_paths]
    t1 = time.perf_counter()

    # Stage 3: one model call; capture the raw text for the parse/repair attempt.
    raw = _raw_model_response(images_b64, structured=structured)
    t2 = time.perf_counter()

    # Try the real defensive parser first; fall back to the repair only if needed.
    salvaged = False
    try:
        parsed = extraction._parse_model_json(raw)
    except extraction.ExtractionError:
        parsed = extraction._parse_model_json(_repair_model_json(raw))
        salvaged = True

    # Normalise with the SAME validation the real pipeline uses.
    result = extraction._validate_and_fill(parsed)

    run = ItemRun(
        item=item_dir.name,
        image_paths=image_paths,
        result=result,
        preprocess_seconds=t1 - t0,
        extract_seconds=t2 - t1,
    )
    return run, salvaged
