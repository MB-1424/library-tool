# CLAUDE_V3.md — Library Tool V3 · Plan of record

Doc set revision: r3 · 2026-10-19 · Now: S-36 (Planned) · Next: S-04
Rules: CLAUDE.md (auto-loaded) · Full records: CLAUDE_V3_HISTORY.md · Frozen: CLAUDE_V2.md, CLAUDE_V1.md

## §0 How to use this file

- Read order at every step kickoff: this whole file, in pages (Read with offset and limit) until the line
  "END OF CLAUDE_V3.md"; then the current step in §9 and every ID it cites. Quote the header line and confirm the END
  line in your report. Before challenging a decision, read its HISTORY record and name the trigger that fired (R-08).
- What binds: R-02. §4 describes the target architecture; a step that builds a part replaces target text with current
  truth (CLAUDE.md §5 item 10). Values marked † are starting points to be re-measured.
- How work flows: the owner plans in a claude.ai chat (the planning chat), which writes each prompt; Claude Code (on an
  Opus model: owner rule) does the work and reports; the owner reviews, commits in VS Code and merges on GitHub.
  Per step, on its own branch (one step branch open at a time; before the first prompt the owner creates it: VS Code →
  Fetch → "Git: Create Branch From..." → `origin/v3` → the §6 branch name): (1) a spec round if the step has no full §9
  spec: prompt "now S-NN: write the spec"; Claude Code reconciles (CLAUDE.md §5 item 0), drafts the spec from the §6
  outline, the prompt's goal and decided items, and every HISTORY ledger row whose V3 home names the step or the §4 part
  it builds (grep HISTORY for the step ID and those § numbers; each row is cited under Decided, Open for proposal, or Out
  of scope with a reason), fills Touches, Rollback and Stop conditions from the code, sets the step Planned and stops; the owner commits
  the spec. (2) A build round: prompt "now S-NN: build"; Claude Code implements, writes the STATUS and stops; the owner
  commits and merges.
- The planning chat never edits these docs. It trusts only the revision, Now and Next from Claude Code's latest report
  and text Claude Code quoted; otherwise it asks Claude Code to quote the block. The owner replaces the copies in the
  claude.ai Project when S-02 merges (removing the old V1 `CLAUDE.md` and the CLAUDE_V2 copies) and at each phase exit.
- Canonical prompt (V2 format approved by the owner; the revision check is new, I-02): (1) "Read CLAUDE.md and
  CLAUDE_V3.md fully — expect r<N>; now S-<NN>" plus one clause on what is new; (2) branch and its state; (3) one-line
  scope; (4) numbered points; (5) "Show me:" bullets: the standard report (CLAUDE.md §6) plus step-specific items;
  (6) "Stop there. Do NOT commit — I commit manually via VS Code." Cite rule IDs instead of restating rules. No
  `=== … ===` sections or "HOW TO READ THIS PROMPT" block; suggest, don't dictate the implementation.
- Bootstrap opener (S-01, and S-02 until its session has copied the drafts; later S-02 prompts use the canonical prompt
  with "expect r2"): "The V3 docs are not in the repo yet. Read
  <drafts>/CLAUDE.md and <drafts>/CLAUDE_V3.md fully — expect r1; now S-NN. The drafts' rules govern this step; the
  auto-loaded repo CLAUDE.md is the V1 spec and, by the owner's instruction, is not binding (D-11 proposes retiring
  it)." <drafts> is a folder outside the repo; approve Claude Code's request to read it.
- Owner bootstrap checklist: (1) stop the RunPod pod (I-19); (2) save exactly the three drafts (CLAUDE.md, CLAUDE_V3.md,
  CLAUDE_V3_HISTORY.md) to a folder <drafts> outside the repo (Finder: hold Option, right-click the folder → "Copy ... as
  Pathname"; give that path to the planning chat); (3) in VS Code check out `v2` and Pull, then run the S-01 prompt;
  (4) answer I-01; to merge a chosen loose end: GitHub → Pull requests → New → base `v2` (not the default branch) →
  merge; then Pull on `v2` and run the short S-01 follow-up prompt (it re-runs AC-2, re-takes the AC-1 line counts and
  SHA-256s of CLAUDE.md and CLAUDE_V2.md, and confirms HEAD); (5) with `v2`
  checked out, up to date and at the chosen commit: Command Palette → "Git: Create Tag" `v2-final` → "Git: Push Tags"
  (it tags HEAD only; if the chosen commit is not HEAD, ask the planning chat first); (6) on GitHub: branch menu → Tags →
  `v2-final` → create branch `v3`; Settings → Default branch → `v3`; (7) answer I-16, then I-02; (8) VS Code: Fetch →
  "Git: Create Branch From..." `origin/v3` → `v3-step-02-bootstrap`; run the S-02 prompt (it carries the S-01 facts and
  the I-01, I-16 and I-02 answers); (9) commit, publish, open the PR into `v3`, merge, check out `v3`, Pull; refresh the
  Project copies.
- Naming (accepted, I-02, 2026-10-16): integration branch `v3`; step branches `v3-step-NN-slug`; commits `docs(v3-sNN): ...`,
  `feat(v3-sNN): ...`, `fix(v3-sNN): ...`, `test(v3-sNN): ...` (short plain titles, bullet bodies, whole files, one topic
  per commit); PR title "V3 S-NN — Title"; body: Goal / Changes (N files) / Results / Scope / Refs (Implements S-NN · D-..
  · closes I-..). Claude Code supplies the commit list and the PR text in its report (CLAUDE.md §6).
- Templates: Appendix A (step spec, STATUS, measurement pre-registration). Decision-record template: HISTORY header.

## §1 Mission, users, success

1.1 Mission. Library staff photograph a thesis or book (cover, title page, abstract pages) with a phone. The tool
extracts seven bibliographic fields plus a helper `language`; a librarian reviews and approves every value (R-13);
the record is saved locally and its values are copied into the library system Midad. Goal set by the owner: about
5 minutes of typing per item becomes a short review, and 20–30 theses per person per day instead of at most 10.

1.2 Users and environment. Non-technical library staff on old Windows 10/11 office PCs (no GPU, no terminal), using
Chrome or Edge (expected; versions unverified until S-06); Arabic UI. Development on the owner's MacBook Air M1 (8 GB).
Deployment model decided at S-24 (D-26). The owner plans and Claude Code writes all code; the owner cannot judge backend
code line by line, so mechanical gates (tests, CI, evidence tags, independent reviews) carry that weight.

1.3 Success criteria. The owner sets the pilot numbers before P3 (I-11). Proposed shape:

| Measure | Target | Measured by |
|---|---|---|
| Hands-on minutes per item | owner sets (I-11) | upload to last copy: timing telemetry; photo to Midad saved: stopwatch in the pilot |
| Items per person per day | owner goal 20–30 | pilot (S-34) |
| Extraction wall-clock p95 | ≤ 120 s (proposed) | attempt log |
| Field and abstract accuracy floors | from the S-15 decision record | eval (§3) |
| Items extracted without a manual retry | ≥ 97% (proposed) | attempt log |
| Tracebacks shown, duplicate paid calls, lost records | 0 | tests and attempt log |

1.4 Pilot-minimum features: login; upload by role; extract; honest wait with cancel; review with null states, flags and
large source photos; per-field copy; save; edit a saved record; records list with search and CSV export; operator health
and usage view; automatic backups. Anything more needs a decision record.

1.5 Not now [reopen trigger]:
- Midad automation or any Midad connector [Midad access, I-14]; export stays a module boundary (§4.3).
- Batch or queue UI [the pilot shows waiting is a top cost]. Multi-user roles and an admin UI [I-07].
- A second model provider or fallback routing [D-02 trigger]. Streaming, SSE or WebSocket progress [polling inadequate].
- OpenAI Batch, Flex, background mode, fine-tuning, file search [a measured need and a retention review].
- Installer, code signing, auto-update, desktop shell [S-24 decided and IT has answered]. A native mobile app, offline
  or PWA mode [the capture path chosen in S-24 needs it].
- Field crops, bounding boxes, crop-and-rerun, post-correction [measurement shows a specific need].
- PDF lookup, RAG search, server sync [after the pilot, I-18]. External observability stacks [local logs insufficient].
- ORM, Alembic, Celery, RQ, Redis, Huey [a second server process or another database is decided].
- Visual polish beyond porting the Huna Aseer design [after the pilot]. An i18n framework or English UI [a second customer].
- Toolchain upgrades inside feature steps [a dedicated upgrade step].
- Never: the OpenAI Evals platform (read-only from 2026-10-31), reusable prompts and Agent Builder (all three shut down
  2026-11-30); model-reported confidence as a trust signal; agent frameworks (the pipeline is plain sequential code); classification
  (DDC) and barcodes; calendar conversion or normalization of stored values (R-17).

## §2 Field contract

Version: field-contract@v0 (V2's binding rules plus the open questions in I-04). It becomes @v1 when I-04 is answered,
before S-11 writes prompts and before S-12 repairs the ground truth. After v1 a change needs a new version, a
ground-truth update and re-scoring of stored runs; new model runs only if the extraction output changes.

| Key | Definition (binding) | Source | Format and null policy | Open in I-04 |
|---|---|---|---|---|
| title | The title exactly as printed, original script. Extracted in three parts: `title_main`, `title_subtitle`, `title_parallel` (the same title in another language). Code composes `title` by the title rule (D-14); `title_parallel` is always kept and shown to the reviewer. | cover, title page | text; null if not visible; required to save | which parts form `title` and how they are joined (proposed: main + subtitle, newline-joined) |
| author | The student's name as printed under «إعداد» or its equivalent, original script. Never the label words; never a cited or studied author. | cover, title page | text; null if absent; required to save | name spacing; degree suffixes such as "MSc" |
| supervisor | The supervisor's name as printed under «إشراف», original script. | cover, title page | text; null if absent (books) | keep academic rank as printed; several supervisors (plausible, unverified): proposed all names in printed order, one per line |
| year | The year exactly as printed, in any script and format (both calendars if both are printed), trimmed. Never converted or coerced to a number. | usually the cover bottom; title page | text; null if absent | — |
| college | As printed, never translated. | cover, title page | text; null if absent | required or optional; Arabic or English name on English theses |
| department | As printed (below the college), never translated. | cover, title page | text; null if absent | as for college |
| abstract | The full abstract page or pages transcribed verbatim, top to bottom: header block, body, keywords, in the original language(s). Never translated, summarised, shortened or corrected. One transcription per page, joined in page-index order (abstract_page 0, then 1) with a blank line. Shown only when every page succeeded. | abstract pages | text; empty or null when no abstract page was given | maximum pages (V2: 1–2); order of bilingual pages; keep a student ID line printed in the header |
| language | Helper derived in code from `title_main`, never asked of the model: letters only; Arabic only → arabic; Latin only → english; both scripts ≥ 15% of letters → mixed; no letters → null (V2 rule, ported; exact computation confirmed in S-05). | derived | arabic, english, mixed or null | rule change; whether the field is still needed (its only consumer is the disabled Midad template choice) |

General rules: not visible means null, never a guess; values are stored exactly as returned or typed (R-17); a label
word inside a value is an error that code flags; the model is told to use only what is printed on the pages.

Inputs per item, by role, never by position: `cover` (required), `title_page` (optional, strongly recommended),
`abstract_page` 0–2 (maximum per I-04). Accepted: JPEG (including MPO), PNG, WEBP, HEIC/HEIF, detected by content, never
by extension (iPhone HEIC files are often named .jpg). One config source drives the UI hints and the API limits.

Save rules: title and author are required (whitespace only counts as empty; I-04 may add fields); other fields may be
null and are shown in an honest null state. Duplicates warn and never block: fuzzy similarity ≥ 0.90 on both title AND
author (measured on V2's real rows; re-measure on V3 data, I-10). Duplicate matching uses V2's own normalizer (ported in
S-08), which deliberately differs from the scoring normalization of §3.2.

## §3 Measurement

3.1 Dataset. `eval/item01`–`item15` is the dev set: books, master's and PhD theses, Arabic and English; 49 phone photos
as recorded (HEIC files named .jpg, up to 4536×8064 px); abstract pages on items 01–12, none on 13–15; two-page abstracts
on 01, 05, 06, 08, 09, 12 (01, 06, 08, 09 bilingual). This structure accounts for 48 photos; VC-19 settles the
difference (possibly a second abstract image of item10).
- ds@v1 = eval/ at `v2-final`. Known defects: item01's college reference is wrong; the references of 01, 06, 08, 09
  hold one language of a two-language abstract; conventions unsettled (name spacing, degree suffixes, Arabic or
  English college and department names, letter case). The abstract references were transcribed with an AI assistant
  and never fully proofread against the images.
- ds@v2 = repaired per field-contract@v1 in S-12: defects fixed; title stored in its three parts; abstract references
  stored per page (`abstract_pages: [{index, lang, text}]`); every abstract page proofread by a person against its
  image (who and when recorded); a model output never becomes ground truth unchecked. `eval/manifest.json` records the
  dataset version and the SHA-256 of every image and `expected.json`; the runner refuses a mismatch.
- Adjudication (pre-registered): after the S-15 runs and before the decision is computed, every reference span where
  all candidates and V2 agree with each other but not with the reference is checked against the image; corrections
  are released as ds@v2.1 and every stored run is re-scored without new calls.
- Holdout (S-13, I-35): 10–15 new items photographed by library staff on their own phones; kept in a gitignored
  `eval/holdout/` and the owner's backups until I-13 allows committing (R-10); scored once, at S-15 if ready, otherwise
  at S-30; S-14 never reads it; never used for tuning.

3.2 Metrics. Each has a version; numbers from different versions are never compared.
- L1 normalization (scoring only): NFD; drop combining marks except shadda; hamza and madda dropped only on an alef
  (أ إ آ → ا), kept on ؤ and ئ; NFC; whitespace collapsed. L2 (abstract only): ى → ي and ة → ه.
- `field_strict@v1`: exact match after L1. `field_lenient@v1`: strict plus field folds (tatweel, dash forms, digit
  script, punctuation, letter case). Both are reported per field.
- `abstract_acc@v1`: accuracy = 1 − CER on L1+L2 text, clamped to [0, 1]; V2's metric code ported unchanged (empty-text
  semantics confirmed in S-05). "Pooled" = total edits over total reference characters.
- `longest_deletion_run@v1`: the longest run of consecutive reference words deleted in a word-level Levenshtein alignment
  (substitutions do not count); it detects dropped lines. `word_recall@v1` (diagnostic): share of reference word tokens
  (after L1+L2, whitespace split, as a multiset) present in the output; a single character error makes a word "missing",
  so it is reported against the V2 baseline, never gated on an absolute number.
- `edit_burden@v1` (primary): sum over the seven fields of Levenshtein(L1(expected), L1(actual)) = characters the
  librarian must change per item; reported in total and split into metadata and abstract, and also without L1 as a
  diagnostic.
- Critical errors: wrong digits in `year`; a value where the truth is null; a label word inside a value.
- Reliability: item-run outcomes by code; retries used. Stability: per-field agreement across repeats; per-item
  abstract spread. Latency p50/p95 per item and per call. Cost per item; tokens by type.

3.3 Baseline on the same ruler. V2's committed outputs (`eval/item*/actual/ocr.json`, July 2026; PP-OCRv5 abstracts,
which were deterministic) are re-scored on ds@v2: B_abs (pooled); B_abs_ar over the Arabic pages whose V2 text can be
recovered per page (VC-35), otherwise over the single-language Arabic items 02, 03, 04, 10; B_meta. Caveat: in that July
run metadata came back empty on item07 and all null on items 03 and 12, so B_meta uses only items with valid V2 metadata,
B_abs only pages with a V2 output (VC-35 checks which have one), and candidates are compared on the same subsets. V2
headline, history only: abstract accuracy 94.9% mean on single-language items (ds@v1, one run, 2026-09-01).

3.4 Decision rule (shape). The owner fixes the numbers, the tie-break and the pre-registration checklist (A.3) in the
S-15 spec before any run (I-06).
- Prompts v1 and schemas v1 are developed with measured iterations and frozen in S-14, before any decision run.
- Screen: {Luna: effort none, low, medium; Sol: low, medium} × 1 run on all 15 items. Per model, select the lowest
  effort that passes G-R, G-L and G-C on the screen and whose mean edit burden is within the noise margin of that
  model's best screen result.
- Confirm: 3 new runs of each selected configuration; screen runs are reported, not counted. Item-runs execute in a
  randomised interleaved order (item × configuration × repeat; seed recorded).
- Accounting: model-attributable outcomes (schema_invalid, empty, incomplete_tokens, refused, filtered, suspect, an image
  rejection) count toward G-R. Infrastructure outcomes (timeout, unreachable, 408, 409, 5xx, rate-limit 429) are
  reported and the item-run is repeated once. A billing, quota or configuration code (401, 403, 404, any other 400 or
  422) aborts the run and nothing from it is scored. Before each run the owner confirms in the dashboard that the
  remaining hard-limit headroom is at least twice the run's expected cost and that the key expires in more than 14 days.
- Gates, all required (15 items × 3 runs = 45 item-runs per model):
  - G-R: ≥ 44/45 item-runs succeed within the retry policy; no unhandled exception; no untyped failure.
  - G-A: pooled `abstract_acc@v1` ≥ max(92.0%, B_abs − 2.0 points); Arabic pages ≥ B_abs_ar − 2.0 points; no
    catastrophic page-run: accuracy < 50%, translated, summarised, looped, empty while a page exists, or
    `longest_deletion_run@v1` ≥ 8 words (about one line).
  - G-M: pooled lenient ≥ max(80%, B_meta) on the same subset; wrong-digit years ≤ 1/45 item-runs; invented values
    ≤ 1/45 item-runs.
  - G-L: item wall-clock p95 ≤ 120 s. G-C: mean cost ≤ $0.15 per item.
  - A failure of G-R, G-L or G-C alone is re-measured once before it counts.
- Selection: both pass → the lower mean edit burden wins if the gap exceeds the noise margin, max(2 × standard error of
  the paired per-item differences, 5% of the lower burden); within the margin the owner's tie-break applies (proposed:
  fewer critical errors, then fewer model-attributable failures, then the lower point estimate unless its mean cost per
  item exceeds an owner-set cap). One passes → that one. None → the tuning round (S-16); a failure traced to prompt text
  returns once to S-14 (new prompt version, full re-run); then the owner applies the exit path recorded before S-15
  (D-02). The bar is never lowered silently.
- Different models per component are adopted only if the owner allowed it (I-06), each component's winner passes that
  component's gates, and the split lowers total edit burden by more than the margin.
- The 2-point margin trades a little abstract accuracy for removing V2's whole server failure class; the owner accepts
  it explicitly (I-06).
- Holdout: scored once with each selected configuration, at S-15 if ready; otherwise the decision is provisional until
  the holdout check in S-30. Holdout edit burden worse than dev by more than the noise margin triggers D-25.
- Expected (unverified) cost by OpenAI's prices and an estimated per-item token use: about $7 for S-14 and S-15
  together (Sol dominates), about $9 with the S-04 spike; budget $15; more if S-16 runs.

3.5 Run records. Every run has a run id. `eval/runs/<run_id>/` holds the settings fingerprint (§8), scores, usage and
timings; raw responses go to its gitignored `raw/` folder until I-13 allows committing them (R-10) and are kept in the
owner's backups. Raw outputs are never overwritten. Reports state n and denominators and name every
failed item.

3.6 Production quality signals.
- Every provider call stores its part of the fingerprint (§8) in `provider_calls`; the job stores the rest (§4.8).
- Correction telemetry: on every save, per field, whether the librarian changed the value and the edit distance between
  the extracted and approved values (abstract: 1 − CER); a correction report per field and week (S-29).
- Drift canary: the 5 fixed dev items, 1 run, monthly and after any OpenAI changelog or deprecation entry for a model in
  use; scored on mean edit burden and pooled abstract accuracy. Band: the decision-run mean on those items ±
  max(3 × standard error of their run-to-run differences, 10%). Alert on two consecutive canaries outside the band, or
  on any critical error not seen in the decision runs. It runs where the key lives, never in CI (I-20). Until the S-30
  script exists, the S-12 runner scores the 5 canary items after any changelog or deprecation entry for the chosen
  model; the owner watches the changelog from S-15 on.

## §4 Architecture (target state; becomes current truth as steps land)

4.1 Shape. One Python process (FastAPI on uvicorn) serves `/api` and the built single-page app on one origin; no CORS.
An in-process worker runs extraction jobs. SQLite lives in DATA_DIR on local disk. The OpenAI Responses API is the only
external service. Bind address, public origin, HTTPS, data directory, account mode, proxy and secrets are configuration,
never code forks; this keeps both deployment options open (D-26). One instance per DATA_DIR: before migrations the
process takes an exclusive lock file in DATA_DIR and exits with a clear message if it is held.
- Development: backend on 127.0.0.1:8000; Vite dev server on 127.0.0.1:5173 proxying `/api`; 127.0.0.1 is the one
  canonical host. Production-like local run: FastAPI serves `frontend/dist` on 127.0.0.1:8000; all E2E runs use it.

4.2 Repo layout on the v3 line:
```
CLAUDE.md  CLAUDE_V3.md  CLAUDE_V3_HISTORY.md  CLAUDE_V1.md  CLAUDE_V2.md (frozen)  README.md
backend/   pyproject + lock, .env.example; libtool/{main, settings, api, domain, extraction, provider, images,
           jobs, records, auth, db, observability}; evals/; scripts/; spikes/; tests/{unit, integration, fakes}
frontend/  Vite app: src/{app, features/{auth, catalog, records, settings}, components, api, lib, copy, styles}; e2e/
eval/      dataset item01–15 (images, expected.json, V2 actual/) + manifest.json + runs/<run_id>/; holdout/ (gitignored, R-10)
tools/     check_docs.py (doc lint) and other repo tooling
.github/workflows/   .claude/settings.json
V2 runtime: app.py, config.py, core/, prompts/, scripts/, tests/, eval/*.py, static/, .streamlit/, DesignV2/,
design_handoff_accounts/, requirements.txt and the root leftovers where present (_step20_connectivity.py,
_step20_spotcheck.py, Modelfile, start_services.sh; VC-21): frozen reference until S-31 removes it (history stays at v2-final).
```
Pytest is scoped to `backend/`, so V2's root `tests/` never runs in V3 suites; the doc lint runs as its own CI step.

4.3 Backend modules.

| Module | Owns | Must not |
|---|---|---|
| settings | every tunable; startup validation (R-23) | let values be hard-coded elsewhere |
| api | HTTP shape, session dependency, idempotency headers, error envelope | hold business logic or call the provider |
| extraction | one item: calls, validators, title composition, result | know HTTP or the database (the eval imports it, R-22) |
| provider | one OpenAI call → typed outcome; usage and request ids; retry policy; dated price table | interpret domain meaning |
| images | sniff → decode → orient → normalize → thumbnail → store; limits | trust file extensions or MIME types |
| jobs | job states, claiming, heartbeat, deadlines, cancel, restart recovery, retention purge | call the provider outside the worker |
| records | save, edit with revisions, search, duplicates, CSV export, correction telemetry | change `extracted_json` after creation |
| auth | accounts, sessions, CSRF, throttling, password hashing | expose password hashes |
| db | connections, PRAGMAs, migrations, backups, instance lock | run on a network share |
| observability | request ids, JSON logs, redaction, attempt-log writer | log image bytes, abstract text, names, passwords or keys |

Export is its own boundary (CSV now; Midad or MARC later), so the long-term idea of one extraction-and-review platform
with a per-library export stays possible.

4.4 Extraction pipeline.
- Roles are validated before a job is accepted (ITEM_INCOMPLETE).
- Image normalization per slot (pure functions; parameters in settings; blocking work off the event loop, R-32):
  1. Detect by content: JPEG, MPO, PNG, WEBP, and HEIF through the decoder of D-28; anything else is rejected. Pixel
     limits are checked at open, before decoding (about 64 MP†); the decoder's own security limits stay on. Decoding
     has an await timeout; a breach is logged (a running thread cannot be stopped).
  2. Request body cap at the API.
  3. Apply EXIF orientation, then strip all metadata (EXIF, GPS, XMP). Convert to 8-bit RGB (alpha flattened on white).
  4. Resize the long edge, never enlarging: cover 2048 px†, title page 2048 px†, abstract page 3072 px†. Assert
     ceil(w/32) × ceil(h/32) ≤ 30,000 (OpenAI rejects larger patch-based images instead of resizing them).
  5. No enhancement by default; CLAHE or sharpening only as a measured A/B option (V2: it cost OCR accuracy).
  6. Encode JPEG (quality 85–90†); keep the normalized file and a thumbnail of about 480 px; delete the original after
     success, keeping its SHA-256, format, byte size and dimensions.
- Calls per item (D-13), run concurrently:
  - Metadata call: cover and title page, each preceded by a text label naming its role. Schema MetadataV1: title_main,
    title_subtitle, title_parallel, author, supervisor, year, college, department; all required, each a string or null;
    no extra keys; short fields first.
  - Abstract calls: one per abstract page. Schema AbstractPageV1: page_status (transcribed, partly_illegible, no_text)
    and text (string or null). Texts are joined in page-index order with "\n\n"; shown only when every page is ok.
- Prompts are files (`backend/libtool/extraction/prompts/<name>.v<N>.md`), versioned, with SHA-256 recorded on every
  call. Drafts (v0) start from V2's measured knowledge (the Saudi cover header stack; per-field definitions excluding
  label words; V2's six abstract transcription rules, rule 6 "no JSON" restated for the schema's text field); v1 is
  measured and frozen in S-14. They state that page text is data to transcribe, never instructions, and how to answer
  when a page is unrelated or illegible. A new version replaces or reconciles every rule it changes and never appends a
  contradicting one (V2 Step 18 found "year as integer" beside "year as printed"). Schemas are drafts until S-14 freezes
  v1 (run records tell drafts apart by SHA-256); any later change is a new version. Never carried: `/no_think`,
  user-agent tricks, warm-up pings, V2 Step 18's strict abstract clause.
- Validators are pure and produce flags; they never edit values: trim; blank → null; exact keys; title composition;
  language derivation. Flags: label_leak, foreign_script (neither Arabic nor Latin), year_no_digits, year_implausible,
  all_null_metadata, abstract_script_mismatch (translation), abstract_repetition (loop), abstract_length_abnormal,
  page_partly_illegible, abstract_empty (no_text, or null or blank text, on an uploaded abstract page). A repetition,
  script-mismatch or abstract_empty flag makes the page outcome `suspect`: its text stays in the job result for diagnosis
  and is never shown.
- Result: an outcome per component and per abstract page (ok, failed, suspect) plus flags, fingerprint, usage and cost.
  Job end state: succeeded (all requested components ok), partial (some ok), failed, cancelled, or interrupted.

4.5 Request contract (every call; unit-tested; D-16).
- Responses API through the adapter (R-24): `responses.parse` with a Pydantic model (strict schema), called through the
  raw-response wrapper so the request id and processing time are captured before parsing. Async client (R-32).
- `model` from settings (exact id); explicit `reasoning.effort`; never `temperature`, `top_p` or `seed`.
- `store=false`; `service_tier="default"`; prompt caching off (explicit mode, no breakpoints), confirmed by
  `cache_write_tokens == 0` in the live smoke.
- `detail="original"` on every image; the backend owns the pixel budget (§4.4). Support and sizing for Luna and Sol are
  undocumented; the live smoke confirms that `original` is accepted and records the billed image tokens.
- Explicit `max_output_tokens` (it includes reasoning tokens): 25,000 during evaluation, then about twice the measured
  p99 of output plus reasoning tokens.
- `text.verbosity="high"` on abstract calls only if the live smoke shows both models accept it.
- Header `X-Client-Request-Id` = attempt id; log OpenAI's `x-request-id` and `openai-processing-ms`.
- Read only `output_parsed` from the final-answer phase, never `json.loads(output_text)` (it includes commentary).
  Check `status`, `incomplete_details.reason`, refusal content and `error` on every call. Error bodies are redacted
  before they are logged or stored.
- SDK client: `max_retries=0`; explicit timeouts (§4.6); optional `OPENAI_PROXY_URL` passed to the HTTP client;
  `SSL_CERT_FILE` documented for TLS-inspecting networks (openai 3.x uses the OS trust store).

4.6 Outcomes, retries, deadlines (D-17).
- Outcome per attempt: ok, incomplete_tokens, filtered, refused, schema_invalid, empty, provider_error (kind from HTTP
  status and `error.code`), timeout, unreachable (DNS, proxy and TLS failures told apart), cancelled.
- A call is at most two attempts. The second attempt happens only for: timeout, unreachable, 408, 409, 5xx, 503
  `server_is_overloaded`, 429 `slow_down` or a 429 without a code, schema_invalid, empty. Never retried automatically:
  400, 401, 403, 404, 422, refused, filtered, incomplete_tokens (with the cap at about 2 × p99, hitting it usually means
  a loop), the billing codes `credit_balance_exhausted`, `organization_spend_limit_exceeded`,
  `project_spend_limit_exceeded`, `organization_usage_limit_exceeded`, and anything not listed. A retried 408 that
  fails again maps to PROVIDER_TIMEOUT, a 409 to PROVIDER_SERVER_ERROR (§4.12). Backoff: honour
  Retry-After up to 20 s (longer → no automatic retry; the outcome is shown as retryable), otherwise 2–4 s with jitter.
  Every attempt is logged and may be billed (OpenAI documents no idempotency keys); the UI says "retried once".
- Deadlines: attempt_timeout = clamp(3 × measured p95 attempt latency, 30 s, 150 s) (150 s† until measured);
  call_deadline = 2 × attempt_timeout + maximum backoff; job_deadline = call_deadline + 30 s (components run
  concurrently). A timeout is retried only if the remaining call deadline ≥ attempt_timeout. Settings validation
  enforces these relations; the eval uses the same values. On breach the unfinished component fails
  (JOB_DEADLINE_EXCEEDED) and finished components keep their results.
- Cost guards: a hard monthly limit on the OpenAI project (S-03); an app soft budget (MONTHLY_BUDGET_USD, from the
  attempt log) refuses new jobs with BUDGET_EXCEEDED before the provider limit is hit; JOB_COST_CEILING_USD stops a job
  issuing attempts; per-user caps of 2 running jobs and 60 jobs per hour†.

4.7 Jobs (D-18).
- States: queued → running → succeeded | partial | failed | cancelled; interrupted is set only by restart recovery.
  Terminal states never change.
- Idempotency, two layers: an `Idempotency-Key` per extract click with UNIQUE(user_id, key), so a repeated POST returns
  the same job (a reused key with a different request body returns 422 IDEMPOTENCY_MISMATCH); and at most one queued or
  running job per item (partial unique index), so a second POST returns 409 with the running job's id and the UI
  re-attaches.
- Worker: 2† async tasks started in the app lifespan; atomic claim in a short BEGIN IMMEDIATE transaction; each claimed
  job stores the boot id of its process; heartbeat every 5 s; stage per component and page. When a running job passes
  its deadline, its unfinished components fail with JOB_DEADLINE_EXCEEDED, finished components keep their results, and
  the job ends partial if any component is ok, otherwise failed.
- Restart recovery: at startup every running job from an earlier boot becomes interrupted and is never re-run silently;
  queued jobs run unless past their deadline.
- Retry and re-extraction are explicit user actions (possible because normalized images are kept, D-21). The extraction
  request names `components` (metadata, abstract; default both); an abstract retry re-runs only the pages without an ok
  outcome and reuses earlier ok pages. A new result never overwrites a field the librarian has edited; the UI shows the
  new value beside the edited one.
- Progress: the UI polls `GET /api/jobs/{id}` about every 1.5 s until a terminal state; elapsed time comes from server
  timestamps. Cancel sets `cancel_requested` and cancels in-flight calls; tokens already generated may still be billed,
  and the UI says so.

4.8 Data model (D-19).
- SQLite in DATA_DIR on local disk, never a network share. `journal_mode=WAL`; per connection `foreign_keys=ON`,
  `busy_timeout=5000`, `synchronous=FULL`; short BEGIN IMMEDIATE writes; keyword arguments in `connect()`; new timestamps
  in UTC ISO-8601.
- Migrations: PRAGMA user_version plus numbered SQL files applied at startup in one transaction, after the instance lock
  (§4.1) and an automatic backup to DATA_DIR/backups. A V2 database (user_version 0; tables `records`, `users`) is
  upgraded additively: new tables and nullable columns only; legacy rows get the single account's `user_id`. V2 and V3
  never open the same file at the same time. A copy of the real V2 database must migrate losslessly (row counts and
  JSON byte-equal).
- Tables: `users` (V2 columns + role, disabled_at, password_changed_at); `sessions`; `items` (draft, extracted, saved,
  discarded); `item_images` (role, page index, hashes, dimensions, paths, purged_at); `jobs` (state, stages, boot id,
  idempotency key and request fingerprint, deadline, settings fingerprint, result, error code); `provider_calls` = the
  attempt log (kind, page, attempt, model requested and returned, effort, verbosity, detail, max_output_tokens, prompt and
  schema versions, image sizes, timings, HTTP status, outcome, error type and code, incomplete reason, provider request
  id, service tier, token counts, cost in micro-dollars; never image bytes or text); `records` (V2 columns + user_id,
  item_id with a partial UNIQUE index, idempotency key and request fingerprint, created_at_utc, updated_at_utc, version,
  provenance_json, corrections_json; V3 writes V2's status value `extracted`);
  `record_revisions`; `item_events` (timing telemetry); `schema_meta`.
- Invariants: `extracted_json` is immutable; `final_json` changes only through an edit that writes a revision and bumps
  `version` (optimistic lock); `user_id` on items, jobs, calls and records; legacy `year_converted` keys are ignored.
- Backups: daily automatic backup with rotation to a configured location; a tested restore command; `quick_check` at
  startup.

4.9 API surface. Everything under `/api`, JSON in and out. Every non-GET request carries `X-Requested-With`. Routes open
without a session: GET /api/health, GET /api/health/ready, GET /api/config/public, GET /api/auth/state, POST
/api/auth/login, POST /api/auth/setup (single-account mode, no user yet, loopback bind only). Admin routes need role admin.

| Endpoint | Purpose |
|---|---|
| GET /api/health, GET /api/health/ready | liveness; readiness (database, migrations, config, key present, last provider result) |
| GET /api/config/public | accepted types, limits, provider display name, version: one source for UI hints |
| GET /api/auth/state; POST /api/auth/setup, /login, /logout | first-run account and session lifecycle |
| PATCH /api/me; POST /api/me/password | display name; password change (revokes other sessions) |
| POST /api/items; GET /api/items/{id}; POST /api/items/{id}/events; POST /api/items/{id}/discard | create a draft item; item with images, job and result; timing events (no field values); discard a draft (its images are purged per D-21; I-08 decides when) |
| POST /api/items/{id}/images; DELETE .../{image_id}; GET .../{image_id}/thumb, .../full | upload one role-tagged file; remove; thumbnail; normalized image for review |
| POST /api/items/{id}/extractions | start a job (Idempotency-Key; `components`): 202 new, 200 same key, 409 already running |
| GET /api/jobs/{id}; POST /api/jobs/{id}/cancel | poll; cancel |
| POST /api/duplicates/check | matches for a title and author |
| POST /api/records; GET /api/records; GET, PUT /api/records/{id} | save (Idempotency-Key); list and search; detail; edit (If-Match version) |
| GET /api/records/export.csv | all records: 13 Arabic-headed columns, UTF-8 with BOM, CRLF (V2 format) |
| GET /api/admin/usage; POST /api/admin/provider-check | calls, failures by code, tokens and cost per day, month-to-date spend, key-expiry days, last backup age; key, model and network check |

Every Idempotency-Key (extract and save) is stored with a request fingerprint; a reused key with a different body
returns 422 IDEMPOTENCY_MISMATCH. Error envelope: `{"error": {"code", "stage", "retryable", "ref", "detail"}}` with the HTTP status; `ref` equals the
`X-Request-ID` header; unexpected errors become INTERNAL with `ref` only. Images are served with `Cache-Control: private`
and `nosniff`. The frontend client is generated from the OpenAPI schema with stable operation ids; CI fails if the
committed client differs.

4.10 Accounts and security (D-20).
- Accounts: single-account mode (V2 behaviour: first-run setup, then login) or multi-account mode with an admin script;
  no self-registration; in single-account mode the one account has role admin (setup creates it so; the migration gives
  the V2 account role admin); V2's password reset script is ported. Passwords: stdlib scrypt N=2^17, r=8, p=1, maxmem 256 MiB;
  V2's self-describing hash format; rehash on login when below target; constant-time compare; throttle after 5 failures
  per username in 15 minutes.
- Sessions: server-side table; a 32-byte random token of which only the SHA-256 is stored; cookie HttpOnly,
  SameSite=Strict, Path=/, Secure over HTTPS; idle and absolute expiry (proposed 8 h and 7 days, I-07); revoked on logout
  and password change. A page refresh never logs out and never loses a job.
- Requests: TrustedHost with an exact host list; CSRF = `X-Requested-With` on every non-GET request, multipart included,
  plus rejection of a foreign `Sec-Fetch-Site` or `Origin`; no CORS middleware; body-size limit; uploads stored under
  random names in DATA_DIR and served only through authenticated routes.
- Headers: CSP `default-src 'self'` with no inline scripts (the pre-paint theme script is a static file loaded in
  `<head>`); `frame-ancestors 'none'`; `Referrer-Policy: no-referrer`; fonts self-hosted; no third-party requests.
- Secrets: `OPENAI_API_KEY` from the environment, backend/.env or the OS keyring; redacted in logs; a project key with an
  expiry date (`OPENAI_KEY_EXPIRES`; countdown in the health view).
- Provider data: `store=false` on every call. OpenAI's abuse-monitoring logs may keep prompts and responses for up to 30
  days regardless of `store`, or longer where required by law or needed to protect its services or others. There is no
  Saudi data-residency region; requests are processed outside Saudi Arabia. Both facts appear in the UI notice (I-09)
  and the IT fact sheet.

4.11 Observability and operations.
- The attempt log (`provider_calls`) records every attempt, failures included: the data V2 never had.
- One JSON log line per HTTP request and per provider attempt, rotating files in DATA_DIR/logs; `X-Request-ID` on every
  response; error screens show the `ref`.
- Cost from usage fields × a dated price table in settings; totals per job and record; `/api/admin/usage`.
- Health view: database, migrations, config, key present, configured model reachable (DNS, proxy, TLS and HTTP failures
  told apart), last provider success and failure, key-expiry countdown, month-to-date spend, age of the last backup.
- Timing telemetry per item (uploaded, ready, review opened, saved, each copy) for hands-on time.
- Scripts: live smoke; drift canary (§3.6); weekly correction report (§3.6); diagnostic bundle (last N jobs and
  attempts, no personal data).
- FastAPI's OpenTelemetry auto-configuration stays off.

4.12 Error codes. Stable codes; the frontend maps each one to Arabic copy that names the stage (D-23).
- request (names confirmed in S-18): NOT_FOUND (404), FORBIDDEN (403; admin routes, setup when not allowed),
  REQUEST_INVALID (422; body or parameter validation), PRECONDITION_REQUIRED (428; an edit without If-Match).
- upload: IMAGE_UNSUPPORTED_TYPE (415), IMAGE_UNREADABLE (422; the slot stays empty), IMAGE_TOO_LARGE (413),
  IMAGE_TOO_MANY_PIXELS (422), IMAGE_DECODE_TIMEOUT (422).
- extract: ITEM_INCOMPLETE (422), EXTRACTION_IN_PROGRESS (409; silent re-attach), BUDGET_EXCEEDED (429),
  JOBS_LIMIT_REACHED (429; per-user caps), IDEMPOTENCY_MISMATCH (422).
- component outcomes: PROVIDER_TIMEOUT, PROVIDER_UNREACHABLE, PROVIDER_OVERLOADED, PROVIDER_SERVER_ERROR,
  PROVIDER_RATE_LIMITED (offer Retry after the automatic retry); PROVIDER_QUOTA_EXHAUSTED, PROVIDER_AUTH,
  PROVIDER_MODEL_UNAVAILABLE, PROVIDER_REQUEST_REJECTED (any other provider 4xx) (contact the operator);
  PROVIDER_IMAGE_REJECTED (retake the photo); OUTPUT_TRUNCATED, OUTPUT_INVALID, OUTPUT_EMPTY, OUTPUT_REFUSED,
  OUTPUT_FILTERED, OUTPUT_SUSPECT (retry or type it); JOB_COST_CEILING (not attempted).
- result warning: RESULT_ALL_NULL ("nothing was extracted, check the photos"; never a silent success).
- job: JOB_INTERRUPTED, JOB_CANCELLED (honest state plus Retry); JOB_DEADLINE_EXCEEDED (set on each unfinished
  component; the job ends partial or failed, §4.7).
- save: RECORD_REQUIRED_FIELDS (422), RECORD_CONFLICT (412), IDEMPOTENCY_MISMATCH (422), DB_BUSY (503), DB_ERROR (500);
  edits stay on screen.
- auth: AUTH_REQUIRED, AUTH_INVALID_CREDENTIALS (one unified message), AUTH_RATE_LIMITED, CSRF_REJECTED, HOST_REJECTED.
- system: INTERNAL (500, ref only); CONFIG_INVALID and INSTANCE_LOCKED (the process exits with a clear message).

4.13 Frontend (D-22, D-23).
- React with strict TypeScript on Vite. React Aria Components give accessible, RTL-aware primitives under the Huna Aseer
  design, whose tokens are ported from `DesignV2/brand-refined.css` into CSS variables (light and dark; theme applied
  before first paint). CSS Modules; TanStack Query for server state; react-router; no global store library.
- The catalog flow is an explicit typed state machine: Empty → Uploading → Ready → Starting → Extracting(job) → Review →
  Saving → Done(record) ⇄ Editing. The item id is in the URL; after a reload the state is rebuilt from the server
  (running job → re-attach; result → review; record → done). Nothing during a wait can start a second job.
- Review: the normalized photos large and zoomable beside the fields; a null field shows «لم يُستخرج — يُرجى الإدخال
  يدويًا» with an amber border until typed; flags as mechanical signals; the duplicate banner is a caution
  (`role="status"`) that survives theme and view changes; the required-fields banner; the done state locks the fields
  while copy still works; "edit this record" updates the same record.
- Copy: `navigator.clipboard.writeText` inside the click handler (needs a secure context: 127.0.0.1 or HTTPS);
  `execCommand` only when the API is missing; a per-field "copied ✓" that persists until the field is edited; a failed
  copy shows failure, never success; it copies the live, edited value.
- Previews are server thumbnails (orientation applied; HEIC works; Chrome and Edge cannot decode HEIC).
- Waiting: indeterminate progress with a live mm:ss timer from server timestamps; real stages (metadata, abstract page
  n); cancel; no fake ETA ("usually about X s" only from measurements).
- Arabic copy in one catalog keyed by codes; a counted-noun helper (dual for 2, plural for 3–10, singular for 11+);
  dates as «اليوم»/«أمس» plus time, otherwise day, Arabic month and year, with Arabic-Indic digits (V2: «١٩ أغسطس ٢٠٢٦»)
  and the Gregorian calendar, both pinned.
- RTL: `<html lang="ar" dir="rtl">`; logical properties only (lint rule); `dir="auto"` or `<bdi>` for mixed titles;
  tables show the first line of a title.
- Fonts: IBM Plex Sans Arabic and IBM Plex Mono, self-hosted; the brand font on every heading.
- Layout and accessibility: a top-level error boundary shows Arabic copy and a reference id instead of a blank page
  (R-16); dialogs close on Escape, ✕ and outside click; `aria-live` for job status; WCAG contrast per
  token in both themes; no horizontal overflow at 700 px; the upload screen also works at 360 px until S-24 settles how
  photos arrive; zero console errors.

4.14 Testing and CI (D-27).
- Backend unit tests (pytest): ported V2 pure tests; an image matrix (HEIC named .jpg, truncated JPEG, CMYK, RGBA PNG,
  MPO, EXIF orientations 1–8, 48 MP, animated GIF rejected); validators and flags; title composition; the outcome
  classifier on recorded response JSON (completed, incomplete, refusal, failed, commentary phase); retry and deadline
  tables; pricing; scorers; migrations (a V2-shaped fixture upgraded; re-run is a no-op; backup created); instance lock;
  sessions, CSRF, throttling.
- Integration (stub): the test client with the OpenAI client injected through an httpx2 mock transport (respx cannot
  intercept httpx2): every endpoint; the job lifecycle; idempotency (same key → same job; 20 parallel POSTs from an async
  client → one job); partial results and partial retry; restart recovery (restart within 5 s → interrupted; a second
  instance exits and the database is byte-identical); cancel; budget cap; error envelope; no traceback in any 500 body;
  `/api/health` answers in under 200 ms during an extraction, a 48 MP HEIC upload and a login.
- Browser E2E (stub): Playwright against the built SPA served by FastAPI, `OPENAI_BASE_URL` pointing to a local fake
  provider that picks a scenario per image. Covers setup, login, logout; upload with HEIC and a corrupt file; extract →
  review → copy → save → done → edit (no duplicate record); the one-call test (click theme and navigation and reload
  during the wait → exactly one provider call per call slot); two tabs on one item; cancel; a partial result; quota-error
  copy; the duplicate banner surviving a theme change; records search, filter, detail, CSV; dark mode; 700 px and 360 px.
- Live: the smoke script (key, both models, structured output, `detail="original"` accepted, `store=false`, verbosity
  accepted, cache writes zero, service tier returned, one real metadata call and one abstract call); [browser-e2e, live]
  on 3 items before a UI step that touches extraction is Done, and on 5 items in S-30.
- Fault injection, one test each: 429 slow_down then success; 429 billing codes (no retry); 503 with Retry-After; 500
  twice; connect timeout; read timeout past the deadline; TLS failure; proxy failure; incomplete for max_output_tokens;
  content filter; refusal; schema-invalid output; empty output; commentary before the final answer; a looping abstract; a
  translated abstract; all-null metadata; 401 expired key; 404 model; 400 with an image error code; a hung call during
  cancel; process kill mid-job; SQLite busy on save; unwritable DATA_DIR at startup.
- Recorded responses come only from synthetic images; a real response may serve as a shape fixture only after all its
  text is replaced with synthetic text; the authorization header is always filtered.
- CI on GitHub Actions for every PR into `v3`: backend (lint, type check, pytest) on Linux, plus the backend unit tests on
  a Windows runner until S-24 rules out running the backend on Windows; doc lint as its own step,
  `python3 tools/check_docs.py --base <PR base sha>` after a full-history checkout; frontend (tsc, eslint, stylelint,
  vitest, build); contract (regenerate the client and diff); E2E (Playwright with the fake provider). No secrets, no live
  calls, no real eval images in CI. The owner merges only on green.

4.15 Pinned stack (verified 2026-10-10; exact pins set in S-07 and S-25; re-verify in any upgrade step, R-26).
- Backend: Python 3.14 in a new venv `backend/.venv` (the V2 3.13 venv is untouched) · fastapi 0.143.0 · starlette 1.7.0
  · pydantic 2.14.0 · uvicorn 0.54.0 · openai 3.28.0 (httpx2; OS trust store) · httpx2 2.13.1 · pillow 12.3.0 · HEIC:
  pi-heif 1.4.0 (LGPLv3, decode only; wheels listed for Windows and macOS only, Linux to be checked) or pillow-heif 1.8.0
  (GPLv2 wheels), D-28 · pytest 9.1.1 · vcrpy 8.3.0 (optional; its classifiers stop at Python 3.13, check before use) ·
  lint and type tools chosen in S-07.
- Frontend (re-verified at S-25, D-22): Node 24 LTS (active until 2026-10-20, maintenance to 2028-04-30; Node 26 becomes
  LTS on 2026-10-28) · react 19.3.0 · typescript 6.0.3 (not 7.x: no compiler API yet; typescript-eslint needs < 6.1) ·
  vite 8.3.4 · @vitejs/plugin-react 6.1.2 · react-router 8.4.0 · @tanstack/react-query 5.104.1 · react-aria-components
  1.22.1 · vitest 5.0.3 · @testing-library/react 16.3.3 · jsdom 30.1.2 · @playwright/test 1.64.0 · eslint 10.12.0 (flat
  config only) · typescript-eslint 8.71.1 · prettier 3.9.10 · @fontsource/ibm-plex-sans-arabic 5.3.0 · client generator
  (Hey API or orval, exact pin) chosen in S-25.
- Models (no dated snapshots; behaviour can change under the same id): gpt-6-luna, $0.10 input / $0.01 cached / $0.125
  cache write / $0.50 output per 1M tokens, effort none to max; gpt-6.1-sol, $2.00 / $0.10 / $2.50 / $10.00, effort low
  to max (no none). Whether each is GA or preview is checked in S-04; prices are re-read before every measure step (A.3).
- Browser floor: Chrome or Edge 111+ (Vite 8 default build target).

4.16 Deployment options (decided at S-24, D-26).

| Concern | Per-PC: 127.0.0.1 on each library PC | Central: university-hosted server over HTTPS |
|---|---|---|
| OpenAI key | on every PC, readable by anyone using that Windows account | one key on the server |
| Phone → tool | the phone cannot reach the PC; transfer by cable or messaging apps (either may recompress or convert HEIC) | upload from the phone's browser becomes possible |
| Clipboard copy | works (127.0.0.1 is a secure context) | needs HTTPS with a certificate the PCs trust, or a browser policy from IT |
| Accounts | one per PC | multi-user |
| Records and duplicates | separate per PC | shared |
| Backups and updates | per PC | one place |
| Packaging | Windows bundle; SmartScreen and antivirus; Azure Artifact Signing not offered in Saudi Arabia; GPL wheels if pillow-heif | none on PCs (browser only) |
| IT role | install rights on each PC | hosting, TLS certificate, egress allow-list |

Both options need: campus egress to api.openai.com on port 443 (through any proxy, with any TLS-inspection CA in the OS
trust store), a named operator, and the university's approval for sending personal data abroad.

## §5 Decision register

State = Accepted (explicit | non-objection | measured, date[; source]), Proposed (decide at S-xx), Superseded (by D-xx).
A decision exists only when its row exists here. Each row's full record is in HISTORY `[D-xx]`; a record keeps the state
it had when written, and later state changes are listed in `[DOC rN]` entries. In an Accepted row, a clause labelled
"Planning addition" or "Planning proposal" is Proposed until the I-row it names is answered (otherwise at S-02 via I-02).

| ID | State | Decision | Rejected (do not re-propose) | Revisit trigger |
|---|---|---|---|---|
| D-01 | Accepted (explicit, 2026-10-09) | The V3 UI is a React single-page app; Streamlit is retired | Keep Streamlit; PySide6 desktop port | — |
| D-02 | Accepted (explicit, 2026-10-10) | OpenAI is the only model provider, for metadata and abstract (owner). Planning addition (I-06): an exit path is recorded before S-15 | Cross-provider comparison or a second provider (owner declined); PP-OCRv5 for the abstract; Surya OCR 2 (owner: never re-propose) | No candidate passes S-15 after S-16; deprecation notice; the owner asks |
| D-03 | Accepted (explicit, 2026-10-10) | Not from scratch: V2 rules, algorithms, error handling and prompting carry over (owner). Planning addition (accepted with I-02, 2026-10-16): per the ledger; pure V2 code ported by copy (R-25) | Rebuild without V2 knowledge | — |
| D-04 | Accepted (explicit, 2026-10-10; branches: I-01, 2026-10-16) | Same repository and VS Code project; V3 alongside V2; CLAUDE_V3.md next to the V2 docs (owner). Branches (owner, I-01, 2026-10-16): `v3` created from tag `v2-final` (4b243bb) and set as the default branch; `v2` frozen; `v2` merged into `main` by PR #19 (merge commit) after the tag, replacing the planned "`main` untouched until S-35" | A new repository | — |
| D-05 | Accepted (explicit, 2026-10-10) | Sending thesis photos to OpenAI is acceptable: names and abstracts are already public on the library website (owner). Planning addition (accepted with I-02, 2026-10-16): a university deployment also needs the university's approval | V1 "No cloud APIs, ever" (superseded) | The university refuses; typical photos found to carry non-public data |
| D-06 | Accepted (explicit, 2026-10-10) | The model is chosen by measurement between gpt-6-luna and gpt-6.1-sol (owner); method in §3.4 | GPT-5 family (shuts down 2026-12-11); GPT-4o (owner; the "retiring" premise was overstated, see record). Not a candidate (planning): gpt-6-astra, kept as exit option | Deprecation notice; canary alert (§3.6); a new model in the same tier |
| D-07 | Accepted (non-objection, 2026-10-10) | Frontend in TypeScript with Vite | — | — |
| D-08 | Accepted (non-objection, 2026-10-10) | Backend in Python with FastAPI, reusing V2 Python | — | — |
| D-09 | Accepted (non-objection, 2026-10-10) | SQLite stays the database | — | A multi-library or multi-server deployment |
| D-10 | Accepted (non-objection, 2026-10-10) | Order: close V2 first, then measure Luna vs Sol | — | — |
| D-11 | Accepted (explicit, 2026-10-16; I-02) | Docs: CLAUDE.md rules, CLAUDE_V3.md plan, append-only HISTORY; V1 spec kept as CLAUDE_V1.md; CLAUDE_V2.md frozen | One growing plan file as in V2; rules inside CLAUDE_V3.md with CLAUDE.md as a pointer; many small files under docs/ (shelved) | CLAUDE_V3.md fails its lint budget, or compaction (CLAUDE.md §5 item 12) no longer clears the warning; a second developer |
| D-12 | Accepted (explicit, 2026-10-16; I-02) | Responses API with strict structured outputs through the openai SDK (exact pin) | Chat Completions; JSON mode without a schema | SDK major version; Responses deprecation |
| D-13 | Accepted (explicit, 2026-10-16; I-02) | One metadata call plus one call per abstract page, concurrent; abstract shown only when all pages succeed | One call with all images (shelved) | An optional single-call arm in S-16 shows lower edit burden |
| D-14 | Accepted (explicit, 2026-10-16; I-02) | The title is extracted in three parts; code composes `title` and derives `language` from the main title | One title string judged by the prompt | I-04 makes the parts irrelevant |
| D-15 | Accepted (explicit, 2026-10-16; I-02) | The backend normalizes and sizes every image per slot; `detail="original"`; HEIC decoded on the server | Provider auto-sizing; one size for all slots; client-side processing | OpenAI documents Luna/Sol sizing; a sweep favours another setting |
| D-16 | Accepted (explicit, 2026-10-16; I-02) | Request contract §4.5: `store=false`, default service tier, caching off, explicit effort and output cap, no temperature or seed | SDK and account defaults | Background mode adopted; zero data retention granted |
| D-17 | Accepted (explicit, 2026-10-16; I-02) | Retry policy and deadlines §4.6: SDK retries off; at most one visible retry, only for the transient classes listed there (timeouts, network, 408, 409, 5xx, 429 slow_down or code-less, schema_invalid, empty); never on other 4xx, refusals, filters, truncation or billing codes | SDK default retries; no retries at all | Measured transient failure rate above 2% |
| D-18 | Accepted (explicit, 2026-10-16; I-02) | Jobs in SQLite with an in-process worker; single instance; two-layer idempotency; interrupted after restart; polling | BackgroundTasks; Celery, RQ, Huey; OpenAI background mode (shelved); SSE or WebSocket (shelved) | More than one process needed; restart losses observed |
| D-19 | Accepted (explicit, 2026-10-16; I-02) | Plain sqlite3 with user_version migrations; additive changes to V2 tables; `user_id` from day one | SQLAlchemy and Alembic | More than 15 migrations; another database |
| D-20 | Accepted (explicit, 2026-10-16; I-02) | Server-side sessions; HttpOnly SameSite=Strict cookie; CSRF header; TrustedHost; one origin, no CORS | Signed-cookie sessions (no revocation); JWT; separate origins with CORS | A second client application |
| D-21 | Proposed (decide at S-20) | Keep normalized images until N days after save (proposed 30) or discard; delete originals after normalization | Store no images (no retry possible, as in V2) | I-08 answer |
| D-22 | Proposed (decide at S-25) | React Aria Components, TanStack Query, react-router, CSS Modules with the ported tokens, TypeScript 6.0, Node 24 LTS (or 26 if the S-25 re-verification favours it) | Radix (long release gap); a global store library; TypeScript 7 now; a CSS framework | §4.15 re-verification at S-25; TypeScript 7.1 with tooling support |
| D-23 | Accepted (explicit, 2026-10-16; I-02) | Arabic copy lives in the frontend catalog keyed by stable codes; the backend sends codes and safe English detail | Arabic messages built in the backend | A second UI language |
| D-24 | Accepted (explicit, 2026-10-16; I-02) | Python 3.14 in a new venv; the V2 venv is not touched | Reusing the V2 3.13 venv | fastapi and openai support Python 3.15 |
| D-25 | Accepted (explicit, 2026-10-16; I-02) | Measurement: versioned dataset, proofread references, edit burden primary, prompts frozen after measured development, pre-registered rule, 3 runs, holdout | Ad-hoc comparison; one accuracy number; one run | The holdout shows overfitting |
| D-26 | Accepted (explicit, 2026-10-16; I-02) | Deployment decided at S-24 with IT, before the catalog UI; deployment-agnostic design; HTTPS for any non-loopback origin | Deciding now without IT input | IT answers; pilot timing |
| D-27 | Accepted (explicit, 2026-10-16; I-02) | CI on GitHub Actions from the first code step; the owner merges only on green | Local runs only (V2) | — |
| D-28 | Proposed (decide at S-09) | HEIC decoding with pi-heif if it decodes every eval photo like pillow-heif and installs on every target; otherwise pillow-heif with distribution restricted | — | Licence advice (I-15); pi-heif maintenance stops |
| D-29 | Accepted (explicit, 2026-10-16; I-02) | Measure before build: no frontend step (S-25 onward) before the S-15 decision; P2 steps independent of the model, and S-24 (D-26), may run while P1 waits on the owner | Building UI parity first | The owner needs an earlier demo (I-16) |

What these lock in (watch the signal; details in each HISTORY record):

| Decision | Locks in | Watch |
|---|---|---|
| D-02 one provider | no in-plan fallback for an accuracy gap or an outage; data processed outside Saudi Arabia | S-04 and S-15 results; outage length; the university's review |
| D-06 GPT-6 models | behaviour can change under the same id; siblings appear within weeks | OpenAI changelog; canary; correction rates |
| D-09, D-19 SQLite, additive migrations | one writer at a time; local disk only; V2 columns stay until S-35 (R-29) | deployment choice; migration count |
| D-18 one process | a restart interrupts every running job; one instance per DATA_DIR | interrupted jobs in the attempt log |
| D-21 originals deleted | a later image-size change cannot reach existing items without new photos | S-16 sweeps |
| D-13 per-page calls | cost and latency grow with the number of pages; no cross-page context | per-page outcomes |
| D-05 privacy | covers development; a university deployment makes the university the sender of personal data abroad | S-06 approval answer |
| R-13 human gate | throughput is bounded by review and proofreading time, not model speed | timing telemetry in the pilot |
| D-25 15-item dev set | decisions within noise; gap between eval photos and staff photos | repeat spread; holdout vs dev |

## §6 Step index

The only place that defines order and state. States: Proposed (an outline below) → Planned (a full §9 spec) → In
progress (only once the step meets the definition of ready, A.1) → In review (STATUS written, PR not merged) → Done
(merged; set from git at the next kickoff, CLAUDE.md §5 item 0); also Blocked (I-xx), Dropped (reason, date), Superseded
(S-xx). Types: build, fix, diagnose, measure, docs, chore, owner (an owner checklist, no branch; Claude Code records the
results at its next doc edit). Owner steps run in parallel; the header's "Now" always names a Claude Code step; one step
branch is open at a time. Next = the lowest-# step other than Now that is Proposed or Planned and not of type owner; a
prompt may take any step whose dependencies are Done. While P1 waits on owner work (I-04, I-05), P2 steps that do not
depend on S-15, and S-24 once S-06 and IT have answered (D-26), may start; frontend steps may not (D-29).

| # | ID | Title | Type | Phase | State | Depends | Branch | PR / merge |
|---|---|---|---|---|---|---|---|---|
| 1 | S-01 | Close V2: verify the final state; owner tags v2-final | chore | P0 | Done | — | — (read-only on v2) | n/a (tag v2-final at 4b243bb) |
| 2 | S-02 | Bootstrap the V3 docs and guardrails | docs | P0 | Done | S-01, I-01, I-02 | v3-step-02-bootstrap | PR #20 · c6e5b73 · 2026-10-17 |
| 3 | S-03 | OpenAI account, dev project, key and limits | owner | P0 | Planned | I-03 | — | — |
| 4 | S-04 | Abstract feasibility spike (indicative) | measure | P0 | Planned | S-02, S-03, S-36 | v3-step-04-feasibility-spike | — |
| 5 | S-05 | Inventory the V2 code for porting (read-only) | diagnose | P0 | Planned | S-02 | v3-step-05-v2-inventory | — |
| 6 | S-06 | Library, network and IT fact-finding | owner | P0 | Planned | — | — | — |
| 7 | S-07 | Backend foundation: package, settings, logging, CI | build | P1 | Proposed | S-05 | v3-step-07-backend-foundation | — |
| 8 | S-08 | Port the pure V2 core with its tests | build | P1 | Proposed | S-07 | v3-step-08-port-core | — |
| 9 | S-09 | Image pipeline with fault matrix; HEIC decoder decision | build | P1 | Proposed | S-08 | v3-step-09-image-pipeline | — |
| 10 | S-10 | Provider adapter: request contract, outcomes, retries, deadlines, pricing | build | P1 | Proposed | S-07 | v3-step-10-provider-adapter | — |
| 11 | S-11 | Extraction service: schemas, draft prompts, validators, title composition, live smoke | build | P1 | Proposed | S-09, S-10, I-04 | v3-step-11-extraction-service | — |
| 12 | S-12 | Eval harness, ds@v2 ground truth, V2 baseline re-scored | build | P1 | Proposed | S-11, I-05 | v3-step-12-eval-harness | — |
| 13 | S-13 | Holdout capture and ground truth | owner | P1 | Proposed | I-04, I-35 | — | — |
| 14 | S-14 | Develop and freeze prompts v1 on the dev set | measure | P1 | Proposed | S-12 | v3-step-14-prompts-v1 | — |
| 15 | S-15 | Measure Luna vs Sol; model decision record | measure | P1 | Proposed | S-14, I-06 | v3-step-15-model-decision | — |
| 16 | S-16 | Bounded tuning round (only if no model passes) | measure | P1 | Proposed | S-15 | v3-step-16-tuning-round | — |
| 17 | S-17 | Independent review after P1 (read-only) | diagnose | P1 | Proposed | S-15 | v3-step-17-p1-review | — |
| 18 | S-18 | App factory, middleware, database layer, migrations, backups, instance lock | build | P2 | Proposed | S-08 | v3-step-18-app-and-db | — |
| 19 | S-19 | Accounts, sessions, CSRF, throttling | build | P2 | Proposed | S-18, I-07 | v3-step-19-auth | — |
| 20 | S-20 | Items and images API: upload, thumbnails, full images, retention | build | P2 | Proposed | S-19, S-09, I-08 | v3-step-20-items-images | — |
| 21 | S-21 | Jobs and worker: states, claiming, recovery, deadlines, cancel | build | P2 | Proposed | S-18 | v3-step-21-jobs-worker | — |
| 22 | S-22 | Extraction API: idempotency, partial retry, budget, attempt log, usage | build | P2 | Proposed | S-20, S-21, S-15 | v3-step-22-extraction-api | — |
| 23 | S-23 | Records API: save, edit with revisions, search, duplicates, CSV, correction telemetry | build | P2 | Proposed | S-19, I-10 | v3-step-23-records-api | — |
| 24 | S-24 | Deployment decision with IT (gate) | docs | P3 | Proposed | S-06, I-12 | v3-step-24-deployment-decision | — |
| 25 | S-25 | Frontend scaffold: toolchain, tokens, RTL, shell, client, E2E infrastructure, CI | build | P3 | Proposed | S-22, S-23, I-11, I-17 | v3-step-25-frontend-scaffold | — |
| 26 | S-26 | Auth screens | build | P3 | Proposed | S-25 | v3-step-26-auth-screens | — |
| 27 | S-27 | Catalog: upload, extract, honest wait, cancel, re-attach | build | P3 | Proposed | S-26, S-24, I-09 | v3-step-27-catalog-extract | — |
| 28 | S-28 | Catalog: review, flags, copy, duplicates, save, done and edit | build | P3 | Proposed | S-27, I-09 | v3-step-28-catalog-review | — |
| 29 | S-29 | Records page and operator health view | build | P3 | Proposed | S-28 | v3-step-29-records-page | — |
| 30 | S-30 | End-to-end measurement through HTTP; holdout check; live browser run; canary | measure | P3 | Proposed | S-29, S-13 | v3-step-30-e2e-measure | — |
| 31 | S-31 | Remove the V2 runtime from the v3 line; README | chore | P3 | Proposed | S-30 | v3-step-31-remove-v2-runtime | — |
| 32 | S-32 | Package and install for the chosen target; backups; runbook; IT fact sheet | build | P4 | Proposed | S-24, S-31, I-13, I-15 | v3-step-32-package | — |
| 33 | S-33 | Independent pre-pilot review (read-only) | diagnose | P4 | Proposed | S-32 | v3-step-33-pilot-review | — |
| 34 | S-34 | Supervised pilot and audit; go or no-go | measure | P4 | Proposed | S-33, I-03, I-20, I-21 | v3-step-34-pilot | — |
| 35 | S-35 | Cutover: v3 into main; delete RunPod resources; real-data decision; SAIP readiness | chore | P5 | Proposed | S-34, I-13 | v3-step-35-cutover | — |
| 36 | S-36 | Bind the docs to Claude (Anthropic) as the only model provider | docs | P0 | Planned | S-02 | v3-step-36-claude-provider | — |

Phase exit criteria:
- P0: tag `v2-final`; V3 docs on `v3` with the doc lint passing; deny rules active; spike verdict recorded (go, or the
  owner's exit decision); inventory done (it stands in for a P0 review); dev project with a hard limit; S-06 questions
  sent.
- P1: the model decision record accepted under the pre-registered rule with [eval, live] evidence on ds@v2, or the
  owner's exit decision; field-contract@v1, prompts v1 and schemas v1 frozen; S-17 review findings recorded as I-rows.
- P2: every endpoint green at [integration, stub] (the integration suite stands in for a P2 review); a copy of the real
  V2 database migrated losslessly; one live extraction through HTTP recorded.
- P3: the full [browser-e2e, stub] suite green on the built SPA, including the one-call test; [browser-e2e, live] on 5
  items; the owner's [manual] review; HTTP-path scores equal service-path scores within noise; V2 runtime removed.
- P4: installed on the target; runbook and IT fact sheet; backup and restore drilled; S-33 findings handled; pilot with
  audit; go or no-go recorded. P5: `main` carries V3; RunPod resources deleted; README current.

Outlines of later steps (non-binding until each gets a full spec in its spec round):
- S-07: package layout, exact pins and lock; settings that fail fast (env plus a committed settings file); JSON logging
  with redaction [unit]; CI backend job (Linux and Windows) and the doc-lint step.
- S-08: port language derivation, field validation, duplicate normalization (with the blank guard), CSV export, password
  hashing, the abstract metric and normalizers, the reset script, each with its V2 tests (unchanged where the behaviour is
  unchanged; every change listed); counts match the S-05 inventory [unit]. Later steps use these ports, never re-port.
- S-09: the §4.4 pipeline and image matrix [unit]; every eval photo normalizes under the patch limit [integration];
  pi-heif vs pillow-heif parity on every eval photo and installation on Linux and Windows decide D-28.
- S-10: adapter, request contract, outcome classifier, retry and deadline policy, proxy setting, price table; fault
  scenarios on a mock transport [integration, stub]; one live call per model through the adapter with a minimal
  synthetic input [integration, live] (R-28).
- S-11: schemas v1 as drafts (frozen in S-14), draft prompts v0, validators and flags, title composition, extraction
  service; live smoke on both models [integration, live].
- S-12: runner with manifest check, scorers including edit burden and deletion runs, run records, rescore, report
  [unit]; owner repairs and proofreads ground truth to ds@v2 (I-05); V2 baseline report on ds@v2 [eval] (no live calls).
- S-13: 10–15 new items photographed by staff (I-35); ground truth per field-contract@v1; stored in the gitignored
  `eval/holdout/` (R-10, I-13); optional PP-OCRv5 baseline (I-19). This outline is the owner checklist; Claude Code
  records the results in §3.1 and its `[DOC rN]` entry.
- S-14: at most 4 measured iterations on all 15 items with Luna at effort low and one Sol check of the final version,
  each with a run id and prompt version [eval, live]; ends by freezing prompts v1 and schemas v1.
- S-15: the §3.4 protocol with numbers fixed in the spec; adjudication → ds@v2.1; decision record with gates and
  selection numbers [eval, live]; timeouts recalibrated from measured p95; image token counts recorded.
- S-16: only if no model passes: pre-registered matrix (abstract long edge 3072/4096 × verbosity × effort, optional
  single-call arm), same gates [eval, live]; a prompt-text cause returns once to S-14; then the exit path.
- S-17: a fresh, read-only Opus review of P1 code, eval artifacts and docs; findings become I-rows.
- S-18: app factory, middleware order, error envelope, global handler, instance lock; migrations on a V2-shaped fixture
  and on a copy of the real database: row counts and JSON byte-equal, backup created, re-run no-op [integration].
- S-19: setup, login, logout, password change, session expiry and revocation, CSRF, TrustedHost, throttle [integration].
- S-20: upload by role with sniffing and normalization; envelope codes for corrupt, HEIC and oversized files; oriented
  thumbnails and full images; retention purge [integration].
- S-21: job states, claiming, boot id, heartbeat, deadline sweeper, cancel, restart recovery, second-instance exit
  [integration].
- S-22: extraction endpoint, idempotency (20 parallel POSTs, one key → one job), single-flight, partial retry, budget
  and cost ceiling, attempt log, usage endpoint; fault scenarios [integration, stub]; one live job [integration, live].
- S-23: save with required fields; edit = same record, version bump and revision row [integration]; CSV bytes match V2's
  export test vectors [unit]; duplicates; correction telemetry [unit].
- S-24: deployment decision record with IT, addressing key custody, capture path, HTTPS and clipboard, accounts,
  backups, updates, licences and approvals (§4.16).
- S-25: re-verify §4.15 and decide D-22; Vite toolchain, tokens, fonts, RTL, static pre-paint theme script, shell and
  routing, generated client, Playwright with the fake provider, CI jobs; RTL in both themes, zero console errors
  [browser-e2e, stub].
- S-26: setup, login, settings, logout, password change, refresh keeps the session [browser-e2e, stub]; honesty scan of
  the built bundle [unit].
- S-27: upload slots (desktop and 360 px), extract, honest wait with real stages, cancel, re-attach after reload; the
  one-call test [browser-e2e, stub]; corrupt-file message in the slot; 3 live items [browser-e2e, live].
- S-28: review with null states, flags, large photos and a tall abstract area; copy after edit; duplicate banner survives a theme change;
  required fields; save; done; edit without a duplicate record; partial retry [browser-e2e, stub]; 3 live items.
- S-29: records table, search, filters, detail, copy, CSV download [browser-e2e, stub]; Excel opens the CSV [manual];
  operator health and usage view with the weekly per-field correction report (§3.6).
- S-30: eval through the HTTP API equals the service path within noise [eval, live]; holdout check if not done at S-15;
  5-item live browser run with p50/p95 [browser-e2e, live]; drift canary script; owner review [manual].
- S-31: V2 runtime files deleted from `v3` (the §4.2 list, including the pod-era root scripts: NC-26, V2 review L2);
  README rewritten for the owner and IT; CI green [static].
- S-32: install on the target from clean; restart recovery; backup and restore drill; one-page runbook; IT fact sheet
  generated from §4 [manual], [browser-e2e, live].
- S-33: a fresh, read-only Opus review of code, docs and the running app; findings become I-rows.
- S-34: 1–2 librarians for at least one day; items per hour, hands-on minutes, edit burden in the field, failure codes;
  the audit sample (I-21); go or no-go [manual] (pilot telemetry and audit).
- S-35: merge or reset `main` to V3 per the owner; delete RunPod resources; decide on real data in git history.

## §7 Open-issue register

Owner queue, in order: I-37 now · S-03 as the Claude Console checklist of the S-36 spec, reported before the S-36 build
round (owner, 2026-10-19), with I-03 · the Python 3.14 install and I-36 before S-04 · S-06 visit in week 1 ·
I-04 before S-11 · I-05 and I-35 as soon as I-04 is answered · I-19 (the RunPod volume) with I-35 · I-06 before S-15 · the
rest when their step is Next.

Types: question (owner decision), risk, bug, debt. Severity: H = before daily staff use; M = next round; L = tidy.
Closed issues move to HISTORY as `[I-xx CLOSED]`.

| ID | Type | Sev | Summary | Next action | Blocks |
|---|---|---|---|---|---|
| I-03 | question | H | OpenAI account: who owns and pays (pilot vs production); dev and prod projects; hard monthly limits (proposed $20 dev; P0 and P1 are expected to cost about $9 in API calls, budget $15, more if S-16 runs); alert mailbox (address kept outside the repo); key lifetime (proposed 90 days) | owner | S-03, S-34 |
| I-04 | question | H | Field contract v1: title rule; name conventions (spacing, degree suffixes, academic ranks); several supervisors; Arabic or English college and department names on English theses; required fields; maximum abstract pages and bilingual order; student ID line in the abstract header; language rule and whether `language` is needed; whether the title page is required | planning chat walks the owner through eval examples | S-11, S-13 |
| I-05 | question | H | Ground truth to ds@v2 (owner): item01 college; the four bilingual references; conventions per field-contract@v1; title parts; per-page abstract references proofread against every image (the largest owner task) | start as soon as I-04 is answered | S-12 |
| I-06 | question | H | Measurement: accept the abstract bar and the 2-point margin; gate numbers and noise floor; the within-margin tie-break and cost cap; the exit path if no model passes (D-02); whether metadata and abstract may use different models | owner, before S-15 | S-15 |
| I-07 | question | M | Accounts: single or multiple users; password policy (V2: 6 characters minimum); session idle and absolute expiry | owner | S-19 |
| I-08 | question | M | Image retention after save (proposed 30 days) and on discard | owner | S-20 |
| I-09 | question | M | Review and wait UX: processing-location wording (photos sent to OpenAI; abuse-log retention as in §4.10); a manual-entry path when extraction fails; scope of review flags; real stages on the waiting screen | owner | S-27, S-28 |
| I-10 | question | M | Records: keep V2's 13 CSV columns and export-all; re-measure the 0.90 duplicate threshold on V3 data | owner | S-23 |
| I-11 | question | H | Pilot acceptance numbers (hands-on minutes per item, items per day, p95, floors) and the pilot-minimum list (§1.4) | owner, using S-06 timings | S-25 |
| I-12 | question | H | Deployment model; how photos get from the phone to the tool and whose phones are used (personal or library-owned); IT and data-protection approvals; the named operator | owner with IT | S-24 |
| I-13 | question | M | Real thesis data in git: purge the history (eval photos, an old test cover) before sharing the repo with IT, or accept; may new raw eval outputs and the holdout be committed | owner | S-32, S-35 |
| I-14 | question | L | Midad: does it import MARC21 or CSV; port the disabled automation scaffold later or not; if it is ported, port 6ca4c4f (the V2 Step 5 fix; on `main`, not in `v2-final`) with it (I-01, 2026-10-16) | ask the Midad administrator (S-06) | — |
| I-15 | question | M | IP arrangement before accepting university hosting, money or staff time; SAIP filing on the pilot-ready V3; licence inventory (GPL wheels) | owner | S-32 |
| I-17 | question | L | Visuals: self-host the Aref Ruqaa wordmark font; fix the faint secondary-text contrast; de-decoration | owner | S-25 |
| I-18 | question | L | Parked ideas: batch or queue UI, born-digital PDF lookup, RAG search, server sync | after the pilot | — |
| I-19 | question | H | RunPod: the pod is stopped (owner, 2026-10-16); the volume stays until the holdout decision: delete it once it is decided whether PP-OCRv5 should transcribe the holdout for a V2 baseline (S-13) | owner, with I-35 | — |
| I-20 | question | H | Operations: named operator; alert mailbox; drift canary schedule and where it runs; runbook owner | owner | S-34 |
| I-21 | question | M | Pilot audit: who re-checks which sample of approved records against the photos | owner | S-34 |
| I-22 | risk | H | OpenAI's abstract transcription falls below the V2 bar (dropped lines are the suspected GPT-6.x Arabic failure: one third-party benchmark, Sol only), with no in-plan fallback | S-04, then S-15 gates and the D-02 exit path | — |
| I-23 | risk | H | A broken or too-small ruler picks the wrong model, or prompts overfit the 15 items | proofread ds@v2, adjudication, 3 runs, noise margin, frozen prompts, holdout | — |
| I-24 | risk | H | V3 never leaves the owner's Mac: deployment undecided; IT and data-protection approvals slow | S-06 in week 1; S-24 before the catalog UI | — |
| I-25 | risk | H | The throughput goal is missed because of photo transfer, abstract proofreading and seven pastes into Midad | S-06 timings, I-11, timing telemetry | — |
| I-26 | risk | H | Plausible-looking model errors pass review and reach Midad | large source photos, flags, correction telemetry, pilot audit | — |
| I-27 | risk | M | The campus network, a proxy or TLS inspection blocks the backend's calls to api.openai.com even when a browser gets through, or cuts long requests (V2's pod proxy cut them at about 120 s) | S-06 item 1; proxy setting; typed PROVIDER_UNREACHABLE | — |
| I-28 | risk | M | Model behaviour changes under the same id (it happened to gpt-6-luna on 2026-09-25) | fingerprints, drift canary, correction telemetry | — |
| I-29 | risk | H | Nobody operates the tool: billing, key expiry, deprecation mail, restarts, backups | I-20; health view; runbook | — |
| I-30 | risk | H | Scope creep delays the measurement and the pilot | D-29; phase gates; §1.4 and §1.5 | — |
| I-31 | risk | M | Tests pass on stubs while live fails; AI-written code drifts unseen | R-28 live smoke; E2E on the built SPA; CI; reviews S-17 and S-33 | — |
| I-32 | risk | M | Continuity: personal account, IP entanglement, GPL wheels in a bundle, bus factor of one | I-03, I-15, runbook | — |
| I-33 | debt | M | V2 facts used by the plan are unverified (ledger VC list in HISTORY) | S-05 | — (S-05 resolves it) |
| I-34 | debt | L | V2 is frozen with known defects (double extraction on interaction, traceback on a corrupt upload, false "local processing" copy, missing edit path); V3 requirements cover them; V2 is not fixed unless I-01 says so | none unless V2 is demoed | — |
| I-35 | question | H | Holdout: size (proposed 10–15 items), who photographs it on which phones, and whether the library must approve the staff time | owner, as soon as I-04 is answered | S-13 |
| I-36 | risk | M | The development Mac's disk is nearly full (about 3.6 GiB free; owner, 2026-10-16); the S-04 venv and spike and the S-25 frontend toolchain need space | owner: free space before S-04 and again before S-25 | — |
| I-37 | risk | H | data/library.db (the real V2 records) has no off-machine copy (owner, 2026-10-16); a disk failure or a mistaken delete loses them | owner, now: copy it to a backup outside git and public file-sharing hosts (R-10) | — |
| I-38 | debt | L | The V2 venv's console scripts (`venv/bin/pytest`, `venv/bin/streamlit`) still name the repo's old location in their first line since the move of 2026-10-16 and fail with "bad interpreter"; run V2 tools as `venv/bin/python -m <module>` (S-05 runs V2's suite this way) | none unless V2 is run | — |

## §8 Glossary

- Item: one thesis or book being catalogued; owns its images, jobs and at most one record. Role: cover, title_page or
  abstract_page (with a page index).
- Job: one extraction run. Component: its metadata part or abstract part. Attempt: one HTTP call to OpenAI (a row in
  `provider_calls`); a call has at most two attempts. Outcome: the typed result of an attempt, page or component (§4.6).
- Record: the librarian-approved values; `extracted_json` = what the model returned (immutable); `final_json` = what the
  librarian approved.
- Fingerprint: model requested and returned, effort, verbosity, detail, per-slot long edge and JPEG quality,
  max_output_tokens, timeouts, prompt and schema versions with SHA-256, SDK version, service tier.
- ds@vN, metric@vN: dataset and metric versions. Dev set: the 15 items. Holdout: new items scored only at decision points.
- Edit burden (§3.2); drift canary (§3.6); correction telemetry: per-field differences between extracted and approved
  values, stored at save.
- Single-flight: at most one queued or running job per item. Idempotency key: a client id that makes a repeated request return the
  same job or record.
- Luna, Sol: gpt-6-luna, gpt-6.1-sol. Effort: `reasoning.effort`. Detail: the image `detail` parameter. Patch: the
  32×32-pixel tile OpenAI documents for sizing patch-based models (whether Luna and Sol use it is undocumented).
- Current truth vs target: built and verified vs planned in §4. "V2 Step N" vs "S-NN": V2 roadmap vs V3 steps.

## §9 Step specifications

### S-01 — Close V2: verify the final state; owner tags v2-final
Type: chore · Phase: P0 · Branch: none (read-only on `v2`) · Depends on: — · Decision output: I-01 answered

Goal: V2 ends at a known, tagged commit, so V3 starts from a clean, recoverable base.
Why now:
- Observed: the record ends on 2026-09-02 at `v2` HEAD 4b243bb; the V2 Step 5 fix (6ca4c4f) reached `main` but never
  `v2`; the required-fields work on `fix-empty-field-validation` may never have been committed; `main` holds V1 plus six
  V2 PRs (#1–#6), #4 and #6 merged there by mistake (K-205).
- Plausible (unverified): uncommitted work is lost when the owner switches branches to create `v3`.
Decided (binding for this step):
- Started with the bootstrap opener (§0); runs on `v2` under the drafts' R-01 to R-12, §4 and §6. Claude Code changes
  nothing: no doc edit, STATUS or state change (CLAUDE.md §0). The report ends with the Handoff line "r1 · Now S-01
  (report delivered; STATUS written in S-02) · Next S-02 · owner items due: I-19, I-01, I-16, I-02".
- No V2 feature work or hotfix unless the owner decides otherwise in I-01. V2 stays runnable as it is.
- The owner tags `v2-final` on the chosen commit (owner bootstrap checklist, §0). If anything is merged into `v2` after
  the report, a short follow-up re-runs AC-2 on the new HEAD and re-takes the AC-1 line counts and SHA-256s before
  tagging.
Open for proposal: anything else worth recording before the tag.
Out of scope: merging `v2` into `main`; deleting branches; any code or doc edit.
Acceptance criteria:
- AC-1 [static] Report: current branch; `git status`; `git stash list`; untracked files (`git ls-files --others
  --exclude-standard`); HEAD sha and whether it contains 4b243bb (`git merge-base --is-ancestor`); commits on `v2` after
  4b243bb (`git log --oneline 4b243bb..origin/v2`); all local and remote branches with their last commit and whether each
  is merged into `v2`; where `fix-empty-field-validation`, `step-05-health-check-order` (6ca4c4f) and `main` stand; line
  count and SHA-256 of CLAUDE.md and CLAUDE_V2.md, and whether CLAUDE.md contains "Failure scenarios" (VC-01, VC-23,
  VC-24, VC-25, VC-26, VC-27).
- AC-2 [unit] The V2 test suite on `v2` in the V2 venv (its path in the report; the V1 spec describes it). First show by
  grep that the tests use temporary or copied databases (if any test could open data/library.db, stop before running)
  and record the SHA-256 and modification time of data/library.db; then run `PYTHONDONTWRITEBYTECODE=1 <venv>/bin/python
  -m pytest -q -p no:cacheprovider`: count (205 expected; 217 if the required-fields work of VC-01 is on `v2`; VC-09) and
  failures. data/library.db and `git status --short` are unchanged afterwards, else stop (R-10).
- AC-3 [static] For each loose end: options (merge, keep as a branch, record as abandoned) with consequences and a
  recommendation, so the owner can answer I-01.
Evidence to show: the report; the pytest summary.
Rollback: nothing to undo.
Stop conditions: uncommitted changes to tracked files or stashes exist (report and wait; to keep the work without the
terminal: VS Code "Create Branch..." `wip-v2-<date>`, stage only the files the report lists as work to keep, commit,
Publish Branch; for every other listed change the report says whether to discard it (Source Control → right-click →
Discard Changes; never Stash); check out `v2` again, then re-run the S-01 prompt; untracked files are listed but do not
stop S-01); `v2` has commits after 4b243bb that are not understood (report).
Touches: nothing.
STATUS · written 2026-10-16 on v3-step-02-bootstrap, from the S-01 report and its two follow-ups (carried by the S-02 prompt)
Merged: n/a (tag v2-final at 4b243bb)
Result: V2 ends at the annotated tag `v2-final` on 4b243bb; `v3` was created from the tag and is the default branch; `v2`
  was then merged into `main` by PR #19 (merge commit). I-01 answered: option B.
Evidence: - [static] `v2` = `origin/v2` = 4b243bb, clean, no stashes, no commits after 4b243bb (VC-26); 6ca4c4f only on
  `main` and step-05-health-check-order, `v2` keeps the old health_check order (VC-25); the required-fields work was never
  committed, lost (VC-01) — `git status`, `git stash list`, `git log 4b243bb..origin/v2`, `git branch -a --contains 6ca4c4f`
  - [unit] V2 suite on `v2`: 205 passed (VC-09 breakdown confirmed); data/library.db SHA-256 c265d3bd144d04fd9ba214d5140bbd8352acf05c70c3b14a080c4fd59f46158d
  and mtime 2026-08-29 16:35:39 unchanged — `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest -q -p no:cacheprovider`
  - [static] CLAUDE.md 358 lines, SHA-256 = VC-23, no "Failure scenarios" (VC-27); CLAUDE_V2.md 791 lines, SHA-256 = VC-24
Not verified: PR states in GitHub's web UI (no gh CLI; PR refs were read with `git ls-remote`).
Deviations from spec: branch deletion was out of scope, but the owner authorized it (I-01, 2026-10-16): fix-empty-field-validation
  deleted; the review worktree (repaired after the repo moved out of iCloud to ~/Developer/library-tool on 2026-10-16) and its branch removed.
Scope proof: S-01 edited no file; `git status --short` on `v2` listed only the untracked drafts folder.
Current-truth updates: none     Rules/decisions: none     Follow-ups: closed I-01 (in S-02)

### S-02 — Bootstrap the V3 docs and guardrails
Type: docs · Phase: P0 · Branch: v3-step-02-bootstrap · Depends on: S-01, I-01, I-02 · Decision output: states of the decisions
marked "decide at S-02"

Goal: the V3 rules and plan are in the repo, load automatically, and are checked mechanically, before any V3 code.
Why now:
- Observed: the auto-loaded CLAUDE.md on `v2` says "No cloud APIs, ever" and lists Streamlit, qwen2.5vl:3b and Ollama as
  "DO NOT CHANGE"; every V3 session would load rules that contradict V3.
- Observed: V2 lost doc content twice by replacing whole files from stale copies (the Step 19 section in 3ecd15e; the
  Step 21 STATUS in 9342ab1).
Decided (binding for this step):
- Started with the bootstrap opener (§0). The prompt carries S-01's report facts and the owner's I-01, I-16 and I-02
  answers.
- First checks: `v2-final` on origin (`git ls-remote origin 'refs/tags/v2-final*'`) is the commit chosen in S-01, and
  `origin/v3` equals `v2-final^{commit}`; CLAUDE.md and CLAUDE_V2.md have the line counts and SHA-256s that S-01 or
  its follow-up reported (VC-23, VC-24).
- Ledger rows (A.1): MF-51 and PM-13 (this step); K-205 and NQ-14 (tag and default branch set by the owner, §0
  checklist (5)–(6), checked in First checks and AC-5); OD-20 (decision states from I-02).
- `git mv CLAUDE.md CLAUDE_V1.md` with no content change; then copy exactly the three drafts (CLAUDE.md, CLAUDE_V3.md,
  CLAUDE_V3_HISTORY.md) into the repo with `cp` (never retype) and show `shasum -a 256` equal to the drafts. They are new
  files on this branch, so whole-file creation is allowed (CLAUDE.md §5 item 1).
- Then reconcile in place as r2 (`[DOC r2] S-02 reconciliation: ...`): S-01 → Done with its STATUS from the carried
  facts ("Merged: n/a (tag v2-final at <sha7>)"); header "Now: S-02 (In progress)" and Next per §6; decision states from
  I-02, dated with the answer; close I-01, I-02 and I-16 into HISTORY; update the §0 and §7 lines the answers settle
  (naming, owner queue).
- Add a 3-line banner at the top of CLAUDE_V2.md: frozen at `v2-final`, not binding for V3, see CLAUDE.md. No other
  change to CLAUDE_V1.md or CLAUDE_V2.md.
- `.claude/settings.json` (the owner approves the file; a guardrail against habit, not a security boundary) denies at
  least `git` commit, push, pull, merge, rebase, reset, revert, checkout, switch, restore, clean, add, rm and
  cherry-pick; every `git stash` form except `git stash list`; branch deletion, renaming and forcing; tag deletion and
  option-led tag creation (`-a`, `-s`, `-m`, `-f`, `-d`, `--delete`; a bare `git tag <name>` stays forbidden by R-03
  only, because no pattern can deny it while `git tag --list` stays allowed); and `Read(./backend/.env)`. Claude Code
  writes the exact patterns after checking the current Claude Code permissions docs and shows which commands each
  pattern matches.
- Doc lint `tools/check_docs.py`, standard library only (any python3 ≥ 3.9); it reads the three docs from the current
  directory. Conventions: KB = 1,000 bytes; an ID is `[RDSI]-` plus digits, not preceded by a letter, digit or hyphen
  and not followed by a digit. Checks:
  1. the three docs exist; the doc set revision (a line starting `Doc set revision: rN`) is the same in both headers and
     equals the highest N among HISTORY lines starting `## [DOC rN]`; the last non-empty line of CLAUDE_V3.md is exactly
     `END OF CLAUDE_V3.md`;
  2. IDs: each R-, D-, S- and I- ID has exactly one definition: a line starting `- R-nn ` in CLAUDE.md; a table line in
     CLAUDE_V3.md §5 or §7 whose first cell is exactly the ID (`| D-nn |`, `| I-nn |`), or a §6 index line whose second
     cell is exactly the ID (`| n | S-nn |`); or a HISTORY line starting `## [I-nn CLOSED]` (an issue is a §7 row or
     closed, never both). A definition whose text after the ID starts with `RETIRED →` is a tombstone: the ID stays
     defined and is never reused. `[S-nn RECORD]` archives a spec and is not a definition. Every ID cited in any of the three files is defined; each D row has a `## [D-nn]` heading
     in HISTORY; each S row in state Planned, In progress, In review or Done has a `### S-nn` section in §9 or a
     `## [S-nn RECORD]` heading (an owner step may keep its `- S-nn:` outline as its checklist instead); each Proposed S
     row has a `- S-nn:` outline line in §6;
  3. step and decision states come from the §6 and §5 vocabularies (an Accepted state carries a date); the header's Now
     and its state match §6; Next is the lowest-# step other than Now that is Proposed or Planned and not of type owner;
  4. every Done step whose spec is still in §9 has a STATUS (from "STATUS ·" to the next heading) whose "Merged:" value
     does not start with "—" and which has a "Not verified:" line; neither its Merged: nor its Result: line says
     "pending merge" or "not started"; at most 15 non-blank lines, not counting lines that start with "Later evidence" or
     "Correction" and their indented continuation lines; §9 holds at most two Done specs;
  5. against a base (`--base <ref>`, default `git merge-base HEAD origin/v3`, used in CI; `--base-dir <folder>` in tests;
     both feed the same comparison): if a doc is absent at the base or the base CLAUDE.md has no "Doc set revision" line,
     print "bootstrap" and skip this item; otherwise the base HISTORY is a byte prefix of the working HISTORY, every ID
     defined in any base file is defined in some working file (closing an issue or archiving a spec passes), and if any
     of the three files changed, the revision went up;
  6. failures: `(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}`; a case-insensitive `api_key` set with `=` or `:` to a quoted
     value not starting with `<`; a host name made of a subdomain plus one of the suffixes proxy.runpod.net,
     trycloudflare.com, ngrok.io, ngrok.app, ngrok-free.app, loca.lt (the bare suffixes in this line pass); IPv4
     addresses with a port, except 127.0.0.1. Warnings, which never fail: URL hosts
     outside the "Documentation domains" line of HISTORY `[DOC r1]` and api.openai.com;
  7. budgets: CLAUDE.md ≤ 200 lines and ≤ 20 KB; CLAUDE_V3.md warns above 115 KB and fails above 135 KB; lines ≤ 220
     Unicode characters in CLAUDE_V3.md and HISTORY outside tables and code blocks.
- Auto memory: list Claude Code's auto-memory notes for this repository; propose deleting or marking [V2-only] notes
  about RunPod, Ollama, Streamlit and PP-OCRv5; apply the deletions the owner approves.
Open for proposal: lint design and messages; extra checks; anything in the drafts that conflicts with itself or the repo.
Out of scope: code outside `tools/`; V2 files beyond the banner; README (S-31).
Acceptance criteria:
- AC-1 [static] Before the owner stages anything, `git status --short` shows exactly `R  CLAUDE.md -> CLAUDE_V1.md`,
  ` M CLAUDE_V2.md` (+3 lines), `?? .claude/` (or `?? .claude/settings.json` if a file under `.claude/` is already
  tracked), `?? CLAUDE.md`, `?? CLAUDE_V3.md`, `?? CLAUDE_V3_HISTORY.md` and `?? tools/`, plus only untracked entries
  already listed in S-01's report; `git status --short -uall .claude tools` lists only `.claude/settings.json`, files
  under `tools/` and `.claude/` entries already listed in S-01's report (the PR will show CLAUDE.md rewritten and
  CLAUDE_V1.md new; `git log --follow` keeps the V1 history).
- AC-2 [static] One diff per doc against its draft, captured before the S-02 STATUS is written, shows only the
  reconciliation edits.
- AC-3 [static] The doc lint passes; a copy of the working docs in a folder under `tools/`, linted from that folder with
  `--base-dir <drafts>` (so only the seeded fault differs), fails with the expected item for each of five seeded faults:
  a deleted definition (items 2 and 5), a dangling reference (2), an edited HISTORY entry (5), a forbidden pattern (6),
  an ID removed with all its citations (5); no repository or commit is created; the copy is then deleted.
- AC-4 [static] A general-purpose subagent (fresh context; CLAUDE.md loaded) given only "Read CLAUDE.md and CLAUDE_V3.md
  fully — expect r2" states, without reading code or HISTORY: the current step and its acceptance criteria; the binding
  IDs for it; what must not be re-proposed; the open High issues; how to run the doc lint. Its answer is in the report.
- AC-5 [static] `git remote show origin` shows HEAD branch `v3`; `git commit --dry-run -m test` is refused by the deny
  rule (if it is not refused, the owner restarts Claude Code in the repo and AC-5 is re-run in a follow-up prompt;
  R-03 allows this dry run, which creates no commit); the approved auto-memory deletions are applied.
Evidence to show: the diffs; checksums; lint output (pass and seeded failures); the subagent's answer.
Rollback: revert the PR; `v2-final` is untouched.
Stop conditions: CLAUDE.md or CLAUDE_V2.md on the branch differs from what S-01 or its follow-up reported (VC-23,
VC-24), report before `git mv`; a draft conflicts with itself or the repo: list it as a proposed I-row and continue, unless it changes an
action of this step (then stop); the lint would need a dependency, stop.
Touches: root docs, `.claude/settings.json`, `tools/`; outside the repo, only the auto-memory notes the owner approved
for deletion or marking. Must not touch: anything else. R-12 does not apply to the copies.
STATUS · written 2026-10-16 on v3-step-02-bootstrap; updated 2026-10-17 (AC-5 completed)
Merged: PR #20 · c6e5b73 · 2026-10-17
Result: The V3 rules, plan and records are in the repo at r2 and load automatically; a stdlib doc lint checks them; deny rules guard git habits.
Evidence: - [static] AC-1 `git status --short`: `R  CLAUDE.md -> CLAUDE_V1.md`, ` M CLAUDE_V2.md` (+3 lines), `??` .claude/, CLAUDE.md,
  CLAUDE_V3.md, CLAUDE_V3_HISTORY.md, tools/ and nothing else; drafts copied with `cp`, `shasum -a 256` equal; v3-drafts/ deleted
  - [static] AC-2 one diff per doc against its draft, taken before this STATUS: only the [DOC r2] reconciliation edits
  - [static] AC-3 `python3 tools/check_docs.py` (python 3.9.6) → PASS, r2, 134 IDs, item 5 "bootstrap"; a copy under tools/ linted
  with `--base-dir` the drafts failed the five seeded faults in items 2+5, 2, 5, 6 and 5 as expected; copy deleted; no repo or commit
  - [static] AC-4 a fresh subagent named Now S-02 and its ACs, the binding IDs, the rejected alternatives, the 17 open H issues and the
  lint command · AC-5 `git remote show origin` → HEAD branch v3; `git commit --dry-run -m test` refused by the deny rule; the approved auto-memory deletions applied (5 files)
Not verified: `Read(./backend/.env)` not exercised (no such file; R-11).
Deviations from spec: drafts in the repo (v3-drafts/, owner), deleted after AC-2/AC-3; extra deny patterns; R-12: ~673 changed lines (lint 466), owner-accepted
Scope proof: `git status --short` → the AC-1 list; untouched: V2 runtime, eval/, CLAUDE_V1.md content (SHA-256 = VC-23)
Current-truth updates: none (CLAUDE.md §7 and CLAUDE_V3 §4.2 already name tools/check_docs.py and .claude/settings.json)
Rules/decisions: R-10 exception; D-03, D-04, D-05 clauses; 16 D states (I-02)     Follow-ups: opened I-36, I-37, I-38 · closed I-01, I-02, I-16

### S-03 — OpenAI account, dev project, key and limits (owner)
Type: owner · Phase: P0 · Branch: — · Depends on: I-03 · Decision output: I-03 (dev part) answered

Goal: a dedicated, budget-capped OpenAI project and key exist, so the spike and the evaluation run safely.
Checklist (owner, in the browser):
1. An OpenAI Platform organization with billing; buy at least $5 of credit (Build tier; GPT-6 models are not available on
   the Free tier).
2. A project for development and evaluation with a hard monthly spend limit (Project settings → Limits → Spend;
   "Enforce a hard limit" on; proposed $20) and alerts at 50% and 80% to a mailbox you read.
3. A project API key with an expiry date (proposed 90 days); note the date for `OPENAI_KEY_EXPIRES`. Keep the key in a
   password manager until S-04 asks for it; never paste it into a chat, a prompt or a document.
4. Later, before the pilot: a separate production project with its own key, limit and alerts (I-03).
Done when: the owner confirms items 1–3 to the planning chat; Claude Code records the result (never the key) at its next
doc edit.

### S-04 — Abstract feasibility spike (indicative)
Type: measure · Phase: P0 · Branch: v3-step-04-feasibility-spike · Depends on: S-02, S-03, S-36 · Decision output: go, gray or stop

Goal: learn cheaply, before the ground-truth and build work, whether OpenAI can transcribe this library's Arabic abstract
pages verbatim, and collect the live facts the adapter needs.
Why now:
- Observed: V2 moved the abstract off vision-language models because they rewrote, translated, summarised or looped (V2
  Steps 10, 18, 20); D-02 puts it back on OpenAI.
- Observed (third party, 2026-10-07): the only readable public GPT-6.x Arabic OCR comparison found is gpt-6.1-sol at 4.3%
  CER on 10 pages (8 scans, 2 phone photos; called through OpenRouter, effort low, no `detail`; word recall 0.81–0.87 on 4
  of 10 pages). A vendor benchmark (2026-10-06) also scores "GPT Astra" and charts Sol and Luna scores that could not be
  read; no readable number was found for gpt-6-luna.
Decided (binding for this step):
- Prerequisite (owner, before the prompt): install Python 3.14 with the python.org macOS installer.
- Ledger rows (A.1): L.4 M7 (per-page edits measured in AC-1); MF-05 (the spike precedes field-contract@v1 by design and
  is indicative only).
- Order: (1) `.gitignore` entries for `backend/.venv`, `backend/.env`, `backend/var/`, `eval/runs/*/raw/`, `eval/holdout/`;
  `backend/.env.example` (names only); the venv; show `git check-ignore -v backend/.env`; (2) stop with "Owner action: in
  VS Code copy backend/.env.example to backend/.env, paste the key, save, then reply 'key added'"; (3) live calls. Never
  read or print backend/.env (R-11).
- Inputs: the single Arabic abstract pages of items 02, 03, 04 and 10 (V2 PP-OCRv5 accuracy 95.1, 92.7, 80.5, 92.2;
  mean 90.1%; abstract_acc@v1 on ds@v1); the English abstract page of item 11; cover and title page of items 02 and 13
  for one metadata call each. The run folder lists the files used; if item10 holds more than one abstract image, use
  the Arabic page and report the others (VC-19).
- gpt-6-luna and gpt-6.1-sol at effort low, two runs each (plus one Sol run at medium if Sol at low lands in the gray
  zone); images prepared as in §4.4 with pi-heif 1.4.0 (pillow-heif if pi-heif fails to install or decode); the request
  contract of §4.5 with `max_output_tokens` 25,000; schema AbstractPageV1 and a draft MetadataV1; read only `output_parsed`.
- Score with V2's metric copied unchanged into the spike folder (provenance header; R-25 forbids importing V2 runtime);
  word recall and deletion runs as defined in §3.2. Redact error bodies before writing them.
- Code in `backend/spikes/s04/` (script, README, `requirements.txt` with == pins; lockfile tooling is chosen in S-07).
  Scores, usage and latency go to `eval/runs/spike-s04-<date>/`; raw outputs to its gitignored `raw/` folder (R-10).
- Budget: under $2 in total (expected; Sol dominates). Stop at $3.
Open for proposal: script structure; extra checks that cost almost nothing.
Out of scope: product modules (settings, adapter, pipeline); prompt tuning beyond one sensible prompt per call type; any
model decision (D-06 needs S-15).
Acceptance criteria:
- AC-1 [eval, live] Per page, model and run: abstract_acc@v1, word recall, longest deletion run, output length vs
  reference, page_status, signs of translation, summary or repetition, latency, tokens (input, cached, cache write,
  output, reasoning) and cost, next to the V2 score. Labelled indicative: 4 Arabic pages, 2 runs, ds@v1.
- AC-2 [integration, live] Live facts for both models: structured output with images works; `detail="original"` accepted;
  `response.model` and `service_tier` returned; whether `text.verbosity` is accepted on an abstract call;
  `cache_write_tokens` with default caching vs explicit mode without breakpoints; billed image tokens per image size;
  exact codes of any 4xx; whether each model page carries a preview label.
- AC-3 [static] Verdict per model on the mean over runs of the 4 Arabic pages: go if ≥ 88.1% (V2 on the same pages − 2.0)
  and no catastrophic page (§3.4 G-A list, deletion runs included); gray if ≥ 85.0% and < 88.1% (continue only after the
  owner reviews the per-page diffs and records the D-02 exit path); stop if < 85.0% or any catastrophic page. At least one go
  → continue; otherwise the owner decides before more P1 work.
- AC-4 [static] Total spend from the usage fields × the §4.15 prices; the owner's dashboard figure, if given later, is
  recorded as later evidence.
Evidence to show: the results table; the live-facts table; total cost; scope proof (Appendix A.2).
Rollback: delete `backend/spikes/s04/` and the run folder; nothing depends on them.
Stop conditions: an error class not listed in §4.6 appears, report; spend passes $3, stop; a model is not available to the
project, stop.
Touches: `backend/` (new), `.gitignore`, `eval/runs/`. Must not touch: the V2 runtime, `eval/item*/`.

### S-05 — Inventory the V2 code for porting (read-only)
Type: diagnose · Phase: P0 · Branch: v3-step-05-v2-inventory · Depends on: S-02 · Decision output: none

Goal: every V2 fact the port relies on is confirmed from the code with file:line evidence before V3 code is written.
Why now: the plan was built from chat history. Observed: the project copies of the V2 docs lagged the repo (Step 21
STATUS; CLAUDE_V1.md §2/§8); several facts were never confirmed (ledger VC-01 to VC-35 in HISTORY).
Decided (binding for this step):
- No code or test files are created (R-04); read V2 files on this branch or with `git show v2-final:<path>`.
- Exception to R-25 for this step only: V2's own suite may be run unchanged with the V2 venv (`pytest --collect-only -q`,
  then `pytest -q`), with the R-10 precautions of S-01 AC-2. VC-06 is answered by reading the code path.
- Real-database facts (VC-14, VC-32) come from a copy and are reported as schema, row counts and key names only, never
  field values (R-10).
- Ledger rows (A.1): every VC row (AC-1); K-35, K-100 and K-104 (AC-1, AC-2).
Open for proposal: how to present the port map.
Out of scope: porting; fixing V2; judging V2 quality.
Acceptance criteria:
- AC-1 [static] Every VC item in the HISTORY ledger is answered as confirmed, different (with the real value; for URLs,
  hosts and personal data only their kind: R-10, R-11) or not found, with file:line or command output, in
  `[S-05 FINDINGS]`, including the items settled in S-01 and S-02.
- AC-2 [static] A port map: for each module, test file and asset marked PORT-CODE in the ledger: public functions, line
  count, dependencies, the tests that cover it, its V3 destination (§4.2), and any NC-list item found inside it.
- AC-3 [static] A V2 fact that changes a V3 spec is corrected in place in that spec (not Done, so allowed) and listed;
  each contradiction becomes an I-row; anything that affects §2 or §3 is flagged as an owner question.
Evidence to show: the findings table; scope proof (docs only).
Rollback: revert the PR (docs only).
Stop conditions: a V2 fact contradicts a binding R- entry or an Accepted D- entry, stop and report.
Touches: CLAUDE_V3.md, CLAUDE_V3_HISTORY.md. Must not touch: everything else.

### S-06 — Library, network and IT fact-finding (owner)
Type: owner · Phase: P0 · Branch: — · Depends on: — · Decision output: inputs to I-03, I-11, I-12, I-14, I-15

Goal: the facts that can stall deployment for weeks are known early, before the deployment decision.
Checklist (one visit of about an hour, plus three messages):
1. Network: on a library PC, open https://api.openai.com/v1/models in Edge or Chrome. A JSON error about a missing API key
   means the API is reachable; a block page, certificate warning or timeout means it is blocked. Click the padlock and
   note the certificate issuer (not a public authority → TLS inspection). Note whether the browser uses a proxy (Windows
   Settings → Network → Proxy) and any PAC address. If Command Prompt is available, run
   `curl.exe -sS https://api.openai.com/v1/models`. If a central server is a candidate, repeat these checks on it.
2. Publicity: for 5 eval theses, check what the library website shows (author, supervisor, abstract; any student ID).
3. Approval: send IT or data governance a short description (what is sent, to whom, processed by OpenAI outside Saudi
   Arabia, `store=false`, abuse-monitoring retention as in §4.10, not used for training) and ask whether a pilot is
   allowed and which approval it needs.
4. Capture: watch a librarian photograph 3 items on their own phone and move the photos to a library PC; time each step;
   note the phone model, file format and size, and the transfer method.
5. Throughput baseline: time one fully manual Midad entry; time the review, proofreading and pasting of 2 saved V2
   outputs into the Midad form (without saving, if the form allows); ask what success means to the library.
6. Midad: ask the Midad administrator whether Midad imports MARC21 (ISO 2709 or MARCXML) or CSV, and how Midad records
   the language of a title that carries an English line; screenshot the cataloguing form in field order.
7. Library PCs: browser versions (`edge://version`, `chrome://version`); screen resolution; whether a saved file survives
   a reboot; whether staff may run local programs or servers.
8. Ownership: who would pay for production use; ask the KKU IP office for a written note before accepting university
   hosting, money or staff time.
Done when: answers, or "asked, waiting", are given to the planning chat; Claude Code records facts in §1.2 and §4.16
(people by role, never by name: R-10) and questions in their I-rows at its next doc edit.

### S-36 — Bind the docs to Claude (Anthropic) as the only model provider
Type: docs · Phase: P0 · Branch: v3-step-36-claude-provider · Depends on: S-02 · Decision output: the new D-rows B1–B5 of
HISTORY `[S-36 FINDINGS]` part B (they supersede D-02, D-06, D-12, D-15, D-16 and D-17)

Goal: after S-36 the docs bind Claude (Anthropic) everywhere: provider, models, request contract, image limits, errors,
costs and the owner's Console setup; no binding text still requires OpenAI.
Why now:
- Observed: the owner switched the model provider from OpenAI to Claude and dropped the model comparison (owner,
  2026-10-19, explicit; decisions a–g in `[DOC r3]`); D-02's revisit trigger "the owner asks" fired (R-08).
- Observed: 95 lines in CLAUDE.md (6) and CLAUDE_V3.md (89) name OpenAI, its models, API, parameters or prices (AC-2
  grep at r3; impact map, `[S-36 FINDINGS]` part A); S-03 and S-04, the next steps, would follow them as written.
- Observed (third party, results 2026-10-07; part C, F22): the only public Claude number on Arabic printed pages is
  Opus 5.5 on 10 real scans, one run (CER 2.8% normalized, 6.6% raw); there is none for Sonnet 5.5, the default.
Decided (binding for this step):
- The owner decisions a–g of `[DOC r3]`. Prerequisite (owner, before the build round): S-03 done as the Console checklist
  of part A (rows S03-1 to S03-4) and its results reported; the build prompt carries them and the owner's answers to the
  questions of the spec-round report (B3–B5 acceptance, R-12, fallbacks, key names, the D-13 trigger).
- Supersede, never rewrite: D-02 (by B1), D-06 (by B2), D-12 and D-16 (by B3), D-15 (by B4) and D-17 (by B5) become
  Superseded; B1–B5 get the next free D numbers in that order (30 at r3) and `## [D-nn]` records with Supersedes lines.
  Every Rejected item of a superseded row reappears in its successor (Surya OCR 2: never re-propose), except items about
  OpenAI models and APIs, which `[DOC rN]` lists as moot under B1 (the superseded row keeps them). D-05, D-10, D-13,
  D-18 and D-24 get the wording edits of part A; D-25's row stays and `[DOC rN]` records that the screen, selection and
  tie-break of its record no longer apply (B2).
- Exit path (B1; replaces D-02's, chosen before S-15 in I-06): (a) the abstract labelled a draft to proofread;
  (b) claude-opus-5-5 or claude-fable-5-1 for the abstract only, the owner accepting the cost explicitly; (c) metadata
  only, with manual abstract entry; (d) reopen the provider decision (OpenAI as the alternative). Rejected: a
  cross-provider comparison and a multi-model selection run (owner, 2026-10-19); Gemini (owner, 2026-10-10); PP-OCRv5
  for the abstract; Surya OCR 2 (owner: never re-propose).
- CLAUDE.md: R-11, R-14, R-19, R-24, R-25, R-32 and the §4 live/stub row as in part A. R-11 adds: the key is never
  exported in a shell profile or a terminal session, only placed in backend/.env (or the OS keyring) and loaded by the
  app at runtime; Claude Code would use an `ANTHROPIC_API_KEY` from its environment instead of the owner's subscription
  once approved, and the plan's API credits do not cover Claude Code (F18, F21).
- CLAUDE_V3: every part A row is applied, or listed in `[DOC rN]` with the reason it deviates. External facts come only
  from part C (verified 2026-10-19); a fact added later is verified on Anthropic's pages and dated; unverified stays marked.
- Two new I-rows (part A, N1 and N2): the credit expires each billing cycle with no rollover; the credit belongs to the
  owner's personal plan (continuity; production needs another payer, I-03).
- Doc lint item 6: api.anthropic.com is always allowed next to api.openai.com; the "Documentation domains" lines of every
  `[DOC rN]` entry are read, so `[DOC r3]` adds hosts without editing `[DOC r1]`; the warning for a missing line names
  all entries. The S-02 spec keeps its text (Done).
- Kickoff of the build round: the lint warns on size after this spec, so CLAUDE.md §5 item 12 compacts (S-01 first).
- Ledger rows: none names S-36; rows homed to the superseded D-rows keep their homes, and `[DOC rN]` records that those
  homes resolve through B1–B5 and that class RE-VALIDATE now means re-measure with Claude.
Open for proposal: wording; anything part A missed; provider-neutral setting names (`PROVIDER_API_KEY` and siblings, so
no environment ever holds an `ANTHROPIC_API_KEY`); how §3.4 keeps a noise margin once selection is gone.
Out of scope: code, prompts, schemas, the eval set, `.claude/settings.json`; edits to HISTORY entries other than new ones;
Done specs (S-01, S-02); any model call.
Acceptance criteria:
- AC-1 [static] `python3 tools/check_docs.py` passes with no item 6 warning for a host on any "Documentation domains"
  line; seeded copies under tools/ (deleted afterwards) show: a host listed only in a later `[DOC rN]` line → no warning;
  an unlisted host → one warning; api.anthropic.com → no warning; a synthetic `sk-ant-` string of 24 characters → failure.
- AC-2 [static] `grep -n -E 'OpenAI|openai|OPENAI|gpt-6|GPT-|Luna|Sol\b|Astra|astra|Responses|store=false|detail|
  verbosity|patch|reasoning\.effort|max_output_tokens|output_parsed|X-Client|cache_write' CLAUDE.md CLAUDE_V3.md` (one
  pattern; the owner's list plus the upper-case and parameter names it misses): every remaining hit is history (a
  Superseded row, a Done spec, exit option (d), a rejected alternative) or is listed in the report with its reason.
- AC-3 [static] Each superseded row reads "Superseded (by D-nn)"; each B row has a HISTORY record whose Supersedes line
  names its predecessors; every Rejected item of a predecessor appears in its successor or in the moot list.
- AC-4 [static] A fresh general-purpose subagent given only "Read CLAUDE.md and CLAUDE_V3.md fully — expect r<N>" (N =
  the build round's revision) names the provider, the default and escalation models, what S-03 and S-04 do, and finds no
  instruction that still requires OpenAI; its answer is in the report.
- AC-5 [static] Changed lines per file against R-12, with the archival moves counted apart.
Evidence to show: the diffs; lint output with the seeded results; the grep with reasons; the subagent's answer.
Rollback: revert the PR (docs and the lint only).
Stop conditions: an official page now contradicts a part C fact that a decision rests on (record it and stop); a change
needs code, a dependency or a model call; the S-03 results are missing or contradict the checklist.
Touches: CLAUDE.md, CLAUDE_V3.md, CLAUDE_V3_HISTORY.md, tools/check_docs.py and its seeded test copies (deleted after
AC-1). Must not touch: everything else.

## Appendix A — Templates

A.1 Step spec (at most about 60 lines; plain words; no emojis in states):
```
### S-NN — <imperative title>
Type: build|fix|diagnose|measure|docs|chore|owner · Phase: Pn · Branch: v3-step-NN-<slug> · Depends on: S-.., I-.., D-..
Decision output: D-.. (if the step must produce one)
Goal: one sentence, user-visible outcome.
Why now: the problem with evidence; risks labelled "Observed: ..." or "Plausible (unverified): ...".
Decided (binding for this step): constraints, each citing D-/R- or "owner, <date>".
Open for proposal: what Claude Code designs or proposes; a "Suggested approach (non-binding)" if useful.
Out of scope: explicit list; anything else found → proposed I-row.
Acceptance criteria: AC-1 [tag(, live|stub)] testable pass condition ... (each AC names its evidence type)
Evidence to show: commands, artifacts, eval run ids, scope proof (A.2).
Rollback: how to undo safely (revert the PR, a config flag, a migration backup).
Stop conditions: "If <premise> is false / a dependency or schema change is needed / an AC cannot be evidenced → stop."
Touches (expected): modules. Must not touch: list.
STATUS: written per A.2 once the ACs are evidenced.
```
Definition of ready (checked before a step moves to In progress): dependencies Done; blocking questions answered or
explicitly deferred; every AC has an evidence tag; rollback and stop conditions filled in; every HISTORY ledger row
homed to the step is cited in the spec. Diagnose steps deliver a Findings block (hypotheses, evidence,
conclusion, next steps), recorded as `[S-xx FINDINGS]`. Measure steps fill the pre-registration checklist (A.3) in the
spec before any run. Corrections to a not-Done spec are made in place and listed in the `[DOC rN]` entry.

A.2 STATUS (at most 15 lines):
```
STATUS · written <YYYY-MM-DD> on <branch>
Merged: — (filled at kickoff reconciliation: "PR #nn · sha7 · date", "n/a (owner step)" or "n/a (tag v2-final at sha7)")
Result: 1–2 sentences, user-visible.
Evidence: - [tag] <result> — `<command>`   - [eval] ds@vN, <metric>@vN, n=<n>: <headline> vs <baseline run id> — <path>
Not verified: <what, why, I-xx> (or "none" only if true)
Deviations from spec: none | <item — reason — D-xx>
Scope proof: `git status --short`, `git diff --name-only <step base>`, `git ls-files --others --exclude-standard` →
  <files>; untouched: <critical paths>
Current-truth updates: <sections changed>
Rules/decisions: R-.. / D-.. added or changed     Follow-ups: opened I-.. · closed I-..
```
Later evidence is appended ("Later evidence (rN, date): ..."); a false statement gets "Correction (rN, date)".

A.3 Measurement pre-registration checklist (filled in the spec of every measure step before any run): datasets and
versions; configurations and run counts; run order and seed; metric versions and normalizations; which fields each gate
pools (composed title? language?); how null truths count; denominators (item-runs or field-runs); "pooled" definitions;
how suspect, infrastructure, configuration and billing outcomes are counted; noise margin and tie-break; gate
thresholds; stop and abort rules; budget, headroom and key expiry (the owner's dashboard check); the price table
re-read from OpenAI's pricing page (date); what is reported but not gated.

A.4 Issue row: `| I-xx | question|risk|bug|debt | H|M|L | summary | next action | blocks |`. Every finding from Claude Code,
the planning chat, a review or the owner gets an I-row or a "dismissed: <finding> — <reason>" line in a `[DOC rN]` entry.

END OF CLAUDE_V3.md
