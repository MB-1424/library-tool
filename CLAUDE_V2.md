# CLAUDE_V2.md — University Library Cataloging Tool · Version 2 (Improvements)

> **READ THIS ENTIRE FILE BEFORE WRITING ANY CODE.**
> This is the continuation of `CLAUDE.md`. Version 1 (the six build steps) is **complete and working**. This document defines Version 2: a series of **isolated improvement steps**, each addressing exactly ONE issue raised in an external code review.
>
> **The single most important rule of V2:** Work on **one step at a time**. Implement it, test it, show me the result, and **WAIT for my explicit confirmation** before touching the next step. Never batch multiple steps together. If a step turns out to cause problems, we must be able to revert just that step without affecting anything else.
>
> All the rules, prohibitions, tech stack, and conventions in the original `CLAUDE.md` still fully apply. This file only adds the V2 work. When in doubt about anything not covered here, defer to `CLAUDE.md`.

---

## Context: Where V1 Ended

V1 is a working local prototype: a Streamlit tool where a library employee uploads 3 photos of a book/thesis, a local `qwen2.5vl` model (served by Ollama, 16k-context Modelfile build) extracts 7 bibliographic fields, the employee reviews/edits them, and the record is saved to SQLite. Midad submission is scaffolded with placeholder selectors and intentionally disabled; copy-to-clipboard buttons are the working manual path into Midad. All six original steps are done and verified.

V2 does **not** rebuild anything. It hardens and improves what exists, based on an external senior review.

---

## How V2 Steps Are Ordered

Steps are ordered by **priority = (real-world risk) × (likelihood of causing a problem if left alone) ÷ (effort)**. Earliest steps are the cheapest fixes that prevent the worst real-world failures. Later steps are larger or more speculative changes that need careful validation. Each step is self-contained.

For every step below you will find: the **goal**, the **why it matters**, a **risk note** (what could go wrong in real use if we skip it, across plausible scenarios), the **exact change**, and **how to test before moving on**.

---

## Priority Tiers (Summary)

**Tier 1 — Do first. Cheap fixes that prevent real operator pain or data risk:**
- Step 1: Fix the retry/timeout hang
- Step 2: Remove the real test image from version control
- Step 3: Keep the model loaded between items (keep_alive)

**Tier 2 — High value, low risk, makes everything else measurable:**
- Step 4: Self-host the fonts (true offline compliance)
- Step 5: Fix the `health_check()` step order
- Step 6: Honest UI — vaguer status messages + "converted from Gregorian" hint + remove the fake user chip

**Tier 3 — Reliability improvements that need validation before trusting:**
- Step 7: Build a small evaluation set (the measurement foundation)
- Step 8: Turn on structured JSON output (validate against the eval set)
- Step 9: Add unit tests for the pure functions

**Tier 4 — Larger experiments, only attempt with the eval set in place:**
- Step 10: Test the two-call split (metadata vs abstract)
- Step 11: Add a records/history page (completes the "tracking" goal + duplicate detection)

**Deferred — Do NOT build until Midad access exists:**
- Step 12: Midad session reuse + dropdown handling (selector work)

**Out of scope for V2 (flagged, not planned):**
- The full batch/queue redesign (multiple items in flight). This is a large architectural change; we note it but do not build it in V2.

---

## TIER 1

### Step 1 — Fix the silent retry + timeout hang
**Goal:** Prevent the worst-case operator experience: a 9-minute hang caused by silent retries.

**Why it matters:** The `openai` SDK defaults to `max_retries=2`. The current code sets `timeout=180` but not `max_retries`. If extraction exceeds 180s (it already takes 2–3 minutes), the SDK times out and silently retries the entire call up to two more times — worst case ~9 minutes while the operator stares at the spinner.

**Risk note (if skipped):** On a slow day, a cold start, or a larger image set, an operator waits many minutes with no feedback, assumes the tool is broken, force-quits mid-call, and may re-trigger the duplicate-run bug (Step relates to V1 behavior). This is the single most likely source of "the tool is broken" complaints in real use.

**Exact change (in `core/extraction.py`):**
- Set `max_retries=0` on the `OpenAI` client (a local Ollama call gains nothing from retrying — if it failed once it will fail again the same way).
- Raise `timeout` from 180 to a value comfortably above the communicated expectation — use `300`–`360` seconds. Put the number in `config.py` (e.g. `MODEL_TIMEOUT_SECONDS`) if not already there, and reference it.

**How to test before moving on:**
- Run one real 3-image extraction and confirm it completes normally.
- Confirm (by reading the client construction) that `max_retries=0` is set and the timeout reads from config.
- Optionally: temporarily point at a wrong port to confirm it fails **once**, quickly, with a clean Arabic error — not after three long waits.

---

### Step 2 — Remove the real test image from version control
**Goal:** Stop tracking a real thesis cover (real student/supervisor names) in git.

**Why it matters:** `data/test_cover.png` is a real document. CLAUDE.md explicitly treats thesis content as sensitive. Committing it contradicts the whole local-first/privacy posture.

**Risk note (if skipped):** If this repo is ever pushed to GitHub, shared with university IT, or backed up to a cloud, a real person's private data leaks. This is a privacy violation that is trivial to prevent now and painful to undo later (git history retains deleted files).

**Exact change:**
- Add `data/` to `.gitignore` (keep the folder via a tracked `data/.gitkeep` if needed).
- Remove `data/test_cover.png` from tracking (`git rm --cached`), and if it was ever committed, note to me that history may need scrubbing.
- Keep test fixtures out of the repo, or use synthetic/clearly-cleared images for testing.

**How to test before moving on:**
- Confirm `git status` no longer tracks `data/test_cover.png` and that `data/*.db` and images are ignored.
- Confirm the app still runs (the test image path is only used by ad-hoc scripts, not the app).

---

### Step 3 — Keep the model loaded between items (`keep_alive`)
**Goal:** Eliminate repeated multi-minute cold starts during a real work session.

**Why it matters:** Ollama unloads an idle model after ~5 minutes by default. In the real summer workflow (extract → review for minutes → handle the physical book → next item), staff would hit a cold start on almost every item.

**Risk note (if skipped):** Every item pays a cold-start penalty on top of inference time, roughly doubling perceived latency. Operators will feel the tool is far slower than it actually is. Conversely, setting it wrong (keeping a huge model resident forever) could strain memory on the M1 — so this must be a tunable value, not hardcoded aggressively.

**Exact change:**
- Add `OLLAMA_KEEP_ALIVE` to `config.py` (e.g. default `"30m"` for a work session; allow `-1` for "never unload").
- Pass it via the request (`extra_body` options `keep_alive`) and/or document setting it as an environment variable for the Ollama server. Add a one-line note in the docs/README.

**How to test before moving on:**
- Run an extraction, wait ~6 minutes idle, run a second extraction. Confirm the second run does NOT pay a cold-start penalty (compare timings).
- Confirm memory stays acceptable on the M1 (`ollama ps` shows the model resident, size reasonable).

---

## TIER 2

### Step 4 — Self-host the fonts (true offline compliance)
**Goal:** Remove the external Google Fonts dependency so the UI renders correctly fully offline.

**Why it matters:** `app.py` imports fonts from `https://fonts.googleapis.com`. On an intranet-only university machine (the target deployment), the UI would stall trying to reach the CDN or fall back to default fonts. No document data leaks, but it violates the offline-first goal and degrades the UI.

**Risk note (if skipped):** Works perfectly on your internet-connected dev machine, then looks broken or loads slowly the first time it runs on a locked-down university PC — exactly when first impressions matter most (a demo to the dean or IT).

**Exact change:**
- Download the IBM Plex Sans Arabic + IBM Plex Mono `woff2` files into a local `static/fonts/` folder.
- Replace the `@import` URL with local `@font-face` declarations pointing at the local files.
- Keep the same font names so no other CSS changes.

**How to test before moving on:**
- Disconnect from the internet (or block the domain), restart the app, and confirm the Arabic fonts still render correctly.
- Confirm no network request to googleapis.com is made (check the network tab / DevTools).

---

### Step 5 — Fix the `health_check()` step order
**Goal:** Make `health_check()` actually able to find the fields it checks.

**Why it matters:** In `midad_automation.py`, `health_check()` logs in and immediately checks `SELECTOR_TITLE` / `SELECTOR_AUTHOR`, but those fields only exist after selecting a template and opening the record-creation form. As written it will always report "unhealthy."

**Risk note (if skipped):** Once Midad selectors are filled in (a future step), `health_check()` will give a constant false "broken" alarm even when everything works. Operators learn to ignore the warning, so a real outage later goes unnoticed. This is a "boy who cried wolf" bug — harmless today (all placeholders), corrosive later.

**Exact change (in `core/midad_automation.py`):**
- Make `health_check()` perform the same navigation as `submit_to_midad` up to the point where the form is open (login → select template → open new-record form) **before** checking the selectors.
- Keep it read-only: it must not save anything.

**Note:** Selectors are still placeholders, so this step fixes the **logic/order only**. It cannot be fully live-tested until Midad access exists — verify the control flow and that it still refuses to run against placeholder selectors.

**How to test before moving on:**
- Read through `health_check()` and confirm the navigation steps now precede the selector checks and mirror `submit_to_midad`.
- Confirm the placeholder guard still prevents any real browser action.

---

### Step 6 — Honest UI: status messages, year hint, remove fake chip
**Goal:** Make the interface tell the truth, so the human-review gate stays trustworthy and debugging isn't misled.

**Why it matters:** Three small honesty issues:
1. The rotating status messages ("reading the cover…", "extracting supervisor…") describe steps that don't actually happen — it's one opaque model call. Harmless theater, but misleading during debugging.
2. The silent Gregorian→Hijri conversion shows the reviewer a year number that was never printed on the document, with no indication it's a ±1-year approximation.
3. The user chip "أمل · قسم الفهرسة" is hardcoded fiction from the wireframe.

**Risk note (if skipped):** (1) A future bug gets misdiagnosed because the fake step labels suggest a structure that isn't there. (2) A reviewer trusts an approximate converted year as if it were printed, quietly defeating the review gate for that field. (3) Real staff see a fake colleague's name and lose trust in the tool's professionalism on first sight.

**Exact change:**
- In `app.py`: make the extracting status messages **vaguer/honest** (e.g. "جارٍ تحليل الصور…", "يُرجى الانتظar…") — keep the honest elapsed timer and indeterminate bar.
- When the year was converted from Gregorian, show a small inline hint near the year field (e.g. "محوّل من ميلادي تقريبًا"). This requires extraction to signal that a conversion happened — pass that flag through without changing the stored value rules.
- Remove the hardcoded user chip, or make it a `config.py` value (prefer removing it for now).

**How to test before moving on:**
- Run an extraction; confirm the status messages no longer claim specific fake steps.
- Feed an item whose cover shows only a Gregorian year; confirm the converted-year hint appears, and an item with a printed Hijri year shows no hint.
- Confirm the fake chip is gone.

---

## TIER 3

### Step 7 — Build a small evaluation set (the measurement foundation)
**Goal:** Create the ability to measure extraction accuracy objectively, so every later change is data-driven, not vibes.

**Why it matters:** Until now, prompt and preprocessing decisions were judged on a single image. A small labeled set turns "seems better" into "measurably better." This step is a prerequisite for Steps 8 and 10.

**Risk note (if skipped):** Steps 8 and 10 become guesswork. We could "improve" the prompt and silently make accuracy worse on cases we never tested. Without measurement, regressions hide.

**Exact change:**
- Create a `eval/` folder (gitignored if it contains real images — reuse the Step 2 privacy rule).
- Collect ~10 real photo sets (cover + inner page + abstract), varied: Arabic and English, different layouts, good and poor photo quality.
- For each, hand-write the expected JSON (the 7 fields) in a sidecar file.
- Write a small script `eval/run_eval.py` that runs the current pipeline over each set and reports **per-field accuracy** (exact match + a "close enough" note for OCR-level typos) and total latency.
- This is tooling, not part of the app — keep it separate from `core/` and `app.py`.

**How to test before moving on:**
- Run `eval/run_eval.py` and confirm it produces a clear per-field accuracy report without crashing.
- Confirm it does not touch or depend on the live app.

---

### Step 8 — Turn on structured JSON output (validated against the eval set)
**Goal:** Make the model's output guaranteed-valid JSON at the decoder level, improving reliability for the small 3B model.

**Why it matters:** The current defensive parser cleans up "usually valid" JSON. Ollama supports `response_format` / JSON-schema constrained decoding, which makes the output structurally guaranteed and stops invented keys. For a 3B model, this is where it needs the most help.

**Risk note (if skipped/done wrong):** Constrained decoding behavior varies by Ollama version — the original code avoided it for cross-version safety. If our Ollama version doesn't support it well, it could error or degrade. **This is exactly why we do Step 7 first** and keep the defensive parser as a fallback. Turning this on without the eval set could silently change extraction quality in either direction.

**Exact change (in `core/extraction.py`):**
- Verify the installed Ollama version supports structured outputs / json_schema.
- Add `response_format` (json_object, or a full json_schema matching the 7-field schema) to the request.
- **Keep** the defensive `_parse_model_json` as a fallback path.
- Make it toggleable via `config.py` (e.g. `USE_STRUCTURED_OUTPUT = True`) so we can A/B it.

**How to test before moving on:**
- Run `eval/run_eval.py` with structured output ON vs OFF and compare per-field accuracy and valid-JSON rate.
- Only keep it ON if the eval shows it is equal or better. Report the numbers to me before we decide.

---

### Step 9 — Add unit tests for the pure functions
**Goal:** Lock in the behavior of the pure helper functions so future changes can't silently break them.

**Why it matters:** `_parse_model_json`, `_coerce_year`, and `_normalize_language` are pure functions with tricky edge cases (fenced JSON, stray prose, "١٤٣٦هـ", "2015م", "1436/1437", booleans). They are exactly what unit tests are for.

**Risk note (if skipped):** Step 8 and future prompt tuning could change parsing behavior and break an edge case (e.g. Arabic-Indic digit years) without anyone noticing until a real record is wrong.

**Exact change:**
- Add `pytest` to `requirements.txt`.
- Create `tests/` with cases for each pure function covering the edge cases above.
- Rename/move the ad-hoc `test.py` connectivity script to `scripts/check_ollama.py` so it isn't mistaken for a test.

**How to test before moving on:**
- Run `pytest` and confirm all tests pass.
- Confirm the renamed connectivity script still works from its new location.

---

## TIER 4 (only with the eval set in place)

### Step 10 — Test the two-call split (metadata vs abstract)
**Goal:** Evaluate whether splitting extraction into two calls (cover+title → 7 fields; abstract page → transcription only) improves reliability and reduces the context requirement.

**Why it matters:** The abstract dominates the token budget (the reason the 16k Modelfile was needed) and is where the small VLM hallucinates most. Splitting isolates failures and simplifies each prompt.

**Risk note (this is an experiment):** This changes core extraction flow. It might be better, or it might add latency (two calls) without enough accuracy gain. It must be measured on the eval set, behind a config toggle, and only adopted if the data supports it. Do NOT replace the working one-call path until proven.

**Exact change:**
- Behind a `config.py` toggle (e.g. `EXTRACTION_MODE = "single" | "split"`), implement a split path: one call for the 7 metadata fields (cover + inner page, possibly smaller images), one call for the abstract transcription only.
- Optionally test per-slot image sizing (smaller for the text-heavy cover, full resolution for the dense abstract).
- Keep the single-call path as the default until the eval proves the split is better.

**How to test before moving on:**
- Run `eval/run_eval.py` for single vs split; compare per-field accuracy, abstract quality, latency, and whether the 16k context is still needed.
- Report numbers to me; adopt only if clearly better.

---

### Step 11 — Add a records/history page (tracking + duplicate detection)
**Goal:** Surface the data that `get_all_records()` already stores, completing the "tracking and analysis" goal from CLAUDE.md and enabling duplicate detection.

**Why it matters:** Right now nothing calls `get_all_records()`. Staff can't see today's work, retry a failed item, or export anything. Duplicate detection (same title+author already entered) is a real risk over a summer of shuffled stacks.

**Risk note (if skipped):** Not a failure risk — it's a missing capability. But without duplicate detection, the same thesis can be catalogued twice when stacks get mixed, creating messy records in Midad that are hard to clean up later.

**Exact change:**
- Add a second Streamlit view/page: a table of processed records (`st.dataframe`) with newest first, status, timestamp, and Midad id.
- Add CSV export.
- Add a duplicate check that warns (in the review screen) if a record with the same title+author already exists — consistent with the duplicate-handling note already in CLAUDE.md §9.
- Reuse existing `database.get_all_records()`; add a query helper if needed.

**How to test before moving on:**
- Process a couple of items, open the history page, confirm they appear newest-first with correct fields.
- Export CSV and confirm it opens correctly with Arabic intact.
- Re-enter a duplicate title+author and confirm the warning appears.

---

## DEFERRED — Requires Midad Access (do not build yet)

### Step 12 — Midad session reuse + non-text field handling
**Goal:** When Midad access exists, make automation robust: reuse one logged-in session across items, and handle dropdown/autocomplete fields.

**Why it matters:** Per-record login is slow (5–10s/item) and may trip account-lockout policies. College/department are likely `<select>` dropdowns where `page.fill()` fails. Also, `wait_for_load_state("networkidle")` is discouraged by Playwright — wait for a concrete post-login element instead.

**Risk note:** Cannot be implemented or tested without real Midad access and inspected selectors. Attempting it blind would produce untestable code. Also: before any of this, send one email to the Midad administrator asking whether MARC21/CSV import is supported — a file-import path would be far more robust than form automation and is explicitly preferred in CLAUDE.md.

**Exact change (when access exists):**
- Use a persistent Playwright context or saved `storage_state` to keep one session across items.
- Use `select_option()` / click-and-choose for dropdown fields; keep `fill()` for true text inputs.
- Replace `networkidle` waits with explicit element waits.
- Fill the 14 placeholder selectors and enable the disabled submit button.

**How to test:** Only after Midad access — on a staging/test record, never against live production data first.

---

## Out of Scope for V2 (Flagged Only)

**Batch/queue redesign.** The review correctly notes the workflow is serial while the physical reality is batched (photograph and upload several items, let extraction churn, review as they finish). This would multiply throughput, but it is a large architectural change that touches Stages 1–6. We acknowledge it and, where cheap, prefer data shapes that don't make single-item-ness harder to undo later — but we do **not** build the queue in V2. Revisit after V2 stabilizes and after the dean meeting clarifies real volume and staffing.

---

## V2 Working Agreement (Restated)

1. **One step at a time.** Implement, test, report, wait for my confirmation.
2. **Every step is revertible in isolation.** No bundling.
3. **Tier 3+ changes go behind config toggles** and are judged against the eval set, not impressions.
4. **Report numbers, not vibes** for any accuracy-affecting change.
5. The original `CLAUDE.md` rules (local-only, no cloud APIs, no classification, human gate, etc.) remain fully in force.
6. When unsure, ask me before assuming.
