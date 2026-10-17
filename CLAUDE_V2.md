> **FROZEN at tag `v2-final` (4b243bb). Not binding for V3 work.** V3 rules: CLAUDE.md · V3 plan: CLAUDE_V3.md.
> In this file, "CLAUDE.md §N" means CLAUDE_V1.md §N (the V1 spec, renamed in V3 S-02).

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
- Step 7: Build a small evaluation set (the measurement foundation) — ✅ DONE; baseline recorded
- Step 8: Turn on structured JSON output (validate against the eval set)
- Step 18: Extraction content rules (no translation + year as-printed) — prompt edit
- Step 9: Add unit tests for the pure functions
- Step 19: Language field determination rule (derive from title script in code)

**Tier 3.5 — UI/UX honesty & flow polish → ABSORBED INTO Step 22:**
These five were written as small patches to the V1 UI. They are now delivered inside **Step 22** (the "Huna Aseer" design overhaul), which rebuilds the UI wholesale: 15 is fully covered by the new design; 13, 14, 16, 17 have a logic/behaviour part implemented on top of it. See Step 22 for detail. Kept listed here for traceability:
- Step 13: Kill the "ghost button" during the wait (`st.empty()` cleanup) — logic, on top of new design
- Step 14: Empty-state styling for un-extracted (`null`) fields — added in new design's tokens
- Step 15: Redesign copy buttons + persistent "نُسِخ ✓" memory — ✅ covered by the design bundle
- Step 16: Improve the bilingual abstract textarea — AR/EN handling, on top of new design
- Step 17: Lock fields read-only on "done" + make "process next" the primary action — the silent-data-loss fix, behaviour

**Tier 4 — Larger experiments, only attempt with the eval set in place:**
- Step 10: Test splitting the abstract into a separate call — VLM second call **or** a dedicated OCR model (abstract = full page transcribed)
- Step 20: Migrate inference to a GPU server (strong model) — Step 10's real resolution; same tier
- Step 21: Implement PP-OCRv5 (traditional Arabic OCR, not a VLM) for abstract transcription (ABSTRACT_MODE="ocr") — Call 2 engine swap; same tier
- Step 11: Add a records/history page (completes the "tracking" goal + duplicate detection)

**Deferred — Do NOT build until Midad access exists:**
- Step 12: Midad session reuse + dropdown handling (selector work)

**Deferred to V2.2 (design/colors overhaul — separate future pass):**
- De-decoration pass: diagonal-stripe dropzone, gradient/shadow CTAs, low-contrast secondary text (`#9AA098` on `#F6F4EE`), step/field numbering badges
- `st.navigation` + thin sidebar (multipage restructure for "جديد"/"السجلات")
- Design-tokens extraction from inline CSS to a separate theme file — **as the LAST step of V2.2**, once V2.2's colors/design stabilize (prep for an eventual PySide6 desktop port per `CLAUDE.md` §11, since library staff can't use a terminal)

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

**STATUS: ✅ COMPLETE (June 2026).** Built `eval/` tooling (`verify_images.py`, `generate_drafts.py`, `eval_common.py`, `run_eval.py`) + 15 real items (item01–15) with hand-corrected `expected.json` ground truth. No changes to `core/`, `config.py`, or `app.py`. Two ground-truth definitions were refined during correction (these drive Steps 8/18/10):
- **year** is stored as the **literal string printed on the cover** (e.g. `"١٤٤٣ه - ٢٠٢٢م"`), no conversion.
- **abstract** is the **full abstract page transcribed verbatim**, not just the summary paragraph.

**Baseline (unmodified pipeline, 15 items):**
- JSON parse success: **7/15 (~47%)** — all failures are long-abstract items → the dominant problem, fixed by Step 8.
- Per-field (parsed-only): title 100%, supervisor/department ~71%, author/college ~57%, language ~86%, **year ~0% real** (format mismatch: `_coerce_year` converts to a Hijri int but ground truth is the literal printed string) → fixed by Step 18.
- Abstract similarity: **~0.6% mean** — the model **translates + summarizes to English** instead of transcribing (e.g. item10: 2637 Arabic chars expected vs 950 English returned) → motivates Step 10.
- Latency: ~238s/item warm.

Baseline saved to project memory; re-run `eval/run_eval.py` after each later change to compare.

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

**Scope note:** Step 8 is about JSON **structure only** (making the decoder emit valid JSON). It does **not** touch extraction *content* — translation behavior and year handling are Step 18's job. Keep the two separate so each is independently revertible. The Step 7 baseline proved structured decoding yields 100% valid JSON on the same items that fail today, so this is the direct fix for the ~47% parse rate.

---

### Step 18 — Extraction content rules (no translation + year as-printed)
**Goal:** Fix two systematic content errors the Step 7 baseline exposed: the model translating Arabic content into English, and the year being reshaped instead of captured as printed.

**Why it matters:** The eval set proved two things with numbers, not vibes:
1. **Translation:** on Arabic theses, the model frequently renders supervisor names, and especially the abstract, into English instead of keeping the document's own language. This is the main reason abstract similarity scored ~0.6% — the model rewrites rather than transcribes.
2. **Year:** ground truth is now the literal printed string (e.g. `"١٤٤٣ه - ٢٠٢٢م"`), but `core/extraction.py._coerce_year` converts to a normalized Hijri integer. The two can never match → ~0% real year accuracy.

**Risk note (if skipped/done wrong):** Leaving translation on keeps the abstract field effectively unusable for Aradbic theses. But this is a prompt + extraction-logic change that affects every extraction, so it must be measured on the eval set behind the same discipline as Steps 8/10 — a careless prompt edit can regress fields that currently work (title/college).

**Exact change:**
- In `prompts/extraction_prompt.txt`: add explicit, firm rules — (a) **never translate**: every field must be returned in the document's original language exactly as written, no transliteration; (b) **year**: capture exactly as printed on the cover (any script/format, e.g. `"١٤٤٣ه - ٢٠٢٢م"`), do not convert between Hijri and Gregorian.
- In `core/extraction.py`: **remove / bypass the `_coerce_year` conversion** so the year is stored as the literal extracted string. This supersedes the conversion logic and the Step 6 "converted from Gregorian" hint — that hint becomes obsolete for the year field (confirm with me how to handle the Step 6 hint before deleting it).
- Keep it measurable: compare against the Step 7 eval set before/after.

**How to test before moving on:**
- Re-run `eval/run_eval.py`; confirm year accuracy jumps from ~0% (string now matches printed form) and that previously-English abstracts/supervisors now come back in Arabic.
- Confirm title/college/department did not regress.
- Report the numbers before we keep it.

**Ordering:** Do Step 18 **after** Step 8 — Step 8 makes the JSON parseable (so content can be measured at all), then Step 18 improves the content on top of that clean base.

---

### Step 9 — Add unit tests for the pure functions
**Goal:** Lock in the behavior of the pure helper functions so future changes can't silently break them.

**Why it matters:** `_parse_model_json` and `_normalize_language` are pure functions with tricky edge cases (fenced JSON, stray prose, booleans). They are exactly what unit tests are for. **Note:** after Step 18 removes year conversion, `_coerce_year` is gone or reduced to a pass-through — tests should cover the *new* behavior (year kept as the literal printed string), not the old Hijri-conversion logic.

**Risk note (if skipped):** Step 8 and future prompt tuning could change parsing behavior and break an edge case (e.g. Arabic-Indic digit years) without anyone noticing until a real record is wrong.

**Exact change:**
- Add `pytest` to `requirements.txt`.
- Create `tests/` with cases for each pure function covering the edge cases above.
- Rename/move the ad-hoc `test.py` connectivity script to `scripts/check_ollama.py` so it isn't mistaken for a test.

**How to test before moving on:**
- Run `pytest` and confirm all tests pass.
- Confirm the renamed connectivity script still works from its new location.

---

### Step 19 — Language field determination rule (derive from title in code)
**Goal:** Make the `language` field deterministic by deriving it from the language of the work's main title, instead of the loose "main language of the document" judgment that let the 3B model decide inconsistently.

**Why it matters:** The original prompt defined `language` as "the main language of the document" and said to use `"mixed"` when there is substantial text in both languages. Because every thesis cover carries the Arabic university seal (e.g. `جامعة الملك خالد`) — and Arabic theses also carry a mandatory English abstract — the model judges the page *holistically* and mislabels work after work. In the Step 7/18 eval this showed up as **every English thesis being tagged wrong**: language stuck at ~53% with all 7 English items failing (the model returned `"mixed"`/`"arabic"` for them because of the Arabic seal). This matches standard library cataloging practice (MARC21): the language code is based on the predominant language of the main *text* of the work, excluding the abstract/summary and other supplementary matter. The simplest reliable signal is the title — an English title means an English work, an Arabic title means an Arabic work.

**What we tried first (and why it failed):** A prompt-only "judge the language by the title, ignore the abstract/seal" rule was implemented and measured against the eval set — it had **zero effect**: language stayed at 53.3% and every English item still failed. The 3B model cannot be steered off its holistic guess with words; it keeps keying off the Arabic seal on the cover. Verbal prompt steering is not enough for this field.

**What we shipped instead — derive it in code:** `language` is now computed deterministically from the *extracted title's script*, overriding the model's guess:
- `core/extraction._derive_language(title)` counts Arabic-script vs Latin-script **letters** via Unicode ranges (digits, spaces, and punctuation are ignored). A minority script must clear a 15% "substantial" threshold to count, so a stray character doesn't flip the label: only-Arabic → `"arabic"`, only-Latin → `"english"`, both substantial → `"mixed"`, no letters → `None`.
- `_validate_and_fill` sets `language` to `_derive_language(title)`. The model's own value (via `_normalize_language`) is kept **only as a fallback** when the title has no letters to judge.
- This is robust to OCR-level title errors: it only needs the title's *script* to be right, not an exact transcription (e.g. an item whose title scored a non-exact match still derived the correct language).

**Risk note:** `language` is a helper field whose only consumer is Midad template selection in Stage 5 — which is currently disabled — and the human review gate catches mislabels, so this was low-severity. The derivation is pure and unit-tested; its one assumption (title script = work language) is a cataloging-policy default the library owns — confirm it with the dean/cataloging staff in case Midad uses a different convention.

**Exact change (as shipped):**
- `core/extraction.py`: add `_derive_language` + script helpers (`_count_scripts`, `_in_ranges`, the Arabic/Latin Unicode-range constants, and the 15% threshold); `_validate_and_fill` overrides `language` with the derived value, falling back to `_normalize_language(model_value)` only when the title is empty/letterless.
- `prompts/extraction_prompt.txt`: the `language` instruction is reverted to one simple line (`"arabic" | "english" | "mixed"`, or `null`) — the model's value is now just a fallback, so the prompt is not over-engineered for it.
- `tests/test_derive_language.py`: unit tests for the new function (Arabic / English / bilingual→mixed / empty→None / stray-char dominance).
- `eval/itemNN/expected.json`: the `language` labels were aligned to the title-based rule (English titles = `"english"`, Arabic = `"arabic"`).

**Result (measured on the 15-item eval, apples-to-apples vs the Step 18 baseline — the same 2 items timed out in both runs, so both scored the identical 13 parsed items):**
- **`language`: 53.3% → 100% on every parsed item** (13/13 parsed-only; 13/15 overall, the only 2 misses being timeouts, not language errors). All 7 English items flipped from ✗ to ✓; the 8 Arabic items stayed ✓. On a clean 15/15 parse it is 15/15.
- **No real regression elsewhere:** every other field is identical to the Step 18 baseline except ±1 item of run-to-run model noise — the change touches only the `language` assignment.

**STATUS: ✅ DONE (June 2026).** Shipped the code-derived approach above; `pytest` green (incl. the new `_derive_language` tests). The earlier prompt-only attempt was discarded.

**Ordering:** Done after Step 9 and before Step 10. Independent of Step 10 (language vs abstract are separate fields) and complementary: treating the abstract as supplementary (excluded from the language decision) is consistent with Step 10 handling the abstract as a separate transcription step.

---

## TIER 3.5 — UI/UX Honesty & Flow Polish

This tier comes from a follow-up design review pass (running V2 live and walking through the actual flow). Each item below was individually triaged and approved for the current V2 plan — items that needed bigger structural decisions (multipage navigation, color/decoration overhaul, design-token extraction) were deferred to a separate future **V2.2** pass instead (see "Deferred to V2.2" in the Priority Tiers summary above), and a couple of reviewed items were dropped entirely after discussion. The same one-step-at-a-time rule applies.

---

### Step 13 — Kill the "ghost button" during the wait
**Goal:** Remove stale upload-screen elements that remain visible underneath the extracting spinner during the 2–6 minute wait.

**Why it matters:** `_run_extraction_flow` holds the script run in a blocking polling loop while the model works. Streamlit doesn't clean up the previous run's elements (the disabled "استخراج البيانات" button, the upload helper text) until the current run ends — so they sit visible under the spinner for the entire wait, looking like a stale/broken UI.

**Risk note (if skipped):** Cosmetic but persistent — every single extraction (the longest, most attention-grabbing part of the flow) shows a visually cluttered, "is this frozen?" screen. First impressions during a dean/IT demo are exactly when this is most visible.

**Exact change (in `app.py`):**
- Wrap the entire waiting area in a single `st.empty()` placeholder, written once at the start of extraction and cleared on completion — so stale upload-screen elements don't bleed through underneath it.
- This is a cleanup fix only; it does not change the extraction logic, the elapsed timer, or the indeterminate bar from Step 6.

**How to test before moving on:**
- Run a real extraction and confirm the upload button/helper text are no longer visible under the spinner for the duration of the wait.
- Confirm the transition into the review screen on completion is unaffected (no flicker, no missing elements).

---

### Step 14 — Empty-state styling for un-extracted (`null`) fields
**Goal:** Let the reviewer visually distinguish "the AI found nothing here" from "this field is blank because I cleared it."

**Why it matters:** Right now, a field the model returned as `null` looks identical to an empty field the operator cleared themselves. This quietly undermines the human-review gate — the reviewer can't tell "AI is unsure, double-check this" from "AI is confident it's blank."

**Risk note (if skipped):** A field the model failed to read (e.g. a faint supervisor name) looks no different from a field that's genuinely empty on the document. The reviewer may skip checking it, assuming the AI already confirmed it's blank.

**Exact change:**
- In `core/extraction.py`: ensure the result already signals which of the 7 fields came back `null` from the model (this is the same pattern as the `year_converted` flag from Step 6 — pass an additional per-field signal through without changing the stored value rules).
- In `app.py` (review screen): for any field that was `null` from extraction, show placeholder text (e.g. "لم يُستخرج — يُرجى الإدخال يدويًا") and a subtle amber/warning-toned border, distinct from a normal empty input.
- The moment the reviewer types a value into such a field, it should look like a normal field again (the empty-state styling is about the *extraction result*, not a permanent field property).

**How to test before moving on:**
- Run an extraction on an item where at least one field comes back `null` (e.g. supervisor often does on a dense cover).
- Confirm that field shows the placeholder text + amber border, while fields with real extracted values (even short ones) look normal.
- Type into the empty-state field and confirm the styling reverts to normal once it has a value.

---

### Step 15 — Redesign copy buttons + persistent "نُسِخ ✓" memory
**Goal:** Make the copy-to-clipboard buttons — the actual daily Midad integration path today — feel deliberate and trustworthy, not like a leftover fallback.

**Why it matters:** With Midad submission still disabled, the per-field copy buttons are the real, everyday path into Midad. Right now they're plain buttons floating separate from their fields, with no memory of what's already been copied — easy to lose track of across 7 fields.

**Risk note (if skipped):** Not a functional risk (copying still works), but a UX one: an operator working through 7 fields per item, dozens of times a day, has no way to see at a glance "did I already copy this one?" — leading to double-copies, skipped fields, or general friction in the one workflow that's used constantly right now.

**Exact change (in `app.py`):**
- Move the copy affordance to an icon inside each field's border/edge (e.g. appears or strengthens on hover), rather than a separate floating button.
- Add a persistent "نُسِخ ✓" state per field for the duration of the session — once a field has been copied, it stays visibly marked as copied (until the value changes or the form resets).
- Keep using `pyperclip` — this is a presentation change only, fully local, no new dependencies.
- Optional/secondary, do not over-engineer: a "copy and advance to next field" affordance, only if it falls out naturally from the redesign — do not force it.

**How to test before moving on:**
- Run through the review screen and copy each of the 7 fields; confirm each shows a persistent "نُسِخ ✓" indicator after copying.
- Confirm the copied state clears appropriately on reset (`تفريغ والبدء من جديد`) and doesn't linger into the next item.
- Confirm clipboard contents are still correct (paste-check at least one field).

---

### Step 16 — Improve the bilingual abstract textarea
**Goal:** Make the abstract field — which often contains both an Arabic and an English abstract per `CLAUDE.md` §4 — usable without scrolling to find the second language.

**Why it matters:** The abstract textarea is currently ~180px tall. In testing, a bilingual abstract shows only the English half above the fold, with the Arabic half requiring a scroll — for the field that's already the hardest to verify.

**Risk note (if skipped):** The reviewer may approve an abstract having only seen (or only scrolled to check) one of the two languages, silently weakening the review gate for the single most error-prone field in the schema.

**Exact change (in `app.py`):**
- Increase the height of the abstract textarea so significantly more content is visible without scrolling.
- Add a light visual separation between the Arabic and English portions of the abstract where structurally identifiable (e.g. a subtle divider or spacing cue) — this is a presentation aid only and must not alter the stored value or how extraction captures both languages.

**How to test before moving on:**
- Run an extraction on an item with both an Arabic and English abstract; confirm both are visible (or much more visible) without scrolling in the default view.
- Confirm editing/saving the abstract field still works exactly as before — only its presentation changed.

---

### Step 17 — Lock fields read-only on "done" + make "process next" the primary action
**Goal:** Fix the silent-data-loss trap in the "done" state, and align the primary action with the real summer workflow (a stack of items, not a single one-off).

**Why it matters:** Two related issues in the same screen:
1. After saving a record, the review fields remain fully editable, but the "حفظ السجل" action that would persist any further edit is gone — any correction made here is silently lost.
2. The only prominent action after saving is "تفريغ والبدء من جديد" (reset), which reads as destructive. The real next step in a batch workflow is almost always "handle the next item."

**Risk note (if skipped):** (1) An operator who spots and "fixes" a typo post-save believes it's saved — it isn't, and the correction vanishes on reset or the next item. This is a genuine silent-data-loss bug, not just a polish issue. (2) Every item ends on an action that feels like it's throwing work away, which is a small but constant friction across dozens of items per day.

**Exact change (in `app.py`):**
- On reaching the "done" state, make all 7 review fields **read-only** (display-only, not editable inputs) — this closes the silent-edit trap directly.
- Make "عالج التالي" (process next item) the **primary**, prominent action on the done screen — functionally it can reuse the existing reset/clear logic, but it must be framed and positioned as "move on to the next item," not as "discard."
- Add a **secondary** "تعديل هذا السجل" (edit this record) action for the rare case where the operator does need to go back and correct a just-saved record — this should re-enable editing for that record (and, since it's editing an already-saved row, should update rather than duplicate the SQLite record).
- The copy-to-clipboard buttons (Step 15) remain visible and usable in the read-only done state — read-only does not mean "can't copy."

**How to test before moving on:**
- Save a record, confirm all 7 fields become read-only/display-only and the copy buttons still work on them.
- Confirm "عالج التالي" is the visually primary action and correctly starts the next item (equivalent to today's reset, but reframed).
- Confirm "تعديل هذا السجل" re-enables editing for that record, and that saving again **updates** the existing SQLite row rather than creating a duplicate.

---

## TIER 4 (only with the eval set in place)

### Step 10 — Split the abstract into a separate call (VLM second call OR a dedicated OCR model)
**Goal:** Get the abstract reliably transcribed (verbatim, full page, in its original language) by handling it with a separate, purpose-fit step instead of the one general VLM call.

**Why it matters:** The Step 7 baseline proved the abstract is the worst field (~0.6% similarity) because the general VLM **understands and rewrites** (translating to English, summarizing) instead of **transcribing**. The abstract also dominates the token budget (the reason the 16k Modelfile was needed) and is where the small VLM breaks JSON. The abstract's real need is *faithful character-for-character transcription of a full page of printed Arabic* — which is an OCR task, not a layout-understanding task. (The 7 metadata fields ARE a layout/understanding task → keep the VLM for those.)

**The two options to evaluate (behind a `config.py` toggle, both measured on the eval set):**
- **Option A — second VLM call:** one call for the 7 metadata fields (cover + inner), one call to the same VLM for the abstract page transcription only.
- **Option B — dedicated OCR model:** keep the VLM for the 7 fields, but transcribe the abstract page with a purpose-built OCR model (e.g. PaddleOCR-VL ~0.9B, which is *smaller* than the current 3B VLM yet scores higher on Arabic full-page text). This directly targets the "model rewrites instead of copies" failure.

**Definition (confirmed):** `abstract` = the **full abstract page transcribed verbatim** (from the top of the page to the end — matching how library staff actually catalogue it), not just the summary paragraph.

**Risk note (this is an experiment):** Option B adds a second model + library and more memory pressure on the 8GB M1 (3B + 0.9B resident together) — must be measured, not assumed. Either option adds latency (two passes). Do NOT replace the working single-call path until the eval proves an option is clearly better. Stay within `CLAUDE.md` constraints: local-only, no cloud APIs, 3B-class ceiling.

**Exact change:**
- Add a `config.py` toggle (e.g. `ABSTRACT_MODE = "inline" | "vlm_split" | "ocr"`).
- Implement Option A and/or Option B behind it; keep `"inline"` (current single call) as the default until proven.
- For Option B: verify the OCR model runs locally via the existing stack and fits memory alongside the VLM on the M1.

**How to test before moving on:**
- Run `eval/run_eval.py` for inline vs vlm_split vs ocr; compare abstract similarity (the key metric), the other fields' accuracy, latency, memory, and whether the 16k context is still needed.
- Adopt an option only if the numbers clearly support it. Report to me first.

**STATUS: ⚠️ PARTIALLY DONE / SUPERSEDED BY STEP 20 (June 2026).** Both local options were tried on the M1 and neither delivered a usable abstract. Findings:
- **Option A — `vlm_split` (second VLM call, same `qwen2.5vl:3b`): IMPLEMENTED, kept as infrastructure, NOT adopted.** On item10 (long Arabic abstract, 2637-char ground truth) it scored **8.9% Arabic-only** (vs inline's ~0%). It transcribed only a short, badly **scrambled** Arabic header (~487 chars, e.g. title came back as `تصور "الملك خالد" لجامعة الطلائية إدارة` instead of `إدارة تمويل الأنشطة الطلابية بجامعة الملك خالد`) and **translated the entire long Arabic body into English**. The focused "transcribe, never translate" prompt could NOT steer the 3B model off translating. **What it DID fix (structural, worth keeping):** no JSON breakage, no pipeline timeout on long-abstract items (194s vs 281s), and clean separation of Call 1 (metadata, cover+inner) from Call 2 (abstract, plain text — no `response_format`). `extract_fields` signature unchanged → zero caller changes. The `vlm_split` code + `prompts/abstract_prompt.txt` + the `ABSTRACT_MODE` toggle (`"inline" | "vlm_split" | "ocr"`, default `"inline"`) were committed as the foundation Step 20 builds on. `"ocr"` raises "not implemented".
- **Option B — dedicated local OCR model (PaddleOCR-VL 0.9B): NOT VIABLE on the M1.** It does NOT run via Ollama (unsupported architecture — no GGUF conversion exists), and via `transformers` it requires `trust_remote_code` and blows up memory without `torch.inference_mode()` (community report: 40GB → 3.3GB only after the fix); it officially recommends PaddlePaddle/vLLM, both forbidden by `CLAUDE.md`. On Apple Silicon only the PaddlePaddle engine / an MLX build is supported, and the MLX build is verified on M4 only — M1 compatibility unconfirmed.
- **Root-cause conclusion:** the abstract is a dense-Arabic OCR task that the 3B VLM is **structurally** incapable of (it understands + rewrites instead of transcribing, and its raw Arabic OCR is character-level scrambled). A second call with the same weights inherits the same weakness. **The fix is not a better prompt or a second call — it is a stronger model on better hardware → Step 20.**

---

### Step 20 — Migrate inference to a GPU server (strong model)
> **Sequencing:** This step follows Step 10 directly and stays in **Tier 4** — it is a continuation of the same back-end tuning work (getting extraction quality right), not a new phase. It is numbered 20 (like 18/19 were inserted out of raw sequence) only so the git branch name stays clean (`step-20-gpu-server`); read it as "Step 10's real resolution."

**Goal:** Move model inference off the local MacBook Air M1 and onto a **GPU server**, and upgrade from `qwen2.5vl:3b` to a **much stronger, newer-generation vision model** (target: **Qwen3-VL 32B-class**). This is the real fix for the abstract — and, because the root cause was hardware + model size, it simultaneously fixes the cluster of problems the 3B model caused.

**Why it matters:** Step 10 proved with numbers that the 3B model cannot transcribe dense Arabic — neither a stricter prompt (Step 18) nor a separate call (Step 10 Option A) fixed it, and a dedicated local OCR model (Option B) doesn't fit the M1. The ceiling is the hardware (8GB M1) and the model class (3B). A GPU server lifts both. A stronger model is expected to fix, in one move:
1. **Abstract** — a 32B-class VLM transcribes dense Arabic far better than 3B (large Qwen-VL sizes rival GPT-4o on document/JSON extraction).
2. **Translation drift** — stronger models follow "keep original language / transcribe verbatim" instructions reliably (the Step 18 problem).
3. **JSON breakage** — far less frequent on a larger model (Step 8 was a 3B crutch; structured output stays on as a safety net).
4. **Timeouts** — GPU inference is seconds, not minutes (item06/item08 no longer time out).
5. **16k Modelfile struggle** — a GPU has the VRAM for a comfortable context window; the hand-tuned 16k workaround is no longer fragile.

**Architecture (unchanged by design — this is exactly what the project was built for):**
- The code already talks to the model via an **OpenAI-compatible endpoint** through a single `OLLAMA_BASE_URL` in `config.py`. Moving to a server is a **one-line URL change** + a model-name change. No business logic changes.
- Serving stays **Ollama** on the server (OpenAI-compatible, ready templates on RunPod). Critical server env: `OLLAMA_HOST=0.0.0.0` (so it listens on all interfaces — the #1 reason a cloud endpoint is unreachable) and open port `11434`.

**Dev vs Prod (the migration story):**
- **Dev (now):** a **rented** GPU server. Hosting decided as: try GitHub Student Pack → free AWS credit ($150) first; if activation is troublesome, fall back to **RunPod** (per-second billing, ready Ollama template, ~$0.34–0.77/hr). GPU for dev: a 48GB card (A6000-class) comfortably runs the 32B model. Real cover/abstract images are sent to this rented server during dev — acceptable for non-sensitive cover/abstract pages, and a **temporary development phase only**.
- **Prod (library deployment):** the **same setup** moved onto the **university's own server**, fully internal — restoring `CLAUDE.md`'s local-only/privacy guarantee (nothing leaves the university network). Again a one-line URL change.

**Model-size flexibility (important):** the university server's specs are **not yet known** (does it have a GPU? how much VRAM?). The largest model we can run in production depends on that. So everything stays **flexible on model size** — the model is a single `config.py` value. We develop on the strong 32B-class model now and pick the final production size once the server is known. (VRAM rule of thumb: 24GB → 32B-class, 48GB+ → up to 72B.)

**Exact change:**
- `config.py`: set `OLLAMA_BASE_URL` to the server's endpoint (e.g. `https://<pod-id>-11434.proxy.runpod.net/v1` for RunPod, or the AWS instance URL); set `MODEL_NAME` to the new model (e.g. `qwen3-vl:32b`). These are the only required code changes.
- Rebuild the Modelfile for the new model on GPU (larger, comfortable context window instead of the fragile hand-tuned 16k).
- Make `"inline"` the natural default again: with a strong model, the single call should handle metadata **and** abstract well. Keep `vlm_split` available as infrastructure (it may still help latency/structure), but re-evaluate whether it's even needed once the strong model is in place.
- Do NOT delete the Step 10 infrastructure — it's the fallback/secondary path.

**How to test before moving on:**
- Once the server + model are up, run `eval/run_eval.py` against the new model and compare to the Step 18/19 baselines: (a) does **abstract similarity** rise substantially (the whole point)? (b) did the **timeouts** (item06/item08) disappear? (c) is **language/year/metadata** still correct or better? (d) is the 16k context still needed?
- Report the numbers before adopting. Same discipline as every Tier 3+ step: numbers, not vibes.

**Open questions to confirm with the dean / university IT (post-meeting):**
- University server specs: is there a GPU? How much VRAM? (Determines the production model size.)
- Is the university willing/able to host Ollama on an internal server, and will IT help set it up?
- (Carried from Step 19) the `language` cataloging convention Midad expects.

**STATUS: ✅ RESOLVED — Call 1 here, Call 2 by Step 21 (June 2026; closed out July 2026).** Infrastructure is up (RunPod RTX A6000 48GB, `qwen3-vl:32b` served via Ollama, `OLLAMA_BASE_URL` updated in `config.py`, streaming added to both calls, warm-up added to `app.py`). Call 1 (metadata) was fixed here and is stable; Call 2 (abstract) was **not** solvable with a VLM and is resolved in **Step 21**, which swapped its engine to PP-OCRv5 — see Step 21's STATUS for the shipped result. The findings below are the June 2026 spot-check record that led to that decision — history, not current state. **Two values quoted in this block are superseded:** `ABSTRACT_MODE`'s default is now `"ocr"`, not `"vlm_split"`, and the pod URL below is dead (a redeploy mints a new `<pod-id>`; always read `config.py`). Findings from real spot-checks:

- **Call 1 (metadata, cover+inner → 7 fields): WORKS WELL. ✅** With streaming + structured output + thinking disabled at prompt level: 14.6s TTFB, 41.1s total, 4681 prompt tokens (fits 8192 with headroom), all 7 fields correct in Arabic, `response_format` + `stream=True` compatible on this Ollama version. **Call 1 is stable and done — keep `qwen3-vl:32b` for metadata.**

- **Call 2 (abstract transcription): STILL FAILING — VLM approach abandoned for abstract. ❌** Three blockers confirmed:
  1. **Context overflow at `num_ctx=8192`:** 3 images inline = 8178/8192 tokens → only 14 tokens for output → JSON truncated. **vlm_split fixes this** (Call 1 ~5.6k, Call 2 ~1.8k — both fit with headroom).
  2. **Thinking mode not truly disabled on `/v1`:** Ollama's `/v1` endpoint silently ignores `think: false` (same behavior as `keep_alive` and `num_ctx` — documented in config). `/no_think` alone is insufficient. The `qwen3-vl:32b` thinking runs (~2200–4170 chars on the reasoning channel), eating into the 8192 budget and destabilizing the abstract call (same prompt: 70% similarity one run, 16% the next due to variable thinking length filling context and triggering repetition loops). A Modelfile-level fix (thinking off by default) would require rebuilding the model on the pod — added complexity with uncertain outcome.
  3. **VLM is wrong tool for verbatim transcription:** even when thinking was incidentally short and the abstract returned at 70% (one spot-check run), the gap is OCR-level errors (`تمويل↔تطوير`, mangled names), not translation. A 32B VLM still "understands and rewrites" rather than copying character-by-character — the same structural failure as the 3B, just less severe. The iPhone's built-in OCR (Apple Vision) achieves ~99% on the same pages because it is a dedicated character-recognition engine.

- **Decision: use `ABSTRACT_MODE="ocr"` with a dedicated OCR model for Call 2.** Keep `qwen3-vl:32b` for Call 1 only. The `"ocr"` toggle value is already reserved in `config.py` and raises "not implemented" — this is what Step 21 implements. The vlm_split architecture (Call 1 metadata + Call 2 abstract) stays as the plumbing; only Call 2's engine changes from VLM to OCR.

- **Chosen OCR model: PP-OCRv5 (traditional detection+recognition OCR — NOT a VLM, ~millions of params).** This is a deliberate architecture split by TOOL TYPE, not just a smaller model: Call 1 (metadata) needs LAYOUT UNDERSTANDING (which text is the title vs. the supervisor) — a VLM is the right tool, keep `qwen3-vl:32b`. Call 2 (abstract) needs VERBATIM TRANSCRIPTION ONLY — a traditional OCR engine (detection+recognition, no "understanding") is structurally incapable of translating or rewriting, unlike any VLM. Two VLM-based alternatives were considered and rejected: **Surya OCR** — rejected outright; an academic benchmark (QARI-OCR paper, arXiv:2506.02295) shows modern VLMs beat traditional engines including Surya by ~60% CER on Arabic, i.e. Surya is a poor Arabic performer despite its 91-language claim. **QARI-OCR v0.2** (CER 0.061 on Arabic, SOTA among open models) was a strong candidate but is itself a 2B VLM (fine-tuned Qwen2-VL-2B) — same "understands and can rewrite" risk class as `qwen3-vl:32b`, just Arabic-specialized; kept as the fallback if PP-OCRv5's real-page accuracy disappoints. **PP-OCRv5** has official Arabic-language support (dedicated Arabic dataset, +30% multilingual accuracy over PP-OCRv3), is tiny and fast (runs even on CPU), and — critically — cannot rewrite/translate by construction. Deployment: entirely server-side (RunPod pod, alongside `qwen3-vl:32b`), nothing runs on the library PC. Adoption is conditional on a real spot-check on an actual Arabic abstract page (numbers, not vendor claims — same discipline as every Tier 3+ step) before Step 21 is implemented in the project code. → **Step 21 implements PP-OCRv5 for the abstract call, with QARI-OCR v0.2 as the fallback if PP-OCRv5 underperforms on real pages.**

- **Server setup (for Claude Code context):** RunPod pod `liable_maroon_wallaby`, EU-SE-1, RTX A6000 48GB. `OLLAMA_BASE_URL = "https://3x0no0zpq09xu1-11434.proxy.runpod.net/v1"`, `MODEL_NAME = "qwen3-vl:32b"`, `OLLAMA_NUM_CTX = 8192` (server cap — do NOT exceed in code; raise from pod settings if needed). `ABSTRACT_MODE = "vlm_split"` currently default (infrastructure in place). `DISABLE_THINKING = True` in config but `/v1` ignores `think: false` silently — thinking still runs on the reasoning channel but does NOT leak into `message.content` (streaming code discards `delta.reasoning_content`). Pod is STOPPED when not in use ($0.011/hr volume storage only); start from console.runpod.io before any work session.

---

### Step 21 — Implement PP-OCRv5 for the abstract (Call 2 engine swap, `ABSTRACT_MODE="ocr"`)
> **Sequencing:** Follows Step 20 directly and stays in **Tier 4** — it finishes what Step 20 left open. Step 20 fixed the infrastructure and Call 1 (metadata); Step 21 fixes Call 2 (abstract) by swapping its **engine**, not its plumbing. The vlm_split architecture from Step 10 stays exactly as-is; only what answers Call 2 changes. Branch: `step-21-ocr-abstract`.

**Goal:** Replace the VLM behind Call 2 with a dedicated OCR engine (**PP-OCRv5**), served from the same GPU pod over HTTP, so the `abstract` field becomes a **verbatim transcription of the page** instead of a model's rewrite of it. `ABSTRACT_MODE="ocr"` becomes the default; `"vlm_split"` and `"inline"` stay selectable and revertible.

**Why it matters — the split is by TOOL TYPE, not by model size:**
- **Call 1 (metadata) is a LAYOUT-UNDERSTANDING task.** Deciding which text on a cover is the title and which is the supervisor requires understanding the page. A VLM is the correct tool → keep `qwen3-vl:32b`, unchanged.
- **Call 2 (abstract) is a VERBATIM-TRANSCRIPTION task.** It requires no understanding at all — only "what characters are printed here, in what order". A traditional detection+recognition OCR engine has no language model to understand *with*, so it is **structurally incapable** of translating, summarizing or paraphrasing. That inability is not a limitation here; it is the entire point.
- **Step 20 proved model size was never the bottleneck.** Going 3B → 32B fixed metadata completely and did **not** fix the abstract: the same prompt on the same image scored 70.0% one run and 16.4% the next, and even at its best the residual gap was OCR-level character errors (`تمويل↔تطوير`, mangled names) — not translation, not truncation. A bigger VLM rewrites more fluently; it does not copy.
- **Independent evidence for the same conclusion:** an iPhone's built-in OCR (Apple Vision) reaches ~99% on the same abstract pages, on a phone, because it is a dedicated character-recognition engine. Tool type beats model size on this task by a wide margin.
- This is the same lesson as Step 19, applied to a different field: **when the task is mechanical, use a mechanism — do not ask a model to promise it will behave.**

**Alternatives considered:**
- **Surya OCR — REJECTED. Do not re-propose it.** It was recommended too hastily in an earlier session and caught on review. An academic benchmark (the QARI-OCR paper, arXiv:2506.02295) shows modern VLMs beat traditional engines **including Surya** by roughly 60% CER on Arabic — i.e. Surya is a weak Arabic performer, and its "91 languages" headline does not translate into Arabic quality.
- **QARI-OCR v0.2 — SHELVED, not rejected.** Published CER 0.061 on Arabic (SOTA among open models), but three problems stopped it: **(a)** it is not turnkey — it is a **LoRA adapter on Qwen2-VL-2B**, and loading it hit wrong repo names in the official docs, a missing bitsandbytes CUDA library, and a transformers version mismatch that meant the adapter never actually applied ("missing adapter keys") — we would have been benchmarking base Qwen2-VL and calling it QARI; **(b)** it is trained on 14–40pt standard fonts while our inputs are 8064px phone photos, so the lab CER may not transfer; **(c)** it is itself a VLM — the same "understands and can rewrite" risk class we are deliberately escaping, just Arabic-specialised. **Revisit only in a dedicated clean session** with pinned versions, on the **same image**, for a fair number-vs-number comparison against PP-OCRv5. It is *not* a drop-in fallback.

**Real measured result (a live Arabic abstract page on the pod — numbers, not vendor claims):** PP-OCRv5 returned the **full Arabic text, in correct line-by-line reading order, not translated and not summarised**. qwen's core failure mode is gone. The remaining gap is scattered character-level errors (dropped letters م/ا/ي/ة/ر, خ↔ح swaps). Latency ~3s/page server-side.
- **This is accepted as a "good draft", NOT as final quality.** It is below a strict 90% bar. It is acceptable *only* because Stage 4 (human review) is a mandatory gate and the employee corrects before saving — an OCR draft with typos is a fundamentally different failure from a fluent translation of the wrong content, because the employee can *see* the typos.
- **It is explicitly not "done" in quality terms.** The project's target is 10 → 20–30 theses/day; that fails if the employee has to repair the abstract word-by-word. If the full eval shows the noise is too high in practice, revisit (the QARI comparison above, image pre-processing before OCR, or a different recognition model).

**Deployment (everything server-side, nothing on the library PC):** PP-OCRv5 runs on the **same RunPod pod** as Ollama, wrapped in a small FastAPI server (`/workspace/ocr_server.py`) that loads the model **once** at startup as a module-level singleton. VRAM is a non-issue (millions of params next to a 32B model on a 48GB A6000). The library PC stays a pure UI — it only makes HTTP calls, which is what old Windows office machines can actually do.

**VALIDATED PP-OCRv5 config (do NOT change any of these without re-testing on a real page):**
- `text_recognition_model_name='arabic_PP-OCRv5_mobile_rec'` — the dedicated Arabic recognition model, not the generic one.
- **Detection model: leave at the paddleocr DEFAULT.** Explicitly do **NOT** set `PP-OCRv5_server_det` — it was tried and it **broke reading order** into scattered, disconnected words. (In the installed version the resolved defaults are `PP-OCRv6_medium_det` for detection and `PP-LCNet_x1_0_textline_ori` for orientation. "Default" is version-dependent, so if paddleocr is ever upgraded, re-verify against these exact names rather than trusting the word "default".)
- Do **NOT** try to override `max_side_limit` (4000) — it is hardcoded in this paddleocr/paddlex version. The automatic resize handles the 8064px phone photos correctly.

**The endpoints (shape — the live values belong in `config.py`, not here):**
- **Ollama (Call 1, metadata):** `https://<pod-id>-11434.proxy.runpod.net/v1` · model `qwen3-vl:32b` · context **8192**, baked into a Modelfile. Never send `num_ctx > 8192` — it spills to CPU and becomes very slow. Raise context from the pod settings, never from code.
- **PP-OCRv5 (Call 2, abstract):** `https://<pod-id>-8000.proxy.runpod.net`
  - `GET /health` → `{"status": "ok"}`
  - `POST /ocr` → body `{"image_base64": "<base64 image>"}` → response `{"text": "<full Arabic text>", "latency_seconds": <float>}`
- **`<pod-id>` changes on every redeploy — there is no fixed IP.** RunPod On-Demand releases the physical GPU the moment a pod stops (documented behaviour, not a fault), so a fresh Deploy with a brand-new pod id is routine. **Always read the current URLs from RunPod's Connect tab before trusting any value.** They live in `config.py` (the single source of truth) and nowhere else. **Do not treat any URL written into this document as live** — the one recorded in Step 20's STATUS is already dead.
- **Latency budget:** ~3s/page server-side; ~15–20s real round-trip from Saudi Arabia to the EU-SE pod (network + base64 payload, not a code problem). RunPod's proxy cuts long-idle requests at ~100s per its official docs — comfortable headroom, but keep any client timeout under that and never design toward it.

**⚠️ MANDATORY HEADER — without it you get a SILENT 403 (this will cost hours if forgotten):**
The request path is **Client → Cloudflare → RunPod LB → Pod**. Cloudflare's bot/WAF layer **blocks POST requests whose `User-Agent` looks like a script default** (e.g. `Python-urllib/3.13`, `python-requests`) and returns **403 before the request ever reaches the pod** — so it **never appears in the FastAPI log**, and it looks exactly like a dead server while the server is perfectly healthy. `GET /health` is unaffected; only POST with a body triggers it. Every `/ocr` request MUST send:
```python
headers = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
}
```
(Harmless — and defensively worthwhile — on the Ollama calls too, though they did not show the problem in testing.)

**Pod operations — only `/workspace` survives:**
- **Persists** (Network Volume): the qwen models, the `paddle-env` venv with PaddlePaddle/PaddleOCR, `ocr_server.py`, `start_services.sh`. You never reinstall PaddleOCR and never re-download models.
- **Wiped** on any container rebuild: everything from `apt install` (`python3`, `pip`, `venv`, `libgl1`, `libglib2.0-0`). The container can be rebuilt **silently even when the pod looks like it never stopped** — this was observed after merely editing "Expose HTTP Ports".
- `bash /workspace/start_services.sh` restores both services in one command (checks python3, activates `paddle-env`, starts uvicorn on `:8000`, verifies Ollama). It lives **on the pod only** and is deliberately **not** committed to this repo.
- Ports `11434,8000` are already in the pod template's "Expose HTTP Ports".
- Cost: ~$0.49–0.50/hr while running, ~$0.011/hr for volume storage when stopped. Stop the pod whenever not actively working; start it before any test.

**Exact change (project code only — the pod side is already done):**
- `config.py`: add `OCR_BASE_URL`, the OCR request headers (the `User-Agent` above), and an OCR timeout; **re-verify `OLLAMA_BASE_URL`** (it changes on redeploy); switch the `ABSTRACT_MODE` default to `"ocr"` **only after the numbers justify it**. Keep previous values as comments, exactly as Step 20 did.
- `core/extraction.py`: implement the `"ocr"` branch inside the **existing** vlm_split plumbing. Call 1 is untouched (qwen, metadata, structured output + streaming). Call 2 becomes `POST /ocr` per abstract image (`images[METADATA_IMAGE_COUNT:]`, so 1–2 abstract pages both work), joined in upload order into the single `abstract` field. `extract_fields`'s signature stays unchanged → **zero caller changes** (the property Step 10 was kept for). `"inline"` and `"vlm_split"` remain revertible.
- Do **NOT** touch the 7-field schema, `_parse_model_json`, `_validate_and_fill`, or `_derive_language`.
- **Error handling:** a failed or 403'd OCR call must surface a clear Arabic error and leave `abstract` as `None`. Never write a partial abstract — Stage 4 showing an honest empty field beats the employee trusting half a page (this is the Step 6 "honest UI" principle).

**How to test before moving on:**
1. Start the pod; verify **both** URLs from the Connect tab; `GET /health` → ok. (`bash /workspace/start_services.sh` if the container was rebuilt.)
2. **Spot-check item10 FIRST** — the hardest case (2637-char Arabic abstract). Does the abstract come back **full-length, in Arabic, readable, in correct reading order**? Compare similarity against the Step 20 numbers on the same item (32B vlm_split: 70.0% best run / 16.4% worst; Arabic-only 48.6% / 14.0%). Report that number before anything else happens.
3. **Only if the spot-check is clearly better:** run the full 15-item eval and compare per-field against the Step 19/20 baselines. Confirm (a) abstract similarity rises substantially and consistently — consistency matters as much as the mean, since instability was Step 20's failure; (b) **no regression in the 7 metadata fields** (they must be identical — Call 1 is untouched); (c) item06/item08 no longer time out.
4. `pytest` green (64 tests — the pure functions are unchanged).
5. Report numbers, commit nothing before approval, and **stop the pod** when done.

**STATUS: ✅ SHIPPED & ADOPTED (July 2026 — merged into `v2` via PR #14).** OCR mode is implemented end-to-end and `ABSTRACT_MODE`'s default is now `"ocr"`. (Infrastructure history, unchanged: PP-OCRv5 is installed on the pod, wrapped in FastAPI, exposed through the RunPod proxy; the Cloudflare 403 / User-Agent trap was found and solved during bring-up.) Shipped across `config.py` / `core/extraction.py` / `core/image_processing.py` / `app.py` / `eval/run_eval.py` / `requirements.txt` (pinned `requests==2.34.2`, now a DIRECT dependency of `core/extraction.py` for the `POST /ocr` call) — **Call 1 (metadata) is byte-identical**: `extraction.py`'s VLM path and the metadata images are untouched.

- **Engine swap (Call 2):** `ABSTRACT_MODE="ocr"` sends each abstract page to `POST /ocr` (browser User-Agent mandatory), joined in upload order; `"inline"`/`"vlm_split"` stay revertible; a failed/403'd OCR call → `abstract=None` + a clear Arabic error, never a partial page.
- **Two quality fixes, both scoped to the OCR abstract path only (VLM path unaffected):** `OCR_IMAGE_EDGE_PX=3200` — the abstract goes to PP-OCRv5, not the VLM, so the 1600px cap that starved it is lifted (measured ~35% → ~92% Arabic-letter accuracy on item10); and the CLAHE/sharpen enhancement is **skipped** for OCR (it is tuned for the VLM reading dim covers and cost the OCR ~3.2 CER points on item10: 89.0% → 92.2%). `MAX_IMAGE_EDGE_PX` stays 1600 and the metadata images stay enhanced.
- **Full 15-item eval (`ABSTRACT_MODE=ocr`, through `run_eval.py`):** on the **7 clean single-language items** the abstract scores **mean CER 94.2%, median 95.1% (6/7 ≥ 90%)** — the real transcription quality. **item06/item08's historical VLM timeouts are resolved** (181s / 79s, well under the 360s limit — the split path removes the inline context overflow). Raw per-item outputs persisted to `eval/itemNN/actual/ocr.json`.

**Known follow-ups (neither blocks adoption):**
- **Bilingual ground-truth gap:** item01/06/08/09 each carry BOTH an Arabic and an English abstract page. OCR correctly transcribes both (per CLAUDE.md §4 "capture both") and does so well (e.g. item01's Arabic scores 92.5%), but their `expected.json` `abstract` holds only ONE language, so the output is ~2× the reference and CER collapses (0–16%) — a **scoring gap, not an OCR failure**. Fix = extend those four `expected.json` to include both languages (manual, matching how the eval set was originally hand-corrected). Separate from this adoption.
- **Call-1 (VLM) thinking-mode instability** (documented in Step 20) surfaced this run: item07 empty response, item03/item12 all-null metadata. `extraction.py` is untouched by Step 21, so this is **pre-existing, NOT a Step-21 regression** — flag for separate investigation.

**Metric note:** `difflib-Arabic` is **retired/unreliable** (it scores 100% on any English-only item via an empty-vs-empty match) — **CER (`eval/abstract_metric.py`) is now the sole trusted abstract metric.**

**Documentation-debt (later pass, not now):** the metadata-image split constant `2` is duplicated in three places (`app.py`, `eval/run_eval.py`, `core/extraction._METADATA_IMAGE_COUNT`); and `eval_common.warm_up_model`'s timeout doesn't match `extraction.warm_up_model`'s retry logic (it printed a spurious "warm-up skipped/failed" in the full eval).

**Provenance:** this block was written in `2bc712a` and inadvertently reverted by `9342ab1` (Step 22's docs commit, which overwrote the file from a stale copy); restored here. The shipped code was never affected — only this document.

**Ordering:** After Step 20, before Step 11. Once Step 21 ships, the tool is functionally complete for the first time (metadata + abstract both working end-to-end) — which is the natural moment to return to the skipped **Tier 3.5** (Steps 13–17), since the employee lives in that UI all day, and to close out the documentation debt this step exposed (see Step 20's stale "Exact change" bullets and its dead server URL).

---

### Step 22 — Adopt the "Huna Aseer" visual identity (design overhaul + Tier 3.5 absorption)
> **Sequencing:** Follows Step 21. Step 21 made the tool functionally complete (metadata + abstract both working); Step 22 is the first **presentation-layer** step — it replaces the ad-hoc V1 UI with a complete, purpose-built visual identity. Branch: `step-22-design-huna-aseer`. Numbered 22 (out of raw sequence, like 18/19/20/21 were) so the branch name stays clean; read it as "the UI overhaul Tier 3.5 was always pointing at."

**Goal:** Replace the current Streamlit UI with the **"Huna Aseer"** design — a hi-fi, RTL, Saudi-heritage identity (warm paper surfaces, bronze/gold chrome, Najdi *sadu* weave accents, IBM Plex Arabic, **light + dark themes**) delivered as a design-reference bundle (`README.md` + `Library Tool - Refined.html` + `brand-refined.css` + `brand-refined.js` + `image-slot.js`) produced in a separate Claude Design session. The bundle is HTML/CSS/vanilla-JS **reference only** — it is re-implemented faithfully in the project's existing Streamlit structure, not copied verbatim.

**Why it matters:** The V1 UI was scaffolding. The real deployment target is library staff on old desktop PCs who catalogue all day — the interface *is* the product for them. A coherent, calm, professional identity (and a working dark theme) is what makes the "reviewer, not data-enterer" shift feel real. This is also the step that presents to the dean.

**This step ABSORBS Tier 3.5 — it does not run alongside it.** Tier 3.5 (Steps 13–17) was written as five small "patch the existing UI" fixes during the design-review pass. The Huna Aseer redesign supersedes that framing: rebuilding the UI wholesale resolves the *visual* half of Tier 3.5, but four of the five items have a **logic/behaviour** component that a visual redesign alone does NOT deliver, and those must be implemented **on top of** the new design in this same step:
- **Step 13 (kill the ghost button):** a Python/`st.empty()` lifecycle bug, not CSS — the redesign gives the right surface, but the empty-container cleanup still has to be done in code.
- **Step 14 (empty-state for un-extracted `null` fields):** the new design's form assumes populated fields (its `FIELDS` array is all mock values); a real "لم يُستخرج" empty-field state must be added in the new design's tokens.
- **Step 15 (copy buttons + "نُسِخ ✓" memory):** ✅ **fully covered** by the design — `copy-btn` + the "تم النسخ ✓" toast are already in `brand-refined.js`. This is the one Tier 3.5 item the redesign closes outright.
- **Step 16 (bilingual abstract textarea):** the design ships a single Arabic `abstract` field; if a thesis has both an Arabic and English abstract, the AR/EN split still needs handling.
- **Step 17 (lock fields on "done" + "process next" as primary):** 🚨 the real silent-data-loss bug — the design's `done` state still shows an editable form with no read-only lock and no "عالج التالي". This is behaviour, not paint, and must be wired in.

**Scope discipline — PRESENTATION LAYER ONLY. No back-end wiring in this step.** The design bundle ships mock data everywhere by design (`FIELDS`, the `RECORDS` array with fake `MIDAD-2026-…` ids, the `setTimeout` fakes). In Step 22 that mock data **stays mock**, clearly marked `TODO: wire in Step 11`. The records **page** is built visually here; connecting it to `get_all_records()`, wiring retry/submit to real endpoints, and driving the duplicate check from a real `title+author` query are all **Step 11** (its own branch, `step-11-records-page`), which also depends on `get_all_records()` being verified. The *only* logic that belongs in Step 22 is pure-UI behaviour: the field-lock (Step 17), the empty-field state (Step 14), the ghost-button cleanup (Step 13), and the AR/EN abstract handling (Step 16) — none of which touch the DB or API.

**What the design bundle already contains (verified against the files):**
- Two views via `data-view` (`catalog` / `records`) + a `subnav` to switch — this is the `st.navigation`/multipage restructure that was previously parked in V2.2 (see below); it has now been designed and moves into this step.
- The full records page: table (newest-first), `rec-summary` strip, `data-search`, status filter chips (all/today/extracted/submitted/failed), `data-export` CSV button, and a genuine `rec-empty` empty state.
- A `rec-modal` record-detail dialog (opens on row click; shows the failed-row error) — an addition beyond the original spec, kept.
- The duplicate-caution `dup-banner` on the **review** screen (not the records page), in the **amber/gold** caution tone (`role="status"`, not `alert`) — correct: it's a caution, not an error.
- The real DB fields exactly (`created_at`, `title`, `author`, `midad_record_id` nullable, `status` ∈ {extracted, submitted, failed}, `error` nullable) — no invented columns.
- Both light and dark themes; `data-theme` + `data-view` persisted to `localStorage`, applied pre-paint to avoid flash.

**Exact change:**
- Re-implement the Huna Aseer design in the existing Streamlit UI layer — components/styles/templates only. Do NOT touch the backend, DB schema, OCR/upload/submit logic, or auth/routing.
- Do NOT rewrite whole files or copy the reference verbatim; adapt it into the project's conventions. Preserve the `data-state` workflow machine and the `data-theme`/`data-view` localStorage behaviour described in the bundle's README.
- Implement the four Tier 3.5 behaviours above (13, 14, 16, 17) on top of the new design. 15 is already covered.
- Keep all mock data as mock, marked for Step 11 — no hardcoded records/ids as constants.
- Do not remove any currently-working feature; this is an upgrade, not a replacement.

**How to test before moving on:**
- Both themes render correctly; toggle persists across reload with no flash.
- Nav switches between "فهرسة جديدة" and "السجلّات"; the existing upload→extract→review→done workflow is unchanged inside "فهرسة جديدة".
- Records page renders the empty state when there are no records, and the table (with mock data) otherwise — newest first, correct status pills.
- **Step 17 specifically:** after "done", fields are read-only and "عالج التالي" is the primary action (the silent-data-loss path is closed).
- **Step 14:** a `null`/un-extracted field shows the "لم يُستخرج" state, not a blank box.
- RTL is intact throughout (logical properties, not hardcoded left/right).

**STATUS: ✅ SHIPPED & MERGED (August 2026 — PR #16 into `v2`).** The Huna Aseer design is implemented end-to-end in `app.py` — presentation layer only, verified via `git diff --name-only`: `config.py`, every `core/*.py` file, and `.streamlit/config.toml` are all **untouched**. The catalog workflow's real extraction pipeline (Ollama + PP-OCRv5, from Steps 20–21) is unaffected — Step 22 restyled it without touching its logic.

- **Visual identity:** both light and dark themes, the subnav ("فهرسة جديدة" / "السجلّات"), the records page (table, summary strip, search, filter chips, CSV export, empty state), and the `rec-modal` detail dialog are all in place, matching the `DesignV2/` reference.
- **Six implementation bugs found post-build and fixed** (topbar vertical alignment on a shared 74px baseline; dark-mode green legibility via a `green_text` token, audited across every green usage including the main `sec-head` heading missed in the first pass; the nav-count badge/underline `::after` collision, split to `::before`/`::after`; upload-slot picker button centering; a coherent filled-slot card across all 3 slots — Streamlit's native file-chip hidden; and the native "Upload" label leak on the browse button).
- **Records-panel scroll fix:** the component self-measures and resizes its iframe (ResizeObserver + an explicit post-render call, content-height-driven so it can shrink on filter/search, not just grow) with a Python-derived height as a same-turn fallback if the browser ever blocks iframe self-resize. The `rec-modal` is anchored to the clicked row's offset rather than centered in the (now tall) iframe viewport. Verified: exactly one scroll context (the Streamlit page), zero inner iframe scrollbar, modal opens beside the clicked row in both themes.
- **Tier 3.5 behaviours — verified against the running app, not just claimed:**
  - **Step 17** (the critical silent-data-loss fix): on `done`, all 7 fields render as **zero editable widgets** (read-only display, not `text_input`/`text_area`), «عالج التالي» is the primary action, «حفظ السجل» is gone. Proven via AppTest against the real rendered element tree.
  - **Step 14** (empty-field state), **Step 15** (copy buttons + persistent "نُسِخ ✓"), **Step 16** (bilingual AR/EN abstract cue): all verified already implemented and working after the redesign.
  - **Step 13** (ghost button): the original fix scoped `st.empty()` too narrowly (only the spinner panel, not its ~10 sibling elements in `_render_upload()`), so stale upload-screen elements could linger under the spinner during the multi-minute blocking extraction call. Hardened by routing all three catalog screens (upload / extracting / review) through one shared `st.empty()` slot, so the extraction run atomically replaces the whole subtree before blocking. Structurally verified via AppTest (zero exceptions across states, both themes); the specific "does a stale button visually flash under the spinner" moment was **not** visually confirmed live (needs the GPU pod + a real multi-minute extraction, which wasn't available this session) — the fix rests on delta-path reasoning, not observation. Flagged as a light follow-up: watch the wait screen once during a real extraction to confirm nothing flashes.
- **Mock data stays mock, but a Step 11 win landed for free:** the records page's mock arrays were refactored out of JS and into Python (`_MOCK_RECORDS` / `_MOCK_CONTENT`, injected as JSON) so Python can derive the panel height from the real row count. This also means Step 11's wiring is a one-line data-source swap (`records, content = _MOCK_RECORDS, _MOCK_CONTENT` → `get_all_records()`), still marked `TODO: wire in Step 11`.
- **Demo-readiness note (not a Step 22 gap):** the records page's mock data is presented as-is for demos — shown honestly as a design preview, not hidden, consistent with the Step 6 honest-UI principle. Midad submission remains scaffolded-but-disabled since V1 (placeholder selectors); copy-to-clipboard is still the real daily path. Neither is a Step 22 regression.

**New follow-ups for the documentation-debt pass (not blockers):**
- `st.components.v1.html` prints a deprecation notice (`st.iframe` is its eventual replacement); still fully functional on the pinned Streamlit version.
- The records component's self-resize depends on the iframe sandbox keeping `allow-same-origin`; if a future Streamlit version drops it, the component silently falls back to the Python-derived height (try/catch-wrapped) — a slightly-too-tall panel, not a broken one.

**Ordering:** After Step 21, before Step 11. Step 22 makes the tool look finished; Step 11 then makes the records page actually work (real data + duplicate detection). Splitting them keeps design and back-end wiring independently revertible.

**Relationship to the old V2.2 note:** the `st.navigation` + thin-sidebar item that was parked under "Deferred to V2.2" is now **partly consumed** by Step 22 (the two-view nav is designed and built here). The remaining V2.2 items (the broader de-decoration pass, and design-token extraction to a separate theme file as prep for a PySide6 port) are themselves largely satisfied or reframed by adopting a full token system in `brand-refined.css` — revisit the V2.2 section after Step 22 lands to prune what's now done.

---

### Step 23 — Local single-account login + account settings page
> **Sequencing:** Follows Step 22. Branch: `step-23-local-auth`. Like Steps 21 and 22, this section is written and committed **before** any code. The visual design comes from a separate Claude Design session (same workflow as Step 22: design bundle → review → hand to Claude Code), so this section deliberately defines **rules, architecture, and constraints only** — no layout, color, or component decisions. Those belong to the design bundle.

**⚠️ This step amends `CLAUDE.md`.** `CLAUDE.md` §2 ("Explicitly Out of Scope — DO NOT BUILD") currently lists *"User authentication / multi-user accounts. Single-user local tool **for now**."* That "for now" marks it as a **scoping decision, not a principle** (unlike DDC, which is "deferred entirely", or cloud APIs, which are "forbidden"). Step 23 revises it deliberately and in the open. `CLAUDE.md` must be updated in the same branch: §2 to remove/qualify the auth exclusion with the reasoning below, and §4 to add the `users` table. **This is the first time a V2 step edits `CLAUDE.md`'s prohibitions — treat that edit with the same diff discipline as any other doc change.**

**Goal:** Add a **local, single-account** login gate plus an account settings page. The login is a front-door lock so the employee's own SQLite records aren't casually opened by whoever sits at the machine — nothing more. Credentials live locally in the same SQLite database; there is no server, no sync, no network involvement.

**Why it matters:** The tool is deployed on a shared library desktop. Today, anyone who opens the app sees every catalogued record. A simple username/password gate restores basic ownership of the employee's own work. It also finally gives the Step 6 topbar chip a real value — that chip was deliberately left as an honest `مستخدم غير مسجّل` placeholder precisely because no login existed yet, with a code comment reserving it for exactly this feature.

**🔒 Honest-security framing (Step 6 principle applies literally here).** This is **a lock on a door, not a safe.** The SQLite file sits unencrypted on disk; anyone with file access to the machine can read everything regardless of the login. The UI must **never** imply the data is encrypted, protected, or secure — no "بياناتك محمية" copy, no shield iconography that overclaims. This constraint binds the design session too, not just the code.

**Locked decisions (agreed before writing this section — do not re-litigate mid-implementation):**
- **One account per device.** Not multi-user. The person who sets up the machine owns it and its records.
- **Therefore `records` is NOT modified.** No `user_id` column, no foreign key, no migration of existing rows. With a single account, every record belongs to it by definition; a column holding one constant value forever would be dead weight and would violate CLAUDE.md §4's explicit *"keep it simple"*. **This also means `save_record()`'s signature does not change, so `eval/run_eval.py` and every other caller are untouched** — an important safety property, since a required new parameter would have broken the eval harness.
- **Password hashing via `hashlib.scrypt`** (Python standard library). No new dependency — this satisfies §9's "pin direct deps" by not adding one at all. **Plaintext storage is forbidden.**
- **First-run creates the account.** No account row in `users` → the app shows account creation (display name, username, password + confirm) → then logs straight in. On every later run, it shows login. No permanent "create account" button, no self-registration.
- **Session lives in `session_state` only.** The employee re-authenticates after a browser refresh. Accepted as a known trade-off: a persistent cookie needs a component/dependency and this is an all-day single-session tool. **Cookie-based persistence is explicitly recorded as a V3 candidate** — see below.
- **The password is never displayed.** Not on the settings page, not anywhere. A correctly-hashed password is mathematically unrecoverable; if any screen could show it, that would prove it was stored reversibly and that anyone opening the DB file could read it. Settings offers **change password** (current + new + confirm), not "show password". This was an explicit correction to the original request and is binding on the design.
- **An admin reset path is MANDATORY, not optional:** `scripts/reset_password.py`, run locally on the machine. Local-only + properly hashed = a forgotten password is **unrecoverable by design**, which would permanently lock a library employee out of their own records. This script must ship *with* the step, not be discovered as a gap after the first incident.

**Scope discipline — what this step does NOT do:** no multi-user accounts, no roles/permissions, no server-side auth, no cookie persistence, no email/SMS recovery, no password-strength policy beyond a sane minimum, no per-record ownership filtering (there is only one owner). Anything beyond a local single-account gate is out of scope; flag it, don't build it.

**Exact change (shape — the design bundle defines appearance, not this section):**
- **`core/database.py`**: add a `users` table — `id`, `username` (unique), `password_hash`, `display_name`, `created_at`. Add the small function set it needs (create the account, fetch it, verify a password, update display name, update password hash). `records` and all its existing functions stay exactly as they are.
- **Auth gate in the app layer**: before the catalog/records views render, resolve one of three states — *no account exists* → account creation; *account exists, not authenticated* → login; *authenticated* → the app as it is today. The existing `data-view` navigation and the whole Step 22 workflow must be unchanged once past the gate.
- **Settings screen**: display name (editable), username (display only), change password. Reachable from the topbar user chip, which becomes interactive.
- **Topbar chip**: the Step 6 honest placeholder `مستخدم غير مسجّل` is replaced by the real signed-in display name. **This is a deliberate revision of a prior decision, and it is now honest to do so** — the chip was a placeholder *because* there was no login; there is one now.
- **`scripts/reset_password.py`**: the local admin reset path described above.
- Do NOT touch: the extraction pipeline (`core/extraction.py`, `core/image_processing.py`), `config.py`'s engine settings, the eval harness, or the records/catalog view logic beyond gating access to them.

**How to test before moving on:**
- Fresh install (empty `users` table) → account creation appears → creating an account logs straight in.
- Restart the app → login screen appears; wrong credentials are rejected with a clear Arabic error; correct credentials get in.
- Refresh mid-session → login is required again (expected, documented — not a bug).
- Settings: display name change persists; **no screen anywhere displays the password**; change-password requires the current password and takes effect on the next login.
- `scripts/reset_password.py` recovers access on a machine whose password was forgotten.
- Inspect the DB: `password_hash` is a real scrypt hash, never plaintext.
- The whole catalog → extract → review → done flow and the records view behave exactly as they did in Step 22 once authenticated.
- `pytest` green; the eval harness still runs untouched (proving `records`/`save_record` really weren't disturbed).

**STATUS: ✅ SHIPPED & MERGED (August 2026 — PR #17 into `v2`).** Local single-account auth is implemented end-to-end — `hashlib.scrypt` hashing in the new `core/auth.py` (pure functions, no I/O, no new dependency), a `users` table created by the same idempotent `init_db()` in `core/database.py`, the first-run account-creation flow that logs straight in, session-only persistence (`session_state`, so a refresh re-authenticates by design), and the mandatory `scripts/reset_password.py` admin reset. Verified as **auth-plus-presentation only** via `git diff --name-only`: `config.py`, `core/extraction.py`, `core/image_processing.py`, `core/midad_automation.py` and `eval/` are all **untouched** — the real extraction pipeline (Ollama + PP-OCRv5, from Steps 20–21) is unaffected, and `records` / `save_record()` are unchanged exactly as the locked decisions required.

- **Browser-verified, not just unit-tested:** login, first-run account setup, the settings dialog (`st.dialog`, both themes), and logout were all confirmed live in a real browser. Password change is verified under AppTest only (40/40) and has **not** yet been confirmed live in-browser — tracked as a small open item, not blocking. `tests/test_auth.py` alone does **NOT** prove the settings-dialog flow, since AppTest cannot interact with `st.dialog`; the dialog itself was confirmed manually in-browser. Full suite green at 160 tests.
- **`design_handoff_accounts/` is reference-only.** Its `auth-refined.js` (the `localStorage` account store and the `"wrong"` password sentinel) and the `.demo-switch` / `[data-demo]` block are demo stand-ins and are **NOT** wired into `app.py`; the live logic is `core/auth.py` + `core/database.py`. The bundle informed layout, tokens and copy only.
- **`CLAUDE.md` amended as the step required:** §2's auth exclusion re-scoped to "multi-user/roles/server-side auth", and the `users` table documented under **§8** (`core/database.py`) rather than §4 — §4 is "Data Fields to Extract" and is unrelated to storage.

**Copy-button debt — Option A fixed and browser-verified; one open item.** (The bug pre-dated Step 23 and was never a Step 23 regression; it is recorded here because it was found and fixed on this branch.) **Real root cause, found while implementing and different from the first diagnosis:** `_copy_button()` called `st.rerun()` from inside its `if st.button(...)` branch. Because every field renders its copy button BEFORE its own `text_input`, that rerun **aborted the script run before any `f_*` widget had been declared**; Streamlit then discarded those widgets' state, so the deferred `_handle_copy()` read `""` — writing an empty string to the clipboard while still showing a success toast. This is also why simply moving `_handle_copy()` later never helped: the abort had already happened, so the values were gone either way. **Option A is now implemented** in `app.py` — the button passes `on_click=_do_copy, args=(key,)`, so the copy resolves in the *same run* as the click, after Streamlit has synced the browser's widget values into `session_state`; `_handle_copy()` survives only to emit the queued toast, since callbacks cannot call `st.toast`. **Verified in a real browser with Playwright (12/12)**, including the decisive case — edit a field, click its copy button immediately with no other interaction, then read the OS clipboard back and confirm it holds the **edited** value — plus an untouched field copying its extracted value. Step 15's «نُسِخ ✓» is unchanged: still persistent across unrelated reruns, and still reverting to «نسخ» once the field is edited. 160 tests green; the records-modal copy buttons were not touched. **OPEN ITEM — callback multiple-invocation, NOT root-caused:** a single click can fire the `on_click` callback several times (observed 10× on `f_author`, 2× on `f_college`, 1× on `f_title` within one session). Harmless *for copying* — every invocation carries the same value, a clipboard write is idempotent, and the toast pops once — but **not** benign in general: if this same `on_click` shape is later reused for a non-idempotent action (saving a record, submitting to Midad), repeated firing would be a real bug. Investigate before the pattern spreads. **Option F remains outstanding and unchanged:** `pyperclip` writes to the clipboard of the machine running Python — correct on localhost, wrong for a central-server deployment, where the durable answer is a frameless `components.v2` button that copies in the browser and reads the live value at click time.

**Ordering:** After Step 22. Placed before Step 11 by preference, **not by dependency** — because records are not scoped per user, Step 11 could equally run first. (An earlier draft of this plan assumed auth *must* precede Step 11 so records could be filtered by `user_id`; the one-account-per-device decision removed that constraint entirely.)

**V3 candidates recorded here so they aren't lost:** cookie-based session persistence (so a refresh doesn't force re-login); multi-user accounts with per-record ownership (would reintroduce `user_id` on `records`); and syncing accounts/records to a university server. None of these are V2 work.

---

### Step 11 — Add a records/history page (tracking + duplicate detection)
**Goal:** Surface the data that `get_all_records()` already stores, completing the "tracking and analysis" goal from CLAUDE.md and enabling duplicate detection.

**Why it matters:** Right now nothing calls `get_all_records()`. Staff can't see today's work, retry a failed item, or export anything. Duplicate detection (same title+author already entered) is a real risk over a summer of shuffled stacks.

**Risk note (if skipped):** Not a failure risk — it's a missing capability. But without duplicate detection, the same thesis can be catalogued twice when stacks get mixed, creating messy records in Midad that are hard to clean up later.

**Exact change:**
- Add a second Streamlit view/page: a table of processed records (`st.dataframe`) with newest first, status, timestamp, and Midad id.
- Add CSV export.
- Add a duplicate check that warns (in the review screen) if a record with the same title+author already exists. *(This line originally ended "— consistent with the duplicate-handling note already in CLAUDE.md §9." There is no such note: §9 is "Coding Standards", and neither `CLAUDE.md` nor `README.md` mentions duplicate handling anywhere. The dangling citation is removed rather than left pointing at nothing; the rule that actually shipped is defined in the STATUS block below.)*
- Reuse existing `database.get_all_records()`; add a query helper if needed.

**How to test before moving on:**
- Process a couple of items, open the history page, confirm they appear newest-first with correct fields.
- Export CSV and confirm it opens correctly with Arabic intact.
- Re-enter a duplicate title+author and confirm the warning appears.

**STATUS: ✅ SHIPPED & MERGED (August 2026 — PR #18 into `v2`).** The records page runs on real data end-to-end, CSV export works, and duplicate detection is live. Branch: `step-11-records-page`. Verified in a REAL browser (Playwright + Chromium, 22/22 checks) as well as by unit tests (205 green, +45 new) — the browser pass was not a formality here: it is what caught the theme-toggle bug below, which the test suite could not see. Scope verified via `git diff --name-only`: only `app.py` and four new files (`core/duplicates.py`, `core/records_export.py`, and their tests) changed. `config.py`, `core/extraction.py`, `core/image_processing.py`, `core/midad_automation.py`, `core/database.py`, `core/auth.py` and `eval/` are all **untouched** — no schema change, `save_record()`'s signature unchanged, the eval harness undisturbed — and the real `data/library.db` was never written to (every browser run used a copy).

- **Records view on real data.** Every row comes from `database.get_all_records()`, newest-first, with its status pill, an Arabic-formatted timestamp (`اليوم`/`أمس` plus a clock time, otherwise day + month + year in Arabic-Indic digits) and the Midad id — rendered honestly as `—` on every current record, because nothing has ever been submitted. The nav count badge, summary strip, search, filter chips, row-click detail modal and the designed empty state all read the same rows, loaded **once per run** in `main()` so the consumers cannot disagree with one another. Step 22's "Huna Aseer" design is intact in both light and dark themes, RTL throughout. **One divergence from "Exact change" above, recorded deliberately:** the table is *not* `st.dataframe`. Step 22 had already built the records panel as a self-contained `st.components.v1.html` component, so Step 11 swapped its data source instead of discarding that design. `get_all_records()` was reused exactly as-is — no query helper was needed.

- **CSV export.** Thirteen Arabic-headed columns, including all 7 bibliographic fields (`CLAUDE.md` gives the log's purpose as "tracking and analysis", which the status columns alone would not support). Built in Python (`core/records_export.py` — pure and unit-tested) and handed to the component as finished text, so exactly one implementation of the encoding rules exists. **The encoding is the load-bearing part:** UTF-8 **with a BOM** (`EF BB BF`) and **CRLF** line endings, because Excel does not sniff UTF-8 — given a CSV with no BOM it decodes using the machine's legacy ANSI code page and every Arabic title arrives as mojibake. That failure mode is worse than a corrupt file, because it looks like the tool produced garbage rather than like a file being read wrongly. The separator stays a plain comma (the Arabic (Saudi Arabia) Windows locale uses comma as its list separator, so no `sep=` preamble — which would appear as a junk row in every non-Excel reader). Quoting comes from the standard-library `csv` module, which is necessary rather than precautionary: real titles in this database contain newlines, and an abstract is a full transcribed page containing commas and quotation marks. Verified by opening the downloaded file in real Microsoft Excel, not only by asserting on the string. **The export deliberately covers ALL records, ignoring any active filter or search** — a decision, not an oversight; the button's tooltip says so («يُصدّر جميع السجلات كاملةً — لا يتأثر بالبحث أو المرشِّحات»).

- **Duplicate detection — the measurement changed the rule (the same lesson as Step 19).** "Exact change" above words this as "the same title+author", but a literal comparison is the wrong tool for *this* input: the two strings being compared were never typed twice by a human — they are two independent AI transcriptions of the same printed page, and the model does not produce identical characters twice. Measured against the live database, where records 7 and 8 are records 5 and 6 re-photographed and re-extracted:
  - **5 ↔ 7** — title 1.0000, author 1.0000. A literal match catches it.
  - **6 ↔ 8** — title **0.9962**, author 1.0000. A literal match **misses it**. The pair differs by a single dropped character in the English half of the bilingual title (`Saudi Arabia` → `Saudi Arbia`); the Arabic half is identical in both records.
  - **Closest non-duplicate pair** — title 0.3442, author 0.7297.

  So the rule as originally written would have missed half the real duplicates in the real data. What shipped (`core/duplicates.py` — pure, unit-tested): Arabic normalization (alef / teh-marbuta / alef-maksura folding, diacritics and tatweel stripped, Arabic-Indic and Persian digits unified, punctuation and line breaks flattened, Latin casefolded), then fuzzy similarity requiring **≥ 0.90 on BOTH title AND author**. With true duplicates at ≥ 0.996 and the nearest unrelated pair at 0.344, the threshold sits in a wide gap — this is not a delicate tuning decision, and anything from roughly 0.4 to 0.99 gives the same answers on this data. **The two fields are ANDed deliberately:** the closest non-duplicate pair scores **0.73 on author alone** (two long Arabic names sharing several components), so a title-only or author-only rule would raise false alarms that the combined rule does not. It remains a CAUTION and never a block — amber banner, `role="status"`, saving stays enabled, and the Stage 4 human gate still decides.

- **🐛 The theme-toggle bug — found in a browser, invisible to AppTest.** The duplicate banner rendered correctly on arrival and then **silently vanished the moment the operator switched theme**. Root cause: the top bar's theme toggle (and the sub-nav) call `st.rerun()` from inside their click branch, which ends the run **before any `f_*` widget has been declared**. Streamlit then discards those widgets' state, so on the very next run every `f_*` key reads as an empty string for the whole render — and the duplicate check concluded "no duplicates". **A warning that disappears is worse than no warning at all, because its absence reads as "checked, all clear."** Fixed by mirroring title and author into plain, non-widget session keys (which are not subject to that cleanup), seeded by `_enter_review()` and kept current by an `on_change` callback that — like the Step 23 copy fix — runs after Streamlit has synced the browser's value into `session_state`. **AppTest could not have caught this:** it requires a real click on the real toggle followed by a real re-render.
  - **This is the same `st.rerun()` footgun as the Step 23 copy bug, which makes it a recurring pattern worth naming here:** *calling `st.rerun()` from inside a click branch aborts the run before the later widgets are declared, and anything that reads those widgets' values on the following run sees empty strings.* Step 23 hit it on a **write** (the clipboard received `""`); Step 11 hit it on a **read** (the check received `""`). Treat any code that reads an `f_*` value during a render as exposed until proven otherwise, and confirm it in a browser rather than in AppTest.
  - Checked during the investigation and worth recording as a **non-issue**: this does *not* cause silent data loss on save. Toggling theme mid-review and then saving stores the correct values, because the browser re-sends widget values with the operator's next interaction. Only a mid-render read sees the gap.

- **Fake actions disabled (Step 6's honest-UI principle).** The records modal's «إرسال إلى Midad» and the failed-row «إعادة المحاولة» were mock behaviour inherited from Step 22: they mutated the component's JS array only, flipping a row to «مُرسَل» and inventing a `MIDAD-2026-04xxx` id. Harmless over mock rows; over real records it is fabricated state in a log the library depends on. Both are now rendered **disabled**, carrying the same «الإرسال التلقائي معطّل مؤقتًا…» explanation the review screen already gives (Midad automation stays scaffolded-but-disabled until Step 12), plus an honest one for retry — which is not merely deferred but **unimplementable**, since the item's photos are not stored and there is therefore nothing to retry from. Step 22's design is preserved: both buttons stay exactly where they were, with a `:disabled` style added inside the component (the iframe is its own document and does not inherit the main app's `:disabled` rule).

- **Two fixes that only real data exposed.** (a) Bilingual titles are stored multi-line (Arabic title, subtitle, English title); collapsed into a single table cell, the RTL ellipsis landed mid-English and rows read «…tudy». The cell now shows the title's first line, while the tooltip, the detail modal and the CSV all still carry the whole title. (b) The banner read «يطابق ٢ سجلات», which is broken Arabic — a counted noun takes the DUAL for 2 — so it now reads «سجلَّين», with the 3–10 plural and the 11-and-above singular-accusative forms handled too.

- **All mock data removed.** `_MOCK_RECORDS` and `_MOCK_CONTENT` (~90 lines of fabricated Arabic records), the `SHOW_DUP` demo toggle («محاكاة تنبيه التكرار (عرض تجريبي — يُربط في الخطوة ١١)»), the `MOCK_RECORD_COUNT` constant, and every "TODO: wire in Step 11" marker Step 22 left behind are all gone.

- **Small hardening done in passing — a precaution, not a fix for anything observed.** Since the component's payload is now real operator-edited free text rather than curated mock strings: JSON embedded in the inline `<script>` escapes `</` so a literal `</script>` could not break out of the element, and placeholder substitution became a single regex pass instead of chained `.replace()` calls, which were order-dependent. Neither case has ever occurred in this database; both are simply cheap to rule out.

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

## DEFERRED TO V2.2 — Design & Color Overhaul (separate future pass)

The following items came out of the same design review pass as Tier 3.5, but each needs a bigger, dedicated design/decision session of its own — they are **not** part of the current V2 plan. They're recorded here so they aren't lost, to be picked up as a self-contained **V2.2** effort once the current V2 (including Tier 3.5) is stable.

- **De-decoration pass** — revisit the diagonal-stripe dropzone pattern, gradient/shadow CTAs, the numbered step/field badges, and specifically the low-contrast secondary text color (`#9AA098` on `#F6F4EE`, which is also an accessibility concern, not just a taste one). Decide what to flatten/remove vs. keep, with the contrast issue prioritized first.
- **`st.navigation` + thin sidebar** — restructure into a multipage app ("جديد" for the current pipeline, "السجلات" for the future Step 11 history page, room for future settings/login). This is a moderate-to-large structural change that touches `session_state`, the current `upload`/`review`/`done` state machine, and the blocking extraction loop — it needs its own careful pass and should happen *after* the smaller Tier 3.5 polish lands, not before.
- **Design-tokens extraction** — pull the `:root` CSS variables (colors, spacing, fonts) out of the inline `<style>` block in `app.py` into a separate theme module. Explicitly sequenced as the **last step of V2.2**, after the de-decoration/color decisions above have stabilized — extracting tokens before the colors are final would mean redoing it. This also preps for the eventual PySide6 desktop port (`CLAUDE.md` §11), which is a real near-future need since library staff can't be expected to run a terminal.

A couple of other reviewed items (a duplicate file-chip cleanup, and a skeleton-vs-staged-progress redesign of the waiting screen) were discussed and **dropped entirely** — not part of V2 or V2.2.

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
