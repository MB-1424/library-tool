# CLAUDE_V3.md — Library Tool V3 · Plan of record

Doc set revision: r60 · 2026-12-26 · Now: S-15 (In review) · Next: S-17
Rules: CLAUDE.md (auto-loaded) · Current truth: CLAUDE_V3_BUILT.md · Full records: CLAUDE_V3_HISTORY.md, then CLAUDE_V3_HISTORY_2026Q4.md · Frozen: CLAUDE_V2.md, CLAUDE_V1.md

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
- CLAUDE.md §0's exception for S-01 and S-02 (both Done), moved verbatim at r32 (CLAUDE.md §5 item 12); its R-, § and
  "these docs" references are CLAUDE.md's:
```
Exception: S-01 runs on `v2` under R-01 to R-12, §4 and §6 of these docs, started with the bootstrap opener (CLAUDE_V3 §0), because the V3 docs enter the repo only in S-02. S-01 edits no file (no kickoff reconciliation, STATUS, state change or revision bump; its report is the record); S-02 writes S-01's STATUS from the facts its prompt carries and runs the reconciliation its spec defines in place of §5 item 0.
```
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

Version: field-contract@v2 since r50 (2026-12-22): @v1 with the tatweel rule below (owner, `[DOC r50]`), the rest
unchanged, so a citation of field-contract@v1 elsewhere still binds. @v1 since r27 (2026-11-13): the owner's answers of
2026-10-29 (`[DOC r8]`) and of 2026-11-07,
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
at `v2-final` (HEIC files named .jpg, 9:16, up to 4536×8064 px); abstract pages on items 01–12, none on 13–15; two-page
abstracts on 01, 05, 06, 08, 09, 12 (01, 06, 08, 09 bilingual). A 49th photo, item10's second abstract image
(abstractEN.jpg), was deleted in V2 Step 20 and exists only in git history; it does not return: 48 photos
are kept (Q11 (a) of `[DOC r40]`; `[S-05 FINDINGS]` VC-19).
- Built (the photos as surveyed): CLAUDE_V3_BUILT §3.1; ds@v1's known defects: HISTORY `[DOC r55]`.
- ds@v2 = repaired per field-contract@v2 in S-12 (written on 2026-12-22): defects fixed; title stored in its parts with
  the printed separator;
  `supervisors` as a list; names without titles or ranks; college and department in the template's language;
  `keywords` where printed; abstract references stored per page as header, abstract text and keywords
  (`abstract_pages: [{photo, index, lang, header, text, keywords}]`) for every photographed page in both languages, so
  per-page scores cover all 18 pages while the `abstract` and `keywords` fields come from the template-language pages;
  every value checked by the ds@v2 method of `[DOC r41]`: two blind Claude Code drafts compared with each other and,
  for the metadata, with ds@v1, every disagreement and the open items decided by the owner against the image, 3 random
  abstract pages read in full (who and when recorded; Q9 (a) of `[DOC r42]`); a model output becomes ground truth only
  where a second blind draft (and, for the metadata, ds@v1) agrees with it or the owner decides it. ds@v2 lives in
  eval/ds-v2/itemNN/expected.json, beside ds@v1 (Q6 (a)); `eval/manifest.json` records the dataset version and the
  SHA-256 of every image and `expected.json`; the runner refuses a mismatch.
- Adjudication (pre-registered; the wider rule of Q10 (a), owner, 2026-12-24, decisions 1, 5 and 6 of `[DOC r55]`): after
  the S-15 runs and before any score is computed or shown, the owner checks against the photo, blind, every place where
  most runs of one model agree with each other but not with the reference, whatever V2 reads, and every event that alone
  could fail a setup (the S-15 spec, definition 16); corrections are released as ds@v2's next version, ds@v2.1, since S-14
  needed none (`[DOC r53]`), and every stored run is re-scored without new calls: S-15's gates, selection and tie-break
  read ds@v2.1, ds@v2's results beside them. Where the owner cannot tell at item01's 5 spans, they accept either reading
  there, for both models and V2 alike (decisions 2 and 3 of `[DOC r57]`). Done on 2026-12-26: ds@v2.1 is the dataset's
  current version (`[DOC r59]`). Built: CLAUDE_V3_BUILT §3.1.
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
  words counts, and so does one at a dash or a slash, which the owner's list leaves out. Every metric but
  `field_lenient@v1`, which already read a mark as a space, became @v2 before any baseline was computed; the @v1
  numbers (S-04's and S-37's reports) are never compared with @v2's.
- The decimal mark is one mark (decision 3 of `[DOC r51]`, owner, 2026-12-22): a comma, an Arabic comma (U+060C) and the
  Arabic decimal separator (U+066B) between two digits count as the same mark on both sides of every comparison, once
  punctuation spacing is dropped; stored values and references do not change. Every metric but `field_lenient@v1`, which
  already read the three alike, is @v3 by it; the @v2 numbers (S-12's reports) are never compared with @v3's. Built:
  CLAUDE_V3_BUILT §3.2.
- The shapes of an apostrophe are one mark from the metrics' next version on, never for S-15's decision (decision 3 (a)
  of `[DOC r60]`, owner, 2026-12-26): straight or curly, they count as the same on both sides of every comparison, and
  so do the single quotation marks, which are the same characters; stored values and references do not change. Not built
  yet: the next measure step lists the characters in its spec, builds the version before its run and scores again the
  stored runs that it compares with. Nothing was scored again when this was decided.
- `field_strict@v3`: exact match after L1. `field_lenient@v1`: strict plus field folds (tatweel, dash forms, digit
  script, punctuation, letter case). Both are reported per field.
- `abstract_acc@v3`: accuracy = 1 − CER on L1+L2 text, clamped to [0, 1]; V2's metric code ported unchanged in S-08
  (backend/evals/abstract_metric.py, Levenshtein and 1 − CER in libtool/domain/edit_distance.py; empty-text semantics
  confirmed in S-05). "Pooled" = total edits over total reference characters.
- `longest_deletion_run@v3`: the longest run of consecutive reference words deleted in a word-level Levenshtein
  alignment (substitutions do not count); it detects dropped lines. `word_recall@v3` (diagnostic): share of reference
  word tokens (after L1+L2, a word ending at whitespace or after a mark, as a multiset) present in the output; a single
  character error makes a word "missing", so it is reported against the V2 baseline, never gated on an absolute number.
- `edit_burden@v3` (primary): sum over the eight extracted fields of the field contract (title, author, supervisors,
  year, college, department, abstract, keywords; defined over V2's seven before any run computed it) of
  Levenshtein(L1(expected), L1(actual)) = characters the librarian must change per item; reported in total and split
  into metadata and abstract (keywords, from the abstract calls, with the abstract), and also without L1 as a
  diagnostic (tashkeel still ignored on both sides).
- Critical errors: wrong digits in `year`; a value where the truth is null; a label word, title or rank inside a value.
- Reliability: item-run outcomes by code; retries used. Stability: per-field agreement across repeats; per-item
  abstract spread; for S-15's tie-break one count, the items whose three runs agree on all eight fields as edit_burden@v3
  compares them (the S-15 spec, definition 13). Latency p50/p95 per item and per call. Cost per item; tokens by type.

3.3 Baseline on the same ruler. V2's committed outputs (`eval/item*/actual/ocr.json`, July 2026; PP-OCRv5 abstracts,
which were deterministic) are re-scored on ds@v2: B_abs (pooled); B_abs_ar over the 8 Arabic pages (page 1 of 01, 06,
08 and 09; the single pages of 02, 03, 04 and 10), since V2's joined outputs split back into pages unambiguously
(`[S-05 FINDINGS]` VC-35); B_meta. Caveat: in that July run metadata came back empty on item07 and all null on items 03
and 12, so B_meta uses only the 12 items with valid V2 metadata, B_abs only the 17 pages with a V2 output (all but
item07's page), and candidates are compared on the same subsets: S-15's setups read the template language's 14 pages, so
the 13 pages (6 Arabic) and 12 items that both have, where V2 has 96.3352% and 93.1437% abstract_acc@v3 and 48 of 72
fields (Q2 (a) of `[DOC r53]`). V2 headline, history only: abstract accuracy 94.9%
mean on single-language items (ds@v1, one run, 2026-09-01). V2's outputs transcribe whole pages, while the field contract's
`abstract` is the abstract text alone: the baseline, the candidates and the references are scored per page on the whole
page (header, text and keywords joined, as S-11's abstract calls return them), edit_burden@v3 measuring the `abstract`
field alone, and V2's values are scored as stored, the reference side never applied to an output (Q7 (a) and Q8 (a)
of `[DOC r42]`; I-05). Built: CLAUDE_V3_BUILT §3.3.

3.4 Decision rule (D-31). The shape and the split rule below were decided on 2026-10-19 and 2026-10-23, the numbers and the
tie-break's present order on 2026-12-24, before any S-15 run (owner; `[I-06 CLOSED]`, decisions 1 to 9 of `[DOC r55]` and 5
of `[DOC r56]`). The S-15 spec (§9) holds the definitions, the exact bars, the pre-registration checklist (A.3) and every
deviation from r19's rule.
- A setup is a model with its effort and thinking mode for one component (metadata or abstract); a configuration is a
  metadata setup plus an abstract setup, run k of the one with run k of the other (the S-15 spec, definition 1).
- Indicative first: the S-04 smoke and the S-37 full run measure the D-31 grids on ds@v1, "the beginning, not the
  basis"; after each, only a setup clearly worse on every measure is dropped. They never select the model. The S-04
  `between_tools` arm sat outside the grids and does not join S-37 (AC-9 decision (b) of `[DOC r36]`).
- Prompts v1 and schemas v1 are frozen since S-14 (2026-12-23, `[DOC r54]`), before any decision run: the metadata
  prompt after one measured A/B on both models, which kept the year rule, the abstract prompt and both schemas as S-37
  measured them (decision 4 of `[DOC r51]`, owner, 2026-12-22). A change to any of them is a new version, measured
  again (R-21). Built: CLAUDE_V3_BUILT §4.4.
- Decision runs (S-15): every remaining setup (after S-37 all 11; the metadata call sends the cover whenever the item
  has one, S-15's only variant: C1 (a) and C2 (a) of `[DOC r39]`), 3 runs on all 15 items of ds@v2 with the frozen
  prompts. Item-runs execute in a randomised interleaved order (item × setup × repeat; seed recorded).
- Accounting: model-attributable outcomes (schema_invalid, empty, truncated at `max_tokens`, refused, suspect, a 400
  that rejects an image) count toward G-R. Infrastructure outcomes (timeout, unreachable, any 5xx with 500, 504 and 529
  documented, a 429 with `retry-after`) are reported and the item-run is repeated once; at most 2 item-runs of a setup may
  stay lost, and with more it is run again whole, within the cap (Q6 (a) of `[DOC r53]`). Any other 4xx (a billing, quota
  or configuration code: the spend-limit and credit-balance 400s, 401, 402, 403, 404, 409, 413, a 429 without
  `retry-after`) aborts the run. A run that stops before its plan's end, by an abort, its cap, an outage (two item-runs
  in a row lost) or a crash, is not scored: the same command goes on from what it finished, pays for no finished call
  again, and the run that finishes the plan is scored whole (decision 3 of `[DOC r53]`, owner, 2026-12-23). Before each
  paid run (S-04, S-37 and S-15 included) the owner confirms in the Console that the remaining plan credit and the
  workspace spend-limit headroom are each at least twice the run's expected cost, that the run ends before the credit
  expires (I-39) and that the key expires in more than 14 days; otherwise the run waits for the next credit.
- Gates per configuration, all required (15 items × 3 runs = 45 item-runs):
  - G-R: ≥ 44/45 item-runs succeed within the retry policy; no unhandled exception; no untyped failure.
  - G-A: pooled `abstract_acc@v3` ≥ max(92.0%, B_abs − 2.0 points); Arabic pages ≥ B_abs_ar − 2.0 points. Catastrophic
    page-runs: none translated, summarised or looped; page-runs that are empty while a page exists, below 50% accuracy
    or with `longest_deletion_run@v3` ≥ 8 words (about one line) are allowed at most once per run, counted over all
    abstract page-runs (1 run: ≤ 1; 2 runs: ≤ 2; 3 runs: ≤ 3), and never on the same page in two runs; a page-run with
    several of these counts once (owner, 2026-10-23).
  - G-M: pooled lenient ≥ max(80%, B_meta) on the same subset; wrong-digit years ≤ 1/45 item-runs; invented values
    ≤ 1/45 item-runs.
  - G-L: item wall-clock p95 ≤ 120 s. A failure of G-R or G-L alone is re-measured once before it counts; both runs are
    reported, and a looped page still fails G-A (decision 7 of `[DOC r55]`; the S-15 spec, definition 4).
  - Cost is reported, never gated (G-C became report-only; owner, 2026-10-19): mean cost per item per configuration; a
    cost bar is revisited before the pilot (I-03).
- Selection: among passing one-model configurations (decision 9 of `[DOC r55]`) the lower mean edit burden wins if the gap
  exceeds the noise margin, max(2 × standard error of the paired per-item differences, 5% of the lower burden, 1 character
  an item). Within the margin the tie-break applies in order, a step deciding only from its number on (owner, 2026-12-24,
  decision 5 of `[DOC r56]`: accuracy matters, cost does not): fewer critical errors (2 item-runs of 45); more stable
  across runs (§3.2 stability; 4 items of 15); the lower measured edit burden (any difference); faster (1 second of item
  wall-clock p50); lower cost; lower effort. One model for both components is true of all of them.
  None passes → the tuning round (S-16); a failure traced to prompt text returns once to
  S-14 (new prompt version, full re-run); then the owner applies the exit path recorded before S-15 (D-30). The bar is
  never lowered silently.
- Split: metadata and abstract use different models only if each setup passes its component's gates (G-M for metadata,
  G-A for abstract) and the split configuration beats the best one-model configuration by more than the noise margin.
- The 2-point margin trades a little abstract accuracy for removing V2's whole server failure class; the owner accepted
  it explicitly (Q1 (a) of `[DOC r53]`, 2026-12-24).
- Holdout: scored once with the selected configuration, in S-30, since it is not collected now (decision 13 of
  `[DOC r55]`); until then S-15's decision (D-36) is provisional. Holdout edit burden worse than dev by more than the noise
  margin triggers D-25.
- Expected cost (unverified token use, thinking included: about 11k in and 1.5k out per metadata call, 6k in and 3k
  out per abstract page): about $0.09 per item with claude-sonnet-5-5, $0.17 with claude-opus-5-5 (§4.15 prices); the
  S-04 and S-37 grids are costed in their spec rounds (dev budget: the plan credit, I-39). Built (the measured costs, the
  code that decides, the decision runs' results): CLAUDE_V3_BUILT §3.4.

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
  script exists, the S-12 runner scores the 5 canary items after any such entry for the chosen model; the owner watches
  Anthropic's deprecations page and release notes from S-15 on.

## §4 Architecture (target state; a built part moves to CLAUDE_V3_BUILT §4)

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
CLAUDE.md  CLAUDE_V3.md  CLAUDE_V3_BUILT.md  CLAUDE_V3_HISTORY.md  CLAUDE_V3_HISTORY_2026Q4.md  CLAUDE_V1.md  CLAUDE_V2.md (frozen)  README.md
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
Built (each step's files and the commands): CLAUDE_V3_BUILT §4.2.

4.3 Backend modules.

| Module | Owns | Must not |
|---|---|---|
| settings | every tunable; startup validation (R-23) | let values be hard-coded elsewhere |
| api | HTTP shape, session dependency, idempotency headers, error envelope | hold business logic or call the provider |
| extraction | one item: calls, validators, title composition, result | know HTTP or the database (the eval imports it, R-22) |
| provider | one Messages API call → typed outcome; usage and request ids; retry policy; dated price table | interpret domain meaning |
| images | sniff → decode → orient → normalize → thumbnail → store; limits | trust file extensions or MIME types |
| jobs | job states, claiming, heartbeat, deadlines, cancel, restart recovery, retention purge | call the provider outside the worker |
| records | save, edit with revisions, search, duplicates, CSV export, correction telemetry | change `extracted_json` after creation |
| auth | accounts, sessions, CSRF, throttling, password hashing | expose password hashes |
| domain | pure logic shared by the app and the eval tooling | import other libtool modules or tooling |
| db | connections, PRAGMAs, migrations, backups, instance lock | run on a network share |
| observability | request ids, JSON logs, redaction, attempt-log writer | log image bytes, abstract text, names, passwords or keys |

Built in each module: CLAUDE_V3_BUILT §4.3.

Export is its own boundary (CSV now; Midad or MARC later), so the long-term idea of one extraction-and-review platform
with a per-library export stays possible.

4.4 Extraction pipeline.
- Roles are validated before a job is accepted (ITEM_INCOMPLETE): a `title_page`, or a `cover` standing in for it (§2).
- Built (the image normalization, the calls, the message layout, the prompts, the validators): CLAUDE_V3_BUILT §4.4.
- Result: an outcome per component and per abstract page (ok, failed, suspect) plus flags, fingerprint, usage and cost.
  Job end state: succeeded (all requested components ok), partial (some ok), failed, cancelled, or interrupted.

4.5 Request contract (every call; unit-tested; D-32).
Built (the contract as S-10 and S-11 built it, with its live evidence): CLAUDE_V3_BUILT §4.5.

4.6 Outcomes, retries, deadlines (D-34; Accepted, owner, 2026-11-07, with the classifier table of `[DOC r20]`: a 500
with `timeout_error` counts as a timeout; a 429 without `retry-after` is PROVIDER_QUOTA_EXHAUSTED only with the
spend-cap code or message, otherwise PROVIDER_RATE_LIMITED, neither retried; an unexpected `stop_reason` is
OUTPUT_INVALID, not retried; 502 and 503 are not retried).
- Built (the outcomes, retries and deadlines, with S-04's and S-37's timeout proposals): CLAUDE_V3_BUILT §4.6.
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
- Record values: `extracted_json` and `final_json` hold the field contract's fields (§2: `title` with its parts,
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
  per username in 15 minutes. Built: CLAUDE_V3_BUILT §4.10.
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
- Built (the per-attempt line, the redaction, the console log, the cost, the scripts): CLAUDE_V3_BUILT §4.11.
- Cost from usage fields × a dated price table in settings; totals per job and
  record; `/api/admin/usage`.
- Health view: database, migrations, config, key present, configured model reachable (DNS, proxy, TLS and HTTP failures
  told apart), last provider success and failure, key-expiry countdown, month-to-date spend, age of the last backup.
- Timing telemetry per item (uploaded, ready, review opened, saved, each copy) for hands-on time.
- Scripts: the live check; the S-11 live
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
  JOB_COST_CEILING (not attempted). Built: CLAUDE_V3_BUILT §4.12.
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
  MPO, EXIF orientations 1–8, 48 MP, animated GIF rejected); validators and flags; title composition; the outcome classifier on recorded response JSON
  (end_turn, max_tokens, a refusal with stop_details, a thinking block before the text, a parse failure, empty); retry
  and deadline tables; pricing; scorers;
  migrations (a V2-shaped fixture upgraded;
  re-run is a no-op; backup created); instance lock; sessions, CSRF, throttling.
- Integration (stub): the test client with an httpx2 mock transport injected into the adapter's `AsyncAnthropic`
  client, so tests import no SDK (R-24; httpx2's own `MockTransport`, no test dependency: respx would need the `httpx`
  package and `httpx2.alias_httpx()` for the whole process, `[I-42 CLOSED]`): every endpoint; the job lifecycle; idempotency
  (same key → same job; 20 parallel POSTs from an async client → one job); partial results and partial retry; restart
  recovery (restart within 5 s → interrupted; a second instance exits and the database is byte-identical); cancel;
  budget cap; error envelope; no traceback in any 500 body; `/api/health` answers in under 200 ms during an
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
| D-02 | Superseded (by D-30) | OpenAI is the only model provider, for metadata and abstract (owner). Planning addition (I-06): an exit path is recorded before S-15 | Cross-provider comparison or a second provider (owner declined); PP-OCRv5 for the abstract; Surya OCR 2 (owner: never re-propose) | No candidate passes S-15 after S-16; deprecation notice; the owner asks |
| D-03 | Accepted (explicit, 2026-10-10) | Not from scratch: V2 rules, algorithms, error handling and prompting carry over (owner). Planning addition (accepted with I-02, 2026-10-16): per the ledger; pure V2 code ported by copy (R-25) | Rebuild without V2 knowledge | — |
| D-04 | Accepted (explicit, 2026-10-10; branches: I-01, 2026-10-16) | Same repository and VS Code project; V3 alongside V2; CLAUDE_V3.md next to the V2 docs (owner). Branches (owner, I-01, 2026-10-16): `v3` created from tag `v2-final` (4b243bb) and set as the default branch; `v2` frozen; `v2` merged into `main` by PR #19 (merge commit) after the tag, replacing the planned "`main` untouched until S-35" | A new repository | — |
| D-05 | Accepted (explicit, 2026-10-10; drafting sessions 2026-11-21) | Sending thesis photos to the model provider (Anthropic, D-30) is acceptable: names and abstracts are already public on the library website (owner; the basis applies to Anthropic, owner, 2026-10-19). Planning addition (accepted with I-02, 2026-10-16): a university deployment also needs the university's approval. S-12's drafting sessions (owner, 2026-11-21, `[DOC r44]`, superseding Q1 (a) of `[DOC r42]`): the theses' title pages, names and abstracts are public data, published on the university library's open website, so their photo copies go to Anthropic through the owner's Claude Code subscription with claude.ai's model-improvement setting on, as the owner keeps it; no account setting is a precondition; R-10 unchanged | V1 "No cloud APIs, ever" (superseded) | The university refuses; typical photos found to carry non-public data |
| D-06 | Superseded (by D-31) | The model is chosen by measurement between gpt-6-luna and gpt-6.1-sol (owner); method in §3.4 | GPT-5 family (shuts down 2026-12-11); GPT-4o (owner; the "retiring" premise was overstated, see record). Not a candidate (planning): gpt-6-astra, kept as exit option | Deprecation notice; canary alert (§3.6); a new model in the same tier |
| D-07 | Accepted (non-objection, 2026-10-10) | Frontend in TypeScript with Vite | — | — |
| D-08 | Accepted (non-objection, 2026-10-10) | Backend in Python with FastAPI, reusing V2 Python | — | — |
| D-09 | Accepted (non-objection, 2026-10-10) | SQLite stays the database | — | A multi-library or multi-server deployment |
| D-10 | Accepted (non-objection, 2026-10-10) | Order: close V2 first, then measure (S-04, S-37, S-15) | — | — |
| D-11 | Superseded (by D-35) | Docs: CLAUDE.md rules, CLAUDE_V3.md plan, append-only HISTORY; V1 spec kept as CLAUDE_V1.md; CLAUDE_V2.md frozen | One growing plan file as in V2; rules inside CLAUDE_V3.md with CLAUDE.md as a pointer; many small files under docs/ (shelved) | CLAUDE_V3.md fails its lint budget, or compaction (CLAUDE.md §5 item 12) no longer clears the warning; a second developer |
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
| D-25 | Accepted (explicit, 2026-10-16; I-02; ds@v2's check 2026-11-21) | Measurement: versioned dataset; references checked by the ds@v2 method of `[DOC r41]` (two blind Claude Code drafts compared with each other and, for the metadata, with ds@v1; every disagreement and the open items decided by the owner against the image; 3 random abstract pages read in full; Q9 (a) of `[DOC r42]`); edit burden primary, prompts frozen after measured development, pre-registered rule, 3 runs, holdout | Ad-hoc comparison; one accuracy number; one run | The holdout shows overfitting |
| D-26 | Accepted (explicit, 2026-10-16; I-02) | Deployment decided at S-24 with IT, before the catalog UI; deployment-agnostic design; HTTPS for any non-loopback origin | Deciding now without IT input | IT answers; pilot timing |
| D-27 | Accepted (explicit, 2026-10-16; I-02) | CI on GitHub Actions from the first code step; the owner merges only on green | Local runs only (V2) | — |
| D-28 | Accepted (explicit, 2026-10-31; S-09 Q1) | HEIC is decoded with pillow-heif (exact pin; 1.8.1 at S-09), with no parity run; its binary wheels are GPLv2 (they bundle the x265 encoder), so nothing is distributed with them before licence advice (I-15) (owner, 2026-10-31). Decided after the trigger "pi-heif maintenance stops" fired (`[DOC r11]`) | pi-heif: discontinued at 1.4.0, its final release, whose bundled libheif 1.23.0 has CVE-2026-84383 (owner, 2026-10-31) | Licence advice (I-15); pillow-heif maintenance stops, or an advisory applies to its bundled libheif (owner, 2026-10-31) |
| D-29 | Accepted (explicit, 2026-10-16; I-02) | Measure before build: no frontend step (S-25 onward) before the S-15 decision; P2 steps independent of the model, and S-24 (D-26), may run while P1 waits on the owner | Building UI parity first | The owner needs an earlier demo (I-16) |
| D-30 | Accepted (explicit, 2026-10-19; fallbacks 2026-10-23; exit path 2026-12-24) | Claude (Anthropic) is the only model provider, for metadata and abstract (owner). Server-side model fallbacks are off everywhere (owner, 2026-10-23). Exit path if no setup passes S-15 after S-16: (a), picked by the owner on 2026-12-24 (decision 1 of `[DOC r55]`), among: (a) the abstract labelled a draft to proofread; (b) claude-fable-5-1 for the abstract only, the owner accepting the cost explicitly; (c) metadata only, with manual abstract entry; (d) reopen the provider decision (OpenAI as the alternative). (a) to (c) help only when the abstract is what fails; if the metadata fails, (d) is left | A cross-provider comparison (owner, 2026-10-19) or a second provider (owner, 2026-10-10); Gemini (owner, 2026-10-10); PP-OCRv5 for the abstract; Surya OCR 2 (owner: never re-propose); server-side fallbacks to another model (owner, 2026-10-23) | No setup passes S-15 after S-16 and the owner picks (d); a retirement notice for a model in use; the plan credit ends (I-40); the owner asks |
| D-31 | Accepted (explicit, 2026-10-19; grids and rule 2026-10-23; abstract low 2026-11-15; the tie-break's order 2026-12-24) | claude-sonnet-5-5 and claude-opus-5-5 are compared by numbers (owner). The indicative S-04 smoke and S-37 full run on ds@v1 drop only setups clearly worse on every measure; S-15 compares the remaining setups on ds@v2 with frozen prompts, 3 runs each, and picks the winner by §3.4: within the noise margin fewer critical errors, then more stable, then the lower measured burden, then faster, lower cost and lower effort (accuracy matters, cost does not: owner, 2026-12-24, before any S-15 run, decision 5 of `[DOC r56]`); then the split rule. Grids: metadata Sonnet at effort low, medium and high, Opus at low and medium; abstract both at low, medium and high (low added: Q4 (a) of `[DOC r33]`); adaptive thinking | claude-haiku-5-5 as a candidate (owner, 2026-10-19) | A retirement notice; a drift-canary alert (§3.6); production cost matters (Haiku); a new Sonnet or Opus model id (fired on 2026-12-21 by the 5.6 models: S-14 and S-15 stay on 5.5, decision 4 (a) of `[DOC r52]`, owner, 2026-12-22; 5.6 after S-15: I-61) |
| D-32 | Accepted (explicit, 2026-10-23) | Every call uses the Messages API through the `anthropic` SDK (exact pin) with structured outputs (a versioned Pydantic model sent as `output_config.format`; through `messages.with_raw_response.create` with the public `transform_schema` and our own validation since decision 1 (b) of `[DOC r24]`, owner, 2026-11-07, in place of `messages.parse`) under the request contract of §4.5 (explicit effort, thinking and `max_tokens`; no sampling parameters, prefill, tools, caching or server-side fallbacks; oversized images rejected; key and base URL passed explicitly from `PROVIDER_API_KEY` and `PROVIDER_BASE_URL`) | SDK and account defaults; JSON without a schema or parsed from free text (NC-24); forced tool use or a prefill to obtain JSON; the Message Batches API for evals (an eval-only path, R-22) | A new SDK major version; Anthropic changes structured outputs or the parameters a model accepts; zero data retention granted |
| D-33 | Accepted (explicit, 2026-10-31; S-09 round 5) | The backend normalizes and sizes every image per slot within Claude's limits (§4.4), as built in S-09 with the crop on (owner, 2026-10-31): decode by content (HEIC on the server), orient, strip metadata, cut each side only at a verified page edge (texture alone never verifies one; on a cover the board stands in for the paper; a margin of 3%† of the photo), a side left uncut staying uncut for safety and the full photo when no side is verified, resize to a long edge ≤ 2576 px and ≤ 4,784 visual tokens, encode JPEG; every image block sets `oversized_image: "error"` | Provider auto-sizing (Claude's silent downscale); one size for all slots; client-side processing | Anthropic changes the image limits or tiers; S-14 or S-16 measurements favour another size or crop; S-04 or S-37 show that crop area or page size affects Claude's reading: then only the rules for the uncut sides are refined, the verified-edge logic staying (owner, 2026-10-31) |
| D-34 | Accepted (explicit, 2026-11-07; S-10 Q2) | Retry policy and deadlines §4.6, with the classifier table of `[DOC r20]` (owner, 2026-11-07): SDK retries off; at most two attempts per call, the second only for transient outcomes: timeout, unreachable, 500 `api_error`, 504 or any `timeout_error`, 529, a 429 with `retry-after` ≤ 20 s, schema_invalid and empty; never on quota, auth, image, refusal or truncated, nor on 502, 503 or anything unlisted; a 429 without `retry-after` is PROVIDER_QUOTA_EXHAUSTED only with the spend-cap code or message, otherwise PROVIDER_RATE_LIMITED; the attempt timeout (130 s since S-15's decision, decision 2 (a) of `[DOC r60]`; 450 s† until S-04, then 280 s† from S-37 round 1, Q3 (a) of `[DOC r37]`; within 60–600 s) outlasts a call that runs to `max_tokens` at the measured speed, so such a call is a model failure, never a timeout; the call and job deadlines (280 s, 310 s now; 920 s, 950 s, then 580 s, 610 s before) are derived, never set; a body that is not the API's JSON is unreachable whatever its HTTP status (a firewall's HTML 403 or 504 means the network, with one retry), never PROVIDER_AUTH or a timeout (decision 2 (a) of `[DOC r23]`, owner, 2026-11-07) | SDK default retries; no retries at all | A measured transient failure rate above 2% |
| D-35 | Accepted (explicit, 2026-11-17; S-39 Q1 to Q8) | Docs (owner, 2026-11-17; Q1 to Q8 of `[DOC r40]`): CLAUDE.md the rules, auto-loaded; CLAUDE_V3.md the plan of record (field contract; measurement and architecture targets; decisions, steps, issues); CLAUDE_V3_BUILT.md the current truth, every part of §3 and §4 that a step built, measured or proved live, under CLAUDE_V3's section numbers, a "Built:" line left in CLAUDE_V3; both plan files read in full at every kickoff; HISTORY append-only, a file per quarter, binding where a living doc cites an ID; CLAUDE_V1.md and CLAUDE_V2.md frozen. Precedence: CLAUDE.md > CLAUDE_V3.md > CLAUDE_V3_BUILT.md > code comments > frozen docs. Sizes (lint item 7): CLAUDE.md 200 lines and 20,000 bytes; CLAUDE_V3.md a 125 KB budget and a 135 KB limit; CLAUDE_V3_BUILT.md 40 KB and 50 KB | One growing plan file as in V2; rules inside CLAUDE_V3.md with CLAUDE.md as a pointer; many small files under docs/ (shelved); raising the plan's limits again instead of moving its current truth (Q5 (a) of `[DOC r40]`) | CLAUDE_V3.md or CLAUDE_V3_BUILT.md over its budget after a kickoff's compaction; CLAUDE.md at its 20,000-byte limit with nothing but rules left to move (owner, 2026-11-17, `[DOC r40]`); a second developer |
| D-36 | Accepted (explicit, 2026-12-26; decision 1 of `[DOC r60]`) | claude-opus-5-5 at effort low reads the metadata and the abstract, with adaptive thinking, prompts v1 and schemas v1 (owner), provisional until S-30's holdout. On the 15 dev items the two models are level: 0.178 against 0.200 characters to fix an item (edit_burden@v3, ds@v2.1, 45 item-runs each), where the rules treat less than 1.0 as chance. Their third step, the lower burden, decided between the models, in the order the owner had fixed before the run (decision 5 of `[DOC r56]`). With it `max_tokens` 4,000 for both calls and an attempt timeout of 130 s (decision 2 (a) of `[DOC r60]`; D-34). Planning proposal (I-11): §1.3's accuracy floors as these gates' bars, 94.34% of a page's text (Arabic 91.14%) and 80% of the fields | claude-sonnet-5-5 at medium (metadata) and high (abstract), level in accuracy at half the price: the owner's order puts the lower burden before the cost; a pairing of both models: none is lower by more than the margin; waiting for the holdout: every frontend step would wait with it (D-29) | The holdout worse than dev by more than the margin (D-25); D-31's triggers, the 5.6 models among them (I-61); a payer for whom the price counts (I-03) |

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
| 15 | S-15 | Compare the remaining Sonnet and Opus setups on ds@v2; model decision record | measure | P1 | In review | S-14, I-06 | v3-step-15-model-decision | — |
| 16 | S-16 | Bounded tuning round (only if no setup passes) | measure | P1 | Dropped (every setup passed S-15, 2026-12-26) | S-15 | v3-step-16-tuning-round | — |
| 17 | S-17 | Independent review after P1 (read-only) | diagnose | P1 | Proposed | S-15 | v3-step-17-p1-review | — |
| 18 | S-18 | App factory, middleware, database layer, migrations, backups, instance lock | build | P2 | Proposed | S-08 | v3-step-18-app-and-db | — |
| 19 | S-19 | Accounts, sessions, CSRF, throttling | build | P2 | Proposed | S-18, I-07 | v3-step-19-auth | — |
| 20 | S-20 | Items and images API: upload, thumbnails, full images, retention | build | P2 | Proposed | S-19, S-09, I-08 | v3-step-20-items-images | — |
| 21 | S-21 | Jobs and worker: states, claiming, recovery, deadlines, cancel | build | P2 | Proposed | S-18 | v3-step-21-jobs-worker | — |
| 22 | S-22 | Extraction API: idempotency, partial retry, budget, attempt log, usage | build | P2 | Proposed | S-20, S-21, S-15, I-63 | v3-step-22-extraction-api | — |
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
| 37 | S-37 | Full indicative run on all 15 items; statistics; report | measure | P1 | Done | S-04 | v3-step-37-full-indicative-run | PR #30 · d3d6891 · 2026-11-17 |
| 38 | S-38 | JSON logging with redaction | build | P1 | Done | S-07 | v3-step-38-json-logging | PR #26 · f93d075 · 2026-11-06 |
| 39 | S-39 | Split CLAUDE_V3.md: its built and current-truth text into its own file | docs | P1 | Done | S-37 | v3-step-39-split-current-truth | PR #31 · d13da69 · 2026-11-17 |

Phase exit criteria:
- P0: tag `v2-final`; V3 docs on `v3` with the doc lint passing; deny rules active; inventory done (it stands in for a
  P0 review); plan credit linked and a dev workspace with a spend limit (S-03); S-06 questions sent.
- P1: the indicative evaluation reported (S-04 smoke, S-37 full run) and the setups carried to S-14 recorded; the
  model decision record accepted under the pre-registered rule with [eval, live] evidence on ds@v2, or the
  owner's exit decision; field-contract@v2, prompts v1 and schemas v1 frozen; S-17 review findings recorded as I-rows.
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
- S-16: only if no setup passes: pre-registered matrix (a tighter page crop, two-half tiling of dense abstract pages
  with both halves in the page's one call (D-13), effort), same gates [eval, live]; a prompt-text cause returns once to
  S-14; then the exit path (D-30).
- S-17: a fresh, read-only Opus review of P1 code, eval artifacts and docs; findings become I-rows.
- S-18: app factory, middleware order, error envelope, global handler, instance lock; migrations on a V2-shaped fixture
  and on a copy of the real database: row counts and JSON byte-equal, backup created, re-run no-op [integration];
  S-18 installs and pins fastapi, starlette and uvicorn itself (owner, 2026-10-29); the prompt files stay at LF on Windows
  and the loader checks the text it sends (I-62).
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
- S-23: save with the field contract's required fields (§2; a required field the item does not print saved empty only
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

## §7 Open-issue register

Owner queue, in order: the r60 commit (S-15's follow-up round) and the two CI jobs on it; PR #34's last title and body,
the PR out of Draft, its merge into `v3` · the dev key that expires on 2026-12-31 disabled and deleted; the Console's
usage page may be opened again (I-39) · kept in view (owner, decision 7 of `[DOC r60]`): the 5.6 models against S-15's
pick, a small measure step of its own (I-61); the holdout, not collected now, so D-36 stays provisional: before S-30,
and I-19 (the RunPod volume) with it (I-35); the change since November in what the same models return (I-28) · from now
on Anthropic's deprecations page and release notes for claude-opus-5-5 (§3.6) · S-06's open items (the network test,
possibly run remotely by a colleague; IT only after the library approves the prototype; item 6's question on Midad's
hamza search, new at r49) · I-53's meeting with the library · I-03 and I-40 before S-34 · the rest when their step is
Next.

Types: question (owner decision), risk, bug, debt. Severity: H = before daily staff use; M = next round; L = tidy.
Closed issues move to HISTORY as `[I-xx CLOSED]`.

| ID | Type | Sev | Summary | Next action | Blocks |
|---|---|---|---|---|---|
| I-03 | question | H | Anthropic account: development runs on the owner's Max-plan credit (S-03 done; limits in §4.6). Open: who owns and pays for production (pilot vs production; likely a university-owned Console organization, I-40); prod workspace, limits, alerts (recipient kept outside the repo) and key lifetime; a cost bar before the pilot (cost is report-only until then, §3.4) | owner, before S-34 | S-34 |
| I-07 | question | M | Accounts: single or multiple users; password policy (V2: 6 characters minimum); session idle and absolute expiry | owner | S-19 |
| I-08 | question | M | Image retention after save (proposed 30 days) and on discard | owner | S-20 |
| I-09 | question | M | Review and wait UX: processing-location wording (photos sent to Anthropic; retention as in §4.10); a manual-entry path when extraction fails; scope of review flags; real stages on the waiting screen (progressive delivery is decided, §4.13) | owner | S-27, S-28 |
| I-10 | question | M | Records: V2's 13 CSV columns plus keywords (field-contract@v1), the supervisors' layout (one column, or one per name as Midad has a field per supervisor) and no classification column now (Q9 (a) of `[DOC r28]`, I-53); export-all; the exact Arabic headers and how they match Midad's columns (export-format data in the backend: owner, 2026-10-24, `[I-44 CLOSED]`); re-measure the 0.90 duplicate threshold on V3 data | owner | S-23 |
| I-11 | question | H | Pilot acceptance numbers (hands-on minutes per item, items per day, p95, floors) and the pilot-minimum list (§1.4) | owner, using S-06 timings | S-25 |
| I-12 | question | H | Deployment model; how photos get from the phone to the tool and whose phones are used (personal or library-owned); IT and data-protection approvals; the named operator | owner with IT | S-24 |
| I-13 | question | M | Real thesis data in git: purge the history (eval photos, an old test cover) before sharing the repo with IT, or accept; may new raw eval outputs and the holdout be committed; HISTORY's ledger row K-73 prints two of item01's college names (ds@v1's and the cover's), which HISTORY's append-only rule keeps (Q15 (a) of `[DOC r42]`), and ds@v2's page headers, committed as printed, hold the ID-like numbers of 5 pages, as ds@v1's references do (Q13 (a) of `[DOC r42]`) | owner | S-32, S-35 |
| I-14 | question | L | Midad: does it import MARC21 or CSV; port the disabled automation scaffold later or not; if it is ported, port 6ca4c4f (the V2 Step 5 fix; on `main`, not in `v2-final`) with it (I-01, 2026-10-16) | ask the Midad administrator (S-06) | — |
| I-15 | question | M | IP arrangement before accepting university hosting, money or staff time; SAIP filing on the pilot-ready V3; licence inventory (GPL wheels) | owner | S-32 |
| I-17 | question | L | Visuals: self-host the Aref Ruqaa wordmark font; fix the faint secondary-text contrast; de-decoration | owner | S-25 |
| I-18 | question | L | Parked ideas: batch or queue UI; RAG search; server sync; born-digital PDF lookup, the owner's Option B (owner, 2026-10-19 and 2026-10-23): take the abstract (and its keywords, as field-contract@v1 defines them) from the library's thesis-PDF repository, matched by title and author; PDF text extraction is unreliable for Arabic, so a later design would render the matched abstract page to an image and use the same abstract call; nothing is built now (D-29); the questions for the library come later. The owner's wider aim (2026-10-29): Saudi public and municipal libraries, books as well as theses. Parked with it: the back of a Saudi book's title page usually carries the ISBN, the legal-deposit number, the publisher and King Fahd National Library's cataloguing-in-publication data (KFNL issues the deposit number before publication, is the national ISBN centre and has its cataloguing card printed in the work, `[DOC r8]`; the placement on the back of the title page is unverified); these fields are outside the current contract (classification, which Midad requires, is I-53's); nothing is built now (D-29) | after the pilot | — |
| I-19 | question | H | RunPod: the pod is stopped (owner, 2026-10-16); the volume stays until the holdout decision: delete it once it is decided whether PP-OCRv5 should transcribe the holdout for a V2 baseline (S-13) | owner, with I-35 | — |
| I-20 | question | H | Operations: named operator; alert mailbox; drift canary schedule and where it runs; runbook owner | owner | S-34 |
| I-21 | question | M | Pilot audit: who re-checks which sample of approved records against the photos | owner | S-34 |
| I-22 | risk | H | Claude's abstract transcription falls below the V2 bar (dropped or rewritten lines), with no in-plan fallback; the only public number is third-party (`[S-36 FINDINGS]` F22: Opus 5.5, 10 real scans, one run), none for Sonnet 5.5; indicative on ds@v1 (S-37's full run, `[DOC r38]`; 3 runs over the 14 template-language pages of 12 items, references unproofread): every setup of both models pooled 98.7% abstract_acc@v1, its lowest page 94.6% (item08, the same 97 edits in all 18 page-runs), the longest deletion run 6 words, no page translated or summarised; item10's page flagged as a loop by a rule its own reference tripped (fixed: `[I-56 CLOSED]`); on the pages of 10, 08 and 03 the model's transcription is better than ds@v1's reference (the owner's check by eye, AC-9 of `[DOC r39]`); the same run on ds@v2 (`[DOC r52]`): pooled 99.85% to 99.98% abstract_acc@v3 per setup, the lowest page-run 98.5%, the longest deletion run 4 words, no page looped, against V2's 96.2%, still indicative (I-58); S-15's decision runs on ds@v2.1 (`[DOC r59]`): all six abstract setups pass G-A, 99.87% to 99.98% against its bar of 94.34%, the lowest page-run 96.9%, the longest deletion run 4 words, none translated, summarised or looped | S-15's gates, passed; S-30's holdout, then the D-30 exit path | — |
| I-23 | risk | H | A broken or too-small ruler picks the wrong model, or prompts overfit the 15 items. Seen in S-15 (`[DOC r59]`): both models are far above every bar, and the 15 items cannot tell them apart (their best pairings are 0.022 characters an item apart, the margin 1.0), so the rules' pick between them is chance | proofread ds@v2, adjudication, 3 runs, noise margin, frozen prompts, holdout | — |
| I-24 | risk | H | V3 never leaves the owner's Mac: deployment undecided; IT and data-protection approvals slow; university IT does not currently work with Claude or AI and is approached only after the library approves V3 as a complete prototype, possibly towards a local AI or an AI IT already runs (owner, 2026-11-07; D-26's order and D-30's trigger, `[DOC r27]`) | S-06's open items; S-24's spec round decides D-26's order against this context (Q14 (a) of `[DOC r28]`) | — |
| I-25 | risk | H | The throughput goal is missed because of photo transfer, abstract proofreading, the pastes into Midad (eight fields and one more per supervisor, field-contract@v1) and the classification typed by hand (I-53) | S-06 timings, I-11, timing telemetry | — |
| I-26 | risk | H | Plausible-looking model errors pass review and reach Midad | large source photos, flags, correction telemetry, pilot audit | — |
| I-27 | risk | M | The campus network, a proxy or TLS inspection blocks the backend's calls to api.anthropic.com even when a browser gets through, or cuts long requests (V2's pod proxy cut them at about 120 s) | S-06 item 1; proxy setting; typed PROVIDER_UNREACHABLE | — |
| I-28 | risk | M | Model behaviour changes under the same id through serving changes (the weights are pinned; the router, safety classifiers and sampling can change), or a retirement forces a change (at least 60 days' notice). A change seen, after the fact, between S-37 (2026-11-17) and S-15 (2026-12-24) with the same abstract prompt, the same sent images and the same model ids (`[DOC r59]`; ds@v2, 9 runs a model): the characters to fix in the abstracts went from 199 to 59 on Sonnet and from 37 to 105 on Opus, and Sonnet's dashes at item01's 5 spans from 8 of 9 runs to 1; whether serving or chance did it is unknown | fingerprints, drift canary, correction telemetry | — |
| I-29 | risk | H | Nobody operates the tool: billing, key expiry, deprecation mail, restarts, backups | I-20; health view; runbook | — |
| I-30 | risk | H | Scope creep delays the measurement and the pilot | D-29; phase gates; §1.4 and §1.5 | — |
| I-31 | risk | M | Tests pass on stubs while live fails; AI-written code drifts unseen | R-28 live smoke; E2E on the built SPA; CI; reviews S-17 and S-33 | — |
| I-32 | risk | M | Continuity: personal account and plan credit (I-40), IP entanglement, GPL wheels in a bundle, bus factor of one | I-03, I-15, runbook | — |
| I-34 | debt | L | V2 is frozen with known defects (double extraction on interaction, traceback on a corrupt upload, false "local processing" copy, missing edit path); V3 requirements cover them; V2 is not fixed unless I-01 says so | none unless V2 is demoed | — |
| I-35 | question | H | Holdout: size (proposed 10–15 items), who photographs it on which phones, and whether the library must approve the staff time; the dev set has only 3 books (owner, 2026-10-29), so the holdout should add books (the owner's wider aim, I-18). Not collected now (owner, 2026-12-24, decision 13 of `[DOC r55]`): S-15's decision stays provisional until S-30's check (§3.4) | owner, before S-30 | S-13 |
| I-38 | debt | L | The V2 venv's console scripts (`venv/bin/pytest`, `venv/bin/streamlit`) still name the repo's old location in their first line since the move of 2026-10-16 and fail with "bad interpreter"; run V2 tools as `venv/bin/python -m <module>` (S-05 runs V2's suite this way) | none unless V2 is run | — |
| I-39 | risk | M | The dev budget is the owner's plan credit: $100 per billing cycle, expiring at the cycle's end with no rollover, while the Console's spend counters reset on the 1st (UTC); a paid run that crosses the expiry or a limit stops mid-run (requests stop; nothing is charged). The current credit (the owner's Console check, 2026-11-07, `[DOC r26]`): $100.00 of $100.00 promotional credit for the API, granted 2026-11-03 and expiring 2026-12-06 (UTC). The dev-workspace key was replaced on 2026-11-08 (`[DOC r27]`): the old key (expiring 2027-01-19, `[S-03 RECORD]`) was disabled and deleted; the key created 2026-11-08 in workspace library-tool-dev expires 2026-12-31; the key in use, scoped to the same workspace, expires 2027-03-31 and passed the live check twice (the owner, 2026-12-23, `[DOC r54]`). The checks before (the owner's Console check of 2026-11-16, before the S-04 smoke, `[DOC r35]`: $99.85 of the promotional credit left, expiring 2026-12-06 UTC; spend this month $0.16 of a $90 limit that resets 2026-12-01; the S-11 smoke ran after the check of 2026-11-13, without the expiry, `[DOC r30]`; before S-37's run, the owner's check of 2026-11-16, `[DOC r38]`: about $98 of credit and workspace library-tool-dev's spend-limit headroom above $48, its figure not given; S-37's run spent $21.86 on 2026-11-17, so about $76 should remain, which the owner's next check confirms); the credit now (owner, 2026-12-22 and 2026-12-23, `[DOC r51]`, `[DOC r54]`): $100.00, expiring 2027-01-03 06:29 UTC, no payment method; S-14's one run spent $7.22 of it on 2026-12-23, so about $92.77 should remain, and about $72.77 of the workspace's $80 for December, both by calculation, which the owner's next check confirms; before S-15's run the owner's word, without figures (2026-12-24, decision 2 of `[DOC r58]`): the credit and the workspace headroom each cover $36.36; S-15's run and its second measurement then spent $19.48 on 2026-12-24 (cap $40), so about $73.29 of the credit and $53.29 of the workspace's December limit should remain, by calculation, up to $1.06 less if the 4 attempts without an answer were billed, which the owner's next check confirms; the live check of 2026-12-26 cost $0.0028 (`[DOC r60]`) | each paid run inside one cycle; the §3.4 Console check before every paid run; the evaluation (S-04, S-37) uses a later credit cycle, not the one expiring 2026-11-06 (owner, 2026-10-23; decision 19 cancelled); S-04's evaluation, which needs S-11 (I-04 answered 2026-11-07), must run before 2026-12-06 (`[DOC r26]`; the S-11 round plan, `[DOC r27]`); the owner disables and deletes the key that expires 2026-12-31, S-14's run being over, and renews the one in use before 2027-03-31 | — |
| I-40 | risk | H | The API credit belongs to the owner's personal Max plan and one linked Console organization (only support can change the link): if the plan lapses or the owner leaves, new credits stop; it cannot fund production or a university deployment | I-03 names a production payer and organization before S-34; switching is a new key plus a live smoke, no code change | S-34 |
| I-46 | question | L | V2's database holds `language` values V3 never writes: `mixed` on 1 final_json row (2 extracted_json rows), and `arabic` on 2 final_json rows (3 extracted) whose titles are in Latin script (V2's model judgment before its Step 19, K-41); field-contract@v1 adds more such values: a one-text `supervisor` (V3 writes the list `supervisors`), titles holding the parallel line, names holding ranks; R-17 keeps stored values, so the records list, the edit screen and the CSV need a rule for showing and editing them (counts from a deleted copy, `[DOC r8]`) | owner, at the S-23 spec round | S-23 |
| I-50 | risk | M | Absolute file paths in log lines (traceback frames, a `py.warnings` line's source) carry the OS account name; no redaction class covers a home-directory path (`[DOC r19]`, `[DOC r20]`) | S-18's spec round, before log files or the diagnostic bundle leave the machine | — |
| I-53 | question | M | Classification: Midad's classification field must be filled (owner, 2026-11-07); its production is deferred and not designed (no derivation rule, algorithm or prompt; S-11 does not extract it). The scheme for Arabic and English records is unknown: the owner said English records use "MARC 21", which is a record format (its bibliographic format holds a Dewey number in field 082 and an LC call number in field 050; Library of Congress pages, read 2026-11-13), so the scheme itself, likely Dewey or LC, must be confirmed. Owner answers (Q9 (a), Q10 (a) of `[DOC r28]`): no classification field or CSV column now, and not required until the scheme is known | a meeting with the library to learn the scheme for Arabic and English records (owner) | — |
| I-58 | risk | M | ds@v2's references come from two Claude models, one of them Opus 5.5, an S-15 candidate (the ds@v2 method of `[DOC r41]`): a misreading both drafts share becomes the reference, which favours Opus over Sonnet in S-15 and lowers V2's bar where print is ambiguous, while §3.1's S-15 adjudication, until r55, checked only spans where every candidate and V2 agree against the reference (Q14 (a) of `[DOC r42]`, owner, 2026-11-21). Measured on S-37's stored run (`[DOC r50]`; ids and counts only): of the 24 disputed word spans the owner settled 21 for the Opus draft. item01's page, all 5 of its spans for that draft: at three places 8 of 9 Sonnet runs write a dash (as a lone tatweel) where the reference holds the Opus draft's full stop, the Fable draft a dash too, no Opus run differs: 41% of Sonnet's edits on the pages. item10's page, all 15 of its spans for that draft: all 18 runs of both models write a comma in 15 decimals, as the Fable draft does, where the reference holds the Arabic decimal separator: 35% of Sonnet's edits, 67% of Opus's | S-15's blind sitting (decisions 1, 5 and 6 of `[DOC r55]`; its spec, definition 16): every place where most runs of either model agree against the reference, whatever V2 reads; on S-37's run 7 places and item10's year, where §3.1's rule before it found none. Its report also gives the burden with the 24 spans taking either draft's reading. Of the 20 spans of these two pages, item10's 15 differ by a decimal mark only, no longer scored since @v3, and item01's 5 the owner decided again on 2026-12-22, each as before (`[DOC r53]`): they stand, and they alone make S-37's page edits 252 (Sonnet) and 56 (Opus) in place of 181 and 209. Since r56 the tie-break's third step is the lower burden by any difference, so these 5 spans can decide the pick (row 26 of the S-15 spec's deviations): the report prints the pick with either reading. At both readings the card named the model behind each choice, so the blind sitting shows them once more, unlabelled, and "cannot tell" there accepts either reading for both models and V2 (decisions 2 and 3 of `[DOC r57]`; row 27). A dash written as a lone tatweel changes no edit of that run; where the hyphen is accepted it costs its one character (decision 4 there). The five full reads bound the rate of shared errors (`[I-60 CLOSED]`). Done (2026-12-26, `[DOC r59]`): item01's 5 spans stand as before, and they no longer matter: 8 of 9 runs of either model read them so in S-15, and the pick is the same with either draft's reading. What decides now is the shape of 3 apostrophes on item05's page, which the owner confirmed as the references have it: 1 of 9 Opus runs and no Sonnet run writes it so. What stays of the risk is an error that both drafts share | — |
| I-61 | question | M | Sonnet 5.6 and Opus 5.6 came out on 2026-12-21 at the 5.5 models' prices (`[DOC r51]`), which fired D-31's trigger; S-14 and S-15 stay on the 5.5 models, on which every measurement so far was made (decision 4 (a) of `[DOC r52]`, owner, 2026-12-22). To be settled in the check's own spec: price rows; the new stop reason `schema_enforcement_failed` in the outcome classifier (§4.6); Opus 5.6's 30-day data retention; a live check; its budget and credit cycle (I-39); the metrics' next version (§3.2, the apostrophe); the evaluation's own output cap: evals/runner.py still sends 16,000 tokens, now under the app's 130 s timeout, so an answer that ran on could count as a timeout and not as the model's failure (found in `[DOC r60]`) | after S-15: a small measure step of its own, S-15's chosen setups on 5.5 against the same setups on 5.6, same items, prompts and metrics; another model id is adopted by numbers only (R-21). The owner, 2026-12-24: the winner against its 5.6 twin, not in S-15 (decision 13 of `[DOC r55]`); the winner is Opus 5.5 at effort low for both parts (D-36), so its twin is Opus 5.6 at effort low | — |
| I-62 | risk | M | A Windows checkout with git's usual setting can give the prompt files CRLF line ends, and the loader would then send another text than the frozen one (seen on a CRLF copy, `[DOC r54]`); every paid run so far was on the Mac, and CI sends nothing. The prompt files only: the CSV export is CRLF on purpose (owner, 2026-12-24, decisions 2 and 8 of `[DOC r55]`) | S-18, before the tool runs on Windows: a `.gitattributes` that keeps libtool/extraction/prompts/ at LF, shown by `git ls-files --eol` on the Windows CI job; the loader verifies the SHA-256 of the exact text it sends | — |
| I-63 | bug | M | A call that waits until the attempt timeout is recorded as PROVIDER_UNREACHABLE (`tls`) and not as PROVIDER_TIMEOUT: over TLS such a wait carries Python's `SSLWantReadError`, and libtool/provider/classify.py looks for `ssl.SSLError` before it looks for a timeout (`[DOC r59]`; shown on loopback, no call; 3 of S-15's 4 attempts without an answer). Retries, costs and S-15's numbers stay right, since both outcomes are tried once more and count as infrastructure; the attempt log, the health view and the Arabic message (§4.12) would blame the network for an answer that came too late | before S-22 (owner, decision 4 (a) of `[DOC r60]`): a test over TLS on loopback that fails first (R-28), then the fix; a real handshake or certificate failure stays `tls` | S-22 |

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

### S-15 — Compare the remaining Sonnet and Opus setups on ds@v2; model decision record
Type: measure · Phase: P1 · Branch: v3-step-15-model-decision · Depends on: S-14, I-06 · Decision output: a new D- row,
the model and the effort of each component (D-30's exit path is picked: (a))

Goal: the owner gets one choice, the model and the effort that read the metadata and the abstract, made by rules that were
fixed before any of its results was seen.
Why now:
- Observed: prompts and schemas are frozen (S-14), so the run compares the models and not the wording; every frontend step
  waits for this decision (D-29).
- Observed (S-37's run on ds@v2, indicative): every setup is far above V2 and every pair of setups is a tie. So the bars
  will hardly separate them and the tie-break probably decides: in r55's order at its last step, the price, for Sonnet; in
  the owner's order of r56 at its third, the lower burden, which on those numbers is Opus's (definition 15).
- Observed [static]: today's paid command scores a finished plan at once and prints every setup's numbers, which would end
  the owner's blind sitting before it began. So building without a call comes before the run.
- Plausible (unverified): the references' own errors are larger than the difference between the two models (I-58).
Decided (binding: §2, §3.1 to §3.5, D-25, D-30 to D-32, D-34, R-10, R-11, R-17 to R-19, R-21 to R-28, R-31, C1 (a) and
C2 (a) of `[DOC r39]`, decision 5 (a) of `[DOC r52]`, decision 3 of `[DOC r53]`, decisions 1 to 13 of `[DOC r55]`, 1 to 6 of
`[DOC r56]` and 1 to 6 of `[DOC r57]`, owner, 2026-12-24):
- The owner's answers: (a) to Q1 to Q11 of `[DOC r53]` and to Q1 and Q2 of `[DOC r54]`, with the refinements of `[DOC r55]`;
  (a) to Q1 to Q4 of `[DOC r55]`, with another order for the tie-break (`[DOC r56]`); (a) to Q1 and Q2 of `[DOC r56]`, with a
  meaning of its own for "cannot tell" at item01's 5 spans (`[DOC r57]`).
- Order: this spec; the code that decides (rounds 1 and 2, no call); the one paid run; the owner's blind sitting; then the
  scores, the choice and its record. The deciding code is tested on synthetic fixtures and, with the setups' names masked,
  on S-37's stored outputs. After that no rule changes without the owner's decision and a new row in the deviation table.
- The 5.5 models only: the winner against its 5.6 twin comes after this step (I-61). No holdout now, so the decision stays
  provisional until S-30 (I-35, §3.4).
- Ledger (A.1; both HISTORY files searched for "S-15", "§3.1" to "§3.4", "G-A" and "MF-"): Decided K-36, K-38, K-43, K-44,
  K-47, K-53, K-85, K-86, K-91, K-172, M4, M5, M7, MF-07, MF-08, MF-10, MF-11, NC-35, and D-14's record (the title's parts
  are measured here: definition 18); K-183 in part (image tokens recorded; image sizes: S-16); out of scope (home): MF-09
  (S-13, S-30), MF-14 (S-30, I-20).
Definitions (approved by the owner on 2026-12-24, 15 and 16 as changed that day, before any S-15 run: decisions 1, 2 and 5
of `[DOC r56]`, 2 and 4 of `[DOC r57]`; they bind):
1. Pairing: run k of a metadata setup goes with run k of an abstract setup. 5 × 6 = 30 pairings of 45 item-runs, 15 with one
   model (Sonnet 9, Opus 6) and 15 mixed; items 13 to 15, the books, have metadata only. The abstract is composed in the
   reference's language, and a metadata run that derives another one is named. A pairing's burden is edit_burden@v3, the
   characters to fix, both parts together, averaged over an item's runs and then over the 15 items.
2. Who can win: only a pairing that passes all four gates itself. Selection and the tie-break run among the one-model
   pairings that pass. A mixed one is adopted only if it passes and its burden is lower by more than the margin than that of
   the passing one-model pairing with the lowest burden; if several are, definition 15 picks among them. If no one-model
   pairing passes but a mixed one does, definition 15 runs among the mixed ones that pass.
3. Failures (G-R) count per pairing, not per setup: an item-run fails when its metadata call or any of its abstract pages
   fails through the model (broken, empty, cut off, refused, looping, the image rejected). At most 1 of 45, and no
   unhandled exception or untyped failure at all (§3.4).
4. Second measurement: when a pairing has 2 or more failed item-runs, or fails G-L, each of its setups that had a failure (or
   an item over 120 s) is run 3 more times, right after the run and before the sitting, because whether it fails on this
   alone is known only from the scores. The code picks these setups and prints how many, not which; the pairing's other
   setup keeps its first runs. The pairing fails only if it fails again on the new runs. Both are reported, and the first
   three runs feed every other measure. A looped page still fails G-A, whatever the second measurement says.
5. Lost item-runs (the network, Anthropic's servers), each after its one repeat: at most 2 a setup; they leave every
   denominator and are named. With more, the setup is run again whole within the cap and that run replaces the first. An
   item's mean uses the runs it has; an item with none leaves the comparison; an item short of 3 runs in one pairing leaves
   the stability count of all of them.
6. A model failure counts as nothing right, every character to type and an item whose runs do not agree. A page flagged as a
   loop is scored on the text it kept.
7. G-M, the fields: title (composed), author, supervisors, year, college and department on field_lenient@v1, pooled over the
   12 items V2 read (all but 03, 07 and 12): at least 173 of 216 field-runs right (80%; V2 has 67%). A field that is not
   printed is right when it is null (30 of the 216). The language and the keywords are reported apart.
8. G-M, the events, on all 15 items: at most 1 item-run of 45 with a wrong year and at most 1 with an invented value. A year
   is wrong when both sides hold a 4-digit year and the numbers differ, in whatever digits; a missing year is a wrong
   field, not a wrong year. item10's year misses the strict match in every arm by the strokes after its Hijri marker, not
   by a digit, so it does not count. A value is invented where the reference is null, the keywords included.
9. G-A, accuracy: whole pages (header, text and keywords), 1 − all edits ÷ all reference characters, over the 13 pages V2
   read too (39 page-runs): at least 94.3352%, so at most 4,122 edits in 72,774 characters; on the 18 Arabic page-runs at
   least 91.1437%, 3,165 in 35,748. Compared unrounded, and set again by the same formula if ds@v2.1 changes a page.
10. G-A, broken pages, on all 14 pages (42 page-runs): none translated (its main script is not the reference's), summarised
    (not empty and under half of the reference's length) or looped (the abstract_repetition flag). Empty, under 50% accuracy
    or 8 words in a row missing: at most 3 page-runs in all, never the same page twice.
11. An item's time is the longer of its two parts' times in run k, since the app runs them side by side. It is composed, not
    measured together, and leaves out the upload and the image preparation. G-L: p95 ≤ 120 s. The tie-break reads p50. Both
    are interpolated between the two nearest values.
12. Critical errors (tie-break): the item-runs, of 45, that hold a wrong year, an invented value, or a label word, title or
    rank inside a value.
13. Stability (tie-break): the items, of 15, whose three runs agree on all eight fields as edit_burden@v3 compares them.
14. Margin: the largest of 2 standard errors, 5% of the lower burden and 1 character an item. Standard error: each item's
    runs are averaged first, then the 15 differences between the two pairings, item by item, give their standard deviation
    ÷ √15. The 1-character floor applies in the selection, the split rule and the holdout check, not in the drift canary's
    band (§3.6). The holdout has other items, so its standard error is that of two independent means.
15. Choosing: the passing one-model pairings within the margin of the lowest burden stay in. Then each step, in the owner's
    order, drops every pairing that is behind the best one left: by 2 critical-error item-runs or more; by 4 stable items or
    more; by any difference in the measured burden; by 1 second of p50 or more; by any difference in the mean cost of an item
    (from the tokens its runs used); by a higher effort, the metadata's first. "One model for both parts" is true of all of
    them, so it decides nothing. Two mean burdens are hardly ever exactly equal, so the steps after the burden will hardly
    ever decide.
16. The blind sitting, before any score is computed. Shown are (i) every place, a field or a run of words on a page, where
    more than half of the runs one model has (5 of 9; 4 of 6 for Opus's metadata) give one reading and the reference
    another, as edit_burden@v3 compares them, whatever V2 reads, and item01's 5 spans once more, in both drafts' readings,
    whatever the runs read there; and (ii) every event, in any single run, that could fail a setup: a looped, translated or
    summarised page, a wrong year, an invented value; of a second measurement, the looped pages, the only events that count
    there. The readings stand beside the photo unlabelled, in random order, the reference among them unmarked; a lone
    stretch stroke and a hyphen are shown as one dash, stored as a hyphen when it is chosen. Answers: this reading, that
    reading, neither, cannot tell (for a page event: yes, no, cannot tell). "Neither" and "cannot tell" keep the reference
    and are listed. At item01's 5 spans alone "cannot tell" does more: the scoring accepts every reading shown there, for
    each setup and for V2 alike, so neither model is charged for the full stop or for the dash. Characters count there as on
    every other page, so a dash written as a lone stretch stroke still costs one. An event judged not to be one counts in no
    gate, and a wrong flag of ours becomes a bug row; "cannot tell" lets it count. No model, setup or draft name stands on
    the page, in the terminal or in the save log. Which run gave which reading stays in raw/ (gitignored), read only by the
    scoring, which refuses to start while a place has no answer; Claude Code opens no stored output before that.
17. What the unamended r19 rule would have picked: its 9 setups (no abstract at effort low) and 20 pairings, its bars from
    all 17 pages V2 read (94.1837%, Arabic 90.2948%), no 1-character floor, any difference deciding a step of the
    tie-break, selection among all passing pairings and then its split rule; on ds@v2 and on ds@v2.1. Not rebuilt: @v1
    scores, its loop rule, references proofread by a person, the pages in the thesis's other language. Beside it, what r55's
    order of definition 15 would have picked: critical errors, stable, faster, cost, then the burden and the effort.
18. title_parts@v1: of a setup's 27 item-runs on the 9 items with a subtitle (01, 02, 03, 04, 07, 10, 13, 14, 15), those that
    leave the subtitle inside `title_main`, as `[DOC r54]` counted them. In Midad the title is typed in one box, so what the
    librarian uses is the composed title, which definition 7 scores.
Reported, deciding nothing: definitions 17 and 18; per finalist (the pick, the other model's best by definition 15, a mixed
  pairing if one is adopted) every item and field wrong in 2 or more of its 3 runs, strict, marked where lenient accepts
  it, and each page's edits; the burden with the 24 spans on which the two drafts differed taking either draft's reading;
  the pick with each of the 15 items left out in turn, the gates as they stand; every result on ds@v2 beside ds@v2.1;
  strict scores, language, keywords, the burden without L1, per-field agreement, the abstract's spread, word_recall@v3;
  times per call, tokens with thinking, image tokens, cost an item; the timeout proposals (I-57); and the limits of the
  evidence: 15 items; references drafted by two Claude models, one of them a candidate; 5 of the 18 pages read in full, 4
  of the 14 scored; the best of many configurations; item times composed; one day's serving.
Pre-registration (A.3):
- Dataset: ds@v2 (manifest 856e3b6d…); after the sitting ds@v2.1, if a value changed, for every setup and for V2 alike, with
  every reading shown accepted at those of item01's 5 spans that the owner cannot tell (definition 16); plain ds@v2 beside.
- Configurations and runs: D-31's 11 setups with prompt v1, schemas v1, adaptive thinking, max_tokens 16,000 and the 280 s
  timeout, the metadata with the title page and the cover; 3 runs of the 15 items (metadata) and of the 12 with an abstract
  (14 pages): 441 item-runs, 477 calls (225 and 252).
- Order and seed: one random order over item × setup × run, seed 20261224, one item-run at a time.
- Metrics: field_lenient@v1, field_strict@v3, abstract_acc@v3, longest_deletion_run@v3, word_recall@v3 and edit_burden@v3
  with §3.2's normalizations, and title_parts@v1.
- Fields, null truths, denominators and "pooled": definitions 7 to 10. Thresholds: 3, 5 and 7 to 11. Margin and tie-break: 14
  and 15.
- Outcomes: suspect and every other model failure by definitions 3, 4 and 6; infrastructure by 5; any other 4xx (billing,
  quota, configuration) aborts the run (§3.4).
- Stop and abort: the run stops by itself at its cap, on an abort, after two item-runs in a row lost, or by a crash. After an
  outage or a crash the session goes on with the same command, on the same day and within the $40; after the cap or an
  abort it stops and reports. Nothing is scored before the plan is finished.
- Budget: $18.18 expected by the dry run of 2026-12-24 ($16.49 by S-37's costs), about 41 minutes. $40 caps the run and all
  of S-15's paid runs together, a second measurement (4) and a repeated setup (5) included: the owner approved both in
  advance, inside the $40 and right after the run (decision 4 of `[DOC r56]`), and each prints its own plan id first. Every
  call at its token cap would cost $123.39, so the worst case is the cap.
- The owner's Console check before the run: at least $36.36 of credit and of workspace headroom; the credit's expiry,
  2027-01-03 06:29 UTC; the key's, 2027-03-31, more than 14 days off. The run starts on or before 2026-12-28, otherwise it
  waits for the next credit (owner).
- Prices: read on 2026-12-24, unchanged (`[DOC r55]`), and read again before the run. settings.toml keeps its date,
  2026-11-07, until the decision, because the plan id holds it.
- Reported, not gated: the list above.
- The command, in `backend/`, on one line, only after round 1 (before it, the run would be scored and printed at its end):
```
.venv/bin/python -X warn_default_encoding -m evals.run --plan named --step S-15 --items item01,item02,item03,item04,item05,item06,item07,item08,item09,item10,item11,item12,item13,item14,item15 --setups "metadata sonnet low v1,metadata sonnet medium v1,metadata sonnet high v1,metadata opus low v1,metadata opus medium v1,abstract sonnet low v1,abstract sonnet medium v1,abstract sonnet high v1,abstract opus low v1,abstract opus medium v1,abstract opus high v1" --runs 3 --seed 20261224 --confirm 98d6d73fe329
```
Deviations from r19 (2026-11-06, the rule as it stood before any Claude output on these items; "after S-37" marks what was
set once S-37's results of 2026-11-17 were known). Unchanged since r19: the 92.0% minimum, the 2 points, 80%, 44 and 1 of
45, 120 s, the page counts, 2 standard errors, 5%, 15 items, 3 runs.

  | # | What | r19 | Now | Reason · source | After S-37 | Expected effect |
  |---|---|---|---|---|---|---|
  | 1 | Abstract setups | effort medium, high | low added: 11 setups for 9, 30 pairings for 20 | a cheaper effort may do · r33 | no | more candidates, so a little more luck at the top |
  | 2 | Shadda | counted | ignored, as all tashkeel | never a criterion · r31 | no | fewer edits for every setup and V2 |
  | 3 | Burden and critical errors | 7 fields; a label word | 8 fields (keywords), supervisors a list; a label word, title or rank | field-contract@v1 · r27 | no | a little more to count on both models |
  | 4 | Pages a setup reads | all 18 | the thesis's language only, 14 | field-contract@v1 · r27 | no | V2 and a setup share 13 pages |
  | 5 | Attempt timeout | 450 s | 280 s | S-04's measured speed · r37 | no | none seen (slowest attempt 14.1 s) |
  | 6 | Prompts | several measured iterations | one A/B of one rule | 15 items would be overfitted · r51 | yes | none on either model in the A/B |
  | 7 | Cover | S-37 compares the metadata with and without it | always sent | 07 prints its college there only · r39 | yes | fewer metadata edits, a higher cost |
  | 8 | References | every page proofread by a person | two blind Claude drafts, the owner deciding; 5 of 18 pages read in full | the owner's time · r41, r42, r53, r54 | yes | may favour Opus, one of the drafters (I-58) |
  | 9 | What a page's score reads | one text a page | whole page for G-A, the abstract field alone in the burden | V2 stored whole pages · r42 | yes | like with like |
  | 10 | Spaces at punctuation | counted | ignored | owner · r49 | yes | fewer edits for both models and V2 |
  | 11 | Tatweel in five fields | kept | dropped in references and outputs | decoration · r50 | yes | a few strict matches more |
  | 12 | Decimal mark | three marks differ | one mark | the same number · r51 | yes | S-37's page edits 391 → 252 (Sonnet), 201 → 56 (Opus) |
  | 13 | Loop | an 8-word run 3 times anywhere | copies back to back | item10's print tripped it · r52 | yes | without it no setup could pass G-A |
  | 14 | A stopped run | never scored | goes on, then scored whole | nothing paid twice · r53 | yes | none on the numbers |
  | 15 | Pages behind G-A's bars | V2's 17: 94.18%, Arabic 90.29% | the 13 both read: 94.34%, 91.14% | like with like · Q2 (a) | yes | slightly stricter; no setup is near |
  | 16 | Lost item-runs | no number | at most 2 a setup | a gap in the rule · Q6 (a) | yes | none expected (0 of 846 so far) |
  | 17 | Second measurement | when G-R or G-L fails alone | whatever the other gates say later | they are not known yet · r55 | yes | at most a little more cost |
  | 18 | Margin | 2 standard errors or 5% | never under 1 character an item | 5% of 1 character is nothing · Q8 (a) | yes | more ties, so the tie-break decides more often (26) |
  | 19 | Steps of the tie-break | any difference | 2 item-runs, 4 items, 1 second; burden, cost and effort any | chance · Q9 (a), r55 | yes | luck decides less at these three; more is left to the burden (26) |
  | 20 | Selection | among all passing pairings | one-model pairings; mixed by the split rule only | else the split rule says nothing · r55 | yes | a mixed pairing needs a clear gain |
  | 21 | Stability | by field, no single number | items whose three runs agree | a step needs one number · r55 | yes | none by itself |
  | 22 | A last tie | no rule | the lower effort, the metadata's first | completeness · r55, r56 | yes | almost never used |
  | 23 | Places checked | where all setups and V2 agree against the reference | where most runs of one model do, blind | V2's errors hid them · Q10 (a) | yes | the references move in either model's favour (S-37: 7 places and a year, for none) |
  | 24 | Events | our flag decides | the owner's eye before one counts | a false alarm could fail a setup · r55 | yes | can only clear an event |
  | 25 | Words r19 left without a measure | translated, summarised; pairing, failure, wrong year, item time, standard error | the first two in code, the rest in definitions 1, 3, 8, 11 and 14 | code needs one meaning · r34; r55 | the first two no, the rest yes | none by itself |
  | 26 | The tie-break's order | critical errors, stable, faster, one model, cost last (r55 the same) | critical errors, stable, the lower burden by any difference, faster, cost, effort | cost does not matter to the owner, accuracy does · owner, 2026-12-24, r56, before any S-15 run | yes | favours Opus. On S-37's numbers all are ties without a critical error, the abstract's burden is 0.2 to 0.4 characters an item on Opus and 1.5 to 2.0 on Sonnet, and the older order's next steps, speed and price, are Sonnet's. item01's 5 spans alone make that lead (I-58). Between equal models chance picks here, so the owner made this step a named exception to the 10% of decision 4 of `[DOC r55]` (decision 1 of `[DOC r57]`) |
  | 27 | "Cannot tell" at item01's 5 spans | one right reading at every place, the reference's | either reading is right there, for both models and V2; at every other place the reference stays. The page shows a lone stretch stroke and a hyphen as one dash and stores a hyphen | the photo may not settle them, and the reference there is one candidate's own reading · owner, 2026-12-24, r57, before any S-15 run | yes | favours Sonnet, and only where the owner cannot tell. On S-37's numbers, if none of the 5 can be told, Sonnet's page edits fall from 252 to about 181 and Opus's stay at 56: about 0.5 characters an item off Sonnet's burden, so Opus's lead shrinks and does not turn; V2's bars do not move. A dash that Sonnet writes as a lone stretch stroke stays charged, 1 character a mark |

Open for proposal:
- Nothing more. The names (R-31), the page and how a chosen title reading fills the title's parts, as built: CLAUDE_V3_BUILT
  §3.1, §3.4, §3.5 and §4.2.
Out of scope (home): the holdout (S-13, S-30); the 5.6 models (I-61); image settings (S-16, D-33); the prompt files' line ends
  (I-62, S-18); the canary's script and its 5 items (S-30, I-20); any change to a prompt, a schema or a metric.
Acceptance criteria:
- AC-1 [integration, stub] (round 1) the blind run: S-15's plan leaves raw/ alone, marked finished; the terminal shows totals
  and no item, setup, outcome or time of one call; after a stop it goes on; a finished plan is refused; scoring is a
  command of its own; S-14's and S-37's plans print and score as before. [static] the real dry run still prints plan
  98d6d73fe329, 477 calls and $18.18.
- AC-2 [unit] (round 1) definitions 1 to 12 on synthetic scores, every limit met and then passed by one: lost item-runs, a
  model failure, a second measurement passed and failed, a looped page that passes G-R and fails G-A, null truths, an
  invented keyword, the strokes of item10. [eval, no call] definition 9's bars from V2's stored outputs.
- AC-3 [unit] (round 1) definitions 13 to 15: the margin against an example worked by hand, its floor, every step at its
  threshold and one below, the last tie, a mixed pairing adopted and refused, no pairing passing; the setups' order never
  changes the pick.
- AC-4 [unit] (round 1) definition 17 on cases where the three rules pick differently, 18 and every other report-only line
  on cases whose answer is known.
- AC-5 [integration] (round 1) the whole decision on S-37's stored run with its setups under random codes: it runs to its end
  and prints counts only, whose totals equal the published ones.
- AC-6 [unit, integration] (round 2) places and events: 5 of 9 and 4 of 6 shown, one fewer not; runs that disagree among
  themselves not; both models' readings on one card; item01's 5 spans always, in both drafts' readings, "cannot tell" there
  accepting either reading for both models and V2, and nowhere else; every kind of event from one run. On S-37's run a count
  only, beside the 7 places and item10's year of `[DOC r53]`.
- AC-7 [integration] (round 2) the page, the save log and the terminal hold no model, setup, draft or reference mark; the order
  is random and repeatable; the four answers are kept, append-only; scoring refuses while a place is open. [manual] looked
  at in a browser on synthetic data.
- AC-8 [unit, integration] (round 2) ds@v2.1 from the answers: written only if a value changed, read back through its
  manifest, which names ds@v2's; ds@v2 untouched; "neither" and "cannot tell" change no value and are listed, item01's 5
  spans the one exception, in the scoring alone (definition 16).
- AC-9 [eval, live] (round 3) the run finished: item-runs, calls, cost, time, failures and losses as totals; a second
  measurement or a repeated setup if definitions 4 and 5 ask for one; the places as a count.
- AC-10 [manual] (B) the owner has answered every place.
- AC-11 [eval] (round 4) gates, selection, r19's pick and every report-only line on ds@v2.1 beside ds@v2, with n,
  denominators and run ids; the gates and the pick counted again by a script that shares no code with them.
- AC-12 [static] (round 4) the decision record, provisional until S-30; settings.toml names the chosen setups, the timeout and
  the production cap (I-57) once the owner has accepted them.
- AC-13 [static] (each round) ruff, format and mypy clean; pytest with `-X warn_default_encoding` green; `uv lock --check`;
  modules ≤ 400 lines; `git status --short` only Touches; the R-12 count; doc lint PASS; [manual] the owner reports both
  CI jobs green.
Evidence to show: the AC commands with output; the plan id and run ids; the report with the pick, r19's pick and this table;
  the R-12 count per round.
Rollback: revert the PR; settings.toml back to its starting values undoes the choice alone; ds@v2 is never changed and
  ds@v2.1 is a folder of its own; raw/ stays on the Mac.
Stop conditions: a premise false (the dry run prints another plan id, a gate that S-37's stored run cannot go through); any API
  call in rounds 1, 2 and 4, or in round 3 before the owner's Console figures are in its prompt (R-19); credit or headroom
  under $36.36; a price changed on Anthropic's page; a run that cannot start by 2026-12-28; the cap, an abort, or a stopped
  run not gone on from the same day; a setup's name seen beside an outcome, a score or a reading before the sitting is over
  (reported, and the owner decides); a rule found wrong once a result was seen (nothing is repaired without the owner's
  decision and a deviation row); a change to a prompt, a schema, a photo or, before round 4, a settings value; a new
  dependency or a CI change; real values in a test, log, doc or committed file beyond R-10's eval/ exception. R-12 and the
  doc sizes never are.
Touches (expected): round 1, as built: evals/{run, runner, records, stored, named, item_scores, rescore}.py, the new
  evals/{blind, followups}.py and evals/decision/, their tests and those of the scorer and the runner; round 2, as built: the
  new evals/sitting/, evals/{words, local_page}.py and evals/ds_v2/{spans, copies, contract}.py, changes in evals/{dataset,
  followups, run}.py, evals/ds_v2/{__main__, correction, page, write}.py and evals/decision/{__main__, extras, gates, parts,
  readings, report}.py, their tests and those of the kit's page, `reopen` and the blind run;
  round 3: eval/runs/ (raw/ only, gitignored); round 4: eval/ds-v2.1/ if a value changed, the run folders,
  settings.toml with its comments and tests; each round: the CLAUDE.md header, CLAUDE_V3.md, CLAUDE_V3_BUILT.md, the newest
  HISTORY file. Must not touch: eval/item*/, eval/ds-v2/, eval/manifest.json, the stored eval/runs/ files, the prompts,
  schemas.py, the rest of libtool/, .github/, .claude/settings.json, pyproject.toml, uv.lock, backend/.env, data/, the V2
  runtime.
Rounds (R-12; counted lines with tests and docs, estimated from the sizes of like modules, since S-14's three rounds ran 2.7
times their estimates in all; both build rounds pass R-12's aim of about 600, and a finer split would only add commits):

  | Round | Who | What it produces | Estimate |
  |---|---|---|---|
  | 1 build, no call | Claude Code | the blind run; pairings, gates, selection, r19's rule and the report-only lines; S-37's run through them, masked | about 1,900; 3,601 counted |
  | 2 build, no call | Claude Code | the places and events, the blind page, ds@v2.1 from its answers | about 1,300; about 2,500 at round 1's pace; 4,944 counted |
  | A | the owner | the commits, the Draft PR and its CI; the §3.4 Console check, its figures in round 3's prompt | 0 |
  | 3 measure, paid | Claude Code | the run, any second measurement, the places found and the page served | about 150; 135 counted |
  | B | the owner | the blind sitting | 0 |
  | 4 measure, no call | Claude Code | ds@v2.1 if a value changed, the scores, the choice and its record; STATUS In review | about 450; 240 counted |
  | follow-up | Claude Code | the owner's four answers, settings.toml, one live check, the last PR text | not planned; 290 counted |

  The run needs round 1 only: if round 2 is not committed by 2026-12-27, round 3's run comes first and the page after it
  (owner, decision 3 of `[DOC r56]`).

STATUS · written 2026-12-24 on v3-step-15-model-decision, updated 2026-12-26 · rounds 1 to 4 and the follow-up, In review
Merged: —
Result: Opus 5.5 at effort low reads both parts: the owner's choice, by the order fixed before the run (D-36), provisional until S-30; the models are level: all pairings pass, 1 character in 45 item-runs decided
Evidence: - r1 (`[DOC r56]`) [integration, stub] AC-1 12 cases, [unit] 7 · [unit] AC-2 25, AC-3 19, AC-4 9 · [integration] the scoring command 9, AC-5 S-37 masked: the published totals · [eval, no call] AC-2's bars
  - r2 (`[DOC r57]`) [unit] AC-6 26 and 16 cases, AC-7 15, AC-8 11 · [integration] AC-7 10, AC-8 9; S-37's run counted once: 13 cards · [manual] AC-7, Claude Code on synthetic cards
  - r3 (`[DOC r58]`) [eval, live] AC-9: s15-named-20261224T140514Z, 441 item-runs, 477 calls, $16.49; s15-second-20261224T153135Z, 81 item-runs, 87 calls, $3.00; none lost or failed · 14 cards
  - r4 (`[DOC r59]`) [manual] AC-10: 14 of 14 cards answered, 3 change ds@v2, all on item10: ds@v2.1 written (AC-8) · [eval] AC-11, once: s15-decision-20261226T104718Z
    on ds@v2.1 (ds@v2 beside it), edit_burden@v3, n = 45: 0.178 against 0.200 characters an item, margin 1.0; counted again by separate code: equal
  - follow-up (`[DOC r60]`) [static, unit, integration] AC-12: D-36 Accepted; settings.toml, 9 pinned cases failing first · [integration, live] the live check held under the new timeout, $0.0028 (R-28)
  - each round [static] AC-13: ruff, format, mypy (192 files), pytest 1,893, `uv lock --check`, doc lint PASS · R-12 r1 3,601, r2 4,944, r3 135, r4 240, follow-up 290
Not verified: the pick on other theses (S-30); a real page sent under the new cap and timeout; what Anthropic billed (the Console); CI on the follow-up's commit
Deviations from spec: definition 15's order (`[DOC r56]`) · definition 16, AC-6, AC-8 (`[DOC r57]`) · r1, r2: files beyond the Touches, listed there now
  · r3: the Console check is the owner's word (decision 2 of `[DOC r58]`); the second measurement began 31 min after the run, not directly
Scope proof: `git status --short` → the Touches and the docs (follow-up: settings.toml, 5 test files); untouched: the prompts, schemas.py, the rest of libtool/ and eval/, .github/, the lock, backend/.env, data/, V2
Current-truth updates: BUILT §3.1, §3.3 to §3.5, §4.2, §4.5, §4.6, §4.14; CLAUDE_V3 §3.1, §3.2, §3.4, §4.15     Decisions: D-31, D-34 amended, D-36     Follow-ups: closed I-06, I-57; opened I-62, I-63
Later evidence (r57, 2026-12-24): CI green on r1's commit cea5382, both jobs (PR #34, a Draft; read with `gh`)
Later evidence (r58, 2026-12-24): CI green on r2's commit cd3cb11, both jobs (the owner; read with `gh`)
Later evidence (r59, 2026-12-26): CI green on r3's commit 6ca507b, both jobs (read with `gh`)
Later evidence (r60, 2026-12-26): CI green on r4's commit dcb32d2, both jobs (read with `gh`)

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
