# CLAUDE_V3.md — Library Tool V3 · Plan of record

Doc set revision: r26 · 2026-11-07 · Now: S-10 (In review) · Next: S-04
Rules: CLAUDE.md (auto-loaded) · Full records: CLAUDE_V3_HISTORY.md, then CLAUDE_V3_HISTORY_2026Q4.md · Frozen: CLAUDE_V2.md, CLAUDE_V1.md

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
  of scope with a reason), fills Touches, Rollback and Stop conditions from the code, estimates each build round's
  changed lines with the docs included and plans the rounds (R-12), sets the step Planned and stops; the owner commits
  the spec. (2) One or more build rounds, as the spec plans them: prompt "now S-NN: build" ("round k of n" when there are
  several); Claude Code implements, writes the STATUS ("round k of n, In progress" until the last round, then In review)
  and stops; a round runs to its end and reports its R-12 count, never stopping or moving work over it (owner,
  2026-10-30). The owner commits each round; after the first, the owner opens the PR into `v3` (a Draft while rounds
  remain) and CI must be green; after the last, the owner merges on green.
- The planning chat never edits these docs. It trusts only the revision, Now and Next from Claude Code's latest report
  and text Claude Code quoted; otherwise it asks Claude Code to quote the block. The owner replaces the copies in the
  claude.ai Project when S-02 merges (removing the old V1 `CLAUDE.md` and the CLAUDE_V2 copies) and at each phase exit.
- Canonical prompt (V2 format approved by the owner; the revision check is new, I-02): (1) "Read CLAUDE.md and
  CLAUDE_V3.md fully — expect r<N>; now S-<NN>" plus one clause on what is new; (2) branch and its state; (3) one-line
  scope; (4) numbered points; (5) "Show me:" bullets: the standard report (CLAUDE.md §6) plus step-specific items;
  (6) "Stop there. Do NOT commit — I commit manually via VS Code." Cite rule IDs instead of restating rules. No
  `=== … ===` sections or "HOW TO READ THIS PROMPT" block; suggest, don't dictate the implementation.
- Bootstrap opener and owner bootstrap checklist (S-01 and S-02 only, both Done): moved verbatim to HISTORY `[DOC r8]`
  (CLAUDE.md §5 item 12).
- Naming (accepted, I-02, 2026-10-16): integration branch `v3`; step branches `v3-step-NN-slug`; commits `docs(v3-sNN): ...`,
  `feat(v3-sNN): ...`, `fix(v3-sNN): ...`, `test(v3-sNN): ...` (short plain titles, whole files); one commit per round
  (spec round, build round, each follow-up round) holding all its changed files, its body listing the topics as bullets
  (owner, 2026-10-29); PR title "V3 S-NN — Title"; body: Goal / Changes (N files) / Results / Scope / Refs (Implements
  S-NN · D-.. · closes I-..). Claude Code supplies the round's commit and the PR text in its report (CLAUDE.md §6).
- Templates: Appendix A (step spec, STATUS, measurement pre-registration). Decision-record template: HISTORY header.
- Citations (decision 2 (a) of `[DOC r26]`, owner, 2026-11-07): "decision k (x) of `[DOC rN]`" names the decision that
  the `[DOC rN]` entry records, which is the session that wrote the owner's answer down, never the round whose report
  asked it; so no two citations read alike.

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
- A second model provider or fallback routing, including Anthropic's server-side `fallbacks` (off everywhere, D-30)
  [D-30 trigger]. Streaming, SSE or WebSocket progress [polling inadequate].
- The Message Batches API (half price; an eval-only path is barred by R-22), the Files API, server tools, Managed
  Agents, fast mode (Opus 5.5 at twice the price) [a measured need and a retention review].
- Installer, code signing, auto-update, desktop shell [S-24 decided and IT has answered]. A native mobile app, offline
  or PWA mode [the capture path chosen in S-24 needs it].
- Field crops, bounding boxes, crop-and-rerun, post-correction [measurement shows a specific need].
- PDF lookup, RAG search, server sync [after the pilot, I-18]. External observability stacks [local logs insufficient].
- ORM, Alembic, Celery, RQ, Redis, Huey [a second server process or another database is decided].
- Visual polish beyond porting the Huna Aseer design [after the pilot]. An i18n framework or English UI [a second customer].
- Toolchain upgrades inside feature steps [a dedicated upgrade step].
- Never: model-reported confidence as a trust signal; agent frameworks (the pipeline is plain sequential code);
  classification (DDC) and barcodes; calendar conversion or normalization of stored values (R-17).

## §2 Field contract

Version: field-contract@v0 (V2's binding rules, the owner's answers of 2026-10-29 and the open questions in I-04). It
becomes @v1 when every I-04 item is answered, before S-11 writes prompts and before S-12 repairs the ground truth. After v1 a change needs a new version, a
ground-truth update and re-scoring of stored runs; new model runs only if the extraction output changes.

| Key | Definition (binding) | Source | Format and null policy | Open in I-04 |
|---|---|---|---|---|
| title | The title exactly as printed, original script. Extracted in three parts: `title_main`, `title_subtitle`, `title_parallel` (the same title in another language). Code composes `title` by the title rule (D-14); `title_parallel` is always kept and shown to the reviewer. | cover, title page | text; null if not visible; required to save | which parts form `title` and how they are joined (proposed: main + subtitle, newline-joined) |
| author | The student's name as printed under «إعداد» or its equivalent, original script, space for space: «عبدالرحمن» and «عبد الرحمن» are different values (owner, 2026-10-29; ds@v2 references follow the image, I-05). Never the label words; never a cited or studied author. | cover, title page | text; null if absent; required to save | degree suffixes such as "MSc" |
| supervisor | The supervisor's name as printed under «إشراف», original script, space for space as for author (owner, 2026-10-29). | cover, title page | text; null if absent (books) | keep academic rank as printed; several supervisors (plausible, unverified): proposed all names in printed order, one per line |
| year | The year exactly as printed, in any script and format (both calendars if both are printed), trimmed. Never converted or coerced to a number. | usually the cover bottom; title page | text; null if absent | — |
| college | As printed, never translated. | cover, title page | text; null if absent | required or optional; Arabic or English name on English theses |
| department | As printed (below the college), never translated. | cover, title page | text; null if absent | as for college |
| abstract | The full abstract page or pages transcribed verbatim, top to bottom: header block, body, keywords, in the original language(s). Never translated, summarised, shortened or corrected. One transcription per page, joined in page-index order (abstract_page 0, then 1) with a blank line. Shown only when every page succeeded. | abstract pages | text; empty or null when no abstract page was given | maximum pages (V2: 1–2); order of bilingual pages; keep a student ID line printed in the header |
| language | Binary helper derived in code, never asked of the model; its one use is choosing Midad's Arabic or English cataloguing template (owner, 2026-10-29). Arabic and Latin letters are counted as V2 counts them (`[S-05 FINDINGS]` VC-08); every other character is ignored. (1) In `title_main`, a script with at least 70%† of the letters decides; (2) otherwise the same count over `college` and `department` together decides; (3) otherwise null, and the reviewer picks Arabic or English. Flag `language_conflict` when (1) decides and college and department, counted as in (2), give the other script; the title wins. V2's `mixed` (its 15% rule) is not carried: it came from the parallel-language line inside V2's titles (`[DOC r8]`); stored V2 values stay as they are (R-17, I-46). | derived: `title_main`, then `college` and `department` | arabic, english or null (the reviewer picks) | — (answered 2026-10-29) |

General rules: not visible means null, never a guess; values are stored exactly as returned or typed (R-17); a label
word inside a value is an error that code flags; the model is told to use only what is printed on the pages.

Inputs per item, by role, never by position (owner, 2026-10-29): `title_page` (required: the primary source, as RDA
orders the sources, title page first and cover after; `[DOC r8]`), `cover` (optional; it stands in for the title page
when a book has none or it is damaged), `abstract_page` 0–2 (maximum per I-04). Accepted: JPEG (including MPO), PNG,
WEBP, HEIC/HEIF, detected by content, never by extension (iPhone HEIC files are often named .jpg). One config source
drives the UI hints and the API limits.

Save rules: title and author are required (whitespace only counts as empty; I-04 may add fields); other fields may be
null and are shown in an honest null state. Duplicates warn and never block: fuzzy similarity ≥ 0.90 on both title AND
author (measured on V2's real rows; re-measure on V3 data, I-10). Duplicate matching uses V2's own normalizer (ported in
S-08), which deliberately differs from the scoring normalization of §3.2.

## §3 Measurement

3.1 Dataset. `eval/item01`–`item15` is the dev set: books, master's and PhD theses, Arabic and English; 48 phone photos
at `v2-final` (HEIC files named .jpg, 9:16, up to 4536×8064 px); abstract pages on items 01–12, none on 13–15; two-page
abstracts on 01, 05, 06, 08, 09, 12 (01, 06, 08, 09 bilingual). A 49th photo, item10's second abstract image
(abstractEN.jpg), was deleted in V2 Step 20 and exists only in git history; whether it returns is an open owner
question (I-05; `[S-05 FINDINGS]` VC-19).
- ds@v1 = eval/ at `v2-final`. Known defects: item01's college reference is wrong; the references of 01, 06, 08, 09
  hold one language of a two-language abstract (Arabic on 01 and 09, English on 06 and 08); `year` is stored as a
  number, not a string, in items 05, 11 and 12; every abstract reference is stored as one line, with no page separator;
  conventions unsettled (name spacing, degree suffixes, Arabic or English college and department names, letter case).
  The abstract references were transcribed with an AI assistant and never fully proofread against the images.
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
- `abstract_acc@v1`: accuracy = 1 − CER on L1+L2 text, clamped to [0, 1]; V2's metric code ported unchanged in S-08
  (backend/evals/abstract_metric.py, Levenshtein and 1 − CER in libtool/domain/edit_distance.py; empty-text semantics
  confirmed in S-05). "Pooled" = total edits over total reference characters.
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
which were deterministic) are re-scored on ds@v2: B_abs (pooled); B_abs_ar over the 8 Arabic pages (page 1 of 01, 06,
08 and 09; the single pages of 02, 03, 04 and 10), since V2's joined outputs split back into pages unambiguously
(`[S-05 FINDINGS]` VC-35); B_meta. Caveat: in that July run metadata came back empty on item07 and all null on items 03
and 12, so B_meta uses only the 12 items with valid V2 metadata, B_abs only the 17 pages with a V2 output (all but
item07's page), and candidates are compared on the same subsets. V2 headline, history only: abstract accuracy 94.9%
mean on single-language items (ds@v1, one run, 2026-09-01).

3.4 Decision rule (D-31). The owner fixes the numbers and the pre-registration checklist (A.3) in the S-15 spec before
any run (I-06); the shape, the tie-break and the split rule below are decided (owner, 2026-10-19 and 2026-10-23).
- A setup is a model with its effort and thinking mode for one component (metadata or abstract); a configuration is a
  metadata setup plus an abstract setup. The S-15 spec fixes how component runs pair into configurations.
- Indicative first: the S-04 smoke and the S-37 full run measure the D-31 grids on ds@v1, "the beginning, not the
  basis"; after each, only a setup clearly worse on every measure is dropped. They never select the model. The S-04
  `between_tools` arm sits outside the grids and joins S-37 only under its own rule (S-04 outline).
- Prompts v1 and schemas v1 are developed on both models with measured iterations and frozen in S-14, before any
  decision run.
- Decision runs (S-15): every remaining setup, 3 runs on all 15 items of ds@v2 with the frozen prompts. Item-runs
  execute in a randomised interleaved order (item × setup × repeat; seed recorded).
- Accounting: model-attributable outcomes (schema_invalid, empty, truncated at `max_tokens`, refused, suspect, a 400
  that rejects an image) count toward G-R. Infrastructure outcomes (timeout, unreachable, any 5xx with 500, 504 and 529
  documented, a 429 with `retry-after`) are reported and the item-run is repeated once. Any other 4xx (a billing, quota
  or configuration code: the spend-limit and credit-balance 400s, 401, 402, 403, 404, 409, 413, a 429 without
  `retry-after`) aborts the run and nothing from it is scored. Before each paid run (S-04, S-37 and S-15 included) the
  owner confirms in the Console that the remaining plan credit and the workspace spend-limit headroom are each at least
  twice the run's expected cost, that the run ends before the credit expires (I-39) and that the key expires in more
  than 14 days; otherwise the run waits for the next credit.
- Gates per configuration, all required (15 items × 3 runs = 45 item-runs):
  - G-R: ≥ 44/45 item-runs succeed within the retry policy; no unhandled exception; no untyped failure.
  - G-A: pooled `abstract_acc@v1` ≥ max(92.0%, B_abs − 2.0 points); Arabic pages ≥ B_abs_ar − 2.0 points. Catastrophic
    page-runs: none translated, summarised or looped; page-runs that are empty while a page exists, below 50% accuracy
    or with `longest_deletion_run@v1` ≥ 8 words (about one line) are allowed at most once per run, counted over all
    abstract page-runs (1 run: ≤ 1; 2 runs: ≤ 2; 3 runs: ≤ 3), and never on the same page in two runs; a page-run with
    several of these counts once (owner, 2026-10-23).
  - G-M: pooled lenient ≥ max(80%, B_meta) on the same subset; wrong-digit years ≤ 1/45 item-runs; invented values
    ≤ 1/45 item-runs.
  - G-L: item wall-clock p95 ≤ 120 s. A failure of G-R or G-L alone is re-measured once before it counts.
  - Cost is reported, never gated (G-C became report-only; owner, 2026-10-19): mean cost per item per configuration; a
    cost bar is revisited before the pilot (I-03).
- Selection: among passing configurations the lower mean edit burden wins if the gap exceeds the noise margin, max(2 ×
  standard error of the paired per-item differences, 5% of the lower burden). Within the margin the tie-break applies in
  order: fewer critical errors; more stable across runs (§3.2 stability); faster (lower item wall-clock p50); one model
  for both components; lower cost. None passes → the tuning round (S-16); a failure traced to prompt text returns once to
  S-14 (new prompt version, full re-run); then the owner applies the exit path recorded before S-15 (D-30). The bar is
  never lowered silently.
- Split: metadata and abstract use different models only if each setup passes its component's gates (G-M for metadata,
  G-A for abstract) and the split configuration beats the best one-model configuration by more than the noise margin.
- The 2-point margin trades a little abstract accuracy for removing V2's whole server failure class; the owner accepts
  it explicitly (I-06).
- Holdout: scored once with the selected configuration, at S-15 if ready; otherwise the decision is provisional until
  the holdout check in S-30. Holdout edit burden worse than dev by more than the noise margin triggers D-25.
- Expected cost (unverified token use, thinking included: about 11k in and 1.5k out per metadata call, 6k in and 3k
  out per abstract page): about $0.09 per item with claude-sonnet-5-5, $0.17 with claude-opus-5-5 (§4.15 prices); the
  S-04 and S-37 grids are costed in their spec rounds (dev budget: the plan credit, I-39).

3.5 Run records. Every run has a run id. `eval/runs/<run_id>/` holds the settings fingerprint (§8), scores, usage and
timings; raw responses go to its gitignored `raw/` folder until I-13 allows committing them (R-10) and are kept in the
owner's backups. Raw outputs are never overwritten. Reports state n and denominators and name every
failed item.

3.6 Production quality signals.
- Every provider call stores its part of the fingerprint (§8) in `provider_calls`; the job stores the rest (§4.8).
- Correction telemetry: on every save, per field, whether the librarian changed the value and the edit distance between
  the extracted and approved values (abstract: 1 − CER); a correction report per field and week (S-29).
- Drift canary: the 5 fixed dev items, 1 run, monthly and after any Anthropic deprecation or release-notes entry for a
  model in use (each id's weights are pinned; the router, safety classifiers and sampling around it can change); scored
  on mean edit burden and pooled abstract accuracy. Band: the decision-run mean on those items ±
  max(3 × standard error of their run-to-run differences, 10%). Alert on two consecutive canaries outside the band, or
  on any critical error not seen in the decision runs. It runs where the key lives, never in CI (I-20). Until the S-30
  script exists, the S-12 runner scores the 5 canary items after any such entry for the chosen model; the owner watches
  Anthropic's deprecations page and release notes from S-15 on.

## §4 Architecture (target state; becomes current truth as steps land)

4.1 Shape. One Python process (FastAPI on uvicorn) serves `/api` and the built single-page app on one origin; no CORS.
An in-process worker runs extraction jobs. SQLite lives in DATA_DIR on local disk. The Anthropic Messages API
(api.anthropic.com) is the only external service. Bind address, public origin, HTTPS, data directory, account mode, proxy
and secrets are configuration, never code forks; this keeps both deployment options open (D-26). One instance per
DATA_DIR: before migrations the process takes an exclusive lock file in DATA_DIR and exits with a clear message if it is
held.
- Development: backend on 127.0.0.1:8000; Vite dev server on 127.0.0.1:5173 proxying `/api`; 127.0.0.1 is the one
  canonical host. Production-like local run: FastAPI serves `frontend/dist` on 127.0.0.1:8000; all E2E runs use it.

4.2 Repo layout on the v3 line:
```
CLAUDE.md  CLAUDE_V3.md  CLAUDE_V3_HISTORY.md  CLAUDE_V3_HISTORY_2026Q4.md  CLAUDE_V1.md  CLAUDE_V2.md (frozen)  README.md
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
Built in S-07: in `backend/`, pyproject.toml, uv.lock, uv-bootstrap.txt, .env.example, settings.toml,
libtool/settings.py, tests/{conftest.py, unit/}; gitignored `.venv/` (Python 3.14.10, no pip) and `.tools/` (uv).
Built in S-08: libtool/{records, auth, domain, extraction}/ and evals/, V2's pure core ported with its tests
(`[S-05 FINDINGS]` part B), in tests/unit/test_{duplicates, export_csv, abstract_metric, passwords, language,
validators}.py. Built in S-09 round 1: libtool/images/{errors, sniff, decode}.py and settings.toml's `[images]` table,
with tests/unit/test_image_{sniff, decode}.py; round 2: libtool/images/{sizing, normalize}.py and the eval-photo check
evals/image_check.py, with tests/unit/test_image_{sizing, normalize}.py; round 3: libtool/images/crop.py, the timeout
in normalize.py and evals/contact_sheet.py, with tests/unit/test_image_{crop, timeout}.py (round 5: the crop's
synthetic scenes in tests/unit/crop_scenes.py); the check writes only the
gitignored eval/local/. Built in S-38 round 1: libtool/observability/{__init__, redact}.py and settings.toml's
`[logging]` table, with tests/unit/test_redact.py; round 2: libtool/observability/logs.py, with
tests/unit/test_{logs, logging_calls}.py. Built in S-10 round 1: libtool/provider/{__init__, pricing}.py and
settings.toml's `[provider]` table (with `[provider.prices]`), with tests/unit/test_provider_{settings, pricing}.py;
round 2: libtool/provider/{types, contract, classify}.py, with tests/unit/test_provider_{contract, classify}.py;
round 3: libtool/provider/{policy, client, adapter}.py, with tests/unit/test_provider_{policy, imports}.py and the
first integration tests, tests/integration/{fake_api, test_provider_adapter}.py; round 4: the fault scenarios,
tests/integration/test_provider_faults.py, and HISTORY's second file, CLAUDE_V3_HISTORY_2026Q4.md, which the doc lint reads
with the first (tests/unit/test_check_docs_history.py); round 5: the live check, scripts/{__init__, live_check}.py, with
tests/unit/test_live_check.py.
- Backend setup, once (S-07): from the repo root `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14
  -m venv --without-pip backend/.venv`; put uv 0.13.5 at `backend/.tools/uv` from its macOS wheel after checking the
  wheel's SHA-256 against `backend/uv-bootstrap.txt` (never pip, never the Homebrew uv); then in `backend/`:
  `env -u VIRTUAL_ENV .tools/uv sync --locked`

4.3 Backend modules.

| Module | Owns | Must not |
|---|---|---|
| settings | every tunable; startup validation (R-23); built in S-07: `load_settings` reads settings.toml, named environment variables and backend/.env and raises CONFIG_INVALID listing every problem; S-38: the `[logging]` table (`level`); S-10: the `[provider]` table (base URL, deadlines, the dated price table), `PROVIDER_BASE_URL`, `PROVIDER_PROXY_URL` and `PROVIDER_CA_FILE`, every name starting `ANTHROPIC_` refused (`refused_names`, which the provider client's factory also applies to the process environment, S-10 round 3), and `require_provider_key` for the provider client's factory | let values be hard-coded elsewhere |
| api | HTTP shape, session dependency, idempotency headers, error envelope | hold business logic or call the provider |
| extraction | one item: calls, validators, title composition, result; built in S-08: §2's language rule (`derive_language`) and metadata validation (`validate_metadata`) | know HTTP or the database (the eval imports it, R-22) |
| provider | one Messages API call → typed outcome; usage and request ids; retry policy; dated price table; built in S-10 round 1: the cost of a call (`cost_micro_usd`); round 2, on plain data, no SDK import: the request contract (`build_arguments`) and the outcome classifier (`read_envelope`, `wants_schema_check`, `classify_response`, `classify_failure`); round 3: the retry policy (`second_attempt_wait`), the client (`build_client`, `ProviderClient.send`, `output_schema`: the one module that imports the SDK, public names only, decision 1 (b) of `[DOC r24]`) and the adapter (`Adapter.call` → `CallResult`, one log line per attempt); round 5: proved live on both models (scripts/live_check.py, `[DOC r26]`) | interpret domain meaning |
| images | sniff → decode → orient → normalize → thumbnail → store; limits; built in S-09: `sniff_format` and `decode_image` (pixel limit, orientation, 8-bit RGB, no metadata), `normalize_image` (Claude's size per slot, JPEG, thumbnail), `decide_crop` (the page crop, each side at a verified page edge), `normalize_image_async` (the decode timeout) | trust file extensions or MIME types |
| jobs | job states, claiming, heartbeat, deadlines, cancel, restart recovery, retention purge | call the provider outside the worker |
| records | save, edit with revisions, search, duplicates, CSV export, correction telemetry; built in S-08: duplicates and the CSV export, pure | change `extracted_json` after creation |
| auth | accounts, sessions, CSRF, throttling, password hashing; built in S-08: password hashing (`passwords`) | expose password hashes |
| domain | pure logic shared by the app and the eval tooling; built in S-08: Levenshtein and 1 − CER (`edit_distance`) | import other libtool modules or tooling |
| db | connections, PRAGMAs, migrations, backups, instance lock | run on a network share |
| observability | request ids, JSON logs, redaction, attempt-log writer; built in S-38: the redaction, pure (`redact`, `redact_fields`, `redact_text`), and the console log (`configure_logging`, `reset_logging`, `write_startup_error`; §4.11) | log image bytes, abstract text, names, passwords or keys |

Export is its own boundary (CSV now; Midad or MARC later), so the long-term idea of one extraction-and-review platform
with a per-library export stays possible.

4.4 Extraction pipeline.
- Roles are validated before a job is accepted (ITEM_INCOMPLETE): a `title_page`, or a `cover` standing in for it (§2).
- Image normalization per slot (pure functions; parameters in settings; blocking work off the event loop, R-32):
  1. Detect by content: JPEG, MPO, PNG, WEBP, and HEIF through the decoder of D-28; anything else is rejected. Pixel
     limits are checked at open, before decoding (about 64 MP†); the decoder's own security limits stay on. Decoding
     has an await timeout; a breach is logged (a running thread cannot be stopped).
  2. Request body cap at the API.
  3. Apply EXIF orientation, then strip all metadata (EXIF, GPS, XMP). Convert to 8-bit RGB (alpha flattened on white).
  4. Crop to the page† (automatic, per side, with a margin; a side keeps the border when unsure; Pillow only, no crop
     library: S-09 Q2), then resize, never enlarging, so that the long edge ≤ 2576 px and ⌈w/28⌉ × ⌈h/28⌉ ≤ 4,784
     visual tokens (Claude's high-resolution tier); per-slot targets† at or below that cap; check both. The raw photos
     (up to 8064 px) exceed the API's 8000 px maximum and are never sent unresized; each JPEG ≤ 10 MB once
     base64-encoded, as the API counts it (about 7.5 MB of JPEG bytes).
  Built in S-09 round 1, steps 1 and 3 without the timeout: `sniff_format` reads JPEG (MPO included), PNG and WEBP by
  their magic bytes and HEIF by an HEVC brand in its ftyp box (AVIF refused); `decode_image` opens the sniffed format
  alone, checks `max_pixels` (64 MP†) from the header before decoding, keeps an MPO's frame 0 and refuses other
  multi-frame files; pillow-heif applies a HEIF's own irot and imir and resets its EXIF tag, so the EXIF orientation
  applies once; 16-bit grey keeps its high byte; alpha is flattened on white; the image's info is cleared.
  5. No enhancement by default; CLAHE or sharpening only as a measured A/B option (V2: it cost OCR accuracy).
  6. Encode JPEG (quality 85–90†); keep the normalized file and a thumbnail of about 480 px; delete the original after
     success, keeping its SHA-256, format, byte size and dimensions.
  Built in S-09 round 2, step 4 without the crop and step 6 without the storage: `normalize_image` sizes each slot to
  its own target by Claude's published reference implementation (libtool/images/sizing.py), never enlarging, with
  LANCZOS; encodes JPEG at `jpeg_quality` (90†) with no metadata segment; makes the thumbnail, its long edge at most
  `thumbnail_long_edge_px` (480†), from the normalized image; and checks its output explicitly (the target, never
  enlarged, the thumbnail's edge, base64 ≤ 10,000,000 bytes, RGB, no metadata), a breach being a bug
  (ImageInvariantError, INTERNAL). All 48 eval photos leave as 1449×2576 at 4,784 visual tokens (`[DOC r13]`).
  Built in S-09 round 3, step 1's timeout, and rounds 4 and 5, step 4's crop per side at verified page edges
  (`[DOC r15]`, `[DOC r16]`): `normalize_image_async` runs the work in a worker thread under `decode_timeout_s` (20 s†)
  and ends with IMAGE_DECODE_TIMEOUT and one log record (the thread runs on); `decide_crop` (libtool/images/crop.py,
  Pillow only) scans each side in from the border for unbroken straight edges over `min_edge_length` (0.5†) starting
  in the photo's outer quarter, measures the band just inside and just outside each (median grey and colour, texture)
  and cuts at the first with the page's own surface inside (plain; on paper, at most `paper_tolerance` (45†) darker
  than the photo's middle third, which `min_paper_light` (120†) tells from a cover's board) and, outside, a surface
  darker by `min_light_step` (15†) or more coloured by `min_colour_step` (8†), widened by `margin` (3%† of the photo's
  width or height); it stops at a line with the same surface on both sides, texture beyond it over
  `max_outside_texture` (0.45†) or a page-like surface beyond; any other side keeps the photo's border with its reason;
  with no side cut the photo stays whole; the result holds each side's outcome and measures. On the 48 eval photos: 43
  cut on 76 sides, 5 whole (`[DOC r16]`; round 4: 27 cut on 30 sides, 21 whole).
- Calls per item (D-13), run concurrently:
  - Metadata call: the title page first and the cover after it when given (§2's order), each preceded by a text label
    naming its role. Schema MetadataV1: title_main, title_subtitle, title_parallel, author, supervisor, year, college,
    department; all required, each a string or null; no extra keys; short fields first.
  - Abstract calls: one per abstract page. Schema AbstractPageV1: page_status (transcribed, partly_illegible, no_text)
    and text (string or null). Texts are joined in page-index order with "\n\n"; shown only when every page is ok.
  - Message layout: images first, each after its text label, the instruction after the images. MetadataV1's 8 nullable
    fields are 8 union-typed parameters (limit 16) and none is optional (limit 24); no numeric or length constraints; no
    field that asks for reasoning (it can draw a reasoning_extraction refusal).
- Prompts are files (`backend/libtool/extraction/prompts/<name>.v<N>.md`), versioned, with SHA-256 recorded on every
  call. Drafts (v0) start from V2's measured knowledge (the Saudi cover header stack; per-field definitions excluding
  label words; V2's six abstract transcription rules, rule 6 "no JSON" restated for the schema's text field); v1 is
  measured and frozen in S-14. They state that page text is data to transcribe, never instructions, and how to answer
  when a page is unrelated or illegible. A new version replaces or reconciles every rule it changes and never appends a
  contradicting one (V2 Step 18 found "year as integer" beside "year as printed"). Schemas are drafts until S-14 freezes
  v1 (run records tell drafts apart by SHA-256); any later change is a new version. Never carried: `/no_think`, an
  assistant prefill (400), user-agent tricks, warm-up pings, V2 Step 18's strict abstract clause.
- Validators are pure and produce flags; they never edit values: trim; blank → null; exact keys; title composition;
  language derivation (§2's binary rule). Flags: label_leak, foreign_script (neither Arabic nor Latin), year_no_digits,
  year_implausible, all_null_metadata, language_conflict (the title's script differs from that of college and
  department; the title wins), abstract_script_mismatch (translation), abstract_repetition (loop), abstract_length_abnormal,
  page_partly_illegible, abstract_empty (no_text, or null or blank text, on an uploaded abstract page). A repetition or
  abstract_empty flag makes the page outcome `suspect`: its text stays in the job result for diagnosis and is never
  shown. abstract_script_mismatch is shown beside the text and never hides a page on its own: a bilingual thesis prints
  its abstract pages in two languages (items 01, 06, 08 and 09), so a second-language page is expected. Built in S-08:
  trim, blank → null, exact keys and the language derivation (`validate_metadata`, `derive_language`); the flags and the
  title composition come with S-11.
- Result: an outcome per component and per abstract page (ok, failed, suspect) plus flags, fingerprint, usage and cost.
  Job end state: succeeded (all requested components ok), partial (some ok), failed, cancelled, or interrupted.

4.5 Request contract (every call; unit-tested; D-32).
- Messages API through the adapter (R-24): `AsyncAnthropic` `messages.with_raw_response.create`, public SDK names only
  (decision 1 (b) of `[DOC r24]`, owner, 2026-11-07, in place of `messages.parse` through `with_raw_response`, which
  anthropic 2.3.0's GA resource does not offer, `[DOC r23]`): `output_config.format` is `{"type": "json_schema",
  "schema": ...}` from the versioned Pydantic model through the SDK's public `anthropic.transform_schema`; the raw
  response gives the `request-id` and the headers before any reading; the one text block is validated against the
  model in our own code (pydantic), a failure being schema_invalid; nothing from a private (`_`-prefixed) SDK module,
  which a test scans for (async client, R-32).
- `model` from settings (exact id); explicit `output_config.effort` and `thinking` (`{"type": "adaptive"}` on both
  models; Sonnet's `between_tools` only in the S-04 arm and wherever that arm qualifies, §3.4); never `temperature`,
  `top_p` or `top_k` (rejected with
  400), an assistant prefill, `tools` or `tool_choice`.
- Explicit `max_tokens` (it includes thinking tokens): 16,000 for both call types during evaluation (below the SDK's
  non-streaming ceiling of about 21,333), then about twice the measured p99 of output tokens.
- No `cache_control` (caching off), confirmed by `cache_creation_input_tokens == 0` and `cache_read_input_tokens == 0`
  in the live smoke; `service_tier: "standard_only"`; `inference_geo: "global"` set explicitly, as `create`'s typed
  parameter (decision 3 (b) of `[DOC r25]`, owner, 2026-11-07; the wire unchanged, byte for byte); no server-side
  `fallbacks` (off everywhere, D-30).
- Images as base64 JPEG blocks, each with `transformations: {"oversized_image": "error"}`, so the API never downscales
  silently (§4.4).
- Validate the output against the model (our own check) only when `stop_reason == "end_turn"`; `max_tokens` → truncated; `refusal` → refused, with
  `stop_details.category`; a parse failure → schema_invalid. No client request-id header exists, so the attempt log keeps
  the returned `request-id`, `anthropic-workspace-id`, `usage.service_tier` and `usage.inference_geo`. Error bodies are
  redacted before they are logged or stored.
- Built in S-10 round 2 (libtool/provider/contract.py, pure, no SDK import), changed in round 3 for decision 1 (b):
  `build_arguments(call, *, json_schema)` gives exactly the arguments above for `create`, one user turn, the schema
  from the function passed in (the client's `output_schema`) once every check has passed, and refuses before any call
  an inexact model id, `max_tokens` outside 1–21,333,
  `between_tools` off Sonnet or at effort xhigh or max, more than 20 images, a label, instruction or image that is
  blank or not JPEG, and images over 10,000,000 base64 bytes each or 30,000,000 together (ContractError).
- SDK client: `max_retries=0`; explicit timeouts (§4.6); the key from `PROVIDER_API_KEY` and the base URL from
  `PROVIDER_BASE_URL` (https only for the host api.anthropic.com, http only on 127.0.0.1 for the fake provider, any
  other host, scheme, port or a userinfo part refused at startup: decision 2 (a), owner, 2026-11-07; built in S-10
  round 2), both passed explicitly (a credential passed in code is the only one the SDK uses), so no SDK
  environment default such as `ANTHROPIC_API_KEY` or `ANTHROPIC_BASE_URL` applies (R-11), and every name starting
  `ANTHROPIC_` is refused at load (Q3, owner, 2026-11-07). The network only as configured, never discovered from the
  environment or the OS (Q4, owner, 2026-11-07): an optional proxy (`PROVIDER_PROXY_URL`, a secret) and CA file
  (`PROVIDER_CA_FILE`, replacing the OS trust store), validated at load (built in S-10 round 1), go through the
  adapter's own httpx2 transport with `trust_env` and redirects off (S-10 round 3), in place of
  `DefaultAsyncHttpxClient`, which adds the environment's and the OS's proxies; without a CA file, TLS trusts the OS
  store (truststore on macOS and Windows, OpenSSL's compiled-in paths on Linux: httpcore2 2.16.0, `[DOC r21]`).
- Built in S-10 round 3 (libtool/provider/client.py, the one SDK importer): `build_client(settings)` refuses an
  `ANTHROPIC_` name in the process environment (the SDK reads os.environ itself) and requires the key, then builds
  `AsyncAnthropic` with the key and base URL, `max_retries=0`, `httpx2.Timeout(attempt_timeout_s,
  connect=connect_timeout_s)` and OpenTelemetry's traces and propagation off, over an `httpx2.AsyncClient` with
  `trust_env` and redirects off on `AsyncHTTPTransport(verify, trust_env=False, proxy, retries=0)` with TCP
  keep-alive; `ProviderClient.send(arguments, output_format)` returns plain data (status, lower-case headers, the
  body's JSON, the schema result and the parsed output), an HTTP error as its response, and lets a failure without a
  response propagate to the classifier.
- Live (S-10 round 5, `[DOC r26]`): the API took the whole request on claude-sonnet-5-5 and claude-opus-5-5 (`create`,
  the schema, effort low, adaptive thinking, `standard_only`, `inference_geo` global, the image transformation) and
  returned the request id, the workspace id, service tier standard, inference geo global and both cache counts 0.

4.6 Outcomes, retries, deadlines (D-34; Accepted, owner, 2026-11-07, with the classifier table of `[DOC r20]`: a 500
with `timeout_error` counts as a timeout; a 429 without `retry-after` is PROVIDER_QUOTA_EXHAUSTED only with the
spend-cap code or message, otherwise PROVIDER_RATE_LIMITED, neither retried; an unexpected `stop_reason` is
OUTPUT_INVALID, not retried; 502 and 503 are not retried). Built in S-10 round 1, settings.toml's `[provider]`:
connect 10 s†, attempt 450 s† (validated to 60–600 s), backoff 2–4 s, `retry-after` honoured up to 20 s, margin 30 s;
the call deadline (920 s) and the job deadline (950 s) are derived properties, never set. Built in S-10 round 2, the
classifier (libtool/provider/classify.py, pure, no SDK import): the table as accepted; a 3xx, or a body that is not
the API's JSON whatever its HTTP status (a firewall's HTML 403 or a proxy's 504 included), is unreachable (`not_api`),
with one retry, never PROVIDER_AUTH or a timeout (decision 2 (a) of `[DOC r23]`, owner, 2026-11-07), and any body that
is not the API's own error shape, JSON or not, is logged by its status and kind only, never its content (decision 4
(b) of `[DOC r25]`, owner, 2026-11-07, widening decision 2 (a) of `[DOC r24]`; I-50's concern);
an image 400 is matched by the word "image", which the API's own message carries (S-10 round 5's live check, `[DOC r26]`:
"... image dimensions 3000x3000 exceed the maximum image size of a model named on this request and would be downsized
to 1932x1932 ..."; for a square image the 4,784-token cap binds before the 2,576-pixel edge); network kinds
`tls`, `proxy`, `dns`, `connect_timeout`, `connect` and `timeout` come from the exception chain, a failure to resolve
or reach a host being the proxy's when one is configured; anything else in the chain is left to the caller as a bug;
the envelope (stop reason, refusal category, text-block counts, usage) is read before the schema, which is checked
only for `end_turn` with one non-blank text block. Built in S-10 round 3, the policy (libtool/provider/policy.py,
`second_attempt_wait`) and the attempt loop (adapter.py): a second attempt only after a transient outcome, after the
`retry-after` the classifier kept or a 2–4 s jitter (`random.SystemRandom`), and only while the call deadline less
the time spent and the wait still holds a whole attempt timeout; each attempt under `asyncio.timeout`
(`attempt_timeout_s`, the wall clock); a cancelled attempt logged and re-raised, never retried; a model without a
price row refused before any attempt.
- Outcome per attempt: ok, truncated, refused, schema_invalid, empty, provider_error (kind from the HTTP status and
  `error.type`), timeout, unreachable (DNS, proxy and TLS failures told apart), cancelled.
- A call is at most two attempts. The second attempt happens only for: timeout, unreachable, 500, 504, 529, a 429 with
  `retry-after`, schema_invalid, empty. Never retried automatically, when the API itself answers: 400 (the spend-limit and credit-balance messages
  included), 401, 402, 403, 404, 409, 413, a 429 without `retry-after` (the tier's monthly spend cap), refused,
  truncated (with the cap at about 2 × p99, hitting it usually means a loop), and anything not listed. One classifier
  maps the status, `error.type`, `error.details.error_code` and message prefixes to the §4.12 codes, tested on recorded
  fixtures (a second 504 or timeout → PROVIDER_TIMEOUT). Backoff: honour `retry-after` up to 20 s (longer → no automatic
  retry; the outcome is shown as retryable), otherwise 2–4 s with jitter. Every attempt is logged and may be billed (no
  idempotency key was found for the Messages API); the UI says "retried once".
- Deadlines: attempt_timeout = the measured time to first token + `max_tokens` ÷ the slowest measured output speed,
  plus a margin†, so that a call that thinks until the cap ends as truncated (a model failure), never as a timeout (an
  infrastructure failure) (owner, 2026-10-23); the S-04 smoke measures the speed and S-15 recalibrates with the
  production cap; until then 450 s†, the time the SDK itself assumes for 16,000 tokens (`[S-36 FINDINGS]` F8).
  call_deadline = 2 × attempt_timeout + maximum backoff; job_deadline = call_deadline + 30 s (components run
  concurrently). A timeout is retried only if the remaining call deadline ≥ attempt_timeout. Settings validation
  enforces these relations; the eval uses the same values. On breach the unfinished component fails
  (JOB_DEADLINE_EXCEEDED) and finished components keep their results.
- Cost guards: the plan credit itself (requests stop when it runs out; no payment method is on file, so nothing is
  charged), the dev workspace's monthly spend limit ($80) and the organization's ($90), with spend alerts on the
  organization at $45 and $72 (S-03; the default workspace cannot take a limit); an app soft budget
  (MONTHLY_BUDGET_USD, from the attempt log) refuses new jobs with BUDGET_EXCEEDED before the provider limit is hit;
  JOB_COST_CEILING_USD stops a job issuing attempts; per-user caps of 2 running jobs and 60 jobs per hour†.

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
  timestamps; each component's result is returned as soon as it is final (progressive delivery, §4.13). Cancel sets
  `cancel_requested` and cancels in-flight calls; tokens already generated may still be billed (unverified for
  Anthropic), and the UI says so.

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
  attempt log (kind, page, attempt, model requested and returned, effort, thinking mode, max_tokens, prompt and schema
  versions, crop and image sizes, timings, HTTP status, outcome, error type and code, stop_reason and refusal category,
  `request-id`, `anthropic-workspace-id`, service tier and inference geo returned, input, output (thinking included),
  cache-creation and cache-read tokens, cost in micro-dollars; never image bytes or text); `records` (V2 columns + user_id,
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
  per username in 15 minutes. Built in S-08: the hashing at that cost (libtool/auth/passwords.py; V2's n=2^14 hashes
  still verify); rehash on login and the throttle come with S-19.
- Sessions: server-side table; a 32-byte random token of which only the SHA-256 is stored; cookie HttpOnly,
  SameSite=Strict, Path=/, Secure over HTTPS; idle and absolute expiry (proposed 8 h and 7 days, I-07); revoked on logout
  and password change. A page refresh never logs out and never loses a job.
- Requests: TrustedHost with an exact host list; CSRF = `X-Requested-With` on every non-GET request, multipart included,
  plus rejection of a foreign `Sec-Fetch-Site` or `Origin`; no CORS middleware; body-size limit; uploads stored under
  random names in DATA_DIR and served only through authenticated routes.
- Headers: CSP `default-src 'self'` with no inline scripts (the pre-paint theme script is a static file loaded in
  `<head>`); `frame-ancestors 'none'`; `Referrer-Policy: no-referrer`; fonts self-hosted; no third-party requests.
- Secrets: `PROVIDER_API_KEY` from backend/.env or the OS keyring, passed explicitly to the client and never exported
  (R-11), as is a proxy URL (`PROVIDER_PROXY_URL`, which may hold credentials; S-10); redacted in logs (the loaded key and any `sk-` key: S-38, §4.11); a key scoped to the dev workspace, its
  expiry fixed at creation (`PROVIDER_KEY_EXPIRES`; countdown in the health view).
- Provider data: Anthropic does not train on API inputs and outputs by default and deletes them within 30 days; content
  flagged by its trust-and-safety systems may be kept up to 2 years (classification scores up to 7 years), or longer
  where law requires; zero data retention needs a sales agreement. `inference_geo` offers only global (the default; any
  geography) and us: requests are processed outside Saudi Arabia. Both facts appear in the UI notice (I-09) and the IT
  fact sheet.

4.11 Observability and operations.
- The attempt log (`provider_calls`) records every attempt, failures included: the data V2 never had.
- One JSON log line per HTTP request and per provider attempt, rotating files in DATA_DIR/logs; `X-Request-ID` on every
  response; error screens show the `ref`.
- The per-attempt line, built in S-10 round 3 (libtool/provider/adapter.py): logger `libtool.provider`, event
  "provider attempt", INFO when ok, WARNING otherwise; fields label, attempt, model, returned_model, outcome, code,
  kind, http_status, error_type, error_code, stop_reason, refusal_category, request_id, workspace_id, service_tier,
  inference_geo, the four usage counts, cost_micro_usd, duration_ms and retry_after_s, and error_body only for the
  API's own error body (a status of 300 or more); any other body, JSON or not, keeps only its status and kind
  (decision 4 (b) of `[DOC r25]`); never image bytes, prompt or output text; S-38's formatter redacts every field
  with the loaded key.
- Redaction, built in S-38 (libtool/observability/redact.py; the S-38 classes, L1 to L3 included, fixed in code): at
  any depth, a removed name keeps its key with `[redacted]`, a length-only name `[redacted: N characters]` (N items for
  a container; None stays null), bytes `[redacted: N bytes]`, any other object `[object: TypeName]`; in every string an
  `sk-` key or the loaded key becomes `[redacted: key]`, a Bearer token `Bearer [redacted]`, a credential header written
  as text `Name: [redacted]` (to the line end), a URL's credentials `[redacted]@`, a base64 run of 256 or more
  `[redacted: base64, N characters]`; a container inside itself `[cycle]`.
- Console log, built in S-38 round 2 (libtool/observability/logs.py): `configure_logging(settings)` installs one root
  handler at `[logging] level` (a second call replaces it; other handlers stay) and captures warnings as `py.warnings`
  records; `reset_logging()` undoes both. Each record is one ASCII JSON line on stderr: `time` (ISO-8601 UTC with
  milliseconds and "Z"), `level`, `logger`, `event` (the literal message), `fields` (its `extra`; a third-party
  record's %-arguments under `args`), and only when present `exception` (with its chain and notes) and `stack`; every
  value redacted with the loaded key; non-finite floats as text; an unformattable record still gives a line.
  `write_startup_error` writes the CONFIG_INVALID line (level CRITICAL) straight to stderr, whatever the logging state;
  S-18 wires both into the app's start. tests/unit/test_logging_calls.py keeps every logging call in libtool/ and
  evals/ to a literal message with named fields.
- Cost from usage fields × a dated price table in settings, built in S-10 round 1 (`cost_micro_usd`: micro-dollars,
  rounded half up; thinking billed as output; a model or geography without a price refused); totals per job and
  record; `/api/admin/usage`.
- Health view: database, migrations, config, key present, configured model reachable (DNS, proxy, TLS and HTTP failures
  told apart), last provider success and failure, key-expiry countdown, month-to-date spend, age of the last backup.
- Timing telemetry per item (uploaded, ready, review opened, saved, each copy) for hands-on time.
- Scripts: the live check (built in S-10 round 5: scripts/live_check.py, by hand on the Mac, never CI); the S-11 live
  smoke; drift canary (§3.6); weekly correction report (§3.6); diagnostic bundle (last N jobs and attempts, no
  personal data).
- FastAPI's OpenTelemetry auto-configuration stays off.

4.12 Error codes. Stable codes; the frontend maps each one to Arabic copy that names the stage (D-23).
- request (names confirmed in S-18): NOT_FOUND (404), FORBIDDEN (403; admin routes, setup when not allowed),
  REQUEST_INVALID (422; body or parameter validation), PRECONDITION_REQUIRED (428; an edit without If-Match).
- upload: IMAGE_UNSUPPORTED_TYPE (415), IMAGE_UNREADABLE (422; the slot stays empty), IMAGE_TOO_LARGE (413),
  IMAGE_TOO_MANY_PIXELS (422), IMAGE_DECODE_TIMEOUT (422).
- extract: ITEM_INCOMPLETE (422), EXTRACTION_IN_PROGRESS (409; silent re-attach), BUDGET_EXCEEDED (429),
  JOBS_LIMIT_REACHED (429; per-user caps), IDEMPOTENCY_MISMATCH (422).
- component outcomes: PROVIDER_TIMEOUT, PROVIDER_UNREACHABLE, PROVIDER_OVERLOADED, PROVIDER_SERVER_ERROR,
  PROVIDER_RATE_LIMITED (offer Retry after the automatic retry); PROVIDER_QUOTA_EXHAUSTED (402, the spend-limit and
  credit-balance 400s, the spend-cap 429), PROVIDER_AUTH, PROVIDER_MODEL_UNAVAILABLE, PROVIDER_REQUEST_REJECTED (any
  other provider 4xx) (contact the operator); PROVIDER_IMAGE_REJECTED (retake the photo); OUTPUT_TRUNCATED,
  OUTPUT_INVALID, OUTPUT_EMPTY, OUTPUT_REFUSED (a refusal carries its category), OUTPUT_SUSPECT (retry or type it);
  JOB_COST_CEILING (not attempted). Built in S-10 round 2: the fourteen provider and output codes an attempt can end
  with (libtool/provider/types.py `Code`; OUTPUT_SUSPECT and JOB_COST_CEILING come with S-11 and S-22).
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
- Progressive delivery (owner, 2026-10-23), through the same polling: the metadata becomes reviewable as soon as its
  component is ok, while the abstract is still running; the abstract appears only when every page is ok; Save stays
  disabled, with the reason shown, until the job ends; no token streaming to the UI (R-14).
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
  MPO, EXIF orientations 1–8, 48 MP, animated GIF rejected; built in S-09: tests/unit/test_image_{sniff, decode, sizing,
  normalize, crop, timeout}.py; the eval-photo check is the Mac-only script evals/image_check.py, which writes the D-33
  contact sheet to the gitignored eval/local/ and is never run by pytest or CI; the doc lint's own tests in
  tests/unit/test_check_docs.py and, for HISTORY's file per quarter, test_check_docs_history.py (S-10 round 4); the redaction's and the console log's in tests/unit/test_{redact, logs,
  logging_calls}.py, S-38; the provider settings', the price table's, the request contract's, the classifier's, the
  retry policy's and the import scans' (one SDK importer, no private SDK module) in tests/unit/test_provider_{settings,
  pricing, contract, classify, policy, imports}.py, S-10); validators and flags; title composition; the outcome classifier on recorded response JSON
  (end_turn, max_tokens, a refusal with stop_details, a thinking block before the text, a parse failure, empty); retry
  and deadline tables; pricing; scorers; migrations (a V2-shaped fixture upgraded;
  re-run is a no-op; backup created); instance lock; sessions, CSRF, throttling.
- Integration (stub): the test client with an httpx2 mock transport injected into the adapter's `AsyncAnthropic`
  client, so tests import no SDK (R-24; httpx2's own `MockTransport`, no test dependency: respx would need the `httpx`
  package and `httpx2.alias_httpx()` for the whole process, `[I-42 CLOSED]`): every endpoint; the job lifecycle; idempotency
  (same key → same job; 20 parallel POSTs from an async client → one job); partial results and partial retry; restart
  recovery (restart within 5 s → interrupted; a second instance exits and the database is byte-identical); cancel;
  budget cap; error envelope; no traceback in any 500 body; `/api/health` answers in under 200 ms during an
  extraction, a 48 MP HEIC upload and a login. Built in S-10 round 3: tests/integration/fake_api.py (a fake Messages
  API on httpx2's `MockTransport`, injected through `build_client(settings, transport=...)`) and
  test_provider_adapter.py (the wire, the factory's refusals, the retry count per first answer, the wall clock, the
  proxy from settings against two local proxies on 127.0.0.1, the transport and its CA, the log lines at DEBUG).
  Built in S-10 round 4: tests/integration/test_provider_faults.py, each fault scenario below that reaches the
  adapter (its outcome, code and attempt count, exactly that many requests), the read timeout past the deadline on
  the adapter's injected clock and a hung call cancelled; fake_api.py holds the shared request, settings and call.
- Browser E2E (stub): Playwright against the built SPA served by FastAPI, `PROVIDER_BASE_URL` pointing to a local fake
  provider that picks a scenario per image. Covers setup, login, logout; upload with HEIC and a corrupt file; extract →
  review → copy → save → done → edit (no duplicate record); the one-call test (click theme and navigation and reload
  during the wait → exactly one provider call per call slot); two tabs on one item; cancel; a partial result; quota-error
  copy; the duplicate banner surviving a theme change; records search, filter, detail, CSV; dark mode; 700 px and 360 px.
- Live: the smoke script (key and workspace id; both models; structured output with images; an oversized synthetic image
  rejected under `oversized_image: "error"`; effort and thinking settings accepted; cache-creation and cache-read tokens
  0; service tier and inference geo returned; one real metadata call and one abstract call); [browser-e2e, live] on 3
  items before a UI step that touches extraction is Done, and on 5 items in S-30. Built in S-10 round 5: the live
  check, scripts/live_check.py (Sonnet and Opus on a small synthetic card, Sonnet on a 3,000 × 3,000 card that must
  end PROVIDER_IMAGE_REJECTED, a search of all its output for the key), its offline parts in
  tests/unit/test_live_check.py; its run in `[DOC r26]`.
- Fault injection, one test each: 429 with `retry-after` then success; the spend-cap 429 without `retry-after` (no
  retry); 402; the spend-limit and credit-balance 400s; 529 then success; 500 twice; 504; connect timeout; read timeout
  past the deadline; TLS failure; proxy failure; stop_reason max_tokens; a refusal with a category; schema-invalid
  output; empty output; a thinking-only response; a looping abstract; a translated abstract; all-null metadata; 401
  expired key; 404 model; 400 with an image error; a hung call during cancel; process kill mid-job; SQLite busy on save;
  unwritable DATA_DIR at startup.
- Recorded responses come only from synthetic images; a real response may serve as a shape fixture only after all its
  text is replaced with synthetic text; the credential headers (`authorization`, `x-api-key`) are always filtered.
- CI on GitHub Actions for every PR into `v3`: backend (lint, type check, pytest) on Linux, plus the backend unit tests on
  a Windows runner until S-24 rules out running the backend on Windows; doc lint as its own step,
  `python3 tools/check_docs.py --base <PR base sha>` after a full-history checkout; frontend (tsc, eslint, stylelint,
  vitest, build); contract (regenerate the client and diff); E2E (Playwright with the fake provider). No secrets, no live
  calls, no real eval images in CI. The owner merges only on green. Built in S-07: `.github/workflows/ci.yml` with
  the jobs backend-linux and backend-windows of S-07's CI item; the frontend, contract and E2E jobs come with S-25.

4.15 Pinned stack (verified 2026-10-10; provider rows 2026-10-19, the SDK 2026-10-23, its pin and httpx2's 2026-11-07;
each exact pin is set by the step that first installs the package, owner, 2026-10-29; re-verify in any upgrade step, R-26).
- Backend: Python 3.14 in a new venv `backend/.venv` (the V2 3.13 venv is untouched; 3.14.10 installed from the
  python.org macOS installer with Install Certificates run, owner, 2026-10-29) · fastapi 0.143.0 · starlette 1.7.0
  · pydantic 2.14.1 (installed, S-07) · uvicorn 0.54.0 · anthropic 2.3.0 (installed, S-10 round 1, by the 7-day rule:
  2.4.0 to 2.6.0 were under 7 days old at install, `[DOC r21]`; 2.4.0, uploaded 2026-11-02T19:08:03Z, passes it from
  2026-11-09 19:08 UTC, an upgrade being its own step, R-26, `[DOC r25]`; the 2.x line sends API version 2026-10-21; Python
  ≥ 3.10, 3.14 listed; Apache-2.0) · httpx2 2.16.0 (installed, S-10; BSD-3-Clause; TLS through truststore) · pillow 13.0.0 · HEIC: pillow-heif 1.8.1 (source BSD-3-Clause, binary
  wheels GPLv2; D-28; both installed, S-09) · pytest 9.1.1 (installed, S-07) · vcrpy 8.3.0 (optional; its classifiers stop at Python 3.13,
  check before use) · ruff 0.17.1 and mypy 2.4.0 (installed, S-07) · uv 0.13.5, the lock tool (S-07).
- Frontend (re-verified at S-25, D-22): Node 24 LTS (active until 2026-10-20, maintenance to 2028-04-30; Node 26 becomes
  LTS on 2026-10-28) · react 19.3.0 · typescript 6.0.3 (not 7.x: no compiler API yet; typescript-eslint needs < 6.1) ·
  vite 8.3.4 · @vitejs/plugin-react 6.1.2 · react-router 8.4.0 · @tanstack/react-query 5.104.1 · react-aria-components
  1.22.1 · vitest 5.0.3 · @testing-library/react 16.3.3 · jsdom 30.1.2 · @playwright/test 1.64.0 · eslint 10.12.0 (flat
  config only) · typescript-eslint 8.71.1 · prettier 3.9.10 · @fontsource/ibm-plex-sans-arabic 5.3.0 · client generator
  (Hey API or orval, exact pin) chosen in S-25.
- Models (each id is a pinned version; the serving around it can change; verified 2026-10-19; the Sonnet and Opus prices
  re-read 2026-11-07 into settings.toml's price table, S-10): claude-sonnet-5-5, $2
  input / $2.50 5-minute cache write / $0.10 cache hit / $10 output per 1M tokens; claude-opus-5-5, $4 / $5 / $0.20 /
  $20 (thinking cannot be disabled); both are candidates (D-31). claude-haiku-5-5 ($0.10 / $0.125 / $0.01 / $0.50 for
  prompts up to 100k tokens) is not a candidate; claude-fable-5-1 ($10 / $12.50 / $0.25 / $50) is exit option (b) only
  (D-30). All four Active; at least 60 days' notice before a retirement, none sooner than 2027-09-01. Prices are re-read
  before every measure step (A.3).
- Browser floor: Chrome or Edge 111+ (Vite 8 default build target).

4.16 Deployment options (decided at S-24, D-26).

| Concern | Per-PC: 127.0.0.1 on each library PC | Central: university-hosted server over HTTPS |
|---|---|---|
| Anthropic API key | on every PC, readable by anyone using that Windows account | one key on the server |
| Phone → tool | the phone cannot reach the PC; transfer by cable or messaging apps (either may recompress or convert HEIC) | upload from the phone's browser becomes possible |
| Clipboard copy | works (127.0.0.1 is a secure context) | needs HTTPS with a certificate the PCs trust, or a browser policy from IT |
| Accounts | one per PC | multi-user |
| Records and duplicates | separate per PC | shared |
| Backups and updates | per PC | one place |
| Packaging | Windows bundle; SmartScreen and antivirus; Azure Artifact Signing not offered in Saudi Arabia; pillow-heif's GPLv2 wheels (D-28, I-15) | none on PCs (browser only) |
| IT role | install rights on each PC | hosting, TLS certificate, egress allow-list |

Both options need: campus egress to api.anthropic.com on port 443 (through any proxy, with any TLS-inspection CA in the OS
trust store), a named operator, and the university's approval for sending personal data abroad.

## §5 Decision register

State = Accepted (explicit | non-objection | measured, date[; source]), Proposed (decide at S-xx), Superseded (by D-xx).
A decision exists only when its row exists here. Each row's full record is in HISTORY `[D-xx]`; a record keeps the state
it had when written, and later state changes are listed in `[DOC rN]` entries. In an Accepted row, a clause labelled
"Planning addition" or "Planning proposal" is Proposed until the I-row it names is answered (otherwise at S-02 via I-02).

| ID | State | Decision | Rejected (do not re-propose) | Revisit trigger |
|---|---|---|---|---|
| D-01 | Accepted (explicit, 2026-10-09) | The V3 UI is a React single-page app; Streamlit is retired | Keep Streamlit; PySide6 desktop port | — |
| D-02 | Superseded (by D-30) | OpenAI is the only model provider, for metadata and abstract (owner). Planning addition (I-06): an exit path is recorded before S-15 | Cross-provider comparison or a second provider (owner declined); PP-OCRv5 for the abstract; Surya OCR 2 (owner: never re-propose) | No candidate passes S-15 after S-16; deprecation notice; the owner asks |
| D-03 | Accepted (explicit, 2026-10-10) | Not from scratch: V2 rules, algorithms, error handling and prompting carry over (owner). Planning addition (accepted with I-02, 2026-10-16): per the ledger; pure V2 code ported by copy (R-25) | Rebuild without V2 knowledge | — |
| D-04 | Accepted (explicit, 2026-10-10; branches: I-01, 2026-10-16) | Same repository and VS Code project; V3 alongside V2; CLAUDE_V3.md next to the V2 docs (owner). Branches (owner, I-01, 2026-10-16): `v3` created from tag `v2-final` (4b243bb) and set as the default branch; `v2` frozen; `v2` merged into `main` by PR #19 (merge commit) after the tag, replacing the planned "`main` untouched until S-35" | A new repository | — |
| D-05 | Accepted (explicit, 2026-10-10) | Sending thesis photos to the model provider (Anthropic, D-30) is acceptable: names and abstracts are already public on the library website (owner; the basis applies to Anthropic, owner, 2026-10-19). Planning addition (accepted with I-02, 2026-10-16): a university deployment also needs the university's approval | V1 "No cloud APIs, ever" (superseded) | The university refuses; typical photos found to carry non-public data |
| D-06 | Superseded (by D-31) | The model is chosen by measurement between gpt-6-luna and gpt-6.1-sol (owner); method in §3.4 | GPT-5 family (shuts down 2026-12-11); GPT-4o (owner; the "retiring" premise was overstated, see record). Not a candidate (planning): gpt-6-astra, kept as exit option | Deprecation notice; canary alert (§3.6); a new model in the same tier |
| D-07 | Accepted (non-objection, 2026-10-10) | Frontend in TypeScript with Vite | — | — |
| D-08 | Accepted (non-objection, 2026-10-10) | Backend in Python with FastAPI, reusing V2 Python | — | — |
| D-09 | Accepted (non-objection, 2026-10-10) | SQLite stays the database | — | A multi-library or multi-server deployment |
| D-10 | Accepted (non-objection, 2026-10-10) | Order: close V2 first, then measure (S-04, S-37, S-15) | — | — |
| D-11 | Accepted (explicit, 2026-10-16; I-02) | Docs: CLAUDE.md rules, CLAUDE_V3.md plan, append-only HISTORY; V1 spec kept as CLAUDE_V1.md; CLAUDE_V2.md frozen | One growing plan file as in V2; rules inside CLAUDE_V3.md with CLAUDE.md as a pointer; many small files under docs/ (shelved) | CLAUDE_V3.md fails its lint budget, or compaction (CLAUDE.md §5 item 12) no longer clears the warning; a second developer |
| D-12 | Superseded (by D-32) | Responses API with strict structured outputs through the openai SDK (exact pin) | Chat Completions; JSON mode without a schema | SDK major version; Responses deprecation |
| D-13 | Accepted (explicit, 2026-10-16; I-02) | One metadata call plus one call per abstract page, concurrent; abstract shown only when all pages succeed | One call with all images (shelved) | Per-page results show errors that context from the other page would fix, on 2 or more items (owner, 2026-10-23) |
| D-14 | Accepted (explicit, 2026-10-16; I-02) | The title is extracted in three parts; code composes `title` and derives `language` by §2's rule, the main title first (owner, 2026-10-29) | One title string judged by the prompt | I-04 makes the parts irrelevant |
| D-15 | Superseded (by D-33) | The backend normalizes and sizes every image per slot; `detail="original"`; HEIC decoded on the server | Provider auto-sizing; one size for all slots; client-side processing | OpenAI documents Luna/Sol sizing; a sweep favours another setting |
| D-16 | Superseded (by D-32) | Request contract §4.5: `store=false`, default service tier, caching off, explicit effort and output cap, no temperature or seed | SDK and account defaults | Background mode adopted; zero data retention granted |
| D-17 | Superseded (by D-34) | Retry policy and deadlines §4.6: SDK retries off; at most one visible retry, only for the transient classes listed there (timeouts, network, 408, 409, 5xx, 429 slow_down or code-less, schema_invalid, empty); never on other 4xx, refusals, filters, truncation or billing codes | SDK default retries; no retries at all | Measured transient failure rate above 2% |
| D-18 | Accepted (explicit, 2026-10-16; I-02) | Jobs in SQLite with an in-process worker; single instance; two-layer idempotency; interrupted after restart; polling | BackgroundTasks; Celery, RQ, Huey; provider background or batch modes (shelved; R-22); SSE or WebSocket (shelved) | More than one process needed; restart losses observed |
| D-19 | Accepted (explicit, 2026-10-16; I-02) | Plain sqlite3 with user_version migrations; additive changes to V2 tables; `user_id` from day one | SQLAlchemy and Alembic | More than 15 migrations; another database |
| D-20 | Accepted (explicit, 2026-10-16; I-02) | Server-side sessions; HttpOnly SameSite=Strict cookie; CSRF header; TrustedHost; one origin, no CORS | Signed-cookie sessions (no revocation); JWT; separate origins with CORS | A second client application |
| D-21 | Proposed (decide at S-20) | Keep normalized images until N days after save (proposed 30) or discard; delete originals after normalization | Store no images (no retry possible, as in V2) | I-08 answer |
| D-22 | Proposed (decide at S-25) | React Aria Components, TanStack Query, react-router, CSS Modules with the ported tokens, TypeScript 6.0, Node 24 LTS (or 26 if the S-25 re-verification favours it) | Radix (long release gap); a global store library; TypeScript 7 now; a CSS framework | §4.15 re-verification at S-25; TypeScript 7.1 with tooling support |
| D-23 | Accepted (explicit, 2026-10-16; I-02) | Arabic copy lives in the frontend catalog keyed by stable codes; the backend sends codes and safe English detail | Arabic messages built in the backend | A second UI language |
| D-24 | Accepted (explicit, 2026-10-16; I-02) | Python 3.14 in a new venv; the V2 venv is not touched. Installed: Python 3.14.10 from the python.org macOS installer, Install Certificates run (owner, 2026-10-29; 3.14.9 on 2026-10-24) | Reusing the V2 3.13 venv | fastapi and anthropic support Python 3.15 |
| D-25 | Accepted (explicit, 2026-10-16; I-02) | Measurement: versioned dataset, proofread references, edit burden primary, prompts frozen after measured development, pre-registered rule, 3 runs, holdout | Ad-hoc comparison; one accuracy number; one run | The holdout shows overfitting |
| D-26 | Accepted (explicit, 2026-10-16; I-02) | Deployment decided at S-24 with IT, before the catalog UI; deployment-agnostic design; HTTPS for any non-loopback origin | Deciding now without IT input | IT answers; pilot timing |
| D-27 | Accepted (explicit, 2026-10-16; I-02) | CI on GitHub Actions from the first code step; the owner merges only on green | Local runs only (V2) | — |
| D-28 | Accepted (explicit, 2026-10-31; S-09 Q1) | HEIC is decoded with pillow-heif (exact pin; 1.8.1 at S-09), with no parity run; its binary wheels are GPLv2 (they bundle the x265 encoder), so nothing is distributed with them before licence advice (I-15) (owner, 2026-10-31). Decided after the trigger "pi-heif maintenance stops" fired (`[DOC r11]`) | pi-heif: discontinued at 1.4.0, its final release, whose bundled libheif 1.23.0 has CVE-2026-84383 (owner, 2026-10-31) | Licence advice (I-15); pillow-heif maintenance stops, or an advisory applies to its bundled libheif (owner, 2026-10-31) |
| D-29 | Accepted (explicit, 2026-10-16; I-02) | Measure before build: no frontend step (S-25 onward) before the S-15 decision; P2 steps independent of the model, and S-24 (D-26), may run while P1 waits on the owner | Building UI parity first | The owner needs an earlier demo (I-16) |
| D-30 | Accepted (explicit, 2026-10-19; fallbacks 2026-10-23) | Claude (Anthropic) is the only model provider, for metadata and abstract (owner). Server-side model fallbacks are off everywhere (owner, 2026-10-23). Exit path if no setup passes S-15 after S-16, picked by the owner before S-15 (I-06): (a) the abstract labelled a draft to proofread; (b) claude-fable-5-1 for the abstract only, the owner accepting the cost explicitly; (c) metadata only, with manual abstract entry; (d) reopen the provider decision (OpenAI as the alternative) | A cross-provider comparison (owner, 2026-10-19) or a second provider (owner, 2026-10-10); Gemini (owner, 2026-10-10); PP-OCRv5 for the abstract; Surya OCR 2 (owner: never re-propose); server-side fallbacks to another model (owner, 2026-10-23) | No setup passes S-15 after S-16 and the owner picks (d); a retirement notice for a model in use; the plan credit ends (I-40); the owner asks |
| D-31 | Accepted (explicit, 2026-10-19; grids and rule 2026-10-23) | claude-sonnet-5-5 and claude-opus-5-5 are compared by numbers (owner). The indicative S-04 smoke and S-37 full run on ds@v1 drop only setups clearly worse on every measure; S-15 compares the remaining setups on ds@v2 with frozen prompts, 3 runs each, and picks the winner by §3.4 (its tie-break and split rule). Grids: metadata Sonnet at effort low, medium and high, Opus at low and medium; abstract both at medium and high; adaptive thinking | claude-haiku-5-5 as a candidate (owner, 2026-10-19) | A retirement notice; a drift-canary alert (§3.6); production cost matters (Haiku); a new Sonnet or Opus model id |
| D-32 | Accepted (explicit, 2026-10-23) | Every call uses the Messages API through the `anthropic` SDK (exact pin) with structured outputs (a versioned Pydantic model sent as `output_config.format`; through `messages.with_raw_response.create` with the public `transform_schema` and our own validation since decision 1 (b) of `[DOC r24]`, owner, 2026-11-07, in place of `messages.parse`) under the request contract of §4.5 (explicit effort, thinking and `max_tokens`; no sampling parameters, prefill, tools, caching or server-side fallbacks; oversized images rejected; key and base URL passed explicitly from `PROVIDER_API_KEY` and `PROVIDER_BASE_URL`) | SDK and account defaults; JSON without a schema or parsed from free text (NC-24); forced tool use or a prefill to obtain JSON; the Message Batches API for evals (an eval-only path, R-22) | A new SDK major version; Anthropic changes structured outputs or the parameters a model accepts; zero data retention granted |
| D-33 | Accepted (explicit, 2026-10-31; S-09 round 5) | The backend normalizes and sizes every image per slot within Claude's limits (§4.4), as built in S-09 with the crop on (owner, 2026-10-31): decode by content (HEIC on the server), orient, strip metadata, cut each side only at a verified page edge (texture alone never verifies one; on a cover the board stands in for the paper; a margin of 3%† of the photo), a side left uncut staying uncut for safety and the full photo when no side is verified, resize to a long edge ≤ 2576 px and ≤ 4,784 visual tokens, encode JPEG; every image block sets `oversized_image: "error"` | Provider auto-sizing (Claude's silent downscale); one size for all slots; client-side processing | Anthropic changes the image limits or tiers; S-14 or S-16 measurements favour another size or crop; S-04 or S-37 show that crop area or page size affects Claude's reading: then only the rules for the uncut sides are refined, the verified-edge logic staying (owner, 2026-10-31) |
| D-34 | Accepted (explicit, 2026-11-07; S-10 Q2) | Retry policy and deadlines §4.6, with the classifier table of `[DOC r20]` (owner, 2026-11-07): SDK retries off; at most two attempts per call, the second only for transient outcomes: timeout, unreachable, 500 `api_error`, 504 or any `timeout_error`, 529, a 429 with `retry-after` ≤ 20 s, schema_invalid and empty; never on quota, auth, image, refusal or truncated, nor on 502, 503 or anything unlisted; a 429 without `retry-after` is PROVIDER_QUOTA_EXHAUSTED only with the spend-cap code or message, otherwise PROVIDER_RATE_LIMITED; the attempt timeout (450 s† until S-04, within 60–600 s) outlasts a call that runs to `max_tokens` at the measured speed, so such a call is a model failure, never a timeout; the call and job deadlines (920 s, 950 s) are derived, never set; a body that is not the API's JSON is unreachable whatever its HTTP status (a firewall's HTML 403 or 504 means the network, with one retry), never PROVIDER_AUTH or a timeout (decision 2 (a) of `[DOC r23]`, owner, 2026-11-07) | SDK default retries; no retries at all | A measured transient failure rate above 2% |

What these lock in (watch the signal; details in each HISTORY record):

| Decision | Locks in | Watch |
|---|---|---|
| D-30 one provider | no in-plan fallback for an accuracy gap or an outage; data processed outside Saudi Arabia; the dev budget is the owner's plan credit (I-39, I-40) | S-04, S-37 and S-15 results; outage length; the university's review |
| D-31 Sonnet and Opus | weights are pinned per id, the serving around them can change; a retirement comes with at least 60 days' notice | Anthropic's deprecations page and release notes; canary; correction rates |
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
| 3 | S-03 | Claude Console: plan credit, dev workspace, key and limits | owner | P0 | Done | I-03 | — | n/a (owner step) |
| 4 | S-04 | Indicative evaluation: pipeline, smoke, report | measure | P1 | Proposed | S-02, S-03, S-09, S-10, S-11, S-36 | v3-step-04-feasibility-spike | — |
| 5 | S-05 | Inventory the V2 code for porting (read-only) | diagnose | P0 | Done | S-02 | v3-step-05-v2-inventory | PR #22 · 9ee602f · 2026-10-24 |
| 6 | S-06 | Library, network and IT fact-finding | owner | P0 | Planned | — | — | — |
| 7 | S-07 | Backend foundation: package, settings, CI | build | P1 | Done | S-05 | v3-step-07-backend-foundation | PR #23 · 10d4388 · 2026-10-29 |
| 8 | S-08 | Port the pure V2 core with its tests | build | P1 | Done | S-07 | v3-step-08-port-core | PR #24 · 63e88be · 2026-10-30 |
| 9 | S-09 | Image pipeline with fault matrix; HEIC decoder decision | build | P1 | Done | S-08 | v3-step-09-image-pipeline | PR #25 · cf15c62 · 2026-10-31 |
| 10 | S-10 | Provider adapter: request contract, outcomes, retries, deadlines, pricing | build | P1 | In review | S-07, S-38 | v3-step-10-provider-adapter | — |
| 11 | S-11 | Extraction service: schemas, draft prompts, validators, title composition, live smoke | build | P1 | Proposed | S-09, S-10, I-04 | v3-step-11-extraction-service | — |
| 12 | S-12 | Eval harness, ds@v2 ground truth, V2 baseline re-scored | build | P1 | Proposed | S-11, I-05 | v3-step-12-eval-harness | — |
| 13 | S-13 | Holdout capture and ground truth | owner | P1 | Proposed | I-04, I-35 | — | — |
| 14 | S-14 | Develop and freeze prompts v1 on the dev set | measure | P1 | Proposed | S-12, S-37 | v3-step-14-prompts-v1 | — |
| 15 | S-15 | Compare the remaining Sonnet and Opus setups on ds@v2; model decision record | measure | P1 | Proposed | S-14, I-06 | v3-step-15-model-decision | — |
| 16 | S-16 | Bounded tuning round (only if no setup passes) | measure | P1 | Proposed | S-15 | v3-step-16-tuning-round | — |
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
| 36 | S-36 | Bind the docs to Claude (Anthropic) as the only model provider | docs | P0 | Done | S-02 | v3-step-36-claude-provider | PR #21 · cc8a588 · 2026-10-23 |
| 37 | S-37 | Full indicative run on all 15 items; statistics; report | measure | P1 | Proposed | S-04 | v3-step-37-full-indicative-run | — |
| 38 | S-38 | JSON logging with redaction | build | P1 | Done | S-07 | v3-step-38-json-logging | PR #26 · f93d075 · 2026-11-06 |

Phase exit criteria:
- P0: tag `v2-final`; V3 docs on `v3` with the doc lint passing; deny rules active; inventory done (it stands in for a
  P0 review); plan credit linked and a dev workspace with a spend limit (S-03); S-06 questions sent.
- P1: the indicative evaluation reported (S-04 smoke, S-37 full run) and the setups carried to S-14 recorded; the
  model decision record accepted under the pre-registered rule with [eval, live] evidence on ds@v2, or the
  owner's exit decision; field-contract@v1, prompts v1 and schemas v1 frozen; S-17 review findings recorded as I-rows.
- P2: every endpoint green at [integration, stub] (the integration suite stands in for a P2 review); a copy of the real
  V2 database migrated losslessly; one live extraction through HTTP recorded.
- P3: the full [browser-e2e, stub] suite green on the built SPA, including the one-call test; [browser-e2e, live] on 5
  items; the owner's [manual] review; HTTP-path scores equal service-path scores within noise; V2 runtime removed.
- P4: installed on the target; runbook and IT fact sheet; backup and restore drilled; S-33 findings handled; pilot with
  audit; go or no-go recorded. P5: `main` carries V3; RunPod resources deleted; README current.

Outlines of later steps (non-binding until each gets a full spec in its spec round):
- S-04: indicative only, on ds@v1 with its known defects flagged ("the beginning, not the basis"; owner, 2026-10-19),
  after S-09, S-10 and S-11, because rules come first (owner, 2026-10-23; I-41): a runner and the §3.2 scorers it
  needs, in `backend/evals/` and shared with S-12's harness (never spike-only code), call the S-11 extraction service
  (R-22), which reaches Claude only through the S-10 adapter (R-24) and uses the S-09 images (the automatic page crop
  that keeps the full photo when unsure; identical images for every setup); `max_tokens` 16,000 for both call types;
  JSON only, no plain-text arm; no warm-up call. A smoke of 1 run on item04, item06 and the book among items 13–15 (no
  abstract page; item11 optional): metadata Sonnet at effort low, medium and high and Opus at low and medium; abstract
  Sonnet and Opus at medium and high; adaptive thinking; plus a Sonnet abstract arm with `between_tools` (3 calls)
  that joins S-37 only if thinking clearly adds time and nothing else. A metadata comparison (owner, 2026-10-29): the
  title page alone against the title page plus the cover, on the existing photos (every item has cover.jpg and
  inner.jpg; V2's prompt called the second "an inner page (often the title page)", so the spec round checks which photo
  is the title page and costs the setups that run it). The smoke measures the output speed that sets the attempt
  timeout (§4.6) and shows the owner the crops; report [eval, live]; after it only setups clearly worse on
  every measure are dropped; stop for the owner's approval. A paid run waits for the §3.4 Console check, in a later
  credit cycle (I-39). Deadline: the current credit expires 2026-12-06 (UTC), so S-04's evaluation runs before then,
  after S-11, which waits on I-04 from the S-06 visit (I-39; `[DOC r26]`). Ledger: L.4 M7, MF-05.
- S-11: schemas v1 as drafts (frozen in S-14), draft prompts v0, validators and flags, title composition, extraction
  service; live smoke on both models [integration, live].
- S-12: runner with manifest check, scorers including edit burden and deletion runs, run records, rescore, report
  [unit], on the S-04 runner and scorers where they exist; owner repairs and proofreads ground truth to ds@v2 (I-05);
  V2 baseline report on ds@v2 [eval] (no live calls).
- S-13: 10–15 new items photographed by staff (I-35); ground truth per field-contract@v1; stored in the gitignored
  `eval/holdout/` (R-10, I-13); optional PP-OCRv5 baseline (I-19). This outline is the owner checklist; Claude Code
  records the results in §3.1 and its `[DOC rN]` entry.
- S-14: at most 4 measured iterations on all 15 items, each run on both models (setups chosen from the S-37 report),
  each with a run id and prompt version [eval, live]; ends by freezing prompts v1 and schemas v1.
- S-15: the §3.4 protocol with numbers fixed in the spec: the Sonnet and Opus setups left after S-37, 3 runs each on
  ds@v2 with the frozen prompts; adjudication → ds@v2.1; decision record with gates and selection numbers [eval, live];
  timeouts recalibrated from the measured speed and p95; image token counts recorded.
- S-16: only if no setup passes: pre-registered matrix (a tighter page crop, two-half tiling of dense abstract pages
  with both halves in the page's one call (D-13), effort), same gates [eval, live]; a prompt-text cause returns once to
  S-14; then the exit path (D-30).
- S-17: a fresh, read-only Opus review of P1 code, eval artifacts and docs; findings become I-rows.
- S-18: app factory, middleware order, error envelope, global handler, instance lock; migrations on a V2-shaped fixture
  and on a copy of the real database: row counts and JSON byte-equal, backup created, re-run no-op [integration];
  S-18 installs and pins fastapi, starlette and uvicorn itself (owner, 2026-10-29).
- S-19: setup, login, logout, password change, session expiry and revocation, CSRF, TrustedHost, throttle [integration];
  V2's password reset script ported (it needs the account storage of S-18 and S-19; moved from S-08 by S-05, confirmed by
  the owner, 2026-10-24); its N=2^17 hashes come from S-08's password port, which raises maxmem in `verify_password`
  with the cost and tests it (`[S-05 FINDINGS]` C7).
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
- S-27: upload slots by role (desktop and 360 px): the title page first and required, the cover optional, standing in
  when a book has no title page or it is damaged (§2; owner, 2026-10-29), with a reminder when only a cover is uploaded
  (the title page is the more accurate source: is there none?; owner, 2026-10-30), then the abstract pages; extract, honest wait
  with real stages, cancel, re-attach after reload; the metadata reviewable while the abstract runs (progressive
  delivery, §4.13); the one-call test [browser-e2e, stub]; corrupt-file message in the slot; 3 live items
  [browser-e2e, live].
- S-28: review with null states, flags, large photos and a tall abstract area; copy after edit; duplicate banner survives a theme change;
  required fields; a null `language` offers two buttons, Arabic and English, and `language_conflict` shows as a flag (§2;
  owner, 2026-10-29; whether a choice is needed to save follows I-04); Save disabled with its reason until the job ends,
  the abstract shown only when every page is ok (§4.13); save; done; edit without a duplicate record; partial retry
  [browser-e2e, stub]; 3 live items.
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
- S-37: indicative only (ds@v1, known defects flagged), after the owner approves the S-04 smoke report: the S-04 setups
  not dropped (the `between_tools` arm only if it qualified) and S-04's metadata comparison (the title page alone
  against the title page plus the cover; owner, 2026-10-29), 3 runs on all 15 items in a randomised interleaved order
  (seed recorded), through the same `backend/evals/` runner, S-11 extraction service and S-10 adapter as S-04 (R-22,
  R-24; no spike-only code); statistics per setup and component (the §3.2 metrics, catastrophic pages, run-to-run
  spread with the §3.4 noise margin; cost reported, never gated); report [eval, live]. Before the run the owner makes
  the §3.4 Console check (the remaining credit at least twice the expected cost, otherwise it waits for the next credit;
  I-39). Afterwards only setups clearly worse on every measure are dropped; the rest go to S-14 and S-15. No model
  decision (D-31: S-15 decides).

## §7 Open-issue register

Owner queue, in order: S-06 visit in week 1
· I-04 before S-11, which also gates S-04 and S-37 · I-05 and I-35 as soon as I-04 is answered · I-19 (the RunPod
volume) with I-35 · the §3.4 Console check before the S-04 smoke and again before S-37, and the smoke approval (I-39)
· I-06 before S-15 · I-03 and I-40 before S-34 · the rest when their step is Next.

Types: question (owner decision), risk, bug, debt. Severity: H = before daily staff use; M = next round; L = tidy.
Closed issues move to HISTORY as `[I-xx CLOSED]`.

| ID | Type | Sev | Summary | Next action | Blocks |
|---|---|---|---|---|---|
| I-03 | question | H | Anthropic account: development runs on the owner's Max-plan credit (S-03 done; limits in §4.6). Open: who owns and pays for production (pilot vs production; likely a university-owned Console organization, I-40); prod workspace, limits, alerts (recipient kept outside the repo) and key lifetime; a cost bar before the pilot (cost is report-only until then, §3.4) | owner, before S-34 | S-34 |
| I-04 | question | H | Field contract v1; it stays @v0 until every item is answered. Answered (owner, 2026-10-29; §2): names exactly as printed, space for space; `language` is needed and binary, with its three-step rule and the `language_conflict` flag; the title page is the required primary source and the cover optional. Open, each for the S-06 visit (the owner's question sheet holds them): the title rule (S-06 visit; wait for the Midad form screenshot); academic ranks and degree suffixes (S-06 visit); several supervisors (S-06 visit); Arabic or English college and department names on English theses (S-06 visit); required fields (S-06 visit); maximum abstract pages, bilingual order (V2's upload screen took exactly one abstract page and required it) and the student-ID line in the abstract header (S-06 visit) | owner, from the S-06 visit | S-11, S-13 |
| I-05 | question | H | Ground truth to ds@v2 (owner): item01 college; the four bilingual references; `year` stored as a number, not a string, in 05, 11 and 12; abstract references stored as one line, without a page separator; conventions per field-contract@v1; title parts; per-page abstract references proofread against every image (the largest owner task); S-05's defects in `[S-05 FINDINGS]` part C5. Open owner question: restore item10's second abstract image (abstractEN.jpg, deleted in V2 Step 20, kept in git history) or keep 48 photos | start as soon as I-04 is answered | S-12 |
| I-06 | question | H | Measurement: accept the abstract bar and the 2-point margin; gate numbers and noise floor; which exit path (a)–(d) applies if no setup passes (D-30). Decided (owner, 2026-10-19 and 2026-10-23): the tie-break, cost report-only, the split rule and the catastrophic counts (§3.4) | owner, before S-15 | S-15 |
| I-07 | question | M | Accounts: single or multiple users; password policy (V2: 6 characters minimum); session idle and absolute expiry | owner | S-19 |
| I-08 | question | M | Image retention after save (proposed 30 days) and on discard | owner | S-20 |
| I-09 | question | M | Review and wait UX: processing-location wording (photos sent to Anthropic; retention as in §4.10); a manual-entry path when extraction fails; scope of review flags; real stages on the waiting screen (progressive delivery is decided, §4.13) | owner | S-27, S-28 |
| I-10 | question | M | Records: keep V2's 13 CSV columns and export-all; the exact Arabic headers and how they match Midad's columns (export-format data in the backend: owner, 2026-10-24, `[I-44 CLOSED]`); re-measure the 0.90 duplicate threshold on V3 data | owner | S-23 |
| I-11 | question | H | Pilot acceptance numbers (hands-on minutes per item, items per day, p95, floors) and the pilot-minimum list (§1.4) | owner, using S-06 timings | S-25 |
| I-12 | question | H | Deployment model; how photos get from the phone to the tool and whose phones are used (personal or library-owned); IT and data-protection approvals; the named operator | owner with IT | S-24 |
| I-13 | question | M | Real thesis data in git: purge the history (eval photos, an old test cover) before sharing the repo with IT, or accept; may new raw eval outputs and the holdout be committed | owner | S-32, S-35 |
| I-14 | question | L | Midad: does it import MARC21 or CSV; port the disabled automation scaffold later or not; if it is ported, port 6ca4c4f (the V2 Step 5 fix; on `main`, not in `v2-final`) with it (I-01, 2026-10-16) | ask the Midad administrator (S-06) | — |
| I-15 | question | M | IP arrangement before accepting university hosting, money or staff time; SAIP filing on the pilot-ready V3; licence inventory (GPL wheels) | owner | S-32 |
| I-17 | question | L | Visuals: self-host the Aref Ruqaa wordmark font; fix the faint secondary-text contrast; de-decoration | owner | S-25 |
| I-18 | question | L | Parked ideas: batch or queue UI; RAG search; server sync; born-digital PDF lookup, the owner's Option B (owner, 2026-10-19 and 2026-10-23): take the abstract from the library's thesis-PDF repository, matched by title and author; PDF text extraction is unreliable for Arabic, so a later design would render the matched abstract page to an image and use the same abstract call; nothing is built now (D-29); the questions for the library come later. The owner's wider aim (2026-10-29): Saudi public and municipal libraries, books as well as theses. Parked with it: the back of a Saudi book's title page usually carries the ISBN, the legal-deposit number, the publisher and King Fahd National Library's cataloguing-in-publication data (KFNL issues the deposit number before publication, is the national ISBN centre and has its cataloguing card printed in the work, `[DOC r8]`; the placement on the back of the title page is unverified); these fields are outside the current contract; nothing is built now (D-29) | after the pilot | — |
| I-19 | question | H | RunPod: the pod is stopped (owner, 2026-10-16); the volume stays until the holdout decision: delete it once it is decided whether PP-OCRv5 should transcribe the holdout for a V2 baseline (S-13) | owner, with I-35 | — |
| I-20 | question | H | Operations: named operator; alert mailbox; drift canary schedule and where it runs; runbook owner | owner | S-34 |
| I-21 | question | M | Pilot audit: who re-checks which sample of approved records against the photos | owner | S-34 |
| I-22 | risk | H | Claude's abstract transcription falls below the V2 bar (dropped or rewritten lines), with no in-plan fallback; the only public number is third-party (`[S-36 FINDINGS]` F22: Opus 5.5, 10 real scans, one run), none for Sonnet 5.5 | S-04 and S-37 (indicative), the S-15 gates, S-16, then the D-30 exit path | — |
| I-23 | risk | H | A broken or too-small ruler picks the wrong model, or prompts overfit the 15 items | proofread ds@v2, adjudication, 3 runs, noise margin, frozen prompts, holdout | — |
| I-24 | risk | H | V3 never leaves the owner's Mac: deployment undecided; IT and data-protection approvals slow | S-06 in week 1; S-24 before the catalog UI | — |
| I-25 | risk | H | The throughput goal is missed because of photo transfer, abstract proofreading and seven pastes into Midad | S-06 timings, I-11, timing telemetry | — |
| I-26 | risk | H | Plausible-looking model errors pass review and reach Midad | large source photos, flags, correction telemetry, pilot audit | — |
| I-27 | risk | M | The campus network, a proxy or TLS inspection blocks the backend's calls to api.anthropic.com even when a browser gets through, or cuts long requests (V2's pod proxy cut them at about 120 s) | S-06 item 1; proxy setting; typed PROVIDER_UNREACHABLE | — |
| I-28 | risk | M | Model behaviour changes under the same id through serving changes (the weights are pinned; the router, safety classifiers and sampling can change), or a retirement forces a change (at least 60 days' notice) | fingerprints, drift canary, correction telemetry | — |
| I-29 | risk | H | Nobody operates the tool: billing, key expiry, deprecation mail, restarts, backups | I-20; health view; runbook | — |
| I-30 | risk | H | Scope creep delays the measurement and the pilot | D-29; phase gates; §1.4 and §1.5 | — |
| I-31 | risk | M | Tests pass on stubs while live fails; AI-written code drifts unseen | R-28 live smoke; E2E on the built SPA; CI; reviews S-17 and S-33 | — |
| I-32 | risk | M | Continuity: personal account and plan credit (I-40), IP entanglement, GPL wheels in a bundle, bus factor of one | I-03, I-15, runbook | — |
| I-34 | debt | L | V2 is frozen with known defects (double extraction on interaction, traceback on a corrupt upload, false "local processing" copy, missing edit path); V3 requirements cover them; V2 is not fixed unless I-01 says so | none unless V2 is demoed | — |
| I-35 | question | H | Holdout: size (proposed 10–15 items), who photographs it on which phones, and whether the library must approve the staff time; the dev set has only 3 books (owner, 2026-10-29), so the holdout should add books (the owner's wider aim, I-18) | owner, as soon as I-04 is answered | S-13 |
| I-38 | debt | L | The V2 venv's console scripts (`venv/bin/pytest`, `venv/bin/streamlit`) still name the repo's old location in their first line since the move of 2026-10-16 and fail with "bad interpreter"; run V2 tools as `venv/bin/python -m <module>` (S-05 runs V2's suite this way) | none unless V2 is run | — |
| I-39 | risk | M | The dev budget is the owner's plan credit: $100 per billing cycle, expiring at the cycle's end with no rollover, while the Console's spend counters reset on the 1st (UTC); a paid run that crosses the expiry or a limit stops mid-run (requests stop; nothing is charged). The current credit (the owner's Console check, 2026-11-07, `[DOC r26]`): $100.00 of $100.00 promotional credit for the API, granted 2026-11-03 and expiring 2026-12-06 (UTC) | each paid run inside one cycle; the §3.4 Console check before every paid run; the evaluation (S-04, S-37) uses a later credit cycle, not the one expiring 2026-11-06 (owner, 2026-10-23; decision 19 cancelled); S-04's evaluation, which needs S-11 and so I-04 from the S-06 visit, must run before 2026-12-06 (`[DOC r26]`) | — |
| I-40 | risk | H | The API credit belongs to the owner's personal Max plan and one linked Console organization (only support can change the link): if the plan lapses or the owner leaves, new credits stop; it cannot fund production or a university deployment | I-03 names a production payer and organization before S-34; switching is a new key plus a live smoke, no code change | S-34 |
| I-46 | question | L | V2's database holds `language` values V3 never writes: `mixed` on 1 final_json row (2 extracted_json rows), and `arabic` on 2 final_json rows (3 extracted) whose titles are in Latin script (V2's model judgment before its Step 19, K-41); R-17 keeps stored values, so the records list, the edit screen and the CSV need a rule for showing and editing them (counts from a deleted copy, `[DOC r8]`) | owner, at the S-23 spec round | S-23 |
| I-50 | risk | M | Absolute file paths in log lines (traceback frames, a `py.warnings` line's source) carry the OS account name; no redaction class covers a home-directory path (`[DOC r19]`, `[DOC r20]`) | S-18's spec round, before log files or the diagnostic bundle leave the machine | — |
| I-51 | risk | M | Structured outputs do not guarantee the capitalization of `enum` values (Anthropic's structured-outputs page, "Invalid outputs", read 2026-11-06), and AbstractPageV1's `page_status` is an enum (§4.4): a value that differs only in case could fail the schema or slip past a check | S-11's spec round: a case-insensitive match or a schema without the enum (owner, 2026-11-07) | — |

## §8 Glossary

- Item: one thesis or book being catalogued; owns its images, jobs and at most one record. Role: cover, title_page or
  abstract_page (with a page index).
- Job: one extraction run. Component: its metadata part or abstract part. Attempt: one HTTP call to the Anthropic API (a
  row in `provider_calls`); a call has at most two attempts. Outcome: the typed result of an attempt, page or component
  (§4.6).
- Record: the librarian-approved values; `extracted_json` = what the model returned (immutable); `final_json` = what the
  librarian approved.
- Fingerprint: model requested and returned, effort, thinking mode, page crop, per-slot long edge and JPEG quality,
  max_tokens, timeouts, prompt and schema versions with SHA-256, SDK version, service tier, inference geo.
- ds@vN, metric@vN: dataset and metric versions. Dev set: the 15 items. Holdout: new items scored only at decision points.
- Edit burden (§3.2); drift canary (§3.6); correction telemetry: per-field differences between extracted and approved
  values, stored at save.
- Single-flight: at most one queued or running job per item. Idempotency key: a client id that makes a repeated request return the
  same job or record.
- Sonnet, Opus, Haiku, Fable: the four model ids of §4.15. Effort: `output_config.effort`. Thinking mode: the `thinking`
  setting (adaptive; Sonnet's `between_tools`). Visual tokens: ⌈w/28⌉ × ⌈h/28⌉ per image. Setup and configuration
  (§3.4). Indicative evaluation: the S-04 smoke and the S-37 full run on ds@v1.
- Current truth vs target: built and verified vs planned in §4. "V2 Step N" vs "S-NN": V2 roadmap vs V3 steps.

## §9 Step specifications

### S-06 — Library, network and IT fact-finding (owner)
Type: owner · Phase: P0 · Branch: — · Depends on: — · Decision output: inputs to I-03, I-11, I-12, I-14, I-15

Goal: the facts that can stall deployment for weeks are known early, before the deployment decision.
Checklist (one visit of about an hour, plus three messages):
1. Network: on a library PC, open https://api.anthropic.com/v1/models in Edge or Chrome. A JSON error (for example about
   a missing API key) means the API is reachable; a block page, certificate warning or timeout means it is blocked.
   Click the padlock and note the certificate issuer (not a public authority → TLS inspection). Note whether the browser
   uses a proxy (Windows Settings → Network → Proxy) and any PAC address. If Command Prompt is available, run
   `curl.exe -sS https://api.anthropic.com/v1/models`. If a central server is a candidate, repeat these checks on it. If
   this check was done before 2026-10-23 against the previous provider's host, repeat it.
2. Publicity: for 5 eval theses, check what the library website shows (author, supervisor, abstract; any student ID).
3. Approval: send IT or data governance a short description (what is sent, to whom, processed by Anthropic outside
   Saudi Arabia, deleted within 30 days (flagged content kept up to 2 years, §4.10), not used for training by default)
   and ask whether a pilot is allowed and which approval it needs.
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

### S-10 — Provider adapter: request contract, outcomes, retries, deadlines, pricing
Type: build · Phase: P1 · Branch: v3-step-10-provider-adapter · Depends on: S-07, S-38 · Decision output: D-34 (the
owner, at the latest before round 3 builds the policy)

Goal: every call to Claude goes through one adapter that sends exactly the §4.5 request with the owner's key and
returns a typed outcome, with its §4.12 code, usage, cost and request id, after at most two attempts within fixed
deadlines, logged without secrets or content; proved on a mock transport and by one live call per model; built in
five rounds on this branch (R-12; Q1, owner, 2026-11-07).
Why now:
- Observed: S-04, S-11 and every extraction reach Claude only through this adapter (R-24, §6); V2 never retried
  (NC-05), had one 360 s timeout tuned to a pod proxy (NC-09, K-165) and logged no failure (K-163, K-166).
- Observed in the SDK's source (anthropic v2.3.0 and v2.6.0; `[DOC r20]`): `import anthropic` calls
  `logging.basicConfig` when `ANTHROPIC_LOG` is `debug` or `info`, a plain root handler beside S-38's;
  `ANTHROPIC_CUSTOM_HEADERS` adds headers to every request even with the key and base URL passed; the
  `ANTHROPIC_OPEN_TELEMETRY*` names set tracing, span content included, unless the client is given its own option; the
  default HTTP client adds proxies from the environment and from the macOS or Windows proxy settings unless a transport
  is passed; the key goes out as `Authorization: Bearer`; `messages.parse` takes no `inference_geo` (`create` does); a
  raw response's `parse()` checks the text against the schema, so a truncated or refused output raises before
  `stop_reason` is read.
- Observed (`[DOC r20]`): httpx2 verifies TLS against the OS trust store (truststore) and reads `HTTP(S)_PROXY`,
  `NO_PROXY`, `SSL_CERT_FILE` and `SSL_CERT_DIR` unless `trust_env` is off; its timeouts bound each network wait, not
  the request; the API also sends `timeout_error` with a 500; the §4.15 prices are unchanged.
Decided (binding for this step; the §6 outline, §4.5 (D-32), §4.6, §4.12, §4.14 and the owner's rules cited):
- Module (R-24, R-25, §4.3; MF-18): `backend/libtool/provider/` owns every Anthropic call; one module in it imports
  `anthropic` and no other code does (a scan of libtool/, evals/, scripts/ and tests/); the rest works on plain data and
  knows no domain meaning: S-11 passes in the Pydantic model, the images (S-09's JPEGs) and the texts.
- Client (§4.5): `AsyncAnthropic` with `api_key` from `PROVIDER_API_KEY` and `base_url` from `PROVIDER_BASE_URL`, both
  passed (R-11), `max_retries=0` (NC-05), explicit timeouts and its own `http_client`.
- Request (§4.5, D-32; MF-19, OD-12, NC-10, PM-15), unit-tested field by field: `messages.with_raw_response.create`
  (async, R-32), non-streaming, with `output_config.format` built from the caller's versioned Pydantic model by the
  public `anthropic.transform_schema` (decision 1 (b) of `[DOC r24]`, owner, 2026-11-07, correcting
  `with_raw_response.parse`, which anthropic 2.3.0's GA resource lacks, `[DOC r23]`; no private SDK module); an exact
  `model` id (K-56); explicit `max_tokens` (16,000 for both call types during evaluation; thinking counts, K-48, K-49),
  `output_config.effort` and `thinking` (`adaptive`; Sonnet's `between_tools` only for the S-04 arm);
  `service_tier: "standard_only"`; `inference_geo: "global"` as `create`'s typed parameter (decision 3 (b) of
  `[DOC r25]`, owner, 2026-11-07, correcting `extra_body`, chosen while the call was `parse`; the wire unchanged);
  each image a base64 JPEG block after
  its text label with `transformations: {"oversized_image": "error"}`, the instruction after the images; never
  `temperature`, `top_p`, `top_k`, a prefill, `tools`, `tool_choice`, `cache_control`, `fallbacks` or `speed`.
- Reading (R-24; K-58): the HTTP status and `error.type` first, then the envelope (`stop_reason`, `stop_details`, usage,
  the returned model) before the schema; the output validated against the model in our own code (pydantic) only on
  `end_turn` (decision 1 (b)); `max_tokens` → truncated (K-53, K-175);
  `refusal` → refused with its category; a schema failure → schema_invalid; no text or blank text, a thinking-only
  response included → empty (K-40, K-54, K-174).
- Outcomes (§4.6, §4.12; K-66, MF-20): one pure classifier maps the status, `error.type`, `error.details.error_code`,
  message prefixes, `retry-after`, the network exception chain and the envelope to an attempt outcome and a §4.12
  provider or output code, tested on recorded synthetic JSON; retries and deadlines follow D-34 as the owner decides it
  (MF-21, K-164, K-165, NC-09, K-182); a cancelled attempt is logged and its cancellation re-raised, never retried.
- Logging (S-38; K-166): one line per attempt from logger `libtool.provider`, its data in named fields: attempt, model
  requested and returned, outcome, code, HTTP status, error type and code, stop reason and refusal category,
  `request-id`, `anthropic-workspace-id`, service tier, inference geo, the four usage counts, cost, duration and
  `retry-after`; headers only as a mapping through `redact_fields`, an error body that is JSON parsed through `redact`,
  any body that is not the API's own error shape, JSON or not, logged by its status and kind (`not_api`) only, never
  its content (decision 4 (b) of `[DOC r25]`, owner, 2026-11-07; I-50's concern), the loaded key passed as a known
  secret; never image bytes, prompt or output text.
- Environment (Q3, owner, 2026-11-07): every name starting `ANTHROPIC_`, in any case, is refused at load in the
  environment and backend/.env (CONFIG_INVALID), as S-07 refused `ANTHROPIC_API_KEY`: `ANTHROPIC_LOG` bypasses S-38's
  handler, and a name the SDK adds later is covered too; the client's OpenTelemetry option is passed with traces and
  propagation off.
- Cost (§4.11): micro-dollars from the four usage fields (thinking billed as output) × a dated price table in
  settings.toml with its source page and date, re-read on Anthropic's pricing page whenever the table changes and
  before every measure step (A.3); a model without a price is refused, never costed at zero.
- Settings (R-23, R-11; MF-28; C2 of `[S-05 FINDINGS]`): a required `[provider]` table, every value validated at load;
  the key and a proxy URL (it may hold credentials) only from the environment or backend/.env; the key required only by
  the provider client's factory (`require_provider_key`), so the tests, the image check and the app's other paths run
  without it (Q8 of `[DOC r6]`; Q5, owner, 2026-11-07).
- Pins (Q3 and Q4 of `[DOC r7]`, owner, 2026-10-29; C3 of `[S-05 FINDINGS]`): S-10 installs and pins `anthropic` (2.x)
  and `httpx2` only, each the latest release at least 7 days old at install time, `exclude-newer` moved to that cutoff,
  re-read on PyPI at install with dates and licences; transitive packages come with the lock. Tests use httpx2's
  `MockTransport` (§4.14), no test dependency; I-42 closes in round 1 with §4.14's note corrected (respx needs the
  `httpx` package and `httpx2.alias_httpx()` for the whole process).
- Tests (R-10, R-19, R-24; MF-53, K-190, NC-36): synthetic keys built at runtime, synthetic images and texts, no
  cassette, no recorded real response; integration tests inject the mock transport through the adapter's factory and
  import no SDK; no provider call outside the live check.
- Live check (R-28, R-19): one minimal call per model (claude-sonnet-5-5, claude-opus-5-5) with a synthetic image
  through the adapter, the key loaded by the app from backend/.env, which the owner fills and Claude Code never reads,
  prints or logs (R-11), run only after the owner's Console check on §3.4's terms (round 5), with an oversized
  synthetic image on Sonnet that must come back PROVIDER_IMAGE_REJECTED, never downscaled (Q6, owner, 2026-11-07).
- D-34 (Q2, owner, 2026-11-07): the classifier and policy table of `[DOC r20]`; attempt timeout 450 s† (wall clock,
  also httpx2's read wait), connect 10 s†, backoff 2–4 s, `retry-after` honoured up to 20 s; call deadline 2 × 450 + 20
  = 920 s and job deadline 950 s derived in code, never set; S-04's smoke logs each attempt's duration and output
  tokens, from which its report proposes the new attempt timeout (§4.6).
- Network (Q4, owner, 2026-11-07): the proxy (`PROVIDER_PROXY_URL`) and a CA file (`PROVIDER_CA_FILE`) only from
  settings, nothing discovered from the environment or the OS, through the adapter's own httpx2 transport with
  `trust_env` and redirects off (a 3xx or a body that is not the API's → unreachable), in place of §4.5's
  `DefaultAsyncHttpxClient(proxy=...)`, which adds the environment's and the OS's proxies; TLS trusts the OS store
  unless a CA file is set; the base URL in settings.toml, `PROVIDER_BASE_URL` overriding it: https only for the host
  api.anthropic.com and http only on 127.0.0.1 for §4.14's fake provider, anything else (look-alike hosts, a userinfo
  part, other ports or schemes) refused at startup, with tests (decision 2 (a), owner, 2026-11-07; round 2).
- Rounds (R-12; Q1, owner, 2026-11-07; revised sizes, decision 1 (a), owner, 2026-11-07): 1, 975 lines counted and
  accepted: pins, settings, prices (AC-1, AC-2, AC-6); 2 ≈ 1,100: types, the request contract, the classifier (AC-3's
  unit part, AC-4) and decision 2's base-URL host rule; 3 ≈ 1,200: the policy (D-34 accepted), the client, the adapter
  and its log line (AC-3's wire part, AC-5, AC-8, AC-9); 4 ≈ 800: the fault scenarios (AC-7) and I-52 (AC-12, decision 3
  (a), owner, 2026-11-07), with decisions 3 (b) and 4 (b) of `[DOC r25]`; 5 ≈ 550: the live check (AC-10), current truth, In review, with
  decision 3 (a) of `[DOC r26]` (older HISTORY files frozen); AC-11 each round; a Draft PR after
  round 1; CI green each round; each round's count reported at its end, never a stop.
Open for proposal (Q1 to Q6 are decided above, the round-1 kickoff, owner, 2026-11-07):
- Modules (R-31): provider/{types, contract, classify, policy, pricing, client, adapter}.py, client.py the one SDK
  importer, the envelope read from the raw JSON body before the schema check (built: `read_envelope`, round 2);
  scripts/live_check.py.
Out of scope (home): prompts, schemas, validators, flags, RESULT_ALL_NULL and OUTPUT_SUSPECT (S-11; K-54, K-174,
  K-175); the attempt-log table, stored error bodies, budget, JOB_COST_CEILING and usage (S-22; K-163, K-184, MF-26,
  PM-14); jobs, cancel states and the JOB_ codes (S-21; K-182); the health view, provider check and key-expiry countdown
  (S-18, S-29; K-170, K-232, MF-27); Arabic copy and stage names (S-27, S-28; K-141, K-176, NC-30, H2); upload, auth and
  save codes (S-19, S-20, S-23; K-13, K-67, K-109, K-142); log files and paths in log lines (S-18; I-50); the S-11 smoke
  with real prompts (§4.14); the processing-location wording (OD-15; I-09).
Acceptance criteria:
- AC-1 [static] (round 1) `anthropic` and `httpx2` pinned exactly by the 7-day rule, re-read on PyPI at install
  (version, upload time, licence, Python support); `uv lock --check`; the installed SDK's source read and recorded with
  file and line: what `ANTHROPIC_LOG` does, its loggers and what they log, the key header, every environment name read.
- AC-2 [unit] (round 1) the committed `[provider]` table loads; each missing or invalid value, a refused environment
  name (Q3) and a provider process without the key (Q5) → CONFIG_INVALID naming the setting, never the value.
- AC-3 [unit] (round 2) the request field by field as Decided, for each call shape (one image, two images, Sonnet's
  `between_tools`), each banned field absent; [integration, stub] (round 3) the JSON body and headers that the mock
  transport receives match it, with `anthropic-version` and no header from the environment.
- AC-4 [unit] (round 2) the classifier on recorded synthetic JSON: each row of the D-34 table, including end_turn,
  max_tokens, a refusal with its category, a thinking block before the text, a thinking-only response, a schema
  failure, an empty text, an unknown stop reason, each status and `error.type`, the spend-limit and credit-balance
  messages, `enforced_spend_limit_reached`, a 500 `timeout_error`, an image 400 and each network failure kind.
- AC-5 [unit] (round 3) the retry and deadline tables: at most two attempts; the second only for D-34's classes;
  `retry-after` honoured or not by its value; the jitter in range (seeded); the remaining-deadline rule; the derived
  deadlines; nothing retried after a cancel.
- AC-6 [unit] (round 1) cost per model from the four usage fields in micro-dollars, the `us` multiplier, an unknown
  model refused, the table's date and source present.
- AC-7 [integration, stub] (round 4) each §4.14 fault scenario that reaches the adapter, on the mock transport: 429 with
  `retry-after` then success; the spend-cap 429; 402; the spend-limit and credit-balance 400s; 529 then success; 500
  twice; 504; connect timeout; read timeout past the deadline; DNS, TLS and proxy failures; max_tokens; a refusal;
  schema-invalid, empty and thinking-only output; 401 expired key; 404 model; an image 400; a hung call cancelled: each
  gives its outcome, code and attempt count, and exactly that many requests reach the transport.
- AC-8 [integration, stub] (round 3) one redacted line per attempt with the Decided fields; at `[logging] level` DEBUG
  every line (the SDK's and httpx2's included) holds no synthetic key, no base64 run and no synthetic text value, and
  keeps the request id.
- AC-9 [unit] (round 3) the import scans: one module imports `anthropic`, and no code reaches a private (`_`-prefixed)
  SDK module (decision 1 (b) of `[DOC r24]`); each scan fails on what is seeded.
- AC-10 [integration, live] (round 5) the live check: each model ok with a valid parsed output, request id and
  workspace id returned, cache tokens 0, service tier and inference geo returned, cost computed (Q6: the oversized
  image); the output holds no key; the total cost reported.
- AC-11 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines (R-31); pytest with
  `-X warn_default_encoding` green; `uv lock --check`; `git status --short` only Touches; the R-12 count; doc lint
  PASS; [manual] the owner reports both CI jobs green.
- AC-12 [unit] (round 4; I-52, decision 3 (a), owner, 2026-11-07) CLAUDE_V3_HISTORY_2026Q4.md starts per HISTORY's own
  rule, CLAUDE_V3_HISTORY.md's last entry pointing to it and nothing in the old file rewritten; the doc lint reads both
  files for items 1, 2, 4, 5 and 6 (an ID defined in either counts; each file only grows from its base), with tests
  that fail first on the round-3 lint.
Evidence to show: the AC commands with output; the pins re-read; the SDK's source facts; a synthetic line per outcome;
  the live check's lines and total cost; the R-12 count per round.
Rollback: revert the PR (code, tests, settings.toml's `[provider]` table, pyproject.toml and uv.lock, docs); no data,
  schema or CI change; the untracked backend/.env stays the owner's.
Stop conditions: the installed SDK lacks `messages.with_raw_response.create` with its `inference_geo` parameter, the
  public `transform_schema`, `max_retries` or `http_client`, each checked in the combination the code uses (the lesson
  of `[DOC r24]`; `extra_body` unused since decision 3 (b) of `[DOC r25]`), or the request needs a field §4.5 bans; the work needs a dependency beyond the two pins and their
  transitive packages, a CI workflow change, a V2 import or real data (R-10, R-25, R-26); the SDK's import or use needs
  a warning filter or an implicit encoding under pytest's `filterwarnings = ["error"]` (R-27); a provider call outside
  the live check, or the live check before the owner's Console check (R-19); the key would have to be read, printed or
  logged by Claude Code (R-11); a live request rejected for a §4.5 field (reported; no workaround); an existing test
  needs a change beyond the settings helper's new `[provider]` table and Q5's key rule; observability/ needs a change
  beyond a bug fix with its failing test first
  (R-28). R-12 and the doc sizes are never stop conditions.
Touches (expected): round 1: backend/pyproject.toml, uv.lock, settings.toml, .env.example, libtool/settings.py,
  libtool/provider/ (new: __init__, pricing), tests/unit/test_settings.py (the helper's `[provider]` table),
  test_provider_{settings, pricing}.py (new); CLAUDE_V3 §4.5 and §4.6 (Q2, Q4), §4.14 (I-42), §4.15; round 2:
  provider/{types, contract, classify}.py, tests/unit/test_provider_{contract, classify}.py, and for decision 2
  libtool/settings.py, settings.toml (a comment) and tests/unit/test_provider_settings.py; round 3: provider/{policy,
  client, adapter}.py, tests/unit/test_provider_{policy, imports}.py and tests/integration/ (new: the fake on httpx2's
  MockTransport, the wire and log tests; not tests/fakes/), libtool/settings.py (`refused_names`), and for decision 1
  (b) of `[DOC r24]` provider/contract.py and tests/unit/test_provider_contract.py; round 4: tests/integration/ (the fault scenarios; fake_api.py's shared call), libtool/provider/adapter.py (the clock
  for the deadline scenario; decision 4 (b) of `[DOC r25]`), for decision 3 (b) of `[DOC r25]` provider/contract.py
  and tests/unit/test_provider_contract.py, and for I-52 tools/check_docs.py, backend/tests/unit/test_check_docs_history.py
  (new, beside test_check_docs.py, R-31), CLAUDE_V3_HISTORY_2026Q4.md (new), CLAUDE_V3_HISTORY.md's last entry (`[I-52 CLOSED]`),
  CLAUDE.md §0 and §5 (the HISTORY files named) and the CLAUDE_V3 header; round 5: backend/scripts/ (new: live_check), pyproject.toml (mypy files), CLAUDE.md §7, and tests/unit/test_live_check.py
  (new: the offline parts), classify.py's note and tests/unit/test_provider_classify.py (the API's image message), for
  decision 3 (a) of `[DOC r26]` tools/check_docs.py, test_check_docs_history.py and CLAUDE.md §5 item 6, and for
  decision 2 (a) of `[DOC r26]` CLAUDE_V3 §0, with I-39 and the S-04 outline (the credit's expiry); each round: the CLAUDE.md
  header, CLAUDE_V3.md (STATUS; current truth §4.2, §4.3, §4.5, §4.6, §4.11, §4.12, §4.14, §4.15; D-34's row),
  HISTORY. Must not touch: the §4.2 V2 runtime files, venv/, eval/, data/, backend/.env, .github/,
  .claude/settings.json, libtool/{images, records, auth, domain, extraction}/.
STATUS · written 2026-11-07 on v3-step-10-provider-adapter · In review (rounds 1–5, Draft PR #27)
Merged: —
Result: every call to Claude goes through one adapter (public SDK names only) that sends the §4.5 request, classifies
  each attempt under D-34 within fixed deadlines, and costs and logs it without secrets; proved live on both models
Evidence: - [static] AC-1 (r1): the 7-day pins, `uv lock --check`, the SDK's source (`[DOC r21]`) · [unit] AC-2 61, AC-6 23
  (r1); AC-3 30, AC-4 77 (r2–r5); AC-5 14, AC-9 4 (r3); AC-12 13, each new test failing first on the lint before it (r4,
  r5) · [integration, stub] AC-3's wire part, AC-8 (r3); AC-7 26 (r4) · [integration, live] AC-10 (r5, `[DOC r26]`): both
  models ok, the oversized card PROVIDER_IMAGE_REJECTED in one attempt, 2,820 micro-USD, no key · [static] AC-11 each
  round: ruff, format, mypy, lint PASS; [manual] CI green r1–r4 (owner) · pytest 825 passed · R-12 975, 1,249, 1,433, 999, 455
Not verified: CI on round 5 (the owner reports it); the lint on a git base that already holds a continuation file
Deviations from spec: r1: the settings tests apart, the helper's `[provider]` table, the stop condition reworded; r2: the host rule;
  r3: tests/integration/'s fake, `refused_names`, decision 1 (b) of `[DOC r24]`; r4: the lint tests apart, the adapter's clock, item 7; r5: test_live_check.py
Scope proof: `git diff --name-only origin/v3` → the Touches and the four docs; untouched: the V2 runtime, venv/, eval/,
  data/, .github/, backend/.env and libtool/{images, records, auth, domain, extraction}/
Current-truth updates: §0, §4.2, §4.3, §4.5, §4.6, §4.10, §4.11, §4.12, §4.14, §4.15; D-32, D-34, I-39     Rules/decisions: D-34 Accepted     Follow-ups: closed I-42, I-52 · opened I-51
Later evidence (r22, 2026-11-07): CI green on backend-linux and backend-windows for round 1's commit on the Draft PR
  (owner, 2026-11-07)
Later evidence (r23, 2026-11-07): CI green on backend-linux and backend-windows for round 2's commit on the Draft PR
  (owner, 2026-11-07)
Later evidence (r25, 2026-11-07): CI green on backend-linux and backend-windows for round 3's commit on the Draft PR
  (owner, 2026-11-07)
Later evidence (r26, 2026-11-07): CI green on backend-linux and backend-windows for round 4's commit on Draft PR #27
  (owner, 2026-11-07)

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
Later evidence is appended ("Later evidence (rN, date): ..."); a false statement gets "Correction (rN, date)". CI is
evidenced by the owner's report alone: a manual AC reads "the owner reports both jobs green", and Later evidence records
"CI green" with the PR and date; step output is asked for only when a job is red (owner, 2026-10-30).

A.3 Measurement pre-registration checklist (filled in the spec of every measure step before any run): datasets and
versions; configurations and run counts; run order and seed; metric versions and normalizations; which fields each gate
pools (composed title? language?); how null truths count; denominators (item-runs or field-runs); "pooled" definitions;
how suspect, infrastructure, configuration and billing outcomes are counted; noise margin and tie-break; gate
thresholds; stop and abort rules; budget, the owner's Console check (credit balance and expiry, workspace spend-limit
headroom, key expiry); the price table re-read from Anthropic's pricing page (date); what is reported but not gated.

A.4 Issue row: `| I-xx | question|risk|bug|debt | H|M|L | summary | next action | blocks |`. Every finding from Claude Code,
the planning chat, a review or the owner gets an I-row or a "dismissed: <finding> — <reason>" line in a `[DOC rN]` entry.

END OF CLAUDE_V3.md
