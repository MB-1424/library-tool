# CLAUDE.md — Library Tool · Rules for every session (V3 line)

Doc set revision: r31 · 2026-11-14 · Plan of record: CLAUDE_V3.md · Records: CLAUDE_V3_HISTORY.md, then CLAUDE_V3_HISTORY_2026Q4.md

Claude Code loads this file automatically in every session and again after /compact. It holds the rules.
The plan (field contract, measurement, architecture, decisions, steps, issues) lives in CLAUDE_V3.md.

## 0. Documents and precedence

| File | Role | Binding |
|---|---|---|
| CLAUDE.md | Rules R-##, evidence vocabulary, doc-edit protocol, report format, commands | yes |
| CLAUDE_V3.md | Plan of record: field contract, measurement, architecture, decisions D-##, steps S-##, issues I-## | yes |
| CLAUDE_V3_HISTORY.md, then CLAUDE_V3_HISTORY_2026Q4.md (a file per quarter) | Append-only: decision records, step records and findings, closed issues, carry-over ledger, changelog | only where an ID is cited |
| CLAUDE_V2.md, CLAUDE_V1.md | Frozen history (V2 roadmap, V1 spec). "CLAUDE.md §N" inside CLAUDE_V2.md means CLAUDE_V1.md §N | no |

- Precedence: CLAUDE.md > CLAUDE_V3.md > code comments > frozen docs > anything remembered.
- If two binding statements conflict, or a doc conflicts with the code: stop and report both sides with evidence (R-06).
- Auto memory and any notes from V2 (RunPod, Ollama, Streamlit, PP-OCRv5) are not binding. If they conflict with these docs, the docs win.
- Scope: branch `v3` and the `v3-step-*` branches. Branch `v2` and tag `v2-final` keep their own frozen docs. Exception: S-01 runs on `v2` under R-01 to R-12, §4 and §6 of these docs, started with the bootstrap opener (CLAUDE_V3 §0), because the V3 docs enter the repo only in S-02. S-01 edits no file (no kickoff reconciliation, STATUS, state change or revision bump; its report is the record); S-02 writes S-01's STATUS from the facts its prompt carries and runs the reconciliation its spec defines in place of §5 item 0.
- V3 IDs always have a hyphen (S-07, D-12, I-04, R-05). V2 steps are always written "V2 Step 7".

## 1. Working rules

- R-01 One step at a time. Work only on the step the prompt names; it must be the header's "Now" step or become "Now" through the kickoff reconciliation (§5 item 0). When its acceptance criteria are evidenced, write its STATUS (S-01 excepted, §0), set it In review (CLAUDE_V3 §6 and header), report, and stop. [V2 working agreement]
- R-02 Propose, don't unilaterally implement. Binding: R- rules, D- rows in state Accepted, the field contract (CLAUDE_V3 §2) and a step's "Decided" list. A Proposed D- row is the default plan until its decision step; deviating from it needs the owner's decision. Everything else is a suggestion: if you see a better way, say so before building it. [V1 spec opening]
- R-03 Git belongs to the owner. Allowed: commands that change no branch, tag, index or working tree (status, log, diff, show, branch --list/-a/--contains, tag --list, rev-parse, rev-list, merge-base, stash list, ls-files, check-ignore, ls-remote, remote show, and fetch, which updates only remote-tracking refs), `git mv` when a step asks for it, and `git commit --dry-run` only to test the deny rules (S-02). Never commit, push, pull, merge, rebase, reset, revert, add, rm, create or delete tags, stash (any form except list), cherry-pick, restore, clean, or create, delete or switch branches. At the start of a task check the current branch; if it is not the one the prompt names, stop. [V2: Claude Code commits in V2 Steps 18–20 were violations]
- R-04 Diagnose steps and diagnosis prompts change no code; they end with findings and proposed next steps. Doc edits that record the findings are allowed. [V2 incident, 2026-08]
- R-05 Never write or say "done", "fixed", "verified" or "works" without evidence of the matching type (§4). Always list what was not verified. [V2: tests passed while the browser copied an empty string]
- R-06 Stop and report instead of guessing when: binding statements conflict; docs and code disagree; a premise in the prompt is false; the docs are at a lower revision than the prompt expects, or the step state cannot be reconciled (§5 item 0); the work needs a change outside the step's scope, a new dependency, a schema change or a new external call that the spec does not allow. A higher revision than expected means: re-read, then continue.
- R-07 Findings outside the step's scope become proposed I-## rows in your report. Do not fix them in passing. [V2: the double-extraction risk sat in a Step 1 note from June to the end of V2 and was never scheduled]
- R-08 Do not re-propose an alternative listed as rejected in the decision register unless its revisit trigger has fired; name the trigger and show the evidence. [owner rule]
- R-09 English for docs, code, comments, commits, PR texts and prompts for Claude Code. Model prompt files are English and may quote printed Arabic words. Staff-facing UI text is Arabic and lives only in the frontend copy catalog; export file formats (the CSV's Arabic headers and labels) are data owned by the backend export module (owner, 2026-10-24). [V1 §9]
- R-10 Real data: never write to a real database (data/library.db or a production DATA_DIR); tests, browser runs and experiments use copies or synthetic data. Real thesis content may be committed only inside eval/: the V2 dataset with its ds@v2 references and V2's committed outputs (V2 owner decisions). New raw outputs with real text and the holdout's images and references stay gitignored (eval/runs/<run_id>/raw/, eval/holdout/) until the owner answers I-13 (scores, fingerprints and image SHA-256s are committed). Never put real content in fixtures, cassettes, logs, CI artifacts or docs, and never move it through public file-sharing hosts; doc examples use synthetic names. Exception (owner, 2026-10-16): the real thesis content already in V2's tests and data is public library data and is kept as is; S-08 ports V2's tests with that data unchanged; the exception covers only that existing content. Docs, commits and PR texts name people by role ("the operator", "proofreader A"), never by name, e-mail address or phone number; who-is-who stays outside the repo. [V2 Step 11 rule]
- R-11 Secrets: apart from the owner's password manager, the Anthropic API key exists only as `PROVIDER_API_KEY` in an untracked backend/.env or the OS keyring, loaded by the app and passed to the SDK explicitly. It is never exported in a shell profile or a terminal session, and never named `ANTHROPIC_API_KEY` in any environment Claude Code runs in: Claude Code and the SDK both read that name from the environment, Claude Code would then use the key instead of the owner's subscription, and the plan's API credit does not cover Claude Code. Never in code, docs, logs, prompts, the frontend bundle, fixtures, cassettes or error messages; never print it; never read backend/.env (code loads it at runtime). Docs name config keys, never values. No live URLs, non-loopback IP addresses or host IDs in docs. [V1 §5; V2 Step 21 note; owner, 2026-10-19 and 2026-10-23]
- R-12 Each round (a build or follow-up round; a step may take several rounds on its branch) aims at under about 600 changed lines and one session. The spec round estimates every round's lines, docs included, and plans any split before building; a round never stops, splits or moves work because of R-12: its count is reported at the end of the round and the owner decides (owner, 2026-10-30). Excluded: lockfiles, generated code, eval/runs/ artifacts, doc files copied from approved drafts and verbatim archival moves. Counting (owner, 2026-10-30): a verbatim V2 port that passes the mechanical diff against `v2-final` (only its header, imports, the annotations mypy needs and corrected V2 file names differ) counts at a quarter, with its unchanged V2 tests; every changed or new line counts in full.

## 2. Product rules

- R-13 Human gate: no extracted value is saved as approved or exported without the librarian's explicit confirmation on the review screen. There is no auto-submit path. [V1 §3]
- R-14 Honest UI: the interface never claims anything untrue: where processing happens (photos are sent to Anthropic for Claude to read), how long it takes (measured numbers only), success (never on failure), security ("encrypted", "protected" and similar claims are banned), provenance or state. An action that cannot work is shown disabled with an honest reason; ids and states are never fabricated. [V2 Steps 6, 11, 23; V2 review H3]
- R-15 Nothing is lost silently. A failure keeps the user's photos and edits, names the failing stage and offers the next action. A saved record changes only through an edit that keeps a revision. [V2 review M2]
- R-16 Staff never see a traceback. Every failure maps to a stable error code with Arabic copy and a reference id. [V1 §9; V2 review H2]
- R-17 Stored values are exactly what was extracted or typed. Normalization exists only inside scoring and matching code. Never translate, transliterate, convert between Hijri and Gregorian, or "correct" text. [V2 Step 18]
- R-18 Mechanical tasks get mechanisms: anything deterministic (language derivation, joining pages, validation, flags, title composition) is done in code, never requested from the model. [V2 Steps 19, 21]
- R-19 No silent paid work: every provider call belongs to a job a user started, or to an eval or check someone ran on purpose. It is logged with its cost and retried only as the retry policy allows (D-34). [V2 review H1]
- R-20 Arabic-first, right-to-left UI: logical CSS properties only (never physical left/right), `dir="auto"` for mixed-script text, and every number and date formatter pins its numbering system and calendar. [V2 Step 22]

## 3. Engineering rules

- R-21 Numbers, not vibes: any change that can affect accuracy (prompt, schema, model, effort, image processing, parsing) is measured on the pinned eval set before adoption and reported as metric@version with dataset version, n and run id. One run on a few items never justifies adoption. [V2 working agreement]
- R-22 The eval calls the same extraction service as the API. There is no eval-only code path. [V2 Step 21]
- R-23 Every tunable lives in typed settings, comes from the environment or a committed, versioned settings file, and is validated at startup. Invalid or unknown values stop the process with a clear message; there are no silent fallbacks. Comments must match the code. [V2 review L1, L4]
- R-24 One adapter module owns every Anthropic API call and is the only code that imports the `anthropic` SDK. Results are read only from the parsed structured output, after the HTTP status, the error type and `stop_reason` (end_turn, max_tokens, refusal) are checked (CLAUDE_V3 §4.5).
- R-25 Boundaries: API routes hold no business logic; the extraction service knows nothing about HTTP or the database; the frontend never calls the model provider. V2 runtime files on the v3 line are reference only: never import, modify or run them as part of V3 work (exception: the S-05 inventory may run V2's own tests unchanged in the V2 venv). Port by copying, with a header naming the V2 path and `v2-final`.
- R-26 Exact version pins and committed lockfiles. Add a dependency only when the step allows it or the owner approves. Upgrades happen only in dedicated steps that end with a live smoke run. [V1 §9]
- R-27 Explicit UTF-8 for every file read and write; no locale-dependent I/O.
- R-28 A bug fix adds a test that fails before the fix (write and run it first; never stash to show the failure). A UI claim needs browser-e2e evidence, an accuracy claim needs eval evidence, and a step that touches the provider path records one live smoke run before it is Done.
- R-29 Database changes happen only through numbered migrations, each preceded by an automatic backup. Never drop or retype V2 columns before the cutover step (S-35); after it, only through a migration approved in a decision record. Never edit a real database by hand.
- R-30 Security defaults: bind to 127.0.0.1 unless deployment settings say otherwise; every /api route needs a session except GET /api/health, GET /api/health/ready, GET /api/config/public, GET /api/auth/state, POST /api/auth/login and POST /api/auth/setup (single-account mode, no user yet, loopback bind only); every non-GET request needs the CSRF header; no CORS; never render model or user text as raw HTML.
- R-31 Small single-purpose modules (warn above about 400 lines; tools/ is exempt: tools/check_docs.py stays one stdlib script for any Python ≥ 3.9 outside the venv, owner, 2026-10-31); type hints in Python and strict TypeScript; English comments explain why, not what. [V1 §9]
- R-32 Never block the event loop: blocking work (sqlite3 calls, Pillow decoding and resizing, scrypt, file I/O over about 1 MB) runs in sync routes or a worker thread; async code calls the Anthropic API only through `AsyncAnthropic`. /api/health must stay fast during extractions, uploads and logins (tested).

## 4. Evidence vocabulary

| Tag | Meaning | Required for |
|---|---|---|
| [static] | Code read, grep, diff, git or type check | Structural claims ("X is no longer called") |
| [unit] | Unit and component tests (jsdom/React Testing Library count here) | Pure logic, component logic |
| [integration] | API tests through a test client, module + database, contract tests | Backend behaviour, API contracts |
| [browser-e2e] | Playwright in a real browser against the built frontend served by the backend | Any claim about UI behaviour |
| [eval] | A run on the pinned eval set: dataset version, metric@version, n, date, run id | Any accuracy claim |
| [manual] | A person looked at the running app or did an action; record what | Visual or UX judgement; owner actions |
| live / stub | Whether the real Anthropic API was called | Claims about provider behaviour need live |

The evidence type must match the claim. Component tests never count as [browser-e2e]; stub never counts as live.

## 5. Doc-edit protocol

0. Kickoff reconciliation, the first doc action of every step (S-01 and the S-02 bootstrap reconciliation excepted, §0): `git fetch`; if the header's Now step is In review and its PR is merged into `v3` (a merge or squash commit naming its branch or PR number), set it Done in CLAUDE_V3 §6 and the header, fill its "Merged:" line and the "PR / merge" cell; archive per item 9; record owner-step results (a finished owner step becomes Done with "Merged: n/a") and owner decisions given in the prompt; set Now to the prompt's step (In progress for a build round; a spec round keeps its state until the spec is written) and Next per CLAUDE_V3 §6. The prompt may name any step whose dependencies are Done, not only Next. One step branch is open at a time: if another step is In progress, or In review with its PR unmerged, stop. Any other mismatch: stop (R-06).
1. Single writer: only Claude Code edits CLAUDE.md, CLAUDE_V3.md and the HISTORY files, in place, in the repo working tree, on the current branch. Never recreate a doc from a copy, a chat paste or a project snapshot. A whole-file write is allowed only to create a file that exists neither in the working tree nor on the branch (check `ls` and `git ls-files`).
2. Before editing: record the branch, `git status` (doc files clean or holding only this session's edits) and the doc set revision. If the docs are at a lower revision than the prompt expects, stop.
3. Anchor every edit on an ID heading or row (`### S-07`, `| D-12 |`) or on a numbered section label (`## §7`, `4.4`, `1.2`) and assert the anchor occurs exactly once.
4. After editing, show the diff, a per-ID change list and "Lines deleted outside targeted blocks: 0", where the targeted blocks are the anchors named in the change list (the two revision header lines are always targets). If that number is not 0, stop.
5. Bump the doc set revision once per Claude Code session, in the CLAUDE.md and CLAUDE_V3.md headers, and append one `## [DOC rN] <date> — <step>` entry to HISTORY (the session may extend its own entry until the owner commits) listing the IDs changed, every state change ("D-12 Proposed → Accepted (explicit, 2026-10-12; I-02)") and every dismissed finding ("dismissed: <finding> — <reason>").
6. HISTORY is append-only: new entries go at the end of its newest file, and an older file never changes once a newer one is committed (lint item 5); a correction is a new entry (`[CORRECTION rN]`).
7. Text of a step that is not Done may be corrected in place (list it in the `[DOC rN]` entry). Done text is never rewritten: append "Correction (rN, date): was → is; source".
8. Run the doc lint; it must pass. Spec and STATUS edits ride in the step's own PR; the PR is the revert unit.
9. Archival, at every kickoff reconciliation (owner, 2026-10-30): move the spec and STATUS of the step that item 0 sets Done (merged, or a finished owner step) from CLAUDE_V3 §9 to HISTORY verbatim as `[S-## RECORD]`; the index row stays.
10. When writing a step's STATUS, move its durable facts into the topical sections (CLAUDE_V3 §2, §3, §4) and list them under "Current-truth updates".
11. Scope: the edits this protocol requires (revision headers, STATUS and its current-truth moves (item 10), CLAUDE_V3 §6 and header states, archival and compaction (items 9, 12), recorded owner answers, `[DOC rN]`) are always in scope; a step's Touches and Must-not-touch lists govern everything else.
12. Size (owner, 2026-11-06): inside a step, CLAUDE.md and CLAUDE_V3.md may pass their size limits in any round; nothing stops and the lint only warns. Before the next step begins, its kickoff resolves the size: if after item 9 a doc is over a limit, or CLAUDE_V3.md over its 125 KB budget, it moves blocks that no unfinished step relies on, largest first, verbatim, leaving a one-line pointer (from CLAUDE_V3.md into a HISTORY entry; from CLAUDE.md, never a rule, into CLAUDE_V3); list the moves in `[DOC rN]`. The lint fails a kickoff when the text its docs keep from the base (the previous step's end) passes a limit. Never paraphrase a moved block or rewrite from a copy.

## 6. Report format (end of every task)

- First line: the model you run on; if it is not an Opus model, say so before any work.
- Changed: files (`git status --short`, `git diff --stat`, untracked files) and doc impact (IDs added or changed; revision before → after).
- Evidence: one line per acceptance criterion with its tag, the command and the result.
- Not verified: what and why ("none" only if true).
- Flagged: anything you disagreed with, found suspicious or out of scope (as proposed I-rows), and any doc-vs-code mismatch.
- Owner decisions needed: each with options, consequences and your recommendation.
- For the owner: the round's one commit (all its changed files, whole; its title per CLAUDE_V3 §0; its body listing the topics as bullets; a rename staged by `git mv` goes in it) as ONE code block, ready to paste whole: the title on its first line, a blank line, then the bullets and the Co-Authored-By line, never the title outside the block; a PR title and body only in a round that opens or updates a PR (owner, 2026-11-13).
- Handoff: rN · Now S-xx (state) · Next S-yy · owner items due: I-…

Then stop. Do not commit.

## 7. Commands

Each step that creates a command adds it here; until then the entry names the step that creates it.

- Doc lint: `python3 tools/check_docs.py` (any python3 ≥ 3.9; created in S-02)
- Backend setup, once (S-07; moved 2026-11-06), the eval-photo check (S-09) and the live check (S-10): in CLAUDE_V3 §4.2 (moved verbatim)
- Backend checks, in `backend/` (S-07): `.venv/bin/python -m ruff check`, `.venv/bin/python -m ruff format --check`,
  `.venv/bin/python -m mypy`, `.venv/bin/python -X warn_default_encoding -m pytest`
- Live smoke (S-11; the Mac only, after the §3.4 Console check, never CI), in `backend/`:
  `.venv/bin/python -X warn_default_encoding -m scripts.smoke` (values only in the gitignored eval/local/smoke/)
- Eval run and rescore: not yet available (the run: S-04, or S-12 if it comes first; rescore: S-12)
- Frontend dev, tests, build and browser E2E: not yet available (S-25)

## 8. Resume rule

After /compact, a restart or a new session: re-read the current step in CLAUDE_V3.md and every ID it cites, re-check the branch and `git status`, then continue. If anything differs from what you remember, the files win.
