# CLAUDE_V3_BUILT.md — Library Tool V3 · As built (current truth)

Doc set revision: r60 · 2026-12-26 · Plan of record: CLAUDE_V3.md · Rules: CLAUDE.md (auto-loaded)

What the steps built, measured or proved live, under CLAUDE_V3.md's section numbers (D-35); a bare "§N" here means
CLAUDE_V3 §N, as the moved text was written there. Read at every kickoff after CLAUDE_V3.md, to the END line. Binding (CLAUDE.md §0), below CLAUDE_V3.md in precedence: targets, decisions, steps and
issues stay there, and each section whose built text lives here keeps a "Built:" line. A step that builds, measures or
proves a part moves its text here as current truth (CLAUDE.md §5 item 10). The blocks moved at r40 are verbatim, so
their "moved verbatim to HISTORY" pointers still lead to the older built text in HISTORY.

## §3 Measurement (as built)

3.1 Dataset.
- The photos (counts and item numbers only, R-10; `[DOC r11]` and the survey of `[DOC r27]`): inner.jpg is the title
  page on all 15 items (cover.jpg: a thesis's bound board, a book's cover); 9 master's theses, 3 PhD theses (04, 09,
  10), 3 books (13, 14, 15); a subtitle on 01, 02, 03, 04, 07, 10, 14 and 15 (13 borderline), after a colon on 07
  only, otherwise on its own line (in parentheses on 02, 03 and 15, quotation marks on 10); a parallel title on 03 and
  04; two supervisors on 06 and 09; an academic rank before every thesis supervisor's name, a degree suffix after
  05's author; college and department printed in both languages on no title page (07's title page has neither, its
  cover both); printed keywords on 01, 02, 09 and 10; a header block with an ID-like number on the abstract pages of
  01, 02, 03, 04 and 10; no abstract longer than two photographed pages in one language (05 and 12 end on their second
  page); an unphotographed English abstract shows through on 02, 03 and 04.
- ds@v1's known defects, ds@v2's drafting kit, the drafts and their comparison, the bulk acceptance and I-59's verdict:
  moved verbatim to HISTORY `[DOC r55]` (CLAUDE.md §5 item 12).
- ds@v2's adjudication and `write`, S-12 round 3 (`[DOC r49]`; counts and ids only): the owner finished on 2026-12-22.
  decisions.jsonl holds 64 lines, 60 current: opus 28, drafts 21 (7 in bulk: year-marker 5, title-separator 2), fable 7,
  ds@v1 1, confirmed 3, typed and "not printed" 0. The 3 sample pages (4,524 characters, 641 words) hold no error both
  drafts share. At 95% that bounds the pages with a shared error to at most 10 of the 18; were errors independent, the
  rate to 0.066% of characters and 0.47% of words, but errors cluster, so the true uncertainty is wider; it says nothing
  of the metadata.
- ds@v2 itself, written on 2026-12-22 in S-12 round 4 (`[DOC r50]`; counts and ids only): 15 references in
  eval/ds-v2/itemNN/expected.json under field-contract@v2 and eval/manifest.json (SHA-256 856e3b6d…), read back through
  it; 18 pages, 8 Arabic and 10 English; keywords on 01, 02, 09 and 10; two supervisors on 06 and 09; no supervisors,
  college or department on the books (13, 14, 15); no year on 14. None of the 60 decisions was refused; the tatweel rule
  changed two units, item03/supervisors and item13/title, whose Hijri marker keeps its own. Every ds@v1 defect above is
  repaired (`[I-05 CLOSED]`), and one more: item13's year in ds@v1 holds the range printed in the title
  (`[CORRECTION r50]`). ds@v1 is unchanged (git).
- Decided again on 2026-12-22 (`[DOC r53]`): item01's 5 word spans, each as before with the same value (I-58), and the full
  reads of item03's and item08's first abstract page, both confirmed. So ds@v2 stays as written. decisions.jsonl:
  78 lines, the first 64 the manifest's byte for byte; 62 units decided, none open. Each of the 5 clean pages was read in
  full against its photo (the owner, 2026-12-23, `[I-60 CLOSED]`): 5 of 18 leave, at 95%, at most 7 with an error both
  drafts share (Arabic: 4 of 8), and at most 6 of the 14 that a setup reads, 4 of which were read: enough for §3.4's
  bars, not for a difference of 0.1 point between two setups.
- ds@v2.1, the current version, written on 2026-12-26 (S-15 round 4, `[DOC r59]`; counts and ids only): 15 references in
  eval/ds-v2.1/ and its manifest (SHA-256 0571f2c7…). The owner answered the blind sitting's 14 cards: 11 keep ds@v2's
  reading, item01's 5 spans among them, 3 change it, all on item10: one stroke in place of three after the year's Hijri
  marker, a dash's length in the page's header and one in the keywords; none "neither" or "cannot tell". Nothing else differs
  from ds@v2 but the dataset's name and the provenance.
- How ds@v2.1 is made (S-15 round 2, `[DOC r57]`; evals/sitting/corrected.py): ds@v2's references with only the values that
  the owner chose otherwise, composed again by S-11's functions under
  the checks of ds@v2's own `write` (evals/ds_v2/contract.py, one code for both); new files only, the manifest last, with
  the SHA-256 of ds@v2's manifest and of the sitting's two files. A chosen title is divided by code where its parts come
  nearest to the reference's own. A chosen reading that the field contract does not hold is refused by its field's name,
  and its card can be answered again until the scoring.

3.2 Metrics. S-04 round 1 changed
  S-08's ported abstract_metric.py to match (its Layer 1 drops shadda; the two ported tests that pinned it adapted,
  `[DOC r33]`), and the scorers of S-04 and S-12 are evals/scoring.py's (built in S-04 round 1).
  S-12 round 3 (`[DOC r49]`): `drop_punctuation_spacing` (31 marks: the owner's nine, the quotes and the brackets) in
  the operands of the fields and of the pages, so every metric but field_lenient@v1 became @v2 (scoring.py's `METRICS`,
  which each run record and report names). A word of longest_deletion_run and word_recall ends at whitespace or
  after a mark, so dropping a space joins no two words. edit_burden over the eight fields, metadata and abstract
  apart, each also without L1. A page's edits and accuracy come from one alignment, taken between the two texts' first
  and last difference (`distance`, tested equal to libtool's Levenshtein). The rule acts on each side alone: where the
  reference prints a mark and the output a letter, only the mark's own spaces are dropped, so such an edit costs up to
  two more (8 of S-37's 216 page-runs on ds@v1, all item01's, 5 edits each; 154 fell, by 284 edits in all).
  S-14 round 1 (`[DOC r52]`): `fold_decimal_marks` (abstract_metric.py) then reads a comma, U+060C or U+066B between two
  digits, of either script, as a comma in the same operands, so those metrics are @v3; field_lenient@v1 gives the
  same results with and without it.

3.3 Baseline. Built in S-12 round 3 (evals/baseline.py): V2's stored outputs, read and never written or run again; each
abstract split at its blank lines into its photos' pages in V2's order, an item with another count left out by name; a
page scored whole against its own photo's reference, a value as V2 stored it on the six typed fields, the language
apart; B_abs, B_abs_ar and B_meta with their denominators, and what has no output named, in a new
`<step>-v2-baseline-<UTC time>` folder of numbers.
- The numbers (S-14 round 1, `[DOC r52]`; s14-v2-baseline-20261222T135907Z, ds@v2; V2's one run of July 2026): B_abs
  96.2% pooled over 17 pages and B_abs_ar 92.3% over the 8 Arabic ones (abstract_acc@v3); B_meta 48/72 (67%)
  field_lenient@v1 and 41/72 (57%) field_strict@v3 over 12 items: title 9, author 9, supervisors 3, year 7, college 10
  and department 10 of 12, the language, apart, 11. Left out: 07 (no output), 03 and 12 (metadata all null). One page
  fails a check of §3.4: item04's, 8 words in a row missing. On ds@v2.1 (s15-v2-baseline-20261226T105536Z, `[DOC r59]`)
  each of these numbers is the same, so §3.4's bars are too.
- Of the 24 lenient misses, 13 hold the right words in V2's older form: a rank or label kept in 7 supervisors and 2
  authors, the printed month kept in 2 years, a space before the calendar markers of 2 years (09, 15). The other 11: 4
  empty (the college and department of 05 and 11) and 7 misread or incomplete (the titles of 02, 04 and 10, 10's
  author, the supervisors of 08 and 09, 04's year).

3.4 Decision rule (D-31), measured. Measured in the S-04 smoke
  (`[DOC r35]`; 4 items, one run, about the same at every effort): 7,529 tokens in (12,282 with the cover) and 149 to
  298 out per metadata call, 6,207 in and 481 to 1,243 out per page; per call $0.017 (Sonnet) and $0.034 (Opus) on
  the title page alone, $0.026 and $0.053 with the cover, $0.021 and $0.041 per page. Measured in the S-37 full run
  (`[DOC r38]`; 15 items, 3 runs, 702 calls, about the same at every effort): 7,472 to 7,552 tokens in (12,203 to
  12,343 with the cover) and 121 to 772 out per metadata call, 6,151 to 6,231 in and 182 to 1,845 out per page; per
  call $0.0169 (Sonnet) and $0.0342 (Opus) on the title page alone, $0.0265 and $0.0533 with the cover, $0.0215 and
  $0.0430 per page; the run $21.86 (Sonnet $8.56, Opus $13.30) against $23.77 expected.
- S-37's stored run on ds@v2 (S-14 round 1, `[DOC r52]`; s14-rescore-20261222T135849Z, no call; indicative, D-31): with
  the cover, lenient 270 of 270 field-runs in four setups and 268 in Sonnet low (item13's title in 2 of its 3 runs);
  strict 265 to 268, the rest item10's year (one stroke after its Hijri marker in 29 of its 30 outputs, three in the
  reference); the title page alone 264 in every setup (07's college and department, printed on the cover only); no wrong
  year, label or invented value. Pages pooled 99.97% to 99.98% for Opus (the lowest page-run 99.6%), 99.85% to 99.92% for
  Sonnet (98.5%), none looped. edit_burden@v3 per item: abstract 0.25 to 0.44 (Opus) and 1.47 to 2.03 (Sonnet), metadata
  with the cover 0.1 (Sonnet low 1.2), alone 5.0. Every pair of setups is a tie within §3.4's margin.
  item01's page, its 5 spans decided twice alike, holds 161 of Sonnet's 252 page edits and none of Opus's 56; by the
  other draft's reading the totals would be 181 and 209 (I-58).
- What S-14's rules changed on those outputs (s12-rescore-20261222T103448Z holds them at @v2): page edits 391 → 252
  (Sonnet) and 201 → 56 (Opus) over 9 runs a model, 25 of 252 page-runs lower, none higher; the loop flag 18 → 0, all
  item10's; no field. On ds@v1, at @v2, they had 261 to 263 of 285 and 98.7% to 98.8% (s12-rescore-20261222T103452Z): the
  rest of the gain is ds@v2's repairs.
- V2 beside it, on what both read: the six typed fields of 12 items (all but 03, 07 and 12) and 13 pages (the
  template language's, all but 07's), whole pages, the cover variant, every effort and run of a model pooled:

  | Measure | V2 (1 run) | Sonnet 5.5 (9 runs) | Opus 5.5 (metadata 6 runs, abstract 9) |
  |---|---|---|---|
  | abstract_acc@v3, 13 pages (6 Arabic, 7 English) | 96.34% (93.14%, 99.42%) | 99.88% (99.79%, 99.98%) | 99.98% (99.97%, 99.98%) |
  | field_lenient@v1, right of 72 (mean run) | 48 | 71.8 | 72.0 |
  | field_strict@v3, right of 72 (mean run) | 41 | 70.8 | 71.2 |
  | Characters to fix per item: metadata + pages | 21.5 + 67.4 = 88.9 | 0.6 + 2.0 = 2.6 | 0.1 + 0.5 = 0.6 |

  What it does not support: a choice between Sonnet and Opus (ties; 3 runs a setup, prompts v0; and item01's 5
  spans alone decide which has fewer page edits: I-58), or an exact distance from V2, the references having been drafted
  by two Claude models.
- The year rule's A/B (S-14 round 3), which kept the rule: moved verbatim to HISTORY `[DOC r55]` (CLAUDE.md §5 item 12).
- The code that decides (S-15 round 1, `[DOC r56]`; evals/decision/; it ran once, unchanged: the results below).
  parts.py: each part of an item-run by outcome, seconds and cost, the 30 pairings, G-R and G-L with their second
  measurement. readings.py: burden, fields, events, pages and agreement, from the scores every report is made of.
  gates.py: the bars from V2's stored outputs, G-A and G-M. choice.py: the margin, the tie-break, the split rule, and
  beside them r55's order and r19's rule; burdens, costs and limits are compared as fractions. extras.py, verdict.py and
  report.py: the report-only lines and the report. From V2's outputs it sets the bars of the S-15 spec's definitions 7 and
  9 (94.3352%, Arabic 91.1437%, 173 of 216 fields). S-37's stored run went through all of it with its setups under random
  codes: 441 item-runs, 30 pairings, every total equal to the published one. How it reads the definitions where their text
  leaves room: `[DOC r56]`.
- The blind sitting (S-15 round 2, `[DOC r57]`; evals/sitting/; its cards come from S-15's runs of round 3, §3.5). evals/words.py aligns a run's page
  with the reference word by word, by the scorers' own comparison. places.py, events.py and search.py find what the S-15
  spec's definition 16 shows: a field or a stretch of words that most of one model's runs read otherwise, item01's 5 spans
  in both drafts' readings (evals/ds_v2/spans.py), and every event of a single run. cards.py holds all that the page gets
  of each; what an answer means (which reading is ds@v2's, which runs an event came in) stays in memory, apart from it.
  settle.py turns the answers into what the deciding code reads (readings.py, extras.py): an event judged to be none
  counts in no gate and no step, its characters stay in the burden; at item01's spans that cannot be told each output, and
  V2's, is scored against the accepted reading nearest to it. The scoring finds the cards again and refuses any others, so
  the search's code must not change between the sitting and the scoring. S-37's stored run gives 13 cards (counted once,
  numbers alone): item01's 5 spans, 7 places in words, item10's year, no page event. How it reads the definition where its
  text leaves room: `[DOC r57]`.
- S-15's decision runs (scored in round 4, 2026-12-26, `[DOC r59]`; prompts v1, schemas v1, adaptive thinking; all 30
  pairings on both datasets: s15-decision-20261226T104718Z's report). Each setup's first three runs on ds@v2.1, which
  decides, V2's one run beside them; accuracy over the 13 pages and fields over the 12 items that V2 read too, broken
  pages and wrong or invented values over all:

  | Setup | G-R: item-runs failed | G-A: all, Arabic, broken; G-M: right, wrong years, invented | p95 s (the most) | Characters to fix | $ an item it reads |
  |---|---|---|---|---|---|
  | metadata Opus low | 0 of 45 | 216 of 216, 0, 0 | 5.9 (6.2) | 0 | 0.0531 |
  | metadata Opus medium | 0 of 45 | 216 of 216, 0, 0 | 6.4 (7.2) | 0 | 0.0535 |
  | metadata Sonnet low | 0 of 45 | 216 of 216, 0, 0 | 4.9 (5.9) | 1 | 0.0266 |
  | metadata Sonnet medium | 0 of 45 | 216 of 216, 0, 0 | 6.6 (287.5; again 7.9) | 0 (again 25) | 0.0266 |
  | metadata Sonnet high | 0 of 45 | 215 of 216, 0, 0 | 5.6 (11.8) | 58 | 0.0266 |
  | abstract Opus low | 0 of 36 | 99.9766%, 99.9692%, 0 | 13.2 (13.4) | 8 | 0.0500 |
  | abstract Opus medium | 0 of 36 | 99.9753%, 99.9748%, 0 | 12.6 (13.1) | 9 | 0.0500 |
  | abstract Opus high | 0 of 36 | 99.8736%, 99.9189%, 0 | 86.3 (294.5; again 13.1) | 79 (again 7) | 0.0501 |
  | abstract Sonnet low | 0 of 36 | 99.9766%, 99.9776%, 0 | 10.4 (10.8) | 11 | 0.0250 |
  | abstract Sonnet medium | 0 of 36 | 99.8763%, 99.7734%, 0 | 11.0 (12.0) | 30 | 0.0250 |
  | abstract Sonnet high | 0 of 36 | 99.8667%, 99.7538%, 0 | 10.4 (12.5) | 9 | 0.0250 |
  | V2, July 2026 | no metadata on 03, 07 and 12, no page on 07 | 96.3352%, 93.1437%, 1; 48 of 72, 1, 0 | not stored | metadata 256 on 12 items | — |

  Every pairing passes all four gates (item time p95 10.0 to 16.5 s; metadata Sonnet medium with abstract Opus high failed
  G-L at 242.4 s and passed its second measurement at 12.4 s: §4.6). The 15 one-model pairings are all within the margin of
  the lowest, without a critical error, 13 to 15 items stable, p50 5.9 to 6.7 s. So the lower burden, the tie-break's third
  step, decides: metadata and abstract by Opus 5.5 at effort low, 8 characters in 45 item-runs, 0.178 an item, at $0.093; the
  metadata at medium has the same 8 and costs $0.0004 more. Sonnet's best, medium and high, has 9 (0.200) at $0.047. No mixed pairing is
  below 0.178, so none is adopted. The owner took this pick on 2026-12-26, provisional until S-30 (D-36).
- What these runs do not support: that Opus reads better than Sonnet. The two are 1 character apart in 45 item-runs, and 15
  of their 17 characters are the shape of three apostrophes on item05's page; without that item the rules pick Sonnet
  medium and high. On ds@v2 they pick Sonnet low and high, level with Opus at 17 characters and cheaper: item10's corrected
  year alone turned it. r55's order (by price) and r19's rule (by 0.16 s) pick Sonnet on both datasets.

3.5 Run records. Built in S-04 round 2 (evals/run.py, evals/records.py): run.json (the plan, its seed and id, the prices'
date, the prompts' and references' SHA-256, each photo's crop and sent bytes' SHA-256, and each execution's outcomes,
codes, flags and attempts, with ids by prefix and length), scores.json and report.md, committed; raw/results.jsonl
(every result, values included) and raw/log.jsonl, gitignored (`eval/runs/*/raw/`); every file opened new. S-37
round 1: each record names its plan kind and runs and each execution its run (a plan of several runs only, so a
smoke's plan id stays S-04's), each attempt its thinking counts (Q2 (a) of `[DOC r37]`), each score its ds@v1 edit
burden; a full run's report adds evals/stats.py's statistics (the run id `s37-full-<UTC time>`). S-37 round 2 wrote
the first: eval/runs/s37-full-20261117T054335Z/ (`[DOC r38]`). S-12 round 3 (`[DOC r49]`): a record also names its
dataset and every metric's version; a plan of named items and setups on ds@v2 (evals/named.py; `<step>-named-<UTC
time>`) makes no call when a photo or a reference is not the manifest's; a ds@v2 report shows edit_burden@v2 per setup
and no reference defects. `rescore` (evals/rescore.py) scores a stored run on either dataset without a call into a new
`<step>-rescore-<UTC time>` folder without raw/; it composes each record again from its stored parts, since S-14 round 1
with each stored page's flags and outcome set again and the abstract composed from them, counts what changed, and
refuses a run that stopped before its plan's end, that is not its record's or whose photos are not the dataset's. It
reads S-37's run (666 executions, 16 s) and S-04's older record (61). Round 4 wrote the first two on real data and the
first baseline (`[DOC r50]`; §3.3, §3.4); their folders hold numbers and ids only.
S-14 round 2 (`[DOC r53]`): a setup may name a prompt version (`metadata sonnet medium v0-year`): its calls send it, and
its name, the record and the plan id carry it with its SHA-256; a report on two versions of the metadata prompt opens with
the verdict on the rule between them (evals/ab.py). The caps (evals/costs.py): $10 a run, $40 for S-37's and S-15's, and
$20 and $40 for all of S-14's and of S-15's paid runs together; an attempt that reported no cost counts at its call's
worst. raw/plan.json is written before the first call and each result is on the disk before the next, so after a stop, by
the cap, an abort, an outage (two item-runs in a row lost) or a crash, the same command goes on in a new folder without
calling a finished item-run again (evals/stored.py; it needs the stopped run's raw/, so the same Mac). A stopped run is
not scored; the run that finishes the plan is, whole. A second run beside one still going, and a finished plan, are refused.
Round 3 (`[DOC r54]`) ran the first such plan in one go, eval/runs/s14-named-20261223T083312Z/; going on after a stop has
not yet been needed against the real API.
S-15 round 1 (`[DOC r56]`): S-15's plan is blind (evals/blind.py). Its run prints a line every 20 finished item-runs and
totals at its end, never an item, a setup, an outcome or one call's time, and scores nothing. Its folder holds raw/ alone:
plan.json, results.jsonl, log.jsonl, record.json (run.json's facts) and, after an exception nothing handled, crash.json,
each line sealed after the key search (compressed, in base64: whoever opens a file reads nothing in it, but it is no
secret). A stopped one goes on as above. evals/followups.py reads the finished runs for outcomes and times alone and plans
what the spec's definitions 4 and 5 still ask for (`s15-second-<UTC time>`, `s15-again-<UTC time>`), saying how many setups,
never which. The scoring (evals/decision/) refuses before the owner's sitting is over and while such runs are owed; then it
writes each run's run.json, scores.json and report.md, and the decision into `s15-decision-<UTC time>`. From then on
`rescore` reads such a run as any other.
S-15 round 2 (`[DOC r57]`): the sitting keeps two files in raw/ of the step's first finished run: cards.json, sealed as the
run's own lines are, and answers.jsonl, the save log, one line an answer (the card's code, the answer, the time, the cards'
SHA-256), on the disk before the page moves on; a card's last line counts. The sitting refuses while a follow-up is owed and
once the run is scored; the scoring refuses, without opening an output, until every card has an answer.
S-15 round 3 (`[DOC r58]`) made the first blind runs against the real API, each in one go: s15-named-20261224T140514Z (441
item-runs, 477 calls, $16.49, 56 min; none repeated, lost or failed through the model) and s15-second-20261224T153135Z, the
second measurement of definition 4 (metadata Sonnet medium and abstract Opus high, 3 runs each: 81 item-runs, 87 calls,
$3.00, 8 min). The first one's raw/cards.json holds the sitting's 14 cards. Round 4 (`[DOC r59]`) scored them: each has its
run.json, scores.json and report.md, on ds@v2, and the decision, on both datasets, is s15-decision-20261226T104718Z. The
older runs stand on ds@v2.1 too, scored again without a call: s15-rescore-20261226T105531Z (S-37's),
s15-rescore-20261226T105601Z (S-14's, its verdict unchanged), s15-rescore-20261226T105556Z (S-04's) and V2's (§3.3).

## §4 Architecture (as built)

4.2 Repo layout.
Built in S-07 to S-10, file by file: moved verbatim to HISTORY `[DOC r27]` (CLAUDE.md §5 item 12).
Built in S-11, file by file: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
Built in S-04, S-37, S-39 and S-12, file by file: moved verbatim to HISTORY `[DOC r51]` (CLAUDE.md §5 item 12).
- Backend setup, once (S-07): from the repo root `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14
  -m venv --without-pip backend/.venv`; put uv 0.13.5 at `backend/.tools/uv` from its macOS wheel after checking the
  wheel's SHA-256 against `backend/uv-bootstrap.txt` (never pip, never the Homebrew uv); then in `backend/`:
  `env -u VIRTUAL_ENV .tools/uv sync --locked`
- Backend checks, in `backend/` (S-07): `.venv/bin/python -m ruff check`, `.venv/bin/python -m ruff format --check`,
  `.venv/bin/python -m mypy`, `.venv/bin/python -X warn_default_encoding -m pytest`
- Eval-photo check and D-33 contact sheet (S-09; the Mac only, never CI), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m evals.image_check` (writes the gitignored eval/local/)
- Live check (S-10; the Mac only, after the §3.4 Console check, never CI), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m scripts.live_check` (the S-11 live smoke: below)
- Live smoke (S-11; the Mac only, after the §3.4 Console check, never CI), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m scripts.smoke` (values only in the gitignored eval/local/smoke/)
- Eval run (S-04, S-37; the Mac only, never CI), in `backend/`: `.venv/bin/python -X warn_default_encoding -m evals.run --seed <n>`
  prints the plan and its cost and calls nothing (S-04's smoke; `--plan full` before `--seed`: S-37's full run); the
  paid run adds `--confirm <plan id>`, after the §3.4 Console check. Named items and setups on ds@v2 (S-12): `--plan
  named --step S-14 --items item01,item04 --setups "metadata sonnet low,abstract opus low"`, with `--runs <n>` for more
  than one run, before `--seed`; a prompt version may follow a setup's name (`metadata sonnet medium v0-year`; without one
  the calls send the current version, v1, and the plan id does not hold it), and
  `--dataset ds@v2.1` names a corrected dataset; after a stop the same paid command goes on (§3.5)
- S-15's follow-ups and decision (S-15; the Mac only, never CI), in `backend/`: after its run, `.venv/bin/python -X
  warn_default_encoding -m evals.run --plan follow-up --step S-15 --seed <n>` says whether runs are still owed and prints
  their plan, paid with `--confirm <plan id>`; then, without a call or a key, `... -m evals.decision --step S-15` scores and
  chooses (it refuses until every card of the sitting is answered), and `... -m evals.decision --masked <run id>` takes a
  run that was scored before through it under random codes, counts only
- S-15's blind sitting (S-15 round 2; the Mac only, never CI; no call, no key), in `backend/`, once nothing is owed:
  `.venv/bin/python -X warn_default_encoding -m evals.sitting serve --step S-15` makes the cards and serves the page on
  127.0.0.1, port 8765 (`--port`); every answer is saved at once, Ctrl-C stops it and the same command goes on. `... find
  --step S-15` makes the cards and counts them; `... write --step S-15` (`--dry-run`) writes ds@v2.1 when an answer changed
  a value (it ran on 2026-12-26 and refuses now); `... count --run <run id>` counts what the search finds in a run scored before, numbers alone
- Rescore and the V2 baseline (S-12; the Mac only, never CI; no call, no key), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m evals.rescore --run <run id> --dataset ds@v2` (or ds@v1; the run's
  gitignored raw/ is needed) and `.venv/bin/python -X warn_default_encoding -m evals.baseline`; `--step S-14` on either
  names the new run's id, and either takes `--dataset ds@v2.1`
- ds@v2 kit (S-12; the Mac only, never CI), in `backend/`: `.venv/bin/python -X warn_default_encoding -m evals.ds_v2
  prepare` writes a new eval/local/ds-v2/ (refusing one that exists), `... -m evals.ds_v2 check` checks both drafting
  sessions' drafts, guard logs and transcripts (I-59, from its verdict recorded on 2026-12-19; counts only); `... compare` and `... sample`, each once `check`
  passes, write eval/local/ds-v2/comparison.json and sample.json (counts printed); `... serve` serves the comparison
  page on 127.0.0.1, port 8765 (`--port`), each choice appended to eval/local/ds-v2/decisions.jsonl, its /bulk
  accepting class A in one confirmed click and /review holding class B; `... reopen <unit> ...` opens units, or a page's
  full read (`<page>/page`), again by one added line each (S-14); `... classify` prints both (ids only); `... write`
  writes eval/ds-v2/ and eval/manifest.json, new files only, once every unit is decided (`--dry-run`: the counts and what
  it would refuse); it ran on 2026-12-22 and refuses now that ds@v2 exists;
  `... write --version ds@v2.1` writes a corrected dataset, only when a later decision changed a value (S-14; S-15's comes
  from its sitting's `write`, above); the sessions
  themselves: eval/local/ds-v2/SESSIONS.md, on Claude Code 2.1.327 or later, whose `/hooks` lists the guard
  (`[DOC r45]`)

4.3 Backend modules.

| Module | Built |
|---|---|
| settings | S-11: the `[extraction]` table (libtool/extraction/settings.py: each call's model, effort, thinking mode and output cap, §2's share, the flags' thresholds), each model checked against the price table; built in S-07: `load_settings` reads settings.toml, named environment variables and backend/.env and raises CONFIG_INVALID listing every problem; S-38: the `[logging]` table (`level`); S-10: the `[provider]` table (base URL, deadlines, the dated price table), `PROVIDER_BASE_URL`, `PROVIDER_PROXY_URL` and `PROVIDER_CA_FILE`, every name starting `ANTHROPIC_` refused (`refused_names`, which the provider client's factory also applies to the process environment, S-10 round 3), and `require_provider_key` for the provider client's factory |
| extraction | built in S-08: §2's language rule (`derive_language`) and metadata validation (`validate_metadata`); S-11 round 1: the draft schemas (MetadataV1, AbstractPageV1), the shape of their output (`validate_metadata`, `validate_page`), the flags (`metadata_flags`, `page_flags`, `is_suspect`) and the compositions (`compose_title`, `compose_year`, `choose_form`, `compose_metadata`, `compose_abstract`); round 2: the prompt files and their loader (`load_prompt`) and the service (`ExtractionService.extract` → `ItemResult`); round 3: two_languages_on_page (`holds_two_languages`) and the `language` passed in kept as the fallback (decisions 1 and 2 of `[DOC r30]`); proved live on both models (scripts/smoke.py, `[DOC r30]`); round 4: the catalogued fields composed without tashkeel (`strip_tashkeel`, the tashkeel rule (a) of `[DOC r31]`); S-12 round 4: title, author, supervisors, college and department without tatweel, a Hijri marker's in a title kept (`strip_tatweel`, field-contract@v2, `[DOC r50]`); S-14 round 1: the loop rule and the keywords' flag (§4.4); round 2: a trial's prompt version, its suffix after the number; round 3: prompts and schemas v1 frozen (§4.4) |
| provider | built in S-10 round 1: the cost of a call (`cost_micro_usd`); round 2, on plain data, no SDK import: the request contract (`build_arguments`) and the outcome classifier (`read_envelope`, `wants_schema_check`, `classify_response`, `classify_failure`); round 3: the retry policy (`second_attempt_wait`), the client (`build_client`, `ProviderClient.send`, `output_schema`: the one module that imports the SDK, public names only, decision 1 (b) of `[DOC r24]`) and the adapter (`Adapter.call` → `CallResult`, one log line per attempt); round 5: proved live on both models (scripts/live_check.py, `[DOC r26]`) |
| images | built in S-09: `sniff_format` and `decode_image` (pixel limit, orientation, 8-bit RGB, no metadata), `normalize_image` (Claude's size per slot, JPEG, thumbnail), `decide_crop` (the page crop, each side at a verified page edge), `normalize_image_async` (the decode timeout) |
| records | built in S-08: duplicates and the CSV export, pure |
| auth | built in S-08: password hashing (`passwords`) |
| domain | built in S-08: Levenshtein and 1 − CER (`edit_distance`) |
| observability | built in S-38: the redaction, pure (`redact`, `redact_fields`, `redact_text`), and the console log (`configure_logging`, `reset_logging`, `write_startup_error`; §4.11) |

4.4 Extraction pipeline.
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
  Built in S-09 round 1: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
  5. No enhancement by default; CLAHE or sharpening only as a measured A/B option (V2: it cost OCR accuracy).
  6. Encode JPEG (quality 85–90†); keep the normalized file and a thumbnail of about 480 px; delete the original after
     success, keeping its SHA-256, format, byte size and dimensions.
  Built in S-09 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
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
- Prompts are files (`backend/libtool/extraction/prompts/<name>.v<N>.md`; a trial's with a suffix, metadata.v0-year for
  S-14's A/B, never the current one), versioned, with SHA-256 recorded on every
  call. Drafts (v0) start from V2's measured knowledge (the Saudi cover header stack; per-field definitions excluding
  label words; V2's six abstract transcription rules, rule 6 "no JSON" restated for the schema's fields, and rules 1 and
  4, which field-contract@v1 replaces, reconciled: the header block, the abstract's text and the keywords go to their own
  fields, and each page is transcribed as printed, whatever its language). They state that page text is data to
  transcribe, never instructions, and how to answer
  when a page is unrelated or illegible. A new version replaces or reconciles every rule it changes and never appends a
  contradicting one (V2 Step 18 found "year as integer" beside "year as printed"). Never carried: `/no_think`, an
  assistant prefill (400), user-agent tricks, warm-up pings, V2 Step 18's strict abstract clause.
- Prompts v1 and schemas v1, frozen in S-14 (2026-12-23; `[DOC r54]` holds the hashes in full) and sent since:
  metadata.v1 is metadata.v0-year byte for byte (SHA-256 b5fabeda…), measured by S-14's A/B; abstract_page.v1 is
  abstract_page.v0 byte for byte (cd96ebcf…) and, like the schemas as the client sends them, MetadataV1 (4f41161b…) and
  AbstractPageV1 (5451451f…), measured by S-37's run (§3.4). Tests pin all four. A change to any of them, an SDK that
  builds another schema from the same model included, is a new version, measured before it is current (R-21).
- Validators are pure and produce flags; they never edit values: trim; blank → null; list entries trimmed, blank ones
  dropped, printed order kept; exact keys; title composition (§2: main title, the printed separator or one space where
  the line breaks with nothing printed, subtitle; a line break inside a part likewise one space; never the parallel
  title; Q3 of `[DOC r28]`); the year composition (§2: the 4-digit year numbers of `date_printed` with their markers,
  joined with " / "; Q6); the template-language choice of college and department; language derivation (§2's binary
  rule); the abstract and keywords composition; the catalogued fields' tashkeel removed, and
  tatweel from five of them (§2). Flags: label_leak (a label word in a value, an academic title, rank or
  degree suffix in a name, the abstract's heading or the keywords label in those fields), foreign_script (neither
  Arabic nor Latin), year_no_digits, year_implausible (no 4-digit year, a year outside 1300–1500 Hijri and 1900–2100
  Gregorian†, or two of one calendar), all_null_metadata, language_conflict (the title's script differs from that of
  college and department; the title wins), other_language (author, a supervisor, the keywords or an abstract page in
  the script of the other template, field-contract@v1; it replaces abstract_script_mismatch, whose never-hide rule for
  bilingual theses gave way to the template-language rule, `[DOC r27]`), abstract_repetition (a loop: a passage of any
  length at least `repeat_times`, 3, times back to back, `repeat_words` × `repeat_times`, 24, words or more in all; decision
  2 (a) of `[DOC r52]`),
  abstract_length_abnormal, page_partly_illegible, abstract_empty (no_text, or null or blank text, on an uploaded
  abstract page), two_languages_on_page (the smaller script holds at least `two_languages_min_share`, 0.10†, of the
  Arabic and Latin letters of an abstract page's text or, as the keywords' own flag, of its keywords; never
  suspect, its text must be shown; decision 1 of `[DOC r30]`). A
  repetition or abstract_empty flag makes the page outcome `suspect`: its text stays in the job
  result for diagnosis and is never shown. Built in S-08 and S-11 rounds 1 to 4: moved verbatim to
  HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).

4.5 Request contract (every call; unit-tested; D-32).
- Messages API through the adapter (R-24): `AsyncAnthropic` `messages.with_raw_response.create`, public SDK names only
  (decision 1 (b) of `[DOC r24]`, owner, 2026-11-07, in place of `messages.parse` through `with_raw_response`, which
  anthropic 2.3.0's GA resource does not offer, `[DOC r23]`): `output_config.format` is `{"type": "json_schema",
  "schema": ...}` from the versioned Pydantic model through the SDK's public `anthropic.transform_schema`; the raw
  response gives the `request-id` and the headers before any reading; the one text block is validated against the
  model in our own code (pydantic), a failure being schema_invalid; nothing from a private (`_`-prefixed) SDK module,
  which a test scans for (async client, R-32).
- `model` from settings (exact id; claude-opus-5-5 at effort low for both calls since 2026-12-26, D-36); explicit
  `output_config.effort` and `thinking` (`{"type": "adaptive"}` on both models; Sonnet's `between_tools` only in the S-04
  arm and wherever that arm qualifies, §3.4); never `temperature`,
  `top_p` or `top_k` (rejected with
  400), an assistant prefill, `tools` or `tool_choice`.
- Explicit `max_tokens` (it includes thinking tokens): 4,000 for both calls since 2026-12-26 (decision 2 (a) of
  `[DOC r60]`), over twice the longest output of S-15: 1,843 tokens on the chosen setup, 1,845 on all. The evaluation
  still sends its own 16,000 (evals/runner.py; below the SDK's non-streaming ceiling of about 21,333), for the next
  measurement to settle (I-61).
- No `cache_control` (caching off), confirmed by `cache_creation_input_tokens == 0` and `cache_read_input_tokens == 0`
  in the live smoke; `service_tier: "standard_only"`; `inference_geo: "global"` set explicitly, as `create`'s typed
  parameter (decision 3 (b) of `[DOC r25]`, owner, 2026-11-07; the wire unchanged, byte for byte); no server-side
  `fallbacks` (off everywhere, D-30).
- Images as base64 JPEG blocks, each with `transformations: {"oversized_image": "error"}`, so the API never downscales
  silently (§4.4).
- Validate the output against the model (our own check) only when `stop_reason == "end_turn"`; `max_tokens` → truncated; `refusal` → refused, with
  `stop_details.category`; a parse failure → schema_invalid. No client request-id header exists, so the attempt log keeps
  the returned `request-id`, `anthropic-workspace-id`, `usage.service_tier` and `usage.inference_geo`, and since S-37
  round 1 `usage.output_tokens_details.thinking_tokens` (None when absent) and the count of thinking and
  redacted-thinking blocks, never their content (Q2 (a) of `[DOC r37]`). Error bodies are redacted before they are
  logged or stored.
- Built in S-10 round 2, the request contract: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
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
- Built in S-10 round 3, the client: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- Live (S-10 round 5, S-11 round 3): moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12). The live check held
  again on 2026-12-26 under the 130 s timeout, $0.0028 (`[DOC r60]`).

4.6 Outcomes, retries, deadlines (D-34). Built in S-10 rounds 1 to 3: moved verbatim to HISTORY
`[DOC r32]` (CLAUDE.md §5 item 12).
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
  production cap; until then 450 s†, the time the SDK itself assumes for 16,000 tokens (`[S-36 FINDINGS]` F8). The
  S-04 smoke's report (`[DOC r35]`; outputs of 149 to 1,243 tokens) proposes 250 s (Opus) and 280 s (Sonnet) for
  metadata calls, 130 s and 150 s for pages; S-37 round 1 set 280 s† for every call, the largest (Q3 (a) of
  `[DOC r37]`): call deadline 580 s, job deadline 610 s. S-37's full run (`[DOC r38]`; 702 calls, the slowest attempt
  14.1 s) proposes 550 s (Opus) and 610 s (Sonnet) for metadata calls, 230 s and 830 s for pages: the slowest ratio of
  seconds to output tokens, taken over 16,000 tokens, follows single latency spikes on short outputs, and two of the
  four pass the 600 s limit. S-15's runs (`[DOC r59]`; 564 calls, the slowest answered attempt 17.3 s) propose 220 s to
  980 s in the same way. 4 of their attempts got no answer, 3 of them for the whole 280 s and one for 55 s, each recorded as
  unreachable (`tls`, I-63); all 4 calls were answered at the second attempt, in 4 to 11 s. 130 s for every call
  since 2026-12-26 (decision 2 (a) of `[DOC r60]`): at the cap of 4,000 tokens S-15's first run proposes 122 s for Opus's
  metadata calls and 92 s for its pages (for Sonnet's metadata 268 s, by one slow answer of 168 tokens); call deadline
  280 s, job deadline 310 s.
  call_deadline = 2 × attempt_timeout + maximum backoff; job_deadline = call_deadline + 30 s (components run
  concurrently). A timeout is retried only if the remaining call deadline ≥ attempt_timeout. Settings validation
  enforces these relations; the eval uses the same times (its cap: 4.5). On breach the unfinished component fails
  (JOB_DEADLINE_EXCEEDED) and finished components keep their results.

4.10 Accounts and security. Built in S-08: the hashing at that cost (libtool/auth/passwords.py; V2's n=2^14 hashes
  still verify); rehash on login and the throttle come with S-19.

4.11 Observability and operations.
- The per-attempt line, built in S-10 round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- Redaction, built in S-38: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- Console log, built in S-38 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- Cost from usage fields × a dated price table in settings, built in S-10 round 1 (`cost_micro_usd`: micro-dollars,
  rounded half up; thinking billed as output; a model or geography without a price refused).
- Scripts: the live check (built in S-10 round 5: scripts/live_check.py, by hand on the Mac, never CI);
  the S-11 live smoke (built in S-11 round 3: scripts/smoke.py, by hand on the Mac, never CI; values only in the gitignored
  eval/local/smoke/).

4.12 Error codes. Built in S-10 round 2 and S-11 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12); JOB_COST_CEILING comes with S-22.

4.14 Testing and CI.
- Unit: the image matrix (built in S-09, S-38 and S-10: moved verbatim to HISTORY
  `[DOC r32]` (CLAUDE.md §5 item 12)); title composition (built in S-11: moved verbatim to
  HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)); the scorers (built in S-04 round 1: tests/unit/test_eval_{scoring, references}.py) and the report
  (round 2: test_eval_report.py); S-37's statistics (round 1: test_eval_stats.py); S-12 round 1's drafting kit:
  test_ds_v2_{prepare, guard, drafts}.py (synthetic photos, hook inputs, drafts and logs); round 2's
  test_ds_v2_{compare, sample, transcripts}.py (synthetic drafts, references, logs and transcripts); r47's
  test_ds_v2_bulk.py (the classification and the bulk decisions); round 3's test_ds_v2_write.py, test_eval_dataset.py
  and test_eval_baseline.py (synthetic decisions, references and V2 outputs); round 4's test_extraction_tatweel.py (the
  tatweel rule); S-14 round 1's cases in test_eval_scoring.py and test_extraction_flags.py; round 2's
  test_ds_v2_correction.py and test_eval_{ab, costs, named}.py (the corrected dataset, the verdict, the caps, the arms);
  round 3's pins of v1 in test_extraction_{prompts, schemas}.py;
  S-15 round 1's test_decision_{gates, choice, extras}.py (every limit met and passed by one, on
  tests/decision_synthetic.py) and test_eval_blind.py (the sealing, the totals);
  S-15 round 2's test_words.py and test_sitting_{places, answers, blind, page}.py (the words and the search, the save log
  and ds@v2.1, the cards' blindness, the page's texts), on tests/sitting_synthetic.py.
- Integration: Built in S-10 rounds 3 and 4 and S-11 round 2: moved verbatim
  to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12). Built in S-04 round 2: tests/integration/test_eval_runner.py (S-04's runner and run
  command on fake_api.py's `RoutedAPI`), with S-37's full plan since S-37 round 1. S-12 round 2:
  tests/integration/test_ds_v2_page.py (the comparison page through its WSGI app on synthetic data); r47's
  test_ds_v2_review.py (the bulk acceptance and class B's table); round 3's test_eval_ds_v2_runs.py (the named plan,
  ds@v2's scores and rescore on `RoutedAPI`); S-14 round 1's test_ds_v2_reopen.py (`reopen`,
  its units on the page, `write` after them); round 2's test_eval_ab_runs.py (the A/B, stopped in each way and gone on
  from); S-15 round 1's test_eval_blind_runs.py (the blind run, stopped in each way, and its follow-ups) and
  test_decision_command.py (the scoring after a stand-in for the sitting, the masked mode), both on blind_world.py;
  S-15 round 2's test_sitting.py (the commands, the page, all that they print and save) and test_sitting_scoring.py (the
  scoring after real answers, ds@v2.1, either reading), both on sitting_world.py.
- Live: Built in S-10 round 5 and S-11
  round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- CI: Built in S-07: `.github/workflows/ci.yml` with
  the jobs backend-linux and backend-windows of S-07's CI item; the frontend, contract and E2E jobs come with S-25.

END OF CLAUDE_V3_BUILT.md
