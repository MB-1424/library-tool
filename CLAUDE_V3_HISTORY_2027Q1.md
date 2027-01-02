# CLAUDE_V3_HISTORY_2027Q1.md — Library Tool V3 · Append-only records, 2027 Q1

This file continues CLAUDE_V3_HISTORY_2026Q4.md, which ends at its `[DOC r88]` entry, by the header rule of CLAUDE_V3_HISTORY.md: a new file per quarter, the next one CLAUDE_V3_HISTORY_2027Q2.md from 2027-04-01. The
rules of that header apply here unchanged: append only, a correction is a new `[CORRECTION rN]` entry, the same entry headings and decision-record template, binding only where CLAUDE.md or CLAUDE_V3.md cites an ID.

## [DOC r89] 2027-01-02 — S-22 build round 2 of 3: a click reads an item by its address, each failure has its code, and each attempt is stored with its price

- Before the edits (CLAUDE.md §5 item 2): branch v3-step-22-extraction-api at cc8cdf5 (the r88 commit), equal to its origin branch; docs at r88 and clean; PR #40 is a Draft. A round inside a step: no kickoff, nothing to
  archive.
- Where this entry lives: here, since a quarter has begun. CLAUDE_V3_HISTORY_2026Q4.md is not changed.
- Later evidence for round 1: both CI jobs green on cc8cdf5 (PR #40): 2,843 passed and 1 skipped on Linux, 2,591 and 1 on Windows, as `[DOC r88]` expected. So a silence over real TLS is a timeout there too, and
  each system's own store of certificates refuses the unknown one.
- Owner decisions (the prompt, 2027-01-02), cited "decision N of `[DOC r89]`":
  1. A foreign page with status 502 or 503 is tried once more, as what is unreachable is (D-34), as `[DOC r88]` describes it.
  2. A page with keywords alone goes by its keywords' script; in the other language it is left out and flagged.
  3. I-81's third comment stays, since S-22 may not touch scripts/.
- State changes: none. S-22 stays In progress. I-99 stays open: what it asks for is built, with a stub; the live reading is the evidence. No rule and no decision row changed.
- Requests to the Messages API: byte for byte the same. The 29 requests of the 15 evaluation items, with a made-up key and no network, by round 1's code, by this round's, and by the new address, for which the photos were
  uploaded, stored and read back: 29 of 29 bodies (30,907,023 bytes) and 29 of 29 sets of headers equal, all three ways.
- Built (backend/):
  - libtool/db/sql/0006_readings.sql: the key of a click, the job that read a part, a part's photos, the attempt log (§4.8).
  - libtool/readings/ (new): the click (readings.py), the attempt log (attempts.py), the one client for the whole program (claude.py).
  - libtool/jobs/: a start carries its key and each part's photos; the same key gives the same job. libtool/items/items.py: what a reading would be of, and its beginning as a change of the item.
  - libtool/api/readings.py (new): POST /api/items/{id}/extractions; errors.py: the codes of a refused start.
  - libtool/extraction/service.py: takes a stored photo as well as a fresh one (types only). provider/adapter.py: one comment.
- Chosen in this round, inside what the spec leaves open:
  - A start answers with the job itself, as GET shows it, and its address in `Location`. The key is 16 to 64 letters, digits, `-` and `_`.
  - The click's key is looked at before anything else, so a click that is sent again shows its job even when the item was given up, a photo was replaced or the program's key is gone since.
  - PROVIDER_AUTH at a start is 503: nothing was asked of Claude, and only the operator can help. JOBS_LIMIT_REACHED is `retryable`.
  - All photos are in memory before the job begins, so a photo that is replaced a moment later cannot fail the reading.
  - The client for Claude is made at the first reading, so a program without a key starts and shows everything else.
  - The attempt log stores apart from the job and goes on after it; the program's end tries once more and says what is lost.
  - The crop and the sizes of what was sent are not repeated in the attempt log: they stand with the part's photos, whose rows stay (D-21).
  - What was read of the title page keeps its printed parts (`printed`) beside the composed fields, for the review (S-28) and for S-23.
- Checked:
  - [integration] AC-5: a new file, V2's and those of S-18 to S-21 reach the same tables, a backup first; a second start changes nothing; a failing migration and a kill leave the file as it was. [manual] The migration
    check on a copy of V2's real database: 9 records and 1 account before and after, 7 of 7 and 5 of 5 of V2's columns equal, the JSON byte for byte; the restored backup too; the original's hash, size, time and folder
    unchanged.
  - [integration] AC-6, AC-7: 30 cases. Each photo in the call of its place; each part shown while the others wait; eleven refusals, none with a call; 20 starts at once with one key and with 20; an item given up just
    before and just after.
  - [integration] AC-8: 21 cases; the test names every code of a call and of a result and fails when one has none. Searched for 14 texts that were read, the key, the account's name, its shown name and the login's token:
    85 rows, answers of refusals and addresses (59,979 characters) and 151 log lines (59,424 characters); found: 0.
  - [integration] AC-9: 11 cases. Rows after a cancel, after the limit (with slowed threads), once a database that a second program really held is free, and at the program's end. While a reading waits, a photo of 48
    megapixels is taken in and a password is checked, /api/health answers 20 times, the middle one in 0.0002 s, the slowest in 0.004 s.
  - [static] AC-14: 2,911 tests pass on the Mac (2,844 at r88); ruff, format (287 files), mypy (281 files) and `uv lock --check` are clean; no package was added.
  - 24 deliberate breaks in scratch copies. 22 were caught at once. Two were not, and got a test each: the title page's flags lost, and an attempt stored with another job's number.
  - The tests that wait ran 20 times, four at a time beside 6 busy programs, with test_jobs_database.py: 68 passed each time.
  - [manual] The owner's steps for the live reading, word for word in two terminal windows with the whole program on its port, in a copy of the repo without backend/.env, against a pretend Claude on 127.0.0.1: all well,
    no key, no credit, one page failing, the program stopped. No value that was read and no key in the summary or in either window.
- A second program in this round's tests: it really holds the database (`hold`, `hold-to-write`) while attempts wait and while the program ends; it really holds a photo's file at a start (`held_by_another`), which the
  Mac does not refuse, so Windows' refusal is shown with the test's own clock as well; it is killed in the middle of the upgrade to a migration 7 and, as before, in the middle of a job.
- Only the CI jobs can confirm: on Linux the order of threads and loop with 20 starts at once; on Windows a photo's file really held at a start, a database really held while an attempt's row waits, migration 6's line
  ends. Expected: 2,910 passed and 1 skipped on Linux, 2,658 and 1 on Windows.
- Not verified: Claude itself (no call was made): AC-10 is the owner's. Whether a call that is cut off is billed. AC-11 to AC-13, which are round 3's.
- Question to the owner:
  - Q1: a photo whose file is gone (a broken disk, a file deleted by hand) refuses a start with NOT_FOUND, `the photo's file is not there`, since §4.12 has no code for it. S-27's Arabic copy for NOT_FOUND would say that
    there is no such item. (a) a code of its own, in round 3, whose copy says: upload this photo again (recommended); (b) it stays.
- Findings outside the scope, proposed as rows:
  - An attempt that ends in a fault of this program (an error that the classifier does not know) has no row in the attempt log, though it may have been billed. The job says INTERNAL and the log names the place.
  - The comment in libtool/observability/__init__.py places the attempt log's writer there; it is in libtool/readings/.
- Corrected in place (not Done; CLAUDE.md §5 item 7): CLAUDE_V3 §4.2 (the tree), §4.3 (a row for `readings`; the attempt log's writer leaves `observability`), §4.7 to §4.9, §4.11, §4.12; I-99; §7's owner queue; S-22's
  STATUS, where round 1's evidence is one line now, since a STATUS holds 15: its tests stand in `[DOC r88]`.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §4.3, §4.7, §4.8, §4.9, §4.11, §4.12, §4.14.
- IDs changed: CLAUDE.md header, §0's table. CLAUDE_V3: header; §4.2, §4.3, §4.7 to §4.9, §4.11, §4.12; §7 the owner queue, I-99; §9 S-22. CLAUDE_V3_BUILT: header; the sections above. This file: new, this entry.
- Checked and left unchanged: R-11, R-16, R-19, R-24, R-25, R-29, R-30, R-32; D-18, D-19, D-21, D-23, D-34; field-contract@v2; the prompts, the schemas as they are sent, settings.toml; migrations 1 to 5.
- Dismissed:
  - dismissed: storing an attempt in the same write as its part — a cancelled attempt ends after its job has, and its row would be lost.
  - dismissed: a refusal while an earlier reading's attempts still wait for the database — they wait apart, and nothing of the new reading depends on them.
- Documentation domains: none
- R-12 (reported, never a stop; added lines): code 601, tests 1,316, docs 137: 2,054 in all, against the estimate of about 1,130 (900 to 1,500). Its parts were estimated at 330, 640 and 160. tests/fake_api.py,
  moved with one line changed, is left out. The docs: this file 73, CLAUDE_V3.md 34, CLAUDE_V3_BUILT.md 28, CLAUDE.md 2.
- Size at the end: CLAUDE_V3.md 140,620 bytes and 1,074 lines, over its limit; CLAUDE_V3_BUILT.md 45,633 bytes and 361 lines, over its budget; both through this step's own text, and the next kickoff
  resolves them (item 12). CLAUDE.md 19,944 bytes and 116 lines; this file 73 lines.
