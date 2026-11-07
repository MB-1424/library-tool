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
