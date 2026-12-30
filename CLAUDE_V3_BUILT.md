# CLAUDE_V3_BUILT.md — Library Tool V3 · As built (current truth)

Doc set revision: r82 · 2026-12-30 · Plan of record: CLAUDE_V3.md · Rules: CLAUDE.md (auto-loaded)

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
  not. A second look, for photos whose days are over (§4.4; S-20 round 3), comes right after the start and then as often; neither
  waits for the other or holds up the start or a request. The program's end waits for a look under way.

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
- Restore a backup (S-18 round 3; by hand, with the program stopped and no other program holding library.db open), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m scripts.restore` lists the backups in DATA_DIR/backups and BACKUP_DIR, the newest first, and
  says which are damaged or cannot be read; with a name from that list it brings that one back and keeps the replaced database in DATA_DIR/replaced-<time>;
  the next start ends every login (§4.8)
- A new password for whoever forgot it (S-19 round 3; by hand, with the program stopped), in `backend/`: `.venv/bin/python -m scripts.set_password`,
  on Windows `.venv\Scripts\python -m scripts.set_password`. It names the account, asks twice, hidden, and takes no argument (§4.10)

4.3 Backend modules.

| Module | Built |
|---|---|
| settings | `load_settings` reads settings.toml, named environment variables and backend/.env and raises CONFIG_INVALID listing every problem by name, never by value (settings.py, settings_files.py). The tables: `[server]` (a loopback address, the port, `backup_check_minutes`), `[database]` (`busy_timeout_ms`, the backups kept), `[login]` (when a login ends, how many wrong tries; S-19) and `[items]` (the most bytes of a photo and of any other body, and the days a photo is kept; S-20), all four in server_settings.py, `[images]`, `[logging]`, `[provider]`, `[extraction]`. From the environment or backend/.env alone: the key, a proxy, a CA file, `DATA_DIR` (`require_data_dir`, for the server and the commands on its data) and `BACKUP_DIR`; every name starting `ANTHROPIC_` is refused. Round by round, with each rule: HISTORY `[DOC r73]` |
| api | built in S-18 round 4 (§4.9 to §4.12): the app (`create_app`; api/app.py), what surrounds every request (`LastCatch`, `RequestLine`, `SecurityHeaders`; api/middleware.py), the error answers (`ErrorCode`, `error_answer`; api/errors.py) and the two status pages (api/health.py); S-19 round 2: the guards (`OwnPage`, `LoginNeeded`; api/guards.py), the account's routes (api/auth.py), `Refusal` for a code of one's own; S-20 round 2: the limit on a body (`BodyLimit`, `photo_in`; api/bodies.py), the item's and its photos' routes (api/items.py), /api/config/public (api/config.py) |
| extraction | built in S-08, S-11, S-12, S-14 and S-18: §2's language rule and compositions, the schemas, the flags, the prompt files with their loader, which knows each file's SHA-256 (`KNOWN_SHA256`), and the service (`ExtractionService.extract` → `ItemResult`); round by round: HISTORY `[DOC r73]` |
| provider | built in S-10: the cost of a call, the request contract, the outcome classifier, the retry policy, the client (the one module that imports the SDK, public names only) and the adapter (`Adapter.call` → `CallResult`, one log line per attempt); round by round: HISTORY `[DOC r73]` |
| images | built in S-09: `sniff_format` and `decode_image` (pixel limit, orientation, 8-bit RGB, no metadata), `normalize_image` (Claude's size per slot, JPEG, thumbnail), `decide_crop` (the page crop, each side at a verified page edge), `normalize_image_async` (the decode timeout); S-20 round 1: `Normalizer`, one photo at a time (§4.4) |
| items | built in S-20 round 1 (§4.4, §4.8): an item and the places of its photos (`Items`: `begin`, `add_photo`, and since round 2 `item`, `picture`, `remove_photo`, `discard`; `PAGES`, `Place`, `Photo`, `Item`; items/items.py), a photo's two files (`PhotoFiles`; items/store.py) and, since round 3, their deleting (`purge`, `delete_due`; items/retention.py); it knows nothing of HTTP |
| records | built in S-08: duplicates and the CSV export, pure |
| auth | built in S-08: password hashing (`passwords`); S-19 round 1 (§4.10): the account (`Account`, `any_account`, `rename`; auth/accounts.py) and its logins (`Sessions`: `set_up`, `log_in`, `account`, `log_out`, `change_password`; auth/sessions.py); round 2: the throttle (`Throttle`; auth/throttle.py); round 3: `all_accounts` and `set_password`, which the command alone uses; it knows nothing of HTTP |
| domain | built in S-08: Levenshtein and 1 − CER (`edit_distance`) |
| db | built in S-18 round 2 (§4.8): the lock (`InstanceLock`), how a connection is opened (`connect`), the migrations (`load_migrations`, `checked_version`, `upgrade`; db/sql/), the open database (`open_database` → `Database.writing()`, `.reading()`, `.back_up_daily()`, `.close()`) and its failures (`DatabaseError`); round 3: the backups (`Backups`, `backups_in`, `is_whole`; db/backup.py), the restore (`restore`; db/restore.py) and the wait for a file that Windows says is in use (`until_free`; db/waiting.py); round 4: every file operation there waits, and `Database.is_current()` for readiness; it knows nothing of HTTP |
| observability | built in S-38: the redaction, pure (`redact`, `redact_fields`, `redact_text`), and the console log (`configure_logging`, `reset_logging`, `write_startup_error`; §4.11); S-18 round 1: the log files (`open_log_files`), the fixed line for a line that cannot be written, a home folder's path as `~` (§4.11); round 4: what a log line says about an error nobody expected (`fault`; observability/faults.py) |

4.4 Extraction pipeline.
- Image normalization per slot (pure functions; parameters in settings; blocking work off the event loop, R-32):
  1. Detect by content: JPEG, MPO, PNG, WEBP, and HEIF through the decoder of D-28; anything else is rejected. Pixel
     limits are checked at open, before decoding (about 64 MP†); the decoder's own security limits stay on. Decoding
     has a timeout; a breach is logged (a running thread cannot be stopped; one photo at a time: below).
  2. A photo has at most 25 MB† (25,000,000 bytes) and any other request 1 MB†, counted while the body is read (S-20 round 2; §4.10).
  3. Apply EXIF orientation, then strip all metadata (EXIF, GPS, XMP). Convert to 8-bit RGB (alpha flattened on white).
  4. Crop to the page† (automatic, per side, with a margin; a side keeps the border when unsure; Pillow only, no crop
     library: S-09 Q2), then resize, never enlarging, so that the long edge ≤ 2576 px and ⌈w/28⌉ × ⌈h/28⌉ ≤ 4,784
     visual tokens (Claude's high-resolution tier); per-slot targets† at or below that cap; check both. The raw photos
     (up to 8064 px) exceed the API's 8000 px maximum and are never sent unresized; each JPEG ≤ 10 MB once
     base64-encoded, as the API counts it (about 7.5 MB of JPEG bytes).
  Built in S-09 round 1: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
  5. No enhancement by default; CLAHE or sharpening only as a measured A/B option (V2: it cost OCR accuracy).
  6. Encode JPEG (quality 85–90†); return the normalized image, a thumbnail of about 480 px and the original's
     SHA-256, format, byte size and dimensions. Storing the two: below.
  Built in S-09 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
  Built in S-09 rounds 3 to 5 (the decode timeout; the crop per side at verified page edges, D-33): moved verbatim to
  HISTORY `[DOC r27]` (CLAUDE.md §5 item 12).
- One photo at a time (S-20 round 1; `Normalizer`; I-92): whoever has waited longest is next. Each photo has a thread of its own, which the
  program's end does not wait for, and `decode_timeout_s` (20 s) from the moment that thread takes it. A photo that passes its time
  ends as IMAGE_DECODE_TIMEOUT and gives its turn away; its thread runs on and its result is dropped. While two hang, every further
  one is told so at once (IMAGE_DECODER_STUCK), until one of them ends after all. When the sender goes away, the thread works on
  and keeps the turn until it ends. The evaluation and the smoke call the same code with one photo each (`normalize_image_async`).
- Storing (S-20 round 1; `Items.add_photo`): is the item a draft; the photo made ready; its two files in DATA_DIR/images, `<32 random hex
  digits>.jpg` and `<the same>-small.jpg`, each forced onto the disk; last their row, which alone makes the photo the item's, after a
  second look whether the item is still a draft. No file is renamed. The photo whose place it takes is marked `removed_at` in the same
  change; then its files go, tried once, and `purged_at` says that they are gone. A file in use is left with its mark and a log line.
  A stop at any point leaves the old photo or the new one, and at worst files that no row names; the look below clears both away.
  Refused by the disk: IMAGE_NOT_STORED, and nothing is kept. The original stays in memory; nobody asks for its file name.
- Showing, removing, discarding (S-20 round 2): a picture is read whole before it is sent, so no file is open while a slow browser takes it,
  and on Windows its photo can still be replaced; while another program holds it, the read waits as a write would. A photo that is removed, or whose draft is
  discarded, is marked first and its files go at once, as those of a replaced one. Each of them, and each new photo, sets the item's `changed_at`.
- Deleting in time (S-20 round 3; D-21; items/retention.py). Each look marks the photos of every item whose `saved_at`, or without one `changed_at`, is `photos_kept_days`
  (30†) old; then the files of all marked photos go, each tried once, and `purged_at` is set for those that are gone. One in use stays for the next look and stops no other.
  Files that no row names, left by a kill or a restore, go once the younger of the two is as old as those days. They are listed before the rows are read, so a photo stored
  meanwhile is safe. Only files with names of our own making count. So a photo can stay up to an hour longer, or until the next start.
  - It goes by the database that is there and the machine's clock. After a restore of an older backup, an item that has rested for 30 days in that one loses its photos at
    the first start, though the newer database may have had them longer; a clock set far ahead deletes early.
- While another program holds a photo that is viewed for longer than `busy_timeout_ms`, the answer is IMAGE_IN_USE (§4.12), and the photo stays (S-20 round 3; owner).
- Memory through the real address (S-20 round 2, 2026-12-29, the Mac, the most the process ever held, compressed memory included): 191 MiB after the setup. The largest
  eval photo (7.3 MB, 36.6 megapixels) 455, four of them at once with logins 629. A photo at both limits (25 MB, 64 megapixels): JPEG and HEIC as phones make
  them 573 to 645 alone, 767 at the most with others and logins; WebP, and pictures with transparency, up to 1,396 alone and 1,681 with others (I-97; the table: `[DOC r81]`).
- Memory in round 1, the same day: the real program on a real port, the largest eval photo handed over by a route made for this alone,
  the most memory the process ever held. After setup and login 184 MiB; one photo 407; one photo while one password is checked 680 at the
  most of 29 runs, in the middle about 600; four photos sent at once with a login 582; the 48 photos one after another, a login during each,
  671, so it does not grow. macOS takes freed memory back late, hence the spread. A photo takes about 1 s, a password check 0.3 s.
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
- The message layout and the prompt files (S-40 needs them): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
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
  and `records`' four new columns, all nullable), 0003_sessions.sql (the table `sessions`; S-19), 0004_items.sql
  (`items` and `item_images`; S-20). A merged migration file never changes; a new one is a file and a row of `KNOWN_SHA256`.
- `item_images` (S-20 round 1): one row for each photo that an item has or had. `page` is 1 or 2 for an abstract page, else NULL; the extraction
  counts its pages from 0, which S-22 has to translate. An index allows one photo in each place, those with `removed_at` left out.
  `purged_at` says that its files are gone. S-23 sets the item's `saved_at` once, at the first save, written as the other times are (`text`, items/retention.py): the days count from it.
  `sha256`, `width`, `height` and `crop_box` describe the JPEG that Claude reads, the `source_…` columns the original. The row outlives the files.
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
- The start after a restore ends every login that the file holds (S-19 round 1), since some of them had ended by hand or by a new
  password. It knows the file by the missing mark of a WAL and sets the mark only afterwards, so a killed start does it again. A
  library.db moved back by hand out of a replaced folder has the mark, and its logins go on until their limits.
- Measured on a copy of V2's real database, every value equal (`[DOC r68]`, `[DOC r70]`, `[DOC r72]`): moved verbatim to HISTORY `[DOC r73]`.

4.9 API surface. Built in S-18 round 4, S-19 round 2 and S-20 round 2 (libtool/api/): two status pages, the account's routes, the item's and its photos' and
  /api/config/public, and nothing else answers: no documentation page, no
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
- The account (S-19 round 2). GET /api/auth/state, POST /api/auth/setup, /login and /logout and POST /api/me/password answer with one shape:
  `state` (`setup`: no account yet; `login`: this browser is not logged in; `logged_in`) and `account` (`username`, `display_name`, `role`, or
  null). PATCH /api/me changes `display_name` and answers with the account. The three that begin a login set the cookie (§4.10).
- The item (S-20 round 2; api/items.py). POST /api/items begins a draft (201); GET /api/items/{id} shows it: `id`, `state`, `created_at`, `changed_at`, `photos_kept_until` (null without photos),
  `photos_deleted_at` (when their days were over; null when somebody took them away) and `photos`, each with
  `id`, `role`, `page` (1 or 2 for an abstract page, else null), `width`, `height` and `stored_at`. POST /api/items/{id}/discard gives a draft up for good. Both of the
  last answer with the item, and so does DELETE /api/items/{id}/images/{image_id}.
- An upload is POST /api/items/{id}/images?role=…&page=… with the plain file as its body (201, the photo as above). Its kind comes from the content, whatever
  Content-Type says. A place that an item does not have is REQUEST_INVALID, `query.page: not_allowed`. One in a place that is taken replaces it.
- GET …/images/{image_id}/full is the JPEG that Claude reads, …/thumb the small one, both with `Cache-Control: private, no-store` and `nosniff`. A photo that was replaced or
  removed, or that another item has, is NOT_FOUND. Whose item it is, nobody asks yet (I-95).
- GET /api/config/public, without a login: `version`, `provider` ("Anthropic"), `photo` (`kinds`, `max_bytes`, `max_pixels`, `kept_days`) and `places` (each role with its pages),
  taken from what the refusals themselves use (K-143).
- While photos of 48 and 64 megapixels were really decoded, /api/health and an item were answered in 0.6 to 1.8 ms in the middle; the slowest took 24 ms, and 286 ms
  beside a WebP with transparency (2026-12-29, the Mac, over a real port).
- An error answer is CLAUDE_V3 §4.9's envelope. `detail` is a fixed sentence; for REQUEST_INVALID it names the fields and
  the rule each breaks, at most 20, a name that the client made up as `?`; INTERNAL has `ref` alone. `ref` is made here,
  never taken from the client. What is no HTTP at all does not reach the app: uvicorn answers it with a 400 of its own, in
  plain text.

4.10 Accounts and security. Built in S-08 (the hashing) and S-19 (libtool/auth/, libtool/api/, scripts/set_password.py), for one account.
- Passwords (auth/passwords.py): a new one has at least 8 characters and is text that UTF-8 can hold; it is taken as typed. V2's
  hashes (n=2^14) still verify, a shorter password of V2 too, and are made anew at the login. A stored hash counts only with V2's cost
  or today's, at 64 bytes and in strict base64; any other is a wrong password (I-78).
- The first setup makes the one account, an admin, and gives it the records that nobody owns, in one transaction: of several at once one
  makes it. The account as the app sees it is its number, its two names and its role; its hash stays in auth/.
- A login's row and its end, one hash at a time, the throttle (S-26 and I-95 need them): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
- The cookie `library_tool_login` holds the token alone: HttpOnly, SameSite=Strict, Path=/, Max-Age 7 days, no `Secure` before there is
  HTTPS. A browser sends it to every port of 127.0.0.1, so another program that the user opens there could read it.
- Two guards inside the three outer layers, before a route is looked for and before a body is read (api/guards.py):
  - `OwnPage`: Host must be exactly the program's own address and port, else HOST_REJECTED; `localhost` is not it. Every method but GET
    needs `X-Requested-With` and, where sent, its own Origin and `Sec-Fetch-Site: same-origin`, else CSRF_REJECTED.
  - `LoginNeeded`: everything under /api but R-30's six open routes needs a login, by the address and not by the route: a route that a
    later step adds is closed by itself, and an address that nobody has says AUTH_REQUIRED too.
- The limit on a body, the innermost layer (S-20 round 2; `BodyLimit`; api/bodies.py): it counts a body while a route reads it, whatever Content-Length says.
  With a named length above the limit nothing is read, else at most one piece too many: IMAGE_TOO_LARGE for a photo, REQUEST_INVALID for any other body. A sender who
  goes away halfway leaves nothing stored, and the log has its request line alone, with the status null. Starlette's own limit answers in plain text, without a code.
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
  own files, with what caused it, at most 10; never its text, which could hold a path, a key or a record.
- S-20 round 3, of a look: INFO `photos were deleted` with how many, and how many had no row, only when some went; WARNING `removed photos are left for the next look`, once a
  look, with their number, `deleted photos are not marked yet` and `the look at the photos was cut short`; ERROR `a look failed by a fault of this program`, with which one.
- The log files, a line that cannot be written, a home folder's path (S-32 needs them): moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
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
  have no route yet. Any other 4xx becomes REQUEST_INVALID. Since S-19 round 2 the setup answers FORBIDDEN.
- S-20 round 2, stage `upload`, none `retryable`: CLAUDE_V3 §4.12's eight upload codes, with its statuses, from `ItemErrorCode` (libtool/items/items.py; its NOT_FOUND has
  stage `request`), `ImageErrorCode` (libtool/images/errors.py) and, for IMAGE_TOO_LARGE, api/bodies.py. `detail` says it in numbers, as "the photo is larger than 25,000,000 bytes".
- S-20 round 3, stage `view`: IMAGE_IN_USE (503, `retryable`; `ItemErrorCode`; owner, 2026-12-30). DB_BUSY does not fit: it tells of the database. Any other failure to read a photo's
  file stays INTERNAL.
- S-19 round 2, stage `auth`, none `retryable`: AUTH_REQUIRED and AUTH_INVALID_CREDENTIALS (401), AUTH_RATE_LIMITED (429), CSRF_REJECTED
  (403) and HOST_REJECTED (400).

4.14 Testing and CI.
- Unit and integration tests as built, file by file (S-04 to S-15): moved verbatim to HISTORY `[DOC r61]` (CLAUDE.md §5 item 12).
- Live: Built in S-10 round 5 and S-11
  round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12).
- The tests of S-18, round by round, and the helpers in tests/integration/server/: moved verbatim to HISTORY `[DOC r78]` (CLAUDE.md §5 item 12).
- S-19 round 1, in the same folder, with login_world.py: test_accounts.py and test_sessions.py. The time is passed in. After a restore the first
  start is killed at three points: before it ends the logins, before it sets the mark of a WAL, and right after.
- Its fix round (`[DOC r75]`): pytest writes each test's name into an environment variable, which Windows refuses above 32,767 characters.
  tests/conftest.py fails such a test on every system: a long value in `parametrize` needs an `id`.
- S-19 round 2, in the same folder: test_auth_routes.py (the routes, the throttle, one hash at a time, the search for planted texts) and
  test_guards.py (each route of the app's own list without a login; 30 foreign addresses and pages); tests/unit/test_throttle.py. The app gets its clock
  from the test. The client of app_world.py names the port and sends `X-Requested-With`; `serve` in database_child.py tells the program its real port.
- S-19 round 3, in the same folder: test_set_password.py (the command against the whole program, stopped and killed; five code pages; a real terminal,
  which Windows has none of for a test), AC-12 in test_main.py, and the command as a scene of test_files_in_use.py. `Running` in app_world.py asks the program
  in its second process and reads its log up to each request's line, so its pipe never fills (I-94): 380 bytes unread at most.
- S-20 round 1: tests/unit/test_image_turns.py (the turns; the test sets the loop's clock and says when each photo's work ends) and
  test_image_timeout.py; in tests/integration/server/, with items_world.py, whose photos are drawn: test_items.py (each kind, the places, closed items;
  a list of every file that Python opens to write), test_items_cut_off.py (killed at each step; each write refused; SQLite's own SQLITE_FULL)
  and test_photo_thread.py (the program's end); two scenes and one test with files really held in test_files_in_use.py.
- Its fix round (`[DOC r80]`): `threads_that_pause` (tests/conftest.py) runs a test three times: as the machine has it, and with a pause before or
  after each thing that a thread tells an event loop, where a slower machine may stop it. Whoever sets a loop's clock takes it (test_repo_hygiene.py).
- S-20 round 2, in tests/integration/server/, asked as a logged-in page (`Page`, items_world.py): test_item_routes.py; test_body_limits.py, which counts the pieces
  that are read and at the end refuses an upload over a real port before all of it is sent; test_public_config.py, with a 48-megapixel HEIC held in its thread;
  a scene and a test with files really held, for a photo that is shown, in test_files_in_use.py.
- S-20 round 3, in the same folder: test_photo_days.py (D-21 with the time passed in, a restore, files in use, foreign files) and test_photos_killed.py (a look killed at each step;
  the whole program killed in the middle of an upload and of a file, then started again); in test_files_in_use.py five with files really held and two scenes. `Page.at` logs
  in at another time; `serve` in database_child.py can stop in the middle of a photo's file.
- `.gitattributes` (S-18 round 1; I-62): the prompt files and the migrations' SQL files keep LF line ends on every system.
- CI: Built in S-07: `.github/workflows/ci.yml` with
  the jobs backend-linux and backend-windows of S-07's CI item; since S-18 round 1 the Windows job also fails when a prompt file has
  other line ends than LF, since round 2 a migration's SQL file too, and it runs tests/integration/server beside the unit tests; the frontend, contract and E2E jobs come with S-25.

END OF CLAUDE_V3_BUILT.md
