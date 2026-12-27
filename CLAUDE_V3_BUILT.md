# CLAUDE_V3_BUILT.md — Library Tool V3 · As built (current truth)

Doc set revision: r72 · 2026-12-27 · Plan of record: CLAUDE_V3.md · Rules: CLAUDE.md (auto-loaded)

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
- ds@v2's adjudication and `write`, S-12 round 3: moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- ds@v2 itself, written on 2026-12-22 in S-12 round 4 (`[DOC r50]`; counts and ids only): 15 references in
  eval/ds-v2/itemNN/expected.json under field-contract@v2 and eval/manifest.json (SHA-256 856e3b6d…), read back through
  it; 18 pages, 8 Arabic and 10 English; keywords on 01, 02, 09 and 10; two supervisors on 06 and 09; no supervisors,
  college or department on the books (13, 14, 15); no year on 14. None of the 60 decisions was refused; the tatweel rule
  changed two units, item03/supervisors and item13/title, whose Hijri marker keeps its own. Every ds@v1 defect above is
  repaired (`[I-05 CLOSED]`), and one more: item13's year in ds@v1 holds the range printed in the title
  (`[CORRECTION r50]`). ds@v1 is unchanged (git).
- item01's 5 spans decided again and the five pages read in full (`[I-60 CLOSED]`):
  moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- ds@v2.1, the current version, written on 2026-12-26 (S-15 round 4, `[DOC r59]`; counts and ids only): 15 references in
  eval/ds-v2.1/ and its manifest (SHA-256 0571f2c7…). The owner answered the blind sitting's 14 cards: 11 keep ds@v2's
  reading, item01's 5 spans among them, 3 change it, all on item10: one stroke in place of three after the year's Hijri
  marker, a dash's length in the page's header and one in the keywords; none "neither" or "cannot tell". Nothing else differs
  from ds@v2 but the dataset's name and the provenance.
- How ds@v2.1 is made (evals/sitting/corrected.py): moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).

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
  fails a check of §3.4: item04's, 11 words in a row missing (the metric printed 8, I-84). On ds@v2.1 (s15-v2-baseline-20261226T105536Z, `[DOC r59]`)
  each of these numbers is the same, so §3.4's bars are too.
- Of the 24 lenient misses, 13 hold the right words in V2's older form: a rank or label kept in 7 supervisors and 2
  authors, the printed month kept in 2 years, a space before the calendar markers of 2 years (09, 15). The other 11: 4
  empty (the college and department of 05 and 11) and 7 misread or incomplete (the titles of 02, 04 and 10, 10's
  author, the supervisors of 08 and 09, 04's year).

3.4 Decision rule (D-31), measured. The tokens and costs of S-04 and S-37:
  moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- S-37's stored run on ds@v2, what S-14's rules changed on it, V2 beside it (superseded by S-15's runs, below):
  moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- The year rule's A/B (S-14 round 3), which kept the rule: moved verbatim to HISTORY `[DOC r55]` (CLAUDE.md §5 item 12).
- The code that decides (evals/decision/) and the blind sitting (evals/sitting/), as built in S-15: moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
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
what definitions 4 and 5 of `[S-15 RECORD]` still ask for (`s15-second-<UTC time>`, `s15-again-<UTC time>`), saying how many setups,
never which. The scoring (evals/decision/) refuses before the owner's sitting is over and while such runs are owed; then it
writes each run's run.json, scores.json and report.md, and the decision into `s15-decision-<UTC time>`. From then on
`rescore` reads such a run as any other.
S-15's sitting files, its two paid runs and the older runs scored again on ds@v2.1, by run id:
moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).

## §4 Architecture (as built)

4.1 Shape. Built in S-18 round 4 (libtool/main.py, libtool/api/app.py).
- One command (§4.2) starts the program, in this order: settings, console log, DATA_DIR, instance lock, log files, the
  database (checked, backed up, upgraded), today's backup and, last, the port. What fails on the way ends it with exit code
  1 and one CRITICAL line with a code of §4.12; whatever was open by then is closed, the lock last.
- "the program runs; stop it with Ctrl-C", with its address, is logged only once it answers. Ctrl-C, SIGTERM and, on
  Windows, Ctrl-Break all end it the same way, during the start too: a backup under way is waited for, the database is
  closed, exit code 0.
- The program opens the port itself, so that a refusal has a code (CONFIG_INVALID, `server.port`). One that an ending
  program still has is waited for, up to `busy_timeout_ms`.
- uvicorn is told what it would else take from the environment: one worker, asyncio, h11, no websockets, no access log, no
  Server header, no trust in proxy headers.
- While it runs, the app looks every `backup_check_minutes` (60†) whether today's backup is there and makes it when it is
  not.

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
- S-15's blind sitting (S-15 round 2; the Mac only, never CI; no call, no key), in `backend/`, once nothing is owed. S-15's is over since
  2026-12-26: for it `serve`, `find` and `write` refuse now, and `count` still runs:
  `.venv/bin/python -X warn_default_encoding -m evals.sitting serve --step S-15` makes the cards and serves the page on
  127.0.0.1, port 8765 (`--port`); every answer is saved at once, Ctrl-C stops it and the same command goes on. `... find
  --step S-15` makes the cards and counts them; `... write --step S-15` (`--dry-run`) writes ds@v2.1 when an answer changed
  a value; `... count --run <run id>` counts what the search finds in a run scored before, numbers alone
- Rescore and the V2 baseline (S-12; the Mac only, never CI; no call, no key), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m evals.rescore --run <run id> --dataset ds@v2` (or ds@v1; the run's
  gitignored raw/ is needed) and `.venv/bin/python -X warn_default_encoding -m evals.baseline`; `--step S-14` on either
  names the new run's id, and either takes `--dataset ds@v2.1`
- ds@v2 kit (S-12; it ran, and its `write` refuses now): commands moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- Start the program (S-18 round 4), in `backend/`: `.venv/bin/python -m libtool.main`, on Windows `.venv\Scripts\python -m libtool.main`.
  DATA_DIR, an existing folder outside the repository, comes from the environment or backend/.env; no key is needed; Ctrl-C
  stops it. It listens on 127.0.0.1:8000 and answers /api/health and /api/health/ready (§4.9)
- Migration check (S-18 round 2, AC-6; the Mac only, by hand, never CI; no call, no key), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m scripts.migration_check ../data/library.db` copies the V2 database into a temporary
  folder, runs the program's own upgrade on the copy, compares every V2 value, restores the upgrade's backup over the copy (round 3),
  compares again and deletes the copy; it prints counts and fingerprints only
- Restore a backup (S-18 round 3; by hand, with the program stopped and no other program holding library.db open), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m scripts.restore` lists the backups in DATA_DIR/backups and BACKUP_DIR, the newest first, and
  says which are damaged or cannot be read; with a name from that list it brings that one back and keeps the replaced database in DATA_DIR/replaced-<time>

4.3 Backend modules.

| Module | Built |
|---|---|
| settings | S-11: the `[extraction]` table (libtool/extraction/settings.py: each call's model, effort, thinking mode and output cap, §2's share, the flags' thresholds), each model checked against the price table; built in S-07: `load_settings` reads settings.toml, named environment variables and backend/.env and raises CONFIG_INVALID listing every problem; S-38: the `[logging]` table (`level`); S-10: the `[provider]` table (base URL, deadlines, the dated price table), `PROVIDER_BASE_URL`, `PROVIDER_PROXY_URL` and `PROVIDER_CA_FILE`, every name starting `ANTHROPIC_` refused (`refused_names`, which the provider client's factory also applies to the process environment, S-10 round 3), and `require_provider_key` for the provider client's factory; S-18 round 1: the `[server]` table (host, a loopback address, never a name; port, 1024 or higher), `DATA_DIR` (libtool/server_settings.py: absolute, a folder, never the repository's data/ or anything inside it, links and another spelling seen through) with `require_data_dir` for the server alone, which wants the folder to exist and never makes it; the files' size and number in `[logging]`; the two files read in libtool/settings_files.py: one that is not UTF-8, a comment behind a value in .env, a key with anything but printable ASCII, and a CA file or DATA_DIR in settings.toml are refused by name, never by value; S-18 round 2: the `[database]` table (`busy_timeout_ms`), and a DATA_DIR given as a network path (`\\server\...`) refused before the disk is asked (I-93); round 3: `daily_backups_kept` and `upgrade_backups_kept` (30 and 10; 1 to 1,000), and `BACKUP_DIR`: optional, absolute, outside DATA_DIR and the repository's data/, a network path or a missing folder allowed, never from settings.toml; round 4: `backup_check_minutes` in `[server]` (60; 1 to 1,440), and a settings.toml or .env that is there but cannot be read refused by name |
| api | built in S-18 round 4 (§4.9 to §4.12): the app (`create_app`; api/app.py), what surrounds every request (`LastCatch`, `RequestLine`, `SecurityHeaders`; api/middleware.py), the error answers (`ErrorCode`, `error_answer`; api/errors.py) and the two status pages (api/health.py) |
| extraction | built in S-08: §2's language rule (`derive_language`) and metadata validation (`validate_metadata`); S-11 round 1: the draft schemas (MetadataV1, AbstractPageV1), the shape of their output (`validate_metadata`, `validate_page`), the flags (`metadata_flags`, `page_flags`, `is_suspect`) and the compositions (`compose_title`, `compose_year`, `choose_form`, `compose_metadata`, `compose_abstract`); round 2: the prompt files and their loader (`load_prompt`) and the service (`ExtractionService.extract` → `ItemResult`); round 3: two_languages_on_page (`holds_two_languages`) and the `language` passed in kept as the fallback (decisions 1 and 2 of `[DOC r30]`); proved live on both models (scripts/smoke.py, `[DOC r30]`); round 4: the catalogued fields composed without tashkeel (`strip_tashkeel`, the tashkeel rule (a) of `[DOC r31]`); S-12 round 4: title, author, supervisors, college and department without tatweel, a Hijri marker's in a title kept (`strip_tatweel`, field-contract@v2, `[DOC r50]`); S-14 round 1: the loop rule and the keywords' flag (§4.4); round 2: a trial's prompt version, its suffix after the number; round 3: prompts and schemas v1 frozen (§4.4); S-18 round 1: the loader knows each prompt file's SHA-256 (`KNOWN_SHA256`) and refuses any other bytes; a new version adds its row |
| provider | built in S-10 round 1: the cost of a call (`cost_micro_usd`); round 2, on plain data, no SDK import: the request contract (`build_arguments`) and the outcome classifier (`read_envelope`, `wants_schema_check`, `classify_response`, `classify_failure`); round 3: the retry policy (`second_attempt_wait`), the client (`build_client`, `ProviderClient.send`, `output_schema`: the one module that imports the SDK, public names only, decision 1 (b) of `[DOC r24]`) and the adapter (`Adapter.call` → `CallResult`, one log line per attempt); round 5: proved live on both models (scripts/live_check.py, `[DOC r26]`) |
| images | built in S-09: `sniff_format` and `decode_image` (pixel limit, orientation, 8-bit RGB, no metadata), `normalize_image` (Claude's size per slot, JPEG, thumbnail), `decide_crop` (the page crop, each side at a verified page edge), `normalize_image_async` (the decode timeout) |
| records | built in S-08: duplicates and the CSV export, pure |
| auth | built in S-08: password hashing (`passwords`) |
| domain | built in S-08: Levenshtein and 1 − CER (`edit_distance`) |
| db | built in S-18 round 2 (§4.8): the lock (`InstanceLock`), how a connection is opened (`connect`), the migrations (`load_migrations`, `checked_version`, `upgrade`; db/sql/), the open database (`open_database` → `Database.writing()`, `.reading()`, `.back_up_daily()`, `.close()`) and its failures (`DatabaseError`); round 3: the backups (`Backups`, `backups_in`, `is_whole`; db/backup.py), the restore (`restore`; db/restore.py) and the wait for a file that Windows says is in use (`until_free`; db/waiting.py); round 4: every file operation there waits, and `Database.is_current()` for readiness; it knows nothing of HTTP |
| observability | built in S-38: the redaction, pure (`redact`, `redact_fields`, `redact_text`), and the console log (`configure_logging`, `reset_logging`, `write_startup_error`; §4.11); S-18 round 1: the log files (`open_log_files`), the fixed line for a line that cannot be written, a home folder's path as `~` (§4.11); round 4: what a log line says about an error nobody expected (`fault`; observability/faults.py) |

4.4 Extraction pipeline.
- Image normalization per slot (pure functions; parameters in settings; blocking work off the event loop, R-32):
  1. Detect by content: JPEG, MPO, PNG, WEBP, and HEIF through the decoder of D-28; anything else is rejected. Pixel
     limits are checked at open, before decoding (about 64 MP†); the decoder's own security limits stay on. Decoding
     has an await timeout; a breach is logged (a running thread cannot be stopped).
  2. The request body cap is not built yet (CLAUDE_V3 §4.4, S-20).
  3. Apply EXIF orientation, then strip all metadata (EXIF, GPS, XMP). Convert to 8-bit RGB (alpha flattened on white).
  4. Crop to the page† (automatic, per side, with a margin; a side keeps the border when unsure; Pillow only, no crop
     library: S-09 Q2), then resize, never enlarging, so that the long edge ≤ 2576 px and ⌈w/28⌉ × ⌈h/28⌉ ≤ 4,784
     visual tokens (Claude's high-resolution tier); per-slot targets† at or below that cap; check both. The raw photos
     (up to 8064 px) exceed the API's 8000 px maximum and are never sent unresized; each JPEG ≤ 10 MB once
     base64-encoded, as the API counts it (about 7.5 MB of JPEG bytes).
  Built in S-09 round 1: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
  5. No enhancement by default; CLAHE or sharpening only as a measured A/B option (V2: it cost OCR accuracy).
  6. Encode JPEG (quality 85–90†); return the normalized image, a thumbnail of about 480 px and the original's
     SHA-256, format, byte size and dimensions. Storing the two and deleting the original: not built yet (CLAUDE_V3 §4.4, S-20).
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
  still sends its own 16,000 (evals/runner.py; below the SDK's non-streaming ceiling of about 21,333), to be
  repaired before the measuring tools' next paid run (I-64).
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
  maps the status, `error.type`, `error.details.error_code` and message prefixes to the §4.12 codes (an image refusal by the word
  "image" anywhere in the message, on purpose: `[DOC r26]`), tested on recorded fixtures (a second 504 or timeout → PROVIDER_TIMEOUT). Backoff: honour `retry-after` up to 20 s (longer → no automatic
  retry; the outcome is shown as retryable), otherwise 2–4 s with jitter. Every attempt is logged and may be billed (no
  idempotency key was found for the Messages API).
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
  enforces these relations; the eval uses the same times (its cap: 4.5). What ends at the job's deadline: not
  built yet (CLAUDE_V3 §4.7, S-21).

4.8 Data model. Built in S-18 rounds 2 to 4 (libtool/db/).
- The file is DATA_DIR/library.db, V2's own name, so a V2 file is copied there as it is. V2's real file is refused where it lies,
  a hard link to it too, and library.db may not be a symbolic link.
- One process per DATA_DIR: the system's lock on DATA_DIR/instance.lock, held as long as the process runs and gone when it ends,
  however it ends; the file stays. A second start waits up to `busy_timeout_ms`, since the first one may be ending, then says
  INSTANCE_LOCKED and ends; it opens neither the log files nor the database. On Windows a virtual
  environment's python.exe is only a starter and the program its child: when the starter is killed, the program holds the lock a moment longer.
- The start checks before it changes anything: `quick_check`, the version (`user_version`), every table and index by its text, and the
  migrations' SHA-256 in `schema_meta`. A file that is damaged, foreign, changed, from a newer program or not writable is refused
  (DATABASE_UNUSABLE) and keeps every byte, its `-wal` too: closing a connection writes a WAL back only once the file is known to be ours.
- After a crash the first start empties `library.db-shm`. Windows refuses that while any program has it mapped into memory (a virus
  scanner, or a killed program that is still ending); macOS and Linux do not. The start tries again for up to `busy_timeout_ms`, then
  ends as DB_BUSY with nothing changed. SQLite itself does not try again there (SQLITE_IOERR_TRUNCATE; `[DOC r69]`).
- Every other operation on a file waits in the same way (db/waiting.py; decision 1 of `[DOC r72]`): opening, locking,
  copying, reading, renaming, deleting, making a folder, the log files' opening too. Only an old backup in use is left for
  the next turn. After the wait the message says "another program may be using it, or this account may have no right to it",
  since Windows gives one answer for both, and never damaged or unusable. Then: a start or a restore ends as DB_BUSY with
  nothing changed; a daily backup that cannot be read is made again; a restore takes the good copy of the other folder; the
  list says "cannot be read". A read-only library.db is refused at once.
- The writer opens the WAL before any reader and lets go of it last, so after a clean end library.db stands alone.
- The upgrade: every missing migration in one transaction, after a backup made inside it and checked (sound; the same version, tables
  and row counts). A failure or a kill at any point leaves the file as it was, and the error names the backup. A new file has no backup:
  nothing was there. Migrations: 0001_v2_tables.sql (V2's two tables, word for word), 0002_v3_columns.sql (`schema_meta`, `users`' three
  and `records`' four new columns, all nullable). A merged migration file never changes; a new one is a file and a row of `KNOWN_SHA256`.
- V2's rows: a file with exactly one account makes it admin and the owner of every record; with none or several, nobody gets a right or
  a record by guess. Their `created_at_utc` stays NULL: V2 stored its machine's clock without a time zone.
- `writing()`: the one writing connection, a turn at a time; everything inside is stored together or not at all. DB_BUSY when no turn
  comes, or another program holds the file, within `busy_timeout_ms`; else DB_ERROR with SQLite's name for the error. `reading()`: a
  read-only connection that sees one state throughout and is never held up by a write.
- SQLite replays a `library.db-wal` that a crash left behind over whatever file has the name library.db. The start refuses that for a file
  without the mark of a WAL: V2's, and every backup, which is made without it. The restore moves the side files away.
- A missing library.db is a new database only where nothing speaks of an older one: with backups in DATA_DIR/backups or BACKUP_DIR, a WAL, a
  journal or a stopped restore the start refuses (DATABASE_UNUSABLE) and names the restore command (decision 1 of `[DOC r70]`).
- Backups: `library-<UTC time>-<daily or before-upgrade>-<16 digits of the file's SHA-256>.db` in DATA_DIR/backups, made by SQLite while the
  file is in use, read back and checked before it gets its name. The digits show a changed letter, which SQLite's check does not. One a day
  (UTC), none while there is neither an account nor a record (decision 2 there). After each new one the oldest of its kind go, so that 30
  daily ones and 10 from before an upgrade stay; never the new one, never a file of another name, nothing when the backup failed.
- BACKUP_DIR gets each backup byte for byte, read back, with the same turn-over; one BACKUP_DIR for each DATA_DIR. A failure there, or of the
  daily backup, stops nothing: a log line and `backups.problem`, which readiness shows (§4.9); the app's next look makes up for it
  (§4.1). Without the backup before it no upgrade runs.
- The restore needs the instance lock. It copies the backup to `library.restoring` and checks it, deletes `library.db-shm`, moves library.db,
  then its `-wal` and `-journal`, into DATA_DIR/replaced-<UTC time>, and last gives the copy the name library.db. Stopped at any point, the old
  database starts as before, or the start is refused until the same command has ended it. A damaged, renamed or missing backup, or one from
  a newer program, changes nothing. The program never deletes a replaced folder.
- Measured (2026-12-27, the Mac): V2's real database, on a copy, twice: 9 records and 1 account before and after, 12 of 12 V2 columns equal in type
  and bytes, both JSON columns 9 of 9 byte for byte, the original's SHA-256 unchanged (`[DOC r68]`; again in
  round 3, and after its backup was restored over the upgraded copy: the same values, `[DOC r70]`).

4.9 API surface. Built in S-18 round 4 (libtool/api/): two routes, and nothing else answers: no documentation page, no
  schema, no redirect for a slash too many, no CORS, no OpenTelemetry whatever the environment says.
- GET /api/health: `{"status": "ok"}`. It runs on the event loop and touches nothing, so neither a backup, a long write nor
  40 worker threads that hang hold it up (tested). Measured on 2026-12-27 on the Mac, the real program with a database of
  623 MB, 20 answers while a backup and a write were both open: the middle one 0.4 ms, the slowest 5.0 ms (with nothing else
  to do 0.3 ms and, its very first answer, 10.5 ms).
- GET /api/health/ready: `status` and five checks, each `ok` with a `problem` in words, never a path or a value: `database`
  (read anew), `migrations` (its version), `settings` (checked again from memory: the data folder, a CA file),
  `provider_key` (is there one), `backup` (the last one's problem, and `age_hours` of the newest). `not_ready` with 503 when
  one of the first three fails; `attention` with 200 when the app works but has no key or a backup failed; else `ready` with
  200.
- An error answer is CLAUDE_V3 §4.9's envelope. `detail` is a fixed sentence; for REQUEST_INVALID it names the fields and
  the rule each breaks, at most 20, a name that the client made up as `?`; INTERNAL has `ref` alone. `ref` is made here,
  never taken from the client. What is no HTTP at all does not reach the app: uvicorn answers it with a 400 of its own, in
  plain text.

4.10 Accounts and security. Built in S-08: the hashing at that cost (libtool/auth/passwords.py; V2's n=2^14 hashes
  still verify); rehash on login and the throttle come with S-19.
- Headers, built in S-18 round 4: `Content-Security-Policy: default-src 'self'; frame-ancestors 'none'` and
  `Referrer-Policy: no-referrer` on every answer, the errors' too.

4.11 Observability and operations.
- The per-attempt line, built in S-10 round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- Redaction, built in S-38: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- Console log, built in S-38 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- The request line, built in S-18 round 4: one INFO line `request` for each HTTP request: `ref`, the method, the route's
  pattern (null when there is none), the status (null when nobody could be answered) and `ms`; never the address, the query
  or the body.
- An error nobody expected, of a request, the start or the hourly look, is logged as `fault`: its type and the places in our
  own files, with what caused it, at most 10; never its text, which could hold a path, a key or a record.
- Log files, built in S-18 round 1: each console line, redacted alike, also goes to
  DATA_DIR/logs/libtool.log. A file that reaches `file_max_bytes` (5 MB†) is renamed to libtool-<UTC time>.log and a new one
  starts; the newest `files_kept` files (10†) stay. One rename, not the chain of numbered ones in Python's own handler: while
  another program holds the file open, Windows refuses the rename, the file grows on and the next line tries again; Python's
  chain would push an older file out at every try. Only files of that exact name are ever deleted.
- A line that cannot be written (a full disk) leaves one fixed line on stderr, the error's type and number, never the message
  or its arguments; when stderr fails too, nothing is raised (I-83).
- A home folder's path (`/Users/<name>`, `/home/<name>`, `C:\Users\<name>`; either slash, or doubled as in a repr) is `~` in every
  value, key, message, traceback and stack (I-50). What stays: the second word of a Windows account name with a space in it, when
  the path ends an unquoted text there.
- Cost from usage fields × a dated price table in settings, built in S-10 round 1 (`cost_micro_usd`: micro-dollars,
  rounded half up; thinking billed as output; a model or geography without a price refused).
- Scripts: the live check (built in S-10 round 5: scripts/live_check.py, by hand on the Mac, never CI);
  the S-11 live smoke (built in S-11 round 3: scripts/smoke.py, by hand on the Mac, never CI; values only in the gitignored
  eval/local/smoke/).

4.12 Error codes. Built in S-10 round 2 and S-11 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12); JOB_COST_CEILING comes with S-22.
- S-18 round 2: DB_BUSY, DB_ERROR, DATABASE_UNUSABLE and INSTANCE_LOCKED (`DatabaseErrorCode`, libtool/db/errors.py); DB_BUSY can end a start or a restore too. Their details are safe
  English: a rule, a version, a backup's name or SQLite's name for the error, never a path or a value.
- S-18 round 4: the codes an answer can hold so far (`ErrorCode`, libtool/api/errors.py): REQUEST_INVALID (422), FORBIDDEN
  (403), NOT_FOUND (404), METHOD_NOT_ALLOWED (405), PRECONDITION_REQUIRED (428), stage `request`; DB_BUSY (503, the one with
  `retryable` true) and DB_ERROR (500), stage `database`; INTERNAL (500), stage null. FORBIDDEN and PRECONDITION_REQUIRED
  have no route yet. Any other 4xx becomes REQUEST_INVALID.

4.14 Testing and CI.
- Unit and integration tests as built, file by file (S-04 to S-15): moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- Live: Built in S-10 round 5 and S-11
  round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- S-18 round 1: tests/unit/test_module_boundaries.py reads every import of libtool/, evals/, scripts/ and tests/ against R-25 and
  §4.3, the extraction's through other modules too, and names what no import shows; test_log_files.py; one test each that
  the requests on the wire keep their exact bytes (test_extraction_service.py: a step that means to change a request writes the
  new values there) and that the server's packages answer through httpx2's `ASGITransport` (test_environment.py).
- S-18's fix round (`[DOC r67]`): test_image_timeout.py sets the event loop's clock itself and checks the order of events; its one
  limit in real seconds counts the shortest of five tries, so a busy machine cannot fail it.
- S-18 round 2: tests/integration/server/, on synthetic files and with real second processes: test_database_start.py, test_database_writer.py,
  test_instance_lock.py, test_migration_check.py; database_world.py and database_child.py serve them. Who waits there waits for the other
  side's word (decision 3 of `[DOC r68]`). Windows' refusal after a crash is acted out on every system; one test holds a real mapping,
  which only Windows refuses, so only its job proves that wait (`[DOC r69]`). An eighth boundary: only libtool/db opens SQLite. The one-try limit of
  test_extraction_flags.py counts the shortest of five tries (I-91).
- S-18 round 3, in the same folder: test_backups.py (the day is passed in), test_restore.py (killed at each of its six changes),
  test_restore_in_use.py (Windows' refusals acted out; real open files, which only its job refuses), test_restore_command.py.
- Its fix round (`[DOC r71]`): on Windows `child` (database_world.py) starts the real Python, not the environment's starter, so that a killed
  program is gone when the test goes on, on which 46 server tests rest; one test checks it.
- S-18 round 4: test_files_in_use.py refuses every file operation of the start, the daily backup, the restore and the list
  in turn, for a moment and for good, on every system (way A of `[DOC r71]`); test_app.py, test_app_health.py and
  test_main.py (the last starts the whole program as a second process, too) with app_world.py; tests/unit/test_faults.py.
- `.gitattributes` (S-18 round 1; I-62): the prompt files and the migrations' SQL files keep LF line ends on every system.
- CI: Built in S-07: `.github/workflows/ci.yml` with
  the jobs backend-linux and backend-windows of S-07's CI item; since S-18 round 1 the Windows job also fails when a prompt file has
  other line ends than LF, since round 2 a migration's SQL file too, and it runs tests/integration/server beside the unit tests; the frontend, contract and E2E jobs come with S-25.

END OF CLAUDE_V3_BUILT.md
