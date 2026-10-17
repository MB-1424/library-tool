# CLAUDE.md — University Library Cataloging Automation Tool

> **READ THIS ENTIRE FILE BEFORE WRITING ANY CODE.**
> This document is the single source of truth for the project. Every architectural and technical decision here was made deliberately. Follow it precisely. Do not silently deviate, add features, or substitute technologies on your own. However, you are actively encouraged to propose improvements: if you discover a better approach, a more reliable technique, or a genuinely useful feature, raise it with me and explain why — then let me decide. The rule is "propose, don't unilaterally implement," not "stay silent." Good ideas are welcome; surprises are not.

---

## 1. Project Vision & Purpose

### The Problem

Staff at a university library spend their entire summer manually entering bibliographic data for books, master's theses, and PhD dissertations into the university's electronic catalog system, **Midad**. These items arrive stacked in large batches. For every single item, an employee must:

1. Open Midad and log in.
2. Choose the correct record template (Arabic or English).
3. Manually read the physical item and type 7 separate fields.
4. Save the record.
5. Attach a barcode, scan it, and register the barcode number.

This is repetitive, slow, and error-prone, even though all the data already exists physically in front of them. The work can consume an entire summer for theses alone — before regular books are even touched.

### The Goal

Build a local tool that collapses this workflow. An employee photographs **3 images** of an item with their phone (front cover, first inner page, abstract page), uploads them, and the tool:

- Extracts all bibliographic fields automatically using a local vision AI model.
- Presents the extracted data for quick human review and correction.
- Automatically enters the approved data into Midad via browser automation.
- Logs every processed item locally for tracking and analysis.

### The Outcome We Want

Reduce per-item handling from ~5 minutes of manual entry to ~30 seconds of review. The employee's role shifts from **typist** to **verifier**. Accuracy stays high because a human always confirms before submission.

### Guiding Principles

- **Local-first & private.** Nothing leaves the university network. No cloud APIs, ever.
- **Human-in-the-loop.** The AI suggests; the employee decides. Never auto-submit without explicit approval.
- **Simple over clever.** A clear, sequential pipeline — not a complex multi-agent system.
- **Reliable over fast.** Bibliographic records must be correct. Handle every error gracefully.
- **Built to migrate.** The prototype runs on one machine now; it must move to a central server later by changing one configuration value.

---

## 2. Scope

### In Scope

- Image upload and preprocessing.
- Vision-based extraction of 7 fields (see §4).
- A review/edit interface for the employee.
- Automated data entry into Midad via browser automation.
- Local logging of all operations in a database.

### Explicitly Out of Scope (DO NOT BUILD)

- **Classification codes (Dewey Decimal / DDC, Arabic or English).** This is deferred entirely. Do not build, mention, or scaffold anything related to classification. There is no classification field, no classification logic, no classification UI.
- **Barcode generation/scanning.** Physical action handled by staff; not part of this tool for now.
- **Cloud AI APIs** (OpenAI, Anthropic, Google, etc.). Forbidden.
- **Complex agent frameworks** (LangGraph, CrewAI, AutoGen). Forbidden — use a plain sequential pipeline.
- **Multi-user accounts, roles, or server-side auth.** Still forbidden. **AMENDED by V2 Step 23:** the original blanket exclusion of *"user authentication"* was a **scoping** decision ("for now"), not a principle — unlike DDC (deferred entirely) or cloud APIs (forbidden). Because the tool is deployed on a **shared** library desktop, a **local single-account login** was added deliberately and in the open: one account per device, credentials in the same local SQLite database, hashed with `hashlib.scrypt` (no new dependency), session held in memory only. What remains out of scope is unchanged: no multi-user accounts, no roles/permissions, no server-side or cloud auth, no per-record ownership, no password recovery by email (recovery is the local `scripts/reset_password.py`). **🔒 Framing that binds every screen: this is a lock on a door, not a safe.** The SQLite file is unencrypted on disk, so anyone with file access reads every record regardless of the login — the UI must never imply the data is encrypted or "protected".

---

## 3. The Processing Pipeline

The tool processes one item at a time through six sequential stages:

```
STAGE 1 — UPLOAD
  Employee uploads 3 phone photos: cover, first page, abstract page
        |
        v
STAGE 2 — PREPROCESS
  Auto-rotate, enhance contrast/brightness, encode to base64
        |
        v
STAGE 3 — EXTRACT
  Send images to Qwen2.5-VL via Ollama; receive structured JSON
        |
        v
STAGE 4 — REVIEW  (Human-in-the-loop — MANDATORY GATE)
  Show extracted fields in editable inputs; employee verifies/edits
        |
        v
STAGE 5 — SUBMIT
  Playwright fills Midad form with approved data and saves
        |
        v
STAGE 6 — LOG
  Persist timestamp, extracted data, edits, Midad ID, status
```

**CRITICAL RULE:** Stage 4 is a hard gate. Nothing reaches Midad (Stage 5) without the employee explicitly clicking a "Submit" action. There is no path that auto-submits extracted data.

---

## 4. Data Fields to Extract

The vision model must return exactly these fields as a JSON object.

| Field                 | JSON key     | Type            | Source on item          | Notes                                        |
| --------------------- | ------------ | --------------- | ----------------------- | -------------------------------------------- |
| Full title            | `title`      | string          | Cover / title page      | Usually the largest text                     |
| Author / student name | `author`     | string          | Cover, often 2nd line   | —                                            |
| Supervisor name       | `supervisor` | string \| null  | Title page / dedication | May be absent → use `null`                   |
| Year                  | `year`       | integer \| null | Cover / copyright page  | Numeric only                                 |
| College               | `college`    | string          | Cover header            | Usually Arabic                               |
| Department            | `department` | string          | Below college on cover  | Usually Arabic                               |
| Abstract              | `abstract`   | string          | First abstract pages    | Hardest; may contain both Arabic and English |

### Extraction Rules

- The model MUST return valid JSON and nothing else — no preamble, no markdown code fences, no commentary.
- If a field is not visible or not present, set it to `null` (never invent data).
- Arabic text must be preserved exactly as written, right-to-left, with no transliteration.
- For the abstract: theses often contain both an Arabic and an English abstract. Capture both. If both exist, the abstract value should clearly contain both language versions.
- Always validate the returned JSON against the expected keys before using it. If parsing fails, surface a clear error to the UI — do not crash.

### Target JSON Schema

```json
{
  "title": "string",
  "author": "string",
  "supervisor": "string or null",
  "year": "integer or null",
  "college": "string",
  "department": "string",
  "abstract": "string or null",
  "language": "arabic | english | mixed"
}
```

(`language` is a helper field the model infers from the document; it informs which Midad template to use in Stage 5.)

---

## 5. Final Technical Decisions (DO NOT CHANGE)

| Concern              | Decision                                                      | Rationale                                                                              |
| -------------------- | ------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| Programming language | **Python 3.13**                                               | Only ecosystem with all required libraries (Ollama, Playwright, OCR, image processing) |
| Vision model         | **`qwen2.5vl:3b`** via Ollama                                 | Strong Arabic + English; runs locally; 3B fits the M1 Air's limited memory             |
| Model runtime        | **Ollama**, local only                                        | Free, private, no data leaves the machine                                              |
| Model client library | **`openai`** (pointed at Ollama's OpenAI-compatible endpoint) | Same code works locally now and against a central server later                         |
| UI framework         | **Streamlit**                                                 | Fastest path to a working, Arabic-capable interface                                    |
| Browser automation   | **Playwright** (chromium)                                     | Auto-waiting, fast, full Unicode/RTL support, simple setup                             |
| Database             | **SQLite**                                                    | Zero-config local persistence                                                          |
| Image processing     | **Pillow** + **opencv-python-headless**                       | Rotation, contrast, encoding (headless variant for macOS stability)                    |
| Config management    | Central **`config.py`**                                       | One place to change the model URL when migrating to a server                           |

### Hard Prohibitions

- ❌ No external/cloud AI APIs of any kind.
- ❌ No multi-agent orchestration frameworks.
- ❌ No classification logic.
- ❌ No hardcoded secrets, credentials, or URLs scattered through the code — everything configurable lives in `config.py`.
- ❌ Do not upgrade to a larger model or suggest one; the hardware cannot handle it.

---

## 6. Model Connection (Verified Working)

The connection below has already been tested on the developer's machine and works. Use this exact pattern.

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:11434/v1",   # Ollama local endpoint
    api_key="ollama"                          # required by the SDK but unused by Ollama
)
```

**Migration requirement:** The `base_url` MUST live in `config.py`, never inline. When the model later moves to a central university server, the only change needed is:

```python
# config.py — future change, one line:
# OLLAMA_BASE_URL = "http://192.168.1.50:11434/v1"
```

### Sending an Image for Extraction

Images are sent as base64-encoded data URLs in the message content. Example structure (adapt as needed):

```python
response = client.chat.completions.create(
    model=MODEL_NAME,  # from config.py: "qwen2.5vl:3b"
    messages=[{
        "role": "user",
        "content": [
            {"type": "image_url",
             "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
            {"type": "text", "text": EXTRACTION_PROMPT}
        ]
    }]
)
```

---

## 7. Project Structure

Build exactly this structure. Keep modules small and single-purpose.

```
library-tool/
├── venv/                       # ALREADY EXISTS — never modify or recreate
├── config.py                   # All settings: URLs, model name, paths, prompts
├── app.py                      # Streamlit UI (entry point: `streamlit run app.py`)
├── core/
│   ├── __init__.py
│   ├── image_processing.py     # Stage 2: rotate, enhance, base64-encode
│   ├── extraction.py           # Stage 3: call Qwen, parse + validate JSON
│   ├── midad_automation.py     # Stage 5: Playwright fills Midad
│   └── database.py             # Stage 6: SQLite persistence
├── data/
│   └── library.db              # Auto-created SQLite DB (do not commit)
├── prompts/
│   └── extraction_prompt.txt   # The extraction prompt text (editable without code changes)
├── requirements.txt
├── .gitignore                  # ignore venv/, data/*.db, __pycache__, screenshots/
└── CLAUDE.md                   # this file
```

---

## 8. Module Specifications

### `config.py`

- Holds every configurable value in one place:
  - `OLLAMA_BASE_URL`, `OLLAMA_API_KEY`, `MODEL_NAME`
  - `DB_PATH`, `MIDAD_URL`
  - Paths to prompt files, screenshot output dir
- No other module should hardcode these values; they import from here.
- Load the extraction prompt from `prompts/extraction_prompt.txt` so it can be tuned without touching code.

### `core/image_processing.py`

- Input: an uploaded image (Streamlit `UploadedFile` or bytes).
- Output: a cleaned, base64-encoded JPEG string ready for the model.
- Responsibilities:
  - Correct orientation (phone photos are often rotated; respect EXIF and/or auto-deskew).
  - Improve contrast and brightness for better legibility.
  - Resize if excessively large (cap longest edge, e.g. ~1600px, to keep model latency reasonable on the M1).
  - Encode to base64.
- Use Pillow for most operations; use opencv-python-headless where it genuinely helps (e.g. deskew).
- Pure functions, no global state.

### `core/extraction.py`

- Input: one or more base64 images.
- Output: a validated Python dict matching the schema in §4.
- Responsibilities:
  - Build the request using the `openai` client (config-driven).
  - Use the extraction prompt from `config.py` / `prompts/`.
  - Send the cover/first-page image(s) for the main fields; send the abstract image(s) to capture the abstract. Decide whether to do this in one call or two — prefer fewer calls if quality holds, given the small model.
  - Parse the response with `json.loads`. The model sometimes wraps JSON in markdown fences or adds stray text — strip/clean defensively before parsing.
  - Validate that all expected keys exist; fill missing ones with `null`.
  - On parse/validation failure: raise a clear, catchable exception with a helpful message. Never crash the UI.
- Preserve Arabic text exactly; do not normalize or transliterate.

### `core/midad_automation.py`

- Input: the employee-approved data dict + the target template language.
- Output: a result object/dict: `{ success: bool, midad_record_id: str|None, error: str|None, screenshot_path: str|None }`.
- Responsibilities:
  - Use Playwright (start with the **sync** API for simplicity).
  - Open Midad, handle login (credentials from environment/config — NEVER hardcoded).
  - Select the correct template based on `language`.
  - Fill each field using **stable selectors** (element IDs or ARIA labels). Do NOT use brittle position-based XPath.
  - Use Playwright's `fill()` for Arabic/RTL text (not keyboard simulation).
  - Save the record and capture the resulting Midad record ID if shown.
  - Wrap everything in try/except. On any failure: capture a screenshot to the screenshots dir, return a structured error, and never silently skip an item.
- **IMPORTANT — selectors are unknown right now.** The Midad field selectors have not been inspected yet. Implement this module with clearly marked placeholder constants for every selector (e.g. `SELECTOR_TITLE = "TODO_INSPECT_MIDAD"`), grouped at the top of the file, so I can fill them in after inspecting Midad with browser DevTools. Add a short comment explaining how to find each one.
- Add a `health_check()` function that verifies the key selectors still resolve before a batch — guards against Midad UI changes.

### `core/database.py`

- SQLite via Python's built-in `sqlite3`.
- One table, e.g. `records`, with columns:
  - `id` (PK), `created_at` (timestamp),
  - `extracted_json` (text), `final_json` (text — after employee edits),
  - `midad_record_id` (text, nullable), `status` (text: e.g. `extracted`, `submitted`, `failed`),
  - `error` (text, nullable).
- Functions: `init_db()` (idempotent — safe to call on every startup), `save_record(...)`, `update_record_status(...)`, `get_all_records()`.
- Store JSON as serialized text; keep it simple.
- **Added by V2 Step 23 — a second table, `users`**, for the local single-account login (see §2's amended exclusion):
  - `id` (PK), `username` (text, UNIQUE), `password_hash` (text), `display_name` (text), `created_at` (timestamp).
  - Functions: `account_exists()`, `create_account(...)`, `get_account()`, `verify_credentials(...)`, `update_display_name(...)`, `set_password(...)`, `change_password(...)`. Created by the same idempotent `init_db()`.
  - **`records` is NOT modified** — no `user_id` column, no foreign key, no migration. With one account per device every record belongs to it by definition, so a column holding a single constant value forever would be dead weight (and §4/§8's "keep it simple" rule). This also keeps `save_record()`'s signature unchanged, which is what stops the eval harness and every other caller from breaking.
  - **Passwords are hashed with `hashlib.scrypt`** (standard library — no new dependency) via `core/auth.py`, which holds the pure hashing/verification helpers and does no I/O. **Plaintext storage is forbidden.** `get_account()` and every other function here return the account *without* `password_hash`, so no screen can display a password even by accident.

### `scripts/reset_password.py` (added by V2 Step 23)

- The **mandatory** local admin recovery path. Local-only storage + proper hashing means a forgotten password is unrecoverable by design, which would otherwise lock an employee out of their own records permanently.
- Run on the machine itself; prompts for a new password (never echoed), replaces the stored hash. It cannot and does not reveal the old password.

### `app.py` (Streamlit UI)

- Entry point. Run with `streamlit run app.py`.
- Layout & flow:
  1. Title/header in Arabic. Set the page to render right-to-left (RTL) so Arabic displays correctly.
  2. A file uploader accepting up to 3 images (cover, first page, abstract).
  3. Show small previews of the uploaded images.
  4. An "Extract" (استخراج) button that runs Stages 2–3 and shows a spinner/progress while the small model works (it may take several seconds on the M1 — communicate this clearly).
  5. Display the extracted fields as **editable** Streamlit inputs (text inputs / text areas). This is the Stage-4 review gate.
  6. A "Submit to Midad" (إرسال إلى Midad) button that runs Stage 5, then logs via Stage 6, and shows the result (success + record ID, or a clear error).
- Keep all user-facing messages in clear Arabic.
- Handle and display errors gracefully — the employee should never see a raw stack trace.
- `init_db()` should run on startup.

---

## 9. Coding Standards

- **Language:** Code, identifiers, and docstrings in clear English. UI strings shown to employees in Arabic.
- **Functions:** Small and single-responsibility. One job per function.
- **Error handling:** Every external operation (model call, file I/O, browser action, DB write) wrapped in try/except with a meaningful message. Never let an exception break the Streamlit UI.
- **No secrets in code:** Credentials and environment-specific URLs come from `config.py` or environment variables.
- **Type hints:** Use them on function signatures.
- **Comments:** Write all code comments in **English only**. Comment every major part of the code so that reading the comments alone tells you what each section does — what an employee or a non-backend reader needs to follow the logic top to bottom. Explain the _why_ behind non-obvious decisions, and label each meaningful block (e.g. "Stage 2: preprocess the uploaded image", "Validate the model's JSON response", "Fill the Midad title field"). Do not leave any major function or block uncommented.
- **Dependencies:** Keep `requirements.txt` current and pinned to working versions. Currently installed: `streamlit`, `openai`, `playwright`, `pillow`, `opencv-python-headless`.

---

## 10. Build Plan — Build Incrementally

Build in this order. **After each step, stop, show me what you built, and wait for my confirmation before continuing.** Do not build the whole project in one pass.

1. **Skeleton + `config.py`** — Create the folder structure, empty module files with their function signatures (stubs), `requirements.txt`, `.gitignore`, and a complete `config.py`. No logic yet.
2. **`extraction.py` + the prompt** — The most important module. Implement extraction and JSON validation. We will test it against one real image before moving on.
3. **`image_processing.py`** — Preprocessing that feeds clean images into extraction.
4. **`database.py`** — Table creation and persistence functions.
5. **`app.py` (without Midad)** — A working Streamlit UI that does upload → preprocess → extract → review → save to DB. End-to-end except the Midad step.
6. **`midad_automation.py`** — Last. Implemented with placeholder selectors until I inspect the live Midad site and provide the real ones.

At each step: explain what you did, list the files changed, and tell me exactly how to run/test it.

---

## 11. Operational Notes & Constraints

- **Development hardware:** MacBook Air M1 with limited unified memory. The 3B model was chosen specifically because the 7B model was too slow here. Never propose a larger model or GPU-only approach for the prototype.
- **Model latency:** On the M1, extraction may take several seconds per item. This is expected and acceptable — the UI must communicate progress, not appear frozen.
- **Midad reality:** Midad is an ordinary browser-based web app. It most likely has **no file-import feature**, so browser automation is the chosen integration path. (If, during development, we discover it supports CSV/MARC21 import, that would be more robust — flag it to me if you ever see evidence of it.)
- **Future migration (post-launch):** After a meeting with the library dean, the model may move to a **central university server** (all staff PCs are plain office machines with no GPU). The architecture must make this a one-line change in `config.py`. Later still, the UI may be ported to **PySide6** for a standalone desktop app — keep core logic decoupled from the Streamlit layer so that port is feasible.
- **Privacy:** Thesis contents can be sensitive. This is a core reason everything runs locally. Never introduce a dependency that transmits document data off-machine.

---

## 12. When In Doubt

- Ask me before assuming. Do not invent requirements or add features I did not request.
- If a decision in this file seems to conflict with good practice, raise it with me rather than silently overriding it.
- Prefer the simplest solution that satisfies the requirement. This is an internal tool for library staff, not a consumer product.
