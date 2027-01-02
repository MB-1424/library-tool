# CLAUDE_V3.md — Library Tool V3 · Plan of record

Doc set revision: r89 · 2027-01-02 · Now: S-22 (In progress) · Next: S-23
Rules: CLAUDE.md (auto-loaded) · Current truth: CLAUDE_V3_BUILT.md · Full records: CLAUDE_V3_HISTORY.md, then CLAUDE_V3_HISTORY_2026Q4.md and CLAUDE_V3_HISTORY_2027Q1.md · Frozen: CLAUDE_V2.md, CLAUDE_V1.md

## §0 How to use this file

- Read order at every step kickoff: this whole file, in pages (Read with offset and limit) until the line
  "END OF CLAUDE_V3.md", then CLAUDE_V3_BUILT.md until "END OF CLAUDE_V3_BUILT.md" (D-35); then the current step in §9
  and every ID it cites. Quote the header lines and confirm both END lines in your report. Before challenging a
  decision, read its HISTORY record and name the trigger that fired (R-08).
- What binds: R-02. §3 and §4 describe the targets; a step that builds, measures or proves a part moves its text, as
  current truth, into CLAUDE_V3_BUILT.md under the same number and leaves a "Built:" line here (CLAUDE.md §5 item 10;
  D-35). Values marked † are starting points to be re-measured.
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
- Canonical prompt (V2 format approved by the owner; the revision check is new, I-02): (1) "Read CLAUDE.md,
  CLAUDE_V3.md and CLAUDE_V3_BUILT.md fully — expect r<N>; now S-<NN>" plus one clause on what is new; (2) branch and its state; (3) one-line
  scope; (4) numbered points; (5) "Show me:" bullets: the standard report (CLAUDE.md §6) plus step-specific items;
  (6) "Stop there. Do NOT commit — I commit manually via VS Code." Cite rule IDs instead of restating rules. No
  `=== … ===` sections or "HOW TO READ THIS PROMPT" block; suggest, don't dictate the implementation.
- Bootstrap opener and owner bootstrap checklist (S-01 and S-02 only, both Done): moved verbatim to HISTORY `[DOC r8]`
  (CLAUDE.md §5 item 12).
- CLAUDE.md §0's exception for S-01 and S-02 (both Done), here since r32: moved verbatim to HISTORY `[DOC r61]`
  (CLAUDE.md §5 item 12); its R-, § and "these docs" references are CLAUDE.md's.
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
- Batch or queue UI [the pilot shows waiting is a top cost]. Several accounts [the tool goes onto
  the librarians' PCs, I-95]; roles beyond admin and user, and an admin UI [the owner asks].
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

Version: field-contract@v2 since r50 (2026-12-22): @v1 with the tatweel rule below (owner, `[DOC r50]`), the rest
unchanged, so a citation of field-contract@v1 elsewhere still binds. @v1 since r27 (2026-11-13): the owner's answers of
2026-10-29 (`[DOC r8]`) and of 2026-11-07,
whose source is the owner's own Midad cataloguing experience as a former trainee at the library (`[DOC r27]`), and V2's
binding rules where no answer replaces them; every I-04 item is answered (`[I-04 CLOSED]`). A change needs a new
version, a ground-truth update and re-scoring of stored runs; new model runs only if the extraction output changes.
r65's reading of the year's marker (decision 3 of `[DOC r65]`) is no new version: no reference of the 15 items and no stored output
holds such a mark. S-22 scored the five stored runs again with that reading in the code: every value is the same (`[DOC r88]`).

Midad's templates (owner, 2026-11-07): the cataloguer first picks Midad's Arabic or English cataloguing template, then
fills every field of that template in its language. `language` picks the template; every other field is taken in the
template's language where the pages print it in both; a value printed only in the other language is extracted as
printed, never translated or transliterated (R-17), and flagged for the reviewer (§4.4).

| Key | Definition (binding) | Source | Format and null policy | Required to save (Midad) |
|---|---|---|---|---|
| title | Midad's one title field: the main title and its subtitle together, exactly as printed, original script, with the separator between them exactly as printed on the title page (no normalisation); a parallel title (the same title in the other language) is never entered, on English theses as on Arabic ones (owner, 2026-11-07). Wherever the title page breaks the title onto a new line with nothing printed between the parts (a subtitle on its own line, or a long title wrapped over several lines), the field gets one space; a printed separator is still kept exactly as printed (Q3 of `[DOC r28]`). Extracted in parts, `title_main`, `title_subtitle` and `title_parallel` (D-14), with the separator printed between the first two as `title_separator` (Q2 (a) of `[DOC r28]`); code composes `title`; `title_parallel` stays in the job result and is shown to the reviewer, never part of `title`. | cover, title page | text; null if not visible | yes |
| author | The student's (a book's author's) name exactly as printed, original script, space for space: «عبدالرحمن» and «عبد الرحمن» are different values (owner, 2026-10-29; ds@v2 references follow the image, I-05), in printed name order, with every academic title, rank or label removed: أ.د.، د.، الأستاذ الدكتور، سعادة، الطالب and their English equivalents (owner, 2026-11-07). Never a label word such as «إعداد»; never a cited or studied author. | cover, title page | text; null if absent | yes |
| supervisors | Every supervisor's name, main and co-supervisor alike, each exactly as printed, space for space, in printed name order, titles and ranks removed as for `author`; one entry per name, in the order printed; each name goes into its own Midad field (owner, 2026-11-07). Changed at @v1 from V2's one text `supervisor` to the list `supervisors`: schemas, validators, records, the CSV export (I-10), the ds@v2 references (I-05) and the review screen (S-28) carry a list; V2's records keep their one text as stored (R-17, I-46). | cover, title page | list of text in printed order; empty when none is printed (books) | at least one (owner, 2026-11-07) |
| year | The year numbers only, in both calendars when both are printed, each with its calendar marker as printed (for example «1445هـ / 2024م»); every calendar mark printed after the year counts as its marker, the words «هجري» and «ميلادي» included (owner, 2026-12-27, decision 3 of `[DOC r65]`; in the code since S-22 round 1, `[I-68 CLOSED]`); a printed month or day is dropped (Q6 of `[DOC r28]`, from the owner's Midad experience). Never converted between calendars or digit scripts, never coerced to a number. The model returns the date as printed (`date_printed`); code keeps its 4-digit year numbers, each with the calendar marker printed after it, in printed order, joined with " / " whatever is printed between them (R-18; decision 1 (a) of `[DOC r29]`). | usually the cover bottom; title page | text; null if absent | yes |
| college | The college exactly as printed, never translated, in the template's language: on an English thesis the English name as printed, on an Arabic thesis the Arabic one (owner, 2026-11-07). | cover, title page | text; null if absent | yes |
| department | As for college, for the department printed below it (owner, 2026-11-07). | cover, title page | text; null if absent | yes |
| abstract | The abstract's own text in the template's language only (an Arabic thesis: its Arabic abstract; an English thesis: its English one), at most two pages, transcribed verbatim, top to bottom, never translated, summarised, shortened or corrected; without the student's name, student ID, title, heading («المستخلص» / "Abstract") or keywords line (owner, 2026-11-07). One transcription per page; the template-language pages joined in page-index order with a blank line; shown only when every page succeeded. | abstract pages | text; empty when no abstract page was given | when the thesis has an abstract page; with none it is saved empty, which Midad accepts, and the reviewer confirms "no abstract" explicitly rather than saving it empty silently (owner's planning note for S-28, 2026-11-07) |
| keywords | New at @v1: the keywords printed on the abstract page, for Midad's own keywords field, in one field exactly as printed with the printed separators, in the template's language only, like the abstract (owner, 2026-11-07); without their label («الكلمات المفتاحية» / "Keywords"), a label word like any other; extracted from the abstract-page images into their own field by the abstract calls (§4.4). | abstract pages | text; null when none is printed | only when printed |
| classification | New at @v1, a requirement only: Midad has a classification field that must be filled (owner, 2026-11-07). Its production is deferred and not designed: no derivation rule, algorithm or prompt, and nothing extracts it (S-11 excludes it), until the library's scheme for Arabic and English records is known (I-53). | — (not extracted) | — | no: no field or CSV column now, and not required until the scheme is known (Q9 (a), Q10 (a) of `[DOC r28]`; I-53) |
| language | Binary helper derived in code, never asked of the model; its one use is choosing Midad's Arabic or English cataloguing template (owner, 2026-10-29), which the cataloguer picks first (owner, 2026-11-07). Arabic and Latin letters are counted as V2 counts them (`[S-05 FINDINGS]` VC-08); every other character is ignored. (1) In `title_main`, a script with at least 70%† of the letters decides; (2) otherwise the same count over `college` and `department` together decides; (3) otherwise null, and the reviewer picks Arabic or English. Flag `language_conflict` when (1) decides and college and department, counted as in (2), give the other script; the title wins. V2's `mixed` (its 15% rule) is not carried: it came from the parallel-language line inside V2's titles (`[DOC r8]`); stored V2 values stay as they are (R-17, I-46). | derived: `title_main`, then `college` and `department` | arabic, english or null (the reviewer picks) | yes (Q8 (a) of `[DOC r28]`): the reviewer's choice when null (S-28) |

General rules: not visible means null (an empty list for `supervisors`), never a guess; values are stored exactly as
returned, as this section's compositions give them, or typed (R-17); a label word inside a value, or an academic title or rank inside a name, is an error that
code flags, never removes (the model is told to leave them out); the model is told to use only what is printed on the
pages. Never part of a value (Q12 of `[DOC r28]`): a stamp, seal, handwriting or library label; a position or
affiliation line printed under a name; a degree suffix such as "MSc", which counts as an academic title; the keywords'
own label.

Tashkeel (owner, 2026-11-14, the tashkeel rule of `[DOC r31]`; from the owner's Midad experience, catalogued fields
carry no Arabic diacritics): (a) code removes fathatan, dammatan, kasratan, fatha, damma, kasra, shadda and sukun
(U+064B–U+0652) and the superscript alef (U+0670) from `title` (every part), `author`, `supervisors`, `year`, `college`
and `department` as it composes them (R-18), like the title's line-break rule, so a model that copies the print and
one that leaves them out give the same value: like the line breaks and the year, one of this section's compositions,
which R-17 reads as rules, not exceptions to these rows' "exactly as printed" (decision 2 (a) of `[DOC r32]`).
The model is not asked; the prompts are unchanged; the parts keep the model's output; letters and the hamza forms
(U+0653–U+0655 and U+065F included) are never touched; tatweel, never touched before r50, has its own rule below. (b)
The abstract and the keywords are never changed for tashkeel: with it or without it, both are as printed. (c) Tashkeel
is never an accuracy criterion (§3.2).

Tatweel (owner, 2026-12-22, `[DOC r50]`; new at @v2, in place of the tashkeel rule's "never touched" for these five
fields only): code removes tatweel (U+0640), the stroke that stretches a word in print and that a cataloguer does not
type, from `title` (every part and the separator), `author`, `supervisors`, `college` and `department` as it composes
them (R-18), for the tool's output and the ds@v2 references alike; a tatweel standing alone between spaces goes with the
space after it. Kept: the tatweel after a Hijri marker («هـ»), in `year` and inside a title. The abstract and the
keywords are as printed, the parts keep the model's output, and the prompts are unchanged.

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
at `v2-final` (HEIC files named .jpg, 9:16, up to 4536×8064 px); which items
  have abstract pages, and the deleted 49th photo: HISTORY `[DOC r65]`.
- Built (the photos as surveyed): CLAUDE_V3_BUILT §3.1; ds@v1's known defects: HISTORY `[DOC r55]`.
- ds@v2, repaired in S-12, and the method that checked it (D-25; S-13 may need it): moved verbatim to
  HISTORY `[DOC r65]` (CLAUDE.md §5 item 12). The runner refuses a file that the manifest does not match.
- Adjudication (S-15's blind sitting, over since 2026-12-26: ds@v2.1 is the dataset's current version): moved verbatim
  to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12). Built: CLAUDE_V3_BUILT §3.1.
- Holdout (S-13, I-35): 10–15 new items photographed by library staff on their own phones; kept in a gitignored
  `eval/holdout/` and the owner's backups until I-13 allows committing (R-10); not collected for S-15 (owner, 2026-12-24,
  decision 13 of `[DOC r55]`), so scored once, at S-30; S-14 never reads it; never used for tuning.

3.2 Metrics. Each has a version; numbers from different versions are never compared. A list field (`supervisors`) is
scored as its entries joined by a newline in printed order.
- L1 normalization (scoring only): NFD; drop combining marks, shadda included; hamza and madda dropped only on an alef
  (أ إ آ → ا), kept on ؤ and ئ; NFC; whitespace collapsed. L2 (abstract only): ى → ي and ة → ه. The alef's hamza stays
  folded, and stored values keep what is printed (decision 2 of `[DOC r49]`, owner, 2026-12-22).
- Tashkeel is never an accuracy criterion (the tashkeel rule (c) of `[DOC r31]`, owner, 2026-11-14): every scorer and
  comparison (S-04, S-12, S-14, S-15, the abstract metric) ignores Arabic diacritics on both sides, at least §2's set,
  and measures letters, words and spaces only; so L1 drops shadda, which it kept until r31. Built: CLAUDE_V3_BUILT §3.2.
- Punctuation spacing is never scored (decision 1 of `[DOC r49]`, owner, 2026-12-22): a space directly before or after a
  punctuation mark (. ، , ؛ ; : ؟ ? !, quotes, brackets) is ignored on both sides of every comparison; a space between
  words counts, and so does one at a dash or a slash, which the owner's list leaves out.
- The decimal mark is one mark (decision 3 of `[DOC r51]`, owner, 2026-12-22): a comma, an Arabic comma (U+060C) and the
  Arabic decimal separator (U+066B) between two digits count as the same mark on both sides of every comparison, once
  punctuation spacing is dropped; stored values and references do not change. The metrics' versions, @v1 to @v3: HISTORY
  `[DOC r65]`. Built: CLAUDE_V3_BUILT §3.2.
- The shapes of an apostrophe are one mark from the metrics' next version on, never for S-15's decision (decision 3 (a)
  of `[DOC r60]`, owner, 2026-12-26): straight or curly, they count as the same on both sides of every comparison, and
  so do the single quotation marks, which are the same characters; stored values and references do not change. Not built
  yet: the next measure step lists the characters in its spec, builds the version before its run and scores again the
  stored runs that it compares with. Nothing was scored again when this was decided.
- The metrics one by one, with the critical errors, reliability, stability, times and cost (S-40 and S-30 need them): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).

3.3 Baseline on the same ruler (S-12, S-15, done; S-40 and S-30 may need its rules): moved verbatim to
HISTORY `[DOC r65]` (CLAUDE.md §5 item 12). Built: CLAUDE_V3_BUILT §3.3.

3.4 Decision rule (D-31). The shape and the split rule below were decided on 2026-10-19 and 2026-10-23, the numbers and the
tie-break's present order on 2026-12-24, before any S-15 run (owner; `[I-06 CLOSED]`, decisions 1 to 9 of `[DOC r55]` and 5
of `[DOC r56]`). The S-15 spec (`[S-15 RECORD]`; it binds through this line) holds the definitions, the exact bars, the
pre-registration checklist (A.3) and every deviation from r19's rule.
- A setup is a model with its effort and thinking mode for one component (metadata or abstract); a configuration is a
  metadata setup plus an abstract setup, run k of the one with run k of the other (the S-15 spec, definition 1).
- Indicative first (S-04, S-37, done): moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- Prompts v1 and schemas v1, frozen since S-14 (a change is a new version, measured again, R-21): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
  Built: CLAUDE_V3_BUILT §4.4.
- Decision runs (S-15, done): moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- Accounting, going on after a stop, and the Console check before each paid run (S-40 and S-30 need them; they bind through this line):
  moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
  No paid run of the measuring tools (the evaluation, the drift canary, the live check, the smoke) starts before the repairs of
  group A are done in S-40's build: I-64, I-72, I-80, I-84 to I-89 (owner, 2026-12-27, decisions 2 and 7 of `[DOC r65]`). The few live
  items that S-22, S-27 and S-28 need through the app itself are allowed.
- Gates per configuration, G-R, G-A, G-M and G-L (S-40 and S-30 need them; they bind through this line): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).
- Selection, with the noise margin's definition, and the split rule (S-15, done; D-31 has them in short; S-40 and S-30 need them):
  moved verbatim to HISTORY `[DOC r73]` (CLAUDE.md §5 item 12).
- Why the margin is 2 points, and the owner's yes to it: HISTORY `[DOC r65]`.
- Holdout: scored once with the selected configuration, in S-30, since it is not collected now (decision 13 of
  `[DOC r55]`); until then S-15's decision (D-36) is provisional. Holdout edit burden worse than dev by more than the noise
  margin triggers D-25.
- Expected cost, before any run: moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
  Built (the measured costs, the code that decides, the decision runs' results): CLAUDE_V3_BUILT §3.4.

3.5 Run records. Every run has a run id. `eval/runs/<run_id>/` holds the settings fingerprint (§8), scores, usage and
timings; raw responses go to its gitignored `raw/` folder until I-13 allows committing them (R-10) and are kept in the
owner's backups. Raw outputs are never overwritten. Reports state n and denominators and name every
failed item. Built: CLAUDE_V3_BUILT §3.5.

3.6 Production quality signals.
- Every provider call stores its part of the fingerprint (§8) in `provider_calls`; the job stores the rest (§4.8).
- Correction telemetry: on every save, per field, whether the librarian changed the value and the edit distance between
  the extracted and approved values (abstract: 1 − CER); a correction report per field and week (S-29).
- Drift canary: the 5 fixed dev items, 1 run, monthly and after any Anthropic deprecation or release-notes entry for a
  model in use (each id's weights are pinned; the router, safety classifiers and sampling around it can change); scored
  on mean edit burden and pooled abstract accuracy. Band: the decision-run mean on those items ±
  max(3 × standard error of their run-to-run differences, 10%). Alert on two consecutive canaries outside the band, or
  on any critical error not seen in the decision runs. It runs where the key lives, never in CI (I-20). Until the S-30
  script exists, the S-12 runner scores the 5 canary items after any such entry for the chosen model (from S-40's repairs on,
  §3.4); the owner watches Anthropic's deprecations page and release notes from S-15 on.

## §4 Architecture (target state; a built part moves to CLAUDE_V3_BUILT §4)

4.1 Shape. One Python process (FastAPI on uvicorn) serves `/api` and the built single-page app on one origin; no CORS.
An in-process worker runs extraction jobs. SQLite lives in DATA_DIR on local disk. The Anthropic Messages API
(api.anthropic.com) is the only external service. Bind address, public origin, HTTPS, data directory, account mode, proxy
and secrets are configuration, never code forks; this keeps both deployment options open (D-26). One instance per
DATA_DIR: before migrations the process takes an exclusive lock file in DATA_DIR and exits with a clear message if it is
held. Built (the start, its order and its end): CLAUDE_V3_BUILT §4.1.
- Development: backend on 127.0.0.1:8000; Vite dev server on 127.0.0.1:5173 proxying `/api`; 127.0.0.1 is the one
  canonical host. Production-like local run: FastAPI serves `frontend/dist` on 127.0.0.1:8000; all E2E runs use it.

4.2 Repo layout on the v3 line:
```
CLAUDE.md  CLAUDE_V3.md  CLAUDE_V3_BUILT.md  CLAUDE_V3_HISTORY.md  CLAUDE_V3_HISTORY_2026Q4.md  CLAUDE_V3_HISTORY_2027Q1.md  CLAUDE_V1.md  CLAUDE_V2.md (frozen)  README.md
backend/   pyproject + lock, .env.example; libtool/{main, settings, api, domain, extraction, provider, images,
           items, jobs, readings, records, auth, db, observability}; evals/; scripts/; spikes/; tests/{unit, integration, fakes}
frontend/  Vite app: src/{app, features/{auth, catalog, records, settings}, components, api, lib, copy, styles}; e2e/
eval/      dataset item01–15 (images, expected.json, V2 actual/) + manifest.json + runs/<run_id>/; holdout/ (gitignored, R-10)
tools/     check_docs.py (doc lint) and other repo tooling
.github/workflows/   .claude/settings.json
V2 runtime: app.py, config.py, core/, prompts/, scripts/, tests/, eval/*.py, static/, .streamlit/, DesignV2/,
design_handoff_accounts/, requirements.txt and the root leftovers where present (_step20_connectivity.py,
_step20_spotcheck.py, Modelfile, start_services.sh; VC-21): frozen reference until S-31 removes it (history stays at v2-final).
```
Pytest is scoped to `backend/`, so V2's root `tests/` never runs in V3 suites; the doc lint runs as its own CI step.
Built (each step's files and the commands): CLAUDE_V3_BUILT §4.2.

4.3 Backend modules.

| Module | Owns | Must not |
|---|---|---|
| settings | every tunable; startup validation (R-23) | let values be hard-coded elsewhere |
| api | HTTP shape, session dependency, idempotency headers, error envelope | hold business logic or call the provider |
| extraction | one item: calls, validators, title composition, result | know HTTP or the database (the eval imports it, R-22) |
| provider | one Messages API call → typed outcome; usage and request ids; retry policy; dated price table | interpret domain meaning |
| images | sniff → decode → orient → normalize → thumbnail; one photo at a time; limits | trust file extensions or MIME types |
| items | an item, the places of its photos, their two files and their row, D-21's deleting (S-20) | know HTTP; write an original to the disk |
| jobs | a job's states and ends, its parts, one running job for an item, the limit, cancel, what a restart finds | call the provider: a job is handed its work |
| readings | one click: an item's photos to the extraction service, each part to its job, each attempt to the attempt log (S-22) | know HTTP; log what was read |
| records | save, edit with revisions, search, duplicates, CSV export, correction telemetry | change `extracted_json` after creation |
| auth | accounts, sessions, CSRF, throttling, password hashing | expose password hashes |
| domain | pure logic shared by the app and the eval tooling | import other libtool modules or tooling |
| db | connections, PRAGMAs, migrations, backups, instance lock | run on a network share |
| observability | request ids, JSON logs, redaction | log image bytes, abstract text, names, passwords or keys |

Built in each module: CLAUDE_V3_BUILT §4.3.

Export is its own boundary (CSV now; Midad or MARC later), so the long-term idea of one extraction-and-review platform
with a per-library export stays possible.

4.4 Extraction pipeline.
- Roles are validated before a job is accepted (ITEM_INCOMPLETE): a `title_page`, or a `cover` standing in for it (§2).
- Built (the image normalization, one photo at a time, its two files and their row, their deleting in time (D-21), the calls, the message
  layout, the prompts, the validators): CLAUDE_V3_BUILT §4.4. Of the original only its SHA-256, format, byte size and dimensions are kept (D-21).
- An abstract page that holds only keywords is a good page. Its keywords are entered, the other page's abstract is shown, and the page is
  flagged (owner, 2026-12-27, decision 4 of `[DOC r65]`). Built in S-22 round 1: CLAUDE_V3_BUILT §4.4.
- Result: an outcome per component and per abstract page (ok, failed, suspect) plus flags, fingerprint, usage and cost.
  Job end state: succeeded (every part ok), partial (some ok), failed, cancelled, or interrupted.

4.5 Request contract (every call; unit-tested; D-32).
Built (the contract as S-10 and S-11 built it, with its live evidence): CLAUDE_V3_BUILT §4.5.

4.6 Outcomes, retries, deadlines (D-34; Accepted, owner, 2026-11-07, with the classifier table of `[DOC r20]`: a 500
with `timeout_error` counts as a timeout; a 429 without `retry-after` is PROVIDER_QUOTA_EXHAUSTED only with the
spend-cap code or message, otherwise PROVIDER_RATE_LIMITED, neither retried; an unexpected `stop_reason` is
OUTPUT_INVALID, not retried; 502 and 503 are not retried).
- Built (the outcomes, retries and deadlines, with S-04's and S-37's timeout proposals): CLAUDE_V3_BUILT §4.6.
- Not built yet: the UI saying "retried once" (S-27).
- Cost guards: the plan credit itself (requests stop when it runs out; no payment method is on file, so nothing is
  charged), the dev workspace's monthly spend limit ($80) and the organization's ($90), with spend alerts on the
  organization at $45 and $72 (S-03; the default workspace cannot take a limit). The program has no guard of its own (owner,
  2026-12-30, decision 1 of `[DOC r88]`): a monthly budget waits with the question who pays for production (I-03), and a job needs
  no ceiling, since it makes at most six attempts. Caps for each user wait with the accounts (I-95).

4.7 Jobs (D-18, amended by the owner on 2026-12-30: decisions 1 and 2 of `[DOC r84]`).
- Built (states and ends, the parts stored one by one, one running job for an item, two at once†, the limit, cancel, faults, a database in use,
  what a restart finds, its addresses, the one that starts it with its key among them, the item's newest job, the discard that ends one): CLAUDE_V3_BUILT §4.7, §4.9.
  There is no queue: with two running, a third item is refused (JOBS_LIMIT_REACHED).
- Not built yet: the second reading (S-22 round 3). Until then a second click with a key of its own reads the whole item again.
- Idempotency, two layers: an `Idempotency-Key` per extract click with UNIQUE(user_id, key), so a repeated POST returns
  the same job (a start has no body; a key that was used for another item returns 422 IDEMPOTENCY_MISMATCH); and at most one
  running job per item (partial unique index), so a second POST returns 409 with the running job's id and the UI
  re-attaches.
- Retry and re-extraction are explicit user actions (possible because normalized images are kept, D-21). A second
  reading reads only what is missing, a part that failed, that is suspect, or whose photo was replaced or added since, and takes
  the rest over (owner, 2026-12-30, decision 3 of `[DOC r88]`). A new result never overwrites a field the librarian has edited; the UI shows the
  new value beside the edited one.
- Progress: the UI polls `GET /api/jobs/{id}` about every 1.5 s until a terminal state; elapsed time comes from server
  timestamps; each component's result is returned as soon as it is final (progressive delivery, §4.13). Cancel
  ends the calls in flight; tokens already generated may still be billed (unverified for
  Anthropic), and the UI says so.

4.8 Data model (D-19).
- SQLite in DATA_DIR on local disk, never a network share. `journal_mode=WAL`; per connection `foreign_keys=ON`,
  `busy_timeout=5000`, `synchronous=FULL`; short BEGIN IMMEDIATE writes; keyword arguments in `connect()`; new timestamps
  in UTC ISO-8601.
- One connection writes, open as long as the app runs and behind one lock; every other one is read-only, so two never write or
  checkpoint at the same instant (owner, 2026-12-27, decision 1 of `[DOC r66]`; the SQLite bug behind it: `[DOC r65]`).
- Built (the lock, the start's checks, the upgrade, migrations 1 to 6, writing and reading, backups, restore): CLAUDE_V3_BUILT §4.8.
- Migrations and backups as planned (built in S-18: CLAUDE_V3_BUILT §4.8): moved verbatim to HISTORY `[DOC r73]` (CLAUDE.md §5 item 12).
- Tables: `users` (V2 columns + role, disabled_at, password_changed_at); `sessions`; `items` (draft, saved, discarded; the table allows `extracted` too, which nothing uses: an item stays a draft until it is saved,
  decision 6 of `[DOC r88]`); `item_images` (role, page, hashes, dimensions, a random file name, never a path, removed_at, purged_at); `jobs` (state, code, begin, end, the idempotency key); `job_parts`
  (component, page, outcome, code, result, the job that read it), its photos in `job_part_images`; `provider_calls` = the attempt log (kind, page, attempt, model requested and returned, effort, thinking mode, max_tokens,
  prompt and schema versions, crop and image sizes (by the part's photos), timings, HTTP status, outcome, error type and code, stop_reason and refusal category, `request-id`, `anthropic-workspace-id`, service tier and
  inference geo returned, input, output (thinking included), cache-creation and cache-read tokens, cost in micro-dollars; never image bytes or text); `records` (V2 columns + user_id, item_id with a partial UNIQUE index,
  idempotency key and request fingerprint, created_at_utc, updated_at_utc, version, provenance_json, corrections_json; V3 writes V2's status value `extracted`); `record_revisions`; `item_events` (timing telemetry;
  S-23); `schema_meta`.
- Record values: `extracted_json` and `final_json` hold the field contract's fields (§2: `title` with its parts,
  `supervisors` as a list, `keywords`; no classification field now, Q9 (a) of `[DOC r28]`, I-53); V2's rows keep their
  eight keys as stored, a one-text
  `supervisor` included (R-17), and S-23 reads both shapes (I-46).
- Invariants: `extracted_json` is immutable; `final_json` changes only through an edit that writes a revision and bumps
  `version` (optimistic lock); `user_id` on items, jobs, calls and records; legacy `year_converted` keys are ignored.

4.9 API surface. Everything under `/api`, JSON in and out. Every non-GET request carries `X-Requested-With`. Routes open
without a session: GET /api/health, GET /api/health/ready, GET /api/config/public, GET /api/auth/state, POST
/api/auth/login, POST /api/auth/setup (single-account mode, no user yet, loopback bind only). Without a login every other address
under /api answers AUTH_REQUIRED, one that nobody has too (owner, 2026-12-28, decision 1 of `[DOC r77]`). Admin routes need role admin,
a check that waits for a second account (I-95).

| Endpoint | Purpose |
|---|---|
| GET /api/health, GET /api/health/ready | liveness; readiness (database, migrations, config, key present; the last provider result with S-29) |
| GET /api/config/public | accepted types, limits, provider display name, version: one source for UI hints |
| GET /api/auth/state; POST /api/auth/setup, /login, /logout | first-run account and session lifecycle |
| PATCH /api/me; POST /api/me/password | display name; password change (revokes other sessions) |
| POST /api/items; GET /api/items/{id}; POST /api/items/{id}/events; POST /api/items/{id}/discard | create a draft item; item with its images and the number of its newest job (S-21); timing events (no field values; S-23); discard a draft (its images are deleted at once, D-21) |
| POST /api/items/{id}/images; DELETE .../{image_id}; GET .../{image_id}/thumb, .../full | upload one role-tagged file; remove; thumbnail; normalized image for review |
| POST /api/items/{id}/extractions | start a job (Idempotency-Key, no body): 202 new, 200 same key, 409 already running |
| GET /api/jobs/{id}; POST /api/jobs/{id}/cancel | poll; cancel |
| POST /api/duplicates/check | matches for a title and author |
| POST /api/records; GET /api/records; GET, PUT /api/records/{id} | save (Idempotency-Key); list and search; detail; edit (If-Match version) |
| GET /api/records/export.csv | all records: V2's 13 Arabic-headed columns plus keywords, with the supervisors' layout (one column or one per name) decided at S-23 (I-10) and no classification column now (Q9 (a) of `[DOC r28]`, I-53); UTF-8 with BOM, CRLF (V2 format) |
| GET /api/admin/usage; POST /api/admin/provider-check | calls, failures by code, tokens and cost per day, month-to-date spend, key-expiry days, last backup age; key, model and network check. Both with S-29 (owner, 2026-12-30, decision 2 of `[DOC r88]`) |

Built (the two status pages, the account's routes, the item's, its photos', a reading's start and a job's, /api/config/public, the error envelope): CLAUDE_V3_BUILT §4.9.

The Idempotency-Key of a start is kept with its item, that of a save with a request fingerprint; one that comes again for another
item or with a different body returns 422 IDEMPOTENCY_MISMATCH. Error envelope: `{"error": {"code", "stage", "retryable", "ref", "detail"}}` with the HTTP status; `ref` equals the
`X-Request-ID` header; unexpected errors become INTERNAL with `ref` only. Images are served with `Cache-Control: private,
no-store` (S-20) and `nosniff`. The frontend client is generated from the OpenAPI schema with stable operation ids; CI fails if the
committed client differs.

4.10 Accounts and security (D-20).
- Accounts: single-account mode (V2 behaviour: first-run setup, then login) or multi-account mode with an admin script. V3 starts
  with one account, the owner's, and S-19 builds for that alone (owner, 2026-12-28, decision 1 of `[DOC r74]`, in place of decision 1 of
  `[DOC r73]`); several accounts wait for I-95, and nothing built may stand in their way; no self-registration; in single-account mode
  the one account has role admin (setup creates it so; the migration gives the V2 account role admin); V2's password reset script is
  ported. Passwords: at least 8 characters and no other rule, V2's existing one working until it is changed (decision 2 of
  `[DOC r73]`); stdlib scrypt N=2^17, r=8, p=1, maxmem 256 MiB; V2's self-describing hash format; rehash on login when below target;
  constant-time compare; throttle after 5 failures per username in 15 minutes, which holds up nobody who is logged in and says how
  long to wait (decision 4 of `[DOC r74]`). Built: CLAUDE_V3_BUILT §4.10.
- Sessions: server-side table; a 32-byte random token of which only the SHA-256 is stored; cookie HttpOnly,
  SameSite=Strict, Path=/, Secure over HTTPS; a login ends after 8 h without use and after 7 days at the
  latest, both adjustable (owner, 2026-12-28, decision 3 of `[DOC r73]`); revoked on logout
  and password change. A page refresh never logs out and never loses a job. Built (all but `Secure`, which waits for HTTPS: S-24, S-32): CLAUDE_V3_BUILT §4.10.
- Requests: TrustedHost with an exact host list; CSRF = `X-Requested-With` on every non-GET request, multipart included,
  plus rejection of a foreign `Sec-Fetch-Site` or `Origin`; no CORS middleware; body-size limit; uploads stored under
  random names in DATA_DIR and served only through authenticated routes. Built: CLAUDE_V3_BUILT §4.10.
- Headers: CSP `default-src 'self'` with no inline scripts (the pre-paint theme script is a static file loaded in
  `<head>`); `frame-ancestors 'none'`; `Referrer-Policy: no-referrer`; fonts self-hosted; no third-party requests.
  Built: CLAUDE_V3_BUILT §4.10.
- Secrets: `PROVIDER_API_KEY` from backend/.env or the OS keyring, passed explicitly to the client and never exported
  (R-11), as is a proxy URL (`PROVIDER_PROXY_URL`, which may hold credentials; S-10); redacted in logs (the loaded key and any `sk-` key: S-38, §4.11); a key scoped to the dev workspace, its
  expiry fixed at creation (`PROVIDER_KEY_EXPIRES` and its countdown in the health view: S-29).
- Provider data: Anthropic does not train on API inputs and outputs by default and deletes them within 30 days; content
  flagged by its trust-and-safety systems may be kept up to 2 years (classification scores up to 7 years), or longer
  where law requires; zero data retention needs a sales agreement. `inference_geo` offers only global (the default; any
  geography) and us: requests are processed outside Saudi Arabia. Both facts appear in the UI notice (I-09) and the IT
  fact sheet.

4.11 Observability and operations.
- The attempt log (`provider_calls`) records every attempt, failures included: the data V2 never had.
- One JSON log line per HTTP request and per provider attempt, rotating files in DATA_DIR/logs; `X-Request-ID` on every
  response; error screens show the `ref`.
- Built (the attempt log, the per-attempt line, the request line, the redaction, the console log, the log files, the cost, the scripts): CLAUDE_V3_BUILT §4.11.
- Cost from usage fields × a dated price table in settings; totals per job and
  record, each with the number of attempts that have no known price; `/api/admin/usage` (S-29).
- Health view (S-29): database, migrations, config, key present, configured model reachable (DNS, proxy, TLS and HTTP failures
  told apart), last provider success and failure, key-expiry countdown, month-to-date spend, age of the last backup.
- Timing telemetry per item (uploaded, ready, review opened, saved, each copy) for hands-on time (S-23).
- Scripts: the live check; the S-11 live
  smoke; drift canary (§3.6); weekly correction report (§3.6); diagnostic bundle (last N jobs and attempts, no
  personal data).
- FastAPI's OpenTelemetry auto-configuration stays off.

4.12 Error codes. Stable codes; the frontend maps each one to Arabic copy that names the stage (D-23).
- request (names confirmed in S-18): NOT_FOUND (404), FORBIDDEN (403; admin routes, setup when not allowed),
  METHOD_NOT_ALLOWED (405), REQUEST_INVALID (422; body or parameter validation, and any other 4xx), PRECONDITION_REQUIRED
  (428; an edit without If-Match). Built: CLAUDE_V3_BUILT §4.12.
- upload: IMAGE_UNSUPPORTED_TYPE (415), IMAGE_UNREADABLE (422; the slot stays empty), IMAGE_TOO_LARGE (413),
  IMAGE_TOO_MANY_PIXELS (422), IMAGE_DECODE_TIMEOUT (422); since S-20 (owner, 2026-12-29) IMAGE_NOT_STORED (500; the disk is full or
  refuses, nothing was kept), ITEM_CLOSED (409; no longer a draft), IMAGE_DECODER_STUCK (503; two photos hang: restart the program). Built: CLAUDE_V3_BUILT §4.12.
- view, since S-20 (owner, 2026-12-30): IMAGE_IN_USE (503, retryable; another program holds the photo's file). Built: CLAUDE_V3_BUILT §4.12.
- extract: ITEM_INCOMPLETE (422), EXTRACTION_IN_PROGRESS (409; silent re-attach),
  JOBS_LIMIT_REACHED (429; as many items are being read as the setting allows), IDEMPOTENCY_MISMATCH (422);
  PROVIDER_AUTH at a start (503; the program has no key). Built: CLAUDE_V3_BUILT §4.12.
- component outcomes: PROVIDER_TIMEOUT, PROVIDER_UNREACHABLE, PROVIDER_OVERLOADED, PROVIDER_SERVER_ERROR,
  PROVIDER_RATE_LIMITED (offer Retry after the automatic retry); PROVIDER_QUOTA_EXHAUSTED (402, the spend-limit and
  credit-balance 400s, the spend-cap 429), PROVIDER_AUTH, PROVIDER_MODEL_UNAVAILABLE, PROVIDER_REQUEST_REJECTED (any
  other provider 4xx) (contact the operator); PROVIDER_IMAGE_REJECTED (retake the photo); OUTPUT_TRUNCATED,
  OUTPUT_INVALID, OUTPUT_EMPTY, OUTPUT_REFUSED (a refusal carries its category), OUTPUT_SUSPECT (retry or type it).
  Built: CLAUDE_V3_BUILT §4.12.
- result warning: RESULT_ALL_NULL ("nothing was extracted, check the photos"; never a silent success).
- job: JOB_INTERRUPTED, JOB_CANCELLED (honest state plus Retry); JOB_DEADLINE_EXCEEDED (set on each unfinished
  component; the job ends partial or failed, §4.7). Built: CLAUDE_V3_BUILT §4.12.
- save: RECORD_REQUIRED_FIELDS (422), RECORD_CONFLICT (412), IDEMPOTENCY_MISMATCH (422), DB_BUSY (503), DB_ERROR (500);
  edits stay on screen.
- auth (statuses confirmed in S-19): AUTH_REQUIRED (401), AUTH_INVALID_CREDENTIALS (401; one unified message), AUTH_RATE_LIMITED (429; with
  Retry-After), CSRF_REJECTED (403), HOST_REJECTED (400). Built: CLAUDE_V3_BUILT §4.12.
- system: INTERNAL (500, ref only); CONFIG_INVALID, INSTANCE_LOCKED and DATABASE_UNUSABLE (the process exits with a clear message).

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
- Backend unit tests as planned, built in S-07 to S-19: moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12). Built: CLAUDE_V3_BUILT §4.14.
- Integration (stub): the test client with an httpx2 mock transport injected into the adapter's `AsyncAnthropic`
  client, so tests import no SDK (R-24; httpx2's own `MockTransport`, no test dependency: respx would need the `httpx`
  package and `httpx2.alias_httpx()` for the whole process, `[I-42 CLOSED]`): every endpoint; the job lifecycle; idempotency
  (same key → same job; 20 parallel POSTs from an async client → one job); partial results and partial retry; restart
  recovery (restart within 5 s → interrupted; a second instance exits and the database is byte-identical); cancel;
  error envelope; no traceback in any 500 body; `/api/health` answers in under 200 ms during an
  extraction, a 48 MP HEIC upload and a login.
- Browser E2E (stub): Playwright against the built SPA served by FastAPI, `PROVIDER_BASE_URL` pointing to a local fake
  provider that picks a scenario per image. Covers setup, login, logout; upload with HEIC and a corrupt file; extract →
  review → copy → save → done → edit (no duplicate record); the one-call test (click theme and navigation and reload
  during the wait → exactly one provider call per call slot); two tabs on one item; cancel; a partial result; quota-error
  copy; the duplicate banner surviving a theme change; records search, filter, detail, CSV; dark mode; 700 px and 360 px.
- Live: the smoke script (key and workspace id; both models; structured output with images; an oversized synthetic image
  rejected under `oversized_image: "error"`; effort and thinking settings accepted; cache-creation and cache-read tokens
  0; service tier and inference geo returned; one real metadata call and one abstract call); [browser-e2e, live] on 3
  items before a UI step that touches extraction is Done, and on 5 items in S-30.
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
  calls, no real eval images in CI. The owner merges only on green.
- Built (the tests and CI as built): CLAUDE_V3_BUILT §4.14.

4.15 Pinned stack (verified 2026-10-10; provider rows 2026-10-19, the SDK 2026-10-23, its pin and httpx2's 2026-11-07;
each exact pin is set by the step that first installs the package, owner, 2026-10-29; re-verify in any upgrade step, R-26).
- Backend: Python 3.14 in a new venv `backend/.venv` (the V2 3.13 venv is untouched; 3.14.10 installed from the
  python.org macOS installer with Install Certificates run, owner, 2026-10-29) · fastapi 0.168.3, starlette 1.11.2 and
  uvicorn 0.58.0, which bring annotated-doc 0.0.7 and click 8.5.1 (installed, S-18, 2026-12-27; MIT or BSD-3-Clause)
  · pydantic 2.14.1 (installed, S-07) · anthropic 2.3.0 (installed, S-10;
  Apache-2.0; why this one: HISTORY `[DOC r65]`; an upgrade is its own step, R-26) · httpx2 2.16.0 (installed, S-10;
  BSD-3-Clause; TLS through truststore) · pillow 13.0.0 · HEIC: pillow-heif 1.8.1 (source BSD-3-Clause, binary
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
  $20 (thinking cannot be disabled); both were S-15's candidates (D-31), and claude-opus-5-5 at effort low reads both
  parts since 2026-12-26 (D-36). claude-haiku-5-5 ($0.10 / $0.125 / $0.01 / $0.50 for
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
| D-02 | Superseded (by D-30) | moved verbatim to HISTORY `[DOC r65]` | — | — |
| D-03 | Accepted (explicit, 2026-10-10) | Not from scratch: V2 rules, algorithms, error handling and prompting carry over (owner). Planning addition (accepted with I-02, 2026-10-16): per the ledger; pure V2 code ported by copy (R-25) | Rebuild without V2 knowledge | — |
| D-04 | Accepted (explicit, 2026-10-10; branches: I-01, 2026-10-16) | Same repository and VS Code project; V3 alongside V2; CLAUDE_V3.md next to the V2 docs (owner). Branches (owner, I-01, 2026-10-16): `v3` created from tag `v2-final` (4b243bb) and set as the default branch; `v2` frozen; `v2` merged into `main` by PR #19 (merge commit) after the tag, replacing the planned "`main` untouched until S-35" | A new repository | — |
| D-05 | Accepted (explicit, 2026-10-10; drafting sessions 2026-11-21) | Sending thesis photos to the model provider (Anthropic, D-30) is acceptable: names and abstracts are already public on the library website (owner; the basis applies to Anthropic, owner, 2026-10-19). Planning addition (accepted with I-02, 2026-10-16): a university deployment also needs the university's approval. S-12's drafting sessions, done: HISTORY `[DOC r65]` | V1 "No cloud APIs, ever" (superseded) | The university refuses; typical photos found to carry non-public data |
| D-06 | Superseded (by D-31) | moved verbatim to HISTORY `[DOC r65]` | — | — |
| D-07 | Accepted (non-objection, 2026-10-10) | Frontend in TypeScript with Vite | — | — |
| D-08 | Accepted (non-objection, 2026-10-10) | Backend in Python with FastAPI, reusing V2 Python | — | — |
| D-09 | Accepted (non-objection, 2026-10-10) | SQLite stays the database | — | A multi-library or multi-server deployment |
| D-10 | Accepted (non-objection, 2026-10-10) | Order: close V2 first, then measure (S-04, S-37, S-15) | — | — |
| D-11 | Superseded (by D-35) | moved verbatim to HISTORY `[DOC r65]` | — | — |
| D-12 | Superseded (by D-32) | moved verbatim to HISTORY `[DOC r65]` | — | — |
| D-13 | Accepted (explicit, 2026-10-16; I-02) | One metadata call plus one call per abstract page, concurrent; abstract shown only when all pages succeed | One call with all images (shelved) | Per-page results show errors that context from the other page would fix, on 2 or more items (owner, 2026-10-23) |
| D-14 | Accepted (explicit, 2026-10-16; I-02) | The title is extracted in three parts; code composes `title` and derives `language` by §2's rule, the main title first (owner, 2026-10-29) | One title string judged by the prompt | I-04 makes the parts irrelevant |
| D-15 | Superseded (by D-33) | moved verbatim to HISTORY `[DOC r65]` | — | — |
| D-16 | Superseded (by D-32) | moved verbatim to HISTORY `[DOC r65]` | — | — |
| D-17 | Superseded (by D-34) | moved verbatim to HISTORY `[DOC r65]` | — | — |
| D-18 | Accepted (explicit, 2026-10-16; I-02; without a queue and the parts for several processes 2026-12-30) | Jobs in SQLite, run inside the program; single instance; two-layer idempotency; interrupted after restart; polling. Amended by the owner, 2026-12-30 (decisions 1 and 2 of `[DOC r84]`): no queue, no claiming, no boot id, no heartbeat, no sweeper | BackgroundTasks; Celery, RQ, Huey; provider background or batch modes (shelved; R-22); SSE or WebSocket (shelved) | More than one process needed (it brings the dropped parts back); restart losses observed |
| D-19 | Accepted (explicit, 2026-10-16; I-02) | Plain sqlite3 with user_version migrations; additive changes to V2 tables; `user_id` from day one | SQLAlchemy and Alembic | More than 15 migrations; another database |
| D-20 | Accepted (explicit, 2026-10-16; I-02) | Server-side sessions; HttpOnly SameSite=Strict cookie; CSRF header; TrustedHost; one origin, no CORS | Signed-cookie sessions (no revocation); JWT; separate origins with CORS | A second client application |
| D-21 | Accepted (explicit, 2026-12-29; I-08, decision 1 of `[DOC r78]`; the third end: decision 1 of `[DOC r79]`) | For now (owner): the normalized images are kept until 30 days after the record is saved, until the item is discarded, or, when it is neither, until nothing has changed on it for the same 30 days; then the files are deleted and their hashes kept, and what was read stays; the originals are never kept; the number of days is a setting | Store no images (no retry possible, as in V2) | The tool moves to a server: the owner decides at S-24 again how long the images are kept, and where |
| D-22 | Proposed (decide at S-25) | React Aria Components, TanStack Query, react-router, CSS Modules with the ported tokens, TypeScript 6.0, Node 24 LTS (or 26 if the S-25 re-verification favours it) | Radix (long release gap); a global store library; TypeScript 7 now; a CSS framework | §4.15 re-verification at S-25; TypeScript 7.1 with tooling support |
| D-23 | Accepted (explicit, 2026-10-16; I-02) | Arabic copy lives in the frontend catalog keyed by stable codes; the backend sends codes and safe English detail | Arabic messages built in the backend | A second UI language |
| D-24 | Accepted (explicit, 2026-10-16; I-02) | Python 3.14 in a new venv; the V2 venv is not touched. Installed: Python 3.14.10 from the python.org macOS installer, Install Certificates run (owner, 2026-10-29; 3.14.9 on 2026-10-24) | Reusing the V2 3.13 venv | fastapi and anthropic support Python 3.15 |
| D-25 | Accepted (explicit, 2026-10-16; I-02; ds@v2's check 2026-11-21) | Measurement: versioned dataset; references checked by the ds@v2 method of `[DOC r41]` (two blind Claude Code drafts compared with each other and, for the metadata, with ds@v1; every disagreement and the open items decided by the owner against the image; 3 random abstract pages read in full; Q9 (a) of `[DOC r42]`); edit burden primary, prompts frozen after measured development, pre-registered rule, 3 runs, holdout | Ad-hoc comparison; one accuracy number; one run | The holdout shows overfitting |
| D-26 | Accepted (explicit, 2026-10-16; I-02) | Deployment decided at S-24 with IT, before the catalog UI; deployment-agnostic design; HTTPS for any non-loopback origin | Deciding now without IT input | IT answers; pilot timing |
| D-27 | Accepted (explicit, 2026-10-16; I-02) | CI on GitHub Actions from the first code step; the owner merges only on green | Local runs only (V2) | — |
| D-28 | Accepted (explicit, 2026-10-31; S-09 Q1) | HEIC is decoded with pillow-heif (exact pin; 1.8.1 at S-09), with no parity run; its binary wheels are GPLv2 (they bundle the x265 encoder), so nothing is distributed with them before licence advice (I-15) (owner, 2026-10-31). Decided after the trigger "pi-heif maintenance stops" fired (`[DOC r11]`) | pi-heif: discontinued at 1.4.0, its final release, whose bundled libheif 1.23.0 has CVE-2026-84383 (owner, 2026-10-31) | Licence advice (I-15); pillow-heif maintenance stops, or an advisory applies to its bundled libheif (owner, 2026-10-31) |
| D-29 | Accepted (explicit, 2026-10-16; I-02) | Measure before build: no frontend step (S-25 onward) before the S-15 decision; P2 steps independent of the model, and S-24 (D-26), may run while P1 waits on the owner | Building UI parity first | The owner needs an earlier demo (I-16) |
| D-30 | Accepted (explicit, 2026-10-19; fallbacks 2026-10-23; exit path 2026-12-24) | Claude (Anthropic) is the only model provider, for metadata and abstract (owner). Server-side model fallbacks are off everywhere (owner, 2026-10-23). Exit path if no setup passes S-15 after S-16: (a), picked by the owner on 2026-12-24 (decision 1 of `[DOC r55]`), among: (a) the abstract labelled a draft to proofread; (b) claude-fable-5-1 for the abstract only, the owner accepting the cost explicitly; (c) metadata only, with manual abstract entry; (d) reopen the provider decision (OpenAI as the alternative). (a) to (c) help only when the abstract is what fails; if the metadata fails, (d) is left | A cross-provider comparison (owner, 2026-10-19) or a second provider (owner, 2026-10-10); Gemini (owner, 2026-10-10); PP-OCRv5 for the abstract; Surya OCR 2 (owner: never re-propose); server-side fallbacks to another model (owner, 2026-10-23) | No setup passes S-15 after S-16 and the owner picks (d); a retirement notice for a model in use; the plan credit ends (I-40); the owner asks |
| D-31 | Accepted (explicit, 2026-10-19; grids and rule 2026-10-23; abstract low 2026-11-15; the tie-break's order 2026-12-24) | claude-sonnet-5-5 and claude-opus-5-5 are compared by numbers (owner). The indicative S-04 smoke and S-37 full run on ds@v1 drop only setups clearly worse on every measure; S-15 compares the remaining setups on ds@v2 with frozen prompts, 3 runs each, and picks the winner by §3.4: within the noise margin fewer critical errors, then more stable, then the lower measured burden, then faster, lower cost and lower effort (accuracy matters, cost does not: owner, 2026-12-24, before any S-15 run, decision 5 of `[DOC r56]`); then the split rule. S-15's grids: HISTORY `[DOC r65]` | claude-haiku-5-5 as a candidate (owner, 2026-10-19) | A retirement notice; a drift-canary alert (§3.6); production cost matters (Haiku); a new Sonnet or Opus model id (fired on 2026-12-21 by the 5.6 models: S-14 and S-15 stay on 5.5, decision 4 (a) of `[DOC r52]`, owner, 2026-12-22; 5.6 in S-40, a step of its own, later and before S-30: owner, 2026-12-27, decision 1 of `[DOC r65]`; I-61) |
| D-32 | Accepted (explicit, 2026-10-23) | Every call uses the Messages API through the `anthropic` SDK (exact pin) with structured outputs (a versioned Pydantic model sent as `output_config.format`; through `messages.with_raw_response.create` with the public `transform_schema` and our own validation since decision 1 (b) of `[DOC r24]`, owner, 2026-11-07, in place of `messages.parse`) under the request contract of §4.5 (explicit effort, thinking and `max_tokens`; no sampling parameters, prefill, tools, caching or server-side fallbacks; oversized images rejected; key and base URL passed explicitly from `PROVIDER_API_KEY` and `PROVIDER_BASE_URL`) | SDK and account defaults; JSON without a schema or parsed from free text (NC-24); forced tool use or a prefill to obtain JSON; the Message Batches API for evals (an eval-only path, R-22) | A new SDK major version; Anthropic changes structured outputs or the parameters a model accepts; zero data retention granted |
| D-33 | Accepted (explicit, 2026-10-31; S-09 round 5) | The backend normalizes and sizes every image per slot within Claude's limits (§4.4), as built in S-09 with the crop on (owner, 2026-10-31): decode by content (HEIC on the server), orient, strip metadata, cut each side only at a verified page edge (texture alone never verifies one; on a cover the board stands in for the paper; a margin of 3%† of the photo), a side left uncut staying uncut for safety and the full photo when no side is verified, resize to a long edge ≤ 2576 px and ≤ 4,784 visual tokens, encode JPEG; every image block sets `oversized_image: "error"` | Provider auto-sizing (Claude's silent downscale); one size for all slots; client-side processing | Anthropic changes the image limits or tiers; S-14 or S-16 measurements favour another size or crop; S-04 or S-37 show that crop area or page size affects Claude's reading: then only the rules for the uncut sides are refined, the verified-edge logic staying (owner, 2026-10-31) |
| D-34 | Accepted (explicit, 2026-11-07; S-10 Q2) | Retry policy and deadlines §4.6, with the classifier table of `[DOC r20]` (owner, 2026-11-07): SDK retries off; at most two attempts per call, the second only for transient outcomes: timeout, unreachable, 500 `api_error`, 504 or any `timeout_error`, 529, a 429 with `retry-after` ≤ 20 s, schema_invalid and empty; never on quota, auth, image, refusal or truncated, nor on 502, 503 or anything unlisted; a 429 without `retry-after` is PROVIDER_QUOTA_EXHAUSTED only with the spend-cap code or message, otherwise PROVIDER_RATE_LIMITED; the attempt timeout (130 s since S-15's decision, decision 2 (a) of `[DOC r60]`; 450 s† until S-04, then 280 s† from S-37 round 1, Q3 (a) of `[DOC r37]`; within 60–600 s) outlasts a call that runs to `max_tokens` at the measured speed, so such a call is a model failure, never a timeout; the call and job deadlines (280 s, 310 s now; 920 s, 950 s, then 580 s, 610 s before) are derived, never set; a body that is not the API's JSON is unreachable whatever its HTTP status (a firewall's HTML 403 or 504 means the network, with one retry), never PROVIDER_AUTH or a timeout (decision 2 (a) of `[DOC r23]`, owner, 2026-11-07) | SDK default retries; no retries at all | A measured transient failure rate above 2% |
| D-35 | Accepted (explicit, 2026-11-17; S-39 Q1 to Q8) | Docs (owner, 2026-11-17; Q1 to Q8 of `[DOC r40]`): CLAUDE.md the rules, auto-loaded; CLAUDE_V3.md the plan of record (field contract; measurement and architecture targets; decisions, steps, issues); CLAUDE_V3_BUILT.md the current truth, every part of §3 and §4 that a step built, measured or proved live, under CLAUDE_V3's section numbers, a "Built:" line left in CLAUDE_V3; both plan files read in full at every kickoff; HISTORY append-only, a file per quarter, binding where a living doc cites an ID; CLAUDE_V1.md and CLAUDE_V2.md frozen. Precedence: CLAUDE.md > CLAUDE_V3.md > CLAUDE_V3_BUILT.md > code comments > frozen docs. Sizes (lint item 7): CLAUDE.md 200 lines and 20,000 bytes; CLAUDE_V3.md a 125 KB budget and a 135 KB limit; CLAUDE_V3_BUILT.md 40 KB and 50 KB | One growing plan file as in V2; rules inside CLAUDE_V3.md with CLAUDE.md as a pointer; many small files under docs/ (shelved); raising the plan's limits again instead of moving its current truth (Q5 (a) of `[DOC r40]`) | CLAUDE_V3.md or CLAUDE_V3_BUILT.md over its budget after a kickoff's compaction; CLAUDE.md at its 20,000-byte limit with nothing but rules left to move (owner, 2026-11-17, `[DOC r40]`); a second developer |
| D-36 | Accepted (explicit, 2026-12-26; decision 1 of `[DOC r60]`) | claude-opus-5-5 at effort low reads the metadata and the abstract, with adaptive thinking, prompts v1 and schemas v1 (owner), provisional until S-30's holdout. The numbers: HISTORY `[DOC r73]`. With it `max_tokens` 4,000 for both calls and an attempt timeout of 130 s (decision 2 (a) of `[DOC r60]`; D-34). Planning proposal (I-11): §1.3's accuracy floors as these gates' bars, 94.34% of a page's text (Arabic 91.14%) and 80% of the fields | claude-sonnet-5-5 at medium (metadata) and high (abstract), level in accuracy at half the price: the owner's order puts the lower burden before the cost; a pairing of both models: none is lower by more than the margin; waiting for the holdout: every frontend step would wait with it (D-29) | The holdout worse than dev by more than the margin (D-25); D-31's triggers, the 5.6 models among them (I-61); a payer for whom the price counts (I-03) |

What these lock in, a watch table per decision: moved verbatim to HISTORY `[DOC r27]` (CLAUDE.md §5 item 12).

## §6 Step index

The only place that defines order and state. States: Proposed (an outline below) → Planned (a full §9 spec) → In
progress (only once the step meets the definition of ready, A.1) → In review (STATUS written, PR not merged) → Done
(merged; set from git at the next kickoff, CLAUDE.md §5 item 0); also Blocked (I-xx), Dropped (reason, date), Superseded
(S-xx). Types: build, fix, diagnose, measure, docs, chore, owner (an owner checklist, no branch; Claude Code records the
results at its next doc edit). Owner steps run in parallel; the header's "Now" always names a Claude Code step; one step
branch is open at a time. Next = the lowest-# step other than Now that is Proposed or Planned and not of type owner; a
prompt may take any step whose dependencies are Done. While P1 waits on owner work (S-15's sitting), P2 steps that do not
depend on S-15, and S-24 once S-06 and IT have answered (D-26), may start; frontend steps may not (D-29).

| # | ID | Title | Type | Phase | State | Depends | Branch | PR / merge |
|---|---|---|---|---|---|---|---|---|
| 1 | S-01 | Close V2: verify the final state; owner tags v2-final | chore | P0 | Done | — | — (read-only on v2) | n/a (tag v2-final at 4b243bb) |
| 2 | S-02 | Bootstrap the V3 docs and guardrails | docs | P0 | Done | S-01, I-01, I-02 | v3-step-02-bootstrap | PR #20 · c6e5b73 · 2026-10-17 |
| 3 | S-03 | Claude Console: plan credit, dev workspace, key and limits | owner | P0 | Done | I-03 | — | n/a (owner step) |
| 4 | S-04 | Indicative evaluation: pipeline, smoke, report | measure | P1 | Done | S-02, S-03, S-09, S-10, S-11, S-36 | v3-step-04-feasibility-spike | PR #29 · ad62cb3 · 2026-11-16 |
| 5 | S-05 | Inventory the V2 code for porting (read-only) | diagnose | P0 | Done | S-02 | v3-step-05-v2-inventory | PR #22 · 9ee602f · 2026-10-24 |
| 6 | S-06 | Library, network and IT fact-finding | owner | P0 | Planned | — | — | — |
| 7 | S-07 | Backend foundation: package, settings, CI | build | P1 | Done | S-05 | v3-step-07-backend-foundation | PR #23 · 10d4388 · 2026-10-29 |
| 8 | S-08 | Port the pure V2 core with its tests | build | P1 | Done | S-07 | v3-step-08-port-core | PR #24 · 63e88be · 2026-10-30 |
| 9 | S-09 | Image pipeline with fault matrix; HEIC decoder decision | build | P1 | Done | S-08 | v3-step-09-image-pipeline | PR #25 · cf15c62 · 2026-10-31 |
| 10 | S-10 | Provider adapter: request contract, outcomes, retries, deadlines, pricing | build | P1 | Done | S-07, S-38 | v3-step-10-provider-adapter | PR #27 · d5f94ad · 2026-11-07 |
| 11 | S-11 | Extraction service: schemas, draft prompts, validators, title composition, live smoke | build | P1 | Done | S-09, S-10, I-04 | v3-step-11-extraction-service | PR #28 · f6892ad · 2026-11-14 |
| 12 | S-12 | Eval harness, ds@v2 ground truth, V2 baseline re-scored | build | P1 | Done | S-11, I-05 | v3-step-12-eval-harness | PR #32 · 684adc8 · 2026-12-22 |
| 13 | S-13 | Holdout capture and ground truth | owner | P1 | Proposed | I-04, I-35 | — | — |
| 14 | S-14 | Develop and freeze prompts v1 on the dev set | measure | P1 | Done | S-12, S-37 | v3-step-14-prompts-v1 | PR #33 · bafc050 · 2026-12-23 |
| 15 | S-15 | Compare the remaining Sonnet and Opus setups on ds@v2; model decision record | measure | P1 | Done | S-14, I-06 | v3-step-15-model-decision | PR #34 · 75f75f5 · 2026-12-26 |
| 16 | S-16 | Bounded tuning round (only if no setup passes) | measure | P1 | Dropped (every setup passed S-15, 2026-12-26) | S-15 | v3-step-16-tuning-round | — |
| 17 | S-17 | Independent review after P1 (read-only) | diagnose | P1 | Done | S-15 | v3-step-17-p1-review | PR #35 · 48a59a3 · 2026-12-27 |
| 18 | S-18 | App factory, middleware, database layer, migrations, backups, instance lock | build | P2 | Done | S-08 | v3-step-18-backend-app | PR #36 · ea6a30d · 2026-12-27 |
| 19 | S-19 | Accounts, sessions, CSRF, throttling | build | P2 | Done | S-18, I-07 | v3-step-19-auth | PR #37 · d32a23c · 2026-12-28 |
| 20 | S-20 | Items and images API: upload, thumbnails, full images, retention | build | P2 | Done | S-19, S-09, I-08 | v3-step-20-uploads | PR #38 · 3bf2fc2 · 2026-12-30 |
| 21 | S-21 | Jobs: states, recovery, the limit, cancel | build | P2 | Done | S-18, S-20 | v3-step-21-jobs-worker | PR #39 · 722c98e · 2026-12-30 |
| 22 | S-22 | Extraction API: idempotency, partial retry, attempt log | build | P2 | In progress | S-20, S-21, S-15 | v3-step-22-extraction-api | — |
| 23 | S-23 | Records API: save, edit with revisions, search, duplicates, CSV, correction telemetry | build | P2 | Proposed | S-19, I-10 | v3-step-23-records-api | — |
| 24 | S-24 | Deployment decision with IT (gate) | docs | P3 | Proposed | S-06, I-12 | v3-step-24-deployment-decision | — |
| 25 | S-25 | Frontend scaffold: toolchain, tokens, RTL, shell, client, E2E infrastructure, CI | build | P3 | Proposed | S-22, S-23, I-11, I-17 | v3-step-25-frontend-scaffold | — |
| 26 | S-26 | Auth screens | build | P3 | Proposed | S-25 | v3-step-26-auth-screens | — |
| 27 | S-27 | Catalog: upload, extract, honest wait, cancel, re-attach | build | P3 | Proposed | S-26, S-24, I-09 | v3-step-27-catalog-extract | — |
| 28 | S-28 | Catalog: review, flags, copy, duplicates, save, done and edit | build | P3 | Proposed | S-27, I-09 | v3-step-28-catalog-review | — |
| 29 | S-29 | Records page and operator health view | build | P3 | Proposed | S-28 | v3-step-29-records-page | — |
| 30 | S-30 | End-to-end measurement through HTTP; holdout check; live browser run; canary | measure | P3 | Proposed | S-29, S-13, S-40 | v3-step-30-e2e-measure | — |
| 31 | S-31 | Remove the V2 runtime from the v3 line; README | chore | P3 | Proposed | S-30 | v3-step-31-remove-v2-runtime | — |
| 32 | S-32 | Package and install for the chosen target; backups; runbook; IT fact sheet | build | P4 | Proposed | S-24, S-31, I-13, I-15 | v3-step-32-package | — |
| 33 | S-33 | Independent pre-pilot review (read-only) | diagnose | P4 | Proposed | S-32 | v3-step-33-pilot-review | — |
| 34 | S-34 | Supervised pilot and audit; go or no-go | measure | P4 | Proposed | S-33, S-40, I-03, I-20, I-21 | v3-step-34-pilot | — |
| 35 | S-35 | Cutover: v3 into main; delete RunPod resources; real-data decision; SAIP readiness | chore | P5 | Proposed | S-34, I-13 | v3-step-35-cutover | — |
| 36 | S-36 | Bind the docs to Claude (Anthropic) as the only model provider | docs | P0 | Done | S-02 | v3-step-36-claude-provider | PR #21 · cc8a588 · 2026-10-23 |
| 37 | S-37 | Full indicative run on all 15 items; statistics; report | measure | P1 | Done | S-04 | v3-step-37-full-indicative-run | PR #30 · d3d6891 · 2026-11-17 |
| 38 | S-38 | JSON logging with redaction | build | P1 | Done | S-07 | v3-step-38-json-logging | PR #26 · f93d075 · 2026-11-06 |
| 39 | S-39 | Split CLAUDE_V3.md: its built and current-truth text into its own file | docs | P1 | Done | S-37 | v3-step-39-split-current-truth | PR #31 · d13da69 · 2026-11-17 |
| 40 | S-40 | Compare Opus 5.6 with the chosen Opus 5.5 setup | measure | P3 | Proposed | S-17 | v3-step-40-opus-5-6 | — |

Phase exit criteria:
- P0: met; moved verbatim to HISTORY `[DOC r65]`.
- P1: met; moved verbatim to HISTORY `[DOC r73]`.
- P2: every endpoint green at [integration, stub] (the integration suite stands in for a P2 review); a copy of the real
  V2 database migrated losslessly; one live extraction through HTTP recorded.
- P3: the full [browser-e2e, stub] suite green on the built SPA, including the one-call test; [browser-e2e, live] on 5
  items; the owner's [manual] review; HTTP-path scores equal service-path scores within noise; V2 runtime removed.
- P4: installed on the target; runbook and IT fact sheet; backup and restore drilled; S-33 findings handled; pilot with
  audit; go or no-go recorded. P5: `main` carries V3; RunPod resources deleted; README current.

Outlines of later steps (non-binding until each gets a full spec in its spec round):
- S-13: 10–15 new items photographed by staff (I-35), the abstract pages in each thesis's own language (at most two;
  field-contract@v1); ground truth per field-contract@v2; stored in the gitignored
  `eval/holdout/` (R-10, I-13); optional PP-OCRv5 baseline (I-19). This outline is the owner checklist; Claude Code
  records the results in §3.1 and its `[DOC rN]` entry.
- S-16: stays Dropped (owner, 2026-12-26, decision 3 of `[DOC r61]`); its outline: moved verbatim to HISTORY `[DOC r61]`
  (CLAUDE.md §5 item 12).
- S-23: save with the field contract's required fields (§2; a required field the item does not print saved empty only
  after the reviewer's explicit "not printed", Q7 (a) of `[DOC r28]`; a language choice required, Q8 (a)); `supervisors` stored as a list and `keywords` (V2's rows read as stored, I-46); edit = same
  record, version bump and revision row [integration]; CSV: V2's columns plus keywords, the supervisors' layout and
  no classification column (Q9 (a)), per I-10, V2-shaped rows still matching V2's export test vectors [unit]; duplicates;
  correction telemetry [unit]; the timing events, their route (§4.9) and table (§4.8), which only the pilot reads (owner, 2026-12-29); the
  duplicate search on long titles (I-67); the CSV gives each value exactly, a leading `=`, `+`, `-` or
  `@` too (owner, 2026-12-27, decision 5 of `[DOC r65]`; I-79).
- S-24: deployment decision record with IT, addressing key custody, capture path, HTTPS and clipboard, accounts (one
  or several, with where the tool runs: I-95), backups, updates, licences and approvals (§4.16); V2's account or a new one (I-96); if the
  tool moves to a server, how long the images are kept there, and where, decided again (D-21; owner, 2026-12-29), and what an upload
  then needs: from the phone's own browser, over HTTPS, a sender who trickles (decision 3 of `[DOC r79]`); how much memory the PCs have, against what a
  photo needs, and what a person is told when there is too little (I-97, I-98).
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
  field-contract@v1), CSV download with a note for Excel users (I-79) [browser-e2e, stub]; Excel opens the CSV [manual];
  operator health and usage view with the weekly per-field correction report (§3.6), and what it shows, from S-22 (decision 2 of
  `[DOC r88]`): the usage page, the key's expiry, the last provider result in readiness, the provider check (§4.9 to §4.11).
- S-30: eval through the HTTP API equals the service path within noise [eval, live]; holdout check if not done at S-15;
  5-item live browser run with p50/p95 [browser-e2e, live]; drift canary script; owner review [manual].
- S-31: V2 runtime files deleted from `v3` (the §4.2 list, including the pod-era root scripts: NC-26, V2 review L2);
  README rewritten for the owner and IT; CI green [static].
- S-32: install on the target from clean (a DATA_DIR on a mapped network drive refused, I-93; no console window that can hold it up, I-94); restart recovery; backup and
  restore drill; one-page runbook, which says that a library.db moved back by hand keeps its logins (CLAUDE_V3_BUILT §4.8; owner,
  2026-12-28, decision 2 of `[DOC r76]`); IT fact sheet
  generated from §4, which names as a known limit that a browser sends the login's cookie to every port of 127.0.0.1 (CLAUDE_V3_BUILT §4.10;
  owner, 2026-12-28, decision 2 of `[DOC r77]`) [manual], [browser-e2e, live].
- S-33: a fresh, read-only Opus review of code, docs and the running app; findings become I-rows.
- S-34: 1–2 librarians for at least one day; items per hour, hands-on minutes, edit burden in the field, failure codes;
  the audit sample (I-21); go or no-go [manual] (pilot telemetry and audit).
- S-35: merge or reset `main` to V3 per the owner; delete RunPod resources; decide on real data in git history.
- S-40: the winner of S-15 against its twin: Opus 5.5 at effort low for both parts (D-36) against Opus 5.6 at effort low,
  the same 15 items, prompts v1, schemas v1 and metrics (I-61); later, before S-30 (owner, 2026-12-27, decision 1 of `[DOC r65]`).
  A build round without a call first: the output cap (I-64; owner, Q2 (a) there), the price rows, the stop reason
  `schema_enforcement_failed` in the classifier (§4.6), the metrics' next version (§3.2, the apostrophe), and S-17's group A
  (I-72, I-80, I-84 to I-89), in two rounds, all before any paid call (owner, 2026-12-27, decision 2 of `[DOC r65]`). Its spec settles
  Opus 5.6's 30-day data retention (§4.10, I-09), a live check, the budget and its credit cycle (I-39), the rule that
  decides and what of S-15's blind sitting it needs (`[S-15 RECORD]`, `[DOC r61]`); then the paid run [eval, live]. Another
  model id is adopted by numbers only (R-21), by the owner.

## §7 Open-issue register

Owner queue, in order: the r89 commit (S-22's round 2), both CI jobs green on it · then S-22's live reading by the steps in round 2's report, before the credit expires on
2027-01-03 06:29 UTC if it can be (§9; I-39) · a code of its own for a photo's file that is lost (Q1 of `[DOC r89]`), before S-22's round 3 ·
now that P1 has ended, the doc copies in the claude.ai Project replaced (§0) · I-10 and I-46 before S-23 · at S-24: whether V3 starts on V2's database with
the one account it holds, which is not in the owner's name, or with a new account (I-96) · later, before S-30:
S-40, Opus 5.6 against S-15's pick, its repairs first (I-61, I-64), and the holdout with I-19, until which D-36 stays provisional
(I-35) · kept in view (owner, decision 7 of `[DOC r60]`): the change since November in what the same models return (I-28);
Anthropic's deprecations page and release notes for claude-opus-5-5 (§3.6); the Console's usage page may be opened (I-39) · S-06's
open items (the network test, possibly run remotely by a colleague; IT only after the library approves the prototype; item 6's
question on Midad's hamza search) · I-53's meeting with the library · I-03 and I-40 before S-34 · the rest when their step is Next.

Types: question (owner decision), risk, bug, debt. Severity: H = before daily staff use; M = next round; L = tidy.
Closed issues move to HISTORY as `[I-xx CLOSED]`.
I-65 to I-90 are the findings of `[S-17 FINDINGS]` (F1 to F27), shortened at r65: the evidence, and what happens if nobody repairs one, stand
in the rows as they were, HISTORY `[DOC r65]`. A: before S-40's paid run; B: before librarians use the app; C: later.

| ID | Type | Sev | Summary | Next action | Blocks |
|---|---|---|---|---|---|
| I-03 | question | H | Anthropic account: development runs on the owner's Max-plan credit (S-03 done; limits in §4.6). Open: who owns and pays for production (pilot vs production; likely a university-owned Console organization, I-40); prod workspace, limits, alerts (recipient kept outside the repo) and key lifetime; a cost bar before the pilot (cost is report-only until then, §3.4); whether the program gets a monthly budget of its own, which S-22 left out (owner, 2026-12-30, decision 1 of `[DOC r88]`; about 150 lines by estimate) | owner, before S-34 | S-34 |
| I-09 | question | M | Review and wait UX: processing-location wording (photos sent to Anthropic; retention as in §4.10); a manual-entry path when extraction fails; scope of review flags; real stages on the waiting screen (progressive delivery is decided, §4.13) | owner | S-27, S-28 |
| I-10 | question | M | Records: V2's 13 CSV columns plus keywords (field-contract@v1), the supervisors' layout (one column, or one per name as Midad has a field per supervisor) and no classification column now (Q9 (a) of `[DOC r28]`, I-53); export-all; the exact Arabic headers and how they match Midad's columns (export-format data in the backend: owner, 2026-10-24, `[I-44 CLOSED]`); re-measure the 0.90 duplicate threshold on V3 data | owner | S-23 |
| I-11 | question | H | Pilot acceptance numbers (hands-on minutes per item, items per day, p95, floors) and the pilot-minimum list (§1.4) | owner, using S-06 timings | S-25 |
| I-12 | question | H | Deployment model; how photos get from the phone to the tool and whose phones are used (personal or library-owned); IT and data-protection approvals; the named operator | owner with IT | S-24 |
| I-13 | question | M | Real thesis data in git: purge the history (eval photos, an old test cover) before sharing the repo with IT, or accept; may new raw eval outputs and the holdout be committed; HISTORY's ledger row K-73 prints two of item01's college names (ds@v1's and the cover's), which HISTORY's append-only rule keeps (Q15 (a) of `[DOC r42]`), and ds@v2's page headers, committed as printed, hold the ID-like numbers of 5 pages, as ds@v1's references do (Q13 (a) of `[DOC r42]`) | owner | S-32, S-35 |
| I-14 | question | L | Midad: does it import MARC21 or CSV; port the disabled automation scaffold later or not; if it is ported, port 6ca4c4f (the V2 Step 5 fix; on `main`, not in `v2-final`) with it (I-01, 2026-10-16) | ask the Midad administrator (S-06) | — |
| I-15 | question | M | IP arrangement before accepting university hosting, money or staff time; SAIP filing on the pilot-ready V3; licence inventory (GPL wheels) | owner | S-32 |
| I-17 | question | L | Visuals: self-host the Aref Ruqaa wordmark font; fix the faint secondary-text contrast; de-decoration | owner | S-25 |
| I-18 | question | L | Parked ideas: batch or queue UI; RAG search; server sync; born-digital PDF lookup, the owner's Option B (owner, 2026-10-19 and 2026-10-23); the owner's wider aim, books and other Saudi libraries (2026-10-29); nothing is built now (D-29); in full: HISTORY `[DOC r65]` | after the pilot | — |
| I-19 | question | H | RunPod: the pod is stopped (owner, 2026-10-16); the volume stays until the holdout decision: delete it once it is decided whether PP-OCRv5 should transcribe the holdout for a V2 baseline (S-13) | owner, with I-35 | — |
| I-20 | question | H | Operations: named operator; alert mailbox; drift canary schedule and where it runs; runbook owner | owner | S-34 |
| I-21 | question | M | Pilot audit: who re-checks which sample of approved records against the photos, which stay for 30 days after the save (D-21) | owner | S-34 |
| I-22 | risk | H | Claude's abstract transcription falls below the V2 bar (dropped or rewritten lines), with no in-plan fallback; the numbers before S-15: HISTORY `[DOC r65]`; S-15's decision runs on ds@v2.1 (`[DOC r59]`): all six abstract setups pass G-A, 99.87% to 99.98% against its bar of 94.34%, the lowest page-run 96.9%, the longest deletion run 4 words, none translated, summarised or looped | S-15's gates, passed; S-30's holdout, then the D-30 exit path | — |
| I-23 | risk | H | A broken or too-small ruler picks the wrong model, or prompts overfit the 15 items. Seen in S-15: the 15 items cannot tell the two models apart (D-36) | proofread ds@v2, adjudication, 3 runs, noise margin, frozen prompts, holdout | — |
| I-24 | risk | H | V3 never leaves the owner's Mac: deployment undecided; IT and data-protection approvals slow; university IT does not currently work with Claude or AI and is approached only after the library approves V3 as a complete prototype, possibly towards a local AI or an AI IT already runs (owner, 2026-11-07; D-26's order and D-30's trigger, `[DOC r27]`) | S-06's open items; S-24's spec round decides D-26's order against this context (Q14 (a) of `[DOC r28]`) | — |
| I-25 | risk | H | The throughput goal is missed because of photo transfer, abstract proofreading, the pastes into Midad (eight fields and one more per supervisor, field-contract@v1) and the classification typed by hand (I-53) | S-06 timings, I-11, timing telemetry | — |
| I-26 | risk | H | Plausible-looking model errors pass review and reach Midad | large source photos, flags, correction telemetry, pilot audit | — |
| I-27 | risk | M | The campus network, a proxy or TLS inspection blocks the backend's calls to api.anthropic.com even when a browser gets through, or cuts long requests (V2's pod proxy cut them at about 120 s) | S-06 item 1; proxy setting; typed PROVIDER_UNREACHABLE | — |
| I-28 | risk | M | Model behaviour changes under the same id through serving changes (the weights are pinned; the router, safety classifiers and sampling can change), or a retirement forces a change (at least 60 days' notice). A change seen, after the fact, between S-37 (2026-11-17) and S-15 (2026-12-24) with the same abstract prompt, the same sent images and the same model ids (`[DOC r59]`); whether serving or chance did it is unknown; its numbers: HISTORY `[DOC r65]` | fingerprints, drift canary, correction telemetry | — |
| I-29 | risk | H | Nobody operates the tool: billing, key expiry, deprecation mail, restarts, backups | I-20; health view; runbook | — |
| I-30 | risk | H | Scope creep delays the measurement and the pilot | D-29; phase gates; §1.4 and §1.5 | — |
| I-31 | risk | M | Tests pass on stubs while live fails; AI-written code drifts unseen | R-28 live smoke; E2E on the built SPA; CI; reviews S-17 and S-33 | — |
| I-32 | risk | M | Continuity: personal account and plan credit (I-40), IP entanglement, GPL wheels in a bundle, bus factor of one | I-03, I-15, runbook | — |
| I-34 | debt | L | V2 is frozen with known defects (double extraction on interaction, traceback on a corrupt upload, false "local processing" copy, missing edit path); V3 requirements cover them; V2 is not fixed unless I-01 says so | none unless V2 is demoed | — |
| I-35 | question | H | Holdout: size (proposed 10–15 items), who photographs it on which phones, and whether the library must approve the staff time; the dev set has only 3 books (owner, 2026-10-29), so the holdout should add books (the owner's wider aim, I-18). Not collected now (owner, 2026-12-24, decision 13 of `[DOC r55]`): S-15's decision stays provisional until S-30's check (§3.4) | owner, before S-30 | S-13 |
| I-38 | debt | L | The V2 venv's console scripts (`venv/bin/pytest`, `venv/bin/streamlit`) still name the repo's old location in their first line since the move of 2026-10-16 and fail with "bad interpreter"; run V2 tools as `venv/bin/python -m <module>` (S-05 runs V2's suite this way) | none unless V2 is run | — |
| I-39 | risk | M | The dev budget is the owner's plan credit: $100 per billing cycle, expiring at the cycle's end with no rollover, while the Console's spend counters reset on the 1st (UTC); a paid run that crosses the expiry or a limit stops mid-run (requests stop; nothing is charged). The key in use, scoped to the same workspace, expires 2027-03-31 and passed the live check twice (the owner, 2026-12-23, `[DOC r54]`). Of the money: the credit now (owner, 2026-12-22 and 2026-12-23, `[DOC r51]`, `[DOC r54]`): $100.00, expiring 2027-01-03 06:29 UTC, no payment method; what was spent of it, by calculation, and the older keys: HISTORY `[DOC r65]` | each paid run inside one cycle; the §3.4 Console check before every paid run; the owner renews the key in use before 2027-03-31 | — |
| I-40 | risk | H | The API credit belongs to the owner's personal Max plan and one linked Console organization (only support can change the link): if the plan lapses or the owner leaves, new credits stop; it cannot fund production or a university deployment | I-03 names a production payer and organization before S-34; switching is a new key plus a live smoke, no code change | S-34 |
| I-46 | question | L | V2's database holds `language` values V3 never writes: `mixed` on 1 final_json row (2 extracted_json rows), and `arabic` on 2 final_json rows (3 extracted) whose titles are in Latin script (V2's model judgment before its Step 19, K-41); field-contract@v1 adds more such values: a one-text `supervisor` (V3 writes the list `supervisors`), titles holding the parallel line, names holding ranks; R-17 keeps stored values, so the records list, the edit screen and the CSV need a rule for showing and editing them (counts from a deleted copy, `[DOC r8]`) | owner, at the S-23 spec round | S-23 |
| I-53 | question | M | Classification: Midad's classification field must be filled (owner, 2026-11-07); its production is deferred and not designed (no derivation rule, algorithm or prompt; S-11 does not extract it). The scheme for Arabic and English records is unknown: the owner said English records use "MARC 21", which is a record format (its bibliographic format holds a Dewey number in field 082 and an LC call number in field 050; Library of Congress pages, read 2026-11-13), so the scheme itself, likely Dewey or LC, must be confirmed. Owner answers (Q9 (a), Q10 (a) of `[DOC r28]`): no classification field or CSV column now, and not required until the scheme is known | a meeting with the library to learn the scheme for Arabic and English records (owner) | — |
| I-58 | risk | M | ds@v2's references come from two Claude models, one of them Opus 5.5, an S-15 candidate (the ds@v2 method of `[DOC r41]`): a misreading both drafts share becomes the reference, which favours Opus over Sonnet in S-15 and lowers V2's bar where print is ambiguous (what S-37's run showed of it: HISTORY `[DOC r61]`) | S-15's blind sitting checked it (2026-12-26; how: HISTORY `[DOC r65]`). What stays of the risk is an error that both drafts share | — |
| I-61 | question | M | Sonnet 5.6 and Opus 5.6 came out on 2026-12-21 at the 5.5 models' prices (`[DOC r51]`), which fired D-31's trigger. The comparison is S-40's: a step of its own, later and before S-30 (owner, 2026-12-27, decision 1 of `[DOC r65]`, in place of Q1 (a) of `[DOC r61]`); what its spec settles: its outline (§6); this row as it stood: HISTORY `[DOC r61]`, `[DOC r65]` | S-40: the winner against its 5.6 twin (owner, 2026-12-24, decision 13 of `[DOC r55]`), Opus 5.5 against Opus 5.6, both at effort low for both parts (D-36), same items, prompts and metrics; another model id is adopted by numbers only (R-21) | S-30, S-34 |
| I-64 | bug | M | The evaluation sends its own output cap: `MAX_TOKENS` 16,000 in evals/runner.py, set when the attempt timeout was derived from it (decision 20 of `[DOC r4]`), and scripts/smoke.py has the same, while the app has sent 4,000 since `[DOC r60]` (D-36). That is an eval-only value (R-22). What it changes: HISTORY `[DOC r73]` | before the measuring tools' next paid run, in S-40's first build round, which makes no call (owner, 2026-12-26 and 2026-12-27, Q2 (a) of `[DOC r61]`, decisions 2 and 7 of `[DOC r65]`): both take settings.toml's cap, a test failing first (R-28). The plan id holds the cap, so the fix must keep a finished plan refused: its id changes, and the dry run would offer it as new | S-40's paid run |
| I-67 | bug | M | Python's `SequenceMatcher` ignores frequent letters in texts of 200 characters or more, so a long title with a few misread letters falls far under 0.90 and a real duplicate gets no warning (F3; records/duplicates.py:127, 143). | B: S-23, before I-10 measures 0.90 again. | S-23 |
| I-72 | debt | M | No test notices the loss of five protections of the key: redirects refused, the longer of two secrets hidden first, a logged stack redacted, the key search in the live check and in the smoke (F8). | A: five tests; S-40 changes the smoke and uses the key next. | S-40's paid run |
| I-74 | debt | L | No test notices three faults in values: a language decided by the department alone, presentation forms in duplicates, "sent" and "failed" swapped in the CSV (F10). A rank missing from the labels has its test since `[DOC r88]`, the three in images since `[DOC r79]` | C: each with the step that next touches its module (S-22, S-23). | — |
| I-79 | debt | L | A value that starts with `=`, `+`, `-` or `@` goes into the CSV as it is, and Excel reads it as a formula (F15; records/export_csv.py:87-100). V2 did the same; R-17 wants the value unchanged | B: the value stays exact, and Excel users get a note (owner, 2026-12-27, decision 5 of `[DOC r65]`): S-23; the note by the export button: S-29. | — |
| I-80 | bug | L | When the live check or the smoke stops on an error, the lines and the cost of the calls already paid are lost (F16; live_check.py:177-179, smoke.py:256-258) | A: S-40 runs a live check. | S-40's paid run |
| I-81 | debt | L | One comment describes an earlier state (F17): scripts/__init__.py; the two in extraction/ are corrected (`[DOC r88]`), the two in images/ too (`[DOC r79]`) | C: with the next step that opens the file. | — |
| I-84 | bug | M | `longest_deletion_run` follows one of several equally good alignments, so a dropped line can read shorter than it is and G-A's check on 8 words in a row stays silent: 37 of 809 cuts of 8 words unseen (F21; evals/scoring.py:240-273). | A: in the metrics' next version (§3.2), the stored runs scored again. | S-40's paid run |
| I-85 | debt | M | No test notices four faults in the deciding rules: the second time measurement used after a pass, a critical error beside a lost part, G-M's bar from V2's strict matches, the margin as 5% of the higher burden (F22). | A: four tests, `probe_missed.py` of `[DOC r63]` gives the cases. | S-40's paid run |
| I-86 | debt | L | No test notices three more: either draft's reading ignored, an older run without a newer field, an outage that hides a refused key or an empty balance (F23). | A, with I-85. | S-40's paid run |
| I-87 | bug | M | The blind run, the $40 cap, the cap over a step's runs together and the second measurement hang on the name "S-15" (F24; evals/named.py:87-88, costs.py:22, run.py:354). With `--step S-40` the run shows each result at once, has $10 and no common cap, and refuses the second measurement. The plan id does not hold the step's name | A: each a setting of the plan, not of a name. | S-40's paid run |
| I-88 | bug | L | run.json lacks parts of the fingerprint that §3.5 and §8 promise: the timeouts, the JPEG quality, the crop's margin, the long edge, the base URL and the code's commit (F25; evals/run.py:259-289) | A: a few more keys, needed to compare S-40 with S-15. | S-40's paid run |
| I-89 | debt | L | Two comments in evals/runner.py (11, 45) still name ds@v1; the runs read ds@v2.1 (F26) | A, with I-64 in the same file. | — |
| I-90 | debt | L | One sentence of the docs says more than the code does (T6 of `[S-17 FINDINGS]`); T2 and T3 are true since S-22 round 1 (`[DOC r88]`); the other five, T1, T4, T5, T7 and T8, are corrected (owner, 2026-12-27, decision 6 of `[DOC r65]`) | C: it becomes true with I-88. | — |
| I-93 | risk | M | SQLite's WAL needs every program on one machine (§4.8), and a DATA_DIR on a network share can damage the database. Since S-18's round 2 a path that names its server (`\\server\...`) is refused; a mapped drive letter, or a link or mount that leads to a share, still looks like a local disk and is accepted | S-32: the installer asks the system what kind of drive it is and refuses a network one (owner, 2026-12-27, decision 4 of `[DOC r68]`) | — |
| I-94 | risk | M | The program writes each log line to its console from its event loop. While that console takes no text, the whole program stands still at its next line, /api/health too, and goes on when the console does; nothing is lost. Seen on the Mac, with Ctrl-S in a terminal and with a pipe that nobody read (`[DOC r72]`). In Windows' classic console a click into the window stops the output by design (microsoft/terminal, issue 34); this program in such a window: not tried | S-32: on Windows it runs without a console window, or its console lines go through a thread of their own | — |
| I-95 | question | M | Several accounts. V3 starts with one, the owner's (owner, 2026-12-28, decision 1 of `[DOC r74]`). Taken out of S-19 and waiting here: adding, listing, closing and reopening accounts; names that differ by capitals alone; a last admin who cannot be closed; how one account becomes several (Q1 of `[DOC r73]`: by itself, or by a setting, as §4.1 and §4.10 have it). Ready for it: `user_id`, `role` and `disabled_at` in the tables (§4.8), logins and wrong tries kept by account and by name. Waiting here too, from S-20 (owner, 2026-12-29, decision 3 of `[DOC r79]`): whose items and photos a person sees, and a limit on how many uploads wait or on one person's; from S-21 (owner, 2026-12-30, decision 2 of `[DOC r84]`): the caps for each user, 2 jobs at once and 60 an hour, and whose job a person sees; from S-22 (owner, 2026-12-30, decision 2 of `[DOC r88]`): the check that an admin asks for an admin's page | S-24 decides it together with where the tool runs (owner, 2026-12-28, decision 1 of `[DOC r76]`; §4.16: one account per PC, or a central server with several); if several, a small step of its own builds it before S-32 | S-32 |
| I-96 | question | M | V2's database holds one account, and it is not in the owner's name. V3 takes such a database over with that account as its admin and the owner of its 9 records (CLAUDE_V3_BUILT §4.8). The shown name can be changed (§4.9), the login name cannot, and the first setup is open only while there is no account (§4.10) | S-24 (owner, 2026-12-29, decision 2 of `[DOC r78]`): V3 starts on V2's database with that account, or with a new one; with a new one, what becomes of V2's 9 records | S-32 |
| I-97 | question | M | A photo inside both limits (25 MB and 64 megapixels) can need much more memory than the 680 MiB of `[DOC r79]`. As phones make them it is 573 to 645 MiB alone and at most 767 with others and password checks; a kind that no camera makes needs up to 1,396 alone and 1,681 with others: WebP, and pictures with transparency (the table in `[DOC r81]`). Each needs it for 1 to 2 s. Owner (2026-12-30, decision 1 of `[DOC r82]`): (a), nothing is built for now, since librarians photograph with phones | S-24, where the PCs' memory is known: these numbers against it; option (b) of `[DOC r81]` stays open there (transparency flattened in strips, about 8 lines in images/decode.py: PNG 673, HEIC 790 and WebP 1,078 MiB alone) | S-32 |
| I-98 | risk | M | A photo that cannot be made ready for lack of memory is told by two codes. JPEG as cameras make it, and PNG: INTERNAL. HEIC and WebP: INTERNAL when a little is missing, but IMAGE_UNREADABLE when about half of it or more is, and that blames a good photo (R-14). Nothing is stored either way, and the next photo works. Acted out on the Mac (`[DOC r82]`); a real PC that is short of memory: not tried | S-24, with I-97 (owner, 2026-12-30, decision 1 of `[DOC r83]`): a code of its own, a few lines in images/decode.py and the code table; before S-27 writes the Arabic copy | S-27 |
| I-99 | debt | M | A reading that was cancelled or passed its limit lost what was already read: extraction/service.py handed its answers over only when every call had ended, and provider/adapter.py a call's attempts only when that call had. Since S-22 round 1 each part and each attempt is told the moment it is final (`[DOC r88]`), and since round 2 each is stored at once, after a cancel, the limit and the program's end too (`[DOC r89]`; both with a stub) | S-22: its live reading is the evidence (owner, 2026-12-30, decision 6 of `[DOC r84]`) | S-22 |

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
- Single-flight: at most one running job per item. Idempotency key: a client id that makes a repeated request return the
  same job or record.
- Sonnet, Opus, Haiku, Fable: the four model ids of §4.15. Effort: `output_config.effort`. Thinking mode: the `thinking`
  setting (adaptive; Sonnet's `between_tools`). Visual tokens: ⌈w/28⌉ × ⌈h/28⌉ per image. Setup and configuration
  (§3.4). Indicative evaluation: the S-04 smoke and the S-37 full run on ds@v1.
- Current truth vs target: built, measured or proved (CLAUDE_V3_BUILT.md) vs planned (CLAUDE_V3 §3, §4). "V2 Step N" vs "S-NN": V2 roadmap vs V3 steps.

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
   the language of a title that carries an English line; whether Midad's search matches «إدارة» with «ادارة», and if
   not, the library's data-entry rule for hamza (decision 4 of `[DOC r49]`, owner, 2026-12-22); screenshot the
   cataloguing form in field order.
7. Library PCs: browser versions (`edge://version`, `chrome://version`); which Windows version they run (Python 3.14
   supports Windows 10 and newer, docs.python.org, read 2026-11-13; Q13 (a) of `[DOC r28]`); screen resolution; whether a
   saved file survives a reboot; whether staff may run local programs or servers.
8. Ownership: who would pay for production use; ask the KKU IP office for a written note before accepting university
   hosting, money or staff time.
Done when: answers, or "asked, waiting", are given to the planning chat; Claude Code records facts in §1.2 and §4.16
(people by role, never by name: R-10) and questions in their I-rows at its next doc edit.

### S-22 — Extraction API: idempotency, partial retry, attempt log
Type: build · Phase: P2 · Branch: v3-step-22-extraction-api · Depends on: S-20, S-21, S-15 · Decision output: §4.6's cost guards, §4.7's second reading, the home of §4.9's usage page: decided (decisions 1 to 3 of
  `[DOC r88]`)

Goal: the program reads a thesis for the first time. One click reads its photos once; each part is there as soon as it is read; what failed says why and can be read again without
paying for the rest; every call is written down with its price. No screen yet (S-27).
Why now:
- Observed: all around a reading is built (photos S-20, jobs S-21, Claude's calls S-10 and S-11), and nothing joins them: no address starts one.
- Observed (2026-12-30, the program's own database, synthetic): a job begins today for an item that was given up; and a reading does not count as a change of its item, so its photos' 30 days run on.
- Observed (the same day, loopback, no call): when Claude keeps silent past the limit, a TLS failure is recorded, and a librarian would be told that the network is down (I-63).
- Observed (`[DOC r83]`): a cancel, or the limit, throws away what was already read and paid for (I-99).
- By calculation (settings.toml's prices): an item with all four photos takes three calls and costs about $0.14, as S-15 and S-37 measured such calls; $0.68 at most, each call tried twice
  and writing to its cap of 4,000 tokens, each photo at the size limit.
What it builds, for one user on one PC (decision 1 of `[DOC r87]`): each part of the outline and of §4.6 to §4.11 as it was, with what a librarian sees go wrong without it. The owner answered Q1 to Q5 of `[DOC r87]`
  with (a), and accepted the five choices named there (decisions 1 to 6 of `[DOC r88]`):

| Part | Without it, a librarian sees | Here |
|---|---|---|
| the address that starts a reading | nothing can be read | build |
| the photos handed over by their places | page 2 of the abstract stands before page 1 | build |
| ITEM_INCOMPLETE before the start | a wait and a price, then an empty title | build |
| the item's state, looked at in the write that begins the reading (S-21) | an item given up at that instant is read and paid for | build |
| one reading for an item | a double click is paid twice | built in S-21; its refusals get their answers here |
| a key for each click | a click whose answer was lost is sent again after the reading, and is paid for twice | build |
| a fingerprint of the request beside the key | nothing: a start has no body (Q3), and the key is kept with its item | drop (Q3) |
| each part and each attempt handed over when it is final (I-99) | the title waits for the slowest page, and a cancel loses what was read | build |
| partial retry: a second reading takes over what is good | page 2 failed, and the whole item is waited for and paid for again | build, without a choice of `components` (Q3) |
| each part knows its photos (new) | a blurred photo is replaced, and the old one's title stays beside the new one without a word | build |
| the attempt log | a reading fails, and nobody can say why, or what it cost | build |
| a reading counts as a change of its item (S-21) | an item read on day 29 loses its photos on day 30 | build |
| the item's state `extracted` (S-21) | nothing; with it no bad photo could be replaced after the first reading, since only a draft takes photos | drop: a draft until it is saved |
| the settings' fingerprint on the job | nothing: each attempt's row names its model, effort, prompt and schema | drop |
| the program's own monthly budget | nothing: the Console's limits and the credit stop the calls, and that has its code (PROVIDER_QUOTA_EXHAUSTED) | move to I-03 (Q1) |
| the cost ceiling of a job | nothing: a job cannot make more than six attempts, $0.68 at most | drop (Q1) |
| the usage page | nothing: no screen shows it before S-29, and its numbers are kept from the first call on | move to S-29 (Q2) |
| the check that an admin asks | nothing: there is one account, and it is the admin | move to I-95 (Q2) |
| the key's expiry, the last result in readiness, the provider check | one morning every reading fails; but no screen could warn before S-29, and the key lasts until 2027-03-31 | move to S-29 (Q2) |
| the fault scenarios | a failure without a word, or with the wrong one | build, as tests |
| I-63, a silence told as a TLS failure | "the network is down" when Claude was only slow | build |
| I-65, a damaged answer without a code | "a fault of this program", and the other parts are gone | build |
| I-66, an unknown price counted as 0 | nothing; the owner sees too low a cost when the network is bad | build: the attempt log rests on it |
| I-68, calendar marks that are dropped | a year without its calendar, and no flag | build |
| I-69, a title written onto a name | «د.محمد» without a warning | build |
| I-70, a page with keywords alone | an abstract that Claude read has to be typed | build |
| I-73, three faults that no test notices | nothing today; after a later edit a wrong word, or none | build: three tests |
| I-75, a second try that D-34 rules out | a longer wait, and it is paid for | build: the code follows D-34 |

Decided (binding: R-10, R-11, R-14 to R-19, R-21 to R-25, R-27 to R-32; D-13, D-18, D-19, D-21, D-23, D-34, D-36; §2, §4.3 to §4.12):
- Claude gets S-15's requests byte for byte (model, effort, cap, prompts v1, schemas v1), and the evaluation goes on calling the same service (R-22).
- The repairs come first, in round 1, before anything can start a paid call. Each begins with a test that fails (R-28).
- I-68 (decision 3 of `[DOC r65]`): H, G and the words «هجري» and «ميلادي», feminine too, are kept beside today's marks, also behind a no-break space or a direction mark.
- I-70 (decision 4 of `[DOC r65]`): such a page is good, its keywords are entered, and it is flagged. When no page has a text, the abstract is still missing and says so.
- One changed value of a stored run would make field-contract@v3 (§2): the owner sees it first.
- A start is refused, with no call made and nothing begun: ITEM_INCOMPLETE; ITEM_CLOSED; EXTRACTION_IN_PROGRESS, with the running job's number; JOBS_LIMIT_REACHED; a photo's file in use or gone; no key (PROVIDER_AUTH).
- The attempt log has a row for each attempt, a cancelled one too: what, when, how long, outcome and code, Claude's ids, tokens, and the price or that nobody knows it. Never a photo, a text, a name or a key (MF-26).
- A failed part never takes another with it (K-162); RESULT_ALL_NULL is never a silent success (K-174).
- Paid calls (decision 2 of `[DOC r87]`). The measuring tools make none before S-40's repairs. No test, no CI job and not Claude Code makes one: tests use a made-up key and answers made up on this machine. The first
  is the live reading, which the owner starts by hand (R-19; Q4): after round 2, once both CI jobs are green on its commit.
  - One item with four photos (item12 of the evaluation set has them), one click: three calls, about $0.14, $0.68 at most.
  - First the owner sees in the Console a credit of at least $1.40, twice that most, not expired; as much room under the workspace's limit; a key that lasts 14 days more. DATA_DIR is a new, empty folder, never the
    real one.
  - Then the owner pastes the lines of round 2's report, compares the answer with the photos, and reports the end, the times and the prices, never a text (R-10).
  - If it ends otherwise than succeeded: the code and the `ref`, and no second paid reading without the owner's word.
  - After 2027-01-03 06:29 UTC, without a new credit, Claude refuses each call, nothing is charged (I-39), and the program says PROVIDER_QUOTA_EXHAUSTED. The reading then waits for the next credit; round 3 goes on;
    the PR waits (R-28).
- Every new test keeps to what S-18 to S-21 taught (decision 3 of `[DOC r87]`): it waits for an event or is told the time, and also runs with slowed threads and under load (decision 3 of `[DOC r68]`); a photo's bytes
  or a page's text in `parametrize` have an `id` (`[DOC r75]`); who sets a loop's clock takes `threads_that_pause` (`[DOC r80]`); places in the log are taken as Windows writes them too (`[DOC r85]`), folders with
  `names_folder` (`[I-100 CLOSED]`). What must hold on Windows stands in tests/unit or tests/integration/server, since the Windows job runs no other folder.
- What only the CI jobs can confirm, named again in each round's report. Round 1, both: a silence over real TLS. Round 2: on Linux the order of threads and loop with 20 starts at once; on Windows a photo's file
  really held at a start, a database really held while an attempt's row waits, migration 6's line ends. Round 3, both: the whole program killed in the middle of a call; on Windows how it lets go of its port and
  files. What no job can: Claude's answers and prices (the live reading), whether a cancelled call is billed, a PC that sleeps in a call, a power cut.
- Ledger (A.1), applied: K-33, K-54, K-64, K-141, K-161 to K-163, K-166, K-174, K-175, K-177, K-178, K-181, K-182, NC-32, H1, L6, OD-20, MF-21 to MF-23, MF-26, PM-14. Moved with Q1 and Q2: K-184 (I-03), K-170 and
  MF-27 (S-29). To S-23: MF-31. With the files that are opened: I-74's test on the ranks, I-81's comments; I-75 and I-69 make I-90's T2 and T3 true.
Open for proposal (suggested, non-binding):
- A module libtool/readings/ joins items, jobs, extraction and provider, which go on knowing nothing of each other. Migration 6: a job's key, unique for each account; for each part its photos and the job that read it;
  the table `provider_calls`. The running job's number in a `Location` header.
- A second reading is a job of its own that takes the good parts over in the write that begins it, so the item's newest job always shows the whole item.
Out of scope (home):
- S-23: saving, and what of a reading goes into a record · S-27: the screen, its Arabic copy, that a cancelled reading may still be billed · S-28: the reviewer's own choice of a language, how a part of an older photo
  looks · S-30: that a reading through the address scores like the evaluation · S-40: every repair of the measuring tools, I-64 among them · Not now (§1.5): streaming, a fallback model, a batch screen.
Acceptance criteria:
- AC-1 [unit, integration] (r1) I-63: over real TLS on loopback a silent server is PROVIDER_TIMEOUT, a certificate that nobody trusts stays PROVIDER_UNREACHABLE (`tls`). I-65: a damaged gzip body gets a code and a
  log line, the other parts stay. I-66: the known sum, and how many attempts have no known price. I-75: 502 and 503 are tried once, whatever the body says. I-73: three planted faults, each caught.
- AC-2 [unit] (r1) I-68: each mark kept, no word that only begins like one («مايو»). I-69: the forms of `[S-17 FINDINGS]` flagged, initials not. I-70: a page with keywords alone as page 1, as page 2, and alone.
- AC-3 [eval] (r1) the five stored runs (S-04, S-37, S-14, S-15's two) scored on ds@v2.1 without a call, before and after AC-2: every value, flag and score the same.
- AC-4 [integration] (r1) I-99: the metadata is told while two pages wait, and is still there after a cancel; every attempt is told once, a cancelled one too; the requests are the same bytes as before.
- AC-5 [integration] (r2) migration 6: a new file, V2's, and those of S-18 to S-21 reach the same tables, a backup first; a second start changes nothing. By hand on the Mac: the migration check on a copy of V2's real
  database, every value equal (counts and hashes only).
- AC-6 [integration] (r2) a start by its address: each photo reaches the call of its place, each part is shown while the others wait, `changed_at` moves; each refusal above with its code and `ref`, and no call.
- AC-7 [integration] (r2) 20 starts at once with one key: one job, one call for each part. With 20 keys: one job, and 19 are told its number. A key sent again after the end: the same job, no call. The key of another
  item: IDEMPOTENCY_MISMATCH. An item given up at the same instant: not read, whichever comes first.
- AC-8 [integration] (r2) each outcome of §4.6, one case each, by the address: the part's code, the other parts, the attempts' rows and prices; no text, name or key in a row or in the log.
- AC-9 [integration] (r2) an attempt's row is stored after a cancel, after the limit, and once a held database is free. While a reading waits, a 48-megapixel HEIC is taken in and a password is checked, /api/health
  answers 20 times, the middle one under 200 ms (R-32).
- AC-10 [integration, live] (after r2, the owner) the live reading: three calls, each part shown as it comes, the job succeeded, each attempt with its ids, tokens and price. It is this step's live smoke too (R-28; Q4).
- AC-11 [integration] (r3) a second reading calls only for a part that failed, that is suspect, or whose photo was replaced or added since; the rest is taken over and names the job that read it. With nothing missing:
  refused, no call.
- AC-12 [integration] (r3) the job's answer has the abstract and the keywords of all pages in one piece, only when each page is ok and the language is known; a page in the other language is left out and flagged.
- AC-13 [integration] (r3) the whole program as a second process on a real port, against a pretend Claude on another: killed in the middle of a call and started again, the job is interrupted, its final part is there,
  and a second reading asks only for the rest.
- AC-14 [static] (each round) ruff, format, mypy, pytest, `uv lock --check`, doc lint, scope proof (A.2), the R-12 count; [manual] both CI jobs green.
Evidence to show: each AC's command and result; each repair's failing run first; AC-3's run ids; AC-5's counts and hashes; the live reading's log lines, numbers and codes only; the deliberate breaks, each caught.
Rollback: revert the PR. S-21's program refuses a file with migration 6; its backup from before the upgrade goes back by the restore command. No photo and no record is touched. What was paid stays paid.
Stop conditions: a request to Claude would change by one byte; a stored value or score changes; a package is needed; a column that exists
  would change; a job could make more than six attempts; Windows treats a file, a port or a killed program in another way than S-18 to S-21 found. Never R-12.
Touches: backend/libtool/{readings/ (new), provider/, extraction/ (its Python alone), jobs/, items/, api/, db/ (migration 6), main.py}, evals/costs.py (its list of attempts that cannot be billed moves to the
  provider), eval/runs/ (AC-3's new folders, numbers only), tests (among them a certificate and its key, made up for loopback), the docs. Must not touch: the prompt files, the schemas as sent, images/, auth/,
  scripts/, the datasets, the stored runs, data/, V2's runtime, tools/, backend/.env (never read).
Rounds (R-12; counted lines). The last five build rounds (S-20, S-21) counted 5,124 against 4,080, a quarter more, so the ranges reach further up:

  | Round | What it builds | ACs | Code | Tests | Docs | Estimate |
  |---|---|---|---|---|---|---|
  | 1 | the review's eight repairs, the stored runs scored again, each part and attempt handed over at once; no address, no call | 1 to 4 | 150 | 430 | 150 | about 730 (600 to 1,000) |
  | 2 | migration 6, the start and its refusals, the key, every failure's code, the attempt log | 5 to 9 | 330 | 640 | 160 | about 1,130 (900 to 1,500) |
  | live | the owner's live reading, three calls; round 3 records it | 10 | | | | none |
  | 3 | the second reading, the abstract in one piece, the whole program against a pretend Claude, STATUS In review | 11 to 13 | 150 | 380 | 180 | about 710 (550 to 950) |
  | fix | a red CI job, as after 1 of 3 rounds in S-19 and S-20 and 1 of 2 in S-21, or what the live reading shows | 14 | | | | 80 to 250 each, 0 to 2 of them |

  Between them the owner commits each round, opens the Draft PR after round 1, and merges on green after round 3 and the live reading.
STATUS · written 2026-12-30, extended 2027-01-02 on v3-step-22-extraction-api · round 2 of 3, In progress
Merged: —
Result: a click reads an item by its address (r2): each part is stored and shown when it is final, a click that is sent again is not read again, each failure has its code, and each attempt is in the database with
  its price. Before that (r1) the program learned to tell the truth about a slow Claude, a damaged answer and an unknown price, and kept more of what is printed · no screen (S-27), no paid call made
Evidence: - r1 [unit, integration, eval, static] AC-1 to AC-4 and AC-14, test by test: `[DOC r88]`; on cc8cdf5 both CI jobs green (2,843 and 2,591 passed)
  - r2 [integration] AC-5 in test_database_start.py and test_migration_check.py; by hand on a copy of V2's real database, 9 records and 1 account: every value equal
  - r2 [integration] AC-6, AC-7 30 cases in test_reading_start.py · 29 requests of the 15 items the same bytes and headers as round 1's, by the service and by the address (30,907,023 bytes)
  - r2 [integration] AC-8 21 cases in test_reading_faults.py; 18 texts, names and keys searched for in rows, log and refusals: 0 found · AC-9 11 cases in test_reading_attempts.py
  - r2 [static] AC-14 ruff, format, mypy (281 files), pytest 2,911 passed, `uv lock --check`, doc lint PASS · 24 deliberate breaks, two of them caught only after a test was added for each
Not verified: AC-10 (live), AC-11 to AC-13 (r3); until CI runs on r2, what `[DOC r89]` names for each system; whether Claude bills an attempt that got no answer; a real page with keywords alone
Deviations from spec: none
Scope proof: `git status --short` and untracked files → Touches and docs; untouched: the prompts, the schemas as sent, settings.toml, images/, auth/, scripts/, the datasets, data/, tools/; backend/.env never opened
Current-truth updates: r1 `[DOC r88]`; r2 BUILT §4.3, §4.7 to §4.9, §4.11, §4.12, §4.14; CLAUDE_V3 §4.2, §4.3, §4.7 to §4.9, §4.11, §4.12 · Rules/decisions: none · Follow-ups: closed I-63, I-65,
  I-66, I-68, I-69, I-70, I-73, I-75; I-99 waits for the live reading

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
