# CLAUDE_V3_BUILT.md — Library Tool V3 · As built (current truth)

Doc set revision: r89 · 2027-01-02 · Plan of record: CLAUDE_V3.md · Rules: CLAUDE.md (auto-loaded)

What the steps built, measured or proved live, under CLAUDE_V3.md's section numbers (D-35); a bare "§N" here means
CLAUDE_V3 §N, as the moved text was written there. Read at every kickoff after CLAUDE_V3.md, to the END line. Binding (CLAUDE.md §0), below CLAUDE_V3.md in precedence: targets, decisions, steps and
issues stay there, and each section whose built text lives here keeps a "Built:" line. A step that builds, measures or
proves a part moves its text here as current truth (CLAUDE.md §5 item 10). The blocks moved at r40 are verbatim, so
their "moved verbatim to HISTORY" pointers still lead to the older built text in HISTORY.

## §3 Measurement (as built)

3.1 Dataset.
- The photos as surveyed (S-40, S-30 and S-13 may need them): moved verbatim to HISTORY `[DOC r73]` (CLAUDE.md §5 item 12).
- ds@v1's known defects, ds@v2's drafting kit, the drafts and their comparison, the bulk acceptance and I-59's verdict:
  moved verbatim to HISTORY `[DOC r55]` (CLAUDE.md §5 item 12).
- ds@v2's adjudication and `write`, S-12 round 3: moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- ds@v2 itself, written on 2026-12-22, which ds@v2.1 below corrects: moved verbatim to HISTORY `[DOC r73]` (CLAUDE.md §5 item 12).
- item01's 5 spans decided again and the five pages read in full (`[I-60 CLOSED]`):
  moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- ds@v2.1, the current version, written on 2026-12-26 (S-15 round 4, `[DOC r59]`; counts and ids only): 15 references in
  eval/ds-v2.1/ and its manifest (SHA-256 0571f2c7…). The owner answered the blind sitting's 14 cards: 11 keep ds@v2's
  reading, item01's 5 spans among them, 3 change it, all on item10: one stroke in place of three after the year's Hijri
  marker, a dash's length in the page's header and one in the keywords; none "neither" or "cannot tell". Nothing else differs
  from ds@v2 but the dataset's name and the provenance.
- How ds@v2.1 is made (evals/sitting/corrected.py): moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).

3.2 Metrics. Built in S-04, S-12 and S-14 (evals/scoring.py; S-40 builds their next version from it): moved verbatim to HISTORY `[DOC r73]`
  (CLAUDE.md §5 item 12).

3.3 Baseline. Built in S-12 round 3 (evals/baseline.py), with V2's numbers and what its misses are (S-40 and S-30 need them):
moved verbatim to HISTORY `[DOC r73]` (CLAUDE.md §5 item 12).

3.4 Decision rule (D-31), measured. The tokens and costs of S-04 and S-37:
  moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- S-37's stored run on ds@v2, what S-14's rules changed on it, V2 beside it (superseded by S-15's runs, below):
  moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- The year rule's A/B (S-14 round 3), which kept the rule: moved verbatim to HISTORY `[DOC r55]` (CLAUDE.md §5 item 12).
- The code that decides (evals/decision/) and the blind sitting (evals/sitting/), as built in S-15: moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- S-15's decision runs, every setup's numbers and what they do not support (S-40 and S-30 need them): moved verbatim to HISTORY `[DOC r73]`
  (CLAUDE.md §5 item 12).

3.5 Run records. Built in S-04, S-37, S-12, S-14 and S-15: what a run writes, its caps, going on after a stop, the blind plan (S-40 and
S-30 need it): moved verbatim to HISTORY `[DOC r73]` (CLAUDE.md §5 item 12).
- S-22 round 1 scored the five stored runs again on ds@v2.1, without a call, with the code after its repairs; every value, flag and score is
  the same as with the code before (`[DOC r88]`): s22-rescore-20261230T144722Z (S-04's run), s22-rescore-20261230T144724Z (S-37's),
  s22-rescore-20261230T144731Z (S-14's), s22-rescore-20261230T144732Z and s22-rescore-20261230T144738Z (S-15's first and second).

## §4 Architecture (as built)

4.1 Shape. Built in S-18 round 4 (libtool/main.py, libtool/api/app.py).
- The start in its order, its end, what uvicorn is told, the two hourly looks (S-24 and S-32 need them): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).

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
- Eval run, its plan and its paid form (S-04, S-37, S-12; S-40 and S-30 need it): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
- S-15's follow-ups, decision and blind sitting (over since 2026-12-26; S-40 may need the commands): moved verbatim to HISTORY `[DOC r73]` (CLAUDE.md §5 item 12).
- Rescore and the V2 baseline (S-12; the Mac only, never CI; no call, no key), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m evals.rescore --run <run id> --dataset ds@v2` (or ds@v1; the run's
  gitignored raw/ is needed) and `.venv/bin/python -X warn_default_encoding -m evals.baseline`; `--step S-14` on either
  names the new run's id, and either takes `--dataset ds@v2.1`
- ds@v2 kit (S-12; it ran, and its `write` refuses now): commands moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- Start the program (S-18 round 4), in `backend/`: `.venv/bin/python -m libtool.main`, on Windows `.venv\Scripts\python -m libtool.main`.
  DATA_DIR, an existing folder outside the repository, comes from the environment or backend/.env; no key is needed; Ctrl-C
  stops it. It listens on 127.0.0.1:8000 and answers §4.9's routes at exactly that address; `localhost` in its place is refused (§4.10)
- Migration check (S-18 round 2, AC-6; the Mac only, by hand, never CI; no call, no key), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m scripts.migration_check ../data/library.db` copies the V2 database into a temporary
  folder, runs the program's own upgrade on the copy, compares every V2 value, restores the upgrade's backup over the copy (round 3),
  compares again and deletes the copy; it prints counts and fingerprints only
- The commands that bring a backup back and that set a new password (S-26 and S-32 need them): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).

4.3 Backend modules.

| Module | Built |
|---|---|
| settings | `load_settings` reads settings.toml, named environment variables and backend/.env and raises CONFIG_INVALID listing every problem by name, never by value (settings.py, settings_files.py). The tables: `[server]` (a loopback address, the port, `backup_check_minutes`), `[database]` (`busy_timeout_ms`, the backups kept), `[login]` (when a login ends, how many wrong tries; S-19), `[items]` (the most bytes of a photo and of any other body, and the days a photo is kept; S-20) and `[jobs]` (how many items are read at once, and how soon storing is tried again; S-21), all five in server_settings.py, `[images]`, `[logging]`, `[provider]`, `[extraction]`. From the environment or backend/.env alone: the key, a proxy, a CA file, `DATA_DIR` (`require_data_dir`, for the server and the commands on its data) and `BACKUP_DIR`; every name starting `ANTHROPIC_` is refused. Round by round, with each rule: HISTORY `[DOC r73]` |
| api | built in S-18 round 4 (§4.9 to §4.12): the app (`create_app`; api/app.py), what surrounds every request (`LastCatch`, `RequestLine`, `SecurityHeaders`; api/middleware.py), the error answers (`ErrorCode`, `error_answer`; api/errors.py) and the two status pages (api/health.py); S-19 round 2: the guards (`OwnPage`, `LoginNeeded`; api/guards.py), the account's routes (api/auth.py), `Refusal` for a code of one's own; S-20 round 2: the limit on a body (`BodyLimit`, `photo_in`; api/bodies.py), the item's and its photos' routes (api/items.py), /api/config/public (api/config.py); S-21: the app has the jobs (`app.state.jobs`) and lets go of them at its end; round 2: a job's two routes (api/jobs.py); S-22 round 2: the address that starts a reading (api/readings.py) |
| extraction | built in S-08, S-11, S-12, S-14 and S-18: §2's language rule and compositions, the schemas, the flags, the prompt files with their loader, which knows each file's SHA-256 (`KNOWN_SHA256`), and the service (`ExtractionService.extract` → `ItemResult`); round by round: HISTORY `[DOC r73]`; S-22 round 1: whoever starts a reading is told each part and each attempt the moment it is final (`on_part`, `on_attempt`), so a cancel loses none |
| provider | built in S-10: the cost of a call, the request contract, the outcome classifier, the retry policy, the client (the one module that imports the SDK, public names only) and the adapter (`Adapter.call` → `CallResult`, one log line per attempt); round by round: HISTORY `[DOC r73]`; S-22 round 1: each attempt told at once, a cancelled one too, and which have no known price (`unpriced_attempts`) |
| images | built in S-09: `sniff_format` and `decode_image` (pixel limit, orientation, 8-bit RGB, no metadata), `normalize_image` (Claude's size per slot, JPEG, thumbnail), `decide_crop` (the page crop, each side at a verified page edge), `normalize_image_async` (the decode timeout); S-20 round 1: `Normalizer`, one photo at a time (§4.4) |
| items | built in S-20 round 1 (§4.4, §4.8): an item and the places of its photos (`Items`: `begin`, `add_photo`, and since round 2 `item`, `picture`, `remove_photo`, `discard`; `PAGES`, `Place`, `Photo`, `Item`; items/items.py), a photo's two files (`PhotoFiles`; items/store.py) and, since round 3, their deleting (`purge`, `delete_due`; items/retention.py); it knows nothing of HTTP |
| jobs | built in S-21 (§4.7): what a job and its parts can be and how a job ends, pure (`JobState`, `JobCode`, `Part`, `PartResult`, `end_of`; jobs/states.py); their rows (`begin`, `store`, `job`, `newest`, `interrupt_left_over`, `JobError`; jobs/rows.py); the jobs that run (`Jobs`: `start`, `cancel`, `cancel_of` an item, `job`, `newest`, `close`; jobs/jobs.py). It knows nothing of HTTP, the extraction or the provider |
| readings | built in S-22 round 2 (§4.7, §4.11): one click (`Readings.start`; readings/readings.py), the attempt log (`AttemptLog`, `row_of`; readings/attempts.py) and the one client for the whole program, made at the first reading (`Claude`; readings/claude.py). Of libtool, only readings, the extraction and the provider itself may import what calls Claude (test_module_boundaries.py). It knows nothing of HTTP |
| records | built in S-08: duplicates and the CSV export, pure |
| auth | built in S-08: password hashing (`passwords`); S-19 round 1 (§4.10): the account (`Account`, `any_account`, `rename`; auth/accounts.py) and its logins (`Sessions`: `set_up`, `log_in`, `account`, `log_out`, `change_password`; auth/sessions.py); round 2: the throttle (`Throttle`; auth/throttle.py); round 3: `all_accounts` and `set_password`, which the command alone uses; it knows nothing of HTTP |
| domain | built in S-08: Levenshtein and 1 − CER (`edit_distance`) |
| db | built in S-18 round 2 (§4.8): the lock (`InstanceLock`), how a connection is opened (`connect`), the migrations (`load_migrations`, `checked_version`, `upgrade`; db/sql/), the open database (`open_database` → `Database.writing()`, `.reading()`, `.back_up_daily()`, `.close()`) and its failures (`DatabaseError`); round 3: the backups (`Backups`, `backups_in`, `is_whole`; db/backup.py), the restore (`restore`; db/restore.py) and the wait for a file that Windows says is in use (`until_free`; db/waiting.py); round 4: every file operation there waits, and `Database.is_current()` for readiness; it knows nothing of HTTP |
| observability | built in S-38: the redaction, pure (`redact`, `redact_fields`, `redact_text`), and the console log (`configure_logging`, `reset_logging`, `write_startup_error`; §4.11); S-18 round 1: the log files (`open_log_files`), the fixed line for a line that cannot be written, a home folder's path as `~` (§4.11); round 4: what a log line says about an error nobody expected (`fault`; observability/faults.py) |

4.4 Extraction pipeline.
- Image normalization per slot, and one photo at a time (S-24, S-27 and S-40 may need them): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
- Storing (S-20 round 1; `Items.add_photo`): is the item a draft; the photo made ready; its two files in DATA_DIR/images, `<32 random hex
  digits>.jpg` and `<the same>-small.jpg`, each forced onto the disk; last their row, which alone makes the photo the item's, after a
  second look whether the item is still a draft. No file is renamed. The photo whose place it takes is marked `removed_at` in the same
  change; then its files go, tried once, and `purged_at` says that they are gone. A file in use is left with its mark and a log line.
  A stop at any point leaves the old photo or the new one, and at worst files that no row names; the look below clears both away.
  Refused by the disk: IMAGE_NOT_STORED, and nothing is kept. The original stays in memory; nobody asks for its file name.
- Showing, removing, discarding (S-20 round 2): a picture is read whole before it is sent, so no file is open while a slow browser takes it,
  and on Windows its photo can still be replaced; while another program holds it, the read waits as a write would. A photo that is removed, or whose draft is
  discarded, is marked first and its files go at once, as those of a replaced one. Each of them, and each new photo, sets the item's `changed_at`.
- Deleting in time, by D-21's days (S-24 and S-32 need it): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).
- While another program holds a photo that is viewed for longer than `busy_timeout_ms`, the answer is IMAGE_IN_USE (§4.12), and the photo stays (S-20 round 3; owner).
- The memory that photos need (S-24 needs it, I-97): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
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
    and is shown flagged (`other_language`); a page with keywords alone goes by the script of its keywords (S-22 round 1); a page whose text holds both languages is entered whatever the template
    and flagged (`two_languages_on_page`), the reviewer removing the other language's part (decision 1 of
    `[DOC r30]`); with `language` null the reviewer's choice composes them (S-28); the abstract is shown only when
    every page is ok.
- The message layout and the prompt files (S-40 needs them): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
- Prompts v1 and schemas v1, frozen in S-14, pinned by tests; a change is a new version, measured first (R-21; S-40 needs their hashes): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
- Validators are pure and produce flags; they never edit values: trim; blank → null; list entries trimmed, blank ones
  dropped, printed order kept; exact keys; title composition (§2: main title, the printed separator or one space where
  the line breaks with nothing printed, subtitle; a line break inside a part likewise one space; never the parallel
  title; Q3 of `[DOC r28]`); the year composition (§2: the 4-digit year numbers of `date_printed` with their markers,
  joined with " / "; Q6; since S-22 round 1 the markers are ه, م, the words هجري and ميلادي, feminine too, AH, AD, CE, H and G, each kept as it
  came, behind at most one space, a no-break one too, and marks of direction; one printed before the digits falls); the template-language choice of college and department; language derivation (§2's binary
  rule); the abstract and keywords composition; the catalogued fields' tashkeel removed, and
  tatweel from five of them (§2). Flags: label_leak (a label word in a value, an academic title, rank or
  degree suffix in a name, since S-22 round 1 also one written onto it without a space, never initials such as J.M., the abstract's heading or the keywords label in those fields), foreign_script (neither
  Arabic nor Latin), year_no_digits, year_implausible (no 4-digit year, a year outside 1300–1500 Hijri and 1900–2100
  Gregorian†, or two of one calendar), all_null_metadata, language_conflict (the title's script differs from that of
  college and department; the title wins), other_language (author, a supervisor, the keywords or an abstract page in
  the script of the other template, field-contract@v1; it replaces abstract_script_mismatch, whose never-hide rule for
  bilingual theses gave way to the template-language rule, `[DOC r27]`), abstract_repetition (a loop: a passage of any
  length at least `repeat_times`, 3, times back to back, `repeat_words` × `repeat_times`, 24, words or more in all; decision
  2 (a) of `[DOC r52]`),
  abstract_length_abnormal, page_partly_illegible, abstract_empty (an uploaded abstract page with neither text nor keywords,
  or with the status no_text beside a text; since S-22 round 1 also the composed abstract, when no page entered in it has a text), keywords_alone (a
  page with keywords and no text; never suspect; S-22 round 1), two_languages_on_page (the smaller script holds at least `two_languages_min_share`, 0.10†, of the
  Arabic and Latin letters of an abstract page's text or, as the keywords' own flag, of its keywords; never
  suspect, its text must be shown; decision 1 of `[DOC r30]`). A
  repetition or abstract_empty flag makes the page outcome `suspect`: its text stays in the job
  result for diagnosis and is never shown. Built in S-08 and S-11 rounds 1 to 4: moved verbatim to
  HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).

4.5 Request contract (every call; unit-tested; D-32).
- The request, field by field (S-40 needs it; test_provider_contract.py pins it): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
- Validate the output against the model (our own check) only when `stop_reason == "end_turn"`; `max_tokens` → truncated; `refusal` → refused, with
  `stop_details.category`; a parse failure → schema_invalid. No client request-id header exists, so the attempt log keeps
  the returned `request-id`, `anthropic-workspace-id`, `usage.service_tier` and `usage.inference_geo`, and since S-37
  round 1 `usage.output_tokens_details.thinking_tokens` (None when absent) and the count of thinking and
  redacted-thinking blocks, never their content (Q2 (a) of `[DOC r37]`). Error bodies are redacted before they are
  logged or stored.
- Built in S-10 round 2, the request contract: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- The SDK client: timeouts, key, base URL, proxy, CA file (S-32 and S-40 need it): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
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
  production cap; the
  timeouts proposed and set before that: moved verbatim to HISTORY `[DOC r73]`. 130 s for every call
  since 2026-12-26 (decision 2 (a) of `[DOC r60]`): at the cap of 4,000 tokens S-15's first run proposes 122 s for Opus's
  metadata calls and 92 s for its pages (for Sonnet's metadata 268 s, by one slow answer of 168 tokens); call deadline
  280 s, job deadline 310 s.
  call_deadline = 2 × attempt_timeout + maximum backoff; job_deadline = call_deadline + 30 s (components run
  concurrently). A timeout is retried only if the remaining call deadline ≥ attempt_timeout. Settings validation
  enforces these relations; the eval uses the same times (its cap: 4.5). What ends at the job's deadline: §4.7.
- Since S-22 round 1 (`[DOC r88]`): a wait that TLS reports (`SSLWantReadError`) is a timeout, and only a handshake or a certificate that failed is `tls`. An
  answer that cannot be unpacked is unreachable (`not_api`), tried once more. A 502 or 503 of the API is tried once whatever its body says; a foreign page with that status, a gateway's, is
  unreachable and tried once more, as before.

4.7 Jobs. Built in S-21 (libtool/jobs/), for one program and one user. Since S-22 round 2 a click starts one (the last point). Its addresses: §4.9.
- A job is one reading of an item. It is handed its parts (the metadata, abstract page 1, abstract page 2) and its work: code that reads, and that tells each part the moment it is
  final, with an outcome (ok, failed, suspect), a code and what was read. It goes on when whoever asked for it goes away, even while it is only beginning.
- States: running, then one of succeeded, partial, failed, cancelled and interrupted, which never changes. A component is ok when each of its parts is: all ok, succeeded; some, partial;
  none, failed.
- One running job for an item, else EXTRACTION_IN_PROGRESS with that job's number; two in the whole program (`at_once`†), else JOBS_LIMIT_REACHED. There is no queue. The look and the
  new row are one write, so of two starts at the same instant the second sees the first.
- Three things end a job early: its limit (§4.6's job deadline, 310 s from its start), a cancel, a fault of this program. Its work is stopped, the parts that are not final get the
  code of §4.12, and the final ones stay as they are. The first end counts. Once every part is final nothing is cut off any more, and the job ends by its parts.
- Each part is stored the moment it is final, the end last. While the database cannot take them (another program holds it, the disk is full) they wait in memory, and storing is tried
  again every `store_again_s` (1 s†) for as long as the program runs. Until its end is stored the database says that the job runs, and the item cannot be read again.
- A cancel answers with the job as it ended, which may be succeeded. When the end is not stored within `busy_timeout_ms` it says DB_BUSY; the job has stopped all the same.
- A discard (§4.9; S-21 round 2) ends the item's job as a cancel does, also one that is only beginning: first the item is discarded, then its job stopped. So a discard that is refused leaves the
  job alone. An end that the database has not taken yet does not make the discard fail: the item is given up by then, and the end is stored later.
- The program's end waits for no reading. Every job that a start finds running was left by a program that has ended (§4.8's lock); the start marks it and its open parts as interrupted
  before the port opens, one from a restored backup too. Nothing is read again by itself (R-19).
- Known limits: what still waits for the database when the program ends is lost. The limit goes by the event loop's clock, which may stand still while a PC sleeps (not tried). A kill
  between the last part and the end leaves a job interrupted though every part is final.
- A start (S-22 round 2; libtool/readings/), in this order: the click's key, whose job is shown again whatever became of the item since; the item, a draft; its photos, a title page or a cover among them; the
  key for Claude; all its photos into memory; then one write that looks again at the key, the draft, the running job and the limit, and stores the job with its parts and their photos. That write is
  a change of the item, so its photos stay 30 days from then. Whatever refuses before that has begun nothing and called nobody.
  - A part's result: of the metadata the record's fields, `language`, `language_step`, `flags` and, as `printed`, the parts they are composed from; of a page `page_status`, `header`, `text`, `keywords` and `flags`.
  - A photo that is replaced while the item is read: what is read counts as read from the older one, whose row stays.

4.8 Data model. Built in S-18 rounds 2 to 4 (libtool/db/).
- The file is DATA_DIR/library.db, V2's own name, so a V2 file is copied there as it is. V2's real file is refused where it lies,
  a hard link to it too, and library.db may not be a symbolic link.
- The lock, the start's checks, the start after a crash, the wait for a file in use (S-24 and S-32 need them): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).
- The writer opens the WAL before any reader and lets go of it last, so after a clean end library.db stands alone.
- The upgrade: every missing migration in one transaction, after a backup made inside it and checked (sound; the same version, tables
  and row counts). A failure or a kill at any point leaves the file as it was, and the error names the backup. A new file has no backup:
  nothing was there. Migrations: 0001_v2_tables.sql (V2's two tables, word for word), 0002_v3_columns.sql (`schema_meta`, `users`' three
  and `records`' four new columns, all nullable), 0003_sessions.sql (the table `sessions`; S-19), 0004_items.sql
  (`items` and `item_images`; S-20), 0005_jobs.sql (`jobs` and `job_parts`; S-21), 0006_readings.sql (S-22). A merged migration file never changes; a new one is a file and a row of `KNOWN_SHA256`.
- `item_images` (S-20 round 1): one row for each photo that an item has or had. `page` is 1 or 2 for an abstract page, else NULL; the extraction
  counts its pages from 0, which readings/ translates. An index allows one photo in each place, those with `removed_at` left out.
  `purged_at` says that its files are gone. S-23 sets the item's `saved_at` once, at the first save, written as the other times are (`text`, items/retention.py): the days count from it.
  `sha256`, `width`, `height` and `crop_box` describe the JPEG that Claude reads, the `source_…` columns the original. The row outlives the files.
- `jobs` and `job_parts` (S-21 round 1): one row for each reading, and one for each of its parts, made when the job begins. A job has `ended_at` exactly when it no longer runs, and an
  index allows one running job for an item. `page` counts as in `item_images`. `outcome` is NULL until the part is final. `result` is JSON with everything outside ASCII escaped, so
  any text comes back as it was (R-17). Every change asks that the row is not final yet, so a final one stays.
- Migration 6 (S-22 round 2): `jobs.idempotency_key`, one for each account and click; `job_parts.read_by`, the job that read the part, its own for now; `job_part_images`, the photos of a part as they were when its
  job began; `provider_calls`, the attempt log: a row for each attempt, one for each number within a part. `unpriced` = 1: it may have been billed, and nobody knows how much; without it and without a cost it was not
  billed. The crop and the sizes of what was sent stand with the part's photos.
- V2's rows: a file with exactly one account makes it admin and the owner of every record; with none or several, nobody gets a right or
  a record by guess. Their `created_at_utc` stays NULL: V2 stored its machine's clock without a time zone.
- `writing()`: the one writing connection, a turn at a time; everything inside is stored together or not at all. DB_BUSY when no turn
  comes, or another program holds the file, within `busy_timeout_ms`; else DB_ERROR with SQLite's name for the error. `reading()`: a
  read-only connection that sees one state throughout and is never held up by a write.
- A WAL beside another file, a missing library.db, the backups and the restore (S-24 and S-32 need them): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
- The start after a restore ends every login (S-32 needs it): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).
- Measured on a copy of V2's real database, every value equal (`[DOC r68]`, `[DOC r70]`, `[DOC r72]`): moved verbatim to HISTORY `[DOC r73]`.

4.9 API surface. Built in S-18 round 4, S-19 round 2, S-20 round 2, S-21 round 2 and S-22 round 2 (libtool/api/): two status pages, the account's routes, the item's, its photos', a reading's start and a job's and
  /api/config/public, and nothing else answers: no documentation page, no
  schema, no redirect for a slash too many, no CORS, no OpenTelemetry whatever the environment says.
- The two status pages, GET /api/health and /api/health/ready (S-29 and S-32 need them): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).
- The account's routes (S-19 round 2; S-26 needs them): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
- The item (S-20 round 2; api/items.py). POST /api/items begins a draft (201); GET /api/items/{id} shows it: `id`, `state`, `created_at`, `changed_at`, `photos_kept_until` (null without photos),
  `photos_deleted_at` (when their days were over; null when somebody took them away), `newest_job_id` (S-21; null before the first reading; an ended job too) and `photos`, each with
  `id`, `role`, `page` (1 or 2 for an abstract page, else null), `width`, `height` and `stored_at`. POST /api/items/{id}/discard gives a draft up for good. Both of the
  last answer with the item, and so does DELETE /api/items/{id}/images/{image_id}.
- An upload is POST /api/items/{id}/images?role=…&page=… with the plain file as its body (201, the photo as above). Its kind comes from the content, whatever
  Content-Type says. A place that an item does not have is REQUEST_INVALID, `query.page: not_allowed`. One in a place that is taken replaces it.
- GET …/images/{image_id}/full is the JPEG that Claude reads, …/thumb the small one, both with `Cache-Control: private, no-store` and `nosniff`. A photo that was replaced or
  removed, or that another item has, is NOT_FOUND. Whose item it is, nobody asks yet (I-95).
- GET /api/config/public, without a login: `version`, `provider` ("Anthropic"), `photo` (`kinds`, `max_bytes`, `max_pixels`, `kept_days`) and `places` (each role with its pages),
  taken from what the refusals themselves use (K-143).
- A job (S-21 round 2; api/jobs.py). GET /api/jobs/{id} shows it: `id`, `item_id`, `state`, `code` (§4.12; null while it runs and when all its parts were final), `begun_at`, `ended_at` and `parts`, the
  metadata first, each with `component`, `page` (1 or 2, else null), `outcome` (null until it is final), `code` and `result`, what was read. POST /api/jobs/{id}/cancel answers with the same, as the job
  ended; a second one changes nothing. An unknown number is NOT_FOUND, `there is no such job`. Whose job it is, nobody asks yet (I-95).
  - `result` comes to the letter: the answer escapes everything outside ASCII, as the row does, since half of a character pair fits no UTF-8 text and would fail each look at the job.
  - It comes for a suspect part too, with that outcome. That text is for diagnosis, and no screen shows it (§4.4; S-28).
- A reading's start (S-22 round 2; api/readings.py): POST /api/items/{id}/extractions without a body, with an `Idempotency-Key` of 16 to 64 letters, digits, `-` and `_`. 202 for a new job and 200 for the one that the
  same click began, both with the job as GET shows it and its address in `Location`; EXTRACTION_IN_PROGRESS names the running one there too. A key belongs to one account and one item.
- How fast it answers while large photos are decoded (S-24): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
- An error answer is CLAUDE_V3 §4.9's envelope. `detail` is a fixed sentence; for REQUEST_INVALID it names the fields and
  the rule each breaks, at most 20, a name that the client made up as `?`; INTERNAL has `ref` alone. `ref` is made here,
  never taken from the client. What is no HTTP at all does not reach the app: uvicorn answers it with a 400 of its own, in
  plain text.

4.10 Accounts and security. Built in S-08 (the hashing) and S-19 (libtool/auth/, libtool/api/, scripts/set_password.py), for one account.
- The passwords and the first setup (S-26 and I-95 need them): moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12).
- A login's row and its end, one hash at a time, the throttle (S-26 and I-95 need them): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
- The login's cookie, the two guards, the limit on a body (S-25, S-26 and S-32 need them): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).
- The command for a forgotten password (S-26 and S-32 need it): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
- The setup is refused (FORBIDDEN) once there is an account, and whenever the program listens beyond this machine.
- Headers, built in S-18 round 4: `Content-Security-Policy: default-src 'self'; frame-ancestors 'none'` and
  `Referrer-Policy: no-referrer` on every answer, the errors' too.

4.11 Observability and operations.
- The per-attempt line, built in S-10 round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- Redaction, built in S-38: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- Console log, built in S-38 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- The request line, built in S-18 round 4: one INFO line `request` for each HTTP request: `ref`, the method, the route's
  pattern (null when there is none), the status (null when nobody could be answered) and `ms`; never the address, the query
  or the body.
- S-19 round 2: a request that a guard or a route refuses by a code has one more line, `a request was refused`, with `ref`, `code` and, since
  S-20 round 2, its `detail` where it has one, at ERROR where the fault is not the request's (a full disk, photos that hang); the
  account's events (made, a login began or ended, a new password) have `ref` and the account's number, never its name.
- An error nobody expected, of a request, the start or the hourly look, is logged as `fault`: its type and the places in our
  own files, with what caused it, at most 10; never its text, which could hold a path, a key or a record. A place is written as the system writes a path: with backslashes on Windows.
- S-20 round 3, of a look: INFO `photos were deleted` with how many, and how many had no row, only when some went; WARNING `removed photos are left for the next look`, once a
  look, with their number, `deleted photos are not marked yet` and `the look at the photos was cut short`; ERROR `a look failed by a fault of this program`, with which one.
- S-21 round 1, of a job: INFO `a job began` (`job`, `item`, `parts`) and `a job ended` (`job`, `state`, `code`, `parts`, `parts_ok`, `ms`); WARNING `a job waits for the database`, once
  for each wait, with SQLite's name for the error; ERROR `a job failed by a fault of this program`, with `fault`; at a start, INFO `jobs that an earlier run left were interrupted`, with how
  many. Never what was read.
- The attempt log (S-22 round 2; readings/attempts.py): each attempt's row is stored the moment the attempt is final, apart from its job, so one that is cut off by a cancel, the limit or the program's end has its row
  too. While the database cannot take it, it is tried again every `store_again_s`: WARNING `the attempt log waits for the database`, once for each wait, with `error` and how many `attempts`. The program's end tries once
  more, and what is lost then is an ERROR, `attempts are missing in the attempt log`, with their number. A killed program loses the rows of the attempts under way, three for each reading at most, and an attempt that
  ends in a fault of this program has none.
- The log files, a line that cannot be written, a home folder's path (S-32 needs them): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
- Cost from usage fields × a dated price table in settings, built in S-10 round 1 (`cost_micro_usd`: micro-dollars,
  rounded half up; thinking billed as output; a model or geography without a price refused). S-22 round 1: an attempt without an answer (a silence, a lost connection, a
  cancel) may have been billed, and nobody knows how much; a call's and an item's sum hold what is known, and `unpriced_attempts` counts the others.
- Scripts: the live check (built in S-10 round 5: scripts/live_check.py, by hand on the Mac, never CI);
  the S-11 live smoke (built in S-11 round 3: scripts/smoke.py, by hand on the Mac, never CI; values only in the gitignored
  eval/local/smoke/).

4.12 Error codes. Built in S-10 round 2 and S-11 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- The codes of S-18 and S-20 with their statuses and stages (S-26 and S-27 need them): moved verbatim to HISTORY `[DOC r87]` (CLAUDE.md §5 item 12).
- S-21: `JobErrorCode` (libtool/jobs/rows.py): NOT_FOUND (stage `request`; since round 2) and two that a start answers with, EXTRACTION_IN_PROGRESS, which carries the running
  job's number, and JOBS_LIMIT_REACHED; `JobCode` (libtool/jobs/states.py), on a job and on each part that was cut off: JOB_DEADLINE_EXCEEDED, JOB_CANCELLED, JOB_INTERRUPTED and INTERNAL.
- S-22 round 2, a start that is refused, stage `extract`: ITEM_INCOMPLETE and IDEMPOTENCY_MISMATCH (422), EXTRACTION_IN_PROGRESS and ITEM_CLOSED (409), JOBS_LIMIT_REACHED (429, `retryable`), PROVIDER_AUTH (503; no key),
  IMAGE_IN_USE (503, `retryable`). A photo's file that is gone is NOT_FOUND, stage `request`, `the photo's file is not there` (Q1 of `[DOC r89]`).
- S-19 round 2, stage `auth`, none `retryable`: AUTH_REQUIRED and AUTH_INVALID_CREDENTIALS (401), AUTH_RATE_LIMITED (429), CSRF_REJECTED
  (403) and HOST_REJECTED (400).

4.14 Testing and CI.
- Unit and integration tests as built, file by file (S-04 to S-15): moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- Live: Built in S-10 round 5 and S-11
  round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- The tests of S-18, round by round, and the helpers in tests/integration/server/: moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
- The tests of S-19 and S-20, round by round, and their helpers: moved verbatim to HISTORY `[DOC r83]` (CLAUDE.md §5 item 12). What their fix rounds left for every later test:
- S-19's fix round (`[DOC r75]`): pytest writes each test's name into an environment variable, which Windows refuses above 32,767 characters.
  tests/conftest.py fails such a test on every system: a long value in `parametrize` needs an `id`.
- S-20's fix round (`[DOC r80]`): `threads_that_pause` (tests/conftest.py) runs a test three times: as the machine has it, and with a pause before or
  after each thing that a thread tells an event loop, where a slower machine may stop it. Whoever sets a loop's clock takes it (test_repo_hygiene.py).
- S-21's fix round (`[DOC r85]`): `places_as_windows_writes_them` (tests/conftest.py) shows every test the places in the log (§4.11) with backslashes, on every system, so a test that
  knows only slashes fails on the Mac too. It does not reach a second program that a test starts.
- S-21 round 1: test_job_states.py (unit: how a job ends, for every combination of its parts); in tests/integration/server/ test_jobs.py (a job's life, one for an item, two at once,
  cancel, the limit with the time passed in, faults), test_jobs_database.py (a file really held, a full disk) and test_jobs_left_over.py (what a start finds, the program's end); their helper
  jobs_world.py has a reading that says what the test tells it (`Reading`) and tells of each try to store (`World.hears`), so no test waits for a time.
- S-21 round 2: test_job_routes.py (a job's addresses, the item's newest job, the discard), asked on the loop where the job runs (`World.ask`). In test_jobs_left_over.py the whole program is killed and
  stopped in the middle of a job; database_child.py's `serve-reading` is that program with one address more, which begins a reading that never ends and answers once its first part is stored.
- A test that asks whether a text names a folder uses `names_folder` (database_world.py; I-100): on Windows a plain `in` never finds one in a log line or an answer, since JSON writes each backslash
  twice and the log writes a home folder, where Windows keeps its temporary files, as `~`. It looks for the folder's last two names, with either slash.
- S-22 round 1: test_tls.py in tests/integration/server/, so that both CI jobs run it: a real TLS server on 127.0.0.1 with a certificate and a key made up for it, one that stays silent and one that nobody
  trusts; the loop's clock is set, so nothing waits. What is told, and when: test_extraction_service.py; prices and faults: test_provider_faults.py.
- S-22 round 2, in tests/integration/server/: test_reading_start.py (a click, its refusals, twenty at once), test_reading_faults.py (each code of a call and of a result; it fails when a code has no case) and
  test_reading_attempts.py (the attempt log after a cancel, the limit, a held database, the program's end; what the program answers meanwhile). Their helper readings_world.py is an item with its photos and a Claude made
  up on this machine, whose answers come when the test lets them (`Later`); `nothing_private_in` searches what was said for every text, name and key, and prints how much. fake_api.py stands in tests/ now, for both
  CI jobs.
- `.gitattributes` (S-18 round 1; I-62): the prompt files and the migrations' SQL files keep LF line ends on every system.
- CI: Built in S-07: `.github/workflows/ci.yml` with
  the jobs backend-linux and backend-windows of S-07's CI item; since S-18 round 1 the Windows job also fails when a prompt file has
  other line ends than LF, since round 2 a migration's SQL file too, and it runs tests/integration/server beside the unit tests; the frontend, contract and E2E jobs come with S-25.

END OF CLAUDE_V3_BUILT.md
