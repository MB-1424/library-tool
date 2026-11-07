# CLAUDE_V3_HISTORY_2026Q4.md — Library Tool V3 · Append-only records, 2026 Q4

This file continues CLAUDE_V3_HISTORY.md, which ends at its `[I-52 CLOSED]` entry (4,716 lines, near its about 5,000),
by that file's header rule: a new file per quarter, the next one CLAUDE_V3_HISTORY_2027Q1.md from 2027-01-01. The rules
of that header apply here unchanged: append only, a correction is a new `[CORRECTION rN]` entry, the same entry
headings and decision-record template, binding only where CLAUDE.md or CLAUDE_V3.md cites an ID. The doc lint reads
both files, oldest first, in items 1, 2, 4, 5, 6 and 7 (I-52).

## [DOC r25] 2026-11-07 — S-10 build, round 4 of 5: four owner decisions; the fault scenarios; HISTORY's second file

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-10-provider-adapter at 1a788fe (round 3's commit, pushed),
  equal to its origin branch, clean, docs at r24; `git fetch`: `origin/v3` still f93d075, so no merged step to record
  and nothing to archive; S-10 stays In progress. No new step begins, so item 12 only reports sizes: CLAUDE_V3.md
  145,246 bytes at r24, over the 135 KB limit and the 125 KB budget (allowed inside the step); CLAUDE.md 19,977 bytes;
  CLAUDE_V3_HISTORY.md 4,704 lines.
- Where this entry lives: here, the first entry of HISTORY's second file, which decision 3 (a) of `[DOC r22]` starts
  in S-10 round 4; CLAUDE_V3_HISTORY.md's last entry, `[I-52 CLOSED]`, points here, and nothing above it changed.
- Later evidence for round 3: CI green on backend-linux and backend-windows for the round-3 commit on the Draft PR
  (owner, 2026-11-07), appended to the STATUS.
- Owner decisions on the round-3 report (owner, 2026-11-07), in substance. The prompt names them "of [DOC r24]", the
  round whose report asked them; they are recorded and cited as "of `[DOC r25]`", the entry that records them, as the
  docs cite earlier ones, because "decision 1 (b)" and "decision 2 (a) of `[DOC r24]`" already name the public-API
  call and the non-JSON logging rule, and no two citations may read alike:
  - Decision 1 (a) of `[DOC r25]`: round 3's 1,433 counted lines accepted; rounds 4–5 as planned.
  - Decision 2 (a) of `[DOC r25]`: D-32's updated parenthetical is kept (wording only; the decision is unchanged).
  - Decision 3 (b) of `[DOC r25]`: `inference_geo` is passed as `create`'s typed parameter, not through `extra_body`;
    the wire must stay identical, with tests; the spec and §4.5 corrected in place.
  - Decision 4 (b) of `[DOC r25]`: any body that is not the API's own error shape, JSON or not, is logged by status and
    kind only, never its content (the same concern as I-50); with a test; §4.6 and the spec say so.
- Built in round 4 (S-10 STATUS "round 4 of 5, In progress"):
  - Decision 3 (b): contract.py's arguments carry `inference_geo` at the top level and no `extra_body`, which the
    contract's tests now ban; those tests, changed first, failed 4 of 30 on the old contract. The wire before and after,
    for the same request through the fake: the same 10,569 bytes, raw SHA-256 23c59cfa070f3ac9…, its keys in the order
    max_tokens, messages, model, inference_geo, output_config, service_tier, thinking (`create`'s own order, which the
    `extra_body` merge had kept); test_the_whole_body_on_the_wire pins every key and value and passed before and after.
  - Decision 4 (b): the adapter logs `error_body` only for a status of 300 or more that the classifier did not call
    `not_api`, so a proxy's JSON page, a gateway's JSON error and JSON that is not an object keep only their status and
    kind, like a firewall's HTML page; the tests (those four bodies at DEBUG, the API's own error body still logged)
    failed 3 of 5 before the change.
  - AC-7: tests/integration/test_provider_faults.py, 26 tests: 23 scenarios in one table, each asserting the outcome,
    the code, every attempt's kind, the waits and an attempt count equal to the requests the transport received; a
    refusal's category; a read timeout past the deadline (the first attempt takes 900 s of the 920 s call deadline on
    the adapter's injected clock: one request, PROVIDER_TIMEOUT); a hung call cancelled (one request, one WARNING line
    with outcome cancelled, the cancellation re-raised). The adapter gained `clock=` (default `time.monotonic`) for
    that scenario; each attempt's wall clock stays asyncio's. fake_api.py now holds the request, settings and call that
    both integration files use.
  - I-52 (AC-12): tools/check_docs.py reads CLAUDE_V3_HISTORY.md and every `CLAUDE_V3_HISTORY_<year>Q<n>.md`, oldest
    first, in items 1 (the newest `[DOC rN]`), 2 (definitions, citations and records), 4 (records added since the
    base), 5 (each file only grows from its base; one new since the base grows from nothing, one at the base never
    goes; the base's files listed by `git ls-tree` or found in `--base-dir`), 6 (the patterns and the documentation
    domains) and 7 (the 220-character limit, which the I-52 row did not name). backend/tests/unit/test_check_docs_history.py,
    11 tests, failed 11 of 11 on the round-3 lint and then passed; test_check_docs.py's 16 pass unchanged.
  - Results: ruff "All checks passed!"; format "65 files already formatted"; mypy "Success: no issues found in 65
    source files"; pytest 817 passed (775 at round 3); `uv lock --check` (backend/.tools/uv 0.13.5) passed; doc lint
    PASS.
  - R-12 (reported, never a stop): code 150, tests 675, docs 174; round 4 in full 999 lines, counted alike (no V2
    port), against the plan's about 800.
- Round 5 prepared, not run: the owner's checklist, the live check's three calls and their expected cost are in the
  round-4 report. anthropic 2.4.0 (PyPI, read 2026-11-07: uploaded 2026-11-02T19:08:03Z, Apache-2.0, Python ≥ 3.10
  with 3.14 listed, not yanked) passes the 7-day rule only from 2026-11-09 19:08 UTC; the pin stays 2.3.0 (R-26).
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-10 spec's Request (`inference_geo`), Logging (decision 4
  (b)), Rounds, Stop conditions (`create`'s `inference_geo` parameter in place of `extra_body`) and Touches (round 4);
  the STATUS.
- Current-truth updates (item 10): §4.2, §4.5, §4.6, §4.11, §4.14; both headers and CLAUDE.md §0 and §5 item 1 name
  HISTORY's files, and §5 item 6 puts new entries at the end of its newest file.
- IDs changed: CLAUDE.md header, §0, §5 items 1 and 6. CLAUDE_V3: header; §4.2; §4.5; §4.6; §4.11; §4.14; §7 I-52
  (row removed); §9 S-10 (corrected; STATUS). CLAUDE_V3_HISTORY.md: `[I-52 CLOSED]`, its last entry. This file:
  created, with this entry. State changes: I-52 open → closed (S-10 round 4). S-10 stays In progress; D-32 and D-34
  stay Accepted.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 146,584 bytes and 1,295 lines, over the 135 KB limit and the 125 KB budget inside the
  step, which only warns (CLAUDE.md §5 item 12); CLAUDE.md 20,082 bytes and 123 lines, over its 20 KB limit by 82
  bytes (this entry's §0 and §5 names), which inside the step only warns: the next kickoff moves a block that is not
  a rule out of it (item 12); CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 74 lines.

## [DOC r26] 2026-11-07 — S-10 build, round 5 of 5: four owner decisions; the live check; S-10 In review

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-10-provider-adapter at 3f0b96d (round 4's commit, pushed),
  equal to its origin branch, clean but for the gitignored backend/.env; docs at r25; `git fetch`: `origin/v3` still
  f93d075, so no merged step to record and nothing to archive. No new step begins, so item 12 only reports sizes:
  CLAUDE_V3.md 146,584 bytes and CLAUDE.md 20,082 bytes at r25, both over their limits (allowed inside the step);
  CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 74 lines.
- Later evidence for round 4: CI green on backend-linux and backend-windows for the round-4 commit on Draft PR #27
  (owner, 2026-11-07), appended to the STATUS.
- Owner decisions on the round-4 report (owner, 2026-11-07), in substance, each cited "of `[DOC r26]`":
  - Decision 1 (a) of `[DOC r26]`: round 4's 999 counted lines accepted; round 5 as planned.
  - Decision 2 (a) of `[DOC r26]`: the citation convention: "of [DOC rN]" names the entry that records a decision;
    written as a standing rule in CLAUDE_V3 §0.
  - Decision 3 (a) of `[DOC r26]`: once a newer HISTORY file exists at the base, older HISTORY files cannot change at
    all; a doc-lint rule with a test that fails first on the round-4 lint; built in this round.
  - Decision 4 (a) of `[DOC r26]`: the live check runs at max_tokens 4,000, effort low, adaptive thinking; ceiling about
    $0.13.
- The owner's round-5 checklist (owner, 2026-11-07): the Console shows $100.00 of $100.00 promotional credit, applying
  to the API, granted 2026-11-03 and expiring 2026-12-06 (UTC); the spend limit is above $1; the key is the existing
  dev-workspace key, expiring 2027-01-19; the owner placed it in backend/.env as PROVIDER_API_KEY; backend/.env shows as
  ignored in VS Code and is absent from Source Control; `env | grep -c '^ANTHROPIC'` printed 0.
- New risk (owner, 2026-11-07): the credit expires 2026-12-06, so S-04's evaluation (which needs S-11, which needs I-04
  from the S-06 visit) must run before then; recorded in I-39 and in the S-04 outline.
- Built in round 5 (S-10 STATUS In review):
  - Decision 3 (a): tools/check_docs.py item 5 fails an older HISTORY file that changed while a newer one is at the
    base ("<file> is frozen: <newer>, a newer HISTORY file, is at the base, so it never changes"); the base's newest
    file may still take a last entry in the change that starts the next one, as CLAUDE_V3_HISTORY.md took
    `[I-52 CLOSED]`. Two tests in backend/tests/unit/test_check_docs_history.py: the freeze failed on the round-4 lint,
    which answered "0 failures → PASS" for an entry appended to the old file, and passes now; the guard for the newest
    file passes on both. CLAUDE.md §5 item 6 says so. The PR's own base, f93d075, holds no second file, so round 4's
    `[I-52 CLOSED]` stays allowed; from S-10's merge on, CLAUDE_V3_HISTORY.md is frozen.
  - The live check: backend/scripts/live_check.py (with scripts/__init__.py; mypy now checks scripts/), run by hand once,
    2026-11-07, on the owner's Mac, through the adapter, with the key that the app's settings load from backend/.env;
    it shows request and workspace ids by prefix and length only and searches every line it prints or logs for the key
    and for any `sk-` key before printing. Its offline parts (the cards, the contract, the search, the masking) are in
    tests/unit/test_live_check.py, 5 tests. Before the run this shell held no `ANTHROPIC_` and no `PROVIDER_` name.
  - The run (AC-10, [integration, live]; max_tokens 4,000, effort low, adaptive thinking; each call one attempt):

    | Call | Model | Synthetic card | Outcome, code | HTTP | Input, output tokens | Cache creation, read | Tier, geo | Cost µUSD | ms |
    |---|---|---|---|---|---|---|---|---|---|
    | 1 | claude-sonnet-5-5 | 480 × 160 | ok, "LANTERN" read | 200 | 400, 14 | 0, 0 | standard, global | 940 | 2,556 |
    | 2 | claude-opus-5-5 | 480 × 160 | ok, "LANTERN" read | 200 | 400, 14 | 0, 0 | standard, global | 1,880 | 1,719 |
    | 3 | claude-sonnet-5-5 | 3,000 × 3,000 | provider_error, PROVIDER_IMAGE_REJECTED | 400 | — | — | — | — | 695 |

    Every call returned a request id (`req_`, 28 characters) and a workspace id (`wrkspc_`, 31 characters), and the
    returned model was the one asked. Total 2,820 micro-USD ($0.00282), the costs matching the price table (400 × $2
    and 14 × $10 per million on Sonnet, twice that on Opus). "no-key check: pass (18 printed lines and 6 log lines
    searched)"; "AC-10 expectations: all held"; exit code 0; run once, no rerun.
  - The API's own message for the oversized card (`invalid_request_error`): "messages.0.content.1: image dimensions
    3000x3000 exceed the maximum image size of a model named on this request and would be downsized to 1932x1932;
    scale the image to at most 1932x1932 or set the image's oversized_image setting to "downsize"". The classifier's
    word rule ("image") matched it, so it stays; a row in tests/unit/test_provider_classify.py pins the real message
    and classify.py's note cites it. A square card would have gone to 1932 × 1932: for a square image the 4,784-token
    cap (69 × 69 = 4,761 visual tokens) binds before the 2,576-pixel edge, which §4.4's sizing already checks.
  - Results on the final code: ruff "All checks passed!"; format "68 files already formatted"; mypy "Success: no
    issues found in 68 source files"; pytest 825 passed (817 at round 4); `uv lock --check` (backend/.tools/uv 0.13.5)
    passed; doc lint PASS. The pin stays anthropic 2.3.0 (2.4.0 passes the 7-day rule only from 2026-11-09 19:08 UTC).
  - R-12 (reported, never a stop): code 216, tests 85, docs 154; round 5 in full 455 lines, counted alike (no V2
    port), against the plan's about 550. S-10 in all: 975, 1,249, 1,433, 999 and 455.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-10 spec's Rounds and Touches (round 5); the STATUS, now In
  review with every AC's evidence across the five rounds.
- Current-truth updates (item 10): CLAUDE_V3 §0 (the citation rule), §4.2, §4.3, §4.5 (the live facts), §4.6 (the
  API's image message), §4.11 (the scripts), §4.14 (the live check built), §4.15 (anthropic 2.4.0's date), I-39 and the
  S-04 outline (the credit's expiry); CLAUDE.md §5 item 6 (the freeze) and §7 (the live check's command).
- IDs changed: CLAUDE.md header, §5 item 6, §7. CLAUDE_V3: header; §0; §4.2; §4.3; §4.5; §4.6; §4.11; §4.14; §4.15; §6
  S-10 and the S-04 outline; §7 I-39; §9 S-10 (corrected; STATUS). This file: this entry. State changes: S-10 In
  progress → In review (CLAUDE_V3 §6 and the header); D-32 and D-34 stay Accepted.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 149,269 bytes and 1,316 lines, over the 135 KB limit and the 125 KB budget, and CLAUDE.md
  20,313 bytes and 124 lines, over its 20 KB limit: inside the step both only warn, and S-10's merge makes the next
  kickoff resolve them (CLAUDE.md §5 item 12); CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 146 lines.
