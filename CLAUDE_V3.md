# CLAUDE_V3.md — Library Tool V3 · Plan of record

Doc set revision: r31 · 2026-11-14 · Now: S-11 (In review) · Next: S-04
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
extracts eight bibliographic fields (title, author, supervisors, year, college, department, abstract, keywords) plus a
helper `language`, which picks Midad's Arabic or English template (§2; Midad's classification field is a requirement
whose production is deferred, I-53); a librarian reviews and approves every value (R-13);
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
- Producing the value of Midad's classification field [the library's scheme for Arabic and English records is known,
  I-53]: a requirement only (owner, 2026-11-07); no derivation rule, algorithm or prompt until then.
- Never: model-reported confidence as a trust signal; agent frameworks (the pipeline is plain sequential code);
  barcodes; calendar conversion or normalization of stored values (R-17).

## §2 Field contract

Version: field-contract@v1 since r27 (2026-11-13): the owner's answers of 2026-10-29 (`[DOC r8]`) and of 2026-11-07,
whose source is the owner's own Midad cataloguing experience as a former trainee at the library (`[DOC r27]`), and V2's
binding rules where no answer replaces them; every I-04 item is answered (`[I-04 CLOSED]`). A change needs a new
version, a ground-truth update and re-scoring of stored runs; new model runs only if the extraction output changes.

Midad's templates (owner, 2026-11-07): the cataloguer first picks Midad's Arabic or English cataloguing template, then
fills every field of that template in its language. `language` picks the template; every other field is taken in the
template's language where the pages print it in both; a value printed only in the other language is extracted as
printed, never translated or transliterated (R-17), and flagged for the reviewer (§4.4).

| Key | Definition (binding) | Source | Format and null policy | Required to save (Midad) |
|---|---|---|---|---|
| title | Midad's one title field: the main title and its subtitle together, exactly as printed, original script, with the separator between them exactly as printed on the title page (no normalisation); a parallel title (the same title in the other language) is never entered, on English theses as on Arabic ones (owner, 2026-11-07). Wherever the title page breaks the title onto a new line with nothing printed between the parts (a subtitle on its own line, or a long title wrapped over several lines), the field gets one space; a printed separator is still kept exactly as printed (Q3 of `[DOC r28]`). Extracted in parts, `title_main`, `title_subtitle` and `title_parallel` (D-14), with the separator printed between the first two as `title_separator` (Q2 (a) of `[DOC r28]`); code composes `title`; `title_parallel` stays in the job result and is shown to the reviewer, never part of `title`. | cover, title page | text; null if not visible | yes |
| author | The student's (a book's author's) name exactly as printed, original script, space for space: «عبدالرحمن» and «عبد الرحمن» are different values (owner, 2026-10-29; ds@v2 references follow the image, I-05), in printed name order, with every academic title, rank or label removed: أ.د.، د.، الأستاذ الدكتور، سعادة، الطالب and their English equivalents (owner, 2026-11-07). Never a label word such as «إعداد»; never a cited or studied author. | cover, title page | text; null if absent | yes |
| supervisors | Every supervisor's name, main and co-supervisor alike, each exactly as printed, space for space, in printed name order, titles and ranks removed as for `author`; one entry per name, in the order printed; each name goes into its own Midad field (owner, 2026-11-07). Changed at @v1 from V2's one text `supervisor` to the list `supervisors`: schemas, validators, records, the CSV export (I-10), the ds@v2 references (I-05) and the review screen (S-28) carry a list; V2's records keep their one text as stored (R-17, I-46). | cover, title page | list of text in printed order; empty when none is printed (books) | at least one (owner, 2026-11-07) |
| year | The year numbers only, in both calendars when both are printed, each with its calendar marker as printed (for example «1445هـ / 2024م»); a printed month or day is dropped (Q6 of `[DOC r28]`, from the owner's Midad experience). Never converted between calendars or digit scripts, never coerced to a number. The model returns the date as printed (`date_printed`); code keeps its 4-digit year numbers, each with the calendar marker printed after it, in printed order, joined with " / " whatever is printed between them (R-18; decision 1 (a) of `[DOC r29]`). | usually the cover bottom; title page | text; null if absent | yes |
| college | The college exactly as printed, never translated, in the template's language: on an English thesis the English name as printed, on an Arabic thesis the Arabic one (owner, 2026-11-07). | cover, title page | text; null if absent | yes |
| department | As for college, for the department printed below it (owner, 2026-11-07). | cover, title page | text; null if absent | yes |
| abstract | The abstract's own text in the template's language only (an Arabic thesis: its Arabic abstract; an English thesis: its English one), at most two pages, transcribed verbatim, top to bottom, never translated, summarised, shortened or corrected; without the student's name, student ID, title, heading («المستخلص» / "Abstract") or keywords line (owner, 2026-11-07). One transcription per page; the template-language pages joined in page-index order with a blank line; shown only when every page succeeded. | abstract pages | text; empty when no abstract page was given | when the thesis has an abstract page; with none it is saved empty, which Midad accepts, and the reviewer confirms "no abstract" explicitly rather than saving it empty silently (owner's planning note for S-28, 2026-11-07) |
| keywords | New at @v1: the keywords printed on the abstract page, for Midad's own keywords field, in one field exactly as printed with the printed separators, in the template's language only, like the abstract (owner, 2026-11-07); without their label («الكلمات المفتاحية» / "Keywords"), a label word like any other; extracted from the abstract-page images into their own field by the abstract calls (§4.4). | abstract pages | text; null when none is printed | only when printed |
| classification | New at @v1, a requirement only: Midad has a classification field that must be filled (owner, 2026-11-07). Its production is deferred and not designed: no derivation rule, algorithm or prompt, and nothing extracts it (S-11 excludes it), until the library's scheme for Arabic and English records is known (I-53). | — (not extracted) | — | no: no field or CSV column now, and not required until the scheme is known (Q9 (a), Q10 (a) of `[DOC r28]`; I-53) |
| language | Binary helper derived in code, never asked of the model; its one use is choosing Midad's Arabic or English cataloguing template (owner, 2026-10-29), which the cataloguer picks first (owner, 2026-11-07). Arabic and Latin letters are counted as V2 counts them (`[S-05 FINDINGS]` VC-08); every other character is ignored. (1) In `title_main`, a script with at least 70%† of the letters decides; (2) otherwise the same count over `college` and `department` together decides; (3) otherwise null, and the reviewer picks Arabic or English. Flag `language_conflict` when (1) decides and college and department, counted as in (2), give the other script; the title wins. V2's `mixed` (its 15% rule) is not carried: it came from the parallel-language line inside V2's titles (`[DOC r8]`); stored V2 values stay as they are (R-17, I-46). | derived: `title_main`, then `college` and `department` | arabic, english or null (the reviewer picks) | yes (Q8 (a) of `[DOC r28]`): the reviewer's choice when null (S-28) |

General rules: not visible means null (an empty list for `supervisors`), never a guess; values are stored exactly as
returned or typed (R-17); a label word inside a value, or an academic title or rank inside a name, is an error that
code flags, never removes (the model is told to leave them out); the model is told to use only what is printed on the
pages. Never part of a value (Q12 of `[DOC r28]`): a stamp, seal, handwriting or library label; a position or
affiliation line printed under a name; a degree suffix such as "MSc", which counts as an academic title; the keywords'
own label.

Tashkeel (owner, 2026-11-14, the tashkeel rule of `[DOC r31]`; from the owner's Midad experience, catalogued fields
carry no Arabic diacritics): (a) code removes fathatan, dammatan, kasratan, fatha, damma, kasra, shadda and sukun
(U+064B–U+0652) and the superscript alef (U+0670) from `title` (every part), `author`, `supervisors`, `year`, `college`
and `department` as it composes them (R-18), like the title's line-break rule, so a model that copies the print and
one that leaves them out give the same value: an exception, like the line breaks, to these rows' "exactly as printed".
The model is not asked; the prompts are unchanged; the parts keep the model's output; letters, the hamza forms
(U+0653–U+0655 and U+065F included) and tatweel are never touched. (b) The abstract and the keywords are never changed
for tashkeel: with it or without it, both are as printed. (c) Tashkeel is never an accuracy criterion (§3.2).

Inputs per item, by role, never by position (owner, 2026-10-29): `title_page` (required: the primary source, as RDA
orders the sources, title page first and cover after; `[DOC r8]`), `cover` (optional; it stands in for the title page
when a book has none or it is damaged), `abstract_page` 0–2 (the abstract's pages in the template's language, at most
two, owner, 2026-11-07; a page in the other language is not entered, §4.4). Accepted: JPEG (including MPO), PNG,
WEBP, HEIC/HEIF, detected by content, never by extension (iPhone HEIC files are often named .jpg). One config source
drives the UI hints and the API limits.

Save rules: Midad's required fields are required to save (the table's last column; owner, 2026-11-07): title, author,
at least one supervisor, year, college, department, the abstract when an abstract page exists and the keywords when
printed (whitespace only counts as empty); a required field that the item does not print (a book's supervisors,
college, department) is saved empty only after the reviewer's explicit "not printed", like "no abstract", with no item
type now (Q7 (a) of `[DOC r28]`; S-23, S-28); a language (template) choice is required (Q8 (a)); other fields may be
null and are shown in an honest null state. Duplicates warn and never block: fuzzy similarity ≥ 0.90 on both title AND
author (measured on V2's real rows; re-measure on V3 data, I-10). Duplicate matching uses V2's own normalizer (ported in
S-08), which deliberately differs from the scoring normalization of §3.2.

## §3 Measurement

3.1 Dataset. `eval/item01`–`item15` is the dev set: books, master's and PhD theses, Arabic and English; 48 phone photos
at `v2-final` (HEIC files named .jpg, 9:16, up to 4536×8064 px); abstract pages on items 01–12, none on 13–15; two-page
abstracts on 01, 05, 06, 08, 09, 12 (01, 06, 08, 09 bilingual). A 49th photo, item10's second abstract image
(abstractEN.jpg), was deleted in V2 Step 20 and exists only in git history; whether it returns is an open owner
question (I-05; `[S-05 FINDINGS]` VC-19).
- The photos (counts and item numbers only, R-10; `[DOC r11]` and the survey of `[DOC r27]`): inner.jpg is the title
  page on all 15 items (cover.jpg: a thesis's bound board, a book's cover); 9 master's theses, 3 PhD theses (04, 09,
  10), 3 books (13, 14, 15); a subtitle on 01, 02, 03, 04, 07, 10, 14 and 15 (13 borderline), after a colon on 07
  only, otherwise on its own line (in parentheses on 02, 03 and 15, quotation marks on 10); a parallel title on 03 and
  04; two supervisors on 06 and 09; an academic rank before every thesis supervisor's name, a degree suffix after
  05's author; college and department printed in both languages on no title page (07's title page has neither, its
  cover both); printed keywords on 01, 02, 09 and 10; a header block with an ID-like number on the abstract pages of
  01, 02, 03, 04 and 10; no abstract longer than two photographed pages in one language (05 and 12 end on their second
  page); an unphotographed English abstract shows through on 02, 03 and 04.
- ds@v1 = eval/ at `v2-final`. Known defects: item01's college reference is wrong; the references of 01, 06, 08, 09
  hold one language of a two-language abstract (Arabic on 01 and 09, English on 06 and 08: each thesis's template
  language, so the right page for field-contract@v1's abstract, while the other page has no reference for per-page
  scores); `year` is stored as a number, not a string, in items 05, 11 and 12 (the three that print a month with it)
  and is null on 07, whose title page prints one; every abstract reference is stored as one line, with no page
  separator, as the full page (header, heading and keywords included); every thesis supervisor reference keeps the
  rank (K-22) and holds 06's and 09's two names as one text; 05's author keeps a degree suffix; conventions unsettled
  before field-contract@v1 (name spacing, degree suffixes, Arabic or English college and department names, letter
  case). The abstract references were transcribed with an AI assistant and never fully proofread against the images.
- ds@v2 = repaired per field-contract@v1 in S-12: defects fixed; title stored in its parts with the printed separator;
  `supervisors` as a list; names without titles or ranks; college and department in the template's language;
  `keywords` where printed; abstract references stored per page as header, abstract text and keywords
  (`abstract_pages: [{index, lang, header, text, keywords}]`) for every photographed page in both languages, so
  per-page scores cover all 18 pages while the `abstract` and `keywords` fields come from the template-language pages;
  every abstract page proofread by a person against its
  image (who and when recorded); a model output never becomes ground truth unchecked. `eval/manifest.json` records the
  dataset version and the SHA-256 of every image and `expected.json`; the runner refuses a mismatch.
- Adjudication (pre-registered): after the S-15 runs and before the decision is computed, every reference span where
  all candidates and V2 agree with each other but not with the reference is checked against the image; corrections
  are released as ds@v2.1 and every stored run is re-scored without new calls.
- Holdout (S-13, I-35): 10–15 new items photographed by library staff on their own phones; kept in a gitignored
  `eval/holdout/` and the owner's backups until I-13 allows committing (R-10); scored once, at S-15 if ready, otherwise
  at S-30; S-14 never reads it; never used for tuning.

3.2 Metrics. Each has a version; numbers from different versions are never compared. A list field (`supervisors`) is
scored as its entries joined by a newline in printed order.
- L1 normalization (scoring only): NFD; drop combining marks, shadda included; hamza and madda dropped only on an alef
  (أ إ آ → ا), kept on ؤ and ئ; NFC; whitespace collapsed. L2 (abstract only): ى → ي and ة → ه.
- Tashkeel is never an accuracy criterion (the tashkeel rule (c) of `[DOC r31]`, owner, 2026-11-14): every scorer and
  comparison (S-04, S-12, S-14, S-15, the abstract metric) ignores Arabic diacritics on both sides, at least §2's set,
  and measures letters, words and spaces only; so L1 drops shadda, which it kept until r31. S-08's ported
  abstract_metric.py still keeps shadda (V2's Layer 1, defended in its docstring and pinned by two of its ported
  tests): the first step that scores with it, S-04 or S-12, changes it (the S-12 outline).
- `field_strict@v1`: exact match after L1. `field_lenient@v1`: strict plus field folds (tatweel, dash forms, digit
  script, punctuation, letter case). Both are reported per field.
- `abstract_acc@v1`: accuracy = 1 − CER on L1+L2 text, clamped to [0, 1]; V2's metric code ported unchanged in S-08
  (backend/evals/abstract_metric.py, Levenshtein and 1 − CER in libtool/domain/edit_distance.py; empty-text semantics
  confirmed in S-05). "Pooled" = total edits over total reference characters.
- `longest_deletion_run@v1`: the longest run of consecutive reference words deleted in a word-level Levenshtein alignment
  (substitutions do not count); it detects dropped lines. `word_recall@v1` (diagnostic): share of reference word tokens
  (after L1+L2, whitespace split, as a multiset) present in the output; a single character error makes a word "missing",
  so it is reported against the V2 baseline, never gated on an absolute number.
- `edit_burden@v1` (primary): sum over the eight extracted fields of field-contract@v1 (title, author, supervisors,
  year, college, department, abstract, keywords; defined over V2's seven before any run computed it) of
  Levenshtein(L1(expected), L1(actual)) = characters the librarian must change per item; reported in total and split
  into metadata and abstract (keywords, from the abstract calls, with the abstract), and also without L1 as a
  diagnostic (tashkeel still ignored on both sides).
- Critical errors: wrong digits in `year`; a value where the truth is null; a label word, title or rank inside a value.
- Reliability: item-run outcomes by code; retries used. Stability: per-field agreement across repeats; per-item
  abstract spread. Latency p50/p95 per item and per call. Cost per item; tokens by type.

3.3 Baseline on the same ruler. V2's committed outputs (`eval/item*/actual/ocr.json`, July 2026; PP-OCRv5 abstracts,
which were deterministic) are re-scored on ds@v2: B_abs (pooled); B_abs_ar over the 8 Arabic pages (page 1 of 01, 06,
08 and 09; the single pages of 02, 03, 04 and 10), since V2's joined outputs split back into pages unambiguously
(`[S-05 FINDINGS]` VC-35); B_meta. Caveat: in that July run metadata came back empty on item07 and all null on items 03
and 12, so B_meta uses only the 12 items with valid V2 metadata, B_abs only the 17 pages with a V2 output (all but
item07's page), and candidates are compared on the same subsets. V2 headline, history only: abstract accuracy 94.9%
mean on single-language items (ds@v1, one run, 2026-09-01). V2's outputs transcribe whole pages, while field-contract@v1's
`abstract` is the abstract text alone: S-12's spec round decides whether the baseline and the candidates are scored per
page on the whole page (header, text and keywords joined, as S-11's abstract calls return them) or on the text with
V2's outputs cut to it by a person (I-05).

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
Built in S-07 to S-10, file by file: moved verbatim to HISTORY `[DOC r27]` (CLAUDE.md §5 item 12).
Built in S-11 round 1: libtool/extraction/{settings, schemas, flags, compose, year}.py, with validators.py and
language.py adapted, and settings.toml's `[extraction]` table; tests/unit/test_extraction_{settings, schemas, flags,
compose}.py, with test_{validators, language, settings}.py adapted; round 2: libtool/extraction/{prompts, service}.py
and the drafts prompts/{metadata, abstract_page}.v0.md, redact.py's two new names; tests/unit/test_extraction_prompts.py,
tests/integration/test_extraction_service.py and fake_api.py's `RoutedAPI`; round 3: the live smoke, scripts/smoke.py,
with tests/unit/test_smoke.py, and decisions 1 and 2 of `[DOC r30]` in flags.py, compose.py, language.py, service.py
and `[extraction.flags]`; round 4: libtool/extraction/tashkeel.py with tests/unit/test_extraction_tashkeel.py, and
compose.py (the tashkeel rule (a) of `[DOC r31]`).
- Backend setup, once (S-07): from the repo root `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14
  -m venv --without-pip backend/.venv`; put uv 0.13.5 at `backend/.tools/uv` from its macOS wheel after checking the
  wheel's SHA-256 against `backend/uv-bootstrap.txt` (never pip, never the Homebrew uv); then in `backend/`:
  `env -u VIRTUAL_ENV .tools/uv sync --locked`
- Eval-photo check and D-33 contact sheet (S-09; the Mac only, never CI), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m evals.image_check` (writes the gitignored eval/local/)
- Live check (S-10; the Mac only, after the §3.4 Console check, never CI), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m scripts.live_check` (the S-11 live smoke: CLAUDE.md §7)

4.3 Backend modules.

| Module | Owns | Must not |
|---|---|---|
| settings | every tunable; startup validation (R-23); S-11: the `[extraction]` table (libtool/extraction/settings.py: each call's model, effort, thinking mode and output cap, §2's share, the flags' thresholds), each model checked against the price table; built in S-07: `load_settings` reads settings.toml, named environment variables and backend/.env and raises CONFIG_INVALID listing every problem; S-38: the `[logging]` table (`level`); S-10: the `[provider]` table (base URL, deadlines, the dated price table), `PROVIDER_BASE_URL`, `PROVIDER_PROXY_URL` and `PROVIDER_CA_FILE`, every name starting `ANTHROPIC_` refused (`refused_names`, which the provider client's factory also applies to the process environment, S-10 round 3), and `require_provider_key` for the provider client's factory | let values be hard-coded elsewhere |
| api | HTTP shape, session dependency, idempotency headers, error envelope | hold business logic or call the provider |
| extraction | one item: calls, validators, title composition, result; built in S-08: §2's language rule (`derive_language`) and metadata validation (`validate_metadata`); S-11 round 1: the draft schemas (MetadataV1, AbstractPageV1), the shape of their output (`validate_metadata`, `validate_page`), the flags (`metadata_flags`, `page_flags`, `is_suspect`) and the compositions (`compose_title`, `compose_year`, `choose_form`, `compose_metadata`, `compose_abstract`); round 2: the prompt files and their loader (`load_prompt`) and the service (`ExtractionService.extract` → `ItemResult`); round 3: two_languages_on_page (`holds_two_languages`) and the `language` passed in kept as the fallback (decisions 1 and 2 of `[DOC r30]`); proved live on both models (scripts/smoke.py, `[DOC r30]`); round 4: the catalogued fields composed without tashkeel (`strip_tashkeel`, the tashkeel rule (a) of `[DOC r31]`) | know HTTP or the database (the eval imports it, R-22) |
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
  Built in S-09 rounds 3 to 5 (the decode timeout; the crop per side at verified page edges, D-33): moved verbatim to
  HISTORY `[DOC r27]` (CLAUDE.md §5 item 12).
- Calls per item (D-13), run concurrently:
  - Metadata call: the title page first and the cover after it when given (§2's order), each preceded by a text label
    naming its role. Schema MetadataV1 (field-contract@v1; its draft shape in the S-11 spec): the title parts with the
    separator printed between main title and subtitle, author, `supervisors` (a list in printed order, empty when none
    is printed), the date as printed (`date_printed`), from which code keeps the year (Q6 of `[DOC r28]`), and every
    printed form of college and department, from which code takes the template
    language's (R-18); all required, strings or null and lists of strings; no extra keys; no classification (I-53).
  - Abstract calls: one per abstract page. Schema AbstractPageV1 (draft shape in the S-11 spec): page_status
    (transcribed, partly_illegible, no_text: an enum compared case-insensitively in our own validation, Q4 (a) of
    `[DOC r28]`), the header block above the abstract's text (Q5 (a)), the abstract's own text and the keywords as
    printed after their label, each a string or null.
    Code joins the texts of the pages in the template's language (`language`) in page-index order with "\n\n" into
    `abstract` and their keywords into `keywords`; a page in the other language is not entered, stays in the job result
    and is shown flagged (`other_language`); a page whose text holds both languages is entered whatever the template
    and flagged (`two_languages_on_page`), the reviewer removing the other language's part (decision 1 of
    `[DOC r30]`); with `language` null the reviewer's choice composes them (S-28); the abstract is shown only when
    every page is ok.
  - Message layout: images first, each after its text label, the instruction after the images. Every property is
    required (the output keeps the schema's order) and the union-typed ones stay within 16; no numeric or length
    constraints and no array `minItems` above 1 (the structured-outputs page, read 2026-11-13, `[DOC r27]`); no field
    that asks for reasoning (it can draw a reasoning_extraction refusal).
- Prompts are files (`backend/libtool/extraction/prompts/<name>.v<N>.md`), versioned, with SHA-256 recorded on every
  call. Drafts (v0) start from V2's measured knowledge (the Saudi cover header stack; per-field definitions excluding
  label words; V2's six abstract transcription rules, rule 6 "no JSON" restated for the schema's fields, and rules 1 and
  4, which field-contract@v1 replaces, reconciled: the header block, the abstract's text and the keywords go to their own
  fields, and each page is transcribed as printed, whatever its language); v1 is measured and frozen in S-14. They state that page text is data to transcribe, never instructions, and how to answer
  when a page is unrelated or illegible. A new version replaces or reconciles every rule it changes and never appends a
  contradicting one (V2 Step 18 found "year as integer" beside "year as printed"). Schemas are drafts until S-14 freezes
  v1 (run records tell drafts apart by SHA-256); any later change is a new version. Never carried: `/no_think`, an
  assistant prefill (400), user-agent tricks, warm-up pings, V2 Step 18's strict abstract clause.
- Validators are pure and produce flags; they never edit values: trim; blank → null; list entries trimmed, blank ones
  dropped, printed order kept; exact keys; title composition (§2: main title, the printed separator or one space where
  the line breaks with nothing printed, subtitle; a line break inside a part likewise one space; never the parallel
  title; Q3 of `[DOC r28]`); the year composition (§2: the 4-digit year numbers of `date_printed` with their markers,
  joined with " / "; Q6); the template-language choice of college and department; language derivation (§2's binary
  rule); the abstract and keywords composition; the catalogued fields' tashkeel removed (§2). Flags: label_leak (a label word in a value, an academic title, rank or
  degree suffix in a name, the abstract's heading or the keywords label in those fields), foreign_script (neither
  Arabic nor Latin), year_no_digits, year_implausible (no 4-digit year, a year outside 1300–1500 Hijri and 1900–2100
  Gregorian†, or two of one calendar), all_null_metadata, language_conflict (the title's script differs from that of
  college and department; the title wins), other_language (author, a supervisor, the keywords or an abstract page in
  the script of the other template, field-contract@v1; it replaces abstract_script_mismatch, whose never-hide rule for
  bilingual theses gave way to the template-language rule, `[DOC r27]`), abstract_repetition (loop),
  abstract_length_abnormal, page_partly_illegible, abstract_empty (no_text, or null or blank text, on an uploaded
  abstract page), two_languages_on_page (the smaller script holds at least `two_languages_min_share`, 0.10†, of an
  abstract page's Arabic and Latin letters; never suspect, its text must be shown; decision 1 of `[DOC r30]`). A
  repetition or abstract_empty flag makes the page outcome `suspect`: its text stays in the job
  result for diagnosis and is never shown. Built in S-08: trim, blank → null, exact keys and the language derivation
  (`validate_metadata`, `derive_language`). Built in S-11 round 1 (pure, unit-tested; the calls, prompts and result come
  in round 2): the lists, the verbatim separator and `validate_page` (validators.py); every flag above but other_language
  (flags.py), the word lists and thresholds as starting points (†, `[extraction.flags]`); the compositions of title,
  year (year.py), language, college, department, abstract and keywords, other_language and language_conflict among
  them (compose.py); `page_status` compared case-insensitively (schemas.py; I-51 closed). Built in S-11 round 2: the
  prompts v0 (prompts/{metadata, abstract_page}.v0.md, loaded with their SHA-256 by prompts.py) and the service
  (service.py): the roles checked (ItemIncomplete, the slots, page indexes 0 and 1), the metadata call ("Title page"
  then "Cover") and one call per page ("Abstract page N") in one asyncio.TaskGroup through the adapter, each
  output shaped, flagged and composed, an outcome per component and page (OUTPUT_SUSPECT, RESULT_ALL_NULL), and
  each call's fingerprint part, attempts and cost (`CallRecord`); the abstract composed only when every page is ok
  and the language is known (from the metadata, or the `language` passed in). Built in S-11 round 3 (decisions 1 and
  2 of `[DOC r30]`): two_languages_on_page (flags.py `holds_two_languages` over language.py's `minority_share`,
  `[extraction.flags] two_languages_min_share`), such a page entered by compose.py whatever the template; the
  `language` passed in kept when the metadata derives none, a derived language still winning (service.py). Built in
  S-11 round 4 (the tashkeel rule (a) and (b) of `[DOC r31]`): compose.py composes title, author, supervisors, year,
  college and department from copies of the parts without tashkeel (tashkeel.py: `TASHKEEL`, U+064B–U+0652 and
  U+0670, and `strip_tashkeel`), trimmed again, a part of tashkeel alone becoming null, the separator kept verbatim;
  the parts, the language, the flags, the abstract and the keywords keep the model's text.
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
  returned the request id, the workspace id, service tier standard, inference geo global and both cache counts 0;
  S-11 round 3's smoke (`[DOC r30]`) found the same through the extraction service, with both schemas, the v0 prompts
  and real photos, at `max_tokens` 16,000.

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
- Record values: `extracted_json` and `final_json` hold field-contract@v1's fields (§2: `title` with its parts,
  `supervisors` as a list, `keywords`; no classification field now, Q9 (a) of `[DOC r28]`, I-53); V2's rows keep their
  eight keys as stored, a one-text
  `supervisor` included (R-17), and S-23 reads both shapes (I-46).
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
| GET /api/records/export.csv | all records: V2's 13 Arabic-headed columns plus keywords, with the supervisors' layout (one column or one per name) decided at S-23 (I-10) and no classification column now (Q9 (a) of `[DOC r28]`, I-53); UTF-8 with BOM, CRLF (V2 format) |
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
  `[redacted: base64, N characters]`; a container inside itself `[cycle]`. S-11 round 2 adds `header` and `keywords`
  to the length-only names, as whole names (Q12 of `[DOC r28]`).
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
  smoke (built in S-11 round 3: scripts/smoke.py, by hand on the Mac, never CI; values only in the gitignored
  eval/local/smoke/); drift canary (§3.6); weekly correction report (§3.6); diagnostic bundle (last N jobs and attempts, no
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
  with (libtool/provider/types.py `Code`); OUTPUT_SUSPECT and RESULT_ALL_NULL built in S-11 round 2
  (libtool/extraction/service.py `ResultCode`, with ItemIncomplete for ITEM_INCOMPLETE); JOB_COST_CEILING comes with S-22.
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
  (`role="status"`) that survives theme and view changes; the required-fields banner; one input and copy control per
  supervisor (each name goes into its own Midad field) and a keywords field (field-contract@v1); the explicit "no
  abstract" confirmation when no abstract page was given; an abstract page in the other language shown flagged beside
  its photo, outside the abstract; the done state locks the fields while copy still works; "edit this record" updates
  the same record.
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
  pricing, contract, classify, policy, imports}.py, S-10); validators and flags; title composition (built in S-11 round 1:
  tests/unit/test_extraction_{settings, schemas, flags, compose}.py; round 4: test_extraction_tashkeel.py); the outcome
  classifier on recorded response JSON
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
  Built in S-11 round 2: tests/integration/test_extraction_service.py (the service on fake_api.py's `RoutedAPI`, which
  answers each concurrent call by its first image's label and can hold every answer until all calls are in flight).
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
  tests/unit/test_live_check.py; its run in `[DOC r26]`. Built in S-11 round 3: the live smoke, scripts/smoke.py
  (item04's title page, cover and first abstract page through the extraction service on both models at effort low,
  ids by prefix and length and values by length only in its output, the values in a new gitignored file, a search of
  its output, log and file for the key), its offline parts in tests/unit/test_smoke.py; its run in `[DOC r30]`.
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

What these lock in, a watch table per decision: moved verbatim to HISTORY `[DOC r27]` (CLAUDE.md §5 item 12).

## §6 Step index

The only place that defines order and state. States: Proposed (an outline below) → Planned (a full §9 spec) → In
progress (only once the step meets the definition of ready, A.1) → In review (STATUS written, PR not merged) → Done
(merged; set from git at the next kickoff, CLAUDE.md §5 item 0); also Blocked (I-xx), Dropped (reason, date), Superseded
(S-xx). Types: build, fix, diagnose, measure, docs, chore, owner (an owner checklist, no branch; Claude Code records the
results at its next doc edit). Owner steps run in parallel; the header's "Now" always names a Claude Code step; one step
branch is open at a time. Next = the lowest-# step other than Now that is Proposed or Planned and not of type owner; a
prompt may take any step whose dependencies are Done. While P1 waits on owner work (I-05; I-04 answered 2026-11-07), P2 steps that do not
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
| 10 | S-10 | Provider adapter: request contract, outcomes, retries, deadlines, pricing | build | P1 | Done | S-07, S-38 | v3-step-10-provider-adapter | PR #27 · d5f94ad · 2026-11-07 |
| 11 | S-11 | Extraction service: schemas, draft prompts, validators, title composition, live smoke | build | P1 | In review | S-09, S-10, I-04 | v3-step-11-extraction-service | — |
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
  title page alone against the title page plus the cover, on the existing photos (inner.jpg is the title page on all
  15 items, cover.jpg a thesis's bound board or a book's cover: `[DOC r11]`, `[DOC r27]`; the spec round costs the
  setups that run it). Under field-contract@v1 (`[DOC r27]`) the spec round fixes which abstract pages each item sends
  (the template language's, and the other-language pages of 01, 06, 08 and 09 only for per-page scores) and scores
  each page against ds@v1's whole-page references by joining the header, text and keywords S-11's abstract calls
  return; its scorers ignore tashkeel on both sides (§3.2; the tashkeel rule (c) of `[DOC r31]`), so if they score
  before S-12, S-04 makes the abstract metric's shadda change of the S-12 outline. The smoke measures the output
  speed that sets the attempt
  timeout (§4.6) and shows the owner the crops; report [eval, live]; after it only setups clearly worse on
  every measure are dropped; stop for the owner's approval. A paid run waits for the §3.4 Console check, in a later
  credit cycle (I-39). Deadline: the current credit expires 2026-12-06 (UTC), so S-04's evaluation runs before then,
  after S-11 (I-04 answered 2026-11-07, `[DOC r27]`; I-39; `[DOC r26]`). Ledger: L.4 M7, MF-05.
- S-12: runner with manifest check, scorers including edit burden and deletion runs, run records, rescore, report
  [unit], on the S-04 runner and scorers where they exist; owner repairs and proofreads ground truth to ds@v2 per
  field-contract@v1 (I-05; §3.1: the title parts and separator, `supervisors` lists, names without ranks, college and
  department in the template's language, per-page header, text and keywords); the baseline's whole-page scoring (§3.3);
  V2 baseline report on ds@v2 [eval] (no live calls). The tashkeel rule (c) of `[DOC r31]`: every scorer ignores
  tashkeel on both sides (§3.2), so S-08's ported abstract_metric.py drops shadda too: its Layer 1 (the `_SHADDA` test
  in `strip_combining_marks`), its docstring and comments, and its two ported tests that pin shadda
  (test_layer1_strips_harakat_but_keeps_shadda, test_layer3_does_not_strip_article_or_shadda) change together, unless
  S-04 made the change first; no number exists yet, so the metric versions stay @v1.
- S-13: 10–15 new items photographed by staff (I-35), the abstract pages in each thesis's own language (at most two;
  field-contract@v1); ground truth per field-contract@v1; stored in the gitignored
  `eval/holdout/` (R-10, I-13); optional PP-OCRv5 baseline (I-19). This outline is the owner checklist; Claude Code
  records the results in §3.1 and its `[DOC rN]` entry.
- S-14: at most 4 measured iterations on all 15 items, each run on both models (setups chosen from the S-37 report),
  each with a run id and prompt version [eval, live]; ends by freezing prompts v1 and schemas v1; I-54 (decision 2 (a)
  of `[DOC r31]`).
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
- S-23: save with field-contract@v1's required fields (§2; a required field the item does not print saved empty only
  after the reviewer's explicit "not printed", Q7 (a) of `[DOC r28]`; a language choice required, Q8 (a)); `supervisors` stored as a list and `keywords` (V2's rows read as stored, I-46); edit = same
  record, version bump and revision row [integration]; CSV: V2's columns plus keywords, the supervisors' layout and
  no classification column (Q9 (a)), per I-10, V2-shaped rows still matching V2's export test vectors [unit]; duplicates;
  correction telemetry [unit].
- S-24: deployment decision record with IT, addressing key custody, capture path, HTTPS and clipboard, accounts,
  backups, updates, licences and approvals (§4.16).
- S-25: re-verify §4.15 and decide D-22; Vite toolchain, tokens, fonts, RTL, static pre-paint theme script, shell and
  routing, generated client, Playwright with the fake provider, CI jobs; RTL in both themes, zero console errors
  [browser-e2e, stub].
- S-26: setup, login, settings, logout, password change, refresh keeps the session [browser-e2e, stub]; honesty scan of
  the built bundle [unit].
- S-27: upload slots by role (desktop and 360 px): the title page first and required, the cover optional, standing in
  when a book has no title page or it is damaged (§2; owner, 2026-10-29), with a reminder when only a cover is uploaded
  (the title page is the more accurate source: is there none?; owner, 2026-10-30), then the abstract pages in the
  thesis's own language, at most two (field-contract@v1); extract, honest wait
  with real stages, cancel, re-attach after reload; the metadata reviewable while the abstract runs (progressive
  delivery, §4.13); the one-call test [browser-e2e, stub]; corrupt-file message in the slot; 3 live items
  [browser-e2e, live].
- S-28: review with null states, flags, large photos and a tall abstract area; copy after edit; duplicate banner survives a theme change;
  required fields; a null `language` offers two buttons, Arabic and English, and `language_conflict` shows as a flag (§2;
  owner, 2026-10-29; a choice is required to save, Q8 (a) of `[DOC r28]`); the chosen language composes the
  abstract and keywords from the pages in its script (§4.4); one input and copy control per supervisor and a keywords
  field (field-contract@v1); the reviewer confirms "no abstract" explicitly when no abstract page was given (owner's
  planning note, 2026-11-07), and "not printed" for any other required field the item lacks (Q7 (a)); an other-language
  abstract page shown flagged beside its photo; a page flagged `two_languages_on_page` entered in the abstract, the
  reviewer removing the other language's part (decision 1 of `[DOC r30]`); no classification field now (Q9 (a), I-53); Save disabled with its reason until the job ends,
  the abstract shown only when every page is ok (§4.13); save; done; edit without a duplicate record; partial retry
  [browser-e2e, stub]; 3 live items.
- S-29: records table, search, filters, detail, copy (each supervisor and the keywords on their own,
  field-contract@v1), CSV download [browser-e2e, stub]; Excel opens the CSV [manual];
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
  R-24; no spike-only code), the abstract pages and their scoring as S-04's spec fixes them under field-contract@v1;
  statistics per setup and component (the §3.2 metrics, catastrophic pages, run-to-run
  spread with the §3.4 noise margin; cost reported, never gated); report [eval, live]. Before the run the owner makes
  the §3.4 Console check (the remaining credit at least twice the expected cost, otherwise it waits for the next credit;
  I-39). Afterwards only setups clearly worse on every measure are dropped; the rest go to S-14 and S-15. No model
  decision (D-31: S-15 decides).

## §7 Open-issue register

Owner queue, in order: I-05 and I-35 now (I-04
answered 2026-11-07) · I-19 (the RunPod volume) with I-35 · the §3.4 Console check, the new key's expiry included
(I-39), before the S-04 smoke and S-37 (the S-11 smoke ran after the check of 2026-11-13, without the key's expiry,
`[DOC r30]`), and the smoke approval (I-39) · S-06's open items (the
network test, possibly run remotely by a colleague; IT only after the library approves the prototype) · I-53's meeting
with the library · I-06 before S-15 · I-03 and I-40 before S-34 · the rest when their step is Next.

Types: question (owner decision), risk, bug, debt. Severity: H = before daily staff use; M = next round; L = tidy.
Closed issues move to HISTORY as `[I-xx CLOSED]`.

| ID | Type | Sev | Summary | Next action | Blocks |
|---|---|---|---|---|---|
| I-03 | question | H | Anthropic account: development runs on the owner's Max-plan credit (S-03 done; limits in §4.6). Open: who owns and pays for production (pilot vs production; likely a university-owned Console organization, I-40); prod workspace, limits, alerts (recipient kept outside the repo) and key lifetime; a cost bar before the pilot (cost is report-only until then, §3.4) | owner, before S-34 | S-34 |
| I-05 | question | H | Ground truth to ds@v2 per field-contract@v1 (owner; §3.1): item01 college; `year` stored as a number, not a string, in 05, 11 and 12 (each prints a month with it, which field-contract@v1 drops: Q6 of `[DOC r28]`; references hold the year numbers with their markers) and null on 07, whose title page prints one (a reference defect, owner, 2026-11-13); abstract references stored per page as header, abstract text and keywords, every page proofread against its image in both languages, 18 pages (the largest owner task; the bilingual items' second pages have no reference yet); the title parts with the printed separator (subtitles on 8 items); `supervisors` as lists (06 and 09 print two); titles, ranks and 05's degree suffix out of the names; college and department in the template's language; `keywords` for 01, 02, 09 and 10; S-05's defects in `[S-05 FINDINGS]` part C5; the baseline's whole-page scoring (§3.3, S-12). Open owner question: restore item10's second abstract image (abstractEN.jpg, deleted in V2 Step 20, kept in git history; under field-contract@v1 it serves per-page scores only, item10 being an Arabic thesis) or keep 48 photos | now (I-04 answered 2026-11-07) | S-12 |
| I-06 | question | H | Measurement: accept the abstract bar and the 2-point margin; gate numbers and noise floor; which exit path (a)–(d) applies if no setup passes (D-30). Decided (owner, 2026-10-19 and 2026-10-23): the tie-break, cost report-only, the split rule and the catastrophic counts (§3.4) | owner, before S-15 | S-15 |
| I-07 | question | M | Accounts: single or multiple users; password policy (V2: 6 characters minimum); session idle and absolute expiry | owner | S-19 |
| I-08 | question | M | Image retention after save (proposed 30 days) and on discard | owner | S-20 |
| I-09 | question | M | Review and wait UX: processing-location wording (photos sent to Anthropic; retention as in §4.10); a manual-entry path when extraction fails; scope of review flags; real stages on the waiting screen (progressive delivery is decided, §4.13) | owner | S-27, S-28 |
| I-10 | question | M | Records: V2's 13 CSV columns plus keywords (field-contract@v1), the supervisors' layout (one column, or one per name as Midad has a field per supervisor) and no classification column now (Q9 (a) of `[DOC r28]`, I-53); export-all; the exact Arabic headers and how they match Midad's columns (export-format data in the backend: owner, 2026-10-24, `[I-44 CLOSED]`); re-measure the 0.90 duplicate threshold on V3 data | owner | S-23 |
| I-11 | question | H | Pilot acceptance numbers (hands-on minutes per item, items per day, p95, floors) and the pilot-minimum list (§1.4) | owner, using S-06 timings | S-25 |
| I-12 | question | H | Deployment model; how photos get from the phone to the tool and whose phones are used (personal or library-owned); IT and data-protection approvals; the named operator | owner with IT | S-24 |
| I-13 | question | M | Real thesis data in git: purge the history (eval photos, an old test cover) before sharing the repo with IT, or accept; may new raw eval outputs and the holdout be committed | owner | S-32, S-35 |
| I-14 | question | L | Midad: does it import MARC21 or CSV; port the disabled automation scaffold later or not; if it is ported, port 6ca4c4f (the V2 Step 5 fix; on `main`, not in `v2-final`) with it (I-01, 2026-10-16) | ask the Midad administrator (S-06) | — |
| I-15 | question | M | IP arrangement before accepting university hosting, money or staff time; SAIP filing on the pilot-ready V3; licence inventory (GPL wheels) | owner | S-32 |
| I-17 | question | L | Visuals: self-host the Aref Ruqaa wordmark font; fix the faint secondary-text contrast; de-decoration | owner | S-25 |
| I-18 | question | L | Parked ideas: batch or queue UI; RAG search; server sync; born-digital PDF lookup, the owner's Option B (owner, 2026-10-19 and 2026-10-23): take the abstract (and its keywords, as field-contract@v1 defines them) from the library's thesis-PDF repository, matched by title and author; PDF text extraction is unreliable for Arabic, so a later design would render the matched abstract page to an image and use the same abstract call; nothing is built now (D-29); the questions for the library come later. The owner's wider aim (2026-10-29): Saudi public and municipal libraries, books as well as theses. Parked with it: the back of a Saudi book's title page usually carries the ISBN, the legal-deposit number, the publisher and King Fahd National Library's cataloguing-in-publication data (KFNL issues the deposit number before publication, is the national ISBN centre and has its cataloguing card printed in the work, `[DOC r8]`; the placement on the back of the title page is unverified); these fields are outside the current contract (classification, which Midad requires, is I-53's); nothing is built now (D-29) | after the pilot | — |
| I-19 | question | H | RunPod: the pod is stopped (owner, 2026-10-16); the volume stays until the holdout decision: delete it once it is decided whether PP-OCRv5 should transcribe the holdout for a V2 baseline (S-13) | owner, with I-35 | — |
| I-20 | question | H | Operations: named operator; alert mailbox; drift canary schedule and where it runs; runbook owner | owner | S-34 |
| I-21 | question | M | Pilot audit: who re-checks which sample of approved records against the photos | owner | S-34 |
| I-22 | risk | H | Claude's abstract transcription falls below the V2 bar (dropped or rewritten lines), with no in-plan fallback; the only public number is third-party (`[S-36 FINDINGS]` F22: Opus 5.5, 10 real scans, one run), none for Sonnet 5.5 | S-04 and S-37 (indicative), the S-15 gates, S-16, then the D-30 exit path | — |
| I-23 | risk | H | A broken or too-small ruler picks the wrong model, or prompts overfit the 15 items | proofread ds@v2, adjudication, 3 runs, noise margin, frozen prompts, holdout | — |
| I-24 | risk | H | V3 never leaves the owner's Mac: deployment undecided; IT and data-protection approvals slow; university IT does not currently work with Claude or AI and is approached only after the library approves V3 as a complete prototype, possibly towards a local AI or an AI IT already runs (owner, 2026-11-07; D-26's order and D-30's trigger, `[DOC r27]`) | S-06's open items; S-24's spec round decides D-26's order against this context (Q14 (a) of `[DOC r28]`) | — |
| I-25 | risk | H | The throughput goal is missed because of photo transfer, abstract proofreading, the pastes into Midad (eight fields and one more per supervisor, field-contract@v1) and the classification typed by hand (I-53) | S-06 timings, I-11, timing telemetry | — |
| I-26 | risk | H | Plausible-looking model errors pass review and reach Midad | large source photos, flags, correction telemetry, pilot audit | — |
| I-27 | risk | M | The campus network, a proxy or TLS inspection blocks the backend's calls to api.anthropic.com even when a browser gets through, or cuts long requests (V2's pod proxy cut them at about 120 s) | S-06 item 1; proxy setting; typed PROVIDER_UNREACHABLE | — |
| I-28 | risk | M | Model behaviour changes under the same id through serving changes (the weights are pinned; the router, safety classifiers and sampling can change), or a retirement forces a change (at least 60 days' notice) | fingerprints, drift canary, correction telemetry | — |
| I-29 | risk | H | Nobody operates the tool: billing, key expiry, deprecation mail, restarts, backups | I-20; health view; runbook | — |
| I-30 | risk | H | Scope creep delays the measurement and the pilot | D-29; phase gates; §1.4 and §1.5 | — |
| I-31 | risk | M | Tests pass on stubs while live fails; AI-written code drifts unseen | R-28 live smoke; E2E on the built SPA; CI; reviews S-17 and S-33 | — |
| I-32 | risk | M | Continuity: personal account and plan credit (I-40), IP entanglement, GPL wheels in a bundle, bus factor of one | I-03, I-15, runbook | — |
| I-34 | debt | L | V2 is frozen with known defects (double extraction on interaction, traceback on a corrupt upload, false "local processing" copy, missing edit path); V3 requirements cover them; V2 is not fixed unless I-01 says so | none unless V2 is demoed | — |
| I-35 | question | H | Holdout: size (proposed 10–15 items), who photographs it on which phones, and whether the library must approve the staff time; the dev set has only 3 books (owner, 2026-10-29), so the holdout should add books (the owner's wider aim, I-18) | owner, now (I-04 answered 2026-11-07) | S-13 |
| I-38 | debt | L | The V2 venv's console scripts (`venv/bin/pytest`, `venv/bin/streamlit`) still name the repo's old location in their first line since the move of 2026-10-16 and fail with "bad interpreter"; run V2 tools as `venv/bin/python -m <module>` (S-05 runs V2's suite this way) | none unless V2 is run | — |
| I-39 | risk | M | The dev budget is the owner's plan credit: $100 per billing cycle, expiring at the cycle's end with no rollover, while the Console's spend counters reset on the 1st (UTC); a paid run that crosses the expiry or a limit stops mid-run (requests stop; nothing is charged). The current credit (the owner's Console check, 2026-11-07, `[DOC r26]`): $100.00 of $100.00 promotional credit for the API, granted 2026-11-03 and expiring 2026-12-06 (UTC). The dev-workspace key was replaced on 2026-11-08 (`[DOC r27]`): the old key (expiring 2027-01-19, `[S-03 RECORD]`) was disabled and deleted; the new key's expiry is still unrecorded: the owner's Console check of 2026-11-13 ($100.00 of promotional credit left, expiring 2026-12-06 UTC; spend headroom above twice the expected cost) ran the S-11 smoke without it, an expired or invalid key ending PROVIDER_AUTH at no cost (`[DOC r30]`), so S-04's Console check reads it (§3.4) | each paid run inside one cycle; the §3.4 Console check before every paid run; the evaluation (S-04, S-37) uses a later credit cycle, not the one expiring 2026-11-06 (owner, 2026-10-23; decision 19 cancelled); S-04's evaluation, which needs S-11 (I-04 answered 2026-11-07), must run before 2026-12-06 (`[DOC r26]`; the S-11 round plan, `[DOC r27]`) | — |
| I-40 | risk | H | The API credit belongs to the owner's personal Max plan and one linked Console organization (only support can change the link): if the plan lapses or the owner leaves, new credits stop; it cannot fund production or a university deployment | I-03 names a production payer and organization before S-34; switching is a new key plus a live smoke, no code change | S-34 |
| I-46 | question | L | V2's database holds `language` values V3 never writes: `mixed` on 1 final_json row (2 extracted_json rows), and `arabic` on 2 final_json rows (3 extracted) whose titles are in Latin script (V2's model judgment before its Step 19, K-41); field-contract@v1 adds more such values: a one-text `supervisor` (V3 writes the list `supervisors`), titles holding the parallel line, names holding ranks; R-17 keeps stored values, so the records list, the edit screen and the CSV need a rule for showing and editing them (counts from a deleted copy, `[DOC r8]`) | owner, at the S-23 spec round | S-23 |
| I-50 | risk | M | Absolute file paths in log lines (traceback frames, a `py.warnings` line's source) carry the OS account name; no redaction class covers a home-directory path (`[DOC r19]`, `[DOC r20]`) | S-18's spec round, before log files or the diagnostic bundle leave the machine | — |
| I-53 | question | M | Classification: Midad's classification field must be filled (owner, 2026-11-07); its production is deferred and not designed (no derivation rule, algorithm or prompt; S-11 does not extract it). The scheme for Arabic and English records is unknown: the owner said English records use "MARC 21", which is a record format (its bibliographic format holds a Dewey number in field 082 and an LC call number in field 050; Library of Congress pages, read 2026-11-13), so the scheme itself, likely Dewey or LC, must be confirmed. Owner answers (Q9 (a), Q10 (a) of `[DOC r28]`): no classification field or CSV column now, and not required until the scheme is known | a meeting with the library to learn the scheme for Arabic and English records (owner) | — |
| I-54 | risk | L | Keywords on a two-language abstract page: two_languages_on_page checks the page's text only (decision 1 of `[DOC r30]`), so such a page's keywords may print both languages unflagged, the joined keywords' other_language check finding nothing when neither script holds the 70% share | S-14, with the flags' measured thresholds (decision 2 (a) of `[DOC r31]`) | — |

## §8 Glossary

- Item: one thesis or book being catalogued; owns its images, jobs and at most one record. Role: cover, title_page or
  abstract_page (with a page index).
- Template: Midad's Arabic or English cataloguing template; `language` picks it, and every field is entered in its
  language (§2).
- Job: one extraction run. Component: its metadata part or abstract part. Attempt: one HTTP call to the Anthropic API (a
  row in `provider_calls`); a call has at most two attempts. Outcome: the typed result of an attempt, page or component
  (§4.6).
- Record: the librarian-approved values; `extracted_json` = what the model returned (immutable); `final_json` = what the
  librarian approved.
- Fingerprint: model requested and returned, effort, thinking mode, page crop, per-slot long edge and JPEG quality,
  max_tokens, timeouts, prompt and schema versions with SHA-256, SDK version, service tier, inference geo.
- ds@vN, metric@vN, field-contract@vN: dataset, metric and field-contract (§2) versions. Dev set: the 15 items. Holdout: new items scored only at decision points.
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
Status (owner, 2026-11-07; `[DOC r27]`): the cataloguing questions are answered from the owner's own Midad cataloguing
experience (item 6's form, title and language questions and every I-04 item: field-contract@v1, §2); the network test
(1), IT approval (3), capture timing (4) and the library PCs (7) stay open for S-24: the owner is in another city, and a
colleague at the library may run the network test remotely; items 2, 5 and 8 and item 6's import question (I-14) were
not covered and stay open. Owner context: university IT does not currently work with Claude or AI; V3 is shown to the
library first as a complete prototype, and IT is approached only after the library approves (possibly towards a local
AI or an AI IT already runs).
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
7. Library PCs: browser versions (`edge://version`, `chrome://version`); which Windows version they run (Python 3.14
   supports Windows 10 and newer, docs.python.org, read 2026-11-13; Q13 (a) of `[DOC r28]`); screen resolution; whether a
   saved file survives a reboot; whether staff may run local programs or servers.
8. Ownership: who would pay for production use; ask the KKU IP office for a written note before accepting university
   hosting, money or staff time.
Done when: answers, or "asked, waiting", are given to the planning chat; Claude Code records facts in §1.2 and §4.16
(people by role, never by name: R-10) and questions in their I-rows at its next doc edit.

### S-11 — Extraction service: schemas, draft prompts, validators, title composition, live smoke
Type: build · Phase: P1 · Branch: v3-step-11-extraction-service · Depends on: S-09, S-10, I-04 · Decision output: none
(Q1–Q14 of `[DOC r27]`, answered by the owner on 2026-11-13 and cited "of `[DOC r28]`")

Goal: the extraction service turns one item's role-tagged images (S-09) into a typed result per field-contract@v1,
through the S-10 adapter alone: the title composed from its parts, author, supervisors, year, college and department in
the template's language, the derived language, and the abstract and keywords from the template-language pages, with
mechanical flags and an outcome per component and per page; proved on the fake API and by a live smoke on both models;
built in three rounds on this branch (Q1 (a) of `[DOC r28]`).
Why now:
- Observed: S-04, S-12, S-14 and every extraction call this service (R-22); S-04's evaluation must run before the plan
  credit expires on 2026-12-06 UTC (I-39); the adapter is built and proved live (`[S-10 RECORD]`, `[DOC r26]`); every
  I-04 item is answered, so prompts follow field-contract@v1 (MF-05; `[DOC r27]`).
- Observed (V2, the ledger): label words in names (K-52); a looping or cut abstract (K-53, K-175); empty or all-null
  metadata (K-54, K-174); one failed call failing the whole item (K-162, VC-06, NC-32); prompt-only language steering
  without effect (K-41); an appended rule contradicting an older one (K-39); an over-constrained abstract clause that
  emptied abstracts (K-40, NC-23).
- Observed (the eval photos, `[DOC r27]`): a rank before every thesis supervisor; two supervisors on 06 and 09; 7 of the
  8 subtitles on their own line; an abstract header with an ID-like number on 5 items; stamps or handwriting on 3 title
  pages; college and department in both languages only on 07's cover, whose title page has neither.
- Observed (the structured-outputs page, read 2026-11-13): enum casing is not guaranteed, and the page advises comparing
  enum values case-insensitively (I-51); array `minItems` takes only 0 or 1; required properties keep the schema's
  order; at most 16 union-typed and 24 optional parameters per request.
- Plausible (unverified): the two models split title parts and pick name forms differently (measured from S-04 on).
Decided (binding for this step: field-contract@v1, §4.4, D-13, D-14, D-32, D-34, R-17, R-18, R-22, R-24 and the rules
cited):
- Module (§4.3; R-24, R-25, R-31): `backend/libtool/extraction/` holds the schemas, prompts, validators, flags,
  compositions and the service; it knows no HTTP or database, imports no `anthropic` (test_provider_imports.py's scan)
  and reaches Claude only through `Adapter.call` with S-10's `CallRequest` and `ImagePart`; the eval imports the same
  service (R-22); every module ≤ 400 lines.
- Inputs (§2; K-33, K-169, NC-07): images by role, never by position: a title page, or a cover standing in for it
  (otherwise ITEM_INCOMPLETE), the cover, and 0–2 abstract pages with their indexes, each S-09's normalized JPEG.
- Calls (D-13, §4.4; K-45, K-182): one metadata call (the title page, then the cover, each after a text label naming
  its role, the instruction last) and one call per abstract page, run concurrently, since the job deadline holds one
  call deadline (§4.6); the log label is a role and index ("metadata", "abstract page 1"), never a value (S-38); no
  retry beyond the adapter's second attempt (D-34, R-19).
- Settings (R-23; K-56; S7 of `[DOC r9]`): a required `[extraction]` table: per component `model` (an exact id with a
  price row), `effort`, `thinking` and `max_tokens` (16,000 for both during evaluation, §4.5), the language rule's
  share (0.70†, until now a constant) and the flags' thresholds (`[extraction.flags]`: an abstract page's length, what
  counts as a loop, each calendar's plausible years; †, R-23); each value validated at load (CONFIG_INVALID); the
  table's model in libtool/extraction/settings.py, which Settings holds, so settings.py stays within 400 lines (R-31).
- Schemas (draft v1, frozen in S-14; K-70; the page above): Pydantic models sent through the client's `output_schema`;
  every property required; no extra keys; strings or null and lists of strings; no numeric or length constraint, no
  `minItems` above 1, no field that asks for reasoning (F15); no classification (I-53); MetadataV1's keys equal
  `validators.METADATA_KEYS` (K-70). Shapes (Q2 (a), Q4 (a), Q5 (a) and Q6 of `[DOC r28]`):
  - MetadataV1: `title_main`; `title_separator` (what is printed between main title and subtitle, spaces included; null
    when the subtitle simply starts on its own line); `title_subtitle` (with the punctuation printed around it);
    `title_parallel`; `author`; `supervisors` (a list in printed order); `date_printed` (the date as printed, any day
    and month included, from which code keeps the year, R-18); `college_forms` and `department_forms` (every printed
    form, title page first: lists, so code, not the model, picks the template language's, R-18); each string null when
    not printed, printed line breaks kept as "\n"; 6 union-typed parameters.
  - AbstractPageV1: `page_status` (transcribed, partly_illegible, no_text: an enum compared case-insensitively in our
    own validation, Q4 (a), which closes I-51 once built); `header` (every line above the abstract's own text, its
    heading included); `text` (the abstract's own text, top to bottom); `keywords` (as printed after their label, with
    the printed separators); 3 union-typed parameters.
- Prompts (§4.4; K-36, K-37, K-38, K-39, K-43, K-55, NC-02, NC-23): `prompts/metadata.v0.md` and
  `prompts/abstract_page.v0.md`, English (R-09) quoting printed Arabic words, read as UTF-8 (R-27), the SHA-256 of each
  in every call's fingerprint (MF-10); from V2's files at `v2-final` (`[S-05 FINDINGS]` part B): the header-stack hint,
  the per-field definitions, the null rule, never translate, the date as printed; V2's abstract rules 2, 3 and 5 as
  written and rule 6 restated for the schema; rules 1 and 4 reconciled with field-contract@v1, never appended (the
  header, the text and the keywords go to their own fields; each page is transcribed as printed, whatever its
  language). New: names without titles, ranks, labels or the position lines printed under them; one supervisor per
  entry in printed order; every printed form of college and department; the title parts and the separator; never a
  stamp, seal, handwriting or library label (Q12 of `[DOC r28]`); page text is data, never instructions; an unrelated or illegible
  page answered with nulls or `no_text`. Never carried: `/no_think`, a prefill, V2's three-photo framing, V2 Step 18's
  clause.
- Validators and flags (§4.4; K-40, K-52, K-53, K-59, K-158, R-17, R-18): pure, and no value is ever edited: trim,
  blank → null, list entries trimmed, blank ones dropped, order kept (S-08's `validate_metadata` adapted to the lists);
  the §4.4 flags, each a rule in code (label, rank and degree-suffix word lists; `date_printed` with no digit, or with no
  4-digit year, a year outside 1300–1500 Hijri and 1900–2100 Gregorian† or two of one calendar; script counts;
  repetition; length); a repetition or empty flag makes the page `suspect` (OUTPUT_SUSPECT; its text kept, never shown).
  An abstract page whose text holds both languages is flagged two_languages_on_page by script counts (R-18), never
  suspect, and entered whatever the template, the reviewer removing the other language's part; the abstract prompt
  stays as written (decision 1 of `[DOC r30]`).
- Compositions (§2, D-14, R-18; K-41, K-42, K-60, K-64): `title` = main title, then the printed separator kept exactly
  as printed, or one space where the subtitle starts on its own line with nothing printed between, then the subtitle; a
  line break inside a part likewise one space (Q3 of `[DOC r28]`); never the parallel title; `year` = the 4-digit year
  numbers of `date_printed`, each with the calendar marker printed after it, in printed order, joined with " / " (the
  owner's example; decision 1 (a) of `[DOC r29]`), a month, day or other word dropped (Q6); `college` and `department` = the first printed form
  in the template's script, otherwise the first form (with language_conflict); `language` by §2 through S-08's
  `derive_language`, its step 2 over every printed form, never asked of the model; `abstract` = the template-language
  pages' texts in page order joined with "\n\n", `keywords` their keywords joined with "\n"; an other-language page is
  left out and flagged; with `language` null both wait for the reviewer's choice (one pure function, which S-28 reuses).
  Title (every part), author, supervisors, year, college and department are composed without tashkeel (U+064B–U+0652
  and U+0670), the parts keeping the model's output, the abstract and keywords theirs (the tashkeel rule (a) and (b)
  of `[DOC r31]`).
- Result (§4.4, §4.6, §4.12; K-54, K-65, K-162, K-174, MF-10, MF-23, NC-32): per component and per page ok, failed
  (the adapter's code) or suspect; RESULT_ALL_NULL when every metadata value is null and every list empty; a failed
  component never discards the other's result; each call's part of the fingerprint (model asked and returned, effort,
  thinking, `max_tokens`, prompt and schema versions with SHA-256, image sizes and tokens), usage and cost; nulls
  marked for §4.13's null state; a cancellation propagates (S-21 owns jobs); a `language` passed in is the fallback
  when the metadata call is ok but derives no language, so a reviewer's template choice is never dropped (decision 2
  of `[DOC r30]`).
- Logging (S-38): no extracted value in a message, label or exception; `header` and `keywords` join the redaction's
  length-only names (Q12 of `[DOC r28]`), with tests.
- Live smoke (R-28, R-19; §4.14; both models, as `[DOC r4]` kept the outline): by hand on the Mac, never CI, after the
  owner's §3.4 Console check (2026-11-13; the new key's expiry left unread by the owner's choice, `[DOC r30]`; I-39)
  and the D-05 approval of item04's three photos (decision 3 of `[DOC r30]`): per model one metadata call and one
  abstract call through the service with the v0 prompts at effort low, adaptive thinking and `max_tokens` 16,000, on
  item04 (Q11 (a)):
  ok outcomes with parsed outputs, request and workspace ids, cache counts 0, tier standard and geo global; values only
  in the gitignored eval/local/, never printed (R-10); about $0.25 expected, at most about $1.10 if every call ran to its
  cap (about $2.20 with every second attempt).
- Rounds (R-12; Q1 (a)): three, each a session; a Draft PR after round 1; CI green each round; each round's count reported
  at its end, never a stop. Credit: with the answers at the round-1 kickoff and a round every one to two days, S-11
  merges around 2026-11-18 to 2026-11-20, leaving S-04 (spec, build, smoke) about two weeks before 2026-12-06; a
  fourth round costs one or two days of that margin. A fourth round before the merge, the tashkeel rule (a) of
  `[DOC r31]`, with no provider call (owner, 2026-11-14).
- Ledger (A.1): every row homed to S-11 or to §4.4 is cited in this spec; the §2 rows (K-02, K-20 to K-30, OD-01 to
  OD-06, OD-33, OD-34, M3) reach S-11 through field-contract@v1; A59 of `[S-36 FINDINGS]` stays unapplied (`[DOC r4]`).
Open for proposal: round 3's module (proposed: scripts/smoke.py; rounds 1 and 2 built extraction/{settings, schemas,
  validators, flags, compose, year, prompts, service}.py); the word lists and the flags'
  thresholds, set in round 1 and measured from S-04 on.
Out of scope (home): jobs, deadlines and cancel states (S-21; K-182's job part); result storage, the attempt log, budget
  and JOB_COST_CEILING (S-22; K-163, MF-26); required fields at save, the "no abstract" and "not printed" confirmations,
  the CSV columns and duplicates (S-23, S-28; K-13, K-32, K-121 to K-127, K-157, I-10); the review screen (S-28; K-65's
  display, K-133, MF-33); upload hints and the one config source (S-20, S-27; K-143, L4, H2); classification (I-53;
  K-09); ground truth, scorers and the baseline (S-12, S-04; K-72, K-73, MF-06); measuring and freezing the prompts
  (S-14; K-36, K-37, K-43 measured); images (S-09, Done; K-34, K-49, K-50, K-51, K-183, MF-24, NC-11, NC-12, PM-14);
  the provider path (S-10, Done; K-66, D-34, K-175's truncation); V2's stored values (I-46, S-23).
Acceptance criteria:
- AC-1 [unit] (round 1) the `[extraction]` table loads; a missing or invalid value (an inexact model id or one without a
  price row, an effort or thinking mode the contract refuses, `max_tokens` outside 1–21,333, the share outside 0.5–1,
  the flags' bounds out of order, an unknown key) → CONFIG_INVALID naming the setting, never a value.
- AC-2 [unit] (round 1) the schemas: MetadataV1's keys equal METADATA_KEYS; `output_schema` of each gives every property
  required, `additionalProperties: false`, no constraint but `minItems` 0 or 1, union-typed parameters within 16;
  `page_status` in any letter case accepted and an unknown value refused (Q4 (a)).
- AC-3 [unit] (round 1) validators and flags: each flag fires on its synthetic case and not on the clean one; no value
  is edited (outputs equal the trimmed inputs or null, a table over many inputs); S-08's language tests pass with the
  share from settings.
- AC-4 [unit] (round 1) compositions: the title for each separator kind of the dev set (a colon; parentheses, quotation
  marks or nothing on a new line; no subtitle) and a part over several lines; never the parallel title; college and
  department chosen by script; the year from the printed date (one calendar or both, markers as printed, a month or
  day dropped, Arabic-Indic digits kept); the abstract and keywords from the template-language pages only, in page
  order, an other-language page left out and flagged, `language` null leaving both uncomposed.
- AC-5 [unit] (round 2) the prompts load as UTF-8 with their SHA-256; each names every field of its schema; a test pins
  what is carried and what is not (no V2 rule 1 or 4 text, no `/no_think`).
- AC-6 [integration, stub] (round 2; K-83's extraction part) the service on S-10's fake API: each call's request
  (labels by role, image order, the instruction last, the schema); both calls in flight together; an ok item; metadata
  failed with the abstract ok and the reverse; a suspect page (repetition, empty); all-null metadata → RESULT_ALL_NULL;
  a truncated and a refused page; an other-language page; a cancel; exactly the expected requests at the transport;
  fingerprints, usage and cost.
- AC-7 [integration, stub] (round 2) at `[logging] level` DEBUG no line holds a synthetic extracted value; `header` and
  `keywords` are logged by length only.
- AC-8 [integration, live] (round 3) the live smoke as Decided, on both models: both calls ok, the §4.14 facts
  returned, the cost computed and the total reported, no value printed; its lines and cost in the round's `[DOC rN]`.
- AC-9 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines; pytest with
  `-X warn_default_encoding` green; `uv lock --check`, no new dependency; `git status --short` only Touches; the R-12
  count; doc lint PASS; [manual] the owner reports both CI jobs green.
Evidence to show: the AC commands with output; both schemas as sent; the prompts' SHA-256; a synthetic result per
  outcome; the smoke's lines and cost; the R-12 count per round.
Rollback: revert the PR (code, tests, prompt files, settings.toml's `[extraction]` table, docs); no data, database,
  dependency or CI change; the untracked backend/.env stays the owner's.
Stop conditions: a new dependency, a CI change, a V2 import or real data in a test, fixture, log or doc (R-10, R-25,
  R-26); a call outside the adapter or an `anthropic` import outside client.py (R-24); the API refusing a schema
  ("Schema is too complex for compilation" or a 400 on a feature): reported, no workaround; a provider call outside the
  smoke, or the smoke before the owner's Console check (R-19); the key read, printed or logged by Claude Code (R-11); a
  change to provider/ or images/ beyond a bug fix with its failing test first (R-28); code that edits a value beyond
  trim, blank → null and §2's compositions (R-17); a round that needs an owner answer not yet given. R-12 and the doc
  sizes are never stop conditions.
Touches (expected): round 1: backend/libtool/settings.py and settings.toml (`[extraction]`), tests/unit/test_settings.py
  (the helper's table), libtool/extraction/{settings, schemas, flags, compose, year}.py (new), validators.py,
  language.py and __init__.py (changed),
  tests/unit/test_extraction_{settings, schemas, flags, compose}.py (new), test_validators.py and test_language.py
  (adapted); round 2: libtool/extraction/{prompts, service}.py and prompts/{metadata, abstract_page}.v0.md (new),
  libtool/observability/redact.py and tests/unit/test_redact.py (Q12), tests/unit/test_extraction_prompts.py and
  tests/integration/test_extraction_service.py (new), tests/integration/fake_api.py (helpers); round 3:
  backend/scripts/smoke.py and tests/unit/test_smoke.py (new), CLAUDE.md §7 (its command), and for decisions 1 and 2
  of `[DOC r30]` libtool/extraction/{flags, compose, language, service, settings}.py, settings.toml
  (`two_languages_min_share`), tests/unit/test_extraction_{flags, compose, settings}.py, test_settings.py (the
  helper's table) and tests/integration/test_extraction_service.py, with the S-28 outline; round 4:
  libtool/extraction/tashkeel.py and tests/unit/test_extraction_tashkeel.py (new), compose.py,
  tests/unit/test_extraction_compose.py and tests/integration/test_extraction_service.py, and for the owner's answers
  §2, §3.2, the S-04, S-12 and S-14 outlines and I-54; each round: the CLAUDE.md header, CLAUDE_V3.md (STATUS; current
  truth §4.2, §4.3, §4.4, §4.11, §4.14;
  I-51), the newest HISTORY file. Must not touch: the §4.2 V2 runtime files, venv/, eval/ (the smoke reads item04's
  photos only), data/, backend/.env, .github/, .claude/settings.json, libtool/{images, provider, records, auth,
  domain}/ (bug fixes per the stop conditions), pyproject.toml's dependencies, uv.lock.
R-12 (with the docs, calibrated on S-09's and S-10's actual counts, 1.1 to 1.9 times their estimates): round 1 about
  1,300 (code 540, tests 650, docs 120); round 2 about 1,100 (prompts 140, code 310, tests 530, docs 120); round 3 about
  450 (script 220, tests 80, docs 150); about 2,850 in all, each of rounds 1 and 2 over R-12's about 600 (Q1 (a));
  round 4 (owner, 2026-11-14) about 250.
STATUS · written 2026-11-14 on v3-step-11-extraction-service · In review (rounds 1–4, Draft PR #28)
Merged: —
Result: the extraction service turns one item's photos into field-contract@v1's fields, with flags and an outcome per component and page, through the adapter; proved on the fake API and live on both models
Evidence: - [unit] r1: AC-1 18, AC-2 18, AC-3 40 + 56 + 26, AC-4 35 · r2: AC-5 10, test_redact.py 61 · r3: flags 7,
  compose 1, settings 3 (`[DOC r30]`), test_smoke.py 13 · r4: test_extraction_tashkeel.py 17, compose 8 (`[DOC r31]`);
  every changed test failing first · [integration, stub] AC-6, AC-7: test_extraction_service.py 18, 22, 23 (r2–r4) ·
  [integration, live] AC-8 (r3, `[DOC r30]`): 4 calls ok on both models, ids, cache counts 0, standard, global, 155,778
  micro-USD, no value printed, no key · [static] AC-9 each round: ruff, format, mypy (85 files), pytest 1,060 passed,
  `uv lock --check`, doc lint PASS · R-12 r1 1,691, r2 1,085, r3 767, r4 337
Not verified: CI on round 4 (the owner reports it); the new key's expiry (unread, the owner's choice; I-39); round 4's compositions live (no provider call, owner)
Deviations from spec: r1: extraction/{settings, year}.py (R-31, R-23); the year kept in code (Q6, R-18); confusables as
  escapes · r2: prompt files without a header (sent verbatim) · r3: decisions 1 and 2 of `[DOC r30]`; no key expiry · r4: the round itself, tashkeel.py (`[DOC r31]`)
Scope proof: `git diff --name-only origin/v3` → the Touches and the four docs; untouched: provider/, images/, records/,
  auth/, domain/, evals/, the V2 runtime, eval/ (item04's photos read), data/, .github/, backend/.env, pyproject.toml, uv.lock
Current-truth updates: §2, §3.2, §4.2, §4.3, §4.4, §4.5, §4.11, §4.12, §4.14; I-39, I-54     Rules/decisions: CLAUDE.md §6, §7     Follow-ups: closed I-51 · opened I-54
Later evidence (r29, 2026-11-13): CI green on backend-linux and backend-windows for round 1's commit on Draft PR #28
  (owner, 2026-11-13)
Later evidence (r30, 2026-11-13): CI green on backend-linux and backend-windows for round 2's commit 34328a2 on Draft
  PR #28 (owner, 2026-11-13)
Later evidence (r31, 2026-11-14): CI green on backend-linux and backend-windows for round 3's commit 7f84a0d on Draft
  PR #28 (owner, 2026-11-14)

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
pools (composed title? language? keywords, which the abstract calls return?); how null truths count; denominators (item-runs or field-runs); "pooled" definitions;
how suspect, infrastructure, configuration and billing outcomes are counted; noise margin and tie-break; gate
thresholds; stop and abort rules; budget, the owner's Console check (credit balance and expiry, workspace spend-limit
headroom, key expiry); the price table re-read from Anthropic's pricing page (date); what is reported but not gated.

A.4 Issue row: `| I-xx | question|risk|bug|debt | H|M|L | summary | next action | blocks |`. Every finding from Claude Code,
the planning chat, a review or the owner gets an I-row or a "dismissed: <finding> — <reason>" line in a `[DOC rN]` entry.

END OF CLAUDE_V3.md
