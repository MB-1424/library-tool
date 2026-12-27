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

## [S-10 RECORD] 2026-11-13 — archived verbatim from CLAUDE_V3 §9 at the S-11 spec kickoff (r27)

### S-10 — Provider adapter: request contract, outcomes, retries, deadlines, pricing
Type: build · Phase: P1 · Branch: v3-step-10-provider-adapter · Depends on: S-07, S-38 · Decision output: D-34 (the
owner, at the latest before round 3 builds the policy)

Goal: every call to Claude goes through one adapter that sends exactly the §4.5 request with the owner's key and
returns a typed outcome, with its §4.12 code, usage, cost and request id, after at most two attempts within fixed
deadlines, logged without secrets or content; proved on a mock transport and by one live call per model; built in
five rounds on this branch (R-12; Q1, owner, 2026-11-07).
Why now:
- Observed: S-04, S-11 and every extraction reach Claude only through this adapter (R-24, §6); V2 never retried
  (NC-05), had one 360 s timeout tuned to a pod proxy (NC-09, K-165) and logged no failure (K-163, K-166).
- Observed in the SDK's source (anthropic v2.3.0 and v2.6.0; `[DOC r20]`): `import anthropic` calls
  `logging.basicConfig` when `ANTHROPIC_LOG` is `debug` or `info`, a plain root handler beside S-38's;
  `ANTHROPIC_CUSTOM_HEADERS` adds headers to every request even with the key and base URL passed; the
  `ANTHROPIC_OPEN_TELEMETRY*` names set tracing, span content included, unless the client is given its own option; the
  default HTTP client adds proxies from the environment and from the macOS or Windows proxy settings unless a transport
  is passed; the key goes out as `Authorization: Bearer`; `messages.parse` takes no `inference_geo` (`create` does); a
  raw response's `parse()` checks the text against the schema, so a truncated or refused output raises before
  `stop_reason` is read.
- Observed (`[DOC r20]`): httpx2 verifies TLS against the OS trust store (truststore) and reads `HTTP(S)_PROXY`,
  `NO_PROXY`, `SSL_CERT_FILE` and `SSL_CERT_DIR` unless `trust_env` is off; its timeouts bound each network wait, not
  the request; the API also sends `timeout_error` with a 500; the §4.15 prices are unchanged.
Decided (binding for this step; the §6 outline, §4.5 (D-32), §4.6, §4.12, §4.14 and the owner's rules cited):
- Module (R-24, R-25, §4.3; MF-18): `backend/libtool/provider/` owns every Anthropic call; one module in it imports
  `anthropic` and no other code does (a scan of libtool/, evals/, scripts/ and tests/); the rest works on plain data and
  knows no domain meaning: S-11 passes in the Pydantic model, the images (S-09's JPEGs) and the texts.
- Client (§4.5): `AsyncAnthropic` with `api_key` from `PROVIDER_API_KEY` and `base_url` from `PROVIDER_BASE_URL`, both
  passed (R-11), `max_retries=0` (NC-05), explicit timeouts and its own `http_client`.
- Request (§4.5, D-32; MF-19, OD-12, NC-10, PM-15), unit-tested field by field: `messages.with_raw_response.create`
  (async, R-32), non-streaming, with `output_config.format` built from the caller's versioned Pydantic model by the
  public `anthropic.transform_schema` (decision 1 (b) of `[DOC r24]`, owner, 2026-11-07, correcting
  `with_raw_response.parse`, which anthropic 2.3.0's GA resource lacks, `[DOC r23]`; no private SDK module); an exact
  `model` id (K-56); explicit `max_tokens` (16,000 for both call types during evaluation; thinking counts, K-48, K-49),
  `output_config.effort` and `thinking` (`adaptive`; Sonnet's `between_tools` only for the S-04 arm);
  `service_tier: "standard_only"`; `inference_geo: "global"` as `create`'s typed parameter (decision 3 (b) of
  `[DOC r25]`, owner, 2026-11-07, correcting `extra_body`, chosen while the call was `parse`; the wire unchanged);
  each image a base64 JPEG block after
  its text label with `transformations: {"oversized_image": "error"}`, the instruction after the images; never
  `temperature`, `top_p`, `top_k`, a prefill, `tools`, `tool_choice`, `cache_control`, `fallbacks` or `speed`.
- Reading (R-24; K-58): the HTTP status and `error.type` first, then the envelope (`stop_reason`, `stop_details`, usage,
  the returned model) before the schema; the output validated against the model in our own code (pydantic) only on
  `end_turn` (decision 1 (b)); `max_tokens` → truncated (K-53, K-175);
  `refusal` → refused with its category; a schema failure → schema_invalid; no text or blank text, a thinking-only
  response included → empty (K-40, K-54, K-174).
- Outcomes (§4.6, §4.12; K-66, MF-20): one pure classifier maps the status, `error.type`, `error.details.error_code`,
  message prefixes, `retry-after`, the network exception chain and the envelope to an attempt outcome and a §4.12
  provider or output code, tested on recorded synthetic JSON; retries and deadlines follow D-34 as the owner decides it
  (MF-21, K-164, K-165, NC-09, K-182); a cancelled attempt is logged and its cancellation re-raised, never retried.
- Logging (S-38; K-166): one line per attempt from logger `libtool.provider`, its data in named fields: attempt, model
  requested and returned, outcome, code, HTTP status, error type and code, stop reason and refusal category,
  `request-id`, `anthropic-workspace-id`, service tier, inference geo, the four usage counts, cost, duration and
  `retry-after`; headers only as a mapping through `redact_fields`, an error body that is JSON parsed through `redact`,
  any body that is not the API's own error shape, JSON or not, logged by its status and kind (`not_api`) only, never
  its content (decision 4 (b) of `[DOC r25]`, owner, 2026-11-07; I-50's concern), the loaded key passed as a known
  secret; never image bytes, prompt or output text.
- Environment (Q3, owner, 2026-11-07): every name starting `ANTHROPIC_`, in any case, is refused at load in the
  environment and backend/.env (CONFIG_INVALID), as S-07 refused `ANTHROPIC_API_KEY`: `ANTHROPIC_LOG` bypasses S-38's
  handler, and a name the SDK adds later is covered too; the client's OpenTelemetry option is passed with traces and
  propagation off.
- Cost (§4.11): micro-dollars from the four usage fields (thinking billed as output) × a dated price table in
  settings.toml with its source page and date, re-read on Anthropic's pricing page whenever the table changes and
  before every measure step (A.3); a model without a price is refused, never costed at zero.
- Settings (R-23, R-11; MF-28; C2 of `[S-05 FINDINGS]`): a required `[provider]` table, every value validated at load;
  the key and a proxy URL (it may hold credentials) only from the environment or backend/.env; the key required only by
  the provider client's factory (`require_provider_key`), so the tests, the image check and the app's other paths run
  without it (Q8 of `[DOC r6]`; Q5, owner, 2026-11-07).
- Pins (Q3 and Q4 of `[DOC r7]`, owner, 2026-10-29; C3 of `[S-05 FINDINGS]`): S-10 installs and pins `anthropic` (2.x)
  and `httpx2` only, each the latest release at least 7 days old at install time, `exclude-newer` moved to that cutoff,
  re-read on PyPI at install with dates and licences; transitive packages come with the lock. Tests use httpx2's
  `MockTransport` (§4.14), no test dependency; I-42 closes in round 1 with §4.14's note corrected (respx needs the
  `httpx` package and `httpx2.alias_httpx()` for the whole process).
- Tests (R-10, R-19, R-24; MF-53, K-190, NC-36): synthetic keys built at runtime, synthetic images and texts, no
  cassette, no recorded real response; integration tests inject the mock transport through the adapter's factory and
  import no SDK; no provider call outside the live check.
- Live check (R-28, R-19): one minimal call per model (claude-sonnet-5-5, claude-opus-5-5) with a synthetic image
  through the adapter, the key loaded by the app from backend/.env, which the owner fills and Claude Code never reads,
  prints or logs (R-11), run only after the owner's Console check on §3.4's terms (round 5), with an oversized
  synthetic image on Sonnet that must come back PROVIDER_IMAGE_REJECTED, never downscaled (Q6, owner, 2026-11-07).
- D-34 (Q2, owner, 2026-11-07): the classifier and policy table of `[DOC r20]`; attempt timeout 450 s† (wall clock,
  also httpx2's read wait), connect 10 s†, backoff 2–4 s, `retry-after` honoured up to 20 s; call deadline 2 × 450 + 20
  = 920 s and job deadline 950 s derived in code, never set; S-04's smoke logs each attempt's duration and output
  tokens, from which its report proposes the new attempt timeout (§4.6).
- Network (Q4, owner, 2026-11-07): the proxy (`PROVIDER_PROXY_URL`) and a CA file (`PROVIDER_CA_FILE`) only from
  settings, nothing discovered from the environment or the OS, through the adapter's own httpx2 transport with
  `trust_env` and redirects off (a 3xx or a body that is not the API's → unreachable), in place of §4.5's
  `DefaultAsyncHttpxClient(proxy=...)`, which adds the environment's and the OS's proxies; TLS trusts the OS store
  unless a CA file is set; the base URL in settings.toml, `PROVIDER_BASE_URL` overriding it: https only for the host
  api.anthropic.com and http only on 127.0.0.1 for §4.14's fake provider, anything else (look-alike hosts, a userinfo
  part, other ports or schemes) refused at startup, with tests (decision 2 (a), owner, 2026-11-07; round 2).
- Rounds (R-12; Q1, owner, 2026-11-07; revised sizes, decision 1 (a), owner, 2026-11-07): 1, 975 lines counted and
  accepted: pins, settings, prices (AC-1, AC-2, AC-6); 2 ≈ 1,100: types, the request contract, the classifier (AC-3's
  unit part, AC-4) and decision 2's base-URL host rule; 3 ≈ 1,200: the policy (D-34 accepted), the client, the adapter
  and its log line (AC-3's wire part, AC-5, AC-8, AC-9); 4 ≈ 800: the fault scenarios (AC-7) and I-52 (AC-12, decision 3
  (a), owner, 2026-11-07), with decisions 3 (b) and 4 (b) of `[DOC r25]`; 5 ≈ 550: the live check (AC-10), current truth, In review, with
  decision 3 (a) of `[DOC r26]` (older HISTORY files frozen); AC-11 each round; a Draft PR after
  round 1; CI green each round; each round's count reported at its end, never a stop.
Open for proposal (Q1 to Q6 are decided above, the round-1 kickoff, owner, 2026-11-07):
- Modules (R-31): provider/{types, contract, classify, policy, pricing, client, adapter}.py, client.py the one SDK
  importer, the envelope read from the raw JSON body before the schema check (built: `read_envelope`, round 2);
  scripts/live_check.py.
Out of scope (home): prompts, schemas, validators, flags, RESULT_ALL_NULL and OUTPUT_SUSPECT (S-11; K-54, K-174,
  K-175); the attempt-log table, stored error bodies, budget, JOB_COST_CEILING and usage (S-22; K-163, K-184, MF-26,
  PM-14); jobs, cancel states and the JOB_ codes (S-21; K-182); the health view, provider check and key-expiry countdown
  (S-18, S-29; K-170, K-232, MF-27); Arabic copy and stage names (S-27, S-28; K-141, K-176, NC-30, H2); upload, auth and
  save codes (S-19, S-20, S-23; K-13, K-67, K-109, K-142); log files and paths in log lines (S-18; I-50); the S-11 smoke
  with real prompts (§4.14); the processing-location wording (OD-15; I-09).
Acceptance criteria:
- AC-1 [static] (round 1) `anthropic` and `httpx2` pinned exactly by the 7-day rule, re-read on PyPI at install
  (version, upload time, licence, Python support); `uv lock --check`; the installed SDK's source read and recorded with
  file and line: what `ANTHROPIC_LOG` does, its loggers and what they log, the key header, every environment name read.
- AC-2 [unit] (round 1) the committed `[provider]` table loads; each missing or invalid value, a refused environment
  name (Q3) and a provider process without the key (Q5) → CONFIG_INVALID naming the setting, never the value.
- AC-3 [unit] (round 2) the request field by field as Decided, for each call shape (one image, two images, Sonnet's
  `between_tools`), each banned field absent; [integration, stub] (round 3) the JSON body and headers that the mock
  transport receives match it, with `anthropic-version` and no header from the environment.
- AC-4 [unit] (round 2) the classifier on recorded synthetic JSON: each row of the D-34 table, including end_turn,
  max_tokens, a refusal with its category, a thinking block before the text, a thinking-only response, a schema
  failure, an empty text, an unknown stop reason, each status and `error.type`, the spend-limit and credit-balance
  messages, `enforced_spend_limit_reached`, a 500 `timeout_error`, an image 400 and each network failure kind.
- AC-5 [unit] (round 3) the retry and deadline tables: at most two attempts; the second only for D-34's classes;
  `retry-after` honoured or not by its value; the jitter in range (seeded); the remaining-deadline rule; the derived
  deadlines; nothing retried after a cancel.
- AC-6 [unit] (round 1) cost per model from the four usage fields in micro-dollars, the `us` multiplier, an unknown
  model refused, the table's date and source present.
- AC-7 [integration, stub] (round 4) each §4.14 fault scenario that reaches the adapter, on the mock transport: 429 with
  `retry-after` then success; the spend-cap 429; 402; the spend-limit and credit-balance 400s; 529 then success; 500
  twice; 504; connect timeout; read timeout past the deadline; DNS, TLS and proxy failures; max_tokens; a refusal;
  schema-invalid, empty and thinking-only output; 401 expired key; 404 model; an image 400; a hung call cancelled: each
  gives its outcome, code and attempt count, and exactly that many requests reach the transport.
- AC-8 [integration, stub] (round 3) one redacted line per attempt with the Decided fields; at `[logging] level` DEBUG
  every line (the SDK's and httpx2's included) holds no synthetic key, no base64 run and no synthetic text value, and
  keeps the request id.
- AC-9 [unit] (round 3) the import scans: one module imports `anthropic`, and no code reaches a private (`_`-prefixed)
  SDK module (decision 1 (b) of `[DOC r24]`); each scan fails on what is seeded.
- AC-10 [integration, live] (round 5) the live check: each model ok with a valid parsed output, request id and
  workspace id returned, cache tokens 0, service tier and inference geo returned, cost computed (Q6: the oversized
  image); the output holds no key; the total cost reported.
- AC-11 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines (R-31); pytest with
  `-X warn_default_encoding` green; `uv lock --check`; `git status --short` only Touches; the R-12 count; doc lint
  PASS; [manual] the owner reports both CI jobs green.
- AC-12 [unit] (round 4; I-52, decision 3 (a), owner, 2026-11-07) CLAUDE_V3_HISTORY_2026Q4.md starts per HISTORY's own
  rule, CLAUDE_V3_HISTORY.md's last entry pointing to it and nothing in the old file rewritten; the doc lint reads both
  files for items 1, 2, 4, 5 and 6 (an ID defined in either counts; each file only grows from its base), with tests
  that fail first on the round-3 lint.
Evidence to show: the AC commands with output; the pins re-read; the SDK's source facts; a synthetic line per outcome;
  the live check's lines and total cost; the R-12 count per round.
Rollback: revert the PR (code, tests, settings.toml's `[provider]` table, pyproject.toml and uv.lock, docs); no data,
  schema or CI change; the untracked backend/.env stays the owner's.
Stop conditions: the installed SDK lacks `messages.with_raw_response.create` with its `inference_geo` parameter, the
  public `transform_schema`, `max_retries` or `http_client`, each checked in the combination the code uses (the lesson
  of `[DOC r24]`; `extra_body` unused since decision 3 (b) of `[DOC r25]`), or the request needs a field §4.5 bans; the work needs a dependency beyond the two pins and their
  transitive packages, a CI workflow change, a V2 import or real data (R-10, R-25, R-26); the SDK's import or use needs
  a warning filter or an implicit encoding under pytest's `filterwarnings = ["error"]` (R-27); a provider call outside
  the live check, or the live check before the owner's Console check (R-19); the key would have to be read, printed or
  logged by Claude Code (R-11); a live request rejected for a §4.5 field (reported; no workaround); an existing test
  needs a change beyond the settings helper's new `[provider]` table and Q5's key rule; observability/ needs a change
  beyond a bug fix with its failing test first
  (R-28). R-12 and the doc sizes are never stop conditions.
Touches (expected): round 1: backend/pyproject.toml, uv.lock, settings.toml, .env.example, libtool/settings.py,
  libtool/provider/ (new: __init__, pricing), tests/unit/test_settings.py (the helper's `[provider]` table),
  test_provider_{settings, pricing}.py (new); CLAUDE_V3 §4.5 and §4.6 (Q2, Q4), §4.14 (I-42), §4.15; round 2:
  provider/{types, contract, classify}.py, tests/unit/test_provider_{contract, classify}.py, and for decision 2
  libtool/settings.py, settings.toml (a comment) and tests/unit/test_provider_settings.py; round 3: provider/{policy,
  client, adapter}.py, tests/unit/test_provider_{policy, imports}.py and tests/integration/ (new: the fake on httpx2's
  MockTransport, the wire and log tests; not tests/fakes/), libtool/settings.py (`refused_names`), and for decision 1
  (b) of `[DOC r24]` provider/contract.py and tests/unit/test_provider_contract.py; round 4: tests/integration/ (the fault scenarios; fake_api.py's shared call), libtool/provider/adapter.py (the clock
  for the deadline scenario; decision 4 (b) of `[DOC r25]`), for decision 3 (b) of `[DOC r25]` provider/contract.py
  and tests/unit/test_provider_contract.py, and for I-52 tools/check_docs.py, backend/tests/unit/test_check_docs_history.py
  (new, beside test_check_docs.py, R-31), CLAUDE_V3_HISTORY_2026Q4.md (new), CLAUDE_V3_HISTORY.md's last entry (`[I-52 CLOSED]`),
  CLAUDE.md §0 and §5 (the HISTORY files named) and the CLAUDE_V3 header; round 5: backend/scripts/ (new: live_check), pyproject.toml (mypy files), CLAUDE.md §7, and tests/unit/test_live_check.py
  (new: the offline parts), classify.py's note and tests/unit/test_provider_classify.py (the API's image message), for
  decision 3 (a) of `[DOC r26]` tools/check_docs.py, test_check_docs_history.py and CLAUDE.md §5 item 6, and for
  decision 2 (a) of `[DOC r26]` CLAUDE_V3 §0, with I-39 and the S-04 outline (the credit's expiry); each round: the CLAUDE.md
  header, CLAUDE_V3.md (STATUS; current truth §4.2, §4.3, §4.5, §4.6, §4.11, §4.12, §4.14, §4.15; D-34's row),
  HISTORY. Must not touch: the §4.2 V2 runtime files, venv/, eval/, data/, backend/.env, .github/,
  .claude/settings.json, libtool/{images, records, auth, domain, extraction}/.
STATUS · written 2026-11-07 on v3-step-10-provider-adapter · In review (rounds 1–5, Draft PR #27)
Merged: PR #27 · d5f94ad · 2026-11-07
Result: every call to Claude goes through one adapter (public SDK names only) that sends the §4.5 request, classifies
  each attempt under D-34 within fixed deadlines, and costs and logs it without secrets; proved live on both models
Evidence: - [static] AC-1 (r1): the 7-day pins, `uv lock --check`, the SDK's source (`[DOC r21]`) · [unit] AC-2 61, AC-6 23
  (r1); AC-3 30, AC-4 77 (r2–r5); AC-5 14, AC-9 4 (r3); AC-12 13, each new test failing first on the lint before it (r4,
  r5) · [integration, stub] AC-3's wire part, AC-8 (r3); AC-7 26 (r4) · [integration, live] AC-10 (r5, `[DOC r26]`): both
  models ok, the oversized card PROVIDER_IMAGE_REJECTED in one attempt, 2,820 micro-USD, no key · [static] AC-11 each
  round: ruff, format, mypy, lint PASS; [manual] CI green r1–r4 (owner) · pytest 825 passed · R-12 975, 1,249, 1,433, 999, 455
Not verified: CI on round 5 (the owner reports it); the lint on a git base that already holds a continuation file
Deviations from spec: r1: the settings tests apart, the helper's `[provider]` table, the stop condition reworded; r2: the host rule;
  r3: tests/integration/'s fake, `refused_names`, decision 1 (b) of `[DOC r24]`; r4: the lint tests apart, the adapter's clock, item 7; r5: test_live_check.py
Scope proof: `git diff --name-only origin/v3` → the Touches and the four docs; untouched: the V2 runtime, venv/, eval/,
  data/, .github/, backend/.env and libtool/{images, records, auth, domain, extraction}/
Current-truth updates: §0, §4.2, §4.3, §4.5, §4.6, §4.10, §4.11, §4.12, §4.14, §4.15; D-32, D-34, I-39     Rules/decisions: D-34 Accepted     Follow-ups: closed I-42, I-52 · opened I-51
Later evidence (r22, 2026-11-07): CI green on backend-linux and backend-windows for round 1's commit on the Draft PR
  (owner, 2026-11-07)
Later evidence (r23, 2026-11-07): CI green on backend-linux and backend-windows for round 2's commit on the Draft PR
  (owner, 2026-11-07)
Later evidence (r25, 2026-11-07): CI green on backend-linux and backend-windows for round 3's commit on the Draft PR
  (owner, 2026-11-07)
Later evidence (r26, 2026-11-07): CI green on backend-linux and backend-windows for round 4's commit on Draft PR #27
  (owner, 2026-11-07)
Later evidence (r27, 2026-11-13): CI green on backend-linux and backend-windows for round 5's commit on PR #27
  (owner, 2026-11-07)

## [I-04 CLOSED] 2026-11-13 — Field contract v1: every item answered from the owner's Midad cataloguing experience

Row at closing:
| I-04 | question | H | Field contract v1; it stays @v0 until every item is answered. Answered (owner, 2026-10-29; §2): names exactly as printed, space for space; `language` is needed and binary, with its three-step rule and the `language_conflict` flag; the title page is the required primary source and the cover optional. Open, each for the S-06 visit (the owner's question sheet holds them): the title rule (S-06 visit; wait for the Midad form screenshot); academic ranks and degree suffixes (S-06 visit); several supervisors (S-06 visit); Arabic or English college and department names on English theses (S-06 visit); required fields (S-06 visit); maximum abstract pages, bilingual order (V2's upload screen took exactly one abstract page and required it) and the student-ID line in the abstract header (S-06 visit) | owner, from the S-06 visit | S-11, S-13 |

Answer (owner, 2026-11-07; source: the owner's own Midad cataloguing experience as a former trainee at the library, in
place of the S-06 visit): every open item is answered, the title rule, academic ranks and degree suffixes, several
supervisors, the language of college and department on English theses, the required fields, the maximum abstract pages,
the bilingual order and the student-ID line; the answers are recorded in `[DOC r27]` and §2 is field-contract@v1. The
owner also added two fields, `keywords` and `classification` (a requirement only, I-53). The questions the answers
raised are owner questions of `[DOC r27]`, not I-04 items.

## [DOC r27] 2026-11-13 — S-11 spec round: kickoff (S-10 Done and archived; compaction; the key rotated); field-contract@v1; the S-11 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-11-extraction-service at d5f94ad, equal to `origin/v3` and
  to its origin branch, clean, docs at r26. `git fetch`: S-10's PR #27 is merged into `v3` as a merge commit (d5f94ad,
  2026-11-07 14:58 +0300, "Merge pull request #27 from MB-1424/v3-step-10-provider-adapter"; parents f93d075, the
  previous `v3` tip, and 2ab45c6, round 5's commit); no step is In progress or In review on another branch.
- State changes: S-10 In review → Done (Merged: PR #27 · d5f94ad · 2026-11-07); S-11 Proposed → Planned (this spec
  round; the §9 spec replaces its §6 outline); header Now S-11 (Planned), Next S-04; I-04 closed (`[I-04 CLOSED]`);
  I-53 added; field-contract@v0 → @v1 (§2).
- S-10's STATUS before the move: the Merged line filled, and "Later evidence (r27, 2026-11-13): CI green on
  backend-linux and backend-windows for round 5's commit on PR #27 (owner, 2026-11-07)" appended (A.2), as the prompt
  gives it.
- Archival (item 9): `[S-10 RECORD]` (201 lines, 20,997 bytes, SHA-256
  c45ddc741aceaa1998ce56a465f26697646167006790c8ead074ae57f687e687) moved verbatim; it equals §9 lines 1064–1262 at
  d5f94ad but for the two kickoff edits above. The record goes to this file: CLAUDE_V3_HISTORY.md is frozen since S-10's
  merge (decision 3 (a) of `[DOC r26]`).
- Compaction (item 12): after item 9, CLAUDE_V3.md held 128,432 bytes, over the 125 KB budget, and CLAUDE.md 20,313
  bytes, over its 20,000-byte limit. Moved verbatim, largest first, blocks that no unfinished step relies on (a one-line
  pointer left at each; the CLAUDE_V3.md blocks byte-equal between the fences below):
  - CLAUDE_V3 §4.2's file list of S-07 to S-10 (lines 261–279 at d5f94ad; 19 lines, 2,024 bytes, SHA-256
    edead833d8e7524da8257488a5ac06a6cfd89af16009a07f7ad68773a5c0d5db): the files are in the repo and in each step's
    record.
  - CLAUDE_V3 §5's watch table "What these lock in" (lines 795–807; 13 lines, 1,478 bytes, SHA-256
    70ea8b03aa8e748dd3c8c668024a0f1a7e8680a76e1b10d55e3c1a26232b61b8): each decision's record keeps its consequences.
  - CLAUDE_V3 §4.4's S-09 rounds 3 to 5 text, the decode timeout and the crop internals (lines 331–342; 12 lines, 1,367
    bytes, SHA-256 eb01bf14d1e4c71e98b3d4206951aa9987c125853ab27e8e94fddd78e8e5c6bf): D-33's row keeps the rule.
  - CLAUDE.md §7's two Mac-only commands, the eval-photo check (S-09) and the live check (S-10) (lines 115–118; 4
    lines, 385 bytes, SHA-256 96bbe8b5bbf5006e46bc5ccf740c4f847c59660a236d3a500e30d82a28c54ce8), into CLAUDE_V3 §4.2
    after the backend setup moved there at r18; §7's pointer for that setup now names all three, one line.
  - Sizes at the kickoff's end: CLAUDE_V3.md 149,269 → 124,346 bytes (1,316 → 1,080 lines; 123,324 kept from d5f94ad);
    CLAUDE.md 20,313 → 19,982 bytes (124 → 120 lines; 19,708 kept).
  - The three CLAUDE_V3.md blocks, in the order above, each byte-equal between its fences:
```
Built in S-07: in `backend/`, pyproject.toml, uv.lock, uv-bootstrap.txt, .env.example, settings.toml,
libtool/settings.py, tests/{conftest.py, unit/}; gitignored `.venv/` (Python 3.14.10, no pip) and `.tools/` (uv).
Built in S-08: libtool/{records, auth, domain, extraction}/ and evals/, V2's pure core ported with its tests
(`[S-05 FINDINGS]` part B), in tests/unit/test_{duplicates, export_csv, abstract_metric, passwords, language,
validators}.py. Built in S-09 round 1: libtool/images/{errors, sniff, decode}.py and settings.toml's `[images]` table,
with tests/unit/test_image_{sniff, decode}.py; round 2: libtool/images/{sizing, normalize}.py and the eval-photo check
evals/image_check.py, with tests/unit/test_image_{sizing, normalize}.py; round 3: libtool/images/crop.py, the timeout
in normalize.py and evals/contact_sheet.py, with tests/unit/test_image_{crop, timeout}.py (round 5: the crop's
synthetic scenes in tests/unit/crop_scenes.py); the check writes only the
gitignored eval/local/. Built in S-38 round 1: libtool/observability/{__init__, redact}.py and settings.toml's
`[logging]` table, with tests/unit/test_redact.py; round 2: libtool/observability/logs.py, with
tests/unit/test_{logs, logging_calls}.py. Built in S-10 round 1: libtool/provider/{__init__, pricing}.py and
settings.toml's `[provider]` table (with `[provider.prices]`), with tests/unit/test_provider_{settings, pricing}.py;
round 2: libtool/provider/{types, contract, classify}.py, with tests/unit/test_provider_{contract, classify}.py;
round 3: libtool/provider/{policy, client, adapter}.py, with tests/unit/test_provider_{policy, imports}.py and the
first integration tests, tests/integration/{fake_api, test_provider_adapter}.py; round 4: the fault scenarios,
tests/integration/test_provider_faults.py, and HISTORY's second file, CLAUDE_V3_HISTORY_2026Q4.md, which the doc lint reads
with the first (tests/unit/test_check_docs_history.py); round 5: the live check, scripts/{__init__, live_check}.py, with
tests/unit/test_live_check.py.
```
```
What these lock in (watch the signal; details in each HISTORY record):

| Decision | Locks in | Watch |
|---|---|---|
| D-30 one provider | no in-plan fallback for an accuracy gap or an outage; data processed outside Saudi Arabia; the dev budget is the owner's plan credit (I-39, I-40) | S-04, S-37 and S-15 results; outage length; the university's review |
| D-31 Sonnet and Opus | weights are pinned per id, the serving around them can change; a retirement comes with at least 60 days' notice | Anthropic's deprecations page and release notes; canary; correction rates |
| D-09, D-19 SQLite, additive migrations | one writer at a time; local disk only; V2 columns stay until S-35 (R-29) | deployment choice; migration count |
| D-18 one process | a restart interrupts every running job; one instance per DATA_DIR | interrupted jobs in the attempt log |
| D-21 originals deleted | a later image-size change cannot reach existing items without new photos | S-16 sweeps |
| D-13 per-page calls | cost and latency grow with the number of pages; no cross-page context | per-page outcomes |
| D-05 privacy | covers development; a university deployment makes the university the sender of personal data abroad | S-06 approval answer |
| R-13 human gate | throughput is bounded by review and proofreading time, not model speed | timing telemetry in the pilot |
| D-25 15-item dev set | decisions within noise; gap between eval photos and staff photos | repeat spread; holdout vs dev |
```
```
  Built in S-09 round 3, step 1's timeout, and rounds 4 and 5, step 4's crop per side at verified page edges
  (`[DOC r15]`, `[DOC r16]`): `normalize_image_async` runs the work in a worker thread under `decode_timeout_s` (20 s†)
  and ends with IMAGE_DECODE_TIMEOUT and one log record (the thread runs on); `decide_crop` (libtool/images/crop.py,
  Pillow only) scans each side in from the border for unbroken straight edges over `min_edge_length` (0.5†) starting
  in the photo's outer quarter, measures the band just inside and just outside each (median grey and colour, texture)
  and cuts at the first with the page's own surface inside (plain; on paper, at most `paper_tolerance` (45†) darker
  than the photo's middle third, which `min_paper_light` (120†) tells from a cover's board) and, outside, a surface
  darker by `min_light_step` (15†) or more coloured by `min_colour_step` (8†), widened by `margin` (3%† of the photo's
  width or height); it stops at a line with the same surface on both sides, texture beyond it over
  `max_outside_texture` (0.45†) or a page-like surface beyond; any other side keeps the photo's border with its reason;
  with no side cut the photo stays whole; the result holds each side's outcome and measures. On the 48 eval photos: 43
  cut on 76 sides, 5 whole (`[DOC r16]`; round 4: 27 cut on 30 sides, 21 whole).
```
- Key rotation (owner, 2026-11-08): the dev-workspace key was accidentally exposed in a chat; the owner disabled and
  then deleted it in the Console (its cost showed $0.00), created a new key in workspace library-tool-dev, stored it in
  the password manager and replaced PROVIDER_API_KEY in backend/.env, all by the owner's own hand. The old key's expiry was 2027-01-19
  (`[S-03 RECORD]`, `[DOC r26]`); the new key's expiry is unrecorded until the owner reads it in the Console before the
  next paid call (§3.4; I-39). Claude Code never read, opened or printed backend/.env (R-11). The binding docs state no
  key date: I-39 now records the rotation; §4.10's `PROVIDER_KEY_EXPIRES` takes the new date when S-18 or S-29 builds
  the countdown.
- The field contract (owner, 2026-11-07), in substance; the source of every item: the owner's own Midad cataloguing
  experience (former trainee at the library), 2026-11-07, which replaces "S-06 visit" for these items:
  - Midad templates: the cataloguer first picks an Arabic or an English template; every field of the English template
    is filled in English and every field of the Arabic template in Arabic. `language` (binary, unchanged) exists to pick
    the template.
  - Title: the main title and subtitle together in Midad's one title field; the separator between them exactly as
    printed on the title page (no normalisation); the parallel title in the other language is never entered (English
    theses alike).
  - Author and supervisors: every academic title or rank removed (أ.د.، د.، الأستاذ الدكتور، سعادة، الطالب, and English
    equivalents); otherwise exactly as printed, space for space, in printed name order.
  - Supervisors: several supervisors (main and co-supervisor) each go in their own Midad field, so `supervisor` becomes
    a list of names (at least one); the change is named in the schema, validators, record, export, eval references and
    UI outlines (§2's `supervisors`).
  - College and department: in the template's language, as printed (an English thesis: English as printed).
  - Required in Midad: title, author, supervisor (at least one), year, college, department, abstract. The abstract is
    required only when the thesis has an abstract page; with no abstract page it is saved empty (Midad accepts it).
    Planning note for S-28: the reviewer confirms "no abstract" explicitly rather than saving empty silently.
  - Abstract: only the abstract in the template's language is entered (an Arabic thesis: the Arabic abstract only; an
    English thesis: the English one); at most two pages; the field holds the abstract text only, without the student's
    name, student ID, title, the heading ("المستخلص" / "Abstract") or the keywords line.
  - New field `keywords`: printed on the abstract page; Midad has its own keywords field; entered in one field exactly
    as printed, with the printed separators; template language only, like the abstract; required only when printed;
    extracted from the abstract-page images into its own field.
  - New field `classification`: Midad has a classification field that must be filled; recorded as a requirement only.
    Its production is deferred and not designed now: no derivation rule, no algorithm, no prompt (the owner described
    part of the Arabic staff rule and asked that it not be used or recorded as a rule). I-53: next action, a meeting with
    the library to learn the scheme for Arabic and English records; the owner said English records use "MARC 21", which
    is a record format, so the scheme itself (likely Dewey or LC) must be confirmed. S-11 does not extract it.
  - Applied: §1.1; §1.5 (classification moved from "Never" to the deferred list; K-09's home); §2 (version, templates,
    every row, the general rules, inputs and save rules); §3.1, §3.2 (edit_burden@v1 over the eight fields, defined over
    V2's seven before any run computed it), §3.3; §4.4 (calls, schemas, prompts, validators, flags: other_language
    replaces abstract_script_mismatch, whose never-hide rule for bilingual pages, `[DOC r4]`, gave way to the owner's
    template-language rule); §4.8; §4.9; §4.13; the outlines of S-04, S-12, S-13, S-23, S-27, S-28, S-29 and S-37;
    I-05, I-10, I-18, I-25, I-35, I-46; §8; A.3. field-contract@v1 holds from this revision; no run or reference exists
    yet, so a later version before S-12 needs no re-scoring.
- S-06 (owner, 2026-11-07): the cataloguing questions are answered; the network test, IT approval, capture timing and
  the library PCs stay open for S-24 (the owner is in another city; a colleague at the library may run the network test
  remotely). Owner context: university IT does not currently work with Claude or AI; V3 is a complete prototype shown
  to the library first, and IT is approached only after the library approves (possibly a local AI or an AI IT already
  runs). S-06 stays Planned with that note in its spec; I-24 records the context. The planning chat's proposal of
  2026-11-11 (the library PCs' Windows version) is raised as Q13, not applied.
- Eval photos (a read-only survey of all 48 photos by a subagent, converted copies in the session's scratchpad and
  deleted; counts and item numbers only, R-10): 9 master's theses, 3 PhD theses (04, 09, 10), 3 books (13, 14, 15);
  inner.jpg is the title page on all 15 (as `[DOC r11]` found), cover.jpg a thesis's bound board or a book's cover;
  printed keywords on 4 items (01, 02, 09, 10; 6 photos); more than one supervisor on 2 (06, 09: two each); an abstract
  longer than two photographed pages in one language on none (05 and 12 end on their second page; an English abstract,
  not photographed, shows through on 02, 03 and 04); abstracts in both languages on 4 (01, 06, 08, 09); a subtitle on 8
  (01, 02, 03, 04, 07, 10, 14, 15; 13 borderline): after a colon on 07, in parentheses on 02, 03 and 15, in quotation
  marks on 10, after a line break alone on 01, 04 and 14; a parallel title on 2 (03, 04); college and department in
  both languages on no title page (07's cover only; its title page has neither); a header block with an ID-like number
  on the abstract pages of 5 items (01, 02, 03, 04, 10); a rank before every thesis supervisor; a degree suffix after
  05's author; position lines under names on 01, 03, 04, 10, 13 and 15; stamps on 01, 02 and 10 and handwriting on 02,
  04 and 10. The references (types and counts only): every thesis supervisor reference keeps its rank and is one text
  (06 holds both names in it); `year` is a number on 05, 11 and 12, the items that print a month, and null on 07, whose
  title page prints one; keywords inside the abstract references of 01, 02, 09 and 10.
- What it means for ds@v2 (I-05): the four bilingual references already hold each thesis's template language (Arabic
  on 01 and 09, English on 06 and 08), so the abstract field's references stand once cut to the text, while per-page
  scores need new references for the other four pages; every page splits into header, text and keywords; 2 supervisor
  references become two-name lists and all 12 lose their ranks; 05's author loses its suffix; 8 titles get their
  subtitle and separator as parts; keywords references on 4 items; 07's year and the month question (Q6); restoring
  item10's abstractEN.jpg now serves per-page scores only.
- External facts verified (pages read 2026-11-13): https://platform.claude.com/docs/en/build-with-claude/structured-outputs
  (supported: array `minItems` only 0 or 1, `enum` of strings, `required` and `additionalProperties: false`; not
  supported: numeric and string-length constraints, other array constraints; "Enum value casing": "Compare enum values
  case-insensitively"; required properties keep the schema's order; per request at most 16 union-typed and 24 optional
  parameters, else "Schema is too complex for compilation"; the SDK's `transform_schema` moves unsupported constraints
  into descriptions); https://www.loc.gov/marc/bibliographic/bd082.html ("082 - Dewey Decimal Classification Number",
  MARC 21 Format for Bibliographic Data) and https://www.loc.gov/marc/bibliographic/bd050.html ("050 - Library of
  Congress Call Number"); https://docs.python.org/3.14/using/windows.html ("Python 3.14 supports Windows 10 and newer",
  PEP 11). Unverified: which scheme the library uses (I-53); Midad's title field being one line (Q3).
- The S-11 spec (§9), drafted from the §6 outline, the prompt's points, §2 at @v1, §4.4, §4.5, §4.6, §4.12 and §0's
  spec-round rules, with the ledger rows homed to S-11, §4.4 or §2 (a grep of both HISTORY files for "S-11", "4.4",
  "§2" and "I-04", and the S-11 parts named in `[S-09 RECORD]` and `[DOC r20]`), each cited: under Decided K-33, K-36,
  K-37, K-38, K-39, K-40, K-41, K-42, K-43, K-45, K-52, K-53, K-54, K-55, K-56, K-59, K-60, K-64, K-65, K-70, K-158,
  K-162, K-169, K-174, K-182, MF-05, MF-10, MF-23, NC-02, NC-07, NC-23 and NC-32; with AC-6 K-83's extraction part;
  under Out of scope with their homes K-09, K-13, K-32, K-34, K-49, K-50, K-51, K-66, K-72, K-73, K-121 to K-127, K-133,
  K-143, K-157, K-163, K-175's truncation, K-183, MF-06, MF-24, MF-26, MF-33, NC-11, NC-12, PM-14, H2 and L4; the §2
  rows K-02, K-20 to K-30, OD-01 to OD-06, OD-33, OD-34 and M3 through field-contract@v1; A59 unapplied (`[DOC r4]`).
  The R-12 estimates are calibrated on S-09's and S-10's actual counts (1.1 to 1.9 times their estimates).
- Owner questions raised in the report, not applied (the round-1 kickoff records the answers in the S-11 spec):
  - Q1 Rounds: (a) three, about 1,300, 1,100 and 450 lines with the docs (recommended); (b) four, round 1 split; (c)
    two, rounds 2 and 3 together.
  - Q2 The title's separator: (a) a `title_separator` key beside D-14's three parts (recommended); (b) the separator
    kept as the first characters of `title_subtitle`; (c) one title string plus `title_parallel`, D-14 superseded.
  - Q3 A printed line break in the title field: (a) one space (recommended); (b) kept; (c) another rule.
  - Q4 I-51: (a) the enum kept and compared case-insensitively (recommended); (b) a plain string; (c) two booleans.
  - Q5 The abstract page's `header`: (a) kept (recommended); (b) dropped.
  - Q6 A year printed with a month: (a) the year alone, as printed (recommended); (b) the whole date line.
  - Q7 A required field a book does not print: (a) saved empty only after the reviewer's explicit "not printed"
    (recommended); (b) required for theses only, with an item type; (c) only title and author block a save.
  - Q8 A language choice to save: (a) required (recommended); (b) not required.
  - Q9 Classification now: (a) no field until the scheme is known (recommended); (b) an empty manual field now.
  - Q10 Classification required before the scheme is known: (a) no (recommended); (b) yes.
  - Q11 The live smoke's pages: (a) item04, values only in the gitignored eval/local/ (recommended); (b) synthetic
    English pages.
  - Q12 Six readings to confirm: keywords without their label; names without position lines; a degree suffix is a
    title; stamps, seals, handwriting and labels are never values; the key `supervisors`; `header` and `keywords`
    length-only in the redaction.
  - Q13 The S-06 checklist gains the library PCs' Windows version: (a) yes (recommended); (b) no.
  - Q14 D-26's order against the owner's context (IT after the library's approval): (a) decided at the S-24 spec round
    (recommended); (b) D-26 amended now; (c) D-26 kept.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-04, S-12, S-13, S-23, S-27, S-28, S-29 and S-37 outlines;
  the S-11 outline, replaced by the §9 spec; S-06's spec (its status note); §6's preamble (I-04 answered).
- IDs changed: CLAUDE.md header, §7. CLAUDE_V3: header; §1.1; §1.5; §2; §3.1; §3.2; §3.3; §4.2 (the pointer and the
  moved commands); §4.4; §4.8; §4.9; §4.13; §5 (the pointer); §6 preamble, rows S-10 and S-11; §6 outlines S-04, S-11
  (removed), S-12, S-13, S-23, S-27, S-28, S-29, S-37; §7 owner queue, I-04 (closed), I-05, I-10, I-18, I-24, I-25,
  I-35, I-39, I-46, I-51, I-53 (added); §8; §9 S-06 (status), S-10 (archived), S-11 (spec added); A.3. This file:
  `[S-10 RECORD]`, `[I-04 CLOSED]` and this entry.
- Checked and left unchanged: CLAUDE.md's rules (none lists or counts the fields; R-17 and R-18 already cover code that
  flags and composes); CLAUDE_V3 §0, §1.2 to §1.4, §3.4 to §3.6 (generic per field; A.3 takes the keywords' pooling),
  §4.1, §4.3, §4.5 to §4.7, §4.10 (no key date), §4.11, §4.12, §4.14 to §4.16; D-13 (calls per page stand); D-14 (its
  three parts stand; Q2 may change it); D-26 and D-30 (Q14; I-24); the S-14, S-15, S-20 and S-22 outlines (they name
  no field; S-20's 0–2 abstract pages stand); I-09, I-11, I-14.
- Dismissed:
  - dismissed: an I-row for the title page and the abstract header printing a name or subtitle differently (04, 10 and
    others) — §2 names the title page as the source and the abstract calls extract no metadata.
  - dismissed: reordering §2's Source column — as in `[DOC r8]`, the inputs paragraph carries the order.
- Documentation domains: platform.claude.com, www.loc.gov, docs.python.org
- Size at the end: CLAUDE_V3.md 152,990 bytes and 1,319 lines, 107,914 kept from d5f94ad: over the 135 KB limit and
  the 125 KB budget through this round's own text (the S-11 spec, 16,007 bytes, and the field contract), which item 12
  allows inside the step (the lint warns); CLAUDE.md 19,982 bytes and 120 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 573 lines.

## [I-51 CLOSED] 2026-11-13 — page_status kept as an enum and compared case-insensitively

Row at closing:
| I-51 | risk | M | Structured outputs do not guarantee the capitalization of `enum` values (Anthropic's structured-outputs page, "Invalid outputs", read 2026-11-06), and AbstractPageV1's `page_status` is an enum (§4.4): a value that differs only in case could fail the schema or slip past a check | the S-11 spec proposes keeping the enum and comparing it case-insensitively in our own validation, as the page itself advises (read 2026-11-13); the owner decides (`[DOC r27]`); built in S-11 round 1 | — |
Answer (owner, 2026-11-13; Q4 (a) of `[DOC r28]`): the enum stays in AbstractPageV1's schema, which still steers the
model, and our own validation compares it case-insensitively, as Anthropic's structured-outputs page advises ("Compare
enum values case-insensitively", read 2026-11-13). Built in S-11 round 1: libtool/extraction/schemas.py case-folds the
value before the enum check, so "Transcribed", "NO_TEXT" and "Partly_Illegible" are accepted and "complete", "no text",
an empty string or a number refused (tests/unit/test_extraction_schemas.py).

## [DOC r28] 2026-11-13 — S-11 build, round 1 of 3: owner answers Q1–Q14; settings, schemas, validators, flags, compositions

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-11-extraction-service at 82baaf1 (the spec round's commit,
  pushed), equal to its origin branch, clean, docs at r27 (byte-equal to the r27 state the spec session wrote: the
  commit's numstat and the S-11 spec block compared); `git fetch`: `origin/v3` still d5f94ad, so no merged step to
  record and nothing to archive. S-11 Planned → In progress (definition of ready, A.1: S-09 and S-10 Done; I-04 closed;
  Q1–Q14 answered; every AC tagged; rollback and stop conditions filled in; the ledger rows cited). No new step begins,
  so item 12 only reports sizes: CLAUDE_V3.md 152,990 bytes at r27, over the 135 KB limit inside the step (it warns);
  CLAUDE.md 19,982 bytes.
- Owner answers to Q1–Q14 of `[DOC r27]` (owner, 2026-11-13), in substance, each cited "of `[DOC r28]`":
  - Q1 (a): three build rounds as planned.
  - Q2 (a): a `title_separator` key beside D-14's three parts; D-14 stands.
  - Q3 (from the owner's Midad experience): wherever the title page breaks the title onto a new line with nothing
    printed between the parts (a subtitle on its own line, or a long title wrapped over several lines), Midad's one title
    field gets one space; a printed separator is still kept exactly as printed.
  - Q4 (a): keep the `page_status` enum and compare case-insensitively; I-51 closes when built (closed in this round).
  - Q5 (a): keep the abstract page's `header` field.
  - Q6 (from the owner's Midad experience): the year field holds the year numbers only, in both calendars when both are
    printed, with their calendar markers as printed (for example «1445هـ / 2024م»); a printed month or day is dropped.
  - Q7 (a): a required field that the item does not print (a book's supervisors, college, department) is saved empty
    only after the reviewer's explicit "not printed", like "no abstract"; no item type now.
  - Q8 (a): a language (template) choice is required to save.
  - Q9 (a) and Q10 (a): no classification field or CSV column now, and it is not required until the scheme is known
    (I-53).
  - Q11 (a): the round-3 live smoke runs on item04 on both models; values only in the gitignored eval/local/, never
    printed.
  - Q12: all six readings confirmed as stated: keywords without their label; names without position lines; degree
    suffixes such as "MSc" removed as titles; stamps, seals, handwriting and library labels never values; the key named
    `supervisors`; `header` and `keywords` added to S-38's length-only redaction, with tests (round 2).
  - Q13 (a): "which Windows version the library PCs run" added to the S-06 checklist (item 7).
  - Q14 (a): D-26's order against the owner's IT context is decided at the S-24 spec round (I-24 holds the context).
  - Item 07's null `year` in ds@v1, whose title page prints one: a new reference defect, recorded under I-05.
- Report format (owner, standing, 2026-11-13): the round's commit is given as ONE code block, its title on the first
  line, a blank line, then the bullets and the Co-Authored-By line, ready to paste whole, never the title outside the
  block; PR text only in a round that opens or updates a PR. Written into CLAUDE.md §6.
- Q6's mechanism (R-18; raised in the round-1 report for confirmation): dropping a month or day is a deterministic
  filter, so the model returns the date as printed (`date_printed`, in `year`'s place in MetadataV1) and code keeps its
  4-digit years, each with the calendar marker printed right after it, in printed order, joined with " / " as in the
  owner's example (year.py); what is printed between two years ("-", «الموافق») is not kept.
- Applied (CLAUDE.md §5 item 7, nothing here is Done): §2 (the title row: Q2, Q3; the year row: Q6; the last column of
  the language and classification rows: Q8, Q9, Q10; the general rules: Q12; the save rules: Q7, Q8); §4.4 (the
  metadata schema's date: Q6; `page_status`: Q4; `header`: Q5; the title and year compositions; the year flags); §4.8
  and §4.9 (no classification field or column: Q9); the S-23 and S-28 outlines (Q7, Q8, Q9); §7 owner queue, I-05 (Q6;
  item 07), I-10 (Q9), I-24 (Q14), I-53 (Q9, Q10); S-06 checklist item 7 (Q13); the S-11 spec (header, Goal, Settings,
  Schemas, Prompts, Validators and flags, Compositions, Logging, Live smoke, Rounds, Open for proposal, AC-1, AC-2,
  AC-4, Touches).
- Built in round 1 (S-11 STATUS "round 1 of 3, In progress"):
  - Tests first: with the helper's `[extraction]` table and the adapted and new test files in place, the old code
    failed 109 settings tests ("extraction: Extra inputs are not permitted"; the required table "DID NOT RAISE") and 5
    files at collection (`Settings` has no `extraction`; no `PAGE_KEYS` in validators; no schemas, flags or compose
    module).
  - libtool/extraction/settings.py (new): `ComponentSettings` (model, effort and thinking as the contract's types,
    `max_tokens` 1–21,333, between_tools only as the contract allows), `FlagSettings` (an abstract page's length, the
    repetition rule, the two calendars' year ranges, in order and apart) and `ExtractionSettings` (the share above 0.5,
    at most 1); libtool/settings.py (396 lines) holds it and checks each call's model against `[provider.prices]`;
    settings.toml's `[extraction]`: both calls Sonnet at effort medium, adaptive thinking, 16,000 tokens (†), the share
    0.70, the flags' starting values (†).
  - libtool/extraction/schemas.py (new): MetadataV1 (9 keys, 6 union-typed) and AbstractPageV1 (4 keys, 3
    union-typed), every property required, no extra keys, short descriptions asking for no reasoning; `page_status`
    case-folded before the enum check.
  - libtool/extraction/validators.py: S-08's `validate_metadata` adapted (the lists, `date_printed`, the verbatim
    separator, no language) and `validate_page` new; V2's `_clean_text` byte-equal.
  - libtool/extraction/language.py: the share a required keyword (no module constant left: one source, R-23);
    `deciding_script` public; `has_foreign_letters` (Arabic, Latin and transliteration letters are not foreign).
  - libtool/extraction/year.py (new): `printed_years`, `compose_year`. libtool/extraction/flags.py (new): `FlagName`,
    `Flag`, `metadata_flags`, `page_flags`, `is_suspect`, the word lists and matching on a normalized copy only.
    libtool/extraction/compose.py (new): `compose_title`, `choose_form`, `compose_metadata` (language_conflict and
    other_language included), `compose_abstract`.
  - Tests: test_extraction_settings.py 18, test_extraction_schemas.py 18, test_extraction_flags.py 56,
    test_extraction_compose.py 35 (new); test_validators.py 40 (V2's 13 items adapted again to the draft keys, S-08's
    3: two adapted, the language one moved to test_extraction_compose.py; the rest new); test_language.py 26 (V2's 15
    and S-08's 11, their bodies unchanged, the share from settings through `partial`); test_settings.py's helper.
  - Build finding: `\u` escapes written through the editing tool arrived as literal characters; the ones ruff's
    confusables rule flags (U+06BE, the en dash, curly quotes), the regex's Arabic letters and the punctuation set are
    now escapes in the files, so pyproject's `allowed-confusables` stays as the owner set it.
  - Results: ruff "All checks passed!"; format "77 files already formatted"; mypy "Success: no issues found in 77
    source files"; pytest 976 passed (825 at S-10's end); `uv lock --check` resolved 32 packages, no change; doc lint
    PASS.
  - R-12 (reported, never a stop): code 702, tests 708, docs 281: round 1 in full 1,691 lines,
    counted alike (no V2 port at a quarter, no verbatim move), against the plan's about 1,300.
- Current-truth updates (item 10): §4.2, §4.3, §4.4, §4.14.
- IDs changed: CLAUDE.md header, §6. CLAUDE_V3: header; §2; §4.2; §4.3; §4.4; §4.8; §4.9; §4.14; §6 row S-11; §6
  outlines S-23, S-28; §7 owner queue, I-05, I-10, I-24, I-51 (closed), I-53; §9 S-06 (item 7), S-11 (corrected;
  STATUS). This file: `[I-51 CLOSED]` and this entry. State changes: S-11 Planned → In progress (CLAUDE_V3 §6 and the
  header); I-51 open → closed.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 158,475 bytes and 1,359 lines, over the 135 KB limit inside the step (it warns);
  CLAUDE.md 20,191 bytes and 120 lines, over its 20,000-byte limit inside the step through §6's new rule (it warns;
  the next kickoff resolves it); this file 673 lines.

## [DOC r29] 2026-11-13 — S-11 build, round 2 of 3: owner decisions 1–2; the prompts v0, the service, the redaction

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-11-extraction-service at 935a05c (round 1's commit, pushed),
  equal to its origin branch and to Draft PR #28's head (`git ls-remote`: refs/pull/28/head), clean, docs at r28;
  `git fetch`: `origin/v3` still d5f94ad, so no merged step to record and nothing to archive; S-11 stays In progress.
  No new step begins, so item 12 only reports sizes: CLAUDE_V3.md 158,475 bytes and CLAUDE.md 20,191 at r28, both over
  their limits inside the step (they warn).
- Later evidence for round 1: CI green on backend-linux and backend-windows for round 1's commit on Draft PR #28
  (owner, 2026-11-13), appended to the STATUS.
- Owner decisions on the round-1 report (owner, 2026-11-13), in substance, each cited "of `[DOC r29]`":
  - Decision 1 (a): the year join is always " / ", whatever is printed between the two years, as built in round 1
    («الموافق» and "-" are not kept); Q6's mechanism (the model returns `date_printed`, code keeps the years) is
    confirmed. §2's year row and the spec's Compositions cite it.
  - Decision 2 (a): round 1's 1,691 counted lines accepted; rounds 2 and 3 as planned.
- Built in round 2 (S-11 STATUS "round 2 of 3, In progress"):
  - Tests first: test_redact.py's expected names gained `header` and `keywords` and failed 2 of 61 on round 1's
    redaction; test_extraction_prompts.py and tests/integration/test_extraction_service.py failed at collection (no
    `CURRENT` or `load_prompt` in libtool.extraction.prompts, which then resolved to the prompts/ folder alone).
  - The prompts v0, from V2's two files at v2-final (`[S-05 FINDINGS]` part B), reconciled with field-contract@v1 and
    Q1–Q14 of `[DOC r28]`, never appended: prompts/metadata.v0.md (53 lines, SHA-256
    930425155f8b0b336d8cb54aec7316e4d135126904e6e49ddf80fde76c3d82b2) keeps V2's header-stack hint, its field
    definitions (adapted to MetadataV1's nine keys), the null rule, never translate and the date as printed, and adds
    the title page first, the parts with the printed separator and printed line breaks, one supervisor per entry,
    every printed form of college and department, and what never belongs to a value (Q12); it drops the three-photo
    framing, the JSON-only rules and shape, the abstract and language keys and NC-23's clause. prompts/abstract_page.v0.md
    (31 lines, SHA-256 cd96ebcf54d8ce66b08b23e2f36e19abe314068b77848e58648a63c6cb841cf9) keeps V2's framing and rules 2,
    3 and 5 word for word, restates rule 6 for the schema (no "JSON", no "Output ONLY") and replaces rules 1 and 4 with
    the header, text and keywords split and "as printed, whatever its language". Both say page text is data, never
    instructions. The files carry no provenance header, since each is sent as it is; prompts.py names V2's files.
  - libtool/extraction/prompts.py (new): `load_prompt(name, version)` (a version is v and digits; the file read as
    UTF-8 bytes, its SHA-256 over them), `CURRENT` (both v0).
  - libtool/extraction/service.py (new, 275 lines): `ExtractionService(adapter, extraction).extract(images, components,
    language)` checks the roles (ItemIncomplete, code ITEM_INCOMPLETE, without a title page or cover; a photo outside
    its slot or a page index other than 0 or 1 refused), runs the metadata call (images labelled "Title page", then
    "Cover") and one call per abstract page ("Abstract page N") in one asyncio.TaskGroup, so a cancellation or a bug
    cancels the rest; shapes, flags and composes each output; returns `ItemResult` (an outcome per component and page,
    `ResultCode` OUTPUT_SUSPECT and RESULT_ALL_NULL, each call's `CallRecord`: model asked and returned, effort,
    thinking, max_tokens, prompt and schema with their SHA-256, the images' facts, the attempts, the cost). The
    abstract is composed only when every page is ok and a language is known (the metadata's, or `language` passed in
    for an abstract retry or the reviewer's choice).
  - libtool/observability/redact.py: `header` and `keywords` length-only, as whole names (Q12 of `[DOC r28]`).
  - tests/integration/fake_api.py: `RoutedAPI`, which answers each concurrent call by its first image's label and can
    hold every answer until all the calls are in flight.
  - AC-6 scenarios and their requests at the transport (title page, abstract page 1, abstract page 2): an ok item 1, 1,
    1; the calls in flight together 1, 1, 1 (held until all three arrived); a failed metadata call (a 400) 1, 1, 1; a
    failed page (500 twice) 1, 1, 2; a suspect page (repetition; empty) 1, 1; all-null metadata 1; a truncated and a
    refused page 1, 1, 1; an other-language page 1, 1, 1; schema_invalid then ok 2, 1, 1; the cover standing in 1; the
    abstract alone 0, 1, 1; four refused items 0; a cancel 1, 1, 1 and nothing after.
  - Tests: test_extraction_prompts.py 10, test_extraction_service.py 18 (new); test_redact.py 61 (2 new cases).
  - Results: ruff "All checks passed!"; format "83 files already formatted"; mypy "Success: no issues found in 81
    source files"; pytest 1,006 passed (976 at round 1); `uv lock --check` resolved 32 packages, no change; doc lint
    PASS.
  - R-12 (reported, never a stop): code 321, prompts 84, tests 541, docs 139: round 2 in full 1,085 lines,
    counted alike (no V2 port at a quarter, no verbatim move), against the plan's about 1,100.
- Round 3 prepared, not run (its smoke is a paid call, R-19): before it the owner (1) makes §3.4's Console check: the
  plan credit left and workspace library-tool-dev's spend-limit headroom each at least twice the smoke's expected cost,
  the smoke ending before the credit expires on 2026-12-06 (UTC), and the key's expiry more than 14 days away; (2)
  reads the new key's expiry in the Console and reports the date alone (I-39 records it; it is still unrecorded); (3)
  keeps PROVIDER_API_KEY in backend/.env, which Claude Code never reads (R-11), with no ANTHROPIC_ name in the shell
  that runs the smoke; (4) approves sending item04's inner.jpg (the title page), cover.jpg and abstract1.jpg (page 0)
  to Anthropic (D-05). The smoke then runs, per model (claude-sonnet-5-5, claude-opus-5-5), one metadata call and one
  abstract call through the service at effort low, adaptive thinking and 16,000 tokens: 4 calls, at most 8 attempts.
  Expected about $0.22 (per call about 11,000 input and 1,500 output tokens for the metadata, 5,700 and 2,500 for the
  page; Opus at twice Sonnet's prices; token use unverified), at most about $1.06 if every call ran to its cap and
  about $2.12 with every allowed second attempt (settings' price table, verified 2026-11-07). It prints, per call, the
  outcome and code, attempts, request and workspace ids by prefix and length, returned model, tier, geo, the four usage
  counts, cost and duration, and per component its outcome, flag names and each value's length only, then the totals
  and a key search of all it printed and logged; it writes the whole result, values included, only to the gitignored
  eval/local/smoke/ for the owner (R-10). Round 3 also adds the command to CLAUDE.md §7 and sets S-11 In review.
- Corrected in place (CLAUDE.md §5 item 7, not Done): the S-11 spec's Compositions (decision 1 (a)) and Open for
  proposal (round 3's module); §2's year row (decision 1 (a)); the STATUS.
- Current-truth updates (item 10): §4.2, §4.3, §4.4, §4.11, §4.12, §4.14.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §2 (the year row); §4.2; §4.3; §4.4; §4.11; §4.12; §4.14; §9 S-11
  (corrected; STATUS). This file: this entry. State changes: none (S-11 stays In progress).
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 160,167 bytes and 1,374 lines, over the 135 KB limit inside the step (it warns);
  CLAUDE.md 20,191 bytes and 120 lines, over its 20,000-byte limit inside the step (it warns); this file 751 lines.

## [DOC r30] 2026-11-13 — S-11 build, round 3 of 3: owner decisions 1–3, the Console check; two fixes; the live smoke; In review

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-11-extraction-service at 34328a2 (round 2's commit, pushed),
  equal to its origin branch and to Draft PR #28's head (`git ls-remote`: refs/pull/28/head), clean but for the
  gitignored backend/.env; docs at r29; `git fetch`: `origin/v3` still d5f94ad, so no merged step to record and nothing
  to archive; S-11 stays In progress until this round's end. No new step begins, so item 12 only reports sizes:
  CLAUDE_V3.md 160,167 bytes and CLAUDE.md 20,191 at r29, both over their limits inside the step (they warn).
- Read for this round, as the prompt asked: CLAUDE.md, CLAUDE_V3.md to its END line and this file in full;
  CLAUDE_V3_HISTORY.md (4,716 lines, frozen) in full by a read-only subagent, which quoted every passage on this
  round's topics (the S-11 smoke, live calls, D-05, `[S-03 RECORD]`, the ledger rows the spec cites, two-language
  abstract pages, the language rule); none conflicts with this round.
- Later evidence for round 2 (owner, 2026-11-13): CI green on backend-linux and backend-windows for round 2's commit
  34328a2 on Draft PR #28, whose body the owner updated; appended to the STATUS.
- Owner decisions on the round-2 report (owner, 2026-11-13), in substance, each cited "of `[DOC r30]`":
  - Decision 1: an abstract page whose text holds both the Arabic and the English abstract cannot be split by page, so
    code flags it (a new flag, `two_languages_on_page`, by script counts, R-18) and the reviewer removes the other
    language's part; the abstract prompt stays as written; with tests written first. The eval photos put each language
    on its own page, so the case is rare.
  - Decision 2: round 2's flag 2 accepted: a `language` passed in is the fallback when the metadata call is ok but
    yields no language, so a reviewer's template choice is never dropped; with a test written first.
  - Decision 3 (D-05): sending item04's inner.jpg (the title page), cover.jpg and abstract1.jpg to Anthropic for the
    smoke is approved.
- The §3.4 Console check (owner, 2026-11-13): $100.00 of promotional credit left, applying to the API, expiring
  2026-12-06 (UTC); the spend headroom above twice the smoke's expected cost; the new key in backend/.env. The new key's
  expiry was not read: the owner chose to run the smoke without it, since an expired or invalid key ends PROVIDER_AUTH at
  no cost. I-39 keeps the date open until S-04's Console check.
- Built in round 3 (S-11 STATUS In review):
  - Tests first: the new and changed tests failed 29 on round 2's code: the two fallback cases (the metadata's null
    language replaced the one passed in, so no abstract was composed), eight on the missing `TWO_LANGUAGES_ON_PAGE`, the
    compose case (a page of 80% Latin and 20% Arabic letters left out as other_language on an Arabic template) and 18
    settings tests (the helper table's new key: "Extra inputs are not permitted"); all pass after the change.
  - Decision 1: language.py `minority_share` (the smaller of the Arabic and Latin letter counts over both, by V2's
    counting); flags.py `TWO_LANGUAGES_ON_PAGE` and `holds_two_languages` on the page's text, never suspect, since the
    reviewer must see the text; compose.py enters such a page whatever the template, never leaving it out as
    other_language; `[extraction.flags] two_languages_min_share` 0.10† (above 0 and at most 0.5, R-23). The smaller
    script's share is 0.2% at most on ds@v1's 15 abstract references (computed read-only, shares only, R-10), so the
    flag fires on none of them.
  - Decision 2: service.py keeps the `language` passed in unless the metadata derives one; a test pins that a derived
    language still wins.
  - The smoke: backend/scripts/smoke.py, run by hand: the settings load the key from backend/.env (never read by
    Claude Code, R-11); S-09's pipeline normalizes the three photos; one ExtractionService per model at effort low,
    adaptive thinking and max_tokens 16,000, a model's two calls concurrent, the models one after the other. It prints
    per call the outcome and code, attempts, HTTP status, duration, request and workspace ids by prefix and length, the
    returned model, usage, tier, geo and cost, and per component its outcome, code, flag names and value lengths, then
    the totals; the values go only into a new file in the gitignored eval/local/smoke/ (opened with "x", never
    overwritten, §3.5); the printed lines, the log and the file's text are searched for the key and any `sk-` key before
    anything is printed or written. tests/unit/test_smoke.py, 13 tests: the plan, each planned request through the
    contract, no value printed while the file holds every value, each AC-8 expectation (a cache count, a missing count,
    the tier, a failed call, a missing id, another model, no usage, a missing component), the path and the key search.
  - The run (AC-8, [integration, live]; once, 2026-11-13 20:36 UTC, on the owner's Mac; this shell held no `ANTHROPIC_`
    and no `PROVIDER_` name; the three photos, HEIF at 4536 × 8064, cut at top and bottom and sent at 1568 × 2374 (4,760
    visual tokens), 1486 × 2464 (4,752) and 1652 × 2257 (4,779)):

    | Model | Call | Outcome, code | Attempts | HTTP | Input, output tokens | Cache creation, read | Tier, geo | Cost µUSD | ms |
    |---|---|---|---|---|---|---|---|---|---|
    | claude-sonnet-5-5 | metadata | ok, — | 1 | 200 | 12,287, 231 | 0, 0 | standard, global | 26,884 | 6,338 |
    | claude-sonnet-5-5 | abstract page 0 | ok, — | 1 | 200 | 6,226, 1,237 | 0, 0 | standard, global | 24,822 | 9,287 |
    | claude-opus-5-5 | metadata | ok, — | 1 | 200 | 12,287, 266 | 0, 0 | standard, global | 54,468 | 4,828 |
    | claude-opus-5-5 | abstract page 0 | ok, — | 1 | 200 | 6,226, 1,235 | 0, 0 | standard, global | 49,604 | 10,005 |

    Every call returned a request id (`req_`, 28 characters), a workspace id (`wrkspc_`, 31 characters) and the model
    asked. Components on both models: metadata ok with no code and no flag, the language arabic at step 1; abstract ok,
    page 0 ok with no flag, keywords null (none printed), the composed abstract equal to the page's text. Lengths
    (Sonnet, Opus): title 70, 90; author 34, 34; supervisors one name, 24, 24; year 14, 14; college 29, 33; department
    25, 29; header 402, 400; text 1,383, 1,383. By equality only (R-10): the models agree on the author, supervisors,
    the printed date, the parallel title and the abstract's text, and differ on the main title, the subtitle, the
    college and department forms and the header. Total 155,778 micro-USD ($0.155778) against the plan's about $0.22,
    each cost matching the price table (Sonnet's metadata call: 12,287 × $2 + 231 × $10 per million); output tokens
    231 and 266 per metadata call and about 1,236 per page, against the estimate's 1,500 and 2,500. "no-key check: pass
    (22 printed lines, 8 log lines and the result file searched)"; "AC-8 expectations: all held"; exit code 0; run
    once, no rerun. The values are in the gitignored eval/local/smoke/smoke-20261113T203617Z.json, for the owner to
    compare with the photos.
  - Results on the final code: ruff "All checks passed!"; format "85 files already formatted"; mypy "Success: no issues
    found in 83 source files"; pytest 1,034 passed (1,006 at round 2); `uv lock --check` resolved 32 packages, no
    change; doc lint PASS.
  - R-12 (reported, never a stop): code 328 (the decisions 49, the smoke 279), tests 245 (69, 176), docs 194: round 3
    in full 767 lines, counted alike (no V2 port at a quarter, no verbatim move), against the plan's about 450 and
    over R-12's about 600, through the two decisions and a larger smoke; S-11 in all 1,691, 1,085 and 767.
- Corrected in place (CLAUDE.md §5 item 7, not Done): the S-11 spec's Validators and flags and Result (decisions 1
  and 2), Live smoke (the Console check, the key's expiry unread, decision 3) and Touches (round 3: the decisions'
  files; pyproject.toml not needed); the STATUS, now In review with every AC's evidence across the three rounds; the
  S-28 outline (decision 1).
- Current-truth updates (item 10): §4.2, §4.3, §4.4, §4.5, §4.11, §4.14; I-39 and the owner queue; CLAUDE.md §7.
- IDs changed: CLAUDE.md header, §7. CLAUDE_V3: header; §4.2; §4.3; §4.4; §4.5; §4.11; §4.14; §6 row S-11 and the
  S-28 outline; §7 owner queue, I-39; §9 S-11 (corrected; STATUS). This file: this entry. State changes: S-11 In
  progress → In review (CLAUDE_V3 §6 and the header); D-05 stays Accepted (decision 3 is within it).
- Checked and left unchanged: §2 (decision 1 changes how a page enters the composition, not what an approved
  `abstract` holds, so field-contract@v1 stands); the prompts (decision 1); §4.12 (no new code); CLAUDE.md's rules.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 163,698 bytes and 1,403 lines, over the 135 KB limit inside the step (it warns);
  CLAUDE.md 20,395 bytes and 122 lines, over its 20,000-byte limit inside the step (it warns; S-04's kickoff
  resolves both, CLAUDE.md §5 item 12); this file 844 lines.

## [DOC r31] 2026-11-14 — S-11 build, round 4 of 4 (before the merge): owner decisions 1–3; the smoke reviewed; the tashkeel rule

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-11-extraction-service at 7f84a0d (round 3's commit, pushed),
  equal to its origin branch and to Draft PR #28's head (`git ls-remote`: refs/pull/28/head), clean but for the
  gitignored backend/.env; docs at r30, as this session wrote them (7f84a0d's numstat and the docs' sizes equal round
  3's); `git fetch`: `origin/v3` still d5f94ad, PR #28 unmerged, so no merged step to record and nothing to archive.
  S-11 In review → In progress for round 4 (header and §6), as S-09's rounds 4 and 5 went (`[DOC r15]`, `[DOC r16]`).
  No new step begins, so item 12 only reports sizes: CLAUDE_V3.md 163,698 bytes and CLAUDE.md 20,395 at r30, both over
  their limits inside the step (they warn).
- Read for this round: CLAUDE.md and CLAUDE_V3.md at r30 (this session read r29 in full, to the END line, and wrote
  r30, committed unchanged as 7f84a0d; §2, §3, §4.4, the S-04, S-12 and S-14 outlines, §7 and the S-11 spec re-read for
  this round); this file's `[DOC r30]`; CLAUDE_V3_HISTORY.md unchanged since d5f94ad (frozen; read in full in round 3).
- Later evidence for round 3 (owner, 2026-11-14): CI green on backend-linux and backend-windows for round 3's commit
  7f84a0d on Draft PR #28; appended to the STATUS.
- Owner decisions on the round-3 report (owner, 2026-11-14), in substance, each cited "of `[DOC r31]`":
  - Decision 1 (a): round 2's 1,085 and round 3's 767 counted lines accepted.
  - Decision 2 (a): I-54 (keywords on a two-language page) recorded for S-14 (§7).
  - Decision 3 (a): the 0.10† share kept, and a flagged page entered whatever the template.
- The owner's review of the smoke (owner, 2026-11-14, comparing eval/local/smoke/'s values with item04's photos; values
  not recorded, R-10): both models were right on every field and on the abstract text; the only difference was that
  Opus copied the title's, college's and department's Arabic diacritics (tashkeel) as printed and Sonnet left them out
  of the metadata while keeping them in the abstract. From the owner's Midad experience, catalogued fields do not carry
  tashkeel; item04 is the only eval item whose metadata prints any.
- The tashkeel rule (owner, 2026-11-14), in three parts, cited "the tashkeel rule (a), (b) or (c) of `[DOC r31]`":
  - (a) Catalogued metadata fields (title and its parts, author, supervisors, college, department, year) have Arabic
    diacritics (tashkeel) removed by code, a deterministic composition step (R-18) like the title's line-break rule, so a
    model that copies the print faithfully and one that omits tashkeel give the same value. The model is not asked to
    do it; the prompts stay unchanged; the raw `parts` keep the model's output as returned.
  - (b) The abstract text and the keywords are never changed for tashkeel: whether the model returns them with or
    without tashkeel, both are acceptable as printed (keywords are single words where tashkeel can matter).
  - (c) Tashkeel is never an accuracy criterion: every scorer and comparison (S-04, S-12, S-14, S-15, the abstract
    metric) ignores Arabic diacritics on both sides; accuracy is measured on letters, words and spaces only. Recorded
    in §2's general rules and §3.2.
- The code-point set (proposed in this round's report and built for (a); the same for (c)): fathatan, dammatan,
  kasratan, fatha, damma, kasra, shadda and sukun (U+064B–U+0652) and the superscript alef (U+0670), a vowel sign of
  category Mn despite its Unicode name, which unvocalized print never shows. Left out: maddah above and hamza above and
  below (U+0653–U+0655), which decomposed text uses for the hamza forms of alef, waw and yeh, and the wavy hamza below
  (U+065F): hamza forms; the vowel signs of other orthographies (U+0656–U+065E: Kashmiri, Pashto and others, absent
  from Arabic print); tatweel (U+0640); every letter; the Quranic annotation signs (U+0610–U+061A, U+06D6–U+06ED), which
  a title quoting a verse in Uthmani script could carry (left as printed until such a case appears).
- S-08's abstract metric and (c): backend/evals/abstract_metric.py (V2's, ported unchanged) scores on V2's Layer 1, NFD
  with every combining mark dropped, so each harakah and the superscript alef are already ignored, alef-seated hamza
  and madda fold to a bare alef and the hamza of waw and yeh stays; it keeps shadda on purpose (line 114's `_SHADDA`
  test, defended in its docstring and comments), and two of its ported V2 tests pin that
  (test_layer1_strips_harakat_but_keeps_shadda, test_layer3_does_not_strip_article_or_shadda). The code change is one
  line, but its docstring, comments and two ported tests change with it, so it is not the one-line change this round
  allows: left to the S-12 outline, with a pointer in S-04's (whichever step scores first makes it). §3.2's L1 now drops
  shadda too (it said "except shadda"), reconciled, not appended (K-39); no number exists yet, so the metric versions
  stay @v1. The duplicates normalizer (S-08, records/duplicates.py) already strips U+064B–U+065F, U+0670 and tatweel.
- Built in round 4 (S-11 STATUS In review):
  - Tests first: on round 3's code tests/unit/test_extraction_tashkeel.py failed at collection (no module
    libtool.extraction.tashkeel), and 8 tests failed: the 7 cases of test_extraction_compose.py's table (title,
    subtitle, author, supervisors, date, college and department, each printed with tashkeel, composed unlike the same
    part without it) and test_extraction_service.py's parts test (the composed title kept the part's fatha); the
    abstract and keywords test passed before and after, pinning (b). All pass after the change.
  - libtool/extraction/tashkeel.py (new, 24 lines): `TASHKEEL` and `strip_tashkeel` (str.translate over those code
    points alone). compose.py: `compose_metadata` composes title, author, supervisors, year, college and department
    from copies of the parts without tashkeel, each trimmed again (a part of tashkeel alone becoming null), the
    separator verbatim, and the year from the date without it, so a mark printed on the Hijri marker cannot cut it
    short; the parts, the language, the flags, the abstract and the keywords keep the model's text.
  - Tests: test_extraction_tashkeel.py 17 (the set by name and category; each mark removed wherever it sits; the hamza
    forms precomposed and decomposed, other orthographies' vowel signs, letters, tatweel, digits, the Hijri marker and
    Latin text kept); test_extraction_compose.py 8 (the table, and the abstract and keywords keeping theirs);
    test_extraction_service.py 1 (the parts keep the model's output; the record field has none).
  - Results: ruff "All checks passed!"; format "87 files already formatted"; mypy "Success: no issues found in 85
    source files"; pytest 1,060 passed (1,034 at round 3); `uv lock --check` resolved 32 packages, no change; doc lint
    PASS. No provider call: the smoke is not re-run (owner).
  - R-12 (reported, never a stop): code 52 (tashkeel.py 24, compose.py 28), tests 103, docs 182: round 4 in full
    337 lines, counted alike (no V2 port at a quarter, no verbatim move), against the plan's about 250; S-11 in all
    1,691, 1,085, 767 and 337.
- Corrected in place (CLAUDE.md §5 item 7, not Done): the S-11 spec's Compositions (the tashkeel rule), Rounds (a
  fourth), Touches (round 4) and R-12 (round 4's estimate); the STATUS, In review with round 4's evidence; the S-04,
  S-12 and S-14 outlines.
- Current-truth updates (item 10): §2 (the general rules), §3.2 (L1 and the tashkeel rule (c)), §4.2, §4.3, §4.4,
  §4.14; §7 I-54.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §2; §3.2; §4.2; §4.3; §4.4; §4.14; §6 outlines S-04, S-12 and
  S-14; §7 I-54 (added); §9 S-11 (corrected; STATUS). This file: this entry. State changes: S-11 In review → In
  progress → In review (round 4; header Now S-11 (In review)); I-54 opened.
- Checked and left unchanged: field-contract@v1's version (no run or reference exists yet, as for Q2–Q12 of
  `[DOC r28]` and decision 1 (a) of `[DOC r29]`); §2's rows (the general rules carry the exception, as for the title's
  line breaks); the prompts (the tashkeel rule (a)); CLAUDE.md's rules, R-17 included (§2's compositions are what is
  extracted, as Q3 and Q6 already read; the round's report raises its wording); §3.6's correction telemetry (outside
  (c)'s list); scripts/smoke.py (it prints the composed fields' lengths).
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 168,084 bytes and 1,441 lines, over the 135 KB limit inside the step (it warns);
  CLAUDE.md 20,395 bytes and 122 lines, over its 20,000-byte limit inside the step (it warns; S-04's kickoff
  resolves both, CLAUDE.md §5 item 12); this file 932 lines.

## [S-11 RECORD] 2026-11-14 — archived verbatim from CLAUDE_V3 §9 at the S-04 spec kickoff (r32)

### S-11 — Extraction service: schemas, draft prompts, validators, title composition, live smoke
Type: build · Phase: P1 · Branch: v3-step-11-extraction-service · Depends on: S-09, S-10, I-04 · Decision output: none
(Q1–Q14 of `[DOC r27]`, answered by the owner on 2026-11-13 and cited "of `[DOC r28]`")

Goal: the extraction service turns one item's role-tagged images (S-09) into a typed result per field-contract@v1,
through the S-10 adapter alone: the title composed from its parts, author, supervisors, year, college and department in
the template's language, the derived language, and the abstract and keywords from the template-language pages, with
mechanical flags and an outcome per component and per page; proved on the fake API and by a live smoke on both models;
built in three rounds on this branch (Q1 (a) of `[DOC r28]`).
Why now:
- Observed: S-04, S-12, S-14 and every extraction call this service (R-22); S-04's evaluation must run before the plan
  credit expires on 2026-12-06 UTC (I-39); the adapter is built and proved live (`[S-10 RECORD]`, `[DOC r26]`); every
  I-04 item is answered, so prompts follow field-contract@v1 (MF-05; `[DOC r27]`).
- Observed (V2, the ledger): label words in names (K-52); a looping or cut abstract (K-53, K-175); empty or all-null
  metadata (K-54, K-174); one failed call failing the whole item (K-162, VC-06, NC-32); prompt-only language steering
  without effect (K-41); an appended rule contradicting an older one (K-39); an over-constrained abstract clause that
  emptied abstracts (K-40, NC-23).
- Observed (the eval photos, `[DOC r27]`): a rank before every thesis supervisor; two supervisors on 06 and 09; 7 of the
  8 subtitles on their own line; an abstract header with an ID-like number on 5 items; stamps or handwriting on 3 title
  pages; college and department in both languages only on 07's cover, whose title page has neither.
- Observed (the structured-outputs page, read 2026-11-13): enum casing is not guaranteed, and the page advises comparing
  enum values case-insensitively (I-51); array `minItems` takes only 0 or 1; required properties keep the schema's
  order; at most 16 union-typed and 24 optional parameters per request.
- Plausible (unverified): the two models split title parts and pick name forms differently (measured from S-04 on).
Decided (binding for this step: field-contract@v1, §4.4, D-13, D-14, D-32, D-34, R-17, R-18, R-22, R-24 and the rules
cited):
- Module (§4.3; R-24, R-25, R-31): `backend/libtool/extraction/` holds the schemas, prompts, validators, flags,
  compositions and the service; it knows no HTTP or database, imports no `anthropic` (test_provider_imports.py's scan)
  and reaches Claude only through `Adapter.call` with S-10's `CallRequest` and `ImagePart`; the eval imports the same
  service (R-22); every module ≤ 400 lines.
- Inputs (§2; K-33, K-169, NC-07): images by role, never by position: a title page, or a cover standing in for it
  (otherwise ITEM_INCOMPLETE), the cover, and 0–2 abstract pages with their indexes, each S-09's normalized JPEG.
- Calls (D-13, §4.4; K-45, K-182): one metadata call (the title page, then the cover, each after a text label naming
  its role, the instruction last) and one call per abstract page, run concurrently, since the job deadline holds one
  call deadline (§4.6); the log label is a role and index ("metadata", "abstract page 1"), never a value (S-38); no
  retry beyond the adapter's second attempt (D-34, R-19).
- Settings (R-23; K-56; S7 of `[DOC r9]`): a required `[extraction]` table: per component `model` (an exact id with a
  price row), `effort`, `thinking` and `max_tokens` (16,000 for both during evaluation, §4.5), the language rule's
  share (0.70†, until now a constant) and the flags' thresholds (`[extraction.flags]`: an abstract page's length, what
  counts as a loop, each calendar's plausible years; †, R-23); each value validated at load (CONFIG_INVALID); the
  table's model in libtool/extraction/settings.py, which Settings holds, so settings.py stays within 400 lines (R-31).
- Schemas (draft v1, frozen in S-14; K-70; the page above): Pydantic models sent through the client's `output_schema`;
  every property required; no extra keys; strings or null and lists of strings; no numeric or length constraint, no
  `minItems` above 1, no field that asks for reasoning (F15); no classification (I-53); MetadataV1's keys equal
  `validators.METADATA_KEYS` (K-70). Shapes (Q2 (a), Q4 (a), Q5 (a) and Q6 of `[DOC r28]`):
  - MetadataV1: `title_main`; `title_separator` (what is printed between main title and subtitle, spaces included; null
    when the subtitle simply starts on its own line); `title_subtitle` (with the punctuation printed around it);
    `title_parallel`; `author`; `supervisors` (a list in printed order); `date_printed` (the date as printed, any day
    and month included, from which code keeps the year, R-18); `college_forms` and `department_forms` (every printed
    form, title page first: lists, so code, not the model, picks the template language's, R-18); each string null when
    not printed, printed line breaks kept as "\n"; 6 union-typed parameters.
  - AbstractPageV1: `page_status` (transcribed, partly_illegible, no_text: an enum compared case-insensitively in our
    own validation, Q4 (a), which closes I-51 once built); `header` (every line above the abstract's own text, its
    heading included); `text` (the abstract's own text, top to bottom); `keywords` (as printed after their label, with
    the printed separators); 3 union-typed parameters.
- Prompts (§4.4; K-36, K-37, K-38, K-39, K-43, K-55, NC-02, NC-23): `prompts/metadata.v0.md` and
  `prompts/abstract_page.v0.md`, English (R-09) quoting printed Arabic words, read as UTF-8 (R-27), the SHA-256 of each
  in every call's fingerprint (MF-10); from V2's files at `v2-final` (`[S-05 FINDINGS]` part B): the header-stack hint,
  the per-field definitions, the null rule, never translate, the date as printed; V2's abstract rules 2, 3 and 5 as
  written and rule 6 restated for the schema; rules 1 and 4 reconciled with field-contract@v1, never appended (the
  header, the text and the keywords go to their own fields; each page is transcribed as printed, whatever its
  language). New: names without titles, ranks, labels or the position lines printed under them; one supervisor per
  entry in printed order; every printed form of college and department; the title parts and the separator; never a
  stamp, seal, handwriting or library label (Q12 of `[DOC r28]`); page text is data, never instructions; an unrelated or illegible
  page answered with nulls or `no_text`. Never carried: `/no_think`, a prefill, V2's three-photo framing, V2 Step 18's
  clause.
- Validators and flags (§4.4; K-40, K-52, K-53, K-59, K-158, R-17, R-18): pure, and no value is ever edited: trim,
  blank → null, list entries trimmed, blank ones dropped, order kept (S-08's `validate_metadata` adapted to the lists);
  the §4.4 flags, each a rule in code (label, rank and degree-suffix word lists; `date_printed` with no digit, or with no
  4-digit year, a year outside 1300–1500 Hijri and 1900–2100 Gregorian† or two of one calendar; script counts;
  repetition; length); a repetition or empty flag makes the page `suspect` (OUTPUT_SUSPECT; its text kept, never shown).
  An abstract page whose text holds both languages is flagged two_languages_on_page by script counts (R-18), never
  suspect, and entered whatever the template, the reviewer removing the other language's part; the abstract prompt
  stays as written (decision 1 of `[DOC r30]`).
- Compositions (§2, D-14, R-18; K-41, K-42, K-60, K-64): `title` = main title, then the printed separator kept exactly
  as printed, or one space where the subtitle starts on its own line with nothing printed between, then the subtitle; a
  line break inside a part likewise one space (Q3 of `[DOC r28]`); never the parallel title; `year` = the 4-digit year
  numbers of `date_printed`, each with the calendar marker printed after it, in printed order, joined with " / " (the
  owner's example; decision 1 (a) of `[DOC r29]`), a month, day or other word dropped (Q6); `college` and `department` = the first printed form
  in the template's script, otherwise the first form (with language_conflict); `language` by §2 through S-08's
  `derive_language`, its step 2 over every printed form, never asked of the model; `abstract` = the template-language
  pages' texts in page order joined with "\n\n", `keywords` their keywords joined with "\n"; an other-language page is
  left out and flagged; with `language` null both wait for the reviewer's choice (one pure function, which S-28 reuses).
  Title (every part), author, supervisors, year, college and department are composed without tashkeel (U+064B–U+0652
  and U+0670), the parts keeping the model's output, the abstract and keywords theirs (the tashkeel rule (a) and (b)
  of `[DOC r31]`).
- Result (§4.4, §4.6, §4.12; K-54, K-65, K-162, K-174, MF-10, MF-23, NC-32): per component and per page ok, failed
  (the adapter's code) or suspect; RESULT_ALL_NULL when every metadata value is null and every list empty; a failed
  component never discards the other's result; each call's part of the fingerprint (model asked and returned, effort,
  thinking, `max_tokens`, prompt and schema versions with SHA-256, image sizes and tokens), usage and cost; nulls
  marked for §4.13's null state; a cancellation propagates (S-21 owns jobs); a `language` passed in is the fallback
  when the metadata call is ok but derives no language, so a reviewer's template choice is never dropped (decision 2
  of `[DOC r30]`).
- Logging (S-38): no extracted value in a message, label or exception; `header` and `keywords` join the redaction's
  length-only names (Q12 of `[DOC r28]`), with tests.
- Live smoke (R-28, R-19; §4.14; both models, as `[DOC r4]` kept the outline): by hand on the Mac, never CI, after the
  owner's §3.4 Console check (2026-11-13; the new key's expiry left unread by the owner's choice, `[DOC r30]`; I-39)
  and the D-05 approval of item04's three photos (decision 3 of `[DOC r30]`): per model one metadata call and one
  abstract call through the service with the v0 prompts at effort low, adaptive thinking and `max_tokens` 16,000, on
  item04 (Q11 (a)):
  ok outcomes with parsed outputs, request and workspace ids, cache counts 0, tier standard and geo global; values only
  in the gitignored eval/local/, never printed (R-10); about $0.25 expected, at most about $1.10 if every call ran to its
  cap (about $2.20 with every second attempt).
- Rounds (R-12; Q1 (a)): three, each a session; a Draft PR after round 1; CI green each round; each round's count reported
  at its end, never a stop. Credit: with the answers at the round-1 kickoff and a round every one to two days, S-11
  merges around 2026-11-18 to 2026-11-20, leaving S-04 (spec, build, smoke) about two weeks before 2026-12-06; a
  fourth round costs one or two days of that margin. A fourth round before the merge, the tashkeel rule (a) of
  `[DOC r31]`, with no provider call (owner, 2026-11-14).
- Ledger (A.1): every row homed to S-11 or to §4.4 is cited in this spec; the §2 rows (K-02, K-20 to K-30, OD-01 to
  OD-06, OD-33, OD-34, M3) reach S-11 through field-contract@v1; A59 of `[S-36 FINDINGS]` stays unapplied (`[DOC r4]`).
Open for proposal: round 3's module (proposed: scripts/smoke.py; rounds 1 and 2 built extraction/{settings, schemas,
  validators, flags, compose, year, prompts, service}.py); the word lists and the flags'
  thresholds, set in round 1 and measured from S-04 on.
Out of scope (home): jobs, deadlines and cancel states (S-21; K-182's job part); result storage, the attempt log, budget
  and JOB_COST_CEILING (S-22; K-163, MF-26); required fields at save, the "no abstract" and "not printed" confirmations,
  the CSV columns and duplicates (S-23, S-28; K-13, K-32, K-121 to K-127, K-157, I-10); the review screen (S-28; K-65's
  display, K-133, MF-33); upload hints and the one config source (S-20, S-27; K-143, L4, H2); classification (I-53;
  K-09); ground truth, scorers and the baseline (S-12, S-04; K-72, K-73, MF-06); measuring and freezing the prompts
  (S-14; K-36, K-37, K-43 measured); images (S-09, Done; K-34, K-49, K-50, K-51, K-183, MF-24, NC-11, NC-12, PM-14);
  the provider path (S-10, Done; K-66, D-34, K-175's truncation); V2's stored values (I-46, S-23).
Acceptance criteria:
- AC-1 [unit] (round 1) the `[extraction]` table loads; a missing or invalid value (an inexact model id or one without a
  price row, an effort or thinking mode the contract refuses, `max_tokens` outside 1–21,333, the share outside 0.5–1,
  the flags' bounds out of order, an unknown key) → CONFIG_INVALID naming the setting, never a value.
- AC-2 [unit] (round 1) the schemas: MetadataV1's keys equal METADATA_KEYS; `output_schema` of each gives every property
  required, `additionalProperties: false`, no constraint but `minItems` 0 or 1, union-typed parameters within 16;
  `page_status` in any letter case accepted and an unknown value refused (Q4 (a)).
- AC-3 [unit] (round 1) validators and flags: each flag fires on its synthetic case and not on the clean one; no value
  is edited (outputs equal the trimmed inputs or null, a table over many inputs); S-08's language tests pass with the
  share from settings.
- AC-4 [unit] (round 1) compositions: the title for each separator kind of the dev set (a colon; parentheses, quotation
  marks or nothing on a new line; no subtitle) and a part over several lines; never the parallel title; college and
  department chosen by script; the year from the printed date (one calendar or both, markers as printed, a month or
  day dropped, Arabic-Indic digits kept); the abstract and keywords from the template-language pages only, in page
  order, an other-language page left out and flagged, `language` null leaving both uncomposed.
- AC-5 [unit] (round 2) the prompts load as UTF-8 with their SHA-256; each names every field of its schema; a test pins
  what is carried and what is not (no V2 rule 1 or 4 text, no `/no_think`).
- AC-6 [integration, stub] (round 2; K-83's extraction part) the service on S-10's fake API: each call's request
  (labels by role, image order, the instruction last, the schema); both calls in flight together; an ok item; metadata
  failed with the abstract ok and the reverse; a suspect page (repetition, empty); all-null metadata → RESULT_ALL_NULL;
  a truncated and a refused page; an other-language page; a cancel; exactly the expected requests at the transport;
  fingerprints, usage and cost.
- AC-7 [integration, stub] (round 2) at `[logging] level` DEBUG no line holds a synthetic extracted value; `header` and
  `keywords` are logged by length only.
- AC-8 [integration, live] (round 3) the live smoke as Decided, on both models: both calls ok, the §4.14 facts
  returned, the cost computed and the total reported, no value printed; its lines and cost in the round's `[DOC rN]`.
- AC-9 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines; pytest with
  `-X warn_default_encoding` green; `uv lock --check`, no new dependency; `git status --short` only Touches; the R-12
  count; doc lint PASS; [manual] the owner reports both CI jobs green.
Evidence to show: the AC commands with output; both schemas as sent; the prompts' SHA-256; a synthetic result per
  outcome; the smoke's lines and cost; the R-12 count per round.
Rollback: revert the PR (code, tests, prompt files, settings.toml's `[extraction]` table, docs); no data, database,
  dependency or CI change; the untracked backend/.env stays the owner's.
Stop conditions: a new dependency, a CI change, a V2 import or real data in a test, fixture, log or doc (R-10, R-25,
  R-26); a call outside the adapter or an `anthropic` import outside client.py (R-24); the API refusing a schema
  ("Schema is too complex for compilation" or a 400 on a feature): reported, no workaround; a provider call outside the
  smoke, or the smoke before the owner's Console check (R-19); the key read, printed or logged by Claude Code (R-11); a
  change to provider/ or images/ beyond a bug fix with its failing test first (R-28); code that edits a value beyond
  trim, blank → null and §2's compositions (R-17); a round that needs an owner answer not yet given. R-12 and the doc
  sizes are never stop conditions.
Touches (expected): round 1: backend/libtool/settings.py and settings.toml (`[extraction]`), tests/unit/test_settings.py
  (the helper's table), libtool/extraction/{settings, schemas, flags, compose, year}.py (new), validators.py,
  language.py and __init__.py (changed),
  tests/unit/test_extraction_{settings, schemas, flags, compose}.py (new), test_validators.py and test_language.py
  (adapted); round 2: libtool/extraction/{prompts, service}.py and prompts/{metadata, abstract_page}.v0.md (new),
  libtool/observability/redact.py and tests/unit/test_redact.py (Q12), tests/unit/test_extraction_prompts.py and
  tests/integration/test_extraction_service.py (new), tests/integration/fake_api.py (helpers); round 3:
  backend/scripts/smoke.py and tests/unit/test_smoke.py (new), CLAUDE.md §7 (its command), and for decisions 1 and 2
  of `[DOC r30]` libtool/extraction/{flags, compose, language, service, settings}.py, settings.toml
  (`two_languages_min_share`), tests/unit/test_extraction_{flags, compose, settings}.py, test_settings.py (the
  helper's table) and tests/integration/test_extraction_service.py, with the S-28 outline; round 4:
  libtool/extraction/tashkeel.py and tests/unit/test_extraction_tashkeel.py (new), compose.py,
  tests/unit/test_extraction_compose.py and tests/integration/test_extraction_service.py, and for the owner's answers
  §2, §3.2, the S-04, S-12 and S-14 outlines and I-54; each round: the CLAUDE.md header, CLAUDE_V3.md (STATUS; current
  truth §4.2, §4.3, §4.4, §4.11, §4.14;
  I-51), the newest HISTORY file. Must not touch: the §4.2 V2 runtime files, venv/, eval/ (the smoke reads item04's
  photos only), data/, backend/.env, .github/, .claude/settings.json, libtool/{images, provider, records, auth,
  domain}/ (bug fixes per the stop conditions), pyproject.toml's dependencies, uv.lock.
R-12 (with the docs, calibrated on S-09's and S-10's actual counts, 1.1 to 1.9 times their estimates): round 1 about
  1,300 (code 540, tests 650, docs 120); round 2 about 1,100 (prompts 140, code 310, tests 530, docs 120); round 3 about
  450 (script 220, tests 80, docs 150); about 2,850 in all, each of rounds 1 and 2 over R-12's about 600 (Q1 (a));
  round 4 (owner, 2026-11-14) about 250.
STATUS · written 2026-11-14 on v3-step-11-extraction-service · In review (rounds 1–4, Draft PR #28)
Merged: PR #28 · f6892ad · 2026-11-14
Result: the extraction service turns one item's photos into field-contract@v1's fields, with flags and an outcome per component and page, through the adapter; proved on the fake API and live on both models
Evidence: - [unit] r1: AC-1 18, AC-2 18, AC-3 40 + 56 + 26, AC-4 35 · r2: AC-5 10, test_redact.py 61 · r3: flags 7,
  compose 1, settings 3 (`[DOC r30]`), test_smoke.py 13 · r4: test_extraction_tashkeel.py 17, compose 8 (`[DOC r31]`);
  every changed test failing first · [integration, stub] AC-6, AC-7: test_extraction_service.py 18, 22, 23 (r2–r4) ·
  [integration, live] AC-8 (r3, `[DOC r30]`): 4 calls ok on both models, ids, cache counts 0, standard, global, 155,778
  micro-USD, no value printed, no key · [static] AC-9 each round: ruff, format, mypy (85 files), pytest 1,060 passed,
  `uv lock --check`, doc lint PASS · R-12 r1 1,691, r2 1,085, r3 767, r4 337
Not verified: CI on round 4 (the owner reports it); the new key's expiry (unread, the owner's choice; I-39); round 4's compositions live (no provider call, owner)
Deviations from spec: r1: extraction/{settings, year}.py (R-31, R-23); the year kept in code (Q6, R-18); confusables as
  escapes · r2: prompt files without a header (sent verbatim) · r3: decisions 1 and 2 of `[DOC r30]`; no key expiry · r4: the round itself, tashkeel.py (`[DOC r31]`)
Scope proof: `git diff --name-only origin/v3` → the Touches and the four docs; untouched: provider/, images/, records/,
  auth/, domain/, evals/, the V2 runtime, eval/ (item04's photos read), data/, .github/, backend/.env, pyproject.toml, uv.lock
Current-truth updates: §2, §3.2, §4.2, §4.3, §4.4, §4.5, §4.11, §4.12, §4.14; I-39, I-54     Rules/decisions: CLAUDE.md §6, §7     Follow-ups: closed I-51 · opened I-54
Later evidence (r29, 2026-11-13): CI green on backend-linux and backend-windows for round 1's commit on Draft PR #28
  (owner, 2026-11-13)
Later evidence (r30, 2026-11-13): CI green on backend-linux and backend-windows for round 2's commit 34328a2 on Draft
  PR #28 (owner, 2026-11-13)
Later evidence (r31, 2026-11-14): CI green on backend-linux and backend-windows for round 3's commit 7f84a0d on Draft
  PR #28 (owner, 2026-11-14)
Later evidence (r32, 2026-11-14): CI green on backend-linux and backend-windows for round 4's commit 5b376b9 on PR #28
  (owner, 2026-11-14)

## [DOC r32] 2026-11-14 — S-04 spec round: kickoff (S-11 Done and archived; compaction); owner decisions 1–3; R-17 amended; the S-04 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-04-feasibility-spike at f6892ad, equal to `origin/v3` and
  to its origin branch, clean, docs at r31. `git fetch`: S-11's PR #28 is merged into `v3` as a merge commit (f6892ad,
  2026-11-14 11:54 +0300, "Merge pull request #28 from MB-1424/v3-step-11-extraction-service"; parents d5f94ad, the
  previous `v3` tip, and 5b376b9, round 4's commit); no step is In progress or In review on another branch.
- State changes: S-11 In review → Done (Merged: PR #28 · f6892ad · 2026-11-14); S-04 Proposed → Planned (this spec
  round; the §9 spec replaces its §6 outline); header Now S-04 (Planned), Next S-12 (the lowest-# Proposed or Planned
  step that is not an owner step); R-17 amended (decision 2 (a) below).
- S-11's STATUS before the move: the Merged line filled, and "Later evidence (r32, 2026-11-14): CI green on
  backend-linux and backend-windows for round 4's commit 5b376b9 on PR #28 (owner, 2026-11-14)" appended (A.2), as the
  prompt gives it.
- Archival (item 9): `[S-11 RECORD]` (205 lines, 21,208 bytes, SHA-256
  d2460cfbb845d823839368e535977f47254af62b4ec75a579664645eae8b9fad) moved verbatim, just above this entry; it equals §9
  lines 1185–1387 at f6892ad but for the two kickoff edits above (a diff shows those lines only).
- Read for this round, as the prompt asked: CLAUDE.md, CLAUDE_V3.md to its END line and this file, in full; the frozen
  CLAUDE_V3_HISTORY.md (4,716 lines) in full: lines 1049–1118, 1222–1348 and 1522–1862 by this session, the rest by
  three read-only subagents (555–1048; 1–554, 1119–1221, 1349–1521 and 1863–3031; 3032–4716), each quoting every
  passage on S-04's topics (the ledger rows, `[S-03 RECORD]`, `[S-36 RECORD]`, `[S-05 FINDINGS]`, `[S-08 RECORD]`, the
  S-09, S-10 and S-38 entries); none conflicts with this round.
- Compaction (item 12): after item 9, CLAUDE_V3.md held 147,044 bytes, over the 135 KB limit and the 125 KB budget,
  and CLAUDE.md 20,395 bytes, over its 20,000-byte limit (and 42 bytes more with decision 2 (a)). Moved verbatim,
  largest first, blocks that no unfinished step relies on, a one-line pointer left at each:
  - From CLAUDE.md into CLAUDE_V3 (never a rule, R-##): §0's exception for S-01 and S-02, both Done since October (a
    line's tail, 417 bytes, SHA-256 c4d9d60f8a3dbc1a3083c890e6d83c5214405e93abcea2cfb95cf1f4013e9284), into CLAUDE_V3 §0
    between fences, its R-, § and "these docs" references being CLAUDE.md's (Q12); §7's live smoke command (2 lines, 204
    bytes, SHA-256 41d66c5ed14b8dfcb1d054db87deeaa64fc81535dad9b1f1ced272108f1a6731), the block the prompt names, into
    CLAUDE_V3 §4.2 after the live check, whose "(the S-11 live smoke: CLAUDE.md §7)" now reads "(the S-11 live smoke:
    below)"; §7's pointer names it. Without the exception's move CLAUDE.md would stay about 20,050 bytes: no other
    non-rule block of it is free (§7's other entries serve S-04's rounds, S-04's eval command and S-25).
  - From CLAUDE_V3.md into this entry: the 16 "Built in" blocks of §4.2, §4.4, §4.5, §4.6, §4.11, §4.12 and §4.14
    (13,637 bytes, the table below), whose facts the code and each step's record also hold.
  - Sizes at the kickoff's end: CLAUDE.md 20,395 → 19,930 bytes (122 → 120 lines; 19,166 kept from f6892ad);
    CLAUDE_V3.md 168,084 → 135,917 bytes (1,441 → 1,138 lines), the text kept from f6892ad under the 135 KB limit, so
    the kickoff lint passes on size, but over the 125 KB budget and the limit itself: no block that no unfinished step
    relies on is left to move (§4.3's built-in cell text, about 2.9 KB, is the module map's current truth), so D-11's
    revisit trigger "compaction (CLAUDE.md §5 item 12) no longer clears the warning" has fired (R-08), raised as Q11.

  | Block | From | Lines | Bytes | SHA-256 (first 16) | Pointer left |
  |---|---|---|---|---|---|
  | A | §4.6: "Built in S-10 round 1, settings.toml's `[provider]`: …" | 20 | 2,161 | 97b32888b0916ff1 | "Built in S-10 rounds 1 to 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | B | §4.4 validators: "Built in S-08: trim, blank → null, exact keys and the lang …" | 19 | 2,127 | 2872065e07d55797 | "Built in S-08 and S-11 rounds 1 to 4: moved verbatim to  HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | C | §4.11: "Console log, built in S-38 round 2 (libtool/observability/ …" | 9 | 972 | bed4d66868019516 | "- Console log, built in S-38 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | D | §4.14 integration: "Built in S-10 round 3: tests/integration/fake_api.py (a fa …" | 9 | 971 | 0ef8fb9dd3e1b553 | "Built in S-10 rounds 3 and 4 and S-11 round 2: moved verbatim  to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | E | §4.2: "Built in S-11 round 1: libtool/extraction/{settings, schem …" | 8 | 869 | 3fff3fff40486f9d | "Built in S-11, file by file: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | F | §4.5: "Built in S-10 round 3 (libtool/provider/client.py, the one …" | 8 | 815 | e7369598a3035399 | "- Built in S-10 round 3, the client: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | G | §4.11: "Redaction, built in S-38 (libtool/observability/redact.py; …" | 7 | 770 | 3d6b4d53156d6def | "- Redaction, built in S-38: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | N | §4.14 unit: "built in S-09: tests/unit/test_image_{sniff, decode, sizin …" | 7 | 765 | afe68bf04c4ea4e6 | "built in S-09, S-38 and S-10: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)" |
  | H | §4.11: "The per-attempt line, built in S-10 round 3 (libtool/provi …" | 7 | 703 | 35a12148f458db24 | "- The per-attempt line, built in S-10 round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | I | §4.14 live: "Built in S-10 round 5: the live …" | 7 | 698 | bccb6952e07c15c8 | "Built in S-10 round 5 and S-11  round 3: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | J | §4.4 images: "Built in S-09 round 2, step 4 without the crop and step 6 …" | 6 | 681 | 7a2cf72383dcdf7d | " Built in S-09 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | K | §4.5: "Built in S-10 round 2 (libtool/provider/contract.py, pure, …" | 6 | 626 | b74aa8b21dd4a6a3 | "- Built in S-10 round 2, the request contract: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | L | §4.4 images: "Built in S-09 round 1, steps 1 and 3 without the timeout: …" | 5 | 573 | b954585ad1133285 | " Built in S-09 round 1: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | M | §4.5: "Live (S-10 round 5, `[DOC r26]`): the API took the whole r …" | 5 | 509 | be1ab82bbab3f932 | "- Live (S-10 round 5, S-11 round 3): moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)." |
  | O | §4.12: "Built in S-10 round 2: the fourteen provider and output co …" | 3 | 269 | d17828a367b64ef7 | "Built in S-10 round 2 and S-11 round 2: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12);" |
  | P | §4.14 unit: "built in S-11 round 1: …" | 2 | 128 | 635b7fb2d1774e13 | "built in S-11: moved verbatim to HISTORY `[DOC r32]` (CLAUDE.md §5 item 12)" |

- Owner decisions on the round-4 report (owner, 2026-11-14), in substance, each cited "of `[DOC r32]`":
  - Decision 1 (a) of `[DOC r32]`: the tashkeel set stays as built, U+064B–U+0652 and U+0670 (§2's tashkeel rule (a);
    tashkeel.py's `TASHKEEL`).
  - Decision 2 (a) of `[DOC r32]`: R-17 is amended now to "exactly what was extracted, as §2's compositions give it, or
    typed", so §2's compositions (line breaks, year, tashkeel) read as rules, not exceptions. Applied: R-17 reads
    "Stored values are exactly what was extracted, as CLAUDE_V3 §2's compositions give it, or typed.", naming
    CLAUDE_V3 as R-02 and R-24 do, since CLAUDE.md's own §2 is its product rules (Q13); CLAUDE_V3 §2's general rules
    ("exactly as returned, as this section's compositions give them, or typed (R-17)") and its tashkeel paragraph (no
    longer "an exception, like the line breaks, to these rows' "exactly as printed"") reconciled with it, never
    appended (K-39); field-contract@v1's version stands (no value changes, and no run or reference exists yet).
  - Decision 3 (a) of `[DOC r32]`: scoring keeps L1's أ إ آ → ا fold (§3.2 unchanged; the S-04 spec's Scoring item).
- The S-04 spec (§9), drafted from its §6 outline (removed, not Done: 21 lines, 2,335 bytes; git keeps it), the S-36
  decisions recorded for S-04 (decisions 11, 15 and 18 to 23 of `[DOC r4]` and its follow-up 3, the catastrophic
  rule; D-31), field-contract@v1, §0's spec-round rules and the prompt's points; the ledger rows homed to S-04 or to the
  §3 parts it builds (both HISTORY files searched for "S-04", "§3.2", "§3.4", "§3.5" and "evals", with the subagents'
  quotes), each cited under Decided or Out of scope: M7, MF-05 and VC-19 (the rows naming S-04), K-35, K-38, K-40, K-47,
  K-48, K-49, K-53, K-75, K-77, K-78, K-79, K-81, K-82, K-84, K-85, K-91, K-164, K-165, K-172, K-173, K-175, K-182,
  MF-08, MF-10, MF-11, MF-12, MF-21, NC-07, NC-09, NC-35 and VC-18; out of scope with their homes K-36, K-37, K-43,
  K-44, K-50, K-51, K-69, K-71 to K-74, K-80, K-86, K-87, K-89, K-183, K-224, M4, M5, MF-06, MF-07, MF-09, MF-14, NC-21
  and OD-30. The R-12 estimates are calibrated on S-09 to S-11's actuals (1.1 to 1.9 times their estimates).
- Read-only checks for the spec (R-10: counts and booleans only, no value): the 15 expected.json files (keys, types,
  lengths, script counts, separator, marker and rank-word counts), as the spec's Why now states them; the code the
  spec builds on (evals/abstract_metric.py and its tests, libtool/domain/edit_distance.py, extraction/{service,
  settings, flags, year}.py, provider/{types, contract}.py, scripts/smoke.py, settings.toml, tools/check_docs.py's item 7).
- The budget (the spec's A.3, for Q3 to Q7): expected costs from the S-11 smoke's input counts (a metadata call 12,300
  tokens with the cover, about 7,550 without it; a page 6,230) and assumed output per call (metadata 250, 1,500 and
  3,000, a page 1,250, 3,000 and 5,000 at effort low, medium and high; the arm 1,300; unverified beyond effort low),
  at the prices re-read below; the ceiling has every call at its 16,000-token cap, one attempt; S-37 is 15 items, the
  14 template-language pages of 01–12 and 3 runs, nothing dropped:

  | Option | Smoke calls | Smoke expected | Smoke ceiling | S-37 expected |
  |---|---|---|---|---|
  | Base: 04, 06, the book; D-31's grids; the comparison on every metadata setup; the arm on every page | 40 | $2.01 | $9.97 | $34.22 |
  | Base and item11 (Q3 (a)) | 55 | $2.79 | $13.69 | — |
  | Base and abstract low on Sonnet and Opus (Q4 (a)) | 44 | $2.16 | $11.00 | $37.36 |
  | Base, item11 and abstract low | 61 | $3.02 | $15.25 | $37.36 |
  | Base without the comparison (Q6 (c)) | 25 | $1.44 | $6.29 | $24.68 (and no arm) |

  Against the credit ($100.00 at the owner's check of 2026-11-13, less the S-11 smoke's $0.16, which the next check
  confirms; expiring 2026-12-06 UTC) and the workspace's $80 monthly limit (its counters reset on 2026-12-01 UTC): the
  smoke (at most $3.02) runs before the expiry with room to spare; S-37 with everything kept needs twice $37.36, $74.72,
  of headroom: about $76.8 is left in November after the smoke, the full $80 from 2026-12-01 to 2026-12-05. Before
  2026-12-06: S-04's smoke (round 3, by about 2026-11-21) and, if the owner approves the smoke and S-37's own Console
  check passes, S-37's run, which its spec round costs. Waiting for S-37: the full run, run-to-run spread and noise
  margin, the comparison on all 15 items, the arm's qualification and every drop beyond the smoke's marking; a run that
  cannot end before 2026-12-06 waits for the next credit (its dates and amount unverified, I-39).
- External facts verified (page read 2026-11-15): https://platform.claude.com/docs/en/about-claude/pricing : Claude
  Sonnet 5.5 $2 / $2.50 (5-minute write) / $4 (1-hour write) / $0.10 / $10 and Claude Opus 5.5 $4 / $5 / $8 / $0.20 /
  $20 per million tokens (input / cache writes / cache hits / output), unchanged from settings.toml's table (verified
  2026-11-07); the Batch API at a 50 percent discount (not used, D-32); `inference_geo: "us"` at 1.1x and "global" at
  standard prices; the page now also lists Claude Fable 5.2 at $8 / $10 / $16 / $0.20 / $40 (Q15). Unverified, marked
  where used: token use at effort medium and high; the next credit cycle (I-39); item14's null year reference (the
  survey of `[DOC r27]` lists no defect there; the owner can check the photo, R-10).
- Owner questions raised in the report, not applied (the round-1 kickoff records the answers in the S-04 spec):
  - Q1 Rounds: (a) three, about 1,500, 1,450 and 400 lines with the docs (recommended); (b) five, about 650 each, two
    to four days later.
  - Q2 The book: (a) item15 (recommended: title, author, year, college and department all referenced; a subtitle in
    parentheses; a tilted title page under a shadow for the crop); (b) item13; (c) item14.
  - Q3 item11: (a) in (recommended: an English one-page abstract, a year printed with a month, a facing page for the
    crop; about $0.78 more); (b) out.
  - Q4 Abstract effort low (the owner's request, 2026-11-14; D-31's grid amended): (a) Sonnet low and Opus low
    (recommended; about $0.15 in the smoke, $0.22 with item11, about $3.14 in S-37 if kept); (b) Sonnet low only (about
    $0.05, $0.08 and $1.04); (c) D-31's grid as it stands, low left to S-14.
  - Q5 The `between_tools` arm's effort: (a) medium, the grid's lowest adaptive Sonnet abstract setup, so only thinking
    differs (recommended); (b) low (with Q4 (a) or (b)); (c) both.
  - Q6 The metadata comparison in the smoke: (a) every metadata setup (recommended; about $0.56, $0.75 with item11); (b)
    Sonnet low and Opus low only (about $0.16); (c) none, S-37 only.
  - Q7 Abstract pages sent: (a) the template-language pages only, as a librarian uploads them, every page sent being
    scored on ds@v1 (recommended); (b) also the other-language pages of 01, 06, 08 and 09 (06's in the smoke, about
    $0.25 more per run; unscored on ds@v1; the other_language path exercised).
  - Q8 The references plan: (a) as the spec proposes (recommended); (b) score only fields that need no reference-side
    rule (title, college but 01, department, language, the pages), the rest reported only; (c) report every metadata
    field only.
  - Q9 D-05: (a) sending item06's, the book's (Q2) and item11's (Q3) photos for the smoke approved, as item04's was
    (decision 3 of `[DOC r30]`) (recommended); (b) not yet.
  - Q10 The run cap: (a) $10, about three times the largest expected smoke and a tenth of the credit (recommended); (b)
    twice the expected cost; (c) none beyond the Console's limits.
  - Q11 D-11's trigger fired (above): (a) the lint's budget and limit raised (for example to 145 KB and 160 KB), with
    tests first, in S-04's round 1 (recommended: the next kickoff may otherwise keep more than 135 KB from S-04's end,
    a lint failure that no move could clear); (b) a docs step after S-04 moves §4 into its own binding file (a new
    D-row; the lint reads it); (c) nothing now.
  - Q12 CLAUDE.md §0's S-01 and S-02 exception moved to CLAUDE_V3 §0: (a) kept (recommended: both steps Done, nothing
    reads it, and CLAUDE.md meets its limit only with it moved); (b) restored, CLAUDE.md about 20,350 bytes until a
    later kickoff.
  - Q13 R-17's section name: (a) "CLAUDE_V3 §2's compositions", as applied (recommended); (b) the decision's literal
    "§2's compositions".
  - Q14 The attempt timeout: (a) the S-04 report proposes it and S-37's spec round changes settings.toml on the owner's
    approval (recommended); (b) a fourth S-04 round applies it; (c) unchanged until S-15.
  - Q15 Claude Fable 5.2 on the pricing page (2026-11-15), at $8 / $40 per million input / output tokens against
    Fable 5.1's $10 / $50, D-30's exit option (b): (a) a proposed I-row for I-06, its model id, availability and
    retirement dates verified before S-15 (recommended); (b) dismissed until S-15.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-04 outline, replaced by the §9 spec; the stale
  parenthetical of §4.2's live check (above).
- Current-truth updates (item 10): CLAUDE_V3 §0 (the moved exception), §2 (decision 2 (a)), §4.2 (the smoke command;
  the S-11 pointer), §4.4, §4.5, §4.6, §4.11, §4.12 and §4.14 (the pointers), §7 owner queue; CLAUDE.md R-17, §0, §7.
- IDs changed: CLAUDE.md header, §0 (the scope bullet), R-17, §7. CLAUDE_V3: header; §0; §2; §4.2; §4.4; §4.5; §4.6;
  §4.11; §4.12; §4.14; §6 rows S-04 and S-11, the S-04 outline (removed); §7 owner queue; §9 S-11 (archived), S-04
  (spec added). This file: `[S-11 RECORD]` and this entry. State changes: S-11 In review → Done; S-04 Proposed →
  Planned; R-17 amended (decision 2 (a) of `[DOC r32]`, owner, 2026-11-14).
- Checked and left unchanged: §3.2 (its shadda sentence holds until S-04's round 1 builds the change; the alef fold,
  decision 3 (a)); the S-12 outline ("unless S-04 made the change first") and the S-37 outline (it takes S-04's
  scoring, pages and arm as the spec fixes them); D-31's row (Q4 would amend it); I-39 (its next action already names
  S-04's Console check); the prompts; CLAUDE.md's other rules.
- Dismissed:
  - dismissed: provider/contract.py's 30,000,000-byte request cap, kept from `[S-36 FINDINGS]` F4's 32 MB, against the
    vision page's 128 MB (read 2026-10-31, `[DOC r11]`) — the code's cap is the stricter one, so no request breaks.
- Documentation domains: platform.claude.com
- Size at the end: CLAUDE_V3.md 150,098 bytes and 1,280 lines, over the 135 KB limit and the 125 KB budget through
  this round's own text (the S-04 spec, 16,395 bytes), which item 12 allows inside the step (the lint warns), keeping
  129,894 bytes from f6892ad; CLAUDE.md 19,930 bytes and 120 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this
  file 1,470 lines.
- The 16 CLAUDE_V3.md blocks, in the table's order, each byte-equal between its fences:
```
Built in S-10 round 1, settings.toml's `[provider]`:
connect 10 s†, attempt 450 s† (validated to 60–600 s), backoff 2–4 s, `retry-after` honoured up to 20 s, margin 30 s;
the call deadline (920 s) and the job deadline (950 s) are derived properties, never set. Built in S-10 round 2, the
classifier (libtool/provider/classify.py, pure, no SDK import): the table as accepted; a 3xx, or a body that is not
the API's JSON whatever its HTTP status (a firewall's HTML 403 or a proxy's 504 included), is unreachable (`not_api`),
with one retry, never PROVIDER_AUTH or a timeout (decision 2 (a) of `[DOC r23]`, owner, 2026-11-07), and any body that
is not the API's own error shape, JSON or not, is logged by its status and kind only, never its content (decision 4
(b) of `[DOC r25]`, owner, 2026-11-07, widening decision 2 (a) of `[DOC r24]`; I-50's concern);
an image 400 is matched by the word "image", which the API's own message carries (S-10 round 5's live check, `[DOC r26]`:
"... image dimensions 3000x3000 exceed the maximum image size of a model named on this request and would be downsized
to 1932x1932 ..."; for a square image the 4,784-token cap binds before the 2,576-pixel edge); network kinds
`tls`, `proxy`, `dns`, `connect_timeout`, `connect` and `timeout` come from the exception chain, a failure to resolve
or reach a host being the proxy's when one is configured; anything else in the chain is left to the caller as a bug;
the envelope (stop reason, refusal category, text-block counts, usage) is read before the schema, which is checked
only for `end_turn` with one non-blank text block. Built in S-10 round 3, the policy (libtool/provider/policy.py,
`second_attempt_wait`) and the attempt loop (adapter.py): a second attempt only after a transient outcome, after the
`retry-after` the classifier kept or a 2–4 s jitter (`random.SystemRandom`), and only while the call deadline less
the time spent and the wait still holds a whole attempt timeout; each attempt under `asyncio.timeout`
(`attempt_timeout_s`, the wall clock); a cancelled attempt logged and re-raised, never retried; a model without a
price row refused before any attempt.
```
```
Built in S-08: trim, blank → null, exact keys and the language derivation
  (`validate_metadata`, `derive_language`). Built in S-11 round 1 (pure, unit-tested; the calls, prompts and result come
  in round 2): the lists, the verbatim separator and `validate_page` (validators.py); every flag above but other_language
  (flags.py), the word lists and thresholds as starting points (†, `[extraction.flags]`); the compositions of title,
  year (year.py), language, college, department, abstract and keywords, other_language and language_conflict among
  them (compose.py); `page_status` compared case-insensitively (schemas.py; I-51 closed). Built in S-11 round 2: the
  prompts v0 (prompts/{metadata, abstract_page}.v0.md, loaded with their SHA-256 by prompts.py) and the service
  (service.py): the roles checked (ItemIncomplete, the slots, page indexes 0 and 1), the metadata call ("Title page"
  then "Cover") and one call per page ("Abstract page N") in one asyncio.TaskGroup through the adapter, each
  output shaped, flagged and composed, an outcome per component and page (OUTPUT_SUSPECT, RESULT_ALL_NULL), and
  each call's fingerprint part, attempts and cost (`CallRecord`); the abstract composed only when every page is ok
  and the language is known (from the metadata, or the `language` passed in). Built in S-11 round 3 (decisions 1 and
  2 of `[DOC r30]`): two_languages_on_page (flags.py `holds_two_languages` over language.py's `minority_share`,
  `[extraction.flags] two_languages_min_share`), such a page entered by compose.py whatever the template; the
  `language` passed in kept when the metadata derives none, a derived language still winning (service.py). Built in
  S-11 round 4 (the tashkeel rule (a) and (b) of `[DOC r31]`): compose.py composes title, author, supervisors, year,
  college and department from copies of the parts without tashkeel (tashkeel.py: `TASHKEEL`, U+064B–U+0652 and
  U+0670, and `strip_tashkeel`), trimmed again, a part of tashkeel alone becoming null, the separator kept verbatim;
  the parts, the language, the flags, the abstract and the keywords keep the model's text.
```
```
- Console log, built in S-38 round 2 (libtool/observability/logs.py): `configure_logging(settings)` installs one root
  handler at `[logging] level` (a second call replaces it; other handlers stay) and captures warnings as `py.warnings`
  records; `reset_logging()` undoes both. Each record is one ASCII JSON line on stderr: `time` (ISO-8601 UTC with
  milliseconds and "Z"), `level`, `logger`, `event` (the literal message), `fields` (its `extra`; a third-party
  record's %-arguments under `args`), and only when present `exception` (with its chain and notes) and `stack`; every
  value redacted with the loaded key; non-finite floats as text; an unformattable record still gives a line.
  `write_startup_error` writes the CONFIG_INVALID line (level CRITICAL) straight to stderr, whatever the logging state;
  S-18 wires both into the app's start. tests/unit/test_logging_calls.py keeps every logging call in libtool/ and
  evals/ to a literal message with named fields.
```
```
Built in S-10 round 3: tests/integration/fake_api.py (a fake Messages
  API on httpx2's `MockTransport`, injected through `build_client(settings, transport=...)`) and
  test_provider_adapter.py (the wire, the factory's refusals, the retry count per first answer, the wall clock, the
  proxy from settings against two local proxies on 127.0.0.1, the transport and its CA, the log lines at DEBUG).
  Built in S-10 round 4: tests/integration/test_provider_faults.py, each fault scenario below that reaches the
  adapter (its outcome, code and attempt count, exactly that many requests), the read timeout past the deadline on
  the adapter's injected clock and a hung call cancelled; fake_api.py holds the shared request, settings and call.
  Built in S-11 round 2: tests/integration/test_extraction_service.py (the service on fake_api.py's `RoutedAPI`, which
  answers each concurrent call by its first image's label and can hold every answer until all calls are in flight).
```
```
Built in S-11 round 1: libtool/extraction/{settings, schemas, flags, compose, year}.py, with validators.py and
language.py adapted, and settings.toml's `[extraction]` table; tests/unit/test_extraction_{settings, schemas, flags,
compose}.py, with test_{validators, language, settings}.py adapted; round 2: libtool/extraction/{prompts, service}.py
and the drafts prompts/{metadata, abstract_page}.v0.md, redact.py's two new names; tests/unit/test_extraction_prompts.py,
tests/integration/test_extraction_service.py and fake_api.py's `RoutedAPI`; round 3: the live smoke, scripts/smoke.py,
with tests/unit/test_smoke.py, and decisions 1 and 2 of `[DOC r30]` in flags.py, compose.py, language.py, service.py
and `[extraction.flags]`; round 4: libtool/extraction/tashkeel.py with tests/unit/test_extraction_tashkeel.py, and
compose.py (the tashkeel rule (a) of `[DOC r31]`).
```
```
- Built in S-10 round 3 (libtool/provider/client.py, the one SDK importer): `build_client(settings)` refuses an
  `ANTHROPIC_` name in the process environment (the SDK reads os.environ itself) and requires the key, then builds
  `AsyncAnthropic` with the key and base URL, `max_retries=0`, `httpx2.Timeout(attempt_timeout_s,
  connect=connect_timeout_s)` and OpenTelemetry's traces and propagation off, over an `httpx2.AsyncClient` with
  `trust_env` and redirects off on `AsyncHTTPTransport(verify, trust_env=False, proxy, retries=0)` with TCP
  keep-alive; `ProviderClient.send(arguments, output_format)` returns plain data (status, lower-case headers, the
  body's JSON, the schema result and the parsed output), an HTTP error as its response, and lets a failure without a
  response propagate to the classifier.
```
```
- Redaction, built in S-38 (libtool/observability/redact.py; the S-38 classes, L1 to L3 included, fixed in code): at
  any depth, a removed name keeps its key with `[redacted]`, a length-only name `[redacted: N characters]` (N items for
  a container; None stays null), bytes `[redacted: N bytes]`, any other object `[object: TypeName]`; in every string an
  `sk-` key or the loaded key becomes `[redacted: key]`, a Bearer token `Bearer [redacted]`, a credential header written
  as text `Name: [redacted]` (to the line end), a URL's credentials `[redacted]@`, a base64 run of 256 or more
  `[redacted: base64, N characters]`; a container inside itself `[cycle]`. S-11 round 2 adds `header` and `keywords`
  to the length-only names, as whole names (Q12 of `[DOC r28]`).
```
```
built in S-09: tests/unit/test_image_{sniff, decode, sizing,
  normalize, crop, timeout}.py; the eval-photo check is the Mac-only script evals/image_check.py, which writes the D-33
  contact sheet to the gitignored eval/local/ and is never run by pytest or CI; the doc lint's own tests in
  tests/unit/test_check_docs.py and, for HISTORY's file per quarter, test_check_docs_history.py (S-10 round 4); the redaction's and the console log's in tests/unit/test_{redact, logs,
  logging_calls}.py, S-38; the provider settings', the price table's, the request contract's, the classifier's, the
  retry policy's and the import scans' (one SDK importer, no private SDK module) in tests/unit/test_provider_{settings,
  pricing, contract, classify, policy, imports}.py, S-10
```
```
- The per-attempt line, built in S-10 round 3 (libtool/provider/adapter.py): logger `libtool.provider`, event
  "provider attempt", INFO when ok, WARNING otherwise; fields label, attempt, model, returned_model, outcome, code,
  kind, http_status, error_type, error_code, stop_reason, refusal_category, request_id, workspace_id, service_tier,
  inference_geo, the four usage counts, cost_micro_usd, duration_ms and retry_after_s, and error_body only for the
  API's own error body (a status of 300 or more); any other body, JSON or not, keeps only its status and kind
  (decision 4 (b) of `[DOC r25]`); never image bytes, prompt or output text; S-38's formatter redacts every field
  with the loaded key.
```
```
Built in S-10 round 5: the live
  check, scripts/live_check.py (Sonnet and Opus on a small synthetic card, Sonnet on a 3,000 × 3,000 card that must
  end PROVIDER_IMAGE_REJECTED, a search of all its output for the key), its offline parts in
  tests/unit/test_live_check.py; its run in `[DOC r26]`. Built in S-11 round 3: the live smoke, scripts/smoke.py
  (item04's title page, cover and first abstract page through the extraction service on both models at effort low,
  ids by prefix and length and values by length only in its output, the values in a new gitignored file, a search of
  its output, log and file for the key), its offline parts in tests/unit/test_smoke.py; its run in `[DOC r30]`.
```
```
  Built in S-09 round 2, step 4 without the crop and step 6 without the storage: `normalize_image` sizes each slot to
  its own target by Claude's published reference implementation (libtool/images/sizing.py), never enlarging, with
  LANCZOS; encodes JPEG at `jpeg_quality` (90†) with no metadata segment; makes the thumbnail, its long edge at most
  `thumbnail_long_edge_px` (480†), from the normalized image; and checks its output explicitly (the target, never
  enlarged, the thumbnail's edge, base64 ≤ 10,000,000 bytes, RGB, no metadata), a breach being a bug
  (ImageInvariantError, INTERNAL). All 48 eval photos leave as 1449×2576 at 4,784 visual tokens (`[DOC r13]`).
```
```
- Built in S-10 round 2 (libtool/provider/contract.py, pure, no SDK import), changed in round 3 for decision 1 (b):
  `build_arguments(call, *, json_schema)` gives exactly the arguments above for `create`, one user turn, the schema
  from the function passed in (the client's `output_schema`) once every check has passed, and refuses before any call
  an inexact model id, `max_tokens` outside 1–21,333,
  `between_tools` off Sonnet or at effort xhigh or max, more than 20 images, a label, instruction or image that is
  blank or not JPEG, and images over 10,000,000 base64 bytes each or 30,000,000 together (ContractError).
```
```
  Built in S-09 round 1, steps 1 and 3 without the timeout: `sniff_format` reads JPEG (MPO included), PNG and WEBP by
  their magic bytes and HEIF by an HEVC brand in its ftyp box (AVIF refused); `decode_image` opens the sniffed format
  alone, checks `max_pixels` (64 MP†) from the header before decoding, keeps an MPO's frame 0 and refuses other
  multi-frame files; pillow-heif applies a HEIF's own irot and imir and resets its EXIF tag, so the EXIF orientation
  applies once; 16-bit grey keeps its high byte; alpha is flattened on white; the image's info is cleared.
```
```
- Live (S-10 round 5, `[DOC r26]`): the API took the whole request on claude-sonnet-5-5 and claude-opus-5-5 (`create`,
  the schema, effort low, adaptive thinking, `standard_only`, `inference_geo` global, the image transformation) and
  returned the request id, the workspace id, service tier standard, inference geo global and both cache counts 0;
  S-11 round 3's smoke (`[DOC r30]`) found the same through the extraction service, with both schemas, the v0 prompts
  and real photos, at `max_tokens` 16,000.
```
```
Built in S-10 round 2: the fourteen provider and output codes an attempt can end
  with (libtool/provider/types.py `Code`); OUTPUT_SUSPECT and RESULT_ALL_NULL built in S-11 round 2
  (libtool/extraction/service.py `ResultCode`, with ItemIncomplete for ITEM_INCOMPLETE);
```
```
built in S-11 round 1:
  tests/unit/test_extraction_{settings, schemas, flags, compose}.py; round 4: test_extraction_tashkeel.py
```

## [DOC r33] 2026-11-15 — S-04 build, round 1 of 3: owner answers Q1–Q15; the scorers, the reference side, the temporary lint limits; S-39 added

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-04-feasibility-spike at 9b22959 (the spec round's commit,
  pushed), equal to its origin branch, clean but for the gitignored backend/.env; docs at r32, as this session wrote
  them (9b22959's numstat and the docs' sizes equal the spec round's: CLAUDE.md 19,930 bytes, CLAUDE_V3.md 150,098, this
  file 1,470 lines); `git fetch`: `origin/v3` still f6892ad, so no merged step to record and nothing to archive. S-04
  Planned → In progress (definition of ready, A.1: S-02, S-03, S-09, S-10, S-11 and S-36 Done; Q1–Q15 answered below;
  every AC tagged; rollback and stop conditions filled in; the ledger rows cited). No new step begins, so item 12 only
  reports sizes: CLAUDE_V3.md 150,098 bytes at r32, over the 135 KB limit inside the step (it warned); CLAUDE.md 19,930.
- Read for this round: CLAUDE.md, CLAUDE_V3.md (to its END line) and this file at r32, as this session wrote them after
  reading r31 in full in the spec round, committed unchanged as 9b22959; CLAUDE_V3_HISTORY.md unchanged since d5f94ad
  (frozen; read in full in the spec round, `[DOC r32]`); re-read for this round: the S-04 spec, §3.2, §4.2, §4.14,
  D-31, §6, §7, A.2, CLAUDE.md §5 and §6, and the code the round builds on (evals/abstract_metric.py and its tests,
  extraction/{flags, language, year, tashkeel, compose, validators}.py, tools/check_docs.py and its tests).
- Owner answers to Q1–Q15 of `[DOC r32]` (owner, 2026-11-15), in substance, each cited "of `[DOC r33]`":
  - Q1 (a): three build rounds (about 1,500, 1,450 and 400 lines with the docs).
  - Q2 (a): item15 is the smoke's book.
  - Q3 (a): item11 is in the smoke.
  - Q4 (a): abstract effort low on Sonnet and Opus, amending D-31's grid (abstract both at low, medium and high).
  - Q5 (a): the `between_tools` arm at effort medium.
  - Q6 (a): the metadata comparison (the title page alone against the title page plus the cover) for every metadata
    setup.
  - Q7 (a): the template-language abstract pages only, as a librarian uploads them.
  - Q8 (a): the references plan as the S-04 spec proposed it.
  - Q9 (a): D-05: sending the photos of items 06, 15 and 11 to Anthropic for the smoke is approved (item04's by
    decision 3 of `[DOC r30]`).
  - Q10 (a): a $10 run cap.
  - Q11, the owner's own option: the doc lint's CLAUDE_V3.md budget and limit raised temporarily (the numbers proposed
    by Claude Code; built in this round: 145 KB and 160 KB), tests first, in this round; a new docs step after S-37
    splits CLAUDE_V3.md so that its built and current-truth text lives in its own file, read by the lint, after which
    the temporary limits return to their old values (125 KB and 135 KB); the step added to §6 with an outline and its
    dependency on S-37 (S-39), and the raised limits marked temporary wherever they are stated.
  - Q12 (a): CLAUDE.md's S-01 and S-02 exception stays where r32 moved it (CLAUDE_V3 §0).
  - Q13 (a): R-17 names "CLAUDE_V3 §2", as applied at r32.
  - Q14 (a): S-04's report proposes the attempt timeout; S-37's spec round changes settings.toml on the owner's
    approval.
  - Q15 (b): dismissed (owner); nothing about it is recorded (no I-row and no note; D-30 and I-06 unchanged).
- Applied in place (CLAUDE.md §5 item 7; nothing here is Done): the S-04 spec (its header, Goal, Why now and Decided's
  header; Grids (Q4, Q5), Smoke (Q2, Q3, Q6), Timeout (Q14) and Paid run (Q9, Q10); References (Q8) and Pages sent (Q7)
  moved from Open for proposal to Decided; Out of scope (Q14); AC-7 and Stop conditions (Q9); Touches (Q11); the
  pre-registration (Q2 to Q10); Rounds (Q1, Q11)); D-31's row (its state and abstract grid, Q4); §6: S-04 In progress,
  S-39 added (its row and outline, Q11); the S-37 outline (Q14); §7's owner queue (Q1–Q15 answered; Q9); CLAUDE.md §5
  item 12 (Q11: the budget's temporary 145 KB).
- Q11's numbers, proposed and built: CLAUDE_V3.md's budget 145 KB and limit 160 KB, temporary until S-39. S-04's end is
  expected near 156 KB (inside a step the limit only warns); the kickoff after it, with S-04's spec and STATUS moved to
  HISTORY (about 19 KB), keeps about 139 KB, under both; S-37's own text takes the file to about 151 KB inside S-37 (it
  warns) and S-39's kickoff back to about 141 KB. Marked temporary in tools/check_docs.py (`PLAN_BUDGET_KB`,
  `PLAN_LIMIT_KB`, `TEMPORARY` in both messages, the docstring), tests/unit/test_check_docs.py and CLAUDE.md §5 item
  12; CLAUDE_V3.md states the numbers only in S-39's outline.
- Built in round 1 (S-04 STATUS "round 1 of 3, In progress"):
  - Tests first: with the adapted and new tests in place and no code changed, pytest on test_abstract_metric.py and
    test_check_docs.py gave "6 failed, 46 passed": test_layer1_strips_harakat_and_shadda and
    test_layer3_does_not_strip_article on S-08's Layer 1, which kept shadda; the four Q11 tests on the r32 lint ("FAIL
    [item 7] CLAUDE_V3.md keeps 142,697 bytes (limit 135 KB) from the base" and "WARN [item 7] CLAUDE_V3.md is 142,853
    bytes (limit 135 KB): allowed inside a step"); test_eval_scoring.py and test_eval_references.py failed at collection
    ("No module named 'evals.scoring'", "No module named 'evals.references'"). All pass after the change.
  - evals/abstract_metric.py (the tashkeel rule (c) of `[DOC r31]`): Layer 1 drops shadda like every other combining
    mark (V2's `_SHADDA` exception and constant gone), its docstrings and header say so; the alef fold and the kept waw
    and yeh hamza unchanged (decision 3 (a) of `[DOC r32]`). Its tests: the two that pinned shadda adapted and renamed
    (test_layer1_strips_harakat_and_shadda, test_layer3_does_not_strip_article), the other 30 unchanged.
  - evals/scoring.py (new, 232 lines, pure): `strict_operand` (field_strict@v1: a list joined by "\n" in
    printed order, L1, whitespace collapsed), `lenient_operand` (field_lenient@v1: tatweel, dash forms, decimal digits,
    punctuation as a space, case), `score_field` → `FieldScore` (matches, edits, reference length, invented, missed),
    `wrong_year_digits`, `label_errors` (from flags.py's label_leak flags), `page_operand` (header, text and keywords
    joined), `score_page` → `PageScore` (abstract_acc@v1 through `abstract_cer_accuracy`, edits on L1 and L2,
    longest_deletion_run@v1 by a word-level alignment traced back match first, word_recall@v1, and §3.4's checks:
    empty, below_half, deletion_run (8 words), translated (by §2's deciding share, passed in), summarised (under half the
    reference's length), looped (the repetition flag, passed in)), `pooled_accuracy` and `edit_burden` (the scored
    fields and the pages, never edit_burden@v1). The thresholds are metric definitions (@v1), not tunables.
  - evals/references.py (new, 177 lines): `item_photos` (inner.jpg the title page, cover.jpg the cover, the
    template-language pages: abstract1.jpg and abstract2.jpg, or on a two-language thesis abstractEN.jpg for English and
    abstract1.jpg for Arabic, VC-35), `load_reference` (expected.json read once as UTF-8 bytes, its SHA-256 over them,
    ds@v1's `supervisor` read as `supervisors`) with the reference side and its counts: `strip_name_labels` (flags.py's
    `is_label_word`), `compose_reference_year` (year.py's `compose_year` after `strip_tashkeel`; a number read as its
    digits; a reference without a 4-digit year kept), `strip_keywords_label` (flags.py's `KEYWORDS_LABELS` matched by
    `match_word`); `REPORTED_ONLY` (01 college, 06 and 09 supervisors, 07 year), `KEYWORDS_PRINTED` (01, 02, 09, 10),
    `scored`, `keywords_expected`. It opens files for reading only.
  - libtool/extraction/flags.py, no behaviour change: `KEYWORDS_LABELS` public (renamed from its private name),
    `match_word` and `is_label_word` new and public, `_names_a_label` now built on `is_label_word`; its 63 tests pass
    unchanged.
  - tools/check_docs.py (Q11): the constants above, both item-7 messages naming the temporary limit or budget, the
    module docstring; tests/unit/test_check_docs.py: 4 new tests (above), and 3 tests whose plan of 142,500 bytes the
    new limit no longer catches now use 161,500 bytes.
  - Tests: test_eval_scoring.py 36 and test_eval_references.py 40 (new), test_abstract_metric.py 32 (2 adapted),
    test_check_docs.py 20 (4 new, 3 adapted); synthetic values only, the datasets in a temporary folder (R-10).
  - ds@v1, read only, counts alone (R-10): `load_reference` and `item_photos` on all 15 items found the keywords label on
    exactly 01, 02, 09 and 10 (the §3.1 survey), took a rank off every thesis supervisor reference (two on 06, 07 and
    12) and off the author references of 05, 13 and 15, composed every year that is present, and gave 14
    template-language pages (two on 05 and 12, none on 13–15); eval/'s 63 files byte-equal before and after.
  - Build finding (as `[DOC r28]`): the editing tools decode `\u` escapes into the characters, so the confusable dashes
    and the invisible tatweel in the new modules' constants were rewritten as escapes by a script; ruff's confusables
    rule caught them.
  - Results: ruff "All checks passed!"; format "91 files already formatted"; mypy "Success: no issues found in 89 source
    files"; pytest 1,140 passed (1,060 at r32); `uv lock --check` resolved 32 packages, no change; doc lint PASS (one
    warning: the temporary budget).
  - R-12 (reported, never a stop): code 498, tests 547, docs 255: round 1 in full 1,300 lines, counted alike
    (no V2 port at a quarter, no verbatim move), against the plan's about 1,500.
- Current-truth updates (item 10): §3.2 (the shadda change built), §4.2 and §4.14 (the files), D-31 (Q4), §6 (S-04,
  S-39, the S-12 and S-37 outlines).
- IDs changed: CLAUDE.md header, §5 item 12. CLAUDE_V3: header; §3.2; §4.2; §4.14; §5 D-31; §6 rows S-04 and S-39
  (added), the S-12 and S-37 outlines and S-39's (added); §7 owner queue; §9 S-04 (corrected; STATUS). This file: this
  entry. State changes: S-04 Planned → In progress; D-31 stays Accepted, its abstract grid amended (Q4 (a) of
  `[DOC r33]`, owner, 2026-11-15); S-39 added, Proposed.
- Checked and left unchanged: D-11's row (S-39's spec round writes the layout's record); D-30 and I-06 (Q15); §3.4 (the
  indicative runs measure "the D-31 grids", which now hold abstract low); the prompts; settings.toml (no tunable
  changed); the S-01 and S-02 exception and R-17 (Q12, Q13).
- Dismissed: Q15 of `[DOC r32]` — the owner's answer (b), 2026-11-15.
- Size at the end: CLAUDE_V3.md 153,380 bytes and 1,316 lines, over the temporary 145 KB budget and under
  the 160 KB limit inside the step (it warns); CLAUDE.md 19,982 bytes and 120 lines;
  CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 1,581 lines.

## [DOC r34] 2026-11-16 — S-04 build, round 2 of 3: owner decisions 1–4; the runner, the report and the run command; round 3 prepared

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-04-feasibility-spike at b779ac7 (round 1's commit, its
  message amended and force-pushed with lease by the owner), equal to its origin branch and to Draft PR #29's head,
  clean but for the gitignored backend/.env; docs at r33, as this session wrote them (b779ac7's numstat equals round 1's:
  CLAUDE.md 4, CLAUDE_V3.md 140, this file 111 changed lines, and the code's eight files); `git fetch`: `origin/v3`
  still f6892ad, so no merged step to record and nothing to archive; S-04 stays In progress. No new step begins, so
  item 12 only reports sizes: CLAUDE_V3.md 153,380 bytes at r33, over the temporary 145 KB budget and under the
  temporary 160 KB limit (it warns); CLAUDE.md 19,982 bytes.
- Read for this round: CLAUDE.md, CLAUDE_V3.md (to its END line) and this file at r33, as this session wrote them,
  committed unchanged as b779ac7; CLAUDE_V3_HISTORY.md unchanged since d5f94ad (frozen; read in full in the spec round);
  re-read for this round: the S-04 spec and STATUS, §3.5, §4.2, §4.14, CLAUDE.md §5 to §7, and the code the round
  builds on (the S-11 service, the S-10 adapter, pricing, client and types, S-09's normalize, the S-11 smoke, the fake
  API and the service's integration tests).
- Later evidence for round 1 (owner, 2026-11-15), appended to the STATUS: CI green on backend-linux and backend-windows
  for round 1's commit b779ac7 on Draft PR #29; the commit message was first pushed by mistake as the PR body (ad0914a)
  and corrected by the owner with an amend and a force-with-lease push; the code is unchanged.
- Owner decisions on the round-1 report (owner, given in the round-2 prompt, 2026-11-16), in substance, each cited "of
  `[DOC r34]`":
  - Decision 1 (a): round 1's 1,300 counted lines accepted.
  - Decision 2 (a): the "summarised" and "translated" catastrophic checks kept as built (@v1 definitions in code).
  - Decision 3 (a): the model name already in `[DOC r32]` is left as written; no correction entry.
  - Decision 4 (a): CLAUDE.md §7's "Backend checks" moves to CLAUDE_V3 §4.2 at the next kickoff, not in this round.
- Built in round 2 (S-04 STATUS "round 2 of 3, In progress"):
  - Tests first: with tests/unit/test_eval_report.py and tests/integration/test_eval_runner.py in place and no round-2
    code, pytest failed both at collection ("No module named 'evals.report'", "No module named 'evals.run'"). Then one
    integration test failed on its own synthetic data: a supervisor named "Sentinel Supervisor Delta" lost the word
    "Supervisor", which is a label word in flags.py's list, as the reference side means it to; the name was changed in
    the test (the rule stands: a name word equal to a label word goes, which ds@v1's counts of r33 showed only for
    ranks). All 15 pass after the change.
  - evals/runner.py (332 lines): the setups (D-31 as Q4 (a) of `[DOC r33]` amends it: metadata Sonnet low, medium
    and high and Opus low and medium; abstract both at low, medium and high; the arm, Sonnet at medium with
    `between_tools`), `prepare` (each item's reference and photos by role through S-09's `normalize_image_async`,
    once), `smoke_plan` (every metadata setup on the title page and cover and on the title page alone, every abstract
    setup and the arm where pages exist: 61 calls on items 04, 06, 11 and 15), `ordered` (a seeded shuffle, §3.4),
    `item_run_costs` and `plan_costs` (the visual tokens sent plus the S-11 smoke's measured text tokens, at the
    assumed output per call, and at `max_tokens`), `plan_id` (a digest of the seed, the order, the prices' date, the
    references' and the sent images' SHA-256), `extraction_for`, `verdict` (§3.4's accounting by each call's last
    code), and `execute`, which runs the item-runs one at a time through `ExtractionService`, starts none whose worst
    case (two attempts at the cap) could pass the cap, aborts on a billing, quota or configuration 4xx, repeats an
    item-run once after an infrastructure outcome, and prints one line per execution without a value.
  - evals/records.py (144 lines; split from runner.py for R-31): `execution_facts` and `photo_facts` (the
    committed record: outcomes, codes, flag names, each call's fingerprint part and attempts, ids by prefix and length;
    each photo's crop and the sent bytes' SHA-256).
  - evals/report.py (348 lines): `score_execution` (the record fields of an ok metadata component; the pages of an
    abstract component as one page-run, a page the model failed as an empty one), `summarize`, `beaten` (strictly
    better on every measure: for metadata on the title page and cover, the lenient and strict shares, critical errors,
    failures, p50 latency and cost per item-run; for the abstract grid, pooled accuracy, catastrophic page-runs,
    failures, the longest deletion run, p50 latency and cost per item-run; the arm beside the grid),
    `timeout_proposals` (the least-squares intercept of seconds against output tokens, plus `max_tokens` at the slowest
    measured seconds per token, plus 30 s†, up to a whole 10 s, per model and call kind).
  - evals/render.py (143 lines; split from report.py for R-31): `render`, the Markdown report: metadata (strict and
    lenient with their field-runs, critical errors, edits, lenient per field), abstract (pooled, lowest, longest
    deletion run, word recall, catastrophic page-runs by check, edits per Arabic page, keywords invented), outcomes
    (runs, repeats, retried calls, failures by code, p50 and p95 per call, output tokens per second, cost per item-run,
    tokens by type), failed or unscored item-runs named, the marks, the timeout proposals and the crops beside each
    item's scores.
  - evals/run.py (276 lines): the command. A dry run prints the plan, its expected cost, its ceiling and its id, calls
    nothing and never loads backend/.env; a paid run needs `--confirm` with the id the same seed's dry run printed,
    builds the client from the app's settings (the key loaded by the settings, R-11), writes eval/runs/<run_id>/'s
    run.json, scores.json and report.md (numbers only) and raw/'s results.jsonl and log.jsonl, each opened new, and
    prints the report. Every printed line and written file is searched for the key and anything shaped like an `sk-`
    key first; on a hit the run stops, nothing more is printed or written, exit code 3.
  - .gitignore: `eval/runs/*/raw/` (`git check-ignore` confirms raw/ ignored and run.json not). CLAUDE.md §7: the
    command, in place of the placeholder that named S-04.
  - AC-5 [integration, stub] (test_eval_runner.py, 10 tests; requests at the fake per scenario): the smoke plan is 61
    calls (40 metadata, 21 pages); a dry run, 0 requests, its lines naming the item-runs, the calls, the expected cost,
    the ceiling, the $10 cap and the exact paid command; a wrong `--confirm`, 0 requests, exit 2; a confirmed run, 61
    requests, the i-th the i-th item-run of the seed's order with its setup's model, effort, thinking and 16,000
    tokens and the item's image bytes for the role, the same for every setup; the records: run.json, scores.json and
    report.md hold no sentinel value and the request id only masked, raw/ holds them, no output holds the synthetic key;
    an answer holding a key-shaped text, exit 3, no run.json, no key-shaped text in raw/; the cap, 1 request then a
    stop, and 0 when the first item-run's worst case passes it; a billing 400, 1 request, `abort
    PROVIDER_QUOTA_EXHAUSTED`; an infrastructure outcome (500 twice), 3 requests, the repeat scored; twice, 4 requests.
  - AC-6 [unit] (test_eval_report.py, 5 tests): the summaries' counts and denominators, the marking (and a tie that
    marks nothing), the timeout proposal (3 s plus 0.01 s per token: 200 s), an execution scored on its reference, the
    report's sections and failed items named, and no sentinel value or request id in it.
  - Dry runs (no call): on a synthetic dataset, plan 3e524b44db79 for seed 20261116, 61 calls, $3.02 expected, $15.25
    ceiling; on ds@v1 (read only; no backend/.env loaded; this shell held no `ANTHROPIC_` and no `PROVIDER_` name), plan
    8007e461a780 for seed 20261116, 61 calls, $3.01 expected, $15.24 ceiling ($30.48 with every second attempt), item04's
    photos sent as the S-11 smoke sent them (1568 × 2374 at 4,760 visual tokens, and so on); eval/ unchanged.
  - Results: ruff "All checks passed!"; format "98 files already formatted"; mypy "Success: no issues found in 96
    source files"; pytest 1,155 passed (1,140 at r33); `uv lock --check` resolved 32 packages, no change; doc lint PASS
    (warnings: CLAUDE.md 20,149 bytes and CLAUDE_V3.md over the temporary budget, both allowed inside the step).
  - R-12 (reported, never a stop): code 1,246, tests 447, docs 183: round 2 in full 1,876 lines, counted alike
    (no V2 port at a quarter, no verbatim move), against the plan's about 1,450.
- Round 3 prepared, not run (the paid smoke, R-19): before it the owner (1) makes §3.4's Console check: the promotional
  credit left and workspace library-tool-dev's spend-limit headroom each at least twice the expected cost (about
  $6.02; S-37 later needs about $75 of each), the run ending before the credit expires on 2026-12-06 (UTC), and the new
  key's expiry read in the Console, reported as a date alone and more than 14 days away (I-39: still unrecorded); (2)
  keeps PROVIDER_API_KEY in backend/.env, which Claude Code never reads (R-11), with no `ANTHROPIC_` name in the shell
  that runs it; (3) may look at the crops first with `-m evals.image_check` (eval/local/, gitignored); (4) runs the dry
  run, `.venv/bin/python -X warn_default_encoding -m evals.run --seed 20261116`, which should print plan 8007e461a780
  while the photos, references, prices and code stay as they are. The smoke then sends 61 calls, one item-run at a
  time: 40 metadata calls (items 04, 06, 11 and 15; five setups; with the cover and without) and 21 page calls (the
  template-language page of 04, 06 and 11; six setups and the arm), 11 photos in all; expected about $3.01, ceiling
  $15.24 ($30.48 with every allowed second attempt), the $10 cap stopping it first; time unverified: about 15 to 25
  minutes if calls run as the S-11 smoke's did (5 to 10 s at effort low) and longer at medium and high; it writes
  eval/runs/s04-smoke-<UTC time>/ (run.json, scores.json, report.md, committed in round 3) and raw/ (results.jsonl,
  log.jsonl, gitignored). The prices are re-read on Anthropic's pricing page that day (A.3).
- Corrected in place (CLAUDE.md §5 item 7, not Done): the S-04 spec's Report (the marking's measures as built),
  Timeout (the 30 s margin), Open for proposal's Modules (records.py and render.py; the contact sheet through
  `-m evals.image_check`) and Touches (round 2's modules); the STATUS, round 2 of 3, with round 1's Later evidence.
- Current-truth updates (item 10): §3.5 (the run records), §4.2 and §4.14 (the files); CLAUDE.md §7 (the command).
- IDs changed: CLAUDE.md header, §7. CLAUDE_V3: header; §3.5; §4.2; §4.14; §9 S-04 (corrected; STATUS). This file:
  this entry. State changes: none (S-04 stays In progress).
- Checked and left unchanged: settings.toml (the cap, the grids and the cost assumptions are the pre-registered plan's,
  in evals/runner.py, not tunables of the app; settings.toml is outside S-04's Touches); libtool/ (no change); the
  S-37 outline (it takes S-04's runner as built); I-39 (its next action already names S-04's Console check).
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 155,032 bytes and 1,330 lines, over the temporary 145 KB budget and under
  the 160 KB limit inside the step (it warns); CLAUDE.md 20,149 bytes and 122 lines, over its 20,000-byte
  limit inside the step (it warns; decision 4 (a) moves "Backend checks" at the next kickoff); CLAUDE_V3_HISTORY.md
  4,716 lines, frozen; this file 1,696 lines.

## [DOC r35] 2026-11-16 — S-04 build, round 3 of 3: owner decisions 1–4, the Console check; the paid smoke; S-04 In review for AC-9

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-04-feasibility-spike at 6ce92f5 (round 2's commit, pushed),
  equal to its origin branch and to Draft PR #29's head, clean but for the gitignored backend/.env; docs at r34, as this
  session wrote them (6ce92f5's numstat equals round 2's: .gitignore 3, CLAUDE.md 6, CLAUDE_V3.md 62, this file 115 and
  the seven new modules and tests); `git fetch`: `origin/v3` still f6892ad, so no merged step to record and nothing to
  archive; S-04 stays In progress until this round's end. No new step begins, so item 12 only reports sizes:
  CLAUDE_V3.md 155,032 bytes at r34 (over the temporary 145 KB budget, under the temporary 160 KB limit) and CLAUDE.md
  20,149 bytes (over its 20,000-byte limit; decision 4 (a) of `[DOC r34]` moves "Backend checks" at the next kickoff),
  both allowed inside the step (they warn).
- Read for this round: CLAUDE.md, CLAUDE_V3.md (to its END line) and this file at r34, as this session wrote them,
  committed unchanged as 6ce92f5; CLAUDE_V3_HISTORY.md unchanged since d5f94ad (frozen; read in full in the spec round);
  re-read for this round: the S-04 spec and STATUS, §3.4, §4.6, §7's I-39 and owner queue, and the round's code.
- Later evidence for round 2 (owner, 2026-11-16), appended to the STATUS: CI green on backend-linux and backend-windows
  for round 2's commit 6ce92f5 on Draft PR #29.
- Owner decisions on the round-2 report (owner, given in the round-3 prompt, 2026-11-16), in substance, each cited "of
  `[DOC r35]`":
  - Decision 1 (a): round 2's 1,876 counted lines accepted.
  - Decision 2 (a): the strict marking rule kept (a setup is marked only when another of its component is strictly
    better on every measure).
  - Decision 3 (a): seed 20261116 for the paid smoke.
  - Decision 4 (a): Claude Code runs the paid command after the owner's checklist.
- The §3.4 Console check (owner, 2026-11-16): the organization's credit $99.85 left (promotional, applying to the API,
  expiring 2026-12-06 UTC); spend this month $0.16 of a $90 limit that resets 2026-12-01; the key in workspace
  library-tool-dev, created 2026-11-08, expires 2026-12-31, more than 14 days after this run and after S-37's window.
  Recorded in I-39, with the note that the key must be renewed before 2026-12-31. Twice the expected cost, about $6.02,
  sits well inside both the credit and the limit's headroom.
- The prices re-read on 2026-11-16 at https://platform.claude.com/docs/en/about-claude/pricing (A.3): Claude Sonnet 5.5
  $2 / $2.50 / $4 / $0.10 / $10 and Claude Opus 5.5 $4 / $5 / $8 / $0.20 / $20 per million tokens (input / 5-minute and
  1-hour cache writes / cache hits / output), `inference_geo: "us"` at 1.1x: unchanged from settings.toml's table
  (verified 2026-11-07), so the table and the plan id stand.
- The dry run (no call; this shell held no `ANTHROPIC_` and no `PROVIDER_` name; backend/.env not loaded):
  `.venv/bin/python -X warn_default_encoding -m evals.run --seed 20261116` printed plan 8007e461a780, as `[DOC r34]`
  expected: 61 item-runs and 61 calls (40 metadata, 21 abstract pages), the 11 photos as before, $3.01 expected,
  $15.24 ceiling ($30.48 with every allowed second attempt), the $10 run cap.
- The paid smoke (R-19; decision 4 (a)), once, by Claude Code on the owner's Mac after the owner's checklist:
  `.venv/bin/python -X warn_default_encoding -m evals.run --seed 20261116 --confirm 8007e461a780`, its shell without an
  `ANTHROPIC_` name, the key loaded by the app's settings from backend/.env, which Claude Code did not read (R-11). Run
  s04-smoke-20261116T064411Z, 06:44:11 to 06:49:14 UTC (about 5 minutes, 284 s in item-runs; `[DOC r34]` guessed 15
  to 25 minutes), exit code 0: 61 executions, 61 calls, 61 attempts, each ok at its first attempt with `end_turn` and
  the requested model returned; no retry, repeat, abort or stop; service tier standard, inference geo global, no cache
  tokens; anthropic 2.3.0; spent 1,836,738 micro-USD ($1.8367) against $3.01 expected (the output below the plan's
  assumption), the cap's worst-case check never binding.
- Key and values (R-10, R-11): the run's key search passed on every printed line and written file (no exit 3); no
  `sk-`-shaped text in any file; the committed run.json, scores.json and report.md checked against every string of 4
  or more characters among raw/results.jsonl's values (66): the only matches are identifiers (setup and thinking-mode
  names, the stop reason, the service tier and geo, call labels), SHA-256s and one English page header that is the
  generic word the report uses as a heading; request and workspace ids only masked (prefix and length); raw/ and
  eval/local/ ignored (`git check-ignore`).
- Results (indicative: ds@v1 with its defects flagged, one run, n = 4 items; D-31: no gate, no model choice; the
  report: eval/runs/s04-smoke-20261116T064411Z/report.md):
  - Metadata (field_strict@v1, field_lenient@v1; 27 field-runs per setup and variant): all ten setup-variants alike:
    strict 21/27 (78%), lenient 23/27 (85%), 0 critical, 33 edits; lenient per field title 4/4, author 3/4,
    supervisors 3/3, year 3/4, college 3/4, department 3/4, language 4/4; no wrong-digit year, no invented value. Each
    item's composed values were the same in every setup and variant (raw title parts and printed-date forms varied
    without changing one). The misses, the same in all ten: item04's author (lenient, 1 edit) and its title and year
    (strict only, 1 edit each); item15's college (16 edits), department (11) and year (3), lenient; item06's
    supervisors reported only (Q8 (a)). Whether they are reading errors or ds@v1 reference conventions (§3.1, I-05)
    is the owner's check by eye (AC-9); no reference changed (I-05).
  - Abstract (abstract_acc@v1, longest_deletion_run@v1, word_recall@v1; 3 page-runs per setup: item04's Arabic page,
    item06's and item11's English pages): all six setups and the arm alike: pooled 99.1%, lowest 98.1%, longest
    deletion run 1 word, word recall 98.3%, 0 catastrophic, 31 edits per Arabic page, 0 keywords invented; per page
    98.15% (item04: 31 edits over 1,672 reference characters, word recall 95.2%), 99.34% (item06: 10 over 1,511) and
    99.64% (item11: 9 over 2,490).
  - Outcomes, latency, speed and cost (p50 / p95 per call; output tokens per second; cost per item-run, one call or
    one page): metadata on the title page alone, Sonnet 2.6–2.9 / 2.8–3.3 s, 64–67, $0.0169–0.0170; Opus 3.2–3.3 /
    3.6–4.3 s, 54–55, $0.0341; with the cover, Sonnet 3.7–4.1 / 4.2–5.4 s, 46–49, $0.0264; Opus 4.4 / 4.5–5.3 s,
    41–43, $0.0530–0.0531; pages, Sonnet 4.5–5.6 / 7.9–8.7 s, 136–149, $0.0207; Opus 7.0–7.3 / 9.3–9.4 s, 104–109,
    $0.0413; the arm 6.5 / 8.4 s, 117, $0.0207. Tokens per call: 7,529 in on the title page alone, 12,282 with the
    cover, 149 to 298 out; pages 6,206 to 6,207 in, 481 to 1,243 out; about the same at every effort, so effort
    changed nothing measurable on these items.
  - Marked: none (every comparison ties on accuracy; decision 2 (a)'s strict rule). The arm scored as the grid, with
    Sonnet medium adaptive's output (2,474 against 2,477 tokens over three pages) and a p50 of 6.5 s against 5.3 s:
    adaptive thinking added no time here, so by decision 11's rule the arm does not join S-37 (the owner's call at
    AC-9).
  - Timeout (§4.6: the intercept plus 16,000 tokens at the slowest measured seconds per token plus 30 s†, up to a whole
    10 s): Opus metadata 250 s (16 attempts; 3.3 s; 0.01344 s per token), Opus page 130 s (9; 2.7 s; 0.00603), Sonnet
    metadata 280 s (24; 3.3 s; 0.01528), Sonnet page 150 s (12; 2.2 s; 0.00701); extrapolated from outputs of at most
    1,243 tokens, the metadata slopes from outputs of 149 to 298 tokens; 450 s† stays until S-37's spec round (Q14 (a)).
  - Crops (D-33; the contact sheet eval/local/contact_sheet.html, written by `-m evals.image_check`, gitignored: 48
    photos, all within its checks): item04's three photos cut at the top and bottom (kept 0.852, 0.932, 0.768),
    item06's too (0.82, 0.826, 0.893), item11's title page and page at the top (0.973, 0.952) and its cover at the top,
    right and bottom (0.82), item15's title page uncut and its cover at the top (0.968); every photo sent at 4,730 to
    4,784 visual tokens. No pattern in one run: the most cut page (item04's, 0.768) scored lowest, and the uncut title
    page (item15's) had the most misses; the owner judges by eye.
- AC-9, the owner's: the report, the crops on the contact sheet and the misses by eye in raw/results.jsonl
  (gitignored); then the approval of S-37 with the setups to drop, or not; then the PR's review.
- Results of the checks: ruff "All checks passed!"; format "98 files already formatted"; mypy "Success: no issues
  found in 96 source files"; pytest 1,155 passed; `uv lock --check` resolved 32 packages, no change; doc lint PASS
  (warnings: CLAUDE.md 20,149 bytes and CLAUDE_V3.md over the temporary budget, both allowed inside the step).
- R-12 (reported, never a stop): round 3 160 lines, the docs alone (no code; eval/runs/'s three files excluded),
  against the plan's about 400.
- Corrected in place (CLAUDE.md §5 item 7, not Done): the S-04 STATUS, round 3 of 3, In review, with round 2's Later
  evidence.
- Current-truth updates (item 10): §3.4 (the token use and cost per call measured), §4.6 (the smoke's timeout
  proposals); I-39 (the key's expiry); §7's owner queue.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.4; §4.6; §6 (S-04); §7 owner queue and I-39; §9 S-04 (STATUS).
  This file: this entry. State changes: S-04 In progress → In review (round 3 of 3, 2026-11-16; AC-9 the owner's);
  I-39 updated (the key's expiry, 2026-12-31, and its renewal before then).
- Checked and left unchanged: D-31 (the grids as run); the S-37 outline (it takes S-04's report, the setups not
  dropped and the timeout proposal); I-22 (its next action names S-04 and S-37; S-37's numbers update it);
  settings.toml (450 s† stays until S-37's spec round, Q14 (a)); CLAUDE.md §7 (the command as run); libtool/ and
  backend/evals/ (no change in round 3).
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 156,023 bytes and 1,337 lines, over the temporary 145 KB budget and under
  the 160 KB limit inside the step (it warns); CLAUDE.md 20,149 bytes and 122 lines, over its 20,000-byte
  limit inside the step (it warns; decision 4 (a) of `[DOC r34]` moves "Backend checks" at the next kickoff);
  CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 1,805 lines.

## [S-04 RECORD] 2026-11-16 — archived verbatim from CLAUDE_V3 §9 at the S-37 spec kickoff (r36)

### S-04 — Indicative evaluation: pipeline, smoke, report
Type: measure · Phase: P1 · Branch: v3-step-04-feasibility-spike · Depends on: S-02, S-03, S-09, S-10, S-11, S-36 ·
Decision output: none (D-31: no model decision; the owner's smoke approval opens S-37; Q1–Q15 of `[DOC r32]`,
answered in `[DOC r33]`)

Goal: one runner in `backend/evals/`, shared with S-12's harness, sends four dev items (04, 06, 11 and the book 15)
through the S-11 service and the S-10 adapter for every D-31 setup, scores them on ds@v1 with the §3.2 scorers (tashkeel never
counted) and reports, per setup and component, accuracy with ds@v1's defects flagged, outcomes, latency, output speed
and cost; with the report and the crops the owner approves S-37, dropping only setups clearly worse on every measure;
built in three rounds on this branch, the third paid (Q1 (a) of `[DOC r33]`).
Why now:
- Observed: the credit (I-39: $100.00 left at the owner's check of 2026-11-13, expiring 2026-12-06 UTC) funds S-04's
  smoke and, if it can, S-37 before it expires; S-09 to S-11 are Done and proved live (`[DOC r30]`: both models ok on
  item04 at effort low, 155,778 micro-USD).
- Observed (`[DOC r30]`, `[DOC r31]`): at effort low 231–266 output tokens per metadata call and about 1,236 per page,
  against §3.4's 1,500 and 3,000; 5–10 s per call against the 450 s† attempt timeout (§4.6); both models right on every
  item04 field, Opus copying the tashkeel that code now removes (owner, 2026-11-14).
- Observed (`[S-05 FINDINGS]` VC-18, VC-35, C4; §3.1; counts read at r32, R-10): ds@v1's references are one line per
  item and the whole page (header and keywords included), the template-language page alone on 01, 06, 08 and 09, both
  pages run together on 05 and 12; a rank in all 12 thesis supervisor references (two names in one text on 06 and 09),
  a rank or degree suffix in the author references of 05, 13 and 15; the year joined by a dash, not §2's " / ", a
  number on 05, 11 and 12, null on 07 (a defect) and on 14; no parallel title in any title reference; no keywords
  reference; no shadda in any abstract reference.
- Observed (owner, 2026-11-14): Sonnet at effort low did very well on both item04 calls; the owner wants it tested
  more before relying on it, so the abstract grid gains effort low (Q4 (a) of `[DOC r33]`).
- Plausible (unverified): token use at effort medium and high (the cost table's assumption); I-22 (no Sonnet number
  for Arabic pages; F22 of `[S-36 FINDINGS]` is Opus only).
Decided (binding: D-30 to D-34, I-41, R-10, R-19, R-21, R-22, R-24, §3.2, §3.4, §3.5, decisions 11, 15 and 18 to 23
of `[DOC r4]`, the tashkeel rule (c) of `[DOC r31]`, decision 3 (a) of `[DOC r32]`, Q1 to Q14 of `[DOC r33]`):
- Pipeline (R-22, R-24; I-41; K-81, K-82, K-173, MF-12): the runner lives in `backend/evals/`, never spike-only code;
  per item it builds `ItemImages` by role (inner.jpg the title page, cover.jpg the cover, the abstract pages by index;
  §2, NC-07) through S-09's `normalize_image_async` with the committed `[images]` settings, the crop on (D-33), once,
  so every setup reads the same images (decision 15; their SHA-256 recorded); a setup is an `ExtractionSettings` copy
  (model, effort, thinking, `max_tokens` 16,000 for both call types: decision 20) given to `ExtractionService`;
  metadata setups run `components=("metadata",)`, abstract setups `("abstract",)` with ds@v1's `language` passed in
  (the reviewer's-choice path, decision 2 of `[DOC r30]`); no warm-up (21), JSON only (22), no Batch API (D-32), no
  SDK import outside client.py.
- Grids (D-31, as Q4 (a) amends it; decision 18): metadata Sonnet at effort low, medium and high, Opus at low and
  medium; abstract Sonnet and Opus at low, medium and high; adaptive thinking; outside them the Sonnet abstract arm
  with `between_tools` at effort medium (Q5 (a)), which joins S-37 only if thinking clearly adds time and nothing
  else (decision 11).
- Smoke (the S-04 outline): 1 run on item04, item06, item11 (Q3 (a)) and item15, the book (Q2 (a)); the metadata
  comparison (owner, 2026-10-29): the title page alone against the title page plus the cover, for every metadata
  setup (Q6 (a)); 61 calls in all.
- Scoring (§3.2; R-21; K-75, K-77, K-78, MF-08): tests first, evals/abstract_metric.py's Layer 1 drops shadda like any
  other combining mark, its docstring and comments say so, and its two ported tests that pin shadda
  (test_layer1_strips_harakat_but_keeps_shadda, test_layer3_does_not_strip_article_or_shadda) are adapted and renamed
  to what they then pin, failing first; أ إ آ still fold to ا and ؤ ئ stay (decision 3 (a)); the metric versions stay
  @v1 (no number exists yet). field_strict@v1 is that L1 with whitespace collapsed (`normalize_basic` only trims,
  `[S-05 FINDINGS]` part B); field_lenient@v1 adds §3.2's folds (K-78); `supervisors` is its entries joined by "\n";
  abstract_acc@v1, longest_deletion_run@v1 and word_recall@v1 per page; tashkeel never counts, on either side.
- Report (§3.4, §3.5; K-79, K-84, K-85, K-91, MF-10, MF-11, M7): indicative, never a gate or a model choice: per setup
  and component the §3.2 metrics with n and denominators, critical errors, §3.4's catastrophic page-runs (counted, not
  gated), edits per Arabic page (M7), outcomes by code and retries, latency p50 and p95 per call, output tokens per
  second, cost per item and tokens by type; failed items named; it marks each setup that another setup of its
  component beats on every measure, strictly (as built: for metadata, on the title page and cover, the lenient and
  strict shares, critical errors, failures, p50 latency and cost per item-run; for the abstract grid, pooled
  accuracy, catastrophic page-runs, failures, the longest deletion run, p50 latency and cost per item-run; the arm
  beside the grid), and only the owner drops one (decision 23).
- Timeout (§4.6, D-34; decision 20; K-164, K-165, K-182, NC-09, MF-21): each attempt's duration and output tokens per
  model and call type; the report proposes the attempt timeout as the intercept of duration against output tokens plus
  `max_tokens` at the slowest measured speed plus a margin† (30 s; `[DOC r20]`); S-37's spec round proposes the settings
  change, made on the owner's approval (Q14 (a)).
- Crops (decision 15; D-33's trigger): the record holds each photo's crop box, sides cut and size sent; the owner sees
  them on a contact sheet in the gitignored eval/local/ before approving; the report says whether crop area or page
  size appears to change the reading.
- Accounting (§3.4): model-attributable outcomes count; infrastructure outcomes are reported and the item-run repeated
  once; any other 4xx aborts the run and nothing from it is scored.
- Paid run (R-19; §3.4; I-39): round 3 only, by hand on the Mac, never CI, after the owner's Console check (remaining
  credit and the workspace's spend-limit headroom each at least twice the expected cost; the run ending before
  2026-12-06 UTC; the key's expiry read, recorded and more than 14 days away); D-05 approved for the photos of items
  06, 15 and 11 (Q9 (a); item04's by decision 3 of `[DOC r30]`); the runner prints its plan, expected cost and
  ceiling, calls only on an explicit confirmation and stops issuing calls at the $10 run cap (Q10 (a)); the prices
  re-read that day (A.3).
- Data (R-10, R-11): eval/ is read only (I-05: references never edited); `eval/runs/<run_id>/` holds numbers, ids,
  fingerprints and SHA-256s (committed), values only in its gitignored `raw/` (a .gitignore line); nothing printed
  holds a value; output, log and files searched for the key as the S-11 smoke does; tests synthetic only.
- References (Q8 (a)), read only, before ds@v2: scored: the composed title, author, supervisors (the 10 one-supervisor
  theses and the books' null), year, college (not 01: a defect), department, language; reported only: title_parallel,
  the supervisors of 06 and 09, 07's year (a defect), 01's college, keywords (an output where the §3.1 survey shows no
  keywords counted as invented), the composed `abstract`. Reference side, scoring only (R-17), each rule counted per
  item: ranks, titles and degree suffixes removed from author and supervisor references by flags.py's word lists; the
  year reference composed by year.py's rule (a number read as its digits); the keywords label removed from the page
  references. Abstract: per page, the header, text and keywords joined (the S-04 outline) against the reference; 05
  and 12 per item, pages joined in index order (C4); an edit burden on ds@v1 (scored fields; the abstract as pages),
  never compared with edit_burden@v1 on ds@v2.
- Pages sent (Q7 (a)): the template-language pages, as a librarian uploads them (§2): 04, 06's English page and 11
  in the smoke; S-37's 14, of 01 to 12.
- Ledger (A.1): Decided: M7, MF-05 (indicative, before ds@v2), VC-19 (the files S-04 reads, SHA-256 recorded), K-35
  and VC-18 (empty semantics), K-38, K-40, K-53, K-175 (catastrophic pages reported), K-47, K-172, NC-35 (one run, no
  stability claim), K-48, K-49 (the cap holds thinking) and the rows cited above. Out of scope (home): K-89, NC-21
  (rescore, V2's helpers: S-12), M5, MF-06, K-71 to K-74 (references: S-12, I-05), K-80, K-86, K-87, K-224 (the V2
  baseline: S-12), MF-07, OD-30, K-44, M4 (S-15, I-06), K-36, K-37, K-43 (prompts: S-14), K-50, K-51, K-69, K-183
  (images: S-16), MF-09 (S-13), MF-14 (S-30).
Open for proposal:
- Modules (R-31): evals/{references, scoring, runner, report}.py, with records.py and render.py split off in round 2
  to keep each under 400 lines, and the command `-m evals.run` (CLAUDE.md §7);
  flags.py's word lists read through public names (no behaviour change); the order randomised with a recorded seed
  (§3.4); the contact sheet through evals/contact_sheet.py, as `-m evals.image_check` already writes it.
Out of scope (home): ds@v2, the manifest, rescore and the V2 baseline (S-12); the full run, spread and noise margin
  (S-37); gates, configurations and the model decision (S-15, I-06); prompts and schemas (S-14); image parameters
  (S-16, D-33); the attempt-timeout settings change (S-37's spec round, Q14 (a)); jobs, the attempt log and budgets
  (S-21, S-22).
Acceptance criteria:
- AC-1 [unit] (round 1) the shadda change: the two adapted tests fail on the current code, then pass; the other 30
  ported tests pass unchanged; a synthetic pair differing only in §2's tashkeel scores equal on every scorer; أ إ آ
  fold, ؤ ئ stay.
- AC-2 [unit] (round 1) the field scorers on synthetic cases: strict and lenient, each lenient fold, the list join,
  null truths (null or an empty list correct; a value where the truth is null invented), wrong-digit years, a label or
  rank in a value (through flags.py), edits per field.
- AC-3 [unit] (round 1) the page scorers: the joined page, abstract_acc@v1 through `abstract_cer_accuracy`, pooled as
  total edits over total reference characters, longest_deletion_run@v1 on a dropped line, word_recall@v1, and the
  catastrophic checks (empty, below 50%, a deletion run of 8 or more words, translated by script counts, looped by the
  repetition flag, summarised by length).
- AC-4 [unit] (round 1) the reference side (Q8): each rule on synthetic references, counted; scoring a tmp copy leaves
  its SHA-256s unchanged.
- AC-5 [integration, stub] (round 2) the runner on fake_api.py: each setup's request (model, effort, thinking,
  `max_tokens`), the same image bytes for every setup, the order from the seed, the dry-run plan and costs, no call
  without confirmation, the cap stop, a billing 400 aborting with nothing scored, an infrastructure outcome repeated
  once, the committed record without a value and raw/ with them, the key search; exactly the expected requests.
- AC-6 [unit] (round 2) the report from synthetic records: each Report item, the timeout proposal from (duration,
  output tokens) pairs, the marking of setups beaten on every measure, no value printed.
- AC-7 [eval, live] (round 3) the smoke, once, after the Console check: ds@v1, the metric names @v1, n, run id,
  date and seed; every call ok or typed; the report and the crops shown; the cost against the plan; prices re-read; no
  key in any output.
- AC-8 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines; pytest with
  `-X warn_default_encoding` green; `uv lock --check`, no new dependency; `git status --short` only Touches; the R-12
  count; doc lint PASS; [manual] the owner reports both CI jobs green.
- AC-9 [manual] (round 3) the owner reviews the report and the crops, then approves S-37 with the setups to drop, or not.
Evidence to show: the AC commands with output; the plan and costs before the run; the run's lines and total cost; the
  report; the R-12 count per round.
Rollback: revert the PR (evals code and tests, the shadda change, flags.py's names, the .gitignore line, the committed
  eval/runs/ files, docs); raw/ stays local for the owner; no data, database, dependency, settings or CI change.
Stop conditions: a premise false (a photo or reference missing, a component that cannot run alone); a new dependency,
  a CI change, a V2 import, or real data in a test, fixture, log, doc or committed run file (R-10, R-25, R-26); a
  provider call outside round 3's run, or before the Console check (R-19); a billing, quota or configuration
  4xx in the run (§3.4: abort and report); the run cap reached (stop and report); the key read, printed or logged by
  Claude Code (R-11); a change to libtool/ beyond flags.py's names or a bug fix with its failing test first (R-28); an
  edit to eval/ (I-05). R-12 and the doc sizes are never stop conditions.
Touches (expected): round 1: backend/evals/{references, scoring}.py (new), evals/abstract_metric.py (shadda),
  libtool/extraction/flags.py (public names), tests/unit/test_eval_{references, scoring}.py (new),
  test_abstract_metric.py (two tests), and for Q11 of `[DOC r33]` tools/check_docs.py, tests/unit/test_check_docs.py
  and CLAUDE.md §5 item 12 (the temporary limits); round 2: backend/evals/{runner, records, report, render, run}.py (new), .gitignore
  (`eval/runs/*/raw/`), tests/integration/test_eval_runner.py and tests/unit/test_eval_report.py (new), CLAUDE.md §7
  (the command); round 3: eval/runs/<run_id>/ (new, numbers only) and fixes with failing tests first; each round: the
  CLAUDE.md header, CLAUDE_V3.md (STATUS; current truth §3.2, §3.5, §4.2, §4.3, §4.14), the newest HISTORY file.
  Must not touch: the §4.2 V2 runtime, venv/, eval/item*/ (read only), data/, backend/.env, .github/,
  .claude/settings.json, settings.toml, libtool/ but flags.py's names, pyproject.toml's dependencies, uv.lock.
Pre-registration (A.3; fixed by Q1 to Q14 of `[DOC r33]`, before any run):
- Dataset: ds@v1 (eval/ at `v2-final`, §3.1's defects flagged), each image's and reference's SHA-256 recorded per run;
  items 04, 06, 11 and 15; S-37 takes all 15.
- Configurations and runs: the grids above (5 metadata setups, 6 abstract), the arm at medium, the comparison on
  every metadata setup, the template-language pages (3 in the smoke); 1 run of 61 calls.
- Order and seed: item × setup × variant randomised, the seed recorded; one item-setup at a time, its calls as the
  service runs them.
- Metrics and normalization: field_strict@v1, field_lenient@v1, abstract_acc@v1, longest_deletion_run@v1,
  word_recall@v1, the ds@v1 edit burden; L1 without shadda, with the alef fold; L2 on pages; Q8 (a)'s reference side.
- Pooling: no gate; per setup, lenient and strict over the scored metadata fields (the composed title, the derived
  language; keywords reported only) and the abstract pooled over page-runs; denominators field-runs and page-runs, n
  stated, failed items named; null truths as AC-2.
- Outcomes: §3.4's accounting (above). Noise margin and tie-break: none in one run (S-37 measures the spread); the
  report's marking only. Gate thresholds: none (indicative, D-31).
- Stop and abort: §3.4's other-4xx abort; the $10 run cap (Q10 (a)); a run that would end after 2026-12-06 UTC waits.
- Budget: expected about $3.02 (items 04, 06, 11 and 15, abstract low in); ceiling (every call to its cap, one
  attempt) $15.25, at most twice that with every allowed second attempt, under the $10 run cap; the Console check
  above.
- Prices: re-read 2026-11-15 on https://platform.claude.com/docs/en/about-claude/pricing (Sonnet 5.5 $2 / $10, Opus 5.5
  $4 / $20 per million input / output tokens, as settings.toml's table of 2026-11-07); re-read on the day of the run.
- Reported, not gated: everything under Report.
Rounds (R-12; Q1 (a) of `[DOC r33]`): three, each a session: 1, the scorers, the reference side and Q11's temporary
  lint limits (about 1,500 lines with the docs);
  2, the runner and the report on the fake API (about 1,450); 3, the paid smoke, the report and In review (about 400,
  eval/runs/ artifacts excluded); calibrated on S-09 to S-11's actuals (1.1 to 1.9 times their estimates); rounds 1
  and 2 over R-12's about 600; a Draft PR after round 1; CI green each round; each round's count reported, never a
  stop. Credit: with the answers at the round-1 kickoff and a round every one to two days, the smoke runs by about
  2026-11-21, leaving S-37 about two weeks before 2026-12-06.
STATUS · written 2026-11-16 on v3-step-04-feasibility-spike · round 3 of 3, In review, awaiting the owner's AC-9 review
Merged: PR #29 · ad62cb3 · 2026-11-16
Result: the paid smoke ran once, 61 of 61 calls ok, $1.8367; on its four items the setups of each component scored alike, Sonnet at half Opus's cost and faster; none marked
Evidence: - [unit] r1: test_abstract_metric.py 32, test_eval_scoring.py 36, test_eval_references.py 40, test_check_docs.py
  20; r2: test_eval_report.py 5 (AC-6) · [integration, stub] r2: test_eval_runner.py 10 (AC-5); each new test failing
  first · [eval, live] r3 (AC-7): ds@v1, n = 4 items, 61 calls, run s04-smoke-20261116T064411Z, 2026-11-16, seed
  20261116: per metadata setup-variant field_lenient@v1 23/27, field_strict@v1 21/27, 0 critical; per abstract setup
  abstract_acc@v1 99.1% pooled (3 page-runs), longest_deletion_run@v1 1, word_recall@v1 98.3%, 0 catastrophic; $1.8367 of
  $3.01 expected; prices re-read; key search passed · [static] AC-8 each round, pytest 1,155, doc lint PASS · R-12 r1 1,300, r2 1,876, r3 160
Not verified: AC-9 (the owner's review of the report, the crops and the misses by eye); CI on round 3 (the owner reports it)
Deviations from spec: r1: Q11's lint change; escapes rewritten (as `[DOC r28]`) · r2: evals/records.py and
  evals/render.py split off (R-31); the contact sheet left to `-m evals.image_check`, which writes it already · r3: none
Scope proof: `git diff --name-only HEAD` and the untracked files → the Touches and the three docs; untouched: libtool/,
  eval/ but eval/runs/<run_id>/, settings.toml, the V2 runtime, data/, .github/, backend/.env, pyproject.toml, uv.lock
Current-truth updates: §3.2, §3.4, §3.5, §4.2, §4.6, §4.14; D-31; §6; I-39     Rules/decisions: D-31 amended (Q4 (a))     Follow-ups: S-39 added
Later evidence (r34, 2026-11-16): CI green on backend-linux and backend-windows for round 1's commit b779ac7 on Draft
  PR #29 (owner, 2026-11-15); its message was first pushed by mistake as the PR body (ad0914a) and corrected by the
  owner with an amend and a force-with-lease push, the code unchanged
Later evidence (r35, 2026-11-16): CI green on backend-linux and backend-windows for round 2's commit 6ce92f5 on Draft
  PR #29 (owner, 2026-11-16)
Later evidence (r36, 2026-11-16): CI green on backend-linux and backend-windows for round 3's commit 81e7568 on PR #29
  (owner, 2026-11-16); AC-9 (owner, 2026-11-16; `[DOC r36]`): the owner read the report and checked the misses against
  the photos: every metadata miss of the smoke is a ds@v1 reference defect, not a model error; S-37 approved with every
  setup kept and without the `between_tools` arm (AC-9 decisions (a) and (b) of `[DOC r36]`)

## [DOC r36] 2026-11-16 — S-37 spec round: kickoff (S-04 Done and archived; compaction); AC-9 and its decisions; D-05; the S-37 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-37-full-indicative-run at ad62cb3, equal to `origin/v3` and
  to its origin branch, clean, docs at r35. `git fetch`: S-04's PR #29 is merged into `v3` as a merge commit (ad62cb3,
  2026-11-16 10:35 +0300, "Merge pull request #29 from MB-1424/v3-step-04-feasibility-spike"; parents f6892ad, the
  previous `v3` tip, and 81e7568, round 3's commit, whose tree it equals); no step is In progress or In review on
  another branch.
- State changes: S-04 In review → Done (Merged: PR #29 · ad62cb3 · 2026-11-16); S-37 Proposed → Planned (this spec
  round; the §9 spec replaces its §6 outline); header Now S-37 (Planned), Next S-12 (the lowest-# Proposed or Planned
  step that is not an owner step, as AC-9 decision (c) below orders it).
- S-04's STATUS before the move: the Merged line filled; "Later evidence (r36, 2026-11-16): ..." appended (A.2) with the
  prompt's two facts, CI green on backend-linux and backend-windows for round 3's commit 81e7568 on PR #29 (owner,
  2026-11-16) and AC-9 (below); and its Result line's continuation joined onto it, no word changed, so the STATUS keeps
  A.2's 15 counted lines: lint item 4 counts them once a step is Done, and S-04's STATUS held 16 at ad62cb3, unchecked
  while it was In review (Q9 proposes an I-row).
- Archival (item 9): `[S-04 RECORD]` (202 lines with its heading, 20,201 bytes, SHA-256
  cc907ebcc6710117613c790d715155d4e150fa95aaca4ee43b9169eb2f5dd6d9) moved verbatim, just above this entry; it equals
  §9 lines 1051–1247 at ad62cb3 but for the three kickoff edits above (a diff shows those lines only).
- Read for this round, as the prompt asked: CLAUDE.md, CLAUDE_V3.md to its END line and this file, in full, by this
  session; the frozen CLAUDE_V3_HISTORY.md (4,716 lines) in full: lines 1522–1862 (`[D-30]` to `[D-34]`,
  `[I-41 CLOSED]`, `[DOC r4]`) and the ledger rows homed to S-04, §3 and S-15 by this session, the rest by three
  read-only subagents (1–1521; 1863–3031; 3032–4716), each quoting every passage on S-37's topics. None conflicts with
  this round: the tensions they named are superseded by later records (decisions a, c and d of `[DOC r3]` by the owner's
  decisions of `[DOC r4]`; "450 s† until S-04" of `[S-05 FINDINGS]` C2 by Q14 (a) of `[DOC r33]`; K-89's runner by
  `[S-04 RECORD]`; MF-06's and OD-16's repair-first by D-31's indicative runs and MF-05) or are gaps the spec fills (a
  reference-defect class beside §3.4's accounting; 05's and 12's pages joined, C4).
- Compaction (item 12): after item 9, CLAUDE_V3.md held 136,399 bytes, under the temporary 145 KB budget and 160 KB
  limit (Q11 of `[DOC r33]`), so no block of it moved; CLAUDE.md held 20,149 bytes, over its 20,000-byte limit. Moved
  verbatim (decision 4 (a) of `[DOC r34]`): CLAUDE.md §7's "Backend checks" (2 lines, 201 bytes, SHA-256
  8999fd0e895293563922a4c8bcf58fa86fe952ee7ed936fd150dfedc85138ed3, not a rule) into CLAUDE_V3 §4.2 after the backend
  setup, byte-equal; §7's pointer names it, two lines. No other block needed to move. Sizes at the kickoff's end:
  CLAUDE.md 20,149 → 19,995 bytes (122 → 121 lines); CLAUDE_V3.md 156,023 → 136,621 bytes (1,337 → 1,141 lines). The
  kickoff lint (`--base ad62cb3`) passed on size, failing only items 1 and 3 until this entry and S-37's state.
- AC-9 (owner, 2026-11-16), in substance, cited "AC-9 of `[DOC r36]`":
  - The owner read the S-04 report and checked the misses against the photos.
  - item15 is an ordinary library book, not a thesis: it prints no college and no department. The model's nulls are
    right; ds@v1's college and department references for item15 are defects.
  - item04's title page prints the author's name with a space inside a compound name (the prompt quoted the printed
    form; not recorded here, R-10; Q10); the model's value is right, and ds@v1's reference without the space is a
    defect (field-contract@v1: names space for space).
  - So every metadata miss of the smoke is a reference defect, not a model error: all join I-05's ds@v2 list, and S-37
    scores them as reference defects (reported only, counted), never as model errors.
- The read-only check the prompt asked for (this session, 2026-11-16; viewing copies of the two title pages in the
  session's scratchpad, deleted; eval/ unchanged; R-10: yes or no and kinds only): item15's title page prints a year:
  yes. Its year miss is a reference defect too: every setup-variant composed the same year, with the reference's digits
  and calendar markers; the reference puts a space between each year's digits and its marker, which the title page
  does not print (two of the three strict edits and the whole lenient miss), and writes the Hijri marker without the
  tatweel form printed (the third strict edit, which field_lenient@v1 folds). The same check of item04's two
  strict-only misses agrees with AC-9: its title reference holds a colon between the main title and the subtitle that
  the title page does not print (the subtitle on its own line: one space, Q3 of `[DOC r28]`), and its year reference
  writes the Hijri marker without the printed tatweel form.
- AC-9 decisions (owner, 2026-11-16; delegated to the planning chat, which checked them against the pre-registered
  rules), in substance, cited "AC-9 decision (a), (b) or (c) of `[DOC r36]`":
  - (a) No setup is dropped before S-37: every setup tied on every measure.
  - (b) The `between_tools` arm does not join S-37 (decision 11 of `[DOC r4]`: it joins only if adaptive thinking
    clearly adds time and nothing else; in the smoke the arm was slower with identical output).
  - (c) S-37 runs next, before S-12, so the full run uses the credit before it expires on 2026-12-06 UTC; S-12 follows.
- D-05 (owner, 2026-11-16): sending the photos of all 15 eval items to Anthropic for S-37 is approved (items 04, 06, 11
  and 15 were approved earlier: decision 3 of `[DOC r30]`; Q9 (a) of `[DOC r33]`). Checked against D-05's record: its
  basis names thesis photos while the dev set holds three books, and five abstract pages print an ID-like number in
  their header (01 to 04 and 10, the survey of `[DOC r27]`), the kind of content D-05's revisit trigger names; the
  approval came with that survey on record; flagged in the report.
- Thinking (the prompt's point 3; the smoke's committed run.json and gitignored raw/results.jsonl, numbers only, R-10):
  the records keep each attempt's four usage counts and neither a thinking count nor a block's type (the adapter counts
  text blocks alone: provider/classify.py, types.py's `Usage`), so thinking is inferred, not read. Output tokens
  (thinking included, §4.5) were the same at every effort on 18 of the 22 groups of one item's same call (item, call,
  variant, model), all four exceptions on item04, and the same on Sonnet and Opus wherever both made the call (06's,
  11's and 15's metadata: 191, 156 and 149 on both variants; 06's and 11's pages: 482 and 758). Item04's differences
  follow the visible output: over its ten metadata executions the parsed parts' JSON (446 to 492 characters) and the
  output tokens (231 to 298) rise together, in the same order, and its pages hold 1,872 to 1,876 characters for 1,236
  to 1,243 tokens. The `between_tools` arm, which has no up-front thinking, used 1,236 tokens on item04's page against
  adaptive medium's 1,237 at the same visible length, and one token less on 06's and 11's (2,474 against 2,477 over the
  three pages). So adaptive thinking did not engage measurably on any of the 61 calls, at any effort, on either model:
  low, medium and high gave the same outputs at the same cost. Anthropic's steering page (read 2026-11-16) says why:
  effort is soft guidance and Claude decides per request whether to think ("`low`: Claude minimizes thinking. Skips
  thinking for simple tasks where speed matters most"; "`medium`: ... Might skip thinking for simple queries"; "No
  level guarantees a thinking block on every request"); it names the direct measures, the presence of thinking blocks
  and `usage.output_tokens_details.thinking_tokens`, neither of which the adapter keeps. S-37 reports output tokens by
  effort, and with Q2 (a) reads both.
- The S-37 spec (§9), drafted from its §6 outline (removed, not Done: 11 lines, 1,204 bytes, SHA-256
  11fd6ac4691ca86dcebecd3a15669488aa1b8e76f7310aad8a85036a1b2216ee; git keeps it), `[S-04 RECORD]`, D-31, §3.4, §0's
  spec-round rules, AC-9 and its decisions and the prompt's points; the ledger rows (none names S-37; decision 14 of
  `[DOC r4]` split it from S-04's evaluation, so both HISTORY files were searched for "S-04", "S-37", "§3.2", "§3.4",
  "§3.5" and "evals", with the subagents' quotes), each cited under Decided or Out of scope: K-35, K-38, K-40, K-47,
  K-48, K-49, K-53, K-73, K-75, K-76, K-77, K-78, K-79, K-81, K-82, K-84, K-85, K-91, K-164, K-165, K-172, K-173, K-175,
  K-182, M4, M5, M7, MF-05, MF-07, MF-08, MF-10, MF-11, MF-12, MF-21, NC-09, NC-20, NC-35, PM-04, VC-18, VC-19 and
  VC-35 (C4); out of scope with their homes K-36, K-37, K-43, K-44, K-50, K-51, K-69, K-71, K-72, K-74, K-80, K-86,
  K-87, K-89, K-121, K-183, K-224, MF-06, MF-09, MF-14, NC-21, NQ-05, OD-13, OD-16 and OD-30. Read-only checks for it
  (counts only, R-10): the 15 items' references and photos (a cover on all 15; 14 template-language pages, 6 Arabic of
  12,283 reference characters and 8 English of 13,598); the code it builds on (evals/{runner, run, report, references}.py,
  settings.toml's `[provider]`, the tests that pin 450, 920 and 950 s). The R-12 estimates are calibrated on S-04's
  actuals.
- The budget (the spec's A.3), from the smoke's measured calls at the prices re-read below; S-37: 15 items, 3 runs, 5
  metadata setups on two variants, 6 abstract setups on the 14 pages, 702 calls in 666 item-runs:

  | Estimate | Metadata, title page alone (a run) | Metadata with the cover (a run) | Abstract pages (a run) | 3 runs |
  |---|---|---|---|---|
  | Expected (output: metadata 200; a page by its reference's length, 0.74 tokens a character in Arabic, 0.31 in English) | $1.79 | $2.79 | $2.76 | $22.02 (Sonnet $8.65, Opus $13.37) |
  | At the smoke's highest outputs (metadata 300; every page 1,250) | $1.90 | $2.89 | $3.14 | $23.79 |
  | Ceiling (every call at its 16,000-token cap, one attempt) | $7.88 Sonnet + $10.50 Opus | $8.31 + $11.07 | $7.24 + $14.48 | $178.45 ($356.91 with every second attempt) |

  The worst item-run (Opus on two pages, two attempts each at the cap) costs $1.38; the run takes about an hour at the
  smoke's latencies (unverified). Against the dates: the credit, about $98 after the smoke (owner, 2026-11-16),
  expires 2026-12-06 UTC; November's spend, about $2.00, leaves about $78 of the workspace's $80 and $88 of the
  organization's $90 (§4.6) until both reset on 2026-12-01; the key expires 2026-12-31. S-37 at about $22, under a $40
  cap (Q5), fits in November or from 2026-12-01 to 2026-12-05; a run that cannot end before 2026-12-06 waits for a
  next credit, whose amount and dates are unverified (I-39).
- External facts verified (pages read 2026-11-16): https://platform.claude.com/docs/en/about-claude/pricing : Claude
  Sonnet 5.5 $2 / $2.50 (5-minute write) / $4 (1-hour write) / $0.10 / $10 and Claude Opus 5.5 $4 / $5 / $8 / $0.20 /
  $20 per million tokens, unchanged from settings.toml's table (verified 2026-11-07); these models' 1M context at
  standard prices; `inference_geo: "us"` at 1.1x and "global" at standard prices; the Batch API at 50 percent (not
  used, D-32). https://platform.claude.com/docs/en/build-with-claude/thinking-steering-and-cost (served for
  .../build-with-claude/adaptive-thinking): the effort levels and the quotes above; thinking billed as output tokens,
  the same whatever `display`, `display: "omitted"` returning an empty `thinking` field;
  `usage.output_tokens_details.thinking_tokens` "is always less than or equal to `output_tokens`", which "remains the
  inclusive, authoritative total used for billing". Unverified, marked where used: the credit left and November's
  spend (the owner's Console, 2026-11-16, less the smoke's $1.8367); the workspace's limit, $80 in §4.6 (S-03), while
  the check of 2026-11-16 read "a $90 limit"; S-37's duration; whether the API returns `output_tokens_details` for
  these models (Q2 (a) records it if so).
- Owner questions raised in the report, not applied (the round-1 kickoff records the answers in the S-37 spec):
  - Q1 Rounds (R-12): (a) two: round 1 builds everything on the fake API (about 1,200 lines with the docs), round 2
    makes the paid run, writes the report and sets In review (about 300) (recommended: the paid run uses code CI has
    passed); (b) one: build and paid run in one session, a day sooner, paying on code no CI run has checked; (c) three:
    round 1 split at the statistics (about 700 and 600), one to two days later.
  - Q2 The thinking count: (a) the adapter reads `usage.output_tokens_details.thinking_tokens` (none when absent) and
    counts thinking and redacted-thinking blocks, never their content; the attempt record, its log line and the run
    records keep both; the report gives them per setup and effort (libtool/provider/{types, classify, adapter}.py and
    evals/records.py, tests first, about 120 lines; S-22's attempt log can reuse it) (recommended: the steering page
    names these as the way to see whether thinking triggers); (b) no libtool/ change: the report infers thinking from
    output tokens by effort and states the limit.
  - Q3 The attempt timeout (§4.6, D-34; Q14 (a) of `[DOC r33]`): (a) `attempt_timeout_s` 280 s for every call, the
    largest of S-04's four proposals (Sonnet's metadata call), so the call deadline becomes 580 s and the job deadline
    610 s, both derived; settings.toml's value and comment and the tests that pin 450, 920 and 950 change in round 1,
    before the paid run; S-37's report proposes again from 702 calls, and S-15 recalibrates with the production cap
    (recommended: the owner's rule on measured numbers, every proposal under it); (b) 450 s† kept for S-37, its report
    proposing from longer outputs and the change waiting for the owner then; (c) one value per call kind (metadata 280
    s, pages 150 s): a settings key per kind and the adapter taking it per call, about 150 more lines in libtool/.
  - Q4 Marking over three runs (decision 23 of `[DOC r4]`; decision 2 (a) of `[DOC r35]`): (a) a setup is marked when
    another of its component (for metadata, within the same variant) is strictly better on every S-04 measure and
    lower in mean ds@v1 edit burden by more than §3.4's noise margin, setups within every margin of each other listed
    as ties (recommended: "clearly worse" then
    means beyond the run-to-run noise as well as on every measure); (b) S-04's strict rule unchanged, on the pooled
    numbers of the three runs, no margin; (c) the margin on every measure with a spread (edit burden, p50 latency),
    cost compared as it is.
  - Q5 The run cap: (a) $40, about 1.8 times the expected $22 and within the twice-the-expected the Console check
    confirms (recommended); (b) $30, about 1.4 times: longer outputs could stop the run before its end, its repeats
    uneven; (c) $50, which needs the Console check to confirm $50 of credit and of headroom.
  - Q6 The seed: (a) 20261116, pre-registered now (recommended); (b) another, named before round 2.
  - Q7 The paid command: (a) Claude Code runs it after the owner's checklist, as decision 4 (a) of `[DOC r35]` did for
    the smoke (recommended); (b) the owner runs it in the terminal and reports the summary.
  - Q8 What the report gives S-14 and S-15: (a) the marks, the ties and the cover comparison; the owner records under
    D-31's rule which setups go on and whether the metadata call takes the cover (recommended); (b) also a proposed
    smaller grid drawn from the ties (for example one effort per model where effort changes nothing), which would
    amend D-31's "only setups clearly worse on every measure are dropped" and is the owner's alone.
  - Q9 A proposed I-row (debt, L): lint item 4 counts a STATUS's 15 lines only once its step is Done, so a STATUS over
    A.2's limit passes every round of its step and fails the next kickoff (S-04's held 16 at ad62cb3; this kickoff
    joined one line): (a) added, its next action S-39's spec round, which changes the lint (recommended); (b) dismissed.
  - Q10 AC-9's item04 note: R-10 keeps real thesis content out of the docs, so this entry records the substance (a
    space printed inside a compound name) without the printed form the prompt quoted: (a) kept so (recommended); (b)
    the printed form recorded, as an explicit owner exception to R-10.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-37 outline, replaced by the §9 spec.
- Current-truth updates (item 10): CLAUDE_V3 §3.1 (AC-9's defects), §3.4 (the arm, AC-9 decision (b)), §4.2 (the
  backend checks moved); §7 owner queue and I-05; CLAUDE.md §7 (the pointer).
- IDs changed: CLAUDE.md header, §7. CLAUDE_V3: header; §3.1; §3.4; §4.2; §6 rows S-04 and S-37, the S-37 outline
  (removed); §7 owner queue, I-05; §9 S-04 (archived), S-37 (spec added). This file: `[S-04 RECORD]` and this entry.
  State changes: S-04 In review → Done; S-37 Proposed → Planned; D-05 stays Accepted (the approval is within it).
- Checked and left unchanged: D-31's row (the grids stand; AC-9 decision (a) drops none); D-05's row; §4.5
  (`between_tools` only where its arm qualifies; it did not); §4.6 (450 s† until Q3 is answered); I-22 (its next action
  names S-37); I-39 (its next action names the Console check before every paid run; S-37's spec carries the credit);
  settings.toml (Q3); the S-12, S-14 and S-15 outlines; CLAUDE.md's rules.
- Dismissed: none (the readers' tensions above are superseded or filled by the spec, not open).
- Documentation domains: platform.claude.com
- Size at the end: CLAUDE_V3.md 154,494 bytes and 1,320 lines, over the temporary 145 KB budget and under the 160 KB
  limit through this round's own text (the S-37 spec, 18,363 bytes), which item 12 allows inside the step (the lint
  warns), keeping 133,529 bytes from ad62cb3; CLAUDE.md 19,995 bytes and 121 lines, keeping 19,651;
  CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 2,185 lines.

## [DOC r37] 2026-11-16 — S-37 build, round 1 of 2: owner answers Q1–Q10; the full plan, the statistics, the thinking count, the timeout; round 2 prepared

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-37-full-indicative-run at d205206 (the spec round's commit,
  pushed), equal to its origin branch, clean but for the gitignored backend/.env; docs at r36, as this session wrote
  them (d205206's numstat equals the spec round's: CLAUDE.md +3/−4, CLAUDE_V3.md +201/−218, this file +380/−0; sizes
  19,995 and 154,494 bytes, this file 2,185 lines); `git fetch`: `origin/v3` still ad62cb3, so no merged step to
  record and nothing to archive. S-37 Planned → In progress (definition of ready, A.1: S-04 Done; Q1–Q10 answered
  below; every AC tagged; rollback and stop conditions filled in; the ledger rows cited). No new step begins, so item
  12 only reports sizes: CLAUDE_V3.md 154,494 bytes at r36, over the temporary 145 KB budget and under the 160 KB limit
  (it warns); CLAUDE.md 19,995 bytes.
- Read for this round: CLAUDE.md, CLAUDE_V3.md (to its END line) and this file at r36, as this session wrote them after
  reading r35 in full in the spec round, committed unchanged as d205206; CLAUDE_V3_HISTORY.md unchanged since d5f94ad
  (frozen; read in full in the spec round by this session and three read-only subagents, `[DOC r36]`); re-read for this
  round: the S-37 spec, §3.4, §3.5, §4.5, §4.6, D-34, §7, and the code the round builds on (evals/{runner, run, report,
  render, records, references, scoring}.py, provider/{types, classify, adapter}.py, settings.toml and their tests).
- Owner answers to Q1–Q10 of `[DOC r36]` (owner, 2026-11-16), in substance, each cited "of `[DOC r37]`":
  - Q1 (a): two rounds; round 1 on the fake API, round 2 the paid run and the report, on code CI has passed.
  - Q2 (a): read `usage.output_tokens_details.thinking_tokens` when present and count thinking and redacted-thinking
    blocks (never their content) in provider/{types, classify, adapter}.py and evals/records.py, with tests first;
    kept in each attempt's record and log line.
  - Q3 (a): `attempt_timeout_s` 280 for every call, set in round 1 before the paid run (deadlines derived); the tests
    that pin the committed value changed first; S-37's report re-proposes it from all calls.
  - Q4 (a): a setup is marked when another setup of its component (for metadata, within the same variant) is strictly
    better on every S-04 measure and lower in edit burden by more than the noise margin; setups within every margin of
    each other listed as ties.
  - Q5 (a): a $40 run cap.
  - Q6 (a): seed 20261116.
  - Q7 (a): Claude Code runs the paid command after the owner's checklist.
  - Q8 (a): the report gives the marks, the ties and the cover comparison; the owner records which setups go on and
    whether the metadata call takes the cover.
  - Q9 (a): the I-row for lint item 4's gap (a STATUS's line count checked only once its step is Done) added, next
    action at S-39's spec round: I-55.
  - Q10 (a): item04's note keeps the substance without the printed form; `[DOC r36]` stands as written.
- Applied in place (CLAUDE.md §5 item 7; S-37 is not Done): the S-37 spec's decision line, Decided's header, Marking
  (Q4), Thinking (Q2), Report (Q8), Timeout (Q3), Paid run (Q1, Q5, Q7), Open for proposal (Q2's modules), AC-5, AC-6,
  Stop conditions and Touches (Q2's and Q3's files, §4.6 and D-34's row), the pre-registration (Q4, Q5, Q6) and Rounds
  (Q1); §7 I-55 (added, Q9) and the owner queue.
- Built in round 1 (S-37 STATUS "round 1 of 2, In progress"):
  - Tests first: with the new and changed tests in place and no code changed, pytest stopped at 4 modules failing at
    collection (test_eval_references.py: "cannot import name 'REFERENCE_DEFECTS'"; test_eval_stats.py and
    test_eval_report.py: "No module named 'evals.stats'"; test_eval_runner.py: "cannot import name 'run_plan'") and,
    the provider's tests alone, "13 failed, 244 passed": test_the_committed_deadlines and two boundary cases (280.5 and
    296.1 s, which 450 s still allowed) in test_provider_policy.py, test_committed_provider_table_loads, the 7 envelope
    cases of test_provider_classify.py, and test_provider_adapter.py's log-line test (its two new fields) and its new
    thinking test. test_provider_faults.py's deadline scenario, moved to 560 s of the 580 s call deadline, passed
    before and after: an adaptation, since no second attempt fits in either. All pass after the change.
  - Q3 (a): settings.toml's `attempt_timeout_s` 280.0 and its comment (call deadline 580 s, job deadline 610 s,
    derived); no code change.
  - Q2 (a): provider/types.py's `Usage.thinking_tokens` and `Envelope.thinking_blocks` (defaults None and 0, so every
    caller stays as it was); classify.py's `read_envelope` counts the thinking and redacted-thinking blocks by type and
    reads `usage.output_tokens_details.thinking_tokens` through the same check as the other counts, an absent or
    unreadable value None, never a reason to doubt the message; adapter.py's `Attempt.thinking_blocks` and two log
    fields, `thinking_tokens` and `thinking_blocks` (S-38's redaction keeps names ending in `_tokens`); evals/records.py
    keeps both on each attempt, and each execution's run.
  - evals/references.py: `REFERENCE_DEFECTS`, the ten ds@v1 defects each with its kind, never a value (S-04's four and
    AC-9's six), from which `REPORTED_ONLY` is derived.
  - evals/runner.py: `ItemRun.repeat`; `full_plan` (666 item-runs, 702 calls on ds@v1), which refuses an item without
    its title page or cover, the metadata comparison's premise; `PlanKind` with `SMOKE` and `FULL` (all 15 items, 3
    runs, the $40 cap); `plan_id` names each item-run's run only in a plan of several runs, so the smoke's id stays
    S-04's (a test pins the old form); the expected output per call from the smoke's measured highest (metadata 300, a
    page 1,250) in place of S-04's assumptions, which moves the smoke's printed expected cost, never its id; the
    progress line names the run.
  - evals/report.py: `ExecutionScore.repeat` and `burden` (a scored execution's ds@v1 edit burden: the scored fields'
    edits and the pages' edits; a metadata call the model failed counts every scored field typed by hand, as a failed
    page scores as an empty page-run; None when §3.4 does not score it, B2); `CallStat`'s effort and thinking counts;
    `strictly_better`, S-04's strict comparison made public for Q4 (a).
  - evals/stats.py (new, 340 lines; pure but `stability`, which compares an item's repeats in memory and keeps
    counts): `paired` (§3.4's noise margin), `item_burdens`, `setup_margins` (for metadata within each variant),
    `cover_margins`, `marks` (Q4 (a)), `tie_groups` (each largest set whose every pair ties), `per_run`, `stability`,
    `abstract_spread`, `thinking`, `defects` and `build`.
  - evals/render.py: the title from the record's step and plan kind; with S-37's statistics the sections Runs,
    Stability, Noise margins and ties, Cover comparison, Thinking by effort and Reference defects, and Q4 (a)'s rule in
    Marked; S-04's report otherwise unchanged.
  - evals/run.py: `run_plan(settings, kind, ...)`, with `smoke` its S-04 wrapper; `--plan smoke|full` (smoke by
    default, so S-04's command is unchanged); the run id `s37-full-<UTC time>`; run.json's `plan_kind`, `runs` and each
    plan entry's run; the statistics and Q4 (a)'s marks for a plan of several runs. CLAUDE.md §7: `--plan full`.
  - Results: ruff "All checks passed!"; format "100 files already formatted"; mypy "Success: no issues found in 98
    source files"; pytest 1,183 passed (1,155 at r35; 28 new: stats 12, runner 5, report 3, classifier 7, adapter 1);
    `uv lock --check` (backend/.tools/uv 0.13.5) "Resolved 32 packages", no change; modules ≤ 400 lines (report.py
    383, runner.py 368, stats.py 340, run.py 328); doc lint PASS.
  - Dry runs (no call; no backend/.env loaded; this shell held no `ANTHROPIC_` and no `PROVIDER_` name): on a synthetic
    15-item dataset, plan 69c5e32ded37 for seed 20261116: 666 item-runs, 702 calls (450 metadata, 252 pages), $16.27
    expected, $170.93 ceiling ($341.87 with every second attempt), the $40 cap; on ds@v1 (read only; eval/ unchanged),
    `.venv/bin/python -X warn_default_encoding -m evals.run --plan full --seed 20261116` printed plan 66c24979dc3e: the
    same counts, 44 photos (15 title pages, 15 covers, 14 pages; 39 cut, 5 whole; 4,698 to 4,784 visual tokens),
    $23.77 expected, $178.44 ceiling ($356.87), the $40 cap; about 35 s, the photos' normalization.
  - R-12 (reported, never a stop): code 752 (stats.py 340), tests 578 (test_eval_stats.py 258), docs 248: round 1 in
    full 1,578 lines, counted alike (no V2 port at a quarter, no verbatim move), against the spec's about 1,200.
- Round 2 prepared, not run (the paid run, R-19; Q1 (a), Q7 (a)): CI green on round 1's commit first; then the owner (1)
  makes §3.4's Console check: the promotional credit left, and workspace library-tool-dev's own monthly spend limit
  and its headroom (not only the organization's $90), each at least twice the expected cost, about $48; the run ending
  before the credit expires on 2026-12-06 (UTC); the key's expiry (2026-12-31) more than 14 days after the run; (2)
  keeps PROVIDER_API_KEY in backend/.env, which Claude Code never reads (R-11), with no `ANTHROPIC_` name in the shell
  that runs it; (3) may rerun the dry run, which should print plan 66c24979dc3e while the photos, references, prices
  and code stay as they are. Claude Code then runs `.venv/bin/python -X warn_default_encoding -m evals.run --plan full
  --seed 20261116 --confirm 66c24979dc3e`: 702 calls, one item-run at a time, about an hour at the smoke's latencies
  (unverified); it writes eval/runs/s37-full-<UTC time>/ (run.json, scores.json and report.md, committed in round 2)
  and raw/ (results.jsonl and log.jsonl, gitignored). The prices are re-read on Anthropic's pricing page that day.
- Owner questions raised in the report, not applied (round 2's kickoff records the answers):
  - B1 Marking with counts at zero: S-04's strict comparison, which Q4 (a) keeps, reads an equal count (failures,
    critical errors, catastrophic page-runs) as not better, so on a clean run neither of two setups can mark the
    other, whatever the margin: (a) kept as decided, the ties and margins carrying the evidence (recommended: it is
    D-31's "clearly worse on every measure" read literally); (b) a count "no worse", the other measures strictly
    better, an amendment of D-31's rule.
  - B2 A metadata call the model failed, in the burden: (a) every scored field typed by hand, as built (recommended:
    §3.2's edit burden counts what the librarian types, and a failed page already scores empty); (b) left out of its
    item's mean.
- Corrected in place (CLAUDE.md §5 item 7, not Done): the S-37 spec (above); the STATUS, round 1 of 2.
- Current-truth updates (item 10): §3.5 (each record's runs, thinking counts and burdens), §4.2 (the files), §4.5 (the
  thinking count the attempt log keeps), §4.6 (280 s), §4.14 (the tests), D-34's values (580 s and 610 s); §7 I-55 and
  the owner queue; CLAUDE.md §7 (the command).
- IDs changed: CLAUDE.md header, §7. CLAUDE_V3: header; §3.5; §4.2; §4.5; §4.6; §4.14; §5 D-34 (its values); §6 S-37;
  §7 owner queue, I-55 (added); §9 S-37 (corrected; STATUS). This file: this entry. State changes: S-37 Planned → In
  progress; I-55 opened (Q9 (a)); D-34 stays Accepted, its rule unchanged and the values it states updated.
- Checked and left unchanged: §4.8 (`provider_calls`' columns are S-22's to set; the counts are there for it); the
  prompts; libtool/ beyond the provider's three files; D-31 (no setup dropped); the S-12, S-14 and S-15 outlines.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 158,517 bytes and 1,352 lines, over the temporary 145 KB budget and under the 160 KB
  limit inside the step (it warns); CLAUDE.md 20,062 bytes and 121 lines, over its 20,000-byte limit through §7's
  full-run command, allowed inside the step (it warns; the next kickoff resolves it, CLAUDE.md §5 item 12);
  CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 2,307 lines.

## [DOC r38] 2026-11-17 — S-37 build, round 2 of 2: owner answers B1 and B2, the Console check; the paid full run; S-37 In review for AC-9

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-37-full-indicative-run at aa0a6a9 (round 1's commit, pushed),
  equal to its origin branch and to Draft PR #30's head (`git ls-remote`: refs/pull/30/head), clean but for the
  gitignored backend/.env; docs at r37, as this session wrote them (aa0a6a9's numstat equals round 1's: CLAUDE.md
  +4/−4, CLAUDE_V3.md +75/−43, this file +122/−0, and the code and tests of `[DOC r37]`); `git fetch`: `origin/v3`
  still ad62cb3, so no merged step to record and nothing to archive; S-37 stays In progress until this round's end. No
  new step begins, so item 12 only reports sizes: CLAUDE_V3.md 158,517 bytes at r37 (over the temporary 145 KB budget,
  under the 160 KB limit) and CLAUDE.md 20,062 bytes (over its 20,000-byte limit), both allowed inside the step (they
  warn). Dated 2026-11-17, the day of the run and of this session (the shell's date, UTC and +03); the owner's answers
  keep their date, 2026-11-16.
- Read for this round: CLAUDE.md and CLAUDE_V3.md (to its END line) at r37; this file at r37 as this session wrote it,
  committed unchanged as aa0a6a9, with `[DOC r35]` (the S-04 smoke, the precedent) and `[DOC r37]` re-read;
  CLAUDE_V3_HISTORY.md unchanged since 3f0b96d (frozen; read in full in the spec round, `[DOC r36]`); re-read for this
  round: the S-37 spec and STATUS, §3.4, §3.5, §4.6, D-31, D-34, §7, A.2 and A.3, and the code the run uses
  (evals/run.py's paid path, report.py's timeout proposals, the loop rule in libtool/extraction/flags.py).
- Later evidence for round 1 (owner, 2026-11-16), on the STATUS: CI green on backend-linux and backend-windows for
  round 1's commit aa0a6a9 on Draft PR #30 (the number from `git ls-remote`'s refs/pull/30/head).
- Owner answers to B1 and B2 of `[DOC r37]` and on round 1's count (owner, 2026-11-16), in substance, each cited "of
  `[DOC r38]`":
  - B1 (a): the strict comparison kept as decided (an equal count is not better); on a clean run "Marked: none" is
    expected, and the ties and margins carry the evidence.
  - B2 (a): a metadata call the model failed counts every scored field as typed by hand in the edit burden, as built.
  - Round 1's 1,578 counted lines accepted.
- The §3.4 Console check (owner, 2026-11-16): the organization's credit about $98, above twice the expected cost (about
  $48); workspace library-tool-dev's spend-limit headroom above $48 (the owner's confirmation; the exact figure not
  given); `env | grep -c '^ANTHROPIC'` printed 0; the key expires 2026-12-31; the run ends before 2026-12-06 UTC.
  Recorded in I-39.
- The prices re-read on 2026-11-17 at https://platform.claude.com/docs/en/about-claude/pricing (A.3): Claude Sonnet 5.5
  $2 / $2.50 / $4 / $0.10 / $10 and Claude Opus 5.5 $4 / $5 / $8 / $0.20 / $20 per million tokens (input / 5-minute and
  1-hour cache writes / cache hits / output); `inference_geo: "us"` at 1.1x, "global" at standard prices; no
  long-context tier for either (the full 1M window at standard prices): unchanged from settings.toml's table (verified
  2026-11-07), so the table and the plan id stand.
- The dry run (no call; this shell held no `ANTHROPIC_` and no `PROVIDER_` name; backend/.env not loaded, run.py's dry
  path): `.venv/bin/python -X warn_default_encoding -m evals.run --plan full --seed 20261116` printed plan 66c24979dc3e,
  as `[DOC r37]` expected: 666 item-runs, 702 calls (450 metadata, 252 pages), the 44 photos as before, $23.77
  expected, $178.44 ceiling ($356.87 with every allowed second attempt), the $40 run cap; 45 s.
- The paid run (R-19; Q7 (a) of `[DOC r37]`), once, by Claude Code on the owner's Mac after the owner's checklist:
  `.venv/bin/python -X warn_default_encoding -m evals.run --plan full --seed 20261116 --confirm 66c24979dc3e`, under
  macOS's `caffeinate -i` (so idle sleep cannot pause it), its shell without an `ANTHROPIC_` name, the key loaded by the
  app's settings from backend/.env, which Claude Code did not read (R-11). Run s37-full-20261117T054335Z, 05:43:35 to
  06:40:20 UTC (56 min 44 s; 3,134 s in item-runs, the longest 14.1 s), exit code 0: 666 executions (450 metadata, 216
  abstract), all scored; 702 calls and 702 attempts, each ok at its first attempt (HTTP 200, `end_turn`, the requested
  model returned); no retry, repeat, abort or stop; service tier standard, inference geo global, no cache tokens;
  anthropic 2.3.0; spent 21,857,834 micro-USD ($21.8578: Sonnet $8.5601, Opus $13.2978) against $23.77 expected, the
  cap's worst-case check never binding. Outcomes: metadata 450 ok; pages 234 ok and 18 suspect (OUTPUT_SUSPECT:
  item10's page in every abstract setup and run, below).
- Key and values (R-10, R-11): the run's key search passed on every printed line and written file (no exit 3); no
  `sk-`-shaped text in any file of the run folder, raw/ included, or in the printed lines; the committed run.json,
  scores.json and report.md hold no Arabic letter and were checked against every string of 4 or more characters among
  raw/results.jsonl's values (1,011): the only matches are identifiers (setup, model, effort and thinking-mode names,
  the prompt and schema names, the stop reason, the service tier and geo, the flag, code and role names, the call
  labels "abstract page 0" and "abstract page 1"), SHA-256s and digits inside the scores' floats; request and
  workspace ids only masked (prefix and length); raw/ ignored (`git check-ignore`).
- Results (indicative: ds@v1 with its defects flagged, 3 runs, n = 15 items; D-31: no gate, no model choice; the report:
  eval/runs/s37-full-20261117T054335Z/report.md):
  - Metadata (field_strict@v1, field_lenient@v1; 285 field-runs per setup and variant, 95 per run): all ten
    setup-variants strict 237/285 (83%) and lenient 261/285 (92%) but Sonnet low with the cover, lenient 263/285 (two
    of its runs right on item13's title); 3 critical errors each, all item13's year (wrong digits in all 30 of its
    metadata item-runs); no invented value; burden 558 to 571 edits on the title page alone, 447 to 503 with the cover.
    The eight misses, the same in every setup and variant (edits per field-run of the reference's characters): item03
    author 1 of 30; item05 department 25 of 17; item07 college 16 of 16 and department 32 of 32 on the title page alone
    (null: its title page prints neither), 11 and 14 with the cover; item09 title 48 of 118; item10 title 14 of 46;
    item13 title 27 to 33 of 47 and year 15 of 27. Whether each is a reading error or a ds@v1 reference convention is
    the owner's check by eye (AC-9; I-05); no reference changed.
  - Abstract (abstract_acc@v1, longest_deletion_run@v1, word_recall@v1; 36 page-runs per setup over the 12 items with
    pages, 05's and 12's two pages joined): all six setups pooled 98.7%, lowest 94.6%, longest deletion run 6 words,
    word recall 97.0 to 97.1%, 33 to 34 edits per Arabic page, no keywords invented, 3 catastrophic page-runs each (all
    looped: item10's). Per page over its 18 page-runs: item08 94.6% (the same 97 edits of 1,802 in all 18, with the
    deletion run of 6), item03 96.1% (53 to 81 edits of 2,039), item04 98.15%, item10 98.1% (49 to 52 of 2,615), the
    other eight 98.98 to 99.92%.
  - Item10's loop flag: the rule (settings.toml's `repeat_words` 8 and `repeat_times` 3: a run of 8 words found 3 times
    on one page) flags item10's page in all 18 page-runs, each output 336 words with one 8-word run 6 times and a
    13-word run 3 times; ds@v1's own reference for that page trips the same rule (an 8-word run 6 times, a 13-word run
    3 times), as does item04's (an 8-word run 3 times), whose outputs are not flagged: the page prints a repeated
    sentence, so the flag is a false positive here, not a model loop (C3 below).
  - Stability: every metadata field of every setup-variant agrees across an item's three runs on at least 14 of the 15
    items; abstract_acc@v1's widest per-item range 0.1 to 1.4% by setup (Sonnet high the widest), its mean 0.0 to 0.1%.
  - Outcomes, latency, speed and cost (p50 / p95 per call; output tokens per second; cost per call): metadata on the
    title page alone, Sonnet 2.5 / 2.9 to 3.1 s, 73 to 74, $0.0169; Opus 3.3 to 3.4 / 4.4 to 6.2 s, 57 to 59, $0.0342;
    with the cover, Sonnet 3.2 to 3.3 / 3.8 to 3.9 s, 60 to 61, $0.0265; Opus 3.6 to 3.7 / 4.3 to 5.5 s, 54 to 55,
    $0.0533; pages, Sonnet 5.7 to 6.8 / 9.7 to 10.5 s, 139 to 152, $0.0215; Opus 7.1 to 7.5 / 13.0 to 13.7 s, 114 to
    118, $0.0430. Tokens per call: 7,472 to 7,552 in on the title page alone, 12,203 to 12,343 with the cover, 121 to
    772 out; pages 6,151 to 6,231 in, 182 to 1,845 out.
  - Thinking (Q2 (a) of `[DOC r37]`): the API returned `usage.output_tokens_details.thinking_tokens` on all 702 calls;
    it was above 0 on 13, exactly the 13 with a thinking block (none redacted): Opus medium on 9 of its 90 metadata
    calls (2,827 tokens, at most 579 in one; its outputs 121 to 772 against 121 to 298 at low) and Opus high on 4 of its
    42 pages (751 tokens, at most 216); the other 689 calls, every Sonnet call at every effort among them, 0. The
    accuracy was the same with it and without it.
  - Marked: none (Q4 (a) of `[DOC r37]`; B1 (a)). Every pair of setups ties within its noise margin: the abstract's 15
    pairs (burdens 27.1 to 28.1 per item, margins 1.4 to 2.0), the title page alone's 10 (12.4 to 12.7; margins 0.6)
    and the cover's 10 (9.9 to 11.2; margins 0.5 to 2.5): one tie group per component and variant, holding every setup.
  - The cover comparison: each setup's burden lower with the cover by 1.3 to 2.5 characters per item, within each
    margin (3.1 to 3.5: ties); the difference is item07's college and department (48 characters on the title page
    alone, 25 with the cover) and, for Sonnet low, item13's title twice; no field worse with the cover; the cover costs
    $0.0096 more per call on Sonnet and $0.0191 on Opus (about +56%), and 0.2 to 0.8 s at p50.
  - Reference defects (reported only, never pooled): 30 field-runs each, none equal to ds@v1 strictly; item04's title
    and year equal leniently in all 30 (the lenient folds), the other eight in none, as AC-9 of `[DOC r36]` found.
  - Timeout (§4.6's method over all 702 calls; Q3 (a) of `[DOC r37]`): Opus metadata 550 s (180 attempts; intercept
    2.0 s; 0.03231 s per token), Opus page 230 s (126; 2.5 s; 0.01218), Sonnet metadata 610 s (270; 2.1 s; 0.03602),
    Sonnet page 830 s (126; 3.2 s; 0.04922): the slowest per-call ratio, taken over 16,000 tokens, follows single
    latency spikes on short outputs (the slowest Sonnet metadata call took 9.7 s, their p95 at most 3.9 s), and 610 s
    and 830 s pass the 600 s limit for a request that is not streamed; the slowest attempt took 14.1 s against the
    280 s in force (C4 below).
  - Crops (D-33): the 44 photos as in the dry run (39 cut, 5 whole; 4,698 to 4,784 visual tokens), each beside its
    item's scores in the report; no pattern: the lowest page (item08's, kept 0.981) is barely cut and the most cut page
    (item04's, 0.768) scored 98.15%; the owner judges by eye (the contact sheet of `-m evals.image_check`).
- AC-9, the owner's: the report; the eight misses and the pages of item10, item08 and item03 by eye against the photos,
  the values printed only on the owner's terminal from raw/results.jsonl (gitignored); then the setups carried to S-14
  and S-15 and the cover's use (C1, C2), C3 and C4; then CI on round 2 and the merge.
- Results of the checks (AC-8, round 2): ruff "All checks passed!"; format "100 files already formatted"; mypy "Success:
  no issues found in 98 source files"; pytest 1,183 passed; `uv lock --check` (backend/.tools/uv 0.13.5) "Resolved 32
  packages", no change; doc lint PASS (warnings: CLAUDE.md over 20,000 bytes and CLAUDE_V3.md over the temporary
  160 KB limit, both allowed inside the step).
- R-12 (reported, never a stop): round 2 203 lines, the docs alone (CLAUDE.md 2, CLAUDE_V3.md 49, this file 152; no
  code; eval/runs/'s three files excluded), against the spec's about 300.
- Owner questions raised in the report, not applied (the next prompt records the answers):
  - C1 The setups carried to S-14 and S-15 (AC-9; Q8 (a) of `[DOC r37]`): (a) all eleven to S-15, as D-31 reads (none
    marked), S-14 iterating on one setup per model and component, each at medium, the grid's middle (recommended: effort
    changed nothing measurable on any item, so S-14 needs no grid, while S-15 with every setup costs about $17 at
    S-37's prices per call, the cover variant only); (b) one effort per model and component in S-15 too (about $7), an
    amendment of D-31's grids, whose indicative runs drop only setups clearly worse.
  - C2 The cover in the metadata call (AC-9): (a) taken whenever the item has one, as §4.4 sends it now, S-15 running
    that variant only (recommended: on these items it supplied what a title page lacks, item07's college and department,
    made no field worse and costs about one cent more per item on Sonnet, two on Opus); (b) the title page alone, the
    cover sent only in its place (§2), the cheaper; (c) both variants into S-15, doubling its metadata calls.
  - C3 Item10's loop flag: (a) a new I-row (bug, H): the loop rule flags a page that prints a repeated sentence, so in
    the app such a page would be suspect and never shown, and at S-15 every setup would count 3 looped page-runs where
    G-A allows none; next action S-14, with the flags' measured thresholds (decision 2 (a) of `[DOC r31]`), the rule's
    change tested first (R-28); blocks S-15 (recommended); (b) dismissed, ds@v2's adjudication to judge it.
  - C4 The attempt timeout (Q3 (a) of `[DOC r37]`): (a) 280 s kept until S-15 recalibrates it with the production cap,
    and a new I-row (debt, L) for the proposal method, whose slowest ratio follows latency spikes on short outputs
    (recommended: no call took over 14.1 s); (b) 600 s, the largest the settings accept (call deadline 1,220 s, job
    deadline 1,250 s).
- Corrected in place (CLAUDE.md §5 item 7, not Done): the S-37 STATUS, round 2 of 2, In review, with round 1's Later
  evidence.
- Current-truth updates (item 10): §3.4 (the token use and cost per call measured), §3.5 (the first full run's folder),
  §4.6 (the full run's timeout proposals; 280 s stays); I-22 (the indicative abstract numbers; its next action), I-39
  (the Console check and the spend); §7's owner queue.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.4; §3.5; §4.6; §6 (S-37); §7 owner queue, I-22, I-39; §9 S-37
  (STATUS). This file: this entry. State changes: S-37 In progress → In review (round 2 of 2, 2026-11-17; AC-9 the
  owner's).
- Checked and left unchanged: D-31 (nothing marked; the owner records the setups carried at AC-9); D-34 and
  settings.toml (280 s stays until C4's answer); §4.2 and §4.14 (no new module or test in round 2); CLAUDE.md §7 (the
  command as run); I-05 (a miss joins it only once the owner confirms it as a reference defect); the S-14 and S-15
  outlines; eval/item*/ (read only).
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 160,623 bytes and 1,361 lines, over the temporary 145 KB budget and, by 623 bytes, the
  temporary 160 KB limit inside the step (it warns; the next kickoff's archival of S-37's spec and STATUS brings it
  under, CLAUDE.md §5 items 9 and 12); CLAUDE.md 20,062 bytes and 121 lines, over its 20,000-byte limit inside the step
  (it warns; the next kickoff resolves it); CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 2,459 lines.

## [S-37 RECORD] 2026-11-17 — archived verbatim from CLAUDE_V3 §9 at the S-39 spec kickoff (r39)

### S-37 — Full indicative run on all 15 items; statistics; report
Type: measure · Phase: P1 · Branch: v3-step-37-full-indicative-run · Depends on: S-04 · Decision output: none (D-31: no
model decision; at AC-9 the owner records the setups carried to S-14 and S-15 and the cover's use; Q1–Q10 of
`[DOC r36]`, answered by the owner on 2026-11-16 and cited "of `[DOC r37]`")

Goal: S-04's runner, scorers and report run every D-31 setup and the metadata comparison 3 times on all 15 items of
ds@v1 through the S-11 service and the S-10 adapter, ds@v1's known defects reported only, and report per setup and
component the §3.2 metrics, the run-to-run spread with §3.4's noise margin, thinking, outcomes, latency and cost, so the
owner records the setups carried to S-14 and S-15 and whether the metadata call takes the cover; two rounds on this
branch, the second paid, ending before the credit expires on 2026-12-06 UTC.
Why now:
- Observed (`[S-04 RECORD]`, `[DOC r35]`; n = 4 items, one run): each component's setups scored alike (metadata strict
  21/27, lenient 23/27; abstract 99.1% pooled over 3 page-runs), none marked; Sonnet at about half Opus's cost and
  faster; 61 calls for $1.8367; attempt timeouts of 130 to 280 s proposed.
- Observed (AC-9 of `[DOC r36]`): every metadata miss of the smoke is a ds@v1 reference defect (04's author, title and
  year; 15's college, department and year), not a model error.
- Observed (`[DOC r36]`, the smoke's records, numbers only): output tokens followed the visible output alone at every
  effort on both models, and the arm without up-front thinking matched adaptive: no measurable thinking; the records
  keep no thinking count.
- Observed (I-39; the owner's Console check, `[DOC r35]`): about $98 of credit left after the smoke, expiring
  2026-12-06 UTC; the key expires 2026-12-31; ds@v2 waits for the owner's proofreading (I-05), so S-37 runs on ds@v1
  now and S-12 follows (AC-9 decision (c) of `[DOC r36]`).
- Plausible (unverified): the 11 items outside the smoke (longer Arabic pages, 05's and 12's two-page abstracts, the
  books 13 and 14, 07's college and department on its cover alone) separate effort, model or cover; thinking on
  harder pages at medium or high effort.
Decided (binding: D-05, D-30 to D-34, R-10, R-19, R-21, R-22, R-24, §3.2, §3.4, §3.5, `[S-04 RECORD]`'s Decided list as
built, decisions 11, 14, 15, 18 and 20 to 23 of `[DOC r4]` (19 cancelled, `[I-41 CLOSED]`), the tashkeel rule (c) of
`[DOC r31]`, Q4, Q6, Q7 and Q8 of `[DOC r33]`, decision 2 (a) of `[DOC r35]`, AC-9 and its decisions (a) to (c) of
`[DOC r36]`, Q1 to Q10 of `[DOC r37]`):
- Pipeline (R-22, R-24; I-41; K-81, K-82, K-173, MF-12): S-04's runner, scorers, records and report in `backend/evals/`,
  no new pipeline: the photos by role through S-09's `normalize_image_async` with the committed `[images]` settings,
  the crop on, once per item, so every setup reads the same bytes (decision 15; SHA-256 recorded); a setup an
  `ExtractionSettings` copy at `max_tokens` 16,000 (decision 20); abstract item-runs with ds@v1's `language` passed
  in; no warm-up, JSON only, no Batch API (D-32); the §4.5 request unchanged.
- Setups (D-31 as Q4 (a) of `[DOC r33]` amends it; AC-9 decisions (a) and (b)): both grids whole: metadata Sonnet at
  low, medium and high, Opus at low and medium; abstract Sonnet and Opus at low, medium and high; adaptive thinking;
  the `between_tools` arm not run.
- Plan (§3.4; the metadata comparison, owner, 2026-10-29): 15 items, 3 runs; every metadata setup on every item with
  the title page and cover and with the title page alone (all 15 have both photos); every abstract setup on the 14
  template-language pages of 01 to 12 (two on 05 and 12, none on 13 to 15; Q7 (a) of `[DOC r33]`): 666 item-runs and
  702 calls (450 metadata, 252 pages) in one random interleaved order over item × setup × variant × repeat from the
  recorded seed, each record keeping its repeat; one item-run at a time.
- Scoring (§3.2; K-35, K-38, K-40, K-75, K-76, K-77, K-78, MF-08, NC-20; C4 of `[S-05 FINDINGS]`, VC-35): S-04's
  scorers as built, at @v1: field_strict@v1, field_lenient@v1, abstract_acc@v1, longest_deletion_run@v1,
  word_recall@v1 and the ds@v1 edit burden (never edit_burden@v1, which needs ds@v2); tashkeel never counted; 05 and
  12 per item, their pages joined in index order; an empty abstract right on 13 to 15; §3.4's catastrophic page-runs
  counted, not gated.
- References (AC-9 of `[DOC r36]`; Q8 (a) of `[DOC r33]`; K-73, M5; I-05): ds@v1 read only, eval/ never written;
  S-04's reference side as built; reported only, never pooled, each field-run counted as a reference defect: S-04's
  four (01 college, 06 and 09 supervisors, 07 year) and AC-9's six (04 author, title and year; 15 college, department
  and year); keywords reported only (an output where none is printed counts as invented); any other miss is the
  model's until a person checks it against the photo (no reference repaired before ds@v2; S-15's adjudication).
- Statistics (§3.2, §3.4; K-47, K-172, M4, MF-07, NC-35): per setup and variant, each metric per run and over the 3
  runs, with n and denominators; stability as per-field agreement across an item's three repeats and the per-item
  range of abstract accuracy; per item the mean ds@v1 edit burden of its runs; for each pair of setups of a component
  (the 5 metadata setups within each variant, the 6 abstract setups) the paired per-item differences of that burden
  and §3.4's noise margin, max(2 × their standard error, 5% of the lower burden), over the 15 items (metadata) or the
  12 with pages; the metadata comparison as each setup's two variants on the same margin, with cost and latency.
- Marking (decision 23 of `[DOC r4]`; decision 2 (a) of `[DOC r35]`; Q4 (a) of `[DOC r37]`): a setup is marked when
  another setup of its component (for metadata, within the same variant) is strictly better on every S-04 measure and
  lower in mean edit burden by more than the margin; the setups within every margin of each other listed as ties; only
  the owner drops a setup.
- Thinking (`[DOC r36]`; Anthropic's steering page, read 2026-11-16; Q2 (a) of `[DOC r37]`): per setup and call kind,
  output tokens by effort, and each attempt's `usage.output_tokens_details.thinking_tokens` when present and its
  thinking and redacted-thinking blocks, counted, never their content, kept in its record and log line; the report
  says what the counts show, no more.
- Report (§3.4, §3.5; K-79, K-84, K-85, K-91, MF-10, MF-11, M7, PM-04): indicative, never a gate or a model choice
  (D-31; nothing adopted from it, R-21): S-04's sections, plus the spread, stability, margins, marks and ties, the
  cover comparison, thinking by effort, the reference-defect counts, the timeout proposals from all calls and the crops
  beside each item's scores (D-33's trigger); failed items named. For S-14 and S-15 it states, per component, the
  setups not marked and the ties among them, and per metadata setup whether the cover changed the edit burden beyond
  the margin, at what cost and latency (Q8 (a) of `[DOC r37]`); the owner records the setups carried and the cover's
  use (§6's P1 exit);
  the model is S-15's (D-31); I-22 gains the indicative abstract numbers.
- Timeout (§4.6, D-34; Q14 (a) of `[DOC r33]`; K-164, K-165, K-182, NC-09, MF-21): `attempt_timeout_s` 280 s for
  every call, the largest of S-04's proposals (Q3 (a) of `[DOC r37]`), set in round 1 before the paid run, the tests
  that pin the committed value changed first; the call deadline (580 s) and the job deadline (610 s) derived, never
  set; the report proposes it again from all calls; S-15 recalibrates with the production cap.
- Accounting (§3.4; K-48, K-49, K-53, K-175): as S-04's runner: model-attributable outcomes count (a truncated or
  looping page reported); infrastructure outcomes reported and the item-run repeated once; any other 4xx aborts the
  run and nothing from it is scored.
- Paid run (R-19; §3.4; I-39; D-05): round 2 only, by hand on the Mac, never CI, after the owner's Console check (the
  credit left and the workspace's spend-limit headroom each at least twice the expected cost, the run ending before
  2026-12-06 UTC, the key's expiry more than 14 days away); D-05 for the photos of all 15 items (owner, 2026-11-16,
  `[DOC r36]`); the dry run prints the plan, its id, the expected cost, the ceiling and the cap and calls nothing;
  calls only on `--confirm` with that id; no item-run starts whose worst case could pass the $40 run cap (Q5 (a) of
  `[DOC r37]`); the prices re-read that day (A.3); Claude Code runs the paid command after the owner's checklist (Q7
  (a) of `[DOC r37]`), on code CI has passed (Q1 (a)).
- Data (R-10, R-11): as S-04's: eval/runs/<run_id>/ committed with numbers, ids by prefix and length and SHA-256s
  only, the values only in its gitignored raw/; every printed line and written file searched for the key; tests
  synthetic only.
- Ledger (A.1; decision 14 of `[DOC r4]` split S-37 from S-04's evaluation, so the rows homed to S-04, §3.2, §3.4 and
  §3.5 reach it; none names S-37): Decided: the rows cited above and MF-05 (indicative, before ds@v2), VC-18 (empty
  semantics), VC-19 (the files read, SHA-256 recorded). Out of scope (home): K-71, K-72, K-74, MF-06, OD-16
  (references: S-12, I-05), K-80, K-86, K-87, K-224 (the V2 baseline: S-12), K-89, NC-21 (rescore, V2's helpers:
  S-12), K-36, K-37, K-43 (prompts: S-14), K-44, NQ-05, OD-13, OD-30 (S-15, I-06), K-50, K-51, K-69, K-183 (images:
  S-16), K-121 (S-23), MF-09 (S-13), MF-14 (S-30).
Open for proposal:
- Modules (R-31): a full plan beside `smoke_plan`, each item-run with its repeat (evals/runner.py); `--plan full`, the
  run id `s37-full-<UTC time>` and the record's step S-37 (evals/run.py); the reference-defect table
  (evals/references.py); the spread, stability, margins, marks, ties and cover comparison in a new evals/stats.py
  (report.py holds 348 lines); render.py's new sections; the expected output per call from the smoke's measured tokens
  in place of S-04's assumptions; Q2 (a)'s count in provider/{types, classify, adapter}.py and evals/records.py.
Out of scope (home): ds@v2, the manifest, rescore and the V2 baseline (S-12; I-05); gates, configurations and the model
  decision (S-15, I-06); prompts and schemas (S-14); image parameters and crop rules (S-16, D-33); the `between_tools`
  arm (AC-9 decision (b)); jobs, the attempt log and budgets (S-21, S-22); the production cap and its timeout (S-15).
Acceptance criteria:
- AC-1 [unit] (round 1) the statistics on synthetic scores: per run and over the runs with denominators; stability; the
  paired differences, their standard error and the margin, each of its two terms binding in one case; the marking (Q4)
  and the ties; the cover comparison; output tokens by effort.
- AC-2 [unit] (round 1) the reference side: AC-9's six fields and S-04's four reported only, each counted as a
  reference defect per field-run and never pooled; nothing else changes; scoring a tmp copy leaves its SHA-256s.
- AC-3 [integration, stub] (round 1) the full run on fake_api.py: 666 item-runs and 702 calls (450 metadata, 252
  pages); the seed's order over item × setup × variant × repeat; each request's model, effort, thinking and
  `max_tokens` and the same image bytes for every setup; the dry run's plan, costs, cap and id, with no call; no call
  without confirmation; the cap stop; a billing 400 aborting with nothing scored; an infrastructure outcome repeated
  once; run id, step and repeats in the records, no value outside raw/; the key search; S-04's smoke plan unchanged.
- AC-4 [unit] (round 1) the report from synthetic records: each new section and S-04's; no value or request id printed.
- AC-5 [unit] (round 1; Q2 (a) of `[DOC r37]`) the thinking count from synthetic bodies:
  `output_tokens_details.thinking_tokens` read from the usage when present, none when absent or unreadable; thinking
  and redacted-thinking blocks counted, never their content; both kept in the attempt's record and log line.
- AC-6 [unit] (round 1; Q3 (a) of `[DOC r37]`) the committed timeout, 280 s, loads with its derived deadlines (580 s
  and 610 s); the tests that pin the committed values changed first.
- AC-7 [eval, live] (round 2) the full run once, after the Console check: ds@v1, the metric names @v1, n, run id, date,
  seed and plan id; every call ok or typed; the report shown; the cost against the plan; prices re-read; no key in any
  output.
- AC-8 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines; pytest with
  `-X warn_default_encoding` green; `uv lock --check`, no new dependency; `git status --short` only Touches; the R-12
  count; doc lint PASS; [manual] the owner reports both CI jobs green.
- AC-9 [manual] (round 2) the owner reviews the report and records the setups carried to S-14 and S-15 and the cover's
  use in the metadata call, or not.
Evidence to show: the AC commands with output; the plan, its id and costs before the run; the run's lines and total
  cost; the report; the R-12 count per round.
Rollback: revert the PR (evals code and tests, the reference-defect table, Q2's provider change, Q3's settings change,
  the committed eval/runs/ files, docs); raw/ stays local for the owner; no data, database, dependency or CI change.
Stop conditions: a premise false (a photo or reference missing, the plan not 702 calls, a component that cannot run
  alone); a new dependency, a CI change, a V2 import or real data in a test, fixture, log, doc or committed run file
  (R-10, R-25, R-26); a provider call outside round 2's run or before the Console check (R-19); a billing, quota or
  configuration 4xx in the run (§3.4: abort and report); the run cap reached (stop and report what ran); the key read,
  printed or logged by Claude Code (R-11); a change to libtool/ beyond Q2 (a)'s provider files and Q3 (a)'s settings
  value, or a bug fix without its failing test first (R-28); an edit to eval/item*/ (I-05); a run that cannot end before 2026-12-06 UTC (it waits,
  I-39). R-12 and the doc sizes are never stop conditions.
Touches (expected): round 1: backend/evals/{runner, run, references, report, render}.py, evals/stats.py (new),
  tests/unit/test_eval_{stats (new), report, references}.py, tests/integration/test_eval_runner.py, CLAUDE.md §7 (the
  full run's command); for Q2 (a) libtool/provider/{types, classify, adapter}.py, evals/records.py and their tests
  (tests/unit/test_provider_classify.py, tests/integration/test_provider_adapter.py); for Q3 (a) backend/settings.toml
  (`attempt_timeout_s` and its comment) and the tests that pin it (tests/unit/test_provider_{settings, policy}.py,
  the deadline scenario of tests/integration/test_provider_faults.py), with §4.6 and D-34's row; round 2:
  eval/runs/<run_id>/ (new, numbers only) and fixes with failing tests first; each round: the CLAUDE.md header,
  CLAUDE_V3.md (STATUS; current truth §3.4, §3.5, §4.2, §4.6, §4.14; I-22), the newest HISTORY file. Must not touch:
  the §4.2 V2 runtime, venv/, eval/item*/ (read only), data/, backend/.env, .github/, .claude/settings.json, the
  prompts, libtool/ beyond Q2 and Q3, pyproject.toml's dependencies, uv.lock.
Pre-registration (A.3; fixed by Q1 to Q10 of `[DOC r37]` before any run):
- Dataset: ds@v1 (eval/ at `v2-final`, read only; §3.1's and AC-9's defects flagged), each image's and reference's
  SHA-256 recorded per run; all 15 items.
- Configurations and runs: 5 metadata setups × 2 variants and 6 abstract setups, adaptive thinking, `max_tokens`
  16,000, no arm; 3 runs: 666 item-runs, 702 calls.
- Order and seed: item × setup × variant × repeat in one random interleaved order, seed 20261116 (Q6 (a) of
  `[DOC r37]`); one item-run at a time, its calls as the service runs them.
- Metrics and normalization: field_strict@v1, field_lenient@v1, abstract_acc@v1, longest_deletion_run@v1,
  word_recall@v1, the ds@v1 edit burden; L1 without shadda, with the alef fold; L2 on pages; tashkeel never counted.
- Pooling: per setup and variant over the runs: lenient and strict over the scored fields (the composed title, the
  derived language; the ten reference-defect fields and keywords reported only), the abstract pooled over page-runs;
  denominators field-runs and page-runs; n stated, failed items named; null truths as S-04's AC-2 (null or an empty
  list right, a value invented); a suspect page scored on its kept text, a failed page as empty.
- Outcomes: §3.4's accounting (above). Noise margin: max(2 × the standard error of the paired per-item differences of
  the ds@v1 edit burden, 5% of the lower burden), per pair of setups of a component (for metadata within a variant)
  and per metadata setup's two variants, each item's burden the mean of its runs. Tie-break: none (no selection,
  D-31); the marking per Q4 (a). Gate thresholds: none (indicative).
- Stop and abort: §3.4's other-4xx abort; the $40 run cap (Q5 (a)); a run that cannot end before 2026-12-06 UTC waits.
- Budget, from the smoke's measured calls (7,529 input tokens on the title page alone, 12,282 with the cover, about 200
  output; a page 6,207 input, its output scaled by its reference's length, 0.74 tokens a character in Arabic and 0.31
  in English): expected about $22.02 (Sonnet $8.65, Opus $13.37), $23.79 at the smoke's highest outputs (300; 1,250 a
  page); ceiling $178.45 with every call at its cap, $356.91 with every allowed second attempt; the $40 cap binds
  first; the Console check needs about $48 of credit and of the workspace's headroom (twice $23.79):

  | Window (UTC) | Credit (owner, 2026-11-16) | Spend-limit headroom (§4.6) | S-37 |
  |---|---|---|---|
  | to 2026-11-30 | about $98 after the smoke | November: about $78 of the workspace's $80, $88 of the organization's $90 | fits, under the cap |
  | 2026-12-01 to 2026-12-05 | the same, if unspent | reset on 2026-12-01 | fits; ends before 2026-12-06 00:00 |
  | from 2026-12-06 | expired; the next credit unverified (I-39) | — | waits |

- Prices: re-read 2026-11-16 on https://platform.claude.com/docs/en/about-claude/pricing (Sonnet 5.5 $2 / $10, Opus
  5.5 $4 / $20 per million input / output tokens, no long-context tier, as settings.toml's table of 2026-11-07);
  re-read on the run's day.
- Reported, not gated: everything under Report.
Rounds (R-12; Q1 (a) of `[DOC r37]`): two, each a session: 1, the full plan, the reference defects, the statistics, the report's sections
  and Q2's and Q3's answers on the fake API, about 1,200 lines with the docs (code 520, tests 420, docs 220), over
  R-12's about 600; 2, the Console check, the dry run, the paid run (about an hour, unverified), the report and In
  review, about 300 (eval/runs/ excluded); calibrated on S-04's actuals (1,300 and 1,876 against about 1,500 and
  1,450); CI green on round 1 before the paid run; each round's count reported, never a stop. Dates: the answers and
  round 1 by about 2026-11-17, round 2 by about 2026-11-20, leaving about two weeks before 2026-12-06 for a repeat if a
  run aborts.
STATUS · written 2026-11-17 on v3-step-37-full-indicative-run · round 2 of 2, In review, awaiting the owner's AC-9 review
Merged: PR #30 · d3d6891 · 2026-11-17
Result: run s37-full-20261117T054335Z: 702 calls, each ok at its first attempt, $21.86 of $23.77 expected; nothing marked, every pair of setups tied within its margin; the setups and the cover are the owner's (AC-9)
Evidence: - [unit] AC-1 test_eval_stats.py 12; AC-2 test_eval_references.py's defects test; AC-4 test_eval_report.py 3 new;
  AC-5 test_provider_classify.py 7 new; AC-6 test_provider_{policy, settings}.py's committed values · [integration, stub]
  AC-3 test_eval_runner.py 5 new (a full run of 144 calls on three items); AC-5 test_provider_adapter.py 1 new and the
  log fields; every new or changed test failing first (4 modules at collection, 13 tests) · [static] AC-8: ruff, format,
  mypy (98 files), pytest 1,183 passed, `uv lock --check`, doc lint PASS, modules ≤ 400 lines, r1 and r2 · [eval, live] AC-7: ds@v1,
  n = 15 items x 3 runs, seed 20261116, plan 66c24979dc3e, 2026-11-17: field_lenient@v1 261/285 per metadata setup-variant (263 Sonnet low
  with the cover), abstract_acc@v1 98.7% pooled per abstract setup; prices re-read 2026-11-17; the key search passed · R-12 r1 1,578, r2 203
Later evidence (r38, 2026-11-17): CI green on backend-linux and backend-windows for round 1's aa0a6a9 on Draft PR #30 (owner, 2026-11-16)
Not verified: AC-9 (the owner's); CI on round 2; the eight metadata misses and the pages by eye (I-05); anything beyond ds@v1 (indicative, D-31)
Deviations from spec: r1: a failed metadata call costs every scored field typed by hand (B2 (a) of `[DOC r38]`); the smoke's highest outputs in the plan; the faults test adapted · r2: none
Scope proof: `git status --short` and the untracked files → the Touches, the three docs and eval/runs/s37-full-20261117T054335Z/ (raw/ ignored);
  untouched: eval/item*/, libtool/ but provider/{types, classify, adapter}.py, the V2 runtime, data/, .github/, backend/.env, pyproject.toml, uv.lock
Current-truth updates: r1 §3.5, §4.2, §4.5, §4.6, §4.14, D-34's numbers; r2 §3.4, §3.5, §4.6, I-22, I-39     Rules/decisions: none     Follow-ups: opened I-55
Later evidence (r39, 2026-11-17): CI green on backend-linux and backend-windows for round 2's commit 325b612 on PR #30
  (owner, 2026-11-17); AC-9 (owner, 2026-11-17; `[DOC r39]`): the owner reviewed the report and checked the misses and
  the pages of items 10, 08 and 03 against the photos: 03's author, 05's department, 09's and 10's titles and those
  three pages are ds@v1 reference defects (I-05); 07's college and department wait for S-12's adjudication and 13's
  title for S-12; 13's year is the run's one model error; all 11 setups go to S-15, the metadata call with the cover
  (C1 (a), C2 (a) of `[DOC r39]`); the loop flag and the timeout method became I-56 and I-57 (C3 (a), C4 (a))

## [DOC r39] 2026-11-17 — S-39 spec round: kickoff (S-37 Done and archived; compaction); AC-9 and C1–C4; the S-39 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-39-split-current-truth at d3d6891, equal to `origin/v3` and
  to its origin branch, clean, docs at r38. `git fetch`: S-37's PR #30 is merged into `v3` as a merge commit (d3d6891,
  2026-11-17 14:01 +0300, "Merge pull request #30 from MB-1424/v3-step-37-full-indicative-run"; parents ad62cb3, the
  previous `v3` tip, and 325b612, round 2's commit, whose tree it equals); no step is In progress or In review on
  another branch.
- State changes: S-37 In review → Done (Merged: PR #30 · d3d6891 · 2026-11-17); S-39 Proposed → Planned (this spec
  round; the §9 spec replaces its §6 outline); header Now S-39 (Planned), Next S-12 (the lowest-# Proposed or Planned
  step that is not an owner step); I-56 and I-57 opened (C3 (a) and C4 (a) below).
- S-37's STATUS before the move: the Merged line filled; "Later evidence (r39, 2026-11-17): ..." appended (A.2) with the
  prompt's two facts, CI green on backend-linux and backend-windows for round 2's commit 325b612 on PR #30 (owner,
  2026-11-17), and AC-9 (below); it keeps A.2's 15 counted lines, which lint item 4 checks in the new record.
- Archival (item 9): `[S-37 RECORD]` (217 lines with its heading, 22,195 bytes, SHA-256
  1166409fc60a33258bb234156cabc12bfc90b925d283f14609d9771977c5f5ae) moved verbatim, just above this entry; it equals §9
  lines 1099–1307 at d3d6891 but for the two kickoff edits above (a diff shows those lines only).
- Read for this round, as the prompt asked: CLAUDE.md, CLAUDE_V3.md to its END line and this file, in full, by this
  session; the frozen CLAUDE_V3_HISTORY.md (4,716 lines) in full: lines 2018–2037 (`[S-05 FINDINGS]` C4 and C5) and the
  ledger rows K-22, K-71 to K-74, MF-06 and OD-16 by this session, the rest by three read-only subagents (1–1348;
  1349–2933; 2934–4716), each quoting every passage on S-39's topics (D-11 and the doc layout, the lint's items, CLAUDE.md
  §0 and §5, sizes and moves, current truth, the ledger rows on the docs). None conflicts with this round; what they
  found is in the spec: D-11's two firings (r8, r32), I-52's and I-45's way into the lint, CI's pre-check of three docs,
  the lint names two tests import, HISTORY's header ("binding only where CLAUDE.md or CLAUDE_V3.md cites an ID"), and
  the verbatim §7 move left out of R-12's count (`[DOC r18]`, `[DOC r19]`).
- Compaction (item 12): after item 9, CLAUDE_V3.md held 139,253 bytes, under the temporary 145 KB budget and 160 KB
  limit (Q11 of `[DOC r33]`), so no block of it moved; CLAUDE.md held 20,062 bytes, over its 20,000-byte limit. Moved
  verbatim: CLAUDE.md §7's "Eval run" entry (3 lines, 334 bytes, SHA-256
  30957606a51148d5b7469d08e66fc263dca1b89cbb28c79ffd252c2d81925e61, not a rule) into CLAUDE_V3 §4.2 after the live
  smoke, byte-equal (`cmp` against d3d6891's CLAUDE.md), as r27, r32 and r36 moved §7's other Mac-only commands; §7's
  pointer names it, two lines. No other block needed to move. Sizes at the kickoff's end: CLAUDE.md 20,062 → 19,773
  bytes (121 → 118 lines); CLAUDE_V3.md 160,623 → 139,607 bytes (1,361 → 1,154 lines). The kickoff lint (`--base
  d3d6891`) failed only items 1 and 2 until this entry, I-56, I-57 and the S-39 spec.
- AC-9 (owner, 2026-11-17), in substance, cited "AC-9 of `[DOC r39]`": the owner reviewed the report of run
  s37-full-20261117T054335Z and checked the eight metadata misses and the abstract pages of items 10, 08 and 03 against
  the photos (values not recorded, R-10):
  - Reference defects, the model's value right and ds@v1's wrong: item09's title, item10's title, item05's department
    and item03's author; and the abstract pages of items 10, 08 and 03, where the model's transcription is better than
    ds@v1's reference. All join I-05's ds@v2 list.
  - item03's abstract page prints a passage twice; the model copied it as printed, which is right (field-contract@v1);
    it is the same cause as item10's false loop flag, so it belongs to C3's I-row (I-56).
  - item07's college and department: undecided by the owner; marked for adjudication at S-12 (I-05).
  - item13's year: a real model error, the one model error of S-37: the title page prints the edition year with its
    Hijri pair, and the title itself holds a date range ending one year earlier; every setup took the year from the
    range inside the title. S-14's outline gains the rule: the year field is the publication, edition or defence year,
    never a date or range inside the title (a prompt rule, measured in S-14). The prompt quoted both years; this entry
    keeps the substance without them (R-10; as Q10 (a) of `[DOC r37]` kept item04's note).
  - item13's title: not reviewed by the owner; it stays for S-12.
- AC-9 decisions (owner, 2026-11-17), in substance, cited "C1 (a)" to "C4 (a) of `[DOC r39]`":
  - C1 (a): all 11 setups go to S-15, as D-31 says; S-14 iterates on one setup per model and component, at effort
    medium.
  - C2 (a): the metadata call sends the cover whenever the item has one, and S-15 runs only that variant.
  - C3 (a): a new I-row (bug, H) for the loop flag, next action S-14, blocking S-15: I-56.
  - C4 (a): the attempt timeout stays 280 s until S-15, with a new I-row (debt, L) for the proposal method: I-57.
- The owner's parallel work (owner, 2026-11-17): the I-05 proofreading starts now, in parallel with S-39; the round's
  report lists what it needs (the fields and pages of each item, a format, a gitignored place, the open decisions; Q9 to
  Q11 below).
- The S-39 spec (§9), drafted from its §6 outline (removed, not Done: 7 lines, 743 bytes; git keeps it), Q11 of
  `[DOC r33]`, D-11's record, I-55, the readers' quotes and the prompt's points; the ledger rows (none names S-39; both
  HISTORY files searched for "S-39", "D-11", "lint", "check_docs", "§0", "§5", "size" and "current truth", with the
  subagents' quotes) cited under Decided (K-198, K-201, K-202, K-203, MF-47, MF-48, MF-51, NC-34, PM-13) or Out of scope
  (K-32, K-125, K-135). Read-only checks for it: each CLAUDE_V3.md section's and candidate block's size (a script over
  the file, bytes only); tools/check_docs.py and its two test files; ci.yml's doc-lint step; the tests that import the
  lint (test_repo_hygiene.py, test_redact.py); the §3.x and §4.x citations (623 lines of HISTORY; D-13, D-14, D-32,
  D-33, D-34; CLAUDE.md R-02, R-17, R-24, §7). Projected CLAUDE_V3.md after S-39 by what moves (Q2), with this round's
  text: (a) about 132 KB, (b) about 129 KB, (c) about 117 KB. The R-12 estimate is calibrated on S-37's round 1.
- Owner questions raised in the report, not applied (the build kickoff records the answers in the S-39 spec; Q9 to Q11
  whenever the owner answers them):
  - Q1 The new file's name: (a) CLAUDE_V3_BUILT.md (recommended: it says what the file holds, sorts beside
    CLAUDE_V3.md and stays outside the lint's HISTORY pattern); (b) CLAUDE_V3_CURRENT.md; (c) CLAUDE_V3_TRUTH.md.
  - Q2 What moves: (a) the "Built in" and "Measured in" sentences, HISTORY pointers, commands and §4.3's built tails,
    about 9.9 KB (the plan about 132 KB after S-39: under the 135 KB limit, over the budget at every kickoff); (b) (a)
    plus §3.1's dataset facts and the built clauses inside sentences, about 13 KB (about 129 KB, still over the budget);
    (c) every §3 and §4 part that steps built, measured or proved live, now and at each later step (§4.4's built parts,
    §4.5, §4.6's outcomes, retries and deadlines included), about 25 KB (about 117 KB) (recommended: the only option
    under the 125 KB budget, so D-11's trigger stops firing, and the plan shrinks as later steps land; its cost: the
    built contracts of D-32 (§4.5) and D-34 (§4.6) are read in the new file, one pointer line away).
  - Q3 The new file's budget and limit (item 7, on CLAUDE_V3.md's terms): (a) 40 KB and 50 KB (recommended: about 27 KB
    at the start with Q2 (c), room for some five steps' built text before a kickoff moves old narration to HISTORY);
    (b) 30 KB and 40 KB (compaction sooner); (c) 50 KB and 60 KB (more to read at each kickoff).
  - Q4 I-55: (a) item 4 counts every §9 STATUS's lines in the round that writes it, whatever the step's state, failing
    above 15; the Merged and Not verified checks stay for Done steps and new records (recommended: the writer sees it in
    the same round and CI fails it before the merge); (b) a warning inside the step and a failure once Done; (c)
    dismissed.
  - Q5 The decision record: (a) a new D-row supersedes D-11 and states the whole layout (CLAUDE.md, CLAUDE_V3.md, the
    new file, HISTORY a file per quarter, V1 and V2 frozen), carrying D-11's rejected items and adding "raising the
    plan's limits again instead of moving its current truth" (recommended: one row states the layout, as D-30 to D-34
    replaced their rows); (b) D-11 stays Accepted and a new D-row adds the split only.
  - Q6 Precedence: (a) CLAUDE.md > CLAUDE_V3.md > the new file > code comments > frozen docs (recommended: decisions
    and targets bind the built text, and a conflict between them stops the work, R-06); (b) the two plan files at the
    same rank.
  - Q7 Rounds: (a) one build round, about 750 counted lines with the docs, the verbatim move excluded (recommended: the
    lint, the move and the restored limits pass CI together); (b) two rounds, the lint and its tests (about 500), then
    the move, the rule texts, the D-row and the restored limits (about 300), a day later.
  - Q8 The new file's frame: (a) the doc set revision header and an END line, both checked by item 1 (recommended: a
    reader confirms the revision and the end, as for CLAUDE_V3.md); (b) neither.
  - Q9 (I-05) The drafts' starting text: (a) ds@v1's reference where one exists and V2's PP-OCRv5 output for the four
    pages without one (MF-06's plan), never S-37's outputs, every character proofread against the photo, the source
    recorded per page (recommended: S-37's models are the candidates S-15 compares, so a draft from their outputs would
    favour them wherever a slip is missed, K-74's anchoring risk); (b) S-37's outputs where the owner judged them better
    (faster; that risk taken); (c) typed from the photos.
  - Q10 (I-05) Where the drafts live until S-12: (a) eval/local/ds-v2/, inside the already gitignored eval/local/, and
    the owner's backups (recommended); (b) a folder outside the repo.
  - Q11 (I-05's open question since S-05) item10's abstractEN.jpg: (a) keep 48 photos (recommended: item10 is an Arabic
    thesis, so the page would serve per-page scores only and add a page to proofread); (b) restore it from git history
    (8a47dba) as the 49th photo.
- Corrected in place (CLAUDE.md §5 item 7; none is Done): the S-14 and S-15 outlines (C1 (a), C2 (a), C3 (a), C4 (a),
  AC-9's year rule); the S-39 outline, replaced by the §9 spec.
- Current-truth updates (item 10): CLAUDE_V3 §3.1 (S-37's reference defects), §3.4 (C1 (a), C2 (a)), §4.2 (the eval
  run's command), §4.6 (C4 (a)); §7 owner queue, I-05, I-22, I-55, I-56, I-57; CLAUDE.md §7 (the pointer).
- IDs changed: CLAUDE.md header, §7. CLAUDE_V3: header; §3.1; §3.4; §4.2; §4.6; §6 rows S-15 (Depends, I-56), S-37 and
  S-39, outlines S-14, S-15 and S-39 (removed); §7 owner queue, I-05, I-22, I-55, I-56 (added), I-57 (added); §9 S-37
  (archived), S-39 (spec added). This file: `[S-37 RECORD]` and this entry. State changes: S-37 In review → Done; S-39
  Proposed → Planned; I-56 and I-57 opened (C3 (a), C4 (a) of `[DOC r39]`, owner, 2026-11-17); D-31 and D-34 stay
  Accepted (C1 (a) is D-31's rule as written; C4 (a) keeps D-34's values).
- Checked and left unchanged: D-31's and D-34's rows (above); §4.4's metadata call (it already sends the cover after
  the title page when given, C2 (a)); D-11's row (the build writes the new D-row, Q5); D-05 (no photo sent); the S-12
  outline (I-05 carries the adjudication items); settings.toml (280 s stays); the prompts (the year rule is S-14's);
  CLAUDE.md's rules.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 154,174 bytes and 1,277 lines, over the temporary 145 KB budget and under the 160 KB
  limit through this round's own text (the S-39 spec, 12,864 bytes), which item 12 allows inside the step (the lint
  warns), keeping 133,868 bytes from d3d6891; CLAUDE.md 19,773 bytes and 118 lines, keeping 19,506;
  CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 2,801 lines.

## [D-35] Docs layout: the plan and its current truth in two files — ACCEPTED — 2026-11-17
Provenance: proposed by Claude Code in the S-39 spec round (`[DOC r39]`, Q1 to Q8); decided by owner — explicit
(2026-11-17; the answers of `[DOC r40]`). Supersedes D-11 (Q5 (a)), whose revisit trigger "compaction no longer clears
the size warning" fired at r8 and again at r32 (R-08).
Context: D-11 kept the plan of record in one file under a size budget, compacted at each kickoff. At r32, after S-11's
archival and compaction, CLAUDE_V3.md held 135,917 bytes with no block left that no unfinished step relied on; the owner
raised the lint's budget and limit to 145 KB and 160 KB for a time and ordered this step (Q11 of `[DOC r33]`). At S-37's
end the file held 160,623 bytes, about 25 KB of it text on what S-04 to S-38 built, measured or proved live
(`[DOC r39]`). Moving only the "Built in" narration (about 9.9 KB) would have left the plan near 132 KB, over its budget
at every kickoff.
Decision: the doc set is CLAUDE.md (the rules, auto-loaded), CLAUDE_V3.md (the plan of record: field contract,
measurement and architecture targets, decisions, steps and issues), CLAUDE_V3_BUILT.md (the current truth: every part
of §3 and §4 that a step built, measured or proved live, under CLAUDE_V3's section numbers, a "Built:" line left in
CLAUDE_V3), both plan files read in full at every kickoff, and HISTORY (append-only, a file per quarter, binding where a
living doc cites an ID); CLAUDE_V1.md and CLAUDE_V2.md stay frozen. A step that builds, measures or proves a part moves
its text into CLAUDE_V3_BUILT.md (CLAUDE.md §5 item 10). Precedence: CLAUDE.md > CLAUDE_V3.md > CLAUDE_V3_BUILT.md >
code comments > frozen docs. The lint reads the new file in items 1, 2, 5, 6 and 7. Sizes: CLAUDE.md 200 lines and
20,000 bytes; CLAUDE_V3.md a 125 KB budget and a 135 KB limit; CLAUDE_V3_BUILT.md a 40 KB budget and a 50 KB limit.
Alternatives rejected (do not re-propose unless the revisit trigger fires): raising the plan's limits again instead of
moving its current truth (the temporary limits of Q11 of `[DOC r33]` end here); moving only the "Built in" narration
(Q2 (a) and (b) of `[DOC r39]`: the plan stays over its budget); from D-11: one growing plan file as in V2 (auto-loaded
contradictions, unbounded growth); rules inside CLAUDE_V3.md with CLAUDE.md as a pointer (rules read through a tool can
be lost at /compact). SHELVED: many small files under docs/ (against the owner's few-files preference).
Consequences: + the plan stays under its budget and shrinks as steps land; + the current truth has one home with its own
limits; − two plan files to read at every kickoff (about the size the one file was); − the built contracts (§4.5, §4.6)
are read in the new file, one pointer line away; − a larger lint.
Revisit trigger: CLAUDE_V3.md or CLAUDE_V3_BUILT.md over its budget after a kickoff's compaction; CLAUDE.md at its
20,000-byte limit with nothing but rules left to move (owner, 2026-11-17, `[DOC r40]`); a second developer joins.
Supersedes: D-11 · Superseded by: —

## [I-55 CLOSED] 2026-11-17 — Lint item 4 counts every §9 STATUS in the round that writes it

Row at closing:
| I-55 | debt | L | Lint item 4 counts a STATUS's lines against A.2's 15 only once its step is Done, so a STATUS over the limit passes every round of its step and fails the next kickoff (S-04's held 16 at ad62cb3; the S-37 spec kickoff joined one line, `[DOC r36]`) | S-39's build, as its spec proposes (Q4 of `[DOC r39]`); homed there by Q9 (a) of `[DOC r37]` | — |

Answer (owner, 2026-11-17, Q4 (a) of `[DOC r40]`; fixed in S-39): item 4 counts the lines of every STATUS in §9 in the
round that writes it, whatever its step's state, and fails above A.2's 15 (Later evidence and Correction lines not
counted); the Merged and Not verified checks stay for Done steps and the records new since the base (tools/check_docs.py
`check_status`). The tests (backend/tests/unit/test_check_docs.py, synthetic doc sets in a temporary folder): an In
progress and an In review STATUS of 16 counted lines fail item 4; one of 15 with a Later evidence line passes. Run first
on the r39 lint: the two 16-line cases failed, the lint printing "→ PASS"; the 15-line case passed; after the change all
three pass.

## [DOC r40] 2026-11-17 — S-39 build, the one round: owner answers; the ds@v2 method; CLAUDE_V3_BUILT.md, the lint, D-35; In review

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-39-split-current-truth at 782f32c (the spec round's commit,
  pushed), equal to its origin branch, clean but for the gitignored backend/.env; docs at r39, as this session wrote
  them (782f32c's numstat equals the spec round's: CLAUDE.md +2/−5, CLAUDE_V3.md +149/−233, this file +342/−0);
  `git fetch`: `origin/v3` still d3d6891, so no merged step to record and nothing to archive. S-39 Planned → In progress
  (definition of ready, A.1: S-37 Done; Q1 to Q8 answered below; every AC tagged; rollback and stop conditions filled
  in; the ledger rows cited) → In review at this round's end. No new step begins, so item 12 only reports sizes:
  CLAUDE_V3.md 154,174 bytes at r39, over the temporary 145 KB budget (it warned); CLAUDE.md 19,773 bytes.
- Read for this round: CLAUDE.md, CLAUDE_V3.md (to its END line) and this file at r39, as this session wrote them after
  reading r38 in full in the spec round, committed unchanged as 782f32c; CLAUDE_V3_HISTORY.md unchanged since d5f94ad
  (frozen; read in full in the spec round by this session and three read-only subagents, `[DOC r39]`); re-read for this
  round: the S-39 spec, every block it moves, D-11, I-05, I-55, CLAUDE.md §0, §5, §7 and §8, tools/check_docs.py and
  its tests.
- Owner answers to `[DOC r39]` (owner, 2026-11-17), in substance, each cited "of `[DOC r40]`":
  - Q1 (a): the new file is CLAUDE_V3_BUILT.md.
  - Q2 (c): every built, measured or proved part of §3 and §4 moves, now and at each later step.
  - Q3 (a): its budget 40 KB and its limit 50 KB.
  - Q4 (a): I-55 as proposed: item 4 counts every §9 STATUS in the round that writes it.
  - Q5 (a): a new D-row supersedes D-11 and states the whole layout: D-35.
  - Q6 (a): the precedence CLAUDE.md > CLAUDE_V3.md > CLAUDE_V3_BUILT.md > code comments > frozen docs.
  - Q7 (a): one build round.
  - Q8 (a): a revision header and an END line, checked by lint item 1.
  - Q10 (a): the ds@v2 drafts live in eval/local/ds-v2/.
  - Q11 (a): 48 photos are kept; item10's abstractEN.jpg is not restored.
  - Flag 3 of the r39 report accepted: D-35's revisit trigger names CLAUDE.md's 20,000-byte limit, in place of an I-row.
    Flag 5 accepted: S-15's Depends includes I-56 (applied at r39).
- How ds@v2 is made (owner, 2026-11-17), in place of Q9 of `[DOC r39]`, for S-12 and I-05, in substance; recorded in
  I-05 and the S-12 outline:
  - Claude Code drafts ds@v2 from the photos (high effort), per field-contract@v1, into the gitignored
    eval/local/ds-v2/, never into eval/item*/.
  - Each value is compared with ds@v1's reference (V2's, a different model family) and with S-37's outputs. Where ds@v1
    exists and agrees with the draft, the value is accepted without the owner; where any source disagrees, the value
    goes to the owner.
  - Where no independent source exists (the 4 new abstract pages, keywords, title parts, separators, and any field ds@v1
    lacks), every value goes to the owner, since the draft and S-37 come from the same model family.
  - The owner adjudicates on a comparison page (like the S-37 check page: the photo path, each source side by side,
    differences highlighted) and picks or types the right value; the page records each decision.
  - ds@v1 (eval/item*/) is never edited or deleted; ds@v2 is written beside it by S-12 after the owner's adjudication.
  - The risk, recorded in I-05: agreement between ds@v1 and a Claude draft still accepts a value both got wrong (rare,
    since the sources are independent); the owner's check covers every disagreement and every field without an
    independent source.
- A premise checked (R-06): K-74 (the carry-over ledger) records that ds@v1's drafts "came from the model and were then
  owner-corrected" and that its "Abstracts were transcribed in a separate Claude.ai chat". For the metadata ds@v1 is
  V2's, as the method says; for the abstract pages it is a Claude transcription, not independent of a Claude draft.
  I-05 records the method as given, with a note that by its own rule every abstract page then goes to the owner unless
  the owner decides otherwise (E1 below); nothing in S-39 depends on it, so the round went on.
- Applied in place (CLAUDE.md §5 item 7; S-39 is not Done): the S-39 spec's decision line, Goal, Decided's header and
  Layout, its "Open for proposal" made Decided by the answers, Rule texts, AC-5, Touches and Rounds (D-35 named); §3.1's
  first paragraph (Q11); I-05 and the S-12 outline (the method, Q10, Q11); §7's owner queue.
- Built in the round (S-39 STATUS In review):
  - Tests first: with the new and changed tests in place and the r39 lint unchanged, 24 failed and 29 passed: every new
    negative case for the built file (items 1, 2, 5, 6 and 7), the two 16-line STATUS cases (I-55) and the restored
    limits (142,500 bytes kept at a kickoff; 128,250 inside a step), the r39 lint printing "→ PASS" or no item-7
    warning; the positive cases (a built file new since the base; a 15-line STATUS with Later evidence; a kickoff
    keeping 128,250 bytes) passed on both lints. The I-55 helper was then closed with an appendix heading, as a plan's
    §9 is, and the tests re-run against a scratch copy of the r39 lint: the 16-line cases still failed first. After
    AC-7, one more test (a git base that lists the built file but cannot read it, AC-1's item-5 case) failed first on
    the r39 lint ("→ PASS"). All pass after the change.
  - tools/check_docs.py (639 → 708 lines): CLAUDE_V3_BUILT.md read when present, as HISTORY's continuations are
    (`optional_docs`): item 1 its revision header and END line; item 2 its citations, no rule line, register row or
    HISTORY heading in it (`built_definitions`), and every "CLAUDE_V3_BUILT §N" in CLAUDE.md, CLAUDE_V3.md or itself
    naming one of its labels (`built_labels`; HISTORY's pointers are history and never re-checked); item 5 a base that
    lists it must read it, a change to it raises the revision, and once at the base it never goes; item 6 its patterns;
    item 7 its 40 KB budget and 50 KB limit on CLAUDE_V3.md's terms and its 220-character lines; item 4 counts every §9
    STATUS (I-55); CLAUDE_V3.md's budget and limit 125 KB and 135 KB, "temporary" gone from the lint; `FORBIDDEN`,
    `API_KEY_RE` and `IP_PORT_RE` unchanged; one standard-library script that still parses as Python 3.9.
  - Tests: backend/tests/unit/test_check_docs_built.py (new, 19 tests, 236 lines); test_check_docs.py (392 lines): the
    restored limits (three tests in place of Q11's four, the three older tests back at 142,500 bytes) and I-55 (three).
  - The move (Q2 (c)): 31 blocks, 25,266 bytes and 228 lines cut from CLAUDE_V3.md and placed in CLAUDE_V3_BUILT.md by
    a script that wrote nothing unless every block was found once; each block `cmp`-equal at both ends and found once in
    782f32c's CLAUDE_V3.md; §4.3's built cell tails form CLAUDE_V3_BUILT's "Module | Built" table; one label line split
    in two for the 220-character limit (§4.11's scripts), the blocks unchanged. CLAUDE_V3.md keeps 13 pointer lines
    ("Built: CLAUDE_V3_BUILT §N"), one per section that lost text.
  - CLAUDE_V3_BUILT.md (new; a whole-file write, CLAUDE.md §5 item 1): its header at r40, a paragraph on what it holds,
    §3 and §4 under CLAUDE_V3's numbers, its END line.
  - Rule texts: CLAUDE.md's header and line 6, §0 (the table row, HISTORY binding where a binding doc cites an ID, the
    precedence), §5 items 1, 4, 5, 10 and 12 (125 KB; the new file's 40 KB; moves from either plan file), §7 (the doc
    lint, then one pointer to CLAUDE_V3_BUILT §4.2), §8; CLAUDE_V3's header lines, §0 (the read order, what binds, the
    canonical prompt), §4's heading and §8's glossary line.
  - D-35 (row and record) supersedes D-11; `[I-55 CLOSED]`, I-55's row gone from §7.
  - Results: ruff "All checks passed!"; format "101 files already formatted"; mypy "Success: no issues found in 99
    source files"; pytest 1,204 passed (1,183 at r38; 21 new); `uv lock --check` (backend/.tools/uv 0.13.5) "Resolved
    32 packages", no change; doc lint PASS against d3d6891 (CI's base) and the default base
    (r40, 161 IDs defined, 0 failures; 1 warning: CLAUDE_V3.md over its 125 KB budget through S-39's own spec and
    STATUS, which the next kickoff archives, leaving about 119.8 KB), CLAUDE_V3.md keeping 105,318 bytes from d3d6891,
    under the 135 KB limit.
  - AC-7: a fresh general-purpose subagent given only "Read CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md
    fully — expect r40" (its harness preloaded the session's r38 CLAUDE.md; it answered from the files on disk, as
    CLAUDE.md §8 says) named the three headers at r40 and both END lines; S-39 In review with its eight ACs; the request
    contract's fields from CLAUDE_V3_BUILT §4.5 (with D-32 and R-24); the attempt timeout, 280 s†, its 580 s and 610 s
    deadlines and S-15's recalibration (CLAUDE_V3_BUILT §4.6, D-34, I-57); the backend checks and the eval run from
    CLAUDE_V3_BUILT §4.2; the files' split and their precedence. Fixed after its review: the STATUS's R-12 placeholder;
    AC-1's item-5 case (a git base that lists the built file but cannot read it) tested, failing first on the r39 lint;
    the open question renamed E1, since "Q1 of `[DOC r40]`" read like Q1 (a); CLAUDE_V3_BUILT.md added to §4.2's
    layout; the §3.1 and §3.4 pointers made "Built:" lines; the built file's intro says a bare §N there means
    CLAUDE_V3 §N; S-39's own built facts written into CLAUDE_V3_BUILT §4.2; AC-4's lint items (2 and 5) and CLAUDE.md
    §5 item 4 in the spec. Left as they are, wording outside this step: D-34's "450 s† until S-04" (it held until
    S-37 round 1); the moved §4.6's "500" beside D-34's "500 `api_error`"; the moved §4.5's "wherever that arm
    qualifies"; the plan's "ported unchanged in S-08" beside the built "S-04 round 1 changed" (both true in turn).
    Not re-run after the fixes.
  - R-12 (reported, never a stop): code 135 (tools/check_docs.py), tests 317, docs 399: the round 851 counted lines,
    against the spec's about 750; the verbatim move (228 lines out of CLAUDE_V3.md, 228 into CLAUDE_V3_BUILT.md)
    excluded as R-12 and `[DOC r18]` allow; 1,307 in full.
- The block table (each block `cmp`-equal between 782f32c's CLAUDE_V3.md and CLAUDE_V3_BUILT.md):

  | Block | From CLAUDE_V3 | Lines | Bytes | SHA-256 (first 16) | Begins |
  |---|---|---|---|---|---|
  | B1 | §3.1 | 9 | 1,008 | 3162b96947c17837 | - The photos (counts and item numbers only, R-10 … |
  | B2 | §3.1 | 12 | 1,355 | 8c081a0173992322 | - ds@v1 = eval/ at v2-final. Known defects: item … |
  | B3 | §3.2 | 3 | 233 | cbd3beea95f050b0 | S-04 round 1 changed … |
  | B4 | §3.4 | 8 | 809 | 3b421bb7e0c75056 | Measured in the S-04 smoke … |
  | B5 | §3.5 | 8 | 855 | c1427a2cdec37612 | Built in S-04 round 2 (evals/run.py, evals/recor … |
  | B6 | §4.2 | 10 | 1,076 | 7f3cbb9df7933319 | Built in S-07 to S-10, file by file: moved verba … |
  | B7 | §4.2 | 15 | 1,508 | 8d3637550754e959 | - Backend setup, once (S-07): from the repo root … |
  | B8 settings | §4.3 | 1 | 739 | f5f68687c44b192a | S-11: the [extraction] table (libtool/extraction … |
  | B8 extraction | §4.3 | 1 | 835 | 484b73dc79053f3c | built in S-08: §2's language rule (derive_langua … |
  | B8 provider | §4.3 | 1 | 606 | 1fa0d13cee2c3602 | built in S-10 round 1: the cost of a call (cost_ … |
  | B8 images | §4.3 | 1 | 272 | d905c7a271bcb2f0 | built in S-09: sniff_format and decode_image (pi … |
  | B8 records | §4.3 | 1 | 50 | 003e9090aa9479a4 | built in S-08: duplicates and the CSV export, pu … |
  | B8 auth | §4.3 | 1 | 45 | 140adea453a06a54 | built in S-08: password hashing (passwords) … |
  | B8 domain | §4.3 | 1 | 58 | 66f973d4d84004a1 | built in S-08: Levenshtein and 1 − CER (edit_dis … |
  | B8 observability | §4.3 | 1 | 168 | a27b78260d0d3c73 | built in S-38: the redaction, pure (redact, reda … |
  | B9 | §4.4 | 66 | 7,059 | 7b1a19251107006b | - Image normalization per slot (pure functions;  … |
  | B10 | §4.5 | 39 | 3,976 | 6f42a58d95a4b04b | - Messages API through the adapter (R-24): Async … |
  | B11 | §4.6 | 2 | 91 | f4ac4f76e2f9fb7c | Built in S-10 rounds 1 to 3: moved verbatim to H … |
  | B12 | §4.6 | 24 | 2,704 | d7c3bae14356100b | - Outcome per attempt: ok, truncated, refused, s … |
  | B13 | §4.10 | 2 | 152 | bc635e08c8cae534 | Built in S-08: the hashing at that cost (libtool … |
  | B14 | §4.11 | 3 | 302 | 2b1021dacdc1e8ea | - The per-attempt line, built in S-10 round 3: m … |
  | B15 | §4.11 | 2 | 147 | ec51cd1e8d3a19b1 | built in S-10 round 1 (cost_micro_usd: micro-dol … |
  | B16 | §4.11 | 1 | 76 | c106da5775896c16 | (built in S-10 round 5: scripts/live_check.py, b … |
  | B17 | §4.11 | 2 | 122 | dc23a0aa2887624c | (built in S-11 round 3: scripts/smoke.py, by han … |
  | B18 | §4.12 | 1 | 136 | 50262dee6e0ecee7 | Built in S-10 round 2 and S-11 round 2: moved ve … |
  | B19 | §4.14 | 2 | 93 | 49c3e2ee831424fe | built in S-09, S-38 and S-10: moved verbatim to  … |
  | B20 | §4.14 | 2 | 80 | 1306bb708651da3a | (built in S-11: moved verbatim to … |
  | B21 | §4.14 | 2 | 167 | fca714ea7cec1b9e | (built in S-04 round 1: tests/unit/test_eval_{sc … |
  | B22 | §4.14 | 3 | 278 | 993e5316150c5deb | Built in S-10 rounds 3 and 4 and S-11 round 2: m … |
  | B23 | §4.14 | 2 | 104 | 913af5c77d3622df | Built in S-10 round 5 and S-11 … |
  | B24 | §4.14 | 2 | 162 | e6ac86f2a7a5acb4 | Built in S-07: .github/workflows/ci.yml with … |

- Owner question raised in the report, not applied:
  - E1 The abstract pages under the ds@v2 method (K-74): (a) every abstract page goes to the owner, ds@v1's abstracts
    being Claude transcriptions (recommended: the method's own rule for sources of one model family); (b) ds@v1 counts
    as independent for the abstracts too, an agreeing page accepted without the owner (fewer pages to check; a slip that
    both Claude transcriptions share passes unseen).
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3 and §4 (the moves); CLAUDE_V3 §0, §3.1, §4's heading, §8; I-05;
  the S-12 outline.
- IDs changed: CLAUDE.md header, §0, §5 items 1, 4, 5, 10 and 12, §7, §8. CLAUDE_V3: header; §0; §3.1, §3.2, §3.4,
  §3.5, §4.2 to §4.6, §4.10 to §4.12, §4.14 (the moves and pointers); §4's heading; §5 D-11, D-35 (added); §6 S-39, the
  S-12 outline; §7 owner queue, I-05, I-55 (closed); §8; §9 S-39 (corrected; STATUS). CLAUDE_V3_BUILT.md: created. This
  file: `[D-35]`, `[I-55 CLOSED]` and this entry. State changes: S-39 Planned → In progress → In review; D-11 Accepted
  → Superseded (by D-35); D-35 added, Accepted (explicit, 2026-11-17; S-39 Q1 to Q8); I-55 open → closed.
- Checked and left unchanged: D-25 ("proofread references": the method checks each value against an independent source
  or puts it to the owner; flagged in the report); §3.1's ds@v2 bullet (a person still checks every abstract page under
  E1 (a)); .github/ (CI's pre-check reads the three docs; the lint reads the fourth); §4.15 (a pinned-stack register,
  not moved); the code but the lint.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 134,421 bytes and 1,100 lines, over its 125 KB budget through this
  round's own spec and STATUS (14,603 bytes; the next kickoff archives them, leaving about 119.8 KB), under the
  135 KB limit, keeping 105,318 bytes from d3d6891; CLAUDE_V3_BUILT.md 27,186 bytes and 267 lines, under its
  40 KB budget; CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 3,006 lines.

## [S-39 RECORD] 2026-11-21 — archived verbatim from CLAUDE_V3 §9 at the S-12 spec kickoff (r41)

### S-39 — Split CLAUDE_V3.md: its built and current-truth text into its own file
Type: docs · Phase: P1 · Branch: v3-step-39-split-current-truth · Depends on: S-37 · Decision output: D-35, the doc
layout (D-11's revisit), with its HISTORY record (Q1 to Q8 of `[DOC r39]`, answered in `[DOC r40]`)

Goal: CLAUDE_V3.md keeps the plan (field contract; measurement and architecture targets; decisions, steps, issues) and a
new binding file, CLAUDE_V3_BUILT.md (Q1 (a)), read at every kickoff after it, keeps the current truth (what steps built, measured or proved
live) under CLAUDE_V3's § numbers; the doc lint reads it (header and END line, citations, no definitions, § pointers,
patterns, sizes); CLAUDE.md §0 and §5 name it; D-35 records the layout; the lint's CLAUDE_V3.md budget and limit
return to 125 KB and 135 KB; I-55 closes; one build round (Q7 (a)).
Why now:
- Observed (`[DOC r8]`, `[DOC r32]`; R-08): D-11's revisit trigger "compaction no longer clears the size warning" fired
  twice: at r8 (answered by archiving every merged spec, S6 of `[DOC r9]`) and at r32, when CLAUDE_V3.md held 135,917
  bytes after S-11's archival and compaction with no movable block left (§4.3's built cell text "is the module map's
  current truth"); the owner chose a temporary 145 KB budget and 160 KB limit, and this step (Q11 of `[DOC r33]`).
- Observed (this kickoff, `[DOC r39]`): CLAUDE_V3.md reached 160,623 bytes at S-37's end and 139,607 after S-37's
  archival; its §3 and §4 hold about 25 KB on what S-04 to S-38 built, measured or proved live: §4.4's built parts 7.1
  KB; the "Built in" and "Measured in" sentences, HISTORY pointers and commands outside §4.4 to §4.6 5.7 KB; §4.5 4.0
  KB; §4.3's built cell tails 2.8 KB; §4.6's outcomes, retries and deadlines 2.7 KB; §3.1's dataset facts 2.2 KB; built
  clauses in §4.11 and §4.14 0.7 KB.
- Observed (I-55, `[DOC r36]`): lint item 4 counts a STATUS's lines only once its step is Done; S-04's held 16 at
  ad62cb3 and its kickoff joined one; every archived STATUS holds 15 counted lines or fewer.
- Observed (`[I-52 CLOSED]`, `[I-45 CLOSED]`, `[DOC r18]`): the lint learned HISTORY's second file the same way (items 1,
  2 and 4 to 7, a file new since the base allowed, tests first); S-39's PR base, d3d6891, holds no new file and CI's
  pre-check reads only the three docs there; 623 lines of HISTORY cite a "§3.x" or "§4.x" and never change.
- Plausible (unverified): moving only the "Built in" text and §4.3's tails (about 9.9 KB) leaves the plan near 132 KB
  after this step, over the 125 KB budget at every kickoff, so the trigger would fire again (Q2).
Decided (binding: D-11 until D-35, R-02, R-06, R-08, R-10, R-11, R-12, R-28, R-31 (tools/ exempt), CLAUDE.md
§5 items 1, 3, 6, 9 and 12, decision 3 (a) of `[DOC r26]`, Q11 of `[DOC r33]`, Q9 (a) of `[DOC r37]`):
- Layout (Q11; the §6 outline): CLAUDE_V3.md's built and current-truth text moves into its own binding file, read at
  every kickoff like CLAUDE_V3.md; the lint reads it (definitions, citations, sizes); CLAUDE.md §0 and §5 name it; D-35
  with its HISTORY record states the layout as D-11's revisit (R-08: the trigger and its evidence above).
- IDs stay defined where they are (lint item 2): R- in CLAUDE.md; D-, S- and I- in CLAUDE_V3 §5 to §7; `[I-nn CLOSED]`
  and `[D-nn]` records in HISTORY; the new file cites IDs and defines none.
- Moves (CLAUDE.md §5 item 12): whole sentences, bullets, lines or cell tails, verbatim, never paraphrased, each
  `cmp`-equal with its bytes and SHA-256 recorded; one pointer line where text left; HISTORY only appended to, at the end
  of its newest file (item 6); CLAUDE_V3_HISTORY.md frozen.
- Limits (Q11): CLAUDE_V3.md's budget 125 KB and limit 135 KB again in tools/check_docs.py (constants, messages,
  docstring), its tests and CLAUDE.md §5 item 12; "temporary until S-39" left only in HISTORY's records.
- Lint (I-52's way; P2 of `[DOC r14]`): one standard-library script for any python3 ≥ 3.9; tests first, each failing on
  the r39 lint (R-28); `FORBIDDEN`, `API_KEY_RE` and `IP_PORT_RE` kept as they are (test_repo_hygiene.py and
  test_redact.py import them); a file the base's tree does not list is new since the base, one it lists but cannot read
  fails item 5 (I-45); no CI workflow change.
- I-55 (Q9 (a) of `[DOC r37]`): fixed here as Q4 decides, tests first.
- Ledger (A.1): no row names S-39 (both HISTORY files read in full, the frozen one by this session and three read-only
  subagents, `[DOC r39]`); the doc-process rows reach it through D-11, CLAUDE.md §5 and the lint: Decided K-198, K-201,
  K-202, K-203, MF-47, MF-48, MF-51, NC-34 and PM-13 (docs first, STATUS discipline, in-place edits, rules in the plan,
  the doc lint in CI, size budgets, the bootstrap, no whole-file replacement, drift); out of scope K-32, K-125 and K-135,
  kept in the ledger to save CLAUDE_V3.md's size (`[DOC r1]`): S-28 and S-29.
Decided by the owner's answers (Q1 (a), Q2 (c), Q3 (a), Q4 (a), Q5 (a), Q6 (a), Q7 (a), Q8 (a) of `[DOC r40]`), as
`[DOC r39]` proposed them:
- The file (Q1, Q8): CLAUDE_V3_BUILT.md, "Library Tool V3 · As built (current truth)", its first line after the title
  the doc set revision header and its last "END OF CLAUDE_V3_BUILT.md"; its sections those of CLAUDE_V3.md it holds,
  numbered alike ("## §4 ...", "4.5 ...").
- What moves (Q2 (c)), now and, by CLAUDE.md §5 item 10, at every later step: every §3 and §4 part that steps built,
  measured or proved live: §3.1's photo survey and ds@v1 bullets; §3.2's S-04 round 1 sentence; §3.4's measured costs;
  §3.5's built run records; §4.2's built file lists, HISTORY pointers and commands; §4.3's built cell tails, as a
  "Module | Built" table; §4.4's image normalization (steps 1 to 6 and their pointers), calls per item, message layout,
  prompts and validators; §4.5 below its heading; §4.6's built pointer, outcomes, retries and deadlines; §4.10's S-08
  sentence; §4.11's three pointers and its built cost and script clauses; §4.12's built pointer; §4.14's built clauses
  and sentences (unit, integration, live, CI). A part's sentences on its own next step move with it (S-14's freeze,
  S-15's recalibration). Stay: §4.4's roles and Result, §4.6's heading and cost guards, every target not yet built, and
  §0 to §2, §5 to §9 and Appendix A.
- Resolvability: each CLAUDE_V3 section that lost text keeps its heading and gains the line "Built: CLAUDE_V3_BUILT
  §N."; so every "§N" and "CLAUDE_V3 §N" in HISTORY, in the D-rows (D-13, D-14, D-32, D-33, D-34), in CLAUDE.md (R-02,
  R-17, R-24, §7) and in the moved text itself lands on CLAUDE_V3 §N and from there on the text.
- Lint (tools/check_docs.py), the file one of the docs: item 1 its revision header equal to the others and its END line
  last; item 2 every ID it cites defined, none defined in it (an `- R-nn` line, a register row or a HISTORY heading
  fails), every "CLAUDE_V3_BUILT §N" in any doc naming one of its § labels; item 5 in the base comparison (a change
  raises the revision), new since a base whose tree does not list it, unreadable at one that does failing; item 6 its
  patterns; item 7 its budget and limit (Q3) on CLAUDE_V3.md's terms (a step warns, a kickoff fails on kept text) and
  the 220-character line limit. I-55 (Q4 (a)): item 4 counts every §9 STATUS's lines in the round that writes it,
  whatever the step's state; the Merged and Not verified checks stay for Done steps and new records.
- Rule texts: CLAUDE.md §0 (its table row; HISTORY binding where CLAUDE.md, CLAUDE_V3.md or the new file cites an ID,
  since HISTORY's own header names only the first two and never changes; the precedence of Q6), §5 items 1 (the docs
  Claude Code writes), 4 (every header a target), 5 (a third header), 10 (built facts into the new file's sections, targets and decisions into
  CLAUDE_V3's), 12 (its limits; moves from either file into HISTORY; 125 KB), §7 (the doc lint, then one pointer to
  CLAUDE_V3_BUILT §4.2, so CLAUDE.md stays under 20,000 bytes) and §8 (the resume rule reads it); CLAUDE_V3 §0's read
  order and §4's heading; D-35 (Q5) with its record; `[I-55 CLOSED]`.
Out of scope (home): HISTORY's existing text (append-only); any other compaction (the next kickoff, item 12); the
  registers' content; code and its tests but the lint's; CI workflows (.github/); the claude.ai Project copies (the
  owner, after the merge, §0); CLAUDE_V1.md and CLAUDE_V2.md.
Acceptance criteria:
- AC-1 [unit] tests first, each failing on the r39 lint (output recorded): the new file through item 1 (a header
  revision unlike the others; no END line), item 2 (an ID it cites undefined; an ID it defines; a "CLAUDE_V3_BUILT §N"
  without that label), item 5 (absent at a base whose tree does not list it: passes; listed but unreadable: fails;
  changed without a revision bump: fails), item 6 (a key in it) and item 7 (a long line; over its limit inside a step:
  warns; a kickoff keeping it over its limit: fails).
- AC-2 [unit] (I-55) an In progress or In review §9 STATUS of 16 counted lines fails item 4, one of 15 passes, Later
  evidence never counts; failing first on the r39 lint.
- AC-3 [unit] the restored limits: a kickoff keeping CLAUDE_V3.md over 135 KB fails, a plan over 125 KB warns, no
  message says "temporary"; the Q11 tests of `[DOC r33]` adapted first.
- AC-4 [static] the move: a table of every block (from, to, lines, bytes, SHA-256), each `cmp`-equal at both ends; one
  pointer per section; no ID's definition moved (items 2 and 5); every "CLAUDE_V3_BUILT §N" resolving (item 2).
- AC-5 [static] the rule texts: CLAUDE.md §0, §5, §7 and §8; CLAUDE_V3 §0 and §4; D-11's row and D-35's (Q5) and
  its record; I-55 closed; `git grep` finds "temporary until S-39" only in HISTORY.
- AC-6 [static] doc lint PASS against d3d6891 (CI's base; CLAUDE_V3.md's kept text ≤ 135 KB) and the default base;
  pytest with `-X warn_default_encoding` green (test_repo_hygiene.py and test_redact.py unchanged); ruff, format and
  mypy clean; `git status --short` only Touches; the R-12 count; [manual] the owner reports both CI jobs green.
- AC-7 [static] a fresh general-purpose subagent given only "Read CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md fully —
  expect r40" names the Now step and its ACs, the request contract's fields, the attempt timeout, the backend checks
  and the eval run's command and where each lives, as S-02's and S-36's AC-4 did; its answer is in the report.
- AC-8 [manual] the owner reads both files once and confirms that nothing reads as lost or misplaced.
Evidence to show: the AC commands with output; the block table; both files' sizes and kept text; the R-12 count.
Rollback: revert the PR: the blocks return byte-equal, the new file goes, the lint and its tests return to r39; no code,
  data, dependency or CI change; once a later step writes into the new file, undoing the split is a step of its own.
Stop conditions: a listed block not found exactly once, or not byte-equal after its move; a block that could move only
  paraphrased; an ID definition that would have to move; any HISTORY change but appended entries, or any to
  CLAUDE_V3_HISTORY.md; a CI workflow change, a dependency or a lint beyond the standard library and Python 3.9 (R-26,
  R-31); a test outside the lint's needing a change; a doc that contradicts the code, met while moving (R-06). R-12 and
  the doc sizes are never stop conditions: should CLAUDE_V3.md keep more than 135 KB from d3d6891 after the moves, the
  round finishes the rest, keeps 145 KB and 160 KB and reports.
Touches (expected): tools/check_docs.py; backend/tests/unit/test_check_docs.py (the Q11 tests, I-55) and
  test_check_docs_built.py (new, R-31); CLAUDE_V3_BUILT.md (new; a whole-file write, CLAUDE.md §5 item 1); CLAUDE.md
  (header, §0, §5 items 1, 4, 5, 10 and 12, §7, §8); CLAUDE_V3.md (header, §0, the moves and pointers in §3 and §4, §5's
  D-11 row and D-35's, §6 S-39, §7 I-55, §9 S-39's STATUS); CLAUDE_V3_HISTORY_2026Q4.md (`[D-35]`,
  `[I-55 CLOSED]`, `[DOC r40]`). Must not touch: CLAUDE_V3_HISTORY.md, CLAUDE_V1.md, CLAUDE_V2.md, backend/ but those
  two test files, eval/, data/, .github/, .claude/settings.json, backend/.env, pyproject.toml, uv.lock, the §4.2 V2
  runtime.
Rounds (R-12; Q7 (a) of `[DOC r40]`): one build round of about 750 counted lines with the docs: the lint about 140, its tests about
  350 (test_check_docs_built.py about 260), the docs about 260 (rule texts, pointers, D-35 and its record,
  `[I-55 CLOSED]`, the STATUS, `[DOC r40]`); the verbatim move (about 25 KB, some 290 lines out of CLAUDE_V3.md and into
  the new file) excluded as a verbatim move (R-12; as `[DOC r18]` counted the §7 move, confirmed in `[DOC r19]`); over
  R-12's about 600 and perhaps near 1,000 (S-37's round 1 ran 1.3 times its estimate), never a stop.
STATUS · written 2026-11-17 on v3-step-39-split-current-truth · one round, In review
Merged: PR #31 · d13da69 · 2026-11-17
Result: CLAUDE_V3.md keeps the plan and CLAUDE_V3_BUILT.md the current truth (31 blocks, 25,266 bytes, moved verbatim), read after it at every
  kickoff; the lint reads it; D-35 supersedes D-11; CLAUDE_V3.md's 125 KB and 135 KB are back; I-55 closed
Evidence: - [unit] AC-1 test_check_docs_built.py 19; AC-2 3 and AC-3 3 in test_check_docs.py; 25 failing first on the r39 lint, which printed
  "→ PASS", the positive cases passing on both · [static] AC-4 the block table (`[DOC r40]`): 31 blocks `cmp`-equal, each once in 782f32c's
  CLAUDE_V3.md, 13 pointers; AC-5 the rule texts, D-35, `[I-55 CLOSED]`; AC-6 doc lint PASS against d3d6891 and the default base, pytest
  1,204 passed, ruff, format, mypy (99 files), `uv lock --check`; AC-7 a fresh subagent's answer (the report) · R-12 851 counted
Not verified: AC-8 (the owner's read); CI (the owner reports both jobs); AC-7 not re-run after the fixes it prompted (`[DOC r40]`)
Deviations from spec: the built file read when present, as HISTORY's continuations are, so the older tests' three-file sets stay; CLAUDE.md §7 one pointer
Scope proof: `git status --short` and the untracked files → the Touches; untouched: CLAUDE_V3_HISTORY.md, CLAUDE_V1.md, CLAUDE_V2.md, backend/ but
  the two lint test files, eval/, data/, .github/, backend/.env, pyproject.toml, uv.lock, the V2 runtime
Current-truth updates: CLAUDE_V3_BUILT §3 and §4 (moved); CLAUDE_V3 §0, §3.1, §4's heading, §8, I-05, the S-12 outline     Rules/decisions: D-35,
  D-11 superseded; CLAUDE.md §0, §5 items 1, 4, 5, 10 and 12, §7, §8     Follow-ups: closed I-55
Later evidence (r41, 2026-11-21): CI green on backend-linux and backend-windows for the build round's commit 582e8ca on PR #31
  (owner, 2026-11-17); AC-8 by the owner's review and merge (owner, 2026-11-17)

## [DOC r41] 2026-11-21 — S-12 spec round: kickoff (S-39 Done and archived); the ds@v2 method, E1 and D-05; the S-12 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-12-eval-harness at d13da69, equal to `origin/v3` and to its
  origin branch, clean, docs at r40. `git fetch`: S-39's PR #31 is merged into `v3` as a merge commit (d13da69,
  2026-11-17 15:52 +0300, "Merge pull request #31 from MB-1424/v3-step-39-split-current-truth"; parents d3d6891, the
  previous `v3` tip, and 582e8ca, the build round's commit, whose tree it equals); no step is In progress or In review
  on another branch.
- State changes: S-39 In review → Done (Merged: PR #31 · d13da69 · 2026-11-17); S-12 Proposed → Planned (this spec
  round; the §9 spec replaces its §6 outline); header Now S-12 (Planned), Next S-14 (the lowest-# Proposed or Planned
  step that is not an owner step).
- S-39's STATUS before the move: the Merged line filled; "Later evidence (r41, 2026-11-21): ..." appended (A.2) with the
  prompt's facts, CI green on backend-linux and backend-windows for 582e8ca on PR #31 and AC-8 by the owner's review
  and merge (owner, 2026-11-17); it keeps 14 counted lines, which lint item 4 checks in the new record.
- Archival (item 9): `[S-39 RECORD]` (141 lines with its heading, 14,938 bytes, SHA-256
  2dc3ff37b0221ccab8e42f1702a4a484d7233cdba96251a36a531c0de29e7b49) moved verbatim, just above this entry; it equals §9
  lines 910–1046 at d13da69 but for the two kickoff edits above (a diff shows those lines only).
- Read for this round, as the prompt asked: CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md to their END lines and this
  file (3,006 lines at r40) in full, by this session; the frozen CLAUDE_V3_HISTORY.md (4,716 lines) in full by three
  read-only subagents (1–1521; 1522–3031; 3032–4716), each quoting every passage on S-12's topics (the harness, ds@v1
  and ds@v2, the references and how they were made, the V2 baseline, the ledger rows, data and privacy, D-05, D-25,
  D-30, D-31, Claude Code sessions); this session read their quotes, not that file. None conflicts with this round
  beyond what the spec settles or the questions below raise: D-25's and §3.1's "proofread" wording (Q9); K-89's "a
  model output never becomes ground truth unchecked" (Q9); the photos HEIF and over 8000 px (Q3); a shared misreading
  favouring the Opus candidate (Q14); HISTORY's row K-73 printing real values (Q15); the Fable session and K-211's
  "Claude Code runs on Opus" (Q11); D-30's "every model call ... goes to the Anthropic API" and I-41's adapter rule,
  read as binding the app's and the eval's calls, not reference-making (the spec's Decided); MF-06's PP-OCRv5 drafts
  of the bilingual pages, replaced by the method; V2's page order for the baseline's split (VC-35).
- Compaction (item 12): after item 9, CLAUDE_V3.md held 119,817 bytes (962 lines), under its 125 KB budget and 135 KB
  limit; CLAUDE_V3_BUILT.md 27,186 bytes, under its 40 KB budget; CLAUDE.md 19,914 bytes, under its 20,000-byte limit:
  no block moved. Sizes at the kickoff's end: CLAUDE.md 19,914 → 19,914 bytes (116 lines); CLAUDE_V3.md 134,421 →
  119,817 bytes (1,100 → 962 lines); CLAUDE_V3_BUILT.md 27,186 → 27,186 bytes (267 lines).
- The ds@v2 method (owner, 2026-11-17; recorded here 2026-11-21), answering E1 of `[DOC r40]` and in place of
  `[DOC r40]`'s method, in substance, cited "the ds@v2 method of `[DOC r41]`" and its points 1 to 6:
  1. Two blind transcriptions from the photos, each by a separate Claude Code session with no access to the other's
     output: one with the Claude Fable model, one with Claude Opus. Fable is used here only as a transcription tool
     inside Claude Code; it is not a candidate model of the app, and this does not change D-30, D-31 or Q15 (b) of
     `[DOC r33]`.
  2. Code compares the two transcriptions and, for the metadata fields, ds@v1's reference as a third source. Where all
     available sources agree, the value is accepted; where any disagree, the value goes to the owner on a comparison
     page (the photo's path, each source side by side, the differences highlighted), and the page records each
     decision.
  3. A random sample of 3 abstract pages, drawn with a recorded seed after the drafts exist, is checked by the owner in
     full, whatever the sources say, to catch errors both models share.
  4. S-37's outputs are not a source (they come from the candidate models under test).
  5. Drafts and decisions live only in the gitignored eval/local/ds-v2/ (R-10); ds@v1 (eval/item*/) is never edited
     or deleted; S-12 writes ds@v2 beside it only after the owner's adjudication.
  6. The remaining risk, recorded honestly: a value both models and ds@v1 get wrong the same way passes unseen; the
     random sample estimates how often that happens.
  - E1 is answered by point 2: ds@v1 is a source for the metadata only, never for a page (its abstracts were Claude
    transcriptions, K-74), so neither E1 (a) nor (b) applies; each page is compared between the two drafts and may
    fall in the sample.
  - Applied in place (CLAUDE.md §5 item 7; S-12 is not Done): I-05 (the method, E1, the open items, the risk) and the
    S-12 outline, which the §9 spec replaces; §7's owner queue. Gone with `[DOC r40]`'s method: its single Claude Code
    draft at high effort, its comparison with S-37's outputs and its owner check of every value without an
    independent source.
- D-05 (the prompt's point 2), checked against its row, its record (`[D-05]`; decision e of `[DOC r3]`; A46 of
  `[S-36 FINDINGS]`) and every approval under it: D-05 covers sending the photos to Anthropic in substance (the
  provider; its basis, the names and abstracts already public on the library website), but not this channel as
  approved so far. Each sending had its own approval naming its run (item04: decision 3 of `[DOC r30]`; 06, 15 and 11:
  Q9 (a) of `[DOC r33]`; all 15 for S-37: `[DOC r36]`), each through the API under commercial terms (§4.10: no
  training by default, deletion within 30 days); the drafting sessions run on the owner's subscription, a consumer
  account, whose data trains Anthropic's models when the owner's setting allows it and is then kept 5 years (30 days
  when it does not; code.claude.com's data-usage page, read 2026-11-21); and five abstract headers print an ID-like
  number (01 to 04 and 10; VC-20; the flag of `[DOC r36]`), the kind of content D-05's revisit trigger names. Raised
  as Q1; D-05's row unchanged.
- The S-12 spec (§9), drafted from its §6 outline (removed, not Done: 9 lines, 1,093 bytes, SHA-256
  77a6975dca782e1560b6d51579427e664b3680d30a22bdbd40264bf03eb921dc; git keeps it), I-05, field-contract@v1, §0's
  spec-round rules, the readers' quotes and the prompt's points; the ledger rows (both HISTORY files searched for
  "S-12", "§3.1", "§3.3", "§3.5", "I-05", "ds@v2", "rescore", "baseline", "manifest" and "reference", with the
  subagents' quotes; the rows homed to S-12 by name are K-89, NC-21, M5 and MF-06), each cited under Decided or Out of
  scope with its home. Read-only checks for it (R-10: keys, types, names and counts only): the 15 expected.json files'
  keys and types; the 48 photos' names (18 abstract pages: two on 01, 05, 06, 08, 09 and 12, none on 13 to 15); V2's
  actual/ocr.json keys; eval/local/'s contents by name and the S-37 check page's structure (a static page of cards per
  item and field, no script); the S-37 run's raw/results.jsonl keys; the code S-12 builds on (evals/*.py, the v0
  prompts, pyproject's mypy files); the lint.
- The workload estimate (the spec's Why now; counts only, R-10; S-37's outputs read only for it, never a source, point
  4): Sonnet's and Opus's outputs of S-37's run (medium, run 1, the cover variant) compared by the method's agreement
  rule: page texts differed on 9 word spans of 14 pages (7 on one page, 2 on another), headers on 3 of 14, keywords on
  none (every Sonnet and Opus pair of a page: a median of 0 spans, at most 7); metadata on 1 value (a title's main
  part); where both agreed, ds@v1 after S-04's reference side differed on 29 values (year 9, title 5, supervisors 5,
  college 4, department 4, author 2). Expected for ds@v2 (unverified: Fable and Opus in Claude Code, on whole pages and
  halves, may differ more or less): about 31 metadata decisions (those 29, about 1 between the drafts, item14's
  forced year; range about 25 to 45) and about 16 on the pages (about 12 word spans, 4 headers, 0 to 2 keywords; range
  about 8 to 45): about 47 decisions in all (range about 35 to 90), plus the 3 sample pages; about 1 hour 10 minutes of
  the owner's time (range about 50 minutes to 2 hours 30), at about 30 seconds a metadata decision, 45 a word span, a
  minute a header, about 10 minutes a sample page and 10 minutes to begin. Round 2 reports the real counts first.
- External facts verified (pages read 2026-11-21 through a fetch tool by two subagents, quotes as returned):
  https://code.claude.com/docs/en/model-config ("Fable 5.2: run `/model fable`, or launch with `claude --model
  fable`"; "Fable 5.2 requires Claude Code v2.1.321 or later"; "Depending on your plan and seat tier, Fable usage can
  bill to usage credits instead of drawing on your plan's included limits"; "In interactive sessions, Claude Code can
  show a Fable usage-credits consent prompt", never with `-p`; the model shown "In `/status`"; `--effort`, Fable's
  levels low, medium, high, xhigh and max); https://code.claude.com/docs/en/cli-reference (`--model` takes an alias
  such as `opus` or `fable` or a full name; `--settings`, "Path to a settings JSON file or an inline JSON string";
  `--disallowedTools`); https://code.claude.com/docs/en/tools-reference (Read returns PNG, JPEG, GIF and WebP as
  visual content, "resizes and recompresses large images", and "refuses a file whose extension it treats as binary,
  such as ... `.heic`"); https://code.claude.com/docs/en/data-usage (consumer accounts, Max included: data trains new
  models "when this setting is on (including when you use Claude Code from these accounts)"; retention 5 years when
  allowed, 30 days when not; commercial and API: 30 days; transcripts in plaintext under `~/.claude/projects/` for 30
  days; `/feedback`, `/bug` and `/share` transcripts kept 5 years); https://code.claude.com/docs/en/hooks (PreToolUse
  receives `session_id`, `transcript_path`, `cwd`, `tool_name`, `tool_input`; "Exit with code 2 to block the
  action"); https://code.claude.com/docs/en/memory (CLAUDE.md "from your current working directory and every
  directory above it"; auto memory off with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1`); one subagent read
  https://platform.claude.com/docs/en/about-claude/models/overview (`claude-fable-5-2`, `claude-opus-5-5`).
  Unverified, marked where used: hooks loaded from a `--settings` file (the hooks page lists settings files, not that
  flag; checked live with `/hooks` and the canary); whether the owner's plan bills Fable to usage credits; the size
  Claude Code resizes an image to; the sessions' duration; the privacy setting's label.
- Owner questions raised in the report, not applied (the round-1 kickoff records the answers in the S-12 spec, cited
  "of `[DOC r42]`"):
  - Q1 D-05 for the drafting sessions (above): (a) approved, the owner turning the model-improvement setting off in
    claude.ai's privacy settings before the sessions (recommended: no training and 30 days, close to the terms of
    every earlier approval); (b) approved with the setting as it is (the copies and transcripts may train models and
    are kept 5 years); (c) not approved: the method waits for another path, the owner's choice.
  - Q2 Blindness: (a) each session in its own folder behind the guard, a committed stdlib PreToolUse hook (reads only
    its folder and the three binding docs, writes only its drafts/, two git commands, everything else refused, every
    call logged), checked by the canary and by `check` over both logs (recommended: enforced and evidenced, not only
    asked; about 250 lines with tests); (b) the instruction with Claude Code's own deny rules on the command line
    (`--disallowedTools` for Bash and the web tools, Read denies for the other folder, eval/item*/, eval/runs/ and
    HISTORY), checked by searching the second session's transcript for the first folder's name (less code; Read denies
    reach Grep and Glob only "best effort", and the transcript's format is internal); (c) the instruction alone.
  - Q3 The images a session reads: (a) per photo the whole page uncropped and, for the 18 abstract pages, also their
    top and bottom halves overlapping by 10%†, each at Claude's high-resolution cap (2,576 px, 4,784 visual tokens):
    84 images a session (recommended: dense pages read at more pixels, the whole page kept for order, no crop that
    could hide print from both the references and the app); (b) the whole pages only (48 images, fewer pixels on dense
    pages); (c) the app's own normalized images, cropped by D-33 (what the candidates read; a crop error would hide in
    the reference and the outputs alike).
  - Q4 A decision on a page's text: (a) one per differing word span, shown with a few words around it (recommended:
    the owner checks a few words against the photo); (b) one per page's text (a draft's whole text picked, or typed).
  - Q5 The sample: (a) the seed taken from the two drafts' SHA-256, so no one picks it, and any shared error found
    makes `write` wait for the owner's choice with the number in hand: the other 15 pages read in full, 3 more drawn,
    or the rate recorded and accepted (recommended); (b) a seed the owner names once the drafts exist, and any shared
    error means every page read in full, decided now.
  - Q6 Where ds@v2 lives: (a) a sibling tree, eval/ds-v2/itemNN/expected.json, with eval/manifest.json, the photos
    staying in eval/itemNN/ (recommended: ds@v1's 63 files stay byte-equal to v2-final, which one `git diff` shows);
    (b) eval/itemNN/expected.v2.json beside each expected.json.
  - Q7 The baseline's abstract scoring (§3.3): (a) per page on the whole page, header, text and keywords joined, for
    V2's outputs, the candidates and the references alike (recommended: one ruler and no person cutting V2's outputs;
    edit_burden@v1 measures the abstract field, its text alone, apart); (b) on the text alone, V2's 17 pages cut to
    it by the owner (a person's cuts join the ruler; about 30 minutes more).
  - Q8 B_meta: (a) V2's values scored as stored under field-contract@v1 (its ranks, one supervisor text, stored year
    and college form count as they read), the reference side never applied to an output (recommended: §3.3's same
    ruler; a low B_meta leaves G-M's 80% floor binding); (b) the reference side's rules applied to V2's outputs too,
    so B_meta measures reading over V2's older conventions.
  - Q9 D-25's "per-page, proofread abstract references", §3.1's "every abstract page proofread by a person ...; a model
    output never becomes ground truth unchecked" and K-89's ledger wording: under the method a value both drafts (and,
    for the metadata, ds@v1) agree on is accepted unread by a person, who reads the disagreements, the forced units and
    3 pages in full: (a) D-25's row and §3.1's bullet amended in place to the method at the round-1 kickoff, the row's
    state naming the owner's date, as D-31's row took Q4 (a) of `[DOC r33]` (recommended: the owner's decision is
    explicit, its risk recorded and estimated); (b) a new D-row superseding D-25, the methodology restated; (c) D-25
    and §3.1 kept: the owner reads all 18 pages in full after the comparison (about 2 hours more).
  - Q10 Rounds and R-12: (a) four build rounds (about 1,100, 1,230, 1,430 and 300 counted lines with the docs),
    round 3 possibly during the adjudication, ds@v2's generated references and manifest (about 1,100 lines) reported
    apart like eval/runs/ artifacts (recommended); (b) three build rounds, 2 and 3 together (about 2,660, one session
    fewer, the harness waiting for the drafts); (c) four rounds, ds@v2's files counted in full.
  - Q11 §0's "Claude Code (on an Opus model: owner rule)" (K-211): (a) the Fable session recorded as the owner's
    exception in the S-12 spec and this entry, §0 unchanged (recommended: the rule stays general, the exception has one
    home); (b) §0 amended to name it.
  - Q12 The sessions' effort: (a) `--effort high` for both (recommended: `[DOC r40]`'s method named high, and one
    level keeps the drafts comparable); (b) `max` for both (slower, more of the plan's usage); (c) each model's default.
  - Q13 ds@v2's committed page headers, 5 of which print an ID-like number (01 to 04 and 10, as ds@v1's references do,
    VC-20): (a) committed as R-10's eval/ exception allows, headers as printed (recommended: whole-page scores need the
    header; I-13 decides the history before the repository is shared); (b) committed with those digits masked by a
    rule in code, the header scored without them; (c) ds@v2 kept gitignored like the drafts until I-13.
  - Q14 A proposed I-row (risk, M): ds@v2 comes from two Claude models, one of them Opus 5.5, an S-15 candidate, so a
    misreading both share favours Opus over Sonnet and lowers V2's bar where print is ambiguous, while §3.1's S-15
    adjudication checks only spans where every candidate and V2 agree against the reference: (a) added, next action
    S-15's spec round (its A.3: also check spans where Sonnet and V2 agree against the reference) (recommended); (b)
    dismissed, the sample's estimate covering it.
  - Q15 R-10 and HISTORY: the ledger row K-73 prints two college names of item01 (ds@v1's and the cover's), real eval
    content in a doc that HISTORY's append-only rule keeps: (a) recorded under I-13, the history question, the guard
    keeping the drafting sessions out of HISTORY (recommended); (b) a new I-row (debt, L); (c) dismissed (institutional
    names, no personal data).
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-12 outline, replaced by the §9 spec; I-05 (the method;
  its per-page clause, which said every page proofread against its image, now pointing to Q9; the baseline's
  scoring to Q7); §7's owner queue.
- Current-truth updates (item 10): none in a spec round (§3.1's and §3.3's targets wait for Q7 and Q9).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §6 rows S-12 and S-39, the S-12 outline (removed); §7 owner queue,
  I-05; §9 S-39 (archived), S-12 (spec added). CLAUDE_V3_BUILT.md: header. This file: `[S-39 RECORD]` and this entry.
  State changes: S-39 In review → Done; S-12 Proposed → Planned.
- Checked and left unchanged: D-05 (Q1); D-25's row and §3.1's ds@v2 bullet (Q9); §0's Opus rule (Q11); §3.3's open
  choice of scoring (Q7); D-30 and D-31 (point 1); I-39 (S-12 makes no API call; the credit's expiry on 2026-12-06
  binds S-14); the S-14 and S-15 outlines; .gitignore (eval/local/ ignored since S-09); CLAUDE.md's rules; the code.
- Dismissed (the readers' findings that the docs already settle):
  - dismissed: "nothing makes eval/local/ ignored" — .gitignore has ignored it since S-09.
  - dismissed: "which photo is the title page is unverified" — `[DOC r11]` found inner.jpg the title page on all 15.
  - dismissed: "item10's abstractEN.jpg must be decided before transcription" — Q11 (a) of `[DOC r40]`: not restored.
  - dismissed: "field-contract@v1 was still unfinished" — every I-04 item is answered (`[I-04 CLOSED]`, `[DOC r27]`).
  - dismissed: "1 − CER is undefined on an empty reference" — VC-18's semantics, built in S-04's scorers.
- Documentation domains: code.claude.com, platform.claude.com
- Size at the end: CLAUDE_V3.md 142,844 bytes and 1,184 lines, over its 125 KB budget and 135 KB limit through this
  round's own text (the S-12 spec, 23,791 bytes), which item 12 allows inside the step (the lint warns), keeping 114,335
  bytes from d13da69; CLAUDE_V3_BUILT.md 27,186 bytes and 267 lines; CLAUDE.md 19,914 bytes and 116 lines;
  CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 3,341 lines.

## [DOC r42] 2026-11-21 — S-12 build, round 1 of 4: owner answers Q1–Q15; D-25 amended, I-58; the drafting kit; `prepare` run

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-12-eval-harness at ac47f38 (the spec round's commit,
  pushed), equal to its origin branch, clean but for the gitignored backend/.env; docs at r41, as this session wrote them
  (ac47f38's numstat against d13da69 equals the spec round's: CLAUDE.md +1/−1, CLAUDE_V3.md +234/−150,
  CLAUDE_V3_BUILT.md +1/−1, this file +335/−0; sizes 19,914, 142,844, 27,186 and 339,082 bytes); `git fetch`:
  `origin/v3` still d13da69, so no merged step to record and nothing to archive. S-12 Planned → In progress (definition
  of ready, A.1: S-11 Done; I-05's method decided, the ds@v2 method of `[DOC r41]`, and Q1 to Q15 answered below, so what
  I-05 still needs is S-12's own work; every AC tagged; rollback and stop conditions filled in; the ledger rows cited).
  No new step begins, so item 12 only reports sizes: CLAUDE_V3.md 142,844 bytes at r41, over its 135 KB limit inside the
  step through the S-12 spec (it warns); CLAUDE.md 19,914 bytes; CLAUDE_V3_BUILT.md 27,186 bytes.
- Read for this round: CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md (to their END lines) and this file at r41, as this
  session wrote them after reading r40 in full in the spec round, committed unchanged as ac47f38; CLAUDE_V3_HISTORY.md
  unchanged since d5f94ad (frozen; read in full in the spec round by three read-only subagents, `[DOC r41]`); re-read for
  this round: the S-12 spec, D-05, D-25, §3.1, §3.3, I-05, I-13, and the code the round builds on
  (libtool/images/{decode, sizing, normalize}.py, libtool/extraction/schemas.py and the v0 prompts, evals/image_check.py,
  settings.toml's `[images]`).
- Owner answers to Q1–Q15 of `[DOC r41]` (owner, 2026-11-21), in substance, each cited "of `[DOC r42]`":
  - Q1 (a): D-05 approves sending the photo copies to Anthropic through the owner's Claude Code subscription for the two
    drafting sessions, with claude.ai's model-improvement setting turned off by the owner before the sessions, which the
    owner confirms at the session prompt (read here as a sentence of the text the owner pastes into each session).
  - Q2 (a): the guard hook plus the canary, `check` reading the logs.
  - Q3 (a): whole pages plus the top and bottom halves of the 18 abstract pages.
  - Q4 (a): one decision per differing word span.
  - Q5 (a): the sample's seed from the two drafts' SHA-256; `write` waits for the owner if a shared error appears.
  - Q6 (a): eval/ds-v2/itemNN/expected.json plus eval/manifest.json.
  - Q7 (a): whole-page scoring for V2, the candidates and the references alike.
  - Q8 (a): V2's values scored as stored.
  - Q9 (a): D-25's row and §3.1 amended in place now, in line with the ds@v2 method.
  - Q10 (a): four build rounds; ds@v2's generated files reported apart.
  - Q11 (a): the Fable session is the owner's exception, recorded in the spec and here; §0 unchanged.
  - Q12 (a): effort high for both sessions.
  - Q13 (a): the page headers committed as printed.
  - Q14 (a): the I-row (risk, M) on Opus reference bias added, next action S-15's spec round: I-58.
  - Q15 (a): K-73's college names recorded under I-13.
- Applied in place (CLAUDE.md §5 item 7; S-12 is not Done): the S-12 spec (its decision line, Goal, Decided's header
  and its Blindness, Photos, Sources, Units, Sample and ds@v2 items, the Harness's Q7 and Q8, the Ledger's K-89, the
  Drafting steps 1 and 2 and the paste, which now carries the owner's D-05 confirmation, Open for proposal, AC-2, AC-7,
  AC-11, Stop conditions, the pre-registration and Rounds); D-25's row (Q9 (a): its state "Accepted (explicit,
  2026-10-16; I-02; ds@v2's check 2026-11-21)" and "references checked by the ds@v2 method" in place of "proofread
  references"); §3.1's ds@v2 bullet (Q9 (a), Q6 (a); `photo` in `abstract_pages`); §3.3 (Q7 (a), Q8 (a)); I-05 (Q7
  (a), Q9 (a), I-58, its next action); I-13 (Q13 (a), Q15 (a)); I-58 added (Q14 (a)); §7's owner queue; §6 S-12.
- Corrected in place too: the spec round had cited `[DOC r28]`'s Q3, Q6 and Q12 and `[DOC r41]`'s questions alike as a
  bare "Qn"; the spec now names `[DOC r28]` where it means it, and its Decided header says that a bare "Qn (a)" is one
  of the answers above.
- Built in round 1 (S-12 STATUS "round 1 of 4, In progress"):
  - Tests first: with tests/unit/test_ds_v2_{guard, prepare, drafts}.py in place and no code, pytest stopped at 3
    errors during collection, each "ModuleNotFoundError: No module named 'evals.ds_v2'". After the code, two errors of
    the tests' own were fixed (a phrase checked across a line wrap; an image left open, which pytest's warnings-as-errors
    caught); then all 59 passed.
  - evals/ds_v2/__init__.py (49 lines): the layout (eval/local/ds-v2/: index.json; per session INSTRUCTION.md, images/,
    drafts/; guard/ with each session's settings file and log and the canary), SESSIONS, FAMILY and HALF_SHARE (0.55†:
    the halves overlap by a tenth of the page).
  - evals/ds_v2/instruction.v1.md (107 lines, SHA-256 b9ae99cbb208594f…): INSTRUCTION.md v1, written from the spec's
    list (the canary; the title page first, each field's photo; MetadataV1's nine fields; names space for space without
    labels, titles, ranks, degree suffixes or position lines; `date_printed` as printed and the year rule; every printed
    form of college and department; per abstract photo `page_status`, `header`, `text`, `keywords`; never a page number,
    stamp, seal, handwriting or library label; tashkeel left out; the format, the resume rule, the report). It quotes
    only Arabic label words that S-11's v0 prompts quote (a test).
  - evals/ds_v2/guard.py (174 lines, standard library only): the PreToolUse hook. `decide` allows a Read of the
    session's folder or of CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md, a Glob or Grep inside the folder (a Grep of
    those docs too), a Write, Edit or MultiEdit inside drafts/, Bash only for `git branch --show-current` and `git status
    --short`, and TodoWrite; every other tool, path and command is refused, every path resolved through its symlinks and
    `..` first. `main` exits 0 or 2, and 2 on any error, a log it cannot write included; one log line per call, never
    content (a refused command by its length). `permitted` is the rule `check` re-runs on the log.
  - evals/ds_v2/prepare.py (234 lines): `prepare` refuses a folder that exists, copies the instruction byte-equal, and
    per photo decodes with S-09's decoder (upright, 8-bit RGB, no metadata), never crops, sizes by Claude's rule to the
    slot's target of the committed `[images]` table and writes the JPEG at its quality into both sessions' folders, an
    abstract page also as its top and bottom halves; then the canary, each session's settings file (the hook with
    `onFailure: "block"` and a 30 s timeout, auto memory off) and index.json; it checks that every photo's SHA-256 is
    the same after as before. Settings come from settings.toml alone (`load_settings(..., None, {})`, never
    backend/.env, R-11).
  - evals/ds_v2/drafts.py (168 lines): `check` validates each draft's keys, item, model family, `sources`, `pages` (one
    per abstract photo, in name order) and fields through S-11's MetadataV1 and AbstractPageV1, naming error locations,
    never input; it checks each session's instruction copy, and each guard log: the canary refused before any draft was
    written, and every allowed line through guard.permitted. Counts and file names only.
  - evals/ds_v2/__main__.py (56 lines): `-m evals.ds_v2 prepare|check`.
  - Tests: test_ds_v2_prepare.py 10 (AC-1 3, AC-2 7), test_ds_v2_guard.py 28 (AC-3), test_ds_v2_drafts.py 21 (AC-4);
    synthetic photos (JPEG and HEIF, EXIF orientation 6), hook inputs, drafts and logs in temporary folders (R-10).
    The symlink cases are a test of their own, skipped where the OS creates no symlinks (CI's Windows runner may
    not), and no path assumes `/` separators.
  - `prepare` on the real photos, once (2026-11-21; `.venv/bin/python -X warn_default_encoding -m evals.ds_v2
    prepare`, 41 s): 15 items; 48 photos (15 title pages, 15 covers, 18 abstract pages); 84 copies a session (48 whole,
    36 halves), the same bytes in both sessions; whole pages 1449 x 2576 px at 4,784 visual tokens, halves 1947 x 1904
    at 4,760 (about 1.34 times the whole page's width); 42,749,481 bytes a session; every photo's SHA-256 the same after
    as before (also a hash of eval/item*/'s files before and after: equal); `git status` showed no tracked change and
    eval/local/ds-v2/ ignored (.gitignore line 29).
  - The hook as configured, run outside Claude Code on synthetic calls with its `--log` pointed at a file in the
    session's scratchpad, so the real logs stay empty for the sessions: for each session the canary, the other
    session's folder and ds@v1's expected.json refused (exit 2), its own INSTRUCTION.md read and a draft written
    allowed (exit 0); eval/local/ds-v2/guard/ holds no log yet.
  - The installed CLI (read-only): `claude --version` 2.1.322 (Fable 5.2 needs 2.1.321 or later), the standalone CLI at
    ~/.local/bin; `claude --help`: `--model` takes an alias such as 'fable' or 'opus', `--effort` the levels low to
    max, `--settings` a settings file; `--bare` skips hooks, so the guide forbids it.
  - Results: ruff "All checks passed!"; format "110 files already formatted"; mypy "Success: no issues found in 107
    source files"; pytest 1,263 passed (1,204 at r40; 59 new); `uv lock --check` (backend/.tools/uv 0.13.5) "Resolved
    32 packages", no change; doc lint PASS.
  - R-12 (reported, never a stop): code 681 (evals/ds_v2/'s five modules), the instruction 107, tests 816, docs 269: the
    round 1,873 counted lines, counted alike (no V2 port, no verbatim move), against the spec's about 1,100 (1.7 times;
    S-37's round 1 ran 1.3), over R-12's about 600.
- The owner's session guide: eval/local/ds-v2/SESSIONS.md (gitignored; the round's report holds it in full).
- External facts verified (pages read 2026-11-21 through a fetch subagent, quotes as returned):
  https://code.claude.com/docs/en/hooks (a PreToolUse group `{"matcher": ..., "hooks": [{"type": "command", "command":
  ...}]}`; `"*"`, `""` or no matcher "Match all"; `tool_input` of Read `file_path`, Write `file_path` and `content`,
  Glob `pattern` and `path`, Grep `pattern`, `path` and `glob`, Bash `command`; "Blocking error: your hook exits 2";
  "Non-blocking error: your hook exits with any other code, or fails in some other way ... The action goes ahead,
  except for hooks whose failure blocks the action, for example a hook with `onFailure` set to "block""; a command
  hook's default timeout 600 s; hooks also fire for MCP tools and inside subagents; `/hooks` lists each hook with its
  source); https://code.claude.com/docs/en/vs-code ("The extension bundles its own copy of the CLI ... for the chat
  panel. To run `claude` in VS Code's integrated terminal, you also need the standalone CLI install.");
  https://code.claude.com/docs/en/settings-reference (`autoMemoryEnabled` "Turn auto memory off or on"). Unverified,
  marked where used: hooks loaded from a `--settings` file (the docs list settings files, not that flag: `/hooks` and
  the canary check it live at each session's start); whether the owner's plan bills Fable to usage credits; how the
  refusal looks in Claude Code's screen.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (the kit and `prepare`'s run), §4.2 (the files, the commands),
  §4.14 (the tests).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.1; §3.3; §5 D-25; §6 row S-12; §7 owner queue, I-05, I-13,
  I-58 (added); §9 S-12 (corrected; STATUS). CLAUDE_V3_BUILT.md: header; §3.1; §4.2; §4.14. This file: this entry.
  State changes: S-12 Planned → In progress; D-25 stays Accepted, its row amended (Q9 (a) of `[DOC r42]`, owner,
  2026-11-21); I-58 opened (Q14 (a)).
- Checked and left unchanged: D-05's row (Q1 (a) is an approval within it, as decision 3 of `[DOC r30]`, Q9 (a) of
  `[DOC r33]` and the S-37 approval of `[DOC r36]` were); §0 (Q11 (a)); D-30 and D-31; .gitignore (eval/local/ ignored
  since S-09); libtool/ and the prompts (no change); CLAUDE.md's rules.
- Dismissed: none.
- Documentation domains: code.claude.com
- Size at the end: CLAUDE_V3.md 146,942 bytes and 1,205 lines, over its 125 KB budget and 135 KB limit inside the step
  through S-12's spec and STATUS (the lint warns), keeping 133,164 bytes from ac47f38; CLAUDE_V3_BUILT.md 28,360 bytes
  and 278 lines; CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 3,470 lines.

## [DOC r43] 2026-11-21 — S-12 build, round 1 of 4, its fix: CI's backend-windows failure; relative keys POSIX; the guard's patterns

- Kickoff (CLAUDE.md §5 items 0 and 12): branch v3-step-12-eval-harness at c9f98c7 (round 1's commit, pushed), equal
  to its origin branch and to Draft PR #32's head (`git ls-remote`: refs/pull/32/head), clean but for the gitignored
  backend/.env; docs at r42, as this session wrote them (c9f98c7 holds round 1's 13 files, +1,819/−54 against ac47f38);
  `git fetch`: `origin/v3` still d13da69, so no merged step to record and nothing to archive; S-12 stays In progress,
  round 1 of 4. No new step begins, so item 12 only reports sizes: CLAUDE_V3.md 146,942 bytes at r42, over its 135 KB
  limit inside the step (it warns); CLAUDE.md 19,914 bytes; CLAUDE_V3_BUILT.md 28,360 bytes.
- CI on round 1's commit (owner, 2026-11-21): backend-linux green; backend-windows 1 failed and 1161 passed (Windows,
  Python 3.14): tests/unit/test_ds_v2_prepare.py::test_both_sessions_get_the_same_bytes_and_the_index_holds_every_sha256,
  KeyError 'item01/inner.jpg' at its lookup `first[f"{item}/{copy['name']}"]`. Appended to the STATUS as Later evidence.
- The cause, from a scan of evals/ds_v2/ and its tests for every place a path becomes a string or a pattern is checked:
  - test_ds_v2_prepare.py's `_tree` keyed each file by `str(p.relative_to(root))`, which holds backslashes on Windows,
    while the test looks the keys up with "/": the failure, in the test's helper.
  - prepare.py's `_tree` had the same expression: latent, since its one use, `summary`'s check that both sessions hold
    the same bytes, compares two trees built alike on one OS; nothing writes or prints its keys.
  - guard.py's `_escapes` read a glob pattern by a leading "/", "~" or backslash and its `..` parts: a drive-absolute
    "C:/" pattern, a drive-relative "C:x" or a climb written with backslashes passed it, a gap of the guard on Windows
    (the drafting sessions run on the Mac, where Claude Code reads a backslash or a drive literally).
  - The rest holds: the index, the copies' names and the drafts' keys are plain file names; the guard's logged paths, the
    hook's command and `check`'s canary test are absolute, realpath'd native paths, compared as `Path` objects or
    realpath against realpath on one OS.
- The fix (R-28: tests first):
  - Tests first: test_ds_v2_prepare.py gains `test_relative_keys_are_posix_on_every_os` (a Windows path through
    `posix_key` on any OS, by `PureWindowsPath`, and prepare's `_tree` shown to key through it), its own tree helper keys
    through `posix_key`, and the index's names and every tree key are checked free of a separator; test_ds_v2_guard.py
    gains 9 escaping patterns, each refused by Glob and by Grep's `glob`, and a test that patterns inside the folder pass.
    On round 1's code test_ds_v2_prepare.py stopped at collection ("ImportError: cannot import name 'posix_key' from
    'evals.ds_v2'") and test_ds_v2_guard.py gave "4 failed, 34 passed" (the two drive-absolute patterns, the
    drive-relative one and the backslash climb). The new tests hold no backslash literal: the Windows forms come from
    `PureWindowsPath` and `chr(92)`, since the editing tools turn some escapes into characters (`[DOC r28]`).
  - evals/ds_v2/__init__.py: `posix_key(path, root)`, `path.relative_to(root).as_posix()`, the one place a relative path
    becomes a key; prepare.py's `_tree` keys through it.
  - evals/ds_v2/guard.py: `_escapes` reads a pattern as a `PurePosixPath` and a `PureWindowsPath` alike, on every OS:
    an escape when it starts with "~", is POSIX-absolute, has a Windows anchor (a root, a drive or a UNC share) or a
    `..` part in either reading.
  - Results: the kit's tests 70 (59 and 11 new); ruff "All checks passed!"; format "110 files already formatted"; mypy
    "Success: no issues found in 107 source files"; pytest 1,274 passed; `uv lock --check` "Resolved 32 packages", no
    change; doc lint PASS.
- What prepare wrote is unchanged, so prepare is not re-run: the fix changes no code that writes eval/local/ds-v2/
  (`_write_index`, `_write_guard`, `copies_of`, `_encode`, the instruction's copy); the index holds names and hashes only
  (132 names, none with a separator, and no backslash in the file), the guard's settings files hold absolute POSIX paths
  (no backslash), and the copies are named by plain file names; a hash of the folder's 175 files is the same before and
  after this round (cf9f714f…). The hook runs the guard script itself, so both sessions run the fixed `_escapes`.
- R-12 (reported, never a stop): code 27 (evals/ds_v2/__init__.py 9, guard.py 15, prepare.py 3), tests 70, docs 78: the
  fix 175 counted lines, counted alike, under R-12's about 600; round 1 with its fix 2,048.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §4.2 (round 1's fix).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §9 S-12 (its STATUS: the evidence and the Later evidence).
  CLAUDE_V3_BUILT.md: header; §4.2. This file: this entry. State changes: none (S-12 In progress, round 1 of 4).
- Checked and left unchanged: drafts.py (its canary check compares realpath with realpath, its other checks go through
  `permitted`); prepare's hook command (native absolute paths, right for a command line on the OS that runs it);
  eval/local/ds-v2/ (read for hashes and names only, never written); the spec and its Touches (no new file);
  CLAUDE.md's rules.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 147,353 bytes and 1,208 lines, over its 125 KB budget and 135 KB limit inside the step
  through S-12's spec and STATUS (the lint warns), keeping 146,267 bytes from c9f98c7; CLAUDE_V3_BUILT.md 28,532 bytes
  and 279 lines; CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 3,528 lines.

## [DOC r44] 2026-11-21 — S-12 build, round 1 of 4: D-05 amended for the drafting sessions; no setting precondition

- Kickoff (CLAUDE.md §5 items 0 and 12): branch v3-step-12-eval-harness at ceabdcd (round 1's fix, `[DOC r43]`), equal
  to its origin branch and to Draft PR #32's head (`git ls-remote`: refs/pull/32/head), clean but for gitignored files
  (backend/.env among them, never read); docs at r43; `git fetch`: `origin/v3` still d13da69, so no merged step to
  record and nothing to archive; S-12 stays In progress, round 1 of 4. No new step begins, so item 12 only reports
  sizes: CLAUDE_V3.md 147,353 bytes at r43, over its 135 KB limit inside the step (it warns).
- Owner decision (2026-11-21), amending D-05 and superseding Q1 (a) of `[DOC r42]`: "the theses' title pages, names
  and abstracts are public data, published on the university library's open website. The owner keeps claude.ai's
  model-improvement setting ON and will not change any account setting. Drop every precondition that the setting is
  off." R-10 stays unchanged, and the guard, the canary, `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` and the two separate
  sessions stay as they are (the owner). In `[DOC r41]`'s terms this is Q1 (b), "approved with the setting as it is":
  the sessions' conversations, with the photo copies their Reads return, may train Anthropic's models and are kept 5
  years (the data-usage page as `[DOC r41]` read it, 2026-11-21). The API path (§4.10) is not affected.
- Applied in place (the owner's decision, as D-25's row was amended in `[DOC r42]`; S-12 is not Done, §5 item 7):
  - CLAUDE_V3 §5 D-05: the state "Accepted (explicit, 2026-10-10; drafting sessions 2026-11-21)" and the decision
    appended to its text; its basis, planning addition, rejected alternative and revisit trigger unchanged.
  - §7: the owner queue drops "the model-improvement setting off first, Q1 (a) of `[DOC r42]`" and names its first
    item as it now stands, the r44 commit on Draft PR #32 with CI green (round 1's commit and the PR are done); I-05's
    next action cites Q2 (a) to Q15 (a) of `[DOC r42]` and D-05 as amended.
  - §9 S-12: its decision line (Q1 (a) superseded); Decided (D-05 as amended; the answers Q2 (a) to Q15 (a)); Drafting
    step 1 (the setting precondition out, "no account setting is a precondition" in); the paste (its sentence "The
    owner confirms that claude.ai's model-improvement setting is off (D-05; Q1 (a) of [DOC r42])." out); Drafting
    step 4 (its caution never to use `/feedback`, `/bug` or `/share`, whose transcripts are kept 5 years, out: the one
    piece found that served privacy only); the STATUS's Rules/decisions (D-05 amended).
- The kit, read for the owner's point 3 (no code changed):
  - guard.py is a PreToolUse hook: Claude Code runs it before each tool call, the call on stdin. It reads only the
    call's tool name, input and working directory, never the transcript whose path the event also carries; it answers
    by its exit code alone (0 lets the call go ahead, 2 blocks it, any failure blocks), writes its reason to stderr and
    one JSON line to its local log, and prints nothing to stdout, so it never changes a call's input; it imports only
    the standard library (argparse, datetime, json, os, sys, collections.abc, dataclasses, pathlib, typing): no
    network. It decides what a session may read (its own folder and the three binding docs), write (its drafts/) and
    run (two read-only git commands), and refuses every other tool (web, MCP, subagents): blindness and independence.
    What Claude Code sends to Anthropic (the paste, the instruction, the replies and every file a Read returns, the
    photo copies among them) goes as in any session: the guard neither blocks nor filters it.
  - The canary (eval/local/ds-v2/guard/canary.txt, one line, outside both folders): instruction.v1.md's step 1 has the
    session read it, the guard must refuse it, and `check` (drafts.py) fails a log without that refusal before the
    first draft: the proof that the guard was on.
  - The settings files guard/fable.json and opus.json hold only that hook (matcher "*", `onFailure: "block"`) and
    `autoMemoryEnabled: false`, which with `CLAUDE_CODE_DISABLE_AUTO_MEMORY=1` keeps memory out of both sessions.
  - Nothing in the kit's code exists for the setting or for privacy; the log and `check` keep values out of the log and
    the terminal for R-10, unchanged.
- instruction.v1.md and its copies eval/local/ds-v2/{fable,opus}/INSTRUCTION.md hold no such wording (grep for the
  setting, privacy, `/feedback`, `/bug`, `/share`, D-05 and Q1: no match), so all three are unchanged: one SHA-256,
  b9ae99cb…, the index's instruction hash.
- eval/local/ds-v2/SESSIONS.md (the owner's local guide, gitignored): step A.2 (turn the setting off) and D.14 (turn it
  back on) removed; the paste's setting sentence removed, so the paste equals the spec's; B.11's `/feedback` caution
  removed; A.1 names the r44 commit on Draft PR #32 with CI green; the steps renumbered 1 to 14, their
  cross-references with them (repeat steps 3 to 6; the same as steps 3 to 10). The folder's 174 other files hash the
  same before and after (26bf4682…, by `find eval/local/ds-v2 -type f ! -name SESSIONS.md | sort | xargs shasum -a
  256 | shasum -a 256`): no copy, index, instruction or guard file touched, and prepare not re-run.
- R-12 (reported, never a stop): docs 114 counted lines (CLAUDE_V3.md 36 with its header, CLAUDE.md and
  CLAUDE_V3_BUILT.md 2 each, this entry 74); no code or test; SESSIONS.md, gitignored and outside the commit, 42 more.
  Round 1 with its fix and this amendment: 2,162.
- Current-truth updates (item 10): none (D-05 lives in CLAUDE_V3 §5; CLAUDE_V3_BUILT holds no D-05 or setting text,
  and the kit's built facts in its §4.2 hold).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §5 D-05; §7 the owner queue, I-05; §9 S-12 (its decision line,
  Decided, Drafting steps 1 and 4 and the paste, the STATUS's Rules/decisions). CLAUDE_V3_BUILT.md: header. This file:
  this entry. State changes: D-05 stays Accepted, its row amended (the owner, 2026-11-21): "Accepted (explicit,
  2026-10-10)" → "Accepted (explicit, 2026-10-10; drafting sessions 2026-11-21)"; S-12 stays In progress, round 1 of 4.
- Checked and left unchanged: R-10 and R-11 (CLAUDE.md); §4.10; `[DOC r42]`'s record of Q1 (a) (append-only, superseded
  here); evals/ds_v2/ and its tests (no setting in code; __init__.py's docstring cites Q1 (a) to Q15 (a) of `[DOC r42]`
  as the answers round 1 was built from, which stays true); the copies and index.json under eval/local/ds-v2/ (the
  owner: not touched).
- Flagged in the report, not applied: the owner's words "real data and photo derivatives are still never committed to
  git" go further than R-10's text, which lets the ds@v2 references (real text, page headers as printed) be committed
  inside eval/ (Q6 (a) and Q13 (a) of `[DOC r42]`; `write`, a later round); R-10 binds as written until the owner
  says otherwise. Five abstract headers print an ID-like number (01 to 04 and 10, `[DOC r41]`), now sent with the
  setting on; whether the library website shows them is S-06 item 2's open check, and D-05's revisit trigger stands.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 147,660 bytes and 1,208 lines, over its 125 KB budget and 135 KB limit inside the step
  through S-12's spec and STATUS (the lint warns), keeping 141,029 bytes from ceabdcd; CLAUDE_V3_BUILT.md 28,532 bytes and
  279 lines; CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 3,602 lines.

## [DOC r45] 2026-11-21 — S-12 build, round 1 of 4: the guard missing from `/hooks` at D-F's first start; the cause, Claude Code 2.1.322

- Kickoff (CLAUDE.md §5 items 0 and 12): branch v3-step-12-eval-harness at 882fc16 (the r44 commit), equal to its
  origin branch and to Draft PR #32's head (`git ls-remote`: refs/pull/32/head), clean but for gitignored files
  (backend/.env among them, never read); docs at r44; `git fetch`: `origin/v3` still d13da69, so no merged step to
  record and nothing to archive; S-12 stays In progress, round 1 of 4. No new step begins, so item 12 only reports
  sizes: CLAUDE_V3.md 147,660 bytes at r44, over its 135 KB limit inside the step (it warns).
- The owner's report (2026-11-21): D-F started in VS Code's integrated terminal from eval/local/ds-v2/fable with the
  spec's command; `/status`: Claude Code 2.1.322, claude-fable-5-2, setting sources "User settings, Project local
  settings, Command line arguments"; `/hooks`: "6 hooks on 4 events", all [Plugin] hooks of
  claude-security@claude-plugins-official, no PreToolUse; the owner left before the paste (the spec's stop condition,
  the guard not loaded through `--settings`) and asked for the cause against code.claude.com's hooks and settings
  pages, a fix in prepare.py and both guard files, a test against the documented hook schema, whether the plugin's
  hooks and the MCP servers can let a call past the guard, and SESSIONS.md's exact `/hooks` lines.
- The cause, from the docs (read 2026-11-21), the CLI and live checks:
  - Not the settings file. hooks.md's "Command hook fields" lists `onFailure` ("`"continue"` or `"block"` ... Requires
    Claude Code v2.1.295 or later"), its common fields `type` and `timeout`, and "Matcher patterns" a string matcher
    with `"*"` matching all; settings.md: `--settings` "can set any key your user settings file can set", and a
    rejected value "makes Claude Code skip the file or the entry", which `claude doctor` lists. `claude doctor` (no
    session, no model call) finds no invalid entry in a copy of guard/fable.json on 2.1.322 or on 2.1.330, while it
    flags a known-bad file on both ("Invalid hook matcher (matcher: Invalid input: expected string, received array)").
  - Not trust. permissions.md: "In a repository, Claude Code keys the trust on the git repository root"; ~/.claude.json
    holds `hasTrustDialogAccepted: true` for the repository root, and "What runs before you trust a folder" marks
    settings-file hooks "Used" under a trusted parent folder.
  - The CLI's `/hooks` menu. The changelog of 2.1.327: "Fixed `/hooks` leaving out hooks given by `--settings`". A
    replay of the owner's start in a pseudo-terminal, from eval/local/ds-v2/fable with `--settings ../guard/fable.json`
    (`/hooks` only: no prompt, no tool call), shows "6 hooks on 4 events" and no PreToolUse on 2.1.322, and on 2.1.330
    "7 hooks on 5 events", the guard first: "PreToolUse · *", "Source: Startup settings (--settings option)", its
    command, "This hook comes from --settings." On 2.1.322 no variant listed it: the file by an absolute path, without
    `onFailure`, without `autoMemoryEnabled`, a one-line hook, inline JSON.
  - The hook ran on both versions: `claude -p` (Haiku 5.5) in a synthetic folder, with settings written by prepare's
    own `_write_guard` and the real guard.py, read a synthetic note (the guard's log: allowed) and was refused the
    synthetic canary (refused), answering "alpha REFUSED", on 2.1.322 and 2.1.330 alike. So D-F's first start most
    likely had the guard; nothing was pasted, no tool ran, no guard log exists. The CLI has since updated itself to
    2.1.330.
- The owner's point 2 not applied (R-06, a premise false): prepare.py's settings and both written guard files match
  the documented schema, so neither changes; eval/local/ds-v2/ without SESSIONS.md hashes to 26bf4682… (174 files)
  before and after this round. Instead the sessions need Claude Code 2.1.327 or later (the spec's Drafting step 1,
  SESSIONS.md, CLAUDE_V3_BUILT §4.2), and the `/hooks` check names the exact entry (Drafting step 2, SESSIONS.md).
- The test (point 3; tests only): test_ds_v2_prepare.py checks both written settings files against the documented hook
  schema (only the keys hooks.md's "Hook handler fields" lists, the string matcher "*", a command hook with its
  command, `onFailure: "block"`, no `async`, `asyncRewake` or `if`, a whole-second timeout) and catches 9 one-string
  changes of the written file that Claude Code would skip (a matcher array, an unknown event or field, an http type,
  no `hooks` key) or that guard less (a narrower matcher, `onFailure: "continue"`, `async`, `if`). It passes on the
  written files: there is no defect to fail first (R-28 is for a fix). test_ds_v2_guard.py's refused tools gain 9
  names: the MCP shapes of the sessions' servers (a claude.ai connector, an in-process server, a plugin's
  `mcp__plugin_<plugin>_<server>__<tool>`), the MCP resource tools, AskUserQuestion, Workflow, Monitor, NotebookEdit.
  Results: the kit's tests 89 (70 and 19 new); ruff "All checks passed!"; format "110 files already formatted"; mypy
  "Success: no issues found in 107 source files"; pytest 1,293 passed; doc lint PASS.
- Point 4, the session's other hooks, mods and servers:
  - They load: the replays' debug logs give "Registered 6 hooks from 8 plugins" (claude-security's six), 7 MCP servers
    (five claude.ai connectors, the Chrome extension's, the artifacts server) and Claude Code's built-in mods
    (agents-md, telemetry, plugin-authoring, easel, privacy).
  - The guard refuses every MCP tool: `decide` refuses every tool but Read, Glob, Grep, Write, Edit, MultiEdit,
    TodoWrite and the two git commands, and hooks.md: PreToolUse "Matches on tool names other than `EndConversation`:
    built-in tools ... and any MCP tool names", the matcher "*" matching all ([unit] above).
  - claude-security cannot let a call past it: its hooks.json holds no PreToolUse hook; hooks.md: exit code 2 on
    PreToolUse "Blocks the tool call", and "When multiple PreToolUse hooks return different decisions, precedence is
    `deny` > `defer` > `ask` > `allow`"; its PostToolUse and PostToolUseFailure hooks run after a call that ran, and
    only for `git push`, `gh pr create` or its own scripts (`if`); its PermissionRequest hook (AskUserQuestion only)
    runs when a prompt would show, after PreToolUse, and returns only "deny"; UserPromptExpansion only on
    `/claude-security`.
  - Mods: permissions.md, "Precedence among rules, hooks, and mods": without managed settings or a Team or Enterprise
    login "the mod can approve a call that a `PreToolUse` hook blocked"; the owner's plan has neither (the debug log:
    "cc-plugin-sec-default@builtin not seated: no managed settings and not a Team or Enterprise organization (max)").
    The session's mods are all built in; two handle `tool.check`, and in 2.1.330's code neither approves over a hook:
    privacy returns Claude Code's decision or "deny", plugin-authoring Claude Code's decision whenever a hook made it,
    for its own tool only. mods-overview.md: `--bare`, `--safe-mode` and `disableAllHooks` don't stop built-in mods.
    So nothing in the session lets a refused call through today; a mod installed later could (an issue row the report
    proposes). Not needed, so not applied: `--strict-mcp-config` keeps every MCP server out (the probes' debug logs).
  - A second PreToolUse hook could change a call after the guard checked it (hooks.md: `updatedInput` "Replaces the
    entire input object"), so SESSIONS.md has the owner check that the guard is the only PreToolUse hook.
- SESSIONS.md (local, gitignored): the CLI note (2.1.330, self-updating); A.1 the r45 commit; A.2 `2.1.327` or later
  (`claude update` if older); B.4 `/hooks`'s exact list line, the entry's detail view and D-F's full command, the guard
  alone under PreToolUse, the six [Plugin] hooks expected, "7 hooks on 5 events"; C.11 D-O's command; D.13 the report.
- Provider calls (R-19): two `claude -p` runs on the owner's subscription (Haiku 5.5, a synthetic prompt and files in
  the scratchpad, `--no-session-persistence`, `--strict-mcp-config`), the owner's "non-interactive check", $0.0038 each
  as Claude Code estimates it; eight pseudo-terminal replays opened `/hooks` only and sent no prompt; no API key
  (`env -i`, no ANTHROPIC_ name), backend/.env never read; no transcript or project entry left in ~/.claude.
- R-12 (reported, never a stop): tests 90 counted lines (test_ds_v2_prepare.py 62, test_ds_v2_guard.py 28), docs
  130 (CLAUDE_V3.md 16 with its header, CLAUDE_V3_BUILT.md 12, CLAUDE.md 2, this entry 100); no code; SESSIONS.md,
  gitignored and outside the commit, 50 more. Round 1 with its fix, the amendment and this round: 2,382.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (the guard runs from `--settings`; `/hooks` lists it from
  2.1.327), §4.2 (r45's tests; the sessions on 2.1.327 or later).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §9 S-12 (Drafting steps 1 and 2; the STATUS's Not verified and its
  Later evidence). CLAUDE_V3_BUILT.md: header; §3.1; §4.2. This file: this entry. State changes: none (S-12 In
  progress, round 1 of 4).
- Checked and left unchanged: prepare.py and guard.py (no defect; their docstrings hold); eval/local/ds-v2/ but
  SESSIONS.md (the hash above); the spec's stop conditions (the owner's stop matched one); R-10, R-11.
- Proposed in the report as an issue row, not applied (R-07): `check` cannot see a call that a mod approved after the
  guard refused it (its log says "refused"); round 2 could compare each session's transcript with its guard log.
  Noted: auto mode is on in the owner's sessions, so SESSIONS.md B.7's permission prompts may not appear; the
  repository root's .claude/settings.local.json (9 allow rules) applies in both sessions ("Project local settings"),
  the guard first.
- Dismissed: `onFailure` or another key invalid in the guard settings — hooks.md lists every key the file holds, and
  `claude doctor` accepts the file on 2.1.322 and 2.1.330.
- Size at the end: CLAUDE_V3.md 148,467 bytes and 1,214 lines, over its 125 KB budget and 135 KB limit inside the step
  through S-12's spec and STATUS (the lint warns), keeping 147,115 bytes from 882fc16; CLAUDE_V3_BUILT.md 28,931 bytes and
  283 lines; CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 3,702 lines.

## [DOC r46] 2026-11-21 — S-12 build, round 2 of 4: the drafting sessions; owner decisions 1–3, I-59; the comparison, the sample, the page

- Kickoff (CLAUDE.md §5 items 0 and 12): branch v3-step-12-eval-harness at 7d21d49 (the r45 commit), equal to its
  origin branch and to Draft PR #32's head (`git ls-remote`: refs/pull/32/head), clean but for gitignored files
  (backend/.env among them, never read); docs at r45; `git fetch`: `origin/v3` still d13da69, so no merged step to
  record and nothing to archive; S-12 stays In progress, round 1 of 4 → round 2 of 4. No new step begins, so item 12
  only reports sizes: CLAUDE_V3.md 148,467 bytes at r45, over its 135 KB limit inside the step (it warns).
- The owner's report (2026-11-21), the drafting sessions' results (§5 item 0): D-F and D-O ran on Claude Code 2.1.330
  from VS Code's integrated terminal, each with its guard loaded (`/hooks`: the PreToolUse [Startup] guard first, "7
  hooks on 5 events") and `--strict-mcp-config`; D-F (Fable 5.2): 15 drafts, the canary refused and one more refusal (a
  chained shell command); D-O (Opus 5.5): 15 drafts, the canary refused and one more refusal (`ls`/`cat`); D-O reports
  that items 01 to 05 left its context before a second look, so those rest on its first reading, and lists two
  department forms for item08; `-m evals.ds_v2 check` printed PASS. Not reported: the Fable usage-credits consent prompt
  (Drafting step 6 asks for it). Recorded as the STATUS's Later evidence (r46).
- Owner decisions (2026-11-21), all (a), each cited "decision k (a) of `[DOC r46]`":
  1. R-10 and the ds@v2 references: as written. The adjudicated references are committed in eval/ds-v2/; the photos,
     their JPEG copies and the drafts never are. Answers `[DOC r44]`'s flag; applied to the S-12 spec's Data item.
  2. I-59 added: this round compares each session's transcript with its guard log, so a call a mod approved after a
     refusal is caught (`[DOC r45]`'s proposal). Applied: §7 I-59, built and run below.
  3. `--strict-mcp-config` on both session commands; the spec's Drafting step 2 and SESSIONS.md now hold the commands
     the sessions ran.
- The page as the prompt asked for it, and one reading flagged: every disagreement between D-F and D-O field by field,
  the photo it comes from beside it, a side or a typed value in one click; a field where a draft gives more than one
  value a disagreement (the owner's rule: `compare`'s `forms:` reason, each printed form its own option); agreed fields
  listed, closed, any of them open to read and, should both drafts share an error, to correct; a tashkeel-only
  difference never a disagreement (the spec's agreement rule removes the §2 set from every unit), tatweel, spaces and
  punctuation shown, each differing character also with its code point; Arabic, right to left; the design (a light
  cream background, white cards with 16 px corners, red, gold and blue accents, bold dark secondary text); the choices
  saved at each click and kept across stops; the guard logs and transcripts read only for I-59, counts and verdicts
  printed. Flagged: the prompt's "a local HTML file under eval/local/" and "exported", beside its "Build round 2 as the
  spec defines it": the spec's Decided page was built (a stdlib WSGI server on 127.0.0.1, a token made at each start,
  a foreign Origin or Sec-Fetch-Site refused, no script, each decision appended to eval/local/ds-v2/decisions.jsonl):
  local (127.0.0.1 only), every file it reads or writes under the gitignored eval/local/ds-v2/, and decisions.jsonl is
  itself the input round 3's `write` reads, so no export step; a static file would need a script, keep the choices in
  the browser's storage and an export moved by hand.
- Built in round 2 (the S-12 STATUS, "round 2 of 4, In progress"):
  - evals/ds_v2/compare.py (345 lines): `agreement_form` (NFC, the §2 tashkeel set out, each whitespace run one space,
    the ends trimmed but a separator's); the units: the title's four parts (against ds@v1 the composed title), author,
    supervisors (entry by entry; ds@v1's one text one entry), year, college, department and language, every composed
    one by S-11's compose_metadata, each with its reasons (`drafts`, `ds-v1`, `forms:<session>`, `forced`) and options
    (each draft, each further printed form, ds@v1 but for the title, the two languages for the language); per page its
    header, keywords, each differing word span (difflib on the rule's words, autojunk off; 5 words of context; its place
    for the half shown) and the page itself; the forced units of I-05; comparison.json with sorted keys, so the same
    drafts give the same bytes; `summary` counts only.
  - sample.py (84): the seed, the SHA-256 of "fable <sha>\nopus <sha>\n" over each session's draft set (`set_sha256`);
    the 3 pages with the lowest SHA-256 of seed and page id (no random generator); sample.json written once, a sample
    for other drafts refused.
  - decisions.py (209): decisions.jsonl appended and flushed to disk at each decision; `State`: the last decision per
    unit on the current comparison counting, a decision on another comparison stale; a page's header, text and keywords
    from its agreed and decided units; the basis (SHA-256) a full read confirms or corrects, stale once a span changes;
    `decide` (a source's value from the comparison, never the request; typed values as typed but their line endings and
    ends; a typed title needs its main part; the language only from its options).
  - page.py (220): the WSGI app on wsgiref, bound to 127.0.0.1 alone; before serving, the drafts' SHA-256 against the
    comparison's and the sample's and every copy's against index.json; each request's Host must be 127.0.0.1:<port>
    (no DNS rebinding) and its address local; a POST needs this start's token, a same-origin Sec-Fetch-Site and no
    foreign Origin; a link from another site may open a page (a top-level GET), nothing else from another site loads;
    photos by unit id, the file named by the comparison; a CSP without script, no-store, no framing; no request line,
    value or traceback logged, only "saved: <unit> (<choice>)".
  - views.py (101), cards.py (333), markup.py (169), page.css (108): the overview (the decisions file, the sample, an
    item card each), the item pages (metadata in field order, then each page), the unit cards (each source side by
    side, words and spaces marked against the other draft, a line of the differing characters with their code points,
    one-click choices, a typed value prefilled from D-F, "not printed"), agreed units in <details>, the full read, the
    Arabic copy table COPY; every element through `tag`/`void`, which escape every attribute.
  - transcripts.py (204): I-59's check (below).
  - __init__.py: `set_sha256`, `drafts_sha256`; __main__.py: compare, sample, serve, and `check` running I-59 too.
  - Tests (synthetic only, in temporary folders; written after the code, R-28 binding fixes): test_ds_v2_compare.py 29
    (AC-6), test_ds_v2_sample.py 4 (AC-7), test_ds_v2_transcripts.py 10 (I-59), tests/integration/test_ds_v2_page.py 16
    (AC-8, with `compare` and `sample` refused until `check` passes), tests/ds_v2_synthetic.py (shared layouts: drafts,
    index.json, ds@v1 references, JPEG copies, guard logs, transcripts in 2.1.330's shape); test_ds_v2_drafts.py's
    command test given synthetic transcripts, so no test reads ~/.claude. Seven deliberate breaks of a rule (ى folded
    into ي; no forced units; the token check off; the Host check off; a refused call let run; no escaping; the draw
    without the seed), each in place, each caught by its tests, each file restored byte-equal.
  - Results: ruff "All checks passed!"; format clean; mypy "Success: no issues found in 120 source files"; pytest 1,352
    passed (1,293 at r45; 59 new); `uv lock --check` "Resolved 32 packages", no change; modules ≤ 400 lines (cards.py
    333 the longest new); doc lint PASS.
- I-59's check, read from the transcripts' structure only (a probe of type tags, key names and counts, never content):
  each session has one transcript in ~/.claude/projects/<its folder, each non-alphanumeric character "-">/; its
  "user" and "assistant" entries hold one tool_use per guard-log line (149 and 126), each with exactly one result, while
  the "api-request-blob" entries hold copies of requests (skipped); each result's entry carries Claude Code's
  `permissionDecision` (decision, source, reasonType, reasonCode). `check` re-decides every call with guard.decide on its
  input and working directory and compares the multiset with the log; a call the guard refuses passes only as a reject
  by "hook:PreToolUse" whose result is an error carrying the guard's refusal. On the real data: D-F 149 calls (Bash 4,
  Read 130, Write 15), 149 matched; refused 2, not blocked by the hook 0; decisions accept (mode) 144, accept
  (classifier) 3, reject (hook) 2; every assistant message claude-fable-5-2 (183); Claude Code 2.1.330. D-O 126 calls
  (Bash 3, Read 108, Write 15), 126 matched; refused 2, 0 not blocked; accept (mode) 122, accept (classifier) 2, reject
  (hook) 2; claude-opus-5-5 (163); 2.1.330. No subagent entry; every entry in its session's folder. I-59: PASS on both.
- Run on the real data (counts and ids only, R-10): `check` PASS (the lines above); `compare` (comparison SHA-256
  f47e091d8b9d29d1…): items 15, pages 18; metadata units 105: agreed 75, to decide 30 (title 6, author 2, supervisors 3,
  year 10, college 4, department 5, language 0); reasons: the drafts differ 1 (item13's title), ds@v1 differs 28 (the
  only reason on 25), a draft gives more than one form on item07's college and department (both drafts) and item08's
  department (both drafts), forced 4; pages: headers to decide 2 of 18 (item02, item03), keywords 1 (item09), text spans
  24 on 5 pages (item01's page 1: 5, item06's 2, item08's 1, item09's 1, item10's 15), every span 1 or 2 words; page
  statuses that differ 0; 57 units in all, then the 3 sample pages. `sample`: seed f420ea7ab623fb82… (the two drafts'
  SHA-256): item08/abstractEN.jpg, item04/abstract1.jpg, item07/abstract1.jpg, none with an open unit. The owner's time
  at `[DOC r41]`'s rates (30 s a metadata decision, 45 s a span, a minute a header or keywords, 10 minutes a sample
  page, 10 to begin): about 1 hour 15 minutes, inside `[DOC r41]`'s range (estimated 47 decisions; 57 found).
  The page's smoke on the real data, `serve` on port 8799, status codes and sizes only: the overview and three item
  pages 200, photos 200, an unknown path and a path-like unit 404, a foreign Host, a cross-site request and a tokenless
  POST 403, no decisions.jsonl written. Its design looked at in Chrome on a synthetic demo (made-up values; the
  scratchpad): three faults found and fixed in the round, each with a test where it is behaviour: the first load refused
  (Chrome labels a navigation from outside the page cross-site): a top-level GET from another site now opens the page;
  an empty side of a span shown blank: now "بلا كلمات"; a look-alike character parted from its code point by the bidi
  algorithm: the line is one left-to-right run naming each side.
- SESSIONS.md (local, gitignored): steps 3 and 11's commands with `--strict-mcp-config` and a note (decision 3 (a));
  step 14: the transcripts kept until `write` has run (I-59: `write` refuses a failed `check`), Claude Code keeping
  transcripts for 30 days (`[DOC r41]`'s data-usage page), so until about 2026-12-21.
- R-12 (reported, never a stop): code 1,880 counted lines (new 1,773; __init__.py and __main__.py 107), tests 866 (new
  839; test_ds_v2_drafts.py 27), docs 208 (+184/−24): round 2 2,954, against the spec's about 1,230 (the page's five modules and
  I-59's check, which decision 2 (a) added); S-12 so far 5,336; SESSIONS.md, gitignored and outside the commit, 14 more.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (the sessions, `check`, I-59, `compare`, `sample`, the page),
  §4.2 (round 2's files and commands), §4.14 (its tests).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §7 the owner queue, I-05 (its next action), I-59 (added); §9 S-12
  (Decided's Data item, Drafting step 2 and its command, the STATUS). CLAUDE_V3_BUILT.md: header; §3.1; §4.2; §4.14.
  This file: this entry. State changes: S-12 stays In progress (round 1 of 4 → round 2 of 4); I-59 opened (decision 2
  (a) of `[DOC r46]`, owner, 2026-11-21).
- Checked and left unchanged: R-10's text (decision 1 (a): as written); D-05; guard.py, prepare.py, drafts.py and
  instruction.v1.md (what the sessions ran and `check`'s first half); libtool/ and the prompts; .gitignore (eval/local/
  ignored since S-09); eval/item*/ (no change in git); eval/local/ds-v2/ but SESSIONS.md, comparison.json and
  sample.json (the drafts' SHA-256 the comparison recorded still match; the copies match index.json, which `serve`
  checks).
- Proposed in the report, not applied: closing I-59 (its check built and PASS); round 3's `write` handling a correction
  of an agreed unit and a full read of a page outside the sample, which the page offers; the transcripts' 30 days
  against round 4's `write`, which reruns `check`.
- Dismissed: none.
- Documentation domains: none read this round.
- Size at the end: CLAUDE_V3.md 150,549 bytes and 1,224 lines, over its 125 KB budget and 135 KB limit inside the step
  through S-12's spec and STATUS (the lint warns), keeping 142,296 bytes from 7d21d49; CLAUDE_V3_BUILT.md 31,252 bytes and
  304 lines; CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 3,831 lines.

## [DOC r47] 2026-12-19 — S-12 build, round 2 of 4, its follow-up: owner decisions 1–5; the bulk acceptance and class B's table; I-59's verdict recorded; the page's refused POSTs

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-12-eval-harness at f0cb39f (the r46 commit), equal to its
  origin branch and to Draft PR #32's head (`git ls-remote`: refs/pull/32/head); `git fetch`: `origin/v3` still
  d13da69, so no merged step to record and nothing to archive; S-12 stays In progress, round 2 of 4 (this round is its
  follow-up); docs at r46 and clean. No new step begins, so item 12 only reports sizes (below).
- Owner decisions (the prompt, 2026-12-14; 1 to 4 answer round 2's report), each cited "decision k of `[DOC r47]`":
  1. (a) Keep the server: round 2's flag on the prompt's "a local HTML file under eval/local/" and "exported" is
     closed; the page stays the stdlib WSGI server on 127.0.0.1. Recorded in the S-12 spec's page item.
  2. (a) I-59 closes at round 3's kickoff. Recorded in I-59's next action.
  3. (a) Corrections counted apart from the sample: a correction of an agreed unit, or of a page read in full outside
     the sample, is reported apart and never enters the sample's shared-error estimate. Recorded in the spec's sample
     item.
  4. (b) I-59's verdict recorded now, so round 4's `write` needs no transcript: Claude Code deletes a transcript after
     30 days, about 2026-12-21 for D-F's and D-O's. Built and run below.
  5. The bulk acceptance (the owner's decision of 2026-12-14): among the open metadata units where D-F and D-O give the
     same value and ds@v1 is the only reason, class (A) is a difference field-contract@v1 alone explains, so that ds@v1
     is wrong by a named rule ("when in doubt, it is (B)"), and class (B) everything else (a letter, word, digit or name
     that differs in content), which stays with the owner; one button on the index page, «اعتمد الفروق التي تفسرها
     القواعد», shows class A's count and saves it on one confirm click, each unit a normal decision marked bulk with its
     rule, so round 3's `write` treats it as a click and the report counts bulk decisions apart; one compact review view
     for class B (the field, the agreed value, ds@v1, the character diff and a photo link; accept, ds@v1 and type on
     each row, saved as normal decisions); excluded from both: forced units (I-05), any unit on the 3 sample pages,
     headers, keywords, word spans and item13's title. Recorded: the sample covers abstract pages only and does not
     guard the metadata; for the metadata, ds@v1's disagreement is the guard against an error both drafts share, which
     is why class B stays with the owner. Applied: the S-12 spec's Decided list (a bulk item; the sample item), AC-17,
     AC-18 and Touches.
- The classification (bulk.py, by code, R-18; values read by code only, the output counts and ids, R-10). The
  candidates are the units whose reasons are ds@v1 alone: 25 of the 30 metadata units to decide (the other 5: item07's
  college and department and item14's year, forced; item13's title, forced and the drafts differ; item08's department,
  two printed forms in both drafts). A rule explains a difference only where every letter and digit of the agreed value
  is also ds@v1's, so ds@v1 still guards the content:
  - year-marker 7 (item01/year, item02/year, item03/year, item04/year, item09/year, item10/year, item15/year): the same
    years in the same order with the same calendar letters, only a marker's printed form differing, its tatweel (all 7)
    or the space before it (item15's, I-05's "the space ds@v1 puts before each calendar marker"); §2's year row, "each
    with its calendar marker as printed".
  - tatweel 1 (item03/supervisors): equal once tatweel is removed, the tatweel inside a name; §2's tashkeel rule (a),
    tatweel never touched. ds@v1 types no tatweel: 0 in its 90 metadata values, 13 in D-F's.
  - title-separator 2 (item04/title, item14/title): ds@v1's title is the main title, a punctuation mark and the
    subtitle, where both drafts print nothing between them (one space, Q3 of `[DOC r28]`); item04's is I-05's "its
    title no colon".
  - parallel-title 0. Applied before the comparison, so 0 by construction: tashkeel only and whitespace runs (round 2's
    agreement rule), a title, rank or degree suffix in a name (S-04's reference side, strip_name_labels), the year from
    a full date, its calendars and " / " (the reference side, compose_reference_year); the template language's form of
    college or department, since a draft printing two forms puts the unit to the owner whatever ds@v1 says (round 2's
    forms reason).
  - Class B 15, by the kind of difference (value-free): a letter (item02/department, an alef or hamza form); words
    (item01/college, I-05's "the reference names another college"; item05/department); a space inside a name
    (item03/author; item04/author, where AC-9 of `[DOC r36]` found the printed space ds@v1 lacks); a space inside the
    title (item12/title); a letter and the two names in one text (item06/supervisors); a name ds@v1 lacks
    (item09/supervisors); a subtitle ds@v1 lacks (item10/title); a letter and 7 words ds@v1 lacks (item09/title); a
    punctuation mark ds@v1 ends with (item12/college); a year ds@v1 lacks (item07/year); digits and separators the
    drafts' two years lack (item13/year); a college and a department ds@v1 has where both drafts find none printed
    (item15/college, item15/department; a book, AC-9 of `[DOC r36]`). In doubt, so B: a space or a punctuation mark
    inside a name, a title or a college, which no rule of §2 settles without the photo.
  - Units open: 60 now (57 and the 3 full reads); 50 after the bulk acceptance (47 to decide: 15 class B, the other 5
    metadata units, 2 headers, 1 keywords, 24 word spans; then the 3 full reads).
- Built (round 2's follow-up; the S-12 STATUS):
  - evals/ds_v2/bulk.py (153 lines): `candidate`, `classify`, `explain` (the four rules), `open_class_a`, `basis` (the
    SHA-256 of the units and rules a confirmation showed), `bulk_decisions` (refused unless the open set is the one
    shown), `summary` (counts and ids).
  - evals/ds_v2/review.py (166): the overview's card (the button with class A's count, a link to class B's table), the
    confirmation (the count, then the confirm button, then each unit with its rule and both values), class B's table
    (one row per unit: its id and state, the field, the drafts' value and ds@v1's marked against each other, the
    character diff, the photo links; under them the drafts', ds@v1's (not for a title, which ds@v1 holds without its
    parts: disabled with the reason) and a typed value (a title typed in its card, the language picked in its card);
    each through /decide, returning to the table's next open row).
  - decisions.py: the choice `drafts` (the value both drafts give, refused where they differ); a decision's optional
    `bulk` (its rule), written only on bulk lines and read back, a non-text rule an unreadable line;
    `append_decisions`, every bulk line in one write and one fsync. page.py: GET /bulk and /review, POST /bulk (the
    token, a same-origin request, the basis; "saved in bulk: <n> units (<rule> <n>, …)" its only log line), a form's
    `back`, the shared form reading. cards.py: `char_detail` and `choice_label` public, the label naming a bulk rule.
    views.py, markup.py (the Arabic copy), page.css (the table, its rows' second line of choices, a horizontal scroll
    where the window is too narrow), __main__.py (`classify`, read only).
  - transcripts.py: I-59's verdict recorded (decision 4 (b)): the first PASS on both sessions writes
    eval/local/ds-v2/i59.json once (a new file; each session's guard log's SHA-256, each transcript file's name, SHA-256
    and size, the count lines printed, never content); from then on `check` reads the record and not the transcripts,
    and fails when a guard log is not the one the record names or the record is unreadable.
- Found and fixed (R-28, its test failing first): round 2's page refused every form a browser posted. Its
  `Referrer-Policy: no-referrer` makes a browser send `Origin: null` on the page's own POSTs (the Fetch standard's
  request-origin serialization), which the origin check refuses as a foreign origin; a scratch server in Chrome showed
  `origin=null site=same-origin` under no-referrer and the page's own origin under same-origin. Round 2's
  tests posted with the page's origin and its Chrome check did not post. Fixed with `Referrer-Policy: same-origin`
  (no referrer to another site, and the page links to none); test_ds_v2_page.py's new test models the browser's rule,
  failed (403) before the fix and passes after; in Chrome on synthetic data a click on the table and the bulk
  confirmation were then saved. No decision was lost: eval/local/ds-v2/decisions.jsonl does not exist yet.
- The transcripts: after the record, nothing reads them. `check` (also run by `compare` and `sample`, and by round 3's
  `write`, AC-10) reads i59.json in their place; nothing else in the repo reads ~/.claude (grep: `default_projects`
  only in __main__.py's `--projects`); the tests use synthetic transcripts. SESSIONS.md step 14 (local) says so.
- Tests (synthetic only; written after the code but the POST fix's): test_ds_v2_bulk.py 7 (AC-17: each rule, the B
  cases, the exclusions, the bulk's set and decided units, the `drafts` choice, an unreadable bulk line);
  test_ds_v2_review.py 9 (AC-17: the button's count, the confirmation then one click, 5 refused POSTs, class B's table
  and its three choices, a language row without a typed form, `classify`'s output); test_ds_v2_transcripts.py 3 new,
  1 changed (AC-18; the command test now fails first on a transcript and then on a guard log changed after the record);
  test_ds_v2_page.py 1 (the POST fix). Thirteen deliberate rule breaks (a marker's tatweel kept; a forced unit admitted;
  letters allowed between the title's parts; the basis check off; decided units re-saved; item13's title admitted; the
  `drafts` choice where the drafts differ; the bulk mark not written; a value unescaped; class A on the table; the bulk
  POST without its token check; the record trusted whatever the log; a failing check recorded), each in place, each
  caught by its tests, each file restored byte-equal; the language row's fix (found on the synthetic demo) failed
  without it.
- Results: ruff "All checks passed!"; format clean; mypy "Success: no issues found in 124 source files"; pytest 1,372
  passed (1,352 at r46; 20 new); `uv lock --check` "Resolved 32 packages", no change; modules ≤ 400 lines (compare.py
  345 the longest); doc lint PASS.
- Run on the real data (counts and ids only, R-10): `check` PASS, the same counts as r46, and "I-59: PASS on both,
  recorded in eval/local/ds-v2/i59.json" at 2026-12-19T11:11:26Z (D-F's transcript 103,264,574 bytes, D-O's
  98,604,429); a second `check` "transcripts not read". `classify`: the lines above. The page (`serve` on port 8799,
  GETs only): /, /bulk and /review 200, the button and the count 10, the confirmation's 10 rows, class B's 15 rows
  open, a tokenless POST /bulk 403, no decisions.jsonl written. On a copy of eval/local/ds-v2/ in the session's
  scratchpad, deleted after: the confirmed POST saved 10 decisions (`drafts`: year-marker 7, title-separator 2,
  tatweel 1), `classify` then 50 open, a second POST 400. The owner's work left: 15 class B rows, the 32 other units,
  the 3 full reads; at `[DOC r41]`'s rates about 1 hour 10 minutes (1 hour 15 before).
- R-12 (reported, never a stop): code 629 counted lines (new 319: bulk.py 153, review.py 166; changed 310), tests 407
  (new 349; changed 58), docs 225 (+198/−27): 1,261 in all, against no estimate (the owner's addition to round 2);
  S-12 so far 6,597.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (the bulk acceptance, the classes, the sample's scope, I-59's
  record, the POST fix), §4.2 (the follow-up's files, `classify`, /bulk and /review), §4.14 (its tests).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §7 the owner queue, I-05 (its next action), I-59 (its next
  action); §9 S-12 (Decided: the sample item, the page item, the bulk item new; AC-17 and AC-18 new; Touches; the
  STATUS). CLAUDE_V3_BUILT.md: header; §3.1; §4.2; §4.14. This file: this entry. State changes: none (S-12 stays In
  progress, round 2 of 4; I-59 stays open until round 3's kickoff, decision 2 (a)).
- Checked and left unchanged: compare.py and comparison.json (its SHA-256 f47e091d… as at r46, so no decision goes
  stale), sample.py and sample.json, guard.py, prepare.py, drafts.py and instruction.v1.md; libtool/ and the prompts;
  eval/item*/ (no change in git); .gitignore (eval/local/ ignored).
- Proposed, not applied: none new; round 3's `write` takes a bulk decision as a click and counts bulk decisions apart
  (decision 5), and counts corrections apart from the sample (decision 3 (a)).
- Dismissed: none.
- Documentation domains: none read this round (the Fetch standard's origin rule observed in Chrome, not read).
- Size at the end: CLAUDE_V3.md 154,356 bytes and 1,250 lines, over its 125 KB budget and 135 KB limit inside the step
  through S-12's spec and STATUS (the lint warns; 150,549 at r46); CLAUDE_V3_BUILT.md 32,941 bytes and 318 lines;
  CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 3,962 lines.

## [DOC r48] 2026-12-19 — S-12 build, round 2 of 4, its follow-up: the owner's answers to r47's two questions; a tatweel-only difference in a name is class B

- Kickoff (CLAUDE.md §5 item 2): branch v3-step-12-eval-harness at 2a16874 (the r47 commit), equal to its origin
  branch and to Draft PR #32's head (`git ls-remote`: refs/pull/32/head); `git fetch`: `origin/v3` still d13da69, so no
  merged step to record and nothing to archive; S-12 stays In progress, round 2 of 4; docs at r47 and clean. No new
  step begins, so item 12 only reports sizes (below).
- Owner decisions (the prompt, 2026-12-19, answering r47's report), each cited "decision k of `[DOC r48]`":
  1. (a) Keep it as built: "any unit on the 3 sample pages" (decision 5 of `[DOC r47]`) means the units of those
     abstract pages themselves; metadata units are never excluded by it. Recorded in the S-12 spec's bulk item and in
     CLAUDE_V3_BUILT §3.1. No code change: `candidate` already compared a unit's page, which a metadata unit lacks.
  2. (b) item03/supervisors moves from class A to class B. A tatweel inside a person's name is typographic: a
     cataloguer does not type it, and the bulk acceptance must not fix it into a name. The year-marker rule stays in
     class A, since a tatweel after the Hijri marker is a writing convention. The classifier makes a tatweel-only
     difference class B in a name field (author, supervisors), and, since class A keeps tatweel only for the year
     marker, in every other field too: bulk.py's rule `tatweel` is removed, so RULES is year-marker, title-separator,
     parallel-title. Recorded in the S-12 spec's bulk item, AC-17, I-05's next action and CLAUDE_V3_BUILT §3.1.
- Built: evals/ds_v2/bulk.py (the rule `tatweel` and its helper removed; the module text on the year marker's tatweel
  and decision 2 (b)); evals/ds_v2/markup.py (the rule's label removed; a saved bulk line naming an unknown rule still
  shows its code, cards.py's fallback). No decision was saved before the change: eval/local/ds-v2/decisions.jsonl does
  not exist, so no bulk line names the removed rule.
- Tests (R-28, failing first): tests/unit/test_ds_v2_bulk.py gained a test that a tatweel-only difference is class A in
  the year's marker alone (in an author, a supervisor and a department, synthetic: B; the year's marker: A) and its
  cases changed to match (item02's author B; item05's supervisor and department new, B; the bulk 3 decisions, not 4);
  run before the change, 4 tests failed (the three units classed `tatweel`, 6 decisions saved, not 3); after it, all
  pass.
- Results: ruff "All checks passed!"; format clean (127 files); mypy "Success: no issues found in 124 source files";
  pytest 1,373 passed (1,372 at r47; 1 new); doc lint PASS.
- Run on the real data (counts and ids only, R-10): `check` PASS from I-59's recorded verdict, "transcripts not read".
  `classify`: 25 candidates; class A 9: year-marker 7 (item01/year, item02/year, item03/year, item04/year,
  item09/year, item10/year, item15/year), title-separator 2 (item04/title, item14/title), parallel-title 0; class B
  16: item01/college, item02/department, item03/author, item03/supervisors, item04/author, item05/department,
  item06/supervisors, item07/year, item09/title, item09/supervisors, item10/title, item12/title, item12/college,
  item13/year, item15/college, item15/department; 60 units open with the 3 full reads. On a copy of
  eval/local/ds-v2/ in the session's scratchpad, deleted after: `serve` on port 8799, GET /bulk 200, the confirmed
  POST /bulk 303 saved 9 decisions (`drafts`: year-marker 7, title-separator 2), `classify` then 51 open (48 to decide
  and the 3 full reads), a second POST 400. The real decisions.jsonl was not written.
- R-12 (reported, never a stop): code 18 counted lines, tests 34, docs 110 (+88/−22; by file: CLAUDE.md 2, CLAUDE_V3.md 39, CLAUDE_V3_BUILT.md 15, this entry 54): 162 in all, against no
  estimate; S-12 so far 6,759.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (class A 9, class B 16, the tatweel outside the marker B, a
  sample page's units its own).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §7 the owner queue, I-05 (its next action); §9 S-12 (Decided: the
  bulk item, corrected in place, item 7; AC-17, corrected in place; the STATUS: Result, Evidence, Current-truth
  updates, and its Later evidence (r48)). CLAUDE_V3_BUILT.md: header; §3.1. This file: this entry. State changes: none
  (S-12 stays In progress, round 2 of 4; I-05 and I-59 open).
- Checked and left unchanged: review.py, page.py, decisions.py and cards.py (they read bulk.RULES and the rule labels);
  compare.py and comparison.json; sample.py and sample.json; transcripts.py and i59.json; eval/item*/ (no change in
  git).
- Proposed, not applied: none.
- Dismissed: none.
- Documentation domains: none read this round.
- Size at the end: CLAUDE_V3.md 155,683 bytes and 1,261 lines, over its 125 KB budget and 135 KB limit inside the step
  (the lint warns; 154,356 at r47); CLAUDE_V3_BUILT.md 33,057 bytes and 319 lines; CLAUDE.md 19,914 bytes and 116
  lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 4,016 lines.

## [I-59 CLOSED] 2026-12-22 — No refused call of the two drafting sessions ran; the verdict is recorded, so no transcript is needed

Row at closing:
| I-59 | risk | M | A drafting session's guard log holds the guard's verdicts, not what ran: without managed settings or a Team or Enterprise login, a mod can approve a call that a PreToolUse hook blocked (code.claude.com's permissions page, `[DOC r45]`), so a refused call could run while its log line says "refused" (decision 2 (a) of `[DOC r46]`, owner, 2026-11-21) | S-12 round 2: `check` compares each session's transcript with its guard log, every call by its guard verdict and Claude Code's permission decision; PASS on D-F and D-O (`[DOC r46]`); the verdict recorded on 2026-12-19 in eval/local/ds-v2/i59.json, which `check` reads in place of the transcripts while both guard logs are unchanged, so no transcript is needed (decision 4 (b) of `[DOC r47]`); closed at round 3's kickoff (decision 2 (a) of `[DOC r47]`) | — |

Answer (built and run in S-12's round 2, `[DOC r46]` and `[DOC r47]`; closed at round 3's kickoff, decision 2 (a) of
`[DOC r47]`): no refused call ran. Each session's transcript was compared with its guard log, every call by the guard's
verdict and by Claude Code's own permission decision: D-F's 149 calls and D-O's 126 each matched one to one, and the 2
refusals of each were rejected by the PreToolUse hook. The verdict was recorded on 2026-12-19 at 11:11:26 UTC in
eval/local/ds-v2/i59.json with each guard log's SHA-256 (decision 4 (b) of `[DOC r47]`), so `check`, which round 4's
`write` runs first, needs no transcript, which Claude Code deletes after 30 days; `check` passed from the record on
2026-12-22. No other drafting session is planned; a new one would need the same comparison.

## [DOC r49] 2026-12-22 — S-12 build, round 3 of 4: owner decisions 1–4; the @v2 metrics, `write`, ds@v2's loader, the named plan, rescore, the V2 baseline; I-59 closed

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-12-eval-harness at 0a02697 (the r48 commit), equal to its origin
  branch and to Draft PR #32's head (`git ls-remote`: refs/pull/32/head); `git fetch`: `origin/v3` still d13da69, so no
  merged step to record and nothing to archive; S-12 stays In progress, now round 3 of 4; docs at r48 and clean. I-59
  closed (`[I-59 CLOSED]`). No new step begins, so item 12 only reports sizes (below).
- The owner's report (the prompt, 2026-12-22): the adjudication is finished, the page showing 60 of 60 decided and
  decisions.jsonl holding 64 lines, 60 current; the 3 sample pages were read in full with no error; CI is green on
  0a02697. The code reads the same counts (below).
- The rounds (asked by the owner; the spec's Rounds table). Round 3, this one, builds and tests on synthetic data:
  `write`, ds@v2 through the manifest, edit_burden and the page scores, rescore, the V2 baseline, the plan of named
  items and setups (AC-10 to AC-13, AC-16). Round 4 runs them on the real data: ds@v2 and eval/manifest.json written
  (AC-14), the V2 baseline and S-37's run scored on ds@v2 [eval] (AC-15), AC-9's [static] part, I-05 closed, STATUS In
  review.
- Owner decisions (the prompt, 2026-12-22), each cited "decision k of `[DOC r49]`":
  1. Punctuation spacing is not scored: a space directly before or after a punctuation mark (. ، , ؛ ; : ؟ ? !, quotes
     and brackets) is ignored on both sides of the comparison; spaces between words still count. A new metric version,
     applied before any baseline is computed; its numbers are never compared with older ones. Applied: §3.2, §3.3,
     §3.4's G-A, I-06, the S-12 spec (Scoring, Harness, AC-11, AC-15, the pre-registration). AC-15 now sets S-37's run
     on ds@v2 beside the same run rescored on ds@v1 with the same versions, never beside its stored @v1 numbers.
  2. The hamza on an alef stays folded in scoring (L1, as already defined); stored values keep what is printed. Recorded
     in §3.2; no code change.
  3. Tatweel removed by code from the metadata text fields (title, author, supervisors, college, department), where
     tashkeel is removed, for the tool's output and the ds@v2 references alike; the year's Hijri marker keeps its own
     rule; the abstract and keywords untouched; "if this conflicts with a rule or an accepted decision, stop on this
     item only, and ask me". It conflicts, so nothing is built for it (R-06):
     - The accepted text: §2's tashkeel rule (a), part of field-contract@v1 (owner, 2026-11-14, `[DOC r31]`): "letters,
       the hamza forms (U+0653–U+0655 and U+065F included) and tatweel are never touched"; decision 1 (a) of `[DOC r32]`
       kept that set as built, and libtool/extraction/tashkeel.py and its tests pin it. §2 also asks of a change "a new
       version, a ground-truth update and re-scoring of stored runs", and the S-12 spec bars "a change to libtool/
       beyond a bug fix". R-17 is no obstacle once §2 says so: stored values are as §2's compositions give them.
     - What it touches (counts and ids only): in the five fields of the decided references, item13/title alone holds
       tatweel, 2 of them, one typographic in the main title and one after a Hijri marker's heh in the subtitle;
       item03/supervisors was decided without the one both drafts read. Of S-37's 450 stored metadata outputs 29 hold
       one, all in item13/title (12 only the marker's); none of item03/supervisors' 30 does.
     - Option (a), recommended: accept it as field-contract@v2, replacing that clause for the five fields only, and lift
       the libtool/ bar for this one change, built at the start of round 4 before `write`. ds@v2 is not written yet, so
       no reference is made twice; code composes the values, so no model runs again, and rescore composes stored runs by
       the new rule. Within it, a tatweel right after a Hijri marker inside a title: kept (recommended, the writing
       convention of decision 2 (b) of `[DOC r48]`) or removed too.
     - Option (b): field-contract@v1 stays, and the owner decides item03/supervisors again as both drafts read it.
     Until the answer `write` refuses item03/supervisors, so round 4 cannot write ds@v2 before it.
  4. A question added to the library's and Midad's list: does Midad's search match «إدارة» with «ادارة», and if not,
     what is the library's data-entry rule for hamza? Applied: S-06's checklist item 6 and the owner queue.
- Built (round 3; the S-12 STATUS):
  - The scoring rule (decision 1): evals/abstract_metric.py's PUNCTUATION_MARKS (31: the owner's nine, 14 quotes, 8
    brackets) and `drop_punctuation_spacing`, in the operands of the fields and of the pages. evals/scoring.py's METRICS
    names each version: field_strict, abstract_acc, longest_deletion_run, word_recall and edit_burden @v2,
    field_lenient@v1 (it already read a mark as a space). A word ends at whitespace or after a mark, so a dropped space
    joins no two words. A dash and a slash are not on the owner's list, so a space beside one still counts.
  - edit_burden@v2 (scoring.py): the eight fields, metadata and abstract apart, each also without L1.
  - evals/dataset.py (129 lines): ds@v1 as before, ds@v2 only through eval/manifest.json; every file of the manifest is
    checked before any call or score, and a mismatch names the file.
  - evals/item_scores.py (79): a page against its own photo's reference on ds@v2, an item's pages joined on ds@v1.
  - evals/named.py (61): the plan of named items and setups (AC-12), `--plan named` of evals/run.py, on ds@v2 only.
  - evals/rescore.py (192): a stored run scored on either dataset without a call into a new folder; each record composed
    again from its stored parts, the changed ones counted; refused: a photo that is not the dataset's, results that are
    not the record's, a run an abort ended.
  - evals/baseline.py (216): V2's stored outputs on ds@v2: B_abs, B_abs_ar, B_meta, what has no output named.
  - evals/ds_v2/write.py (326) and the command `write` (`--dry-run`: the counts and what it would refuse, no file):
    S-11's own compositions, each unit's provenance kind, new files only, the manifest last; refused: an open,
    unreadable or stale decision, a shared error on a sample page, a changed photo, draft or reference, a ds@v2 already
    there and a value that breaks field-contract@v1 (one §2 composes differently, a label, title or rank, two languages
    in one value, a language §2 does not derive, no metadata or no page in the template's language, a tatweel both
    drafts read that the decision drops).
  - Changed for these: references.py (ds@v2's references by page), runner.py, run.py, report.py, render.py and stats.py
    (the dataset and the metrics' versions in each record, the burden's table on ds@v2, S-04's reference defects on
    ds@v1 only), sample.py (the bounds a clean sample gives).
- Found and fixed (R-28, each test failing first): decisions.py read the file with `splitlines`, which also cuts at
  U+2028, a character JSON leaves in a value, so such a decision would have read as two unreadable lines (none of the 64
  does); rescore refused S-04's older record, which lacks the fields S-37 added (now accepted, only those fields and
  only when absent); a malformed stored result raised pydantic's own error, whose text quotes the stored values (now a
  refusal naming the result's number, R-10). Rescoring S-37's run took 251 s and now takes 16: `distance` aligns only
  what lies between two texts' first and last difference, each pair once (tested equal to libtool's Levenshtein), and a
  page's accuracy comes from the edits already counted.
- Tests (synthetic only): test_ds_v2_write.py 33 (AC-10), test_eval_dataset.py 11 (AC-11), test_eval_scoring.py 38 more
  and test_eval_stats.py 1 more (AC-11), test_eval_baseline.py 4 (AC-13), test_eval_ds_v2_runs.py 29 (AC-11 and AC-12,
  through the runner on `RoutedAPI`); test_eval_report.py gained assertions, no case. Failing first: the scoring rule
  (33 failed, 38 passed before the code), the loader's file (at collection) and the three fixes above. The others were
  written with or after their code, so 123 deliberate rule breaks were run on copies of the code: 26 got through the
  first passes; 25 led to new or wider tests and one showed a redundant condition, removed; all 123 are caught now.
- Results: ruff "All checks passed!"; format clean (137 files); mypy "Success: no issues found in 134 source files";
  pytest 1,489 passed (1,373 at r48; 116 new); `uv lock --check` "Resolved 32 packages", no change; modules ≤ 400 lines
  (runner.py 375 the longest changed); doc lint PASS. No API call, no key read.
- The decisions by source (`write --dry-run`; counts and ids only, R-10): 64 lines, 60 current, 0 unreadable, 0 stale;
  item01/year, item02/year, item01/college and item02/department were decided twice, the last counting.
  - opus 28 (21 word spans, 6 metadata units, 1 header); drafts 21 (all metadata); fable 7 (3 word spans, 2 metadata
    units, 1 header, 1 keywords); ds@v1 1 (item03/supervisors); typed 0; "not printed" 0; confirmed 3 (the sample).
  - In bulk 7 of the drafts' 21: year-marker 5 (the years of 03, 04, 09, 10 and 15), title-separator 2 (the titles of 04
    and 14); class A's other 2, the years of 01 and 02, were decided singly.
  - Null values chosen through a source, not through "not printed": item14/year (opus), item15/college and
    item15/department (drafts).
- The sample: item08/abstractEN.jpg, item04/abstract1.jpg and item07/abstract1.jpg read in full, 4,524 characters and
  641 words, no error both drafts share; no agreed value corrected outside it. What 3 clean pages of 18 support: at 95%,
  at most 10 of the 18 pages hold a shared error (3 clean pages would come up 6.9% of the time with 10 such pages, 4.3%
  with 11). Were errors independent, the rate would be at most 0.066% of characters and 0.47% of words; they cluster by
  page, so the true uncertainty is wider. What they cannot support: a low error rate per page; anything on the metadata
  (the sample reads abstract pages only); much on Arabic pages (1 of the 3; 8 of the 18) or on the 5 pages where the
  drafts differed in words (none of the 3).
- field-contract@v1: of the 60 decisions one breaks it, item03/supervisors (decision 3). None puts two values in a
  single-value field: item08/department, where both drafts read two printed forms, was decided as one. No value holds a
  label, a title or rank, a line break or tashkeel. The dry run composes the 15 items and 18 pages (8 Arabic, 10
  English), keywords on 4 (01, 02, 09, 10), nulls on the three books only (13, 14, 15), and one harmless flag,
  item10/abstract1.jpg's abstract_repetition (I-56).
- Run on the real data (counts and ids only): `check` PASS from I-59's record; `write --dry-run` exit 1, "refused, 1
  problem(s); nothing written"; decisions.jsonl (SHA-256 8349f158…), comparison.json (f47e091d…) and sample.json
  (7e509120…) unchanged; no eval/ds-v2/, no eval/manifest.json, no new folder in eval/runs/.
- A trial of the chain on a copy in the session's scratchpad, item03/supervisors decided there as both drafts read it,
  deleted after (structure and equality only; no accuracy was read or recorded, so round 4's numbers stay unseen):
  - `write`: no problem, 16 files, 1,035 lines, 112,749 bytes, read back through the manifest; each item's uploads and
    template language as on ds@v1.
  - rescore, S-37's run on ds@v1: 666 executions, none composed differently, every verdict, code, critical error, call,
    cost and lenient result equal to the stored ones, no strict result gained or lost, the catastrophic counts equal;
    page edits fell on 154 of 216 page-runs (284 in all) and rose on 8, all item01's (5 each): where the reference
    prints a mark and the output a letter, only the mark's own spaces are dropped. On ds@v2: 252 page-runs. S-04's run
    on ds@v1: 61 executions, the same equalities. The stored runs byte-equal after.
  - The baseline: 17 pages with a V2 output, 8 Arabic; 12 items with V2 metadata (03 and 12 all null, 07 no output).
- R-12 (reported, never a stop): code 1,629 counted lines (new 1,003: the six new modules; changed 626), tests 1,252
  (new 967; changed 285), docs 373 (CLAUDE.md 2, CLAUDE_V3.md 161, CLAUDE_V3_BUILT.md 56, this file 154): 3,254 in all,
  against round 3's estimate of about 1,430, 2.3 times it (the tests and docs alone pass it); S-12 so far 10,013.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (the adjudication, the sample's bounds, `write`), §3.2 (the
  scorers' versions), §3.3 (new: the baseline), §3.5 (the records, the named plan, rescore), §4.2 (the files and the
  commands), §4.14 (the tests); CLAUDE_V3 §3.2 (the scoring rules), §3.3 and §3.4 (the metrics' versions).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.2; §3.3; §3.4 (G-A); §7 the owner queue, I-05 and I-06 (their
  next actions), I-59 (its row moved to `[I-59 CLOSED]`); §9 S-06 (checklist item 6) and S-12 (Goal; Decided: ds@v2,
  Scoring (new), Harness, Hands on; AC-10, AC-11, AC-15, corrected in place, item 7; Touches; Pre-registration; Rounds 3
  and 4; the STATUS and its Later evidence (r49)). CLAUDE_V3_BUILT.md: header; §3.1; §3.2; §3.3; §3.5; §4.2; §4.14. This
  file: `[I-59 CLOSED]`, this entry. State changes: I-59 open → closed (decision 2 (a) of `[DOC r47]`); S-12 stays In
  progress, round 2 of 4 → round 3 of 4; I-05 stays open until round 4.
- Checked and left unchanged: §2 and libtool/ (decision 3 waits), the prompts; compare.py, prepare.py, guard.py,
  drafts.py, transcripts.py, bulk.py, the page's modules and instruction.v1.md; eval/item*/ and the stored eval/runs/
  files (no change in git); .gitignore (eval/local/ ignored); I-22's 98.7%, S-37's own measurement with abstract_acc@v1.
- Proposed, not applied: decision 3's option (a), field-contract@v2.
- Dismissed: the 8 page-runs whose edits rose — the rule acts on each side alone, as decision 1 says, and a mark read as
  a letter is an error either way; pytest's exit 1 with every test passed in some parallel runs — sessions run at the
  same time race to clean pytest's shared temporary folder; a single run, and CI, have one.
- Documentation domains: none read this round.
- Size at the end: CLAUDE_V3.md 158,156 bytes and 1,284 lines, over its 125 KB budget and 135 KB limit inside the step
  (the lint warns; 155,683 bytes at r48); CLAUDE_V3_BUILT.md 37,462 bytes and 361 lines; CLAUDE.md 19,914 bytes and 116
  lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 4,170 lines.

## [I-05 CLOSED] 2026-12-22 — ds@v2 is written: the 15 dev items' references under field-contract@v2

Row at closing:
| I-05 | question | H | Ground truth to ds@v2 per field-contract@v1 (owner; §3.1): item01 college; `year` stored as a number, not a string, in 05, 11 and 12 (each prints a month with it, which field-contract@v1 drops: Q6 of `[DOC r28]`; references hold the year numbers with their markers) and null on 07, whose title page prints one (a reference defect, owner, 2026-11-13); the S-04 smoke's misses, each a reference defect (AC-9 of `[DOC r36]`, owner, 2026-11-16): item15, a book, prints no college or department (both references null), and its year is printed without the space ds@v1 puts before each calendar marker; item04's author has the space printed inside the name, its title no colon (the subtitle on its own line: one space, Q3 of `[DOC r28]`); the Hijri marker of 04's and 15's years in the tatweel form printed; S-37's misses and pages checked by eye (AC-9 of `[DOC r39]`, owner, 2026-11-17): 03's author, 05's department and 09's and 10's titles are reference defects (the model right), and so are the abstract pages of 10, 08 and 03, where the model's transcription is better than ds@v1's reference (03's page prints a passage twice, which the model copied as printed, rightly: I-56); 07's college and department (its title page prints neither, its cover both), undecided by the owner, go to S-12's adjudication; 13's title, not reviewed, stays for S-12 (13's year is a model error, not a defect: S-14's year rule); abstract references stored per page as header, abstract text and keywords, in both languages, 18 pages, each checked by the method below rather than read in full by a person (Q9 (a) of `[DOC r42]`; the bilingual items' second pages have no reference yet); the title parts with the printed separator (subtitles on 8 items); `supervisors` as lists (06 and 09 print two); titles, ranks and 05's degree suffix out of the names; college and department in the template's language; `keywords` for 01, 02, 09 and 10; S-05's defects in `[S-05 FINDINGS]` part C5; the baseline's whole-page scoring (§3.3, S-12; Q7 (a) of `[DOC r42]`). 48 photos are kept: item10's abstractEN.jpg is not restored (Q11 (a) of `[DOC r40]`). How ds@v2 is made: the ds@v2 method of `[DOC r41]` (owner, 2026-11-17, in place of `[DOC r40]`'s; S-12's spec): two blind transcriptions from the photos, each by a separate Claude Code session with no access to the other's output, one on Claude Fable (a transcription tool only, no candidate: D-30, D-31 and Q15 (b) of `[DOC r33]` unchanged) and one on Claude Opus; code compares them and, for the metadata, ds@v1's reference as a third source: a value all available sources agree on is accepted, one any source disagrees on goes to the owner on a comparison page (the photo's path, each source side by side, the differences highlighted) that records each decision; a random sample of 3 abstract pages, drawn with a recorded seed after the drafts exist, is checked by the owner in full whatever the sources say; S-37's outputs are not a source (they come from the candidate models under test); drafts and decisions live only in the gitignored eval/local/ds-v2/ (R-10); ds@v1 (eval/item*/) is never edited or deleted, and S-12 writes ds@v2 beside it only after the owner's adjudication. E1 of `[DOC r40]` is answered: ds@v1 is a source for the metadata only, never for a page (K-74). Whatever the sources say, the owner decides 07's college and department, 13's title and 14's year (null in ds@v1, which the survey of `[DOC r27]` does not list as a defect: `[DOC r32]`). The remaining risk, recorded as the owner asked: a value both models and ds@v1 get wrong the same way passes unseen, and so, on a page, in the title's parts and separator or in the keywords, where ds@v1 is no source, does a value both models get wrong the same way; the random sample estimates how often that happens; Opus is also an S-15 candidate, so such a value favours it (I-58) | S-12: the drafting sessions done (2026-11-21, `[DOC r46]`) and the owner's adjudication done (2026-12-22, `[DOC r49]`: 60 of 60 units decided, the 3 sample pages read with no error; the counts: CLAUDE_V3_BUILT §3.1); round 4 writes ds@v2 and closes this row, once the owner has answered decision 3 of `[DOC r49]`: item03's supervisors was decided without a tatweel both drafts read, which field-contract@v1 keeps, so `write` refuses it (Q2 (a) to Q15 (a) of `[DOC r42]`; D-05 as amended in `[DOC r44]`; I-04 answered 2026-11-07) | S-12 |

Answer (S-12 rounds 1 to 4, `[DOC r42]` to `[DOC r50]`): ds@v2 was written on 2026-12-22 by the ds@v2 method of
`[DOC r41]`, into eval/ds-v2/ (15 references) and eval/manifest.json, once the owner had answered decision 3 of `[DOC r49]`
with (a), field-contract@v2 (`[DOC r50]`). Every point of the row was checked against the files, as yes or no (R-10): 01's
college, 03's author, 05's department and 09's and 10's titles are no longer ds@v1's; every year is text or null, on 07
too, without the months of 05, 11 and 12; 15 has no college or department; 04's title has no colon, and its author,
title and year changed; the Hijri markers of 04 and 15 keep their tatweel; 07's college and department are set; 18
pages, each with its language, header, text and keywords; `supervisors` a list, two names on 06 and 09; no title, rank
or degree suffix in a name; keywords on 01, 02, 09 and 10; subtitles on 9 items (13 too). ds@v1 is unchanged (git). One
point of the row was wrong, 13's year: `[CORRECTION r50]`. What stays open: the errors both drafts may share (I-58,
I-60). A later correction is ds@v2.1 (§3.1).

## [CORRECTION r50] 2026-12-22 — item13's year: S-37's outputs are right; ds@v1's reference held the title's range

Was (AC-9 of `[DOC r39]`, the owner, 2026-11-17; repeated in I-05 and S-14's outline): item13's year is "a real model
error, the one model error of S-37": the title page prints the edition year with its Hijri pair, the title holds a date
range ending one year earlier, and "every setup took the year from the range inside the title".
Is: every setup gave the printed edition year. Source (differences and counts only, no value, R-10):
- S-37's stored run, raw/results.jsonl: all 30 metadata outputs of item13 give the same two years. The Hijri one equals
  the end of the title's Hijri range; the Gregorian one is a year after the end of its Gregorian range: the edition year
  with its Hijri pair, as AC-9 itself describes it.
- ds@v1's year field for item13 holds four years, the same four as the title's range; its title holds none.
- ds@v2: both blind drafts read those same two years, and the owner chose them on the page on 2026-12-20 (`drafts`).
- Scored: the year is right in 30 of 30 runs on ds@v2 and in 0 of 30 on ds@v1, the outputs unchanged.
So the miss in S-37's report was a defect of ds@v1. What follows: the year rule that AC-9 gave S-14 has no stored failure
behind it (Q1 of `[DOC r50]`); AC-9's other findings and decisions stand; no setup was dropped after S-37, so D-31 is
not affected.

## [DOC r50] 2026-12-22 — S-12 build, round 4 of 4: field-contract@v2; ds@v2 written; the V2 baseline and S-37 on ds@v2; I-05 closed, I-60; In review

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-12-eval-harness at 69791ea (the r49 commit), equal to its origin
  branch and to Draft PR #32's head; `git fetch`: `origin/v3` still d13da69, so no merged step to record and nothing to
  archive; docs at r49 and clean. CI on 69791ea: backend-linux and backend-windows green, read with `gh`, which can now
  read the repository.
- Owner decision (the prompt, 2026-12-22), decision 3 of `[DOC r49]` answered (a): field-contract@v2. Code removes tatweel
  from title, author, supervisors, college and department, for the tool's output and the ds@v2 references alike; the
  tatweel after a Hijri marker is kept, in the year and inside a title; the abstract and the keywords are untouched. It
  supersedes the "never touched" clause of the tashkeel rule of 2026-11-14 (`[DOC r31]`) for those five fields only; the
  one-time change to libtool/ is approved.
- Owner instruction (the same prompt): a new open item, due before S-15: the owner reads 2 more randomly drawn Arabic
  abstract pages in full, because the first sample held only one Arabic page: I-60.
- Built, the tests first:
  - libtool/extraction/tatweel.py (31 lines), `strip_tatweel`: every U+0640 goes, one standing alone between spaces with
    the space after it; a Hijri marker's stays where `keep_hijri_marker` is set: a heh (U+0647 or U+06BE) that is a word
    of its own or follows a number.
  - compose.py: the title's parts and separator (the marker kept), author, supervisors, college and department composed
    without tatweel, after tashkeel; the year as before (year.py keeps its marker); the parts, the language, the flags,
    the abstract and the keywords as returned.
  - evals/ds_v2/compare.py: the five fields "as read", tatweel included, so comparison.json rebuilds byte for byte (SHA-256
    f47e091d…) and the owner's 60 decisions keep their basis (decision 2 (b) of `[DOC r48]` stands).
  - evals/ds_v2/write.py: references composed as the tool composes; a decision is refused only if it drops a Hijri
    marker's tatweel that both drafts read; the units the rule changed printed and put in the manifest
    (`tatweel_left_out`). evals/dataset.py: `FIELD_CONTRACT` is field-contract@v2, and another version is refused.
  - A reference's title parts keep what is printed, like the tool's; only the composed `title` follows the rule.
- What the rule changes in the stored data: ds@v2, two units (below); ds@v1, nothing (no tatweel in the five fields); S-04's
  stored run, nothing (the same); S-37's, item13's title alone, 17 outputs composed differently.
- Found and fixed (R-28): `write` looked for two languages in a value before the tatweel rule, now after it. Deliberate
  breaks of the new code, on copies: 53, of which 52 change behaviour and are all caught, 5 only by cases they led to (a
  separator of a lone tatweel; a tatweel only the owner's value holds; a heh initial in a name; a year other than the
  drafts'; more tatweel than the drafts'); the first pass of breaks was void, one case failing on unbroken code, and was
  repeated after a check that the unbroken copy passes.
- Tests: 65 new, synthetic: test_extraction_tatweel.py 40, test_extraction_compose.py 14, test_ds_v2_write.py 9,
  test_ds_v2_compare.py 1, test_extraction_service.py 1. Failing before the code: the first file at collection, 11 on
  composing and the service, 8 on `write` and the loader.
- Results: ruff "All checks passed!"; format clean (139 files); mypy "Success: no issues found in 136 source files";
  pytest 1,554 passed (1,489 at r49); `uv lock --check` "Resolved 32 packages", no change; modules ≤ 400 lines (write.py
  365); doc lint PASS. No API call, no key read.
- Run on the real data, in the prompt's order (counts and ids only):
  1. `write --dry-run`: `check` PASS, 15 items composed, none refused, nothing written. The rule changed
     item03/supervisors and item13/title, the two units the owner expected, and no other.
  2. `write`: 15 references and eval/manifest.json (SHA-256 856e3b6d…), 1,039 lines, 112,812 bytes, read back through the
     manifest. Checked apart from the code that wrote them: all 63 hashes match (48 photos, 15 references), no tashkeel in a
     field, one tatweel left in the five (item13/title's marker). `git diff --stat v2-final -- eval/item*` empty;
     eval/local/ ignored; decisions.jsonl (8349f158…), comparison.json, sample.json and i59.json unchanged.
  3. `evals.baseline` and `evals.rescore` twice (S-37's run on ds@v2 and on ds@v1): three new folders in eval/runs/, with
     ids, fixed labels and numbers only (no Arabic letter, plain or escaped, and no three-word piece of a reference, a
     draft, a decision or a stored output of V2, S-04 or S-37); the stored runs byte-equal after.
- The decisions, by source: unchanged from `[DOC r49]` (64 lines, 60 current). The forced units: item07's college and
  department and item14's year (none printed) for the Opus draft, item13's title for the Fable draft.
- Results on ds@v2 (AC-15 [eval]; the numbers in full: CLAUDE_V3_BUILT §3.3 and §3.4):
  - V2: B_abs 96.2% (17 pages), B_abs_ar 92.3% (8), B_meta 48/72 lenient (12 items). S-37's setups with the cover: 268 to
    270 of 270 lenient, pages 99.8% to 99.9% pooled; every pair of setups a tie.
  - On what V2, Sonnet and Opus all read (12 items' metadata, 13 pages): abstract 96.3%, 99.8% and 99.9%; fields right of
    72, 48, 71.8 and 72.0; characters to fix per item 89.1, 3.9 and 2.0.
  - Fields wrong, lenient: V2, 24: 01, 02, 04, 05, 06, 08, 09, 10 and 11 supervisors; 02, 04 and 10 title; 10, 13 and 15
    author; 04, 05, 09, 11 and 15 year; 05 and 11 college and department (empty). Sonnet: 13 title, in 2 of 9 runs (both
    effort low with the cover; the title's range missing). Opus: none. On the title page alone both miss 07's college and
    department in every run: only its cover prints them. Under the strict metric alone: V2's years of 01, 02, 06, 08, 10
    and 13 and 13's title; for both models 10's year (one stroke after its Hijri marker, three in the reference).
  - What they do not support: a model choice (S-37 is indicative: prompts v0, 3 runs a setup, ties; D-31), nor an exact
    distance from V2, as two Claude models drafted the references (I-58).
- Findings:
  - item13's year is right in every run: `[CORRECTION r50]`.
  - I-58, measured: Sonnet's and Opus's page edits (391 and 201 over 9 runs) lie mostly on two pages whose disputed spans
    the owner settled for the Opus draft: at three places of item01's page Sonnet and the Fable draft read a dash, Opus a
    full stop (160 of Sonnet's edits, none of Opus's); in 15 decimals of item10's page all 18 runs and the Fable draft
    write a comma, the reference the Arabic decimal separator (135 edits each). Without them 96 and 66 edits are left. V2
    reads neither way at any of them, so S-15's adjudication (§3.1) and I-58's addition to it, which both need V2 to
    agree with a candidate, would check none.
  - B_abs covers 17 pages, a setup reads 14 (the template language's): the S-15 spec fixes the pages (I-06).
  - A dash that a model returns as a lone tatweel would go from a title's separator or range too. Models do write a dash
    so (item01's page, item10's date), but no title of ds@v2 or of a stored run holds one.
- I-60's draw: sample.py's rule and recorded seed (f420ea7a…) over the 7 Arabic pages not yet read:
  item08/abstract1.jpg and item03/abstract1.jpg, the 2nd and 3rd of the 8 in the seed's order; the 1st, item04's, was in
  the first sample, so the 3 are a random sample of the 8. Nothing was built for it: the page already opens any page's
  full read.
- Open for the owner:
  - Q1 S-14's year rule (AC-9 of `[DOC r39]`): (a) dropped from S-14, item13 on ds@v2 staying as the check (recommended: 30
    of 30 stored outputs are already right, and a rule in the prompt costs a measured change that can disturb others);
    (b) kept as a precaution and measured in S-14.
  - Q2 the 20 word spans of item01/abstract1.jpg (5) and item10/abstract1.jpg (15): (a) the owner looks at them again on
    the photos, with I-60's pages and before S-14's first run, a correction going into ds@v2.1 (recommended: S-14 tunes
    the prompts against these references, and they carry most of both models' remaining edits); (b) left to S-15's
    adjudication, its rule widened to spans where a draft and a candidate agree against the reference; (c) left as they are.
- R-12 (reported, never a stop): code 197 counted lines (tatweel.py 31 new; changed 166), tests 244 (new 93;
  changed 151), docs 330 (CLAUDE.md 2, CLAUDE_V3.md 123, CLAUDE_V3_BUILT.md 65, this file 140): 771 in all,
  against round 4's estimate of about 300, 2.6 times it: the contract's change was not in the estimate, and the docs
  alone pass it. Apart, as planned: ds@v2's 16 generated files (1,039 lines) and the run folders. S-12 in all: 10,784.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (ds@v2 as written), §3.3 (the baseline's numbers), §3.4 (S-37 on
  ds@v2, V2 beside it), §3.5, §4.2, §4.3 and §4.4 (the tatweel rule), §4.14; CLAUDE_V3 §2 (field-contract@v2), §3.1.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §2 (Version, Tashkeel (a), Tatweel, new); §3.1 to §3.3 and §4.8 (the
  contract's name); §6 (S-12, S-15's Depends, P1's exit, the outlines of S-13, S-14 and S-23); §7 the owner queue, I-05
  (its row moved to `[I-05 CLOSED]`), I-06, I-22, I-58, I-60 (new); §9 S-12 (Goal; Decided: ds@v2, Scoring, Tatweel
  (new); AC-10; Stop conditions; Touches, corrected in place, item 7; the STATUS and its Later evidence (r50)).
  CLAUDE_V3_BUILT: header; §3.1; §3.3; §3.4; §3.5; §4.2; §4.3; §4.4; §4.14. This file: `[I-05 CLOSED]`,
  `[CORRECTION r50]`, this entry. State changes: field-contract@v1 → field-contract@v2; I-05 open → closed; I-60 opened;
  S-12 In progress → In review.
- Checked and left unchanged: the prompts and schemas; year.py; the comparison page's modules, prepare.py, guard.py,
  drafts.py, transcripts.py, sample.py; the metrics' versions (field_lenient@v1 already ignored tatweel); I-13, I-39, I-56.
- Dismissed: S-37's stored titles keep their tatweel in raw/ — `rescore` composes each record anew, as built in round 3.
- Documentation domains: none read this round.
- Size at the end: CLAUDE_V3.md 159,288 bytes and 1,315 lines, over its 125 KB budget and 135 KB limit inside the step
  (158,156 bytes at r49); CLAUDE_V3_BUILT.md 41,663 bytes and 402 lines, over its 40 KB budget (37,462 at r49); the next
  kickoff compacts both (item 12). CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this
  file 4,310 lines.

## [S-12 RECORD] 2026-12-22 — archived verbatim from CLAUDE_V3 §9 at the S-14 spec kickoff (r51)

### S-12 — Eval harness, ds@v2 ground truth, V2 baseline re-scored
Type: build · Phase: P1 · Branch: v3-step-12-eval-harness · Depends on: S-11, I-05 · Decision output: none (ds@v2 is
data; Q1 to Q15 of `[DOC r41]`, all answered (a) by the owner on 2026-11-21: Q1 (a) to Q15 (a) of `[DOC r42]`, Q1 (a)
superseded by D-05's amendment of `[DOC r44]`)

Goal: ds@v2, the 15 dev items' references per field-contract@v2, made by the ds@v2 method of `[DOC r41]`: two blind
Claude Code transcriptions of the photos (Fable and Opus) that code compares with each other and, for the metadata,
with ds@v1; the owner decides every disagreement and the open items on a local comparison page and reads 3 random
abstract pages in full; ds@v2 is written beside ds@v1 with a manifest the runner checks, and with it the harness S-14
and S-15 need (ds@v2 loading, edit_burden@v2, rescore without calls, the V2 baseline re-scored on ds@v2); four build
rounds, two drafting sessions and the owner's adjudication on this branch (Q10 (a) of `[DOC r42]`).
Why now:
- Observed: S-14 and S-15 measure on ds@v2 (D-31, §3.4); ds@v1's defects are CLAUDE_V3_BUILT §3.1's and I-05's (AC-9
  of `[DOC r36]` and of `[DOC r39]`: every miss of S-04's smoke and four of S-37's eight are reference defects, and so
  are the pages of 10, 08 and 03); the bilingual items' four other-language pages have no reference.
- Observed (K-74; E1 of `[DOC r40]`): ds@v1's abstracts were transcribed in a Claude.ai chat, so ds@v1 is no
  independent source for a page; its metadata began as V2's model drafts, corrected by the owner.
- Observed (this round, counts only, R-10; S-37's run read only to estimate, never as a source): Sonnet's and Opus's
  outputs (medium, run 1, the cover variant) differed on 9 word spans of 14 pages' texts (on 2 pages), 3 of 14 headers,
  no keywords and 1 metadata value; where both agreed, ds@v1 differed on 29 metadata values.
- Observed (code.claude.com, read 2026-11-21): Claude Code's Read tool refuses `.heic` files and resizes large images;
  the photos are HEIF named .jpg, up to 4536 × 8064 px (CLAUDE_V3_BUILT §3.1).
- Plausible (unverified): Fable and Opus disagree about as often as Sonnet and Opus; a misreading both share is rare,
  and its rate is what the sample estimates.
Decided (binding: field-contract@v2, §3.1 to §3.3, §3.5, D-05 (as amended 2026-11-21, `[DOC r44]`), D-25 (Q9 (a)),
D-30, D-31, R-10, R-11, R-17 to R-19, R-21, R-22, R-25 to R-28, R-30, R-31, the ds@v2 method of `[DOC r41]` (owner,
2026-11-17), the owner's answers Q2 (a) to Q15 (a) of `[DOC r42]` (2026-11-21; a bare "Qn (a)" below is one of
them), Q10 (a) and Q11 (a) of
`[DOC r40]`, the tashkeel rule of `[DOC r31]`, Q3, Q6 and Q12 of `[DOC r28]`, decision 1 (a) of `[DOC r29]`, the
year rule of AC-9 of `[DOC r39]`):
- Sources (the method's points 1, 2 and 4): two drafts, each by its own fresh Claude Code session on the owner's
  subscription, D-F on Fable (`claude --model fable`, Fable 5.2) and D-O on Opus (`claude --model opus`, Opus 5.5);
  ds@v1 after S-04's reference side (evals/references.py), the third source for title, author, supervisors, year,
  college, department and language only; never an output of S-37 or of any run, nor V2's outputs (the baseline's).
- Reference-making is no app or eval call: the sessions are outside D-32's request contract, R-22 and R-24, which bind
  the app's and the eval's calls; D-30 holds (Anthropic); Fable is a transcription tool here, no candidate (D-30, D-31
  and Q15 (b) of `[DOC r33]` unchanged); the Fable session is the owner's exception to §0's "on an Opus model", §0 unchanged (Q11 (a));
  no `ANTHROPIC_` name in a session's environment (R-11).
- Photos (Q3 (a)): never read as they are; `prepare` writes JPEG copies into each session's folder, the same bytes for
  both, every SHA-256 recorded; eval/item*/ is read only.
- Blindness (the method's point 1; Q2 (a)): each session runs in its own folder under eval/local/ds-v2/ behind a
  PreToolUse guard (a committed stdlib script that fails closed) letting it read only its folder, CLAUDE.md,
  CLAUDE_V3.md and CLAUDE_V3_BUILT.md (no values there, R-10; HISTORY holds some: K-73), write only its drafts/ and run
  only `git branch --show-current` and `git status --short` (R-03), every other path, command and tool (web,
  subagents, MCP) refused; the guard logs each call's tool, path and verdict, never content; the session's first step
  reads a canary outside its folder, which must be refused; `check` reads both logs.
- Agreement (the method's point 2): every available source equal after NFC, the §2 tashkeel set (U+064B–U+0652,
  U+0670) removed and whitespace runs made one space, the ends trimmed (a title separator's ends kept); nothing else is
  folded, so a hamza or alef form, ى or ي, ة or ه, a digit script, punctuation, letter case or a space inside a name
  (space for space, §2) is a difference; null equals null, a null against a value differs; lists entry by entry.
- Units: per item, the title (its four parts together; against ds@v1, the composed title), author, supervisors, year
  (composed from `date_printed`: Q6 of `[DOC r28]`, decision 1 (a) of `[DOC r29]`), college and department (the template language's form) and
  language (derived by §2's rule from the agreed parts, never transcribed, R-18); per page, its header, keywords and
  text, the text decided per differing word span (Q4 (a)); every composed field by S-11's own functions (R-18); an agreed
  unit is stored as the agreement rule writes it.
- Forced to the owner whatever the sources say (I-05; AC-9 of `[DOC r39]`; `[DOC r32]`): item07's college and
  department, item13's title and item14's year.
- The sample (the method's point 3; Q5 (a)): 3 of the 18 pages, drawn once both drafts pass `check`, the seed taken
  from the two drafts' SHA-256 and recorded; the owner reads each in full against its photo once its spans are
  decided; a correction where both drafts had agreed counts as a shared error, and with any, `write` waits for the
  owner's choice: the other 15 pages read in full, 3 more drawn, or the rate recorded and accepted. The sample covers
  abstract pages only and does not guard the metadata, where ds@v1's disagreement is the guard against an error both
  drafts share (the owner, 2026-12-14); a correction of an agreed unit, or of a page read in full outside the sample,
  is counted apart from the sample's estimate (decision 3 (a) of `[DOC r47]`).
- The page (the method's point 2): served on 127.0.0.1 only by a stdlib WSGI server (no dependency, R-26): per unit
  the photo's path and its copy, each source side by side with the differences marked, a choice of source or a typed
  value; every value escaped; forms carry a token made at each start, a foreign Origin or Sec-Fetch-Site refused, no
  script needed; each decision appends to eval/local/ds-v2/decisions.jsonl (unit, choice, value, time, the
  comparison's SHA-256), a unit's last decision counting; the server kept over a static file (decision 1 (a) of
  `[DOC r47]`); its Referrer-Policy same-origin, never no-referrer, under which a browser posts `Origin: null`
  (`[DOC r47]`).
- Bulk acceptance (the owner's decision of 2026-12-14, decision 5 of `[DOC r47]`): of the metadata units where D-F and
  D-O give the same value and ds@v1's difference is the only reason (never a forced unit, item13's title, a unit on a
  sample page, a header, keywords or a word span; a unit on a sample page is that abstract page's own, so no metadata
  unit is excluded by it, decision 1 (a) of `[DOC r48]`), class A is a difference field-contract@v1 alone explains, by
  a rule code names (bulk.py: year-marker, title-separator, parallel-title; in doubt, B), and class B the rest: a
  letter, word, digit or name that differs in content, a value one side lacks, or a tatweel-only difference outside
  the year's marker, which stays with the owner (a tatweel inside a name is typographic: a cataloguer does not type
  it, and the bulk must not fix it into a name; after the Hijri marker it is a writing convention; decision 2 (b) of
  `[DOC r48]`). The
  overview's button shows class A's count and saves its open units on one confirmed click, each a normal decision
  (choice `drafts`, the drafts' value) marked `bulk` with its rule, which round 3's `write` takes as a click and the
  report counts apart; class B's table, one row per unit (the field, the drafts' value, ds@v1's, the character diff,
  the photo), saves the drafts', ds@v1's or a typed value as normal decisions; `classify` prints both, ids only.
- ds@v2 (the method's point 5; Q6 (a), Q13 (a)): `write` runs only when every unit is decided, the sample confirmed and
  no value breaks field-contract@v2 (`[DOC r49]`), and writes new files: per item eval/ds-v2/itemNN/expected.json, its
  references under field-contract@v2 (page headers as printed; the title's parts and separator, `supervisors` a list,
  the composed fields, `abstract_pages: [{photo, index, lang, header, text, keywords}]` on all 18 pages, `abstract` and
  `keywords` from the template-language pages, each unit's provenance kind) and eval/manifest.json (ds@v2,
  field-contract@v2, the SHA-256 of every photo, reference and draft and of the instruction, the sessions' models, the
  counts by source and decision, the sample's seed and result); ds@v1's files stay byte-equal to v2-final; a later
  correction is ds@v2.1 (§3.1's adjudication), never an overwrite.
- Scoring (decisions 1 and 2 of `[DOC r49]`, owner, 2026-12-22): punctuation spacing is never scored, so every metric
  but field_lenient@v1 is @v2 before any baseline is computed, and no @v1 number is compared with @v2's (§3.2); the
  alef's hamza stays folded (L1), stored values as printed.
- Tatweel (decision 3 of `[DOC r49]`, answered (a) by the owner on 2026-12-22, `[DOC r50]`): §2's tatweel rule,
  field-contract@v2, built in round 4 before `write` ran, by the one change to libtool/ the owner approved for it. The
  comparison still holds what each source read, tatweel included, so no decision was reopened.
- Harness (§3.2, §3.3, §3.5; K-79, K-89, MF-08, MF-10): the runner loads ds@v2 through the manifest and refuses a
  mismatch before any call; scores on ds@v2: field_strict@v2 and field_lenient@v1 per field, abstract_acc@v2,
  longest_deletion_run@v2 and word_recall@v2 per page on the whole page (Q7 (a)), edit_burden@v2 over the eight fields
  (in total, metadata and abstract, and without L1); rescore: a stored run's raw/results.jsonl scored on a dataset
  without a call into a new run folder, its photos' SHA-256 checked against the manifest; the V2 baseline: V2's
  actual/ocr.json split at its one "\n\n" in V2's page order (abstract1, abstract2, abstractEN; VC-35), an item whose
  split count differs refused, scored per page (B_abs, 17 pages; B_abs_ar, 8) and per field (B_meta, 12 items, V2's
  values as stored: Q8 (a)); a plan of named items and setups (S-14's iterations; §3.6's canary until S-30).
- Hands on: to S-14, ds@v2 through its manifest, the plan of named items and setups, the ds@v2 scores with
  edit_burden@v2, the report, and S-37's run rescored on ds@v2 as its starting point; to S-15, those and rescore (for
  ds@v2.1 after §3.1's adjudication), B_abs, B_abs_ar and B_meta (G-A's and G-M's bars, on their subsets) and the
  sample's shared-error estimate for its decision record.
- Data (R-10, R-11): values only in eval/local/ds-v2/ and, once written, ds@v2's references (R-10's eval/ exception);
  the photos, their JPEG copies and the drafts never committed (R-10 as written: decision 1 (a) of `[DOC r46]`);
  printed lines and logs hold counts, ids and paths only (S-38); tests synthetic only; no test or CI step reads eval/.
- Ledger (A.1; both HISTORY files searched for "S-12", "§3.1", "§3.3", "§3.5", "I-05", "ds@v2", "rescore",
  "baseline", "manifest" and "reference", with the readers' quotes): Decided K-71, K-72, K-73, K-74, K-79, K-80, K-82,
  K-85, K-86 and K-87 (history, never a gate), K-89 (runner, rescore and shared helpers; generate_drafts.py not
  ported; "a model output never becomes ground truth unchecked" read through Q9 (a): the method's check), K-91, K-224 (its outputs the
  baseline, no new run), M5, MF-06 (repair first; its PP-OCRv5 drafts of the bilingual pages replaced by the method),
  MF-08, MF-10, MF-14 (the runner's plan for the canary), NC-21 (no warm-up, no salvage), OD-16, VC-18, VC-19, VC-35;
  out of scope (home): MF-09, MF-13 and NQ-12 (S-13, I-19), K-81, K-173 and MF-12 (R-22; S-30), K-38, MF-07 and OD-30
  (S-15, I-06), K-192, OD-17 and MF-53 (I-13), OD-34 (field-contract@v1: the student's number is in the header).
Drafting (D-F and D-O, each started by the owner; INSTRUCTION.md v1 is the session's whole task; for CLAUDE.md §8 it
reads only this paragraph, CLAUDE.md and INSTRUCTION.md; it edits no doc and writes no STATUS):
1. Before: round 1's commit with CI green and `prepare` run; in the repo `git branch --show-current` names this
   branch, `env | grep -c '^ANTHROPIC'` prints 0 (R-11) and `claude --version` is 2.1.327 or later (Fable 5.2 needs
   2.1.321, and `/hooks` lists a `--settings` hook from 2.1.327, `[DOC r45]`); no account setting is a precondition
   (D-05 as amended, `[DOC r44]`).
2. In a new terminal, not the VS Code panel, a fresh session (never `-c`, `--resume`, `-p` or `--bare`, which skips
   hooks), at effort high (Q12 (a)), no MCP server (`--strict-mcp-config`: decision 3 (a) of `[DOC r46]`, as both
   sessions ran); `/status` must show the model and `/hooks` the guard before the paste: the only
   PreToolUse hook, matcher `*`, source "Startup settings (--settings option)", guard.py with the session's `--root`:
```
cd eval/local/ds-v2/fable
CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 claude --model fable --effort high --settings ../guard/fable.json --strict-mcp-config
```
```
S-12 drafting session D-F (CLAUDE_V3 §9 S-12, Drafting), branch v3-step-12-eval-harness. Your whole task is
INSTRUCTION.md in this folder: follow it exactly, from its first step to its report. Begin with the model you run on
(CLAUDE.md §6). Read nothing outside this folder but CLAUDE.md and that paragraph of CLAUDE_V3.md, and write only
into drafts/. Then stop.
```
3. INSTRUCTION.md's first step reads ../guard/canary.txt, which must be refused; if it is not, the owner ends the
   session and its drafts are void. A Fable usage-credits consent prompt is the owner's to accept or decline (declined,
   D-F waits); a permission prompt for any path but CLAUDE.md or CLAUDE_V3.md is denied.
4. The session works items 01 to 15 in order, writing drafts/itemNN.json before it reads the next item's copies; an
   item whose file exists is done, so a fresh session with the same paste resumes. Its report names its model, the
   items written and any photo or field it could not read; the owner then closes it (`/exit`).
5. D-O: steps 2 to 4 in eval/local/ds-v2/opus with `--model opus`, ../guard/opus.json and "D-O"; before, after or
   alongside D-F. 6. The next prompt reports what happened (models, consent, refusals); round 2 runs `check`.
INSTRUCTION.md v1 (round 1 writes it from this list; English, R-09; no value, R-10): the canary step; per item the
title page first and the cover for a field the title page does not print, each field's photo recorded; MetadataV1's
nine fields as §2 and S-11's schema define them (the title's parts and the separator exactly as printed, null when the
subtitle starts on its own line with nothing printed; a printed line break inside a part kept, code making it one
space: Q3 of `[DOC r28]`); names space for space, in printed order, without labels, titles, ranks, degree suffixes or position lines
(§2; Q12 of `[DOC r28]`); `date_printed` exactly as printed, markers and tatweel included, the year being the publication, edition or
defence year, never a date or range inside the title; every printed form of college and department, never
translated; per abstract photo, whatever its language, `page_status`, `header` (every line above the abstract's own
text, its heading and the student's name and number included), `text` (its own text, top to bottom) and `keywords`
(after their label, without it); never a page number, stamp, seal, handwriting or library label; never translate,
transliterate, summarise or correct; null when not printed; Arabic tashkeel left out everywhere (the comparison
ignores it), letters, hamza forms, tatweel, digits and punctuation as printed. Output: drafts/itemNN.json, UTF-8
JSON: `item`, `model` (as the session names it), `metadata` (MetadataV1's nine keys), `sources` (each field's photo),
`pages` (per abstract photo in name order: `photo`, `page_status`, `header`, `text`, `keywords`; none on 13 to 15).
Open for proposal:
- Modules (R-31): backend/evals/ds_v2/ (instruction.v1.md, prepare, guard, drafts, compare, sample, page, write; the
  commands `-m evals.ds_v2 prepare|check|compare|sample|serve|write`), evals/{dataset, rescore, baseline}.py, and
  scoring, runner, run, report and render extended; `prepare` writes eval/local/ds-v2/{fable, opus, guard}/; the
  halves overlapping by 10%† (Q3 (a)); the run ids `s12-v2-baseline-<UTC time>` and `s12-rescore-<UTC time>`.
Out of scope (home): prompts and schemas (S-14); gates, the noise margin and the model decision (S-15, I-06); §3.1's
  adjudication after S-15, ds@v2.1 (S-15); the holdout (S-13, I-35); the canary's schedule and script (S-30, I-20);
  image settings and the crop (D-33, S-16); classification (I-53); item10's abstractEN.jpg (Q11 (a) of `[DOC r40]`).
Acceptance criteria:
- AC-1 [unit] (round 1) INSTRUCTION.md v1 holds each rule of the list above and no value; `prepare` copies it
  byte-equal into both folders, its SHA-256 recorded.
- AC-2 [unit] (round 1) `prepare` on synthetic photos (HEIF and JPEG, EXIF orientations): per photo a whole-page JPEG
  and, on abstract pages, its halves (Q3 (a)), oriented and uncropped, within 2,576 px and 4,784 visual tokens; the same
  bytes in both folders; an index of every source's and copy's SHA-256; the sources unchanged.
- AC-3 [unit] (round 1) the guard on synthetic hook inputs: reads inside the folder and of the three docs allowed;
  the other folder, eval/item*/, eval/runs/, HISTORY, a `..` or symlink escape, a write outside drafts/, any Bash but
  the two git commands, web, subagent and MCP tools refused (exit 2, a reason on stderr); a crash refuses; every call
  logged, never content.
- AC-4 [unit] (round 1) `check` on synthetic drafts and logs: complete drafts pass; a missing item or page, a missing
  or extra key, a wrong type, an unrefused canary or an allowed call outside the set fail, naming the file; counts
  only printed.
- AC-5 [manual] (D-F, D-O) the owner ran both sessions as above: each named its model on its first line and in
  `/status` (Fable 5.2, Opus 5.5) and was refused the canary; [static] (round 2) `check` passes on both.
- AC-6 [unit] (round 2) the comparison on synthetic drafts: the agreement rule (equal after NFC, tashkeel and
  whitespace; a hamza, alef, ى or ي, ة or ه, digit-script, punctuation, case or inner-space difference differs), nulls,
  lists, ds@v1 after the reference side on its seven units only, the forced units, word spans, the composed fields.
- AC-7 [unit] (round 2) the sample: 3 distinct pages of 18 from the seed of the two drafts' SHA-256 (Q5 (a)), the same for the same drafts.
- AC-8 [integration] (round 2) the page through its WSGI app on synthetic data: 127.0.0.1 only; a value holding
  markup shown as text; a POST with the token appends one decision, one without it or from a foreign origin writes
  nothing; a later decision counts last; photos served by unit, never by a path from the request; no value logged.
- AC-9 [manual] (A) the owner decided every disagreeing and forced unit and confirmed the 3 sample pages; [static]
  (round 4) decisions.jsonl holds a current decision for each (counts only).
- AC-10 [unit] (round 3) `write` on synthetic drafts and decisions: an undecided unit, a decision against another
  comparison, an unconfirmed sample page, a value that breaks field-contract@v2 (`[DOC r49]`) or a failed `check`
  refused; new files only; the composed fields equal S-11's.
- AC-11 [unit] (round 3) ds@v2 through the manifest: a changed or missing photo or reference refused before any call,
  naming the file; edit_burden@v2 over the eight fields (§3.2; total, metadata, abstract, without L1); page scores on
  the whole page (Q7 (a)).
- AC-12 [integration, stub] (round 3) rescore of a synthetic stored run equals direct scoring of its values, in a new
  folder, the stored files byte-equal, a run whose photos differ from the manifest refused; the plan of named items and
  setups on fake_api.py's `RoutedAPI` on ds@v2.
- AC-13 [unit] (round 3) the V2 baseline on synthetic V2 outputs: the split in V2's order, a count mismatch refused,
  the subsets (12 items, 17 pages, 8 Arabic), B_abs, B_abs_ar and B_meta with n.
- AC-14 [static] (round 4) 15 references and eval/manifest.json written; `git diff --stat v2-final -- eval/item*`
  empty; the open items settled (07's college and department, 13's title, 14's year, the 4 new pages); counts by source
  and decision; the sample's shared errors over its characters checked, with the 95% upper bound.
- AC-15 [eval] (round 4, no provider call) the V2 baseline on ds@v2 (B_abs, B_abs_ar, B_meta; each metric with its
  version, n, denominators, run id, date) and S-37's run rescored on ds@v2, indicative (D-31), beside the same run
  rescored on ds@v1 with the same versions, never beside its stored @v1 numbers (decision 1 of `[DOC r49]`).
- AC-16 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines; pytest with `-X
  warn_default_encoding` green; `uv lock --check`, no new dependency; `git status --short` only Touches; the R-12
  count; doc lint PASS; [manual] the owner reports both CI jobs green.
- AC-17 [unit, integration] (round 2's follow-up, decision 5 of `[DOC r47]`) on synthetic drafts and references: each
  rule classes only its own difference A and the rest B, a tatweel-only difference outside the year's marker B, in a
  name or any other field (decision 2 (b) of `[DOC r48]`); forced units, item13's title, disagreeing drafts and pages
  never candidates; the bulk saves each open class-A unit, the drafts' value with its rule, never a decided one, and
  refuses another set than the one shown, a POST without the token or from elsewhere; class B's table lists class B
  only, its choices saved as normal decisions; values shown as text; counts and ids only printed.
- AC-18 [unit] (decision 4 (b) of `[DOC r47]`) I-59's first PASS on both recorded once; `check` then reads the record,
  no transcript, and fails when a guard log changed or the record is unreadable; a failing check records nothing.
Evidence to show: the AC commands with output; `check`'s and the comparison's counts; the page's start line; the
  reports; the R-12 count per round.
Rollback: revert the PR (evals code and tests, INSTRUCTION.md, eval/ds-v2/, eval/manifest.json, the new eval/runs/
  folders, docs); eval/local/ds-v2/ stays local for the owner; ds@v1 needs nothing (never changed); no database,
  dependency, settings, prompt or CI change.
Stop conditions: a premise false (a photo or reference missing, not 18 pages); a session on another model, one whose
  canary was not refused or whose log shows an allowed call outside its set (its drafts void, the session redone);
  the guard not loaded through `--settings`, or Fable unavailable (reported; the fallback is the owner's); the
  consent prompt declined (D-F waits); a shared error in the sample (`write` waits for the owner's choice, Q5 (a)); a unit undecided
  or stale at `write`; any API call (R-19: none planned), the key read, printed or logged, or an `ANTHROPIC_` name in
  a session (R-11); a new dependency, a CI change, a V2 import or real data in a test, fixture, log, doc or committed
  file but ds@v2's references and manifest (R-10, R-25, R-26); an edit to eval/item*/ or to a stored run's files
  (§3.5); a change to libtool/ beyond field-contract@v2's tatweel rule (`[DOC r50]`) and a bug fix with its failing test
  first (R-28). R-12 and the doc sizes never are.
Touches (expected): round 1: backend/evals/ds_v2/ (new: __init__, __main__, instruction.v1.md, prepare, guard,
  drafts), tests/unit/test_ds_v2_{prepare, guard, drafts}.py (new); round 2: evals/ds_v2/{compare, sample, page}.py,
  tests/unit/test_ds_v2_{compare, sample}.py and tests/integration/test_ds_v2_page.py (new), its follow-up (r47):
  evals/ds_v2/{bulk, review}.py, tests/unit/test_ds_v2_bulk.py and tests/integration/test_ds_v2_review.py (new); round 3:
  evals/ds_v2/write.py, evals/{dataset, item_scores, named, rescore, baseline}.py, tests/unit/test_{ds_v2_write,
  eval_dataset, eval_baseline}.py and tests/integration/test_eval_ds_v2_runs.py (new), evals/{abstract_metric, scoring,
  references, stats, runner, run, report, render}.py, evals/ds_v2/{__init__, __main__, decisions, sample}.py,
  tests/ds_v2_synthetic.py, tests/unit/test_eval_{scoring, report, stats}.py; round 4:
  eval/ds-v2/ and eval/manifest.json (new), the three new eval/runs/ folders (numbers and ids only), field-contract@v2:
  libtool/extraction/{tatweel (new), compose, tashkeel}.py, evals/{dataset, item_scores, references, scoring}.py,
  evals/ds_v2/{bulk, compare, write}.py, tests/unit/test_extraction_tatweel.py (new) and the changed tests; fixes with
  failing tests first; each round: the CLAUDE.md header, CLAUDE_V3.md (STATUS; §2, §3.1, §3.3, I-05), CLAUDE_V3_BUILT.md (§3.1 to
  §3.5, §4.2 to §4.4, §4.14), the newest HISTORY file. Must not touch: eval/item*/, the stored eval/runs/ files, the §4.2
  V2 runtime (eval/*.py included), libtool/ (but as above), the prompts, data/, backend/.env, .github/,
  .claude/settings.json, pyproject.toml's dependencies, uv.lock, .gitignore (eval/local/ ignored since S-09).
Pre-registration (A.3, round 4's [eval] runs; no provider call): dataset ds@v2 (its manifest), ds@v1 beside for S-37's
  run, rescored with the same versions; inputs V2's committed outputs (2026-07-20, qwen3-vl:32b and PP-OCRv5, one run)
  and S-37's stored run s37-full-20261117T054335Z, no new run, no order or seed; metrics field_strict@v2,
  field_lenient@v1, abstract_acc@v2 (L1 and L2), longest_deletion_run@v2, word_recall@v2, edit_burden@v2 (L1, and
  without it), tashkeel and punctuation spacing never counted (the versions of decision 1 of `[DOC r49]`, set before any
  of these numbers was computed); pooling: B_abs over the 17 pages with a V2 output (total edits over total reference
  characters), B_abs_ar over its 8 Arabic pages (page 1 of 01, 06, 08, 09; 02, 03, 04, 10), B_meta lenient over the 12
  items with valid V2 metadata (all but 03, 07, 12) on title, author, supervisors, year, college and department,
  language apart, keywords not in it (V2 has none); pages on the whole page (Q7 (a)); S-37 per setup and variant as its
  report pools; null truths as S-04's AC-2; denominators field-runs and page-runs, n stated, item07's missing output and
  03's and 12's null metadata named; no noise margin, tie-break, gate or abort but a split mismatch (that item refused)
  and a manifest mismatch (nothing scored); budget $0 of API (the sessions on the owner's subscription, Fable's credits
  by the owner's consent); prices not re-read (no paid call); everything reported, nothing gated.
Rounds (R-12; Q10 (a); calibrated on S-37's round 1, 1.3 times its estimate, and S-39's, 1.13), with the docs; no API
  call in S-12, so the credit's expiry (2026-12-06 UTC, I-39) binds S-14, not S-12. The owner's work on the page (the
  estimate of `[DOC r41]`, from S-37's counts, unverified for Fable and Opus): about 47 decisions (31 on the metadata,
  16 on the pages; range 35 to 90) and the 3 sample pages, about 1 hour 10 minutes (range 50 minutes to 2 hours 30);
  round 2 reports the real counts before the owner begins:

  | Round | Who | What it produces | Counted lines |
  |---|---|---|---|
  | 1 build | Claude Code | the drafting kit: INSTRUCTION.md v1, `prepare`, the guard, `check`, their tests; `prepare` run (eval/local/ds-v2/, gitignored); STATUS round 1 of 4 | about 1,100 |
  | D-F, D-O | the owner, two fresh Claude Code sessions (Fable, Opus) | 15 drafts each in eval/local/ds-v2/{fable, opus}/drafts/ and the guard's logs; no repository change | 0 |
  | 2 build | Claude Code | the comparison, the sample, the page and its decisions, their tests; then `check`, `compare` and `sample` on the drafts and the page ready (counts only in the docs) | about 1,230 |
  | A | the owner, on the page | every disagreeing and forced unit decided; the 3 sample pages read in full; decisions.jsonl | 0 |
  | 3 build | Claude Code, possibly during A | `write`, ds@v2 through the manifest, edit_burden@v2 and the page scores, rescore, the V2 baseline, the plan of named items and setups, their tests | about 1,430 |
  | 4 build | Claude Code | first decision 3 of `[DOC r49]` as the owner answers it; ds@v2 and eval/manifest.json written; the V2 baseline and S-37's run re-scored on ds@v2, S-37's on ds@v1 too [eval]; current truth; I-05 closed; STATUS In review | about 300, plus ds@v2's generated files (about 1,100 lines, reported apart: Q10 (a)) |
STATUS · written 2026-12-22 on v3-step-12-eval-harness · round 4 of 4, In review
Merged: PR #32 · 684adc8 · 2026-12-22
Result: r1 the drafting kit (15 drafts each); r2 the comparison, sample, page and bulk; A done (60 of 60, sample clean); r3 `write`, the @v2 metrics, rescore, the V2 baseline; r4 field-contract@v2, ds@v2, its numbers
Evidence: - [unit] r1 AC-1 3 and AC-2 8 (test_ds_v2_prepare.py), AC-3 38 (test_ds_v2_guard.py), AC-4 21 (test_ds_v2_drafts.py), failing first at collection, the fix's 11 too (`[DOC r43]`); r2 AC-6 29
  (test_ds_v2_compare.py), AC-7 4 (test_ds_v2_sample.py), I-59 10 (test_ds_v2_transcripts.py); r47 AC-17 7, r48 1 (test_ds_v2_bulk.py), AC-18 3 (test_ds_v2_transcripts.py) · [integration] r2 AC-8 16 (test_ds_v2_page.py),
  r47 AC-17 9 (test_ds_v2_review.py) and the POST fix's 1, failing first; r2's and r47's other tests after their code, 7 and 13 deliberate breaks each caught; r3's and r4's: Later evidence · [static] AC-16 r1 to r50:
  ruff, format, mypy (136 files), pytest 1,554 passed (1,489 at r49), `uv lock --check`, modules ≤ 400 lines, doc lint PASS · AC-9 [manual] the owner's report (`[DOC r49]`) · AC-5 [manual] the owner's (`[DOC r46]`),
  [static] `check` PASS on both; I-59: every transcript call matched to its guard log, the refusals blocked by the hook · R-12 r1 1,873, its fix 175, r2 2,954, r47 1,261, r48 162, r3 3,254, r4 771 counted
Not verified: CI on r4's commit; errors both drafts share beyond the 3 sample pages (one Arabic: I-60) and any in the metadata, which no sample covers; no gate and no model choice follow from the numbers (D-31, S-15)
Deviations from spec: r1: TodoWrite allowed (no file, no command); the hook's `onFailure: "block"` and 30 s timeout; auto memory off in the settings file too; `prepare` refuses a folder that exists
  · r2: the page over five modules and page.css (R-31), I-59 in transcripts.py; agreed units correctable, any page readable in full; a link from elsewhere opens the page (a GET), nothing else does
  · r47: the `drafts` choice; `classify` · r3: `write` refuses a value that breaks the contract; item_scores.py and named.py apart (R-31) · r4: the approved libtool/ change; three run folders, not two (ds@v1's beside)
Scope proof: `git status --short` and the untracked files → the Touches, the modules above, tests/ds_v2_synthetic.py and the four docs; untouched: eval/item*/ and the stored runs (git: no change), the V2 runtime,
  the prompts, data/, .github/, backend/.env, pyproject.toml, uv.lock, .gitignore; eval/local/ds-v2/ (gitignored) unchanged by r4, which wrote eval/ds-v2/, eval/manifest.json and the three run folders
Current-truth updates: BUILT §3.1 to §3.5, §4.2 to §4.4, §4.14; CLAUDE_V3 §2, §3.1 to §3.4     Rules/decisions: D-25, D-05 amended; field-contract@v2     Follow-ups: opened I-58, I-59, I-60; closed I-05, I-59
Later evidence (r43, 2026-11-21): CI on round 1's commit c9f98c7, Draft PR #32 (owner, 2026-11-21): backend-linux green; backend-windows 1 failed,
  1161 passed (test_ds_v2_prepare.py: KeyError 'item01/inner.jpg', its tree helper's Windows separators), fixed by round 1's fix (`[DOC r43]`)
Later evidence (r45, 2026-11-21): D-F's first start (owner, Claude Code 2.1.322): `/hooks` listed no PreToolUse hook, so the owner left before the
  paste (the spec's stop condition). The cause was 2.1.322's `/hooks`, which left `--settings` hooks out (fixed in 2.1.327), not the settings file:
  `claude doctor` found no invalid entry on 2.1.322 or 2.1.330, `claude -p` on synthetic files ran the guard from `--settings` on both, and 2.1.330's
  `/hooks` lists it in the session's folder · [unit] 19 new tests (the settings' hook schema; MCP and other tools refused), pytest 1,293 passed
Later evidence (r46, 2026-11-21): D-F and D-O (owner, 2026-11-21): Claude Code 2.1.330 in VS Code's integrated terminal, `/hooks` listing the guard
  first ("7 hooks on 5 events"), `--strict-mcp-config`; D-F on Fable 5.2 and D-O on Opus 5.5, 15 drafts each; each was refused the canary and one
  Bash call (D-F a chained command, D-O `ls`/`cat`); D-O's items 01 to 05 rest on its first reading (they left its context before a second look);
  the Fable consent prompt not reported; `check` PASS (owner)
Later evidence (r47, 2026-12-19): on the real data, counts and ids only: `check` PASS and I-59's verdict recorded at 2026-12-19T11:11:26Z (D-F 149 calls,
  D-O 126, each matched to its guard log, the 2 refusals of each blocked), the transcripts no longer read; `classify`: 25 candidates, class A 10
  (year-marker 7, tatweel 1, title-separator 2), class B 15, 60 units open with the 3 full reads; the page: /, /bulk, /review 200, a tokenless POST 403,
  no decisions.jsonl written; on a copy, the bulk saved 10 decisions, 50 units left open, a second POST 400
Later evidence (r48, 2026-12-19): the owner's answers to r47's two questions (`[DOC r48]`): 1 (a) "a unit on a sample page" is that abstract page's
  own unit, never a metadata unit, as built; 2 (b) a tatweel-only difference is class A only in the year's marker, so item03/supervisors moved to
  class B · [unit] test_ds_v2_bulk.py: the new tatweel test and the changed cases, 4 tests failing before the change, all passing after; pytest
  1,373 passed · on the real data, counts and ids only: `check` PASS from the recorded verdict, transcripts not read; `classify` class A 9
  (year-marker 7, title-separator 2, parallel-title 0), class B 16, 60 units open; on a copy, the bulk over HTTP saved 9 decisions (303), 51
  units left open, a second POST 400
Later evidence (r49, 2026-12-22): round 3 · [unit] AC-10 33 (test_ds_v2_write.py), AC-11 11 (test_eval_dataset.py), the @v2 scorers and the burden
  39 more (test_eval_{scoring, stats}.py), AC-13 4 (test_eval_baseline.py) · [integration, stub] AC-11 and AC-12 29 (test_eval_ds_v2_runs.py) ·
  failing first: the scoring rule (33 cases), the loader's tests (at collection) and three bugs' tests; the others written with or after their
  code, 123 deliberate rule breaks each caught, 25 of them only by tests they led to · on the real data, counts and ids only: `check` PASS;
  `write --dry-run` composes the 15 items and 18 pages and refuses one value, item03's supervisors (decision 3 of `[DOC r49]`), nothing written ·
  on a scratch copy with that unit decided as the drafts read it, deleted after: 16 files written and read back through the manifest; S-37's run
  rescored on ds@v1 equal to its stored scores in every verdict, code, critical error, lenient result and cost (666 executions), S-04's too (61);
  the baseline's subsets 17 pages, 8 Arabic, 12 items (no accuracy read or recorded) · CI green on 0a02697 (owner)
Later evidence (r50, 2026-12-22): round 4 · CI green on 69791ea, both jobs (read with `gh`) · field-contract@v2 [unit, integration]: 65 new tests
  (test_extraction_tatweel.py 40, test_extraction_compose.py 14, test_ds_v2_write.py 9, test_ds_v2_compare.py 1, test_extraction_service.py 1);
  failing first: the rule's file (at collection), composing and the service (11), `write` and the loader (8); 53 deliberate breaks, the 52 that
  change behaviour caught, 5 of them only by tests they led to · AC-9 [static] a current decision for each of the 60 units that need one ·
  AC-14 [static] the dry run composed the 15 items, none refused, the rule changing item03/supervisors and item13/title only; `write` then wrote
  15 references and the manifest, read back through it; `git diff --stat v2-final -- eval/item*` empty; settled: 07's college and department,
  13's title, 14's year (none printed) and the 4 other-language pages; by source: opus 28, drafts 21 (7 in bulk), fable 7, ds@v1 1, confirmed 3;
  the sample: no shared error in 4,524 characters, at 95% at most 10 of 18 pages, 0.066% of characters were errors independent · AC-15 [eval]
  (2026-12-22, no call, no key) s12-v2-baseline-20261222T103454Z on ds@v2: B_abs 96.2% (17 pages), B_abs_ar 92.3% (8 pages), abstract_acc@v2;
  B_meta 48/72 (67%) field_lenient@v1, 41/72 field_strict@v2 (12 items; 03, 07 and 12 left out) · S-37's run, indicative (D-31), rescored on
  ds@v2 (s12-rescore-20261222T103448Z) and on ds@v1 (s12-rescore-20261222T103452Z) with the same versions, its stored files byte-equal after:
  with the cover, lenient 268 to 270 of 270 field-runs on ds@v2 and 261 to 263 of 285 on ds@v1; pages 99.8% to 99.9% pooled and 98.7% to 98.8%;
  every pair of setups a tie within §3.4's margin (CLAUDE_V3_BUILT §3.4)
Later evidence (r51, 2026-12-22): CI green on r4's commit c5fd083, both jobs (read with `gh`: backend-linux 1m1s, backend-windows 1m43s);
  merged by the owner as 684adc8 (PR #32, a merge commit, 2026-12-22 14:04 +0300)

## [CORRECTION r51] 2026-12-22 — I-60's two pages: the comparison page reads and corrects them, but gives no button to confirm them

Was (`[DOC r50]`, I-60's draw): "Nothing was built for it: the page already opens any page's full read"; I-60's next action:
"each page read in full against its photo and confirmed or corrected on the comparison page".
Is: the page opens any abstract page's full read and offers the correction form on it, but the button that confirms a page
as read without an error is shown on the sample's 3 pages only, so the owner could not record a clean reading of
item08/abstract1.jpg or item03/abstract1.jpg.
Source (synthetic data and the code, 2026-12-22): on 6 synthetic pages, the 3 of the sample show both forms and the 3
others the correction form alone; the server itself accepts a confirmation of a page outside the sample (303); evals/ds_v2/
decisions.py's `needs` counts a full read as due on the sample's pages only.
What follows: S-14's round 1 gives a reopened page both buttons (its spec, AC-5), and the owner reads the two pages after it.
item01's 5 spans could already be decided again without code (a decided span's card still offers its choices), but nothing
would mark them as due, and `write` would not wait for them; `reopen` does both.

## [DOC r51] 2026-12-22 — S-14 spec round: kickoff (S-12 Done and archived; compaction); owner decisions 1–6; the S-14 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-14-prompts-v1 at 684adc8, equal to `origin/v3` and to its
  origin branch, clean, docs at r50. `git fetch`: S-12's PR #32 is merged into `v3` as a merge commit (684adc8,
  2026-12-22 14:04 +0300, "Merge pull request #32 from MB-1424/v3-step-12-eval-harness"; parents d13da69, the previous
  `v3` tip, and c5fd083, round 4's commit, whose tree it equals); no step is In progress or In review on another branch.
- State changes: S-12 In review → Done (Merged: PR #32 · 684adc8 · 2026-12-22); S-14 Proposed → Planned (this spec round;
  the §9 spec replaces its §6 outline); header Now S-14 (Planned), Next S-15 (the lowest-# Proposed or Planned step that
  is not an owner step).
- S-12's STATUS before the move: the Merged line filled; "Later evidence (r51, 2026-12-22): ..." appended (A.2), CI green
  on c5fd083, both jobs, read with `gh`; it keeps A.2's 15 counted lines, which lint item 4 checks in the new record.
- Archival (item 9): `[S-12 RECORD]` (339 lines with its heading, 38,267 bytes, SHA-256
  081c15f3ff6de3ffbf5726a3e8c37350b49e69e3620e209e441254122d94bb84) moved verbatim, just above
  `[CORRECTION r51]`; it equals §9 lines 927–1261 at 684adc8 but for the two kickoff edits above (a diff shows those lines
  only). CLAUDE_V3_BUILT §3.1's one pointer to that spec now names the record.
- Read for this round: CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md in full to their END lines, by this session; of
  HISTORY `[DOC r41]`, `[I-05 CLOSED]`, `[CORRECTION r50]` and `[DOC r50]` in full, and by search in both files the passages
  and ledger rows the spec cites, not the files in full.
- Compaction (item 12): after item 9, CLAUDE_V3.md held 121,390 bytes, under its 125 KB budget: no block of it moved.
  CLAUDE_V3_BUILT.md held 41,663 bytes, over its 40 KB budget. Moved verbatim to the end of this entry: §4.2's
  file-by-file text of S-04, S-37, S-39 and S-12 (29 lines, 3,135 bytes, SHA-256
  b17a99e00d25aeeb0d01edf4693fe10664c0a43924e9e06d2288455be85f5b12), the largest block no unfinished step relies on (git and
  each step's record hold the same facts), as r27 and r32 moved the older steps' lists; one pointer line left. Sizes at
  the kickoff's end: CLAUDE.md 19,914 → 19,914 bytes (116 lines); CLAUDE_V3.md 159,288 → 121,390 bytes
  (1,315 → 979 lines); CLAUDE_V3_BUILT.md 41,663 → 38,641 bytes (402 → 374 lines).
- Owner decisions (the prompt, 2026-12-22), in substance, each cited "decision k of `[DOC r51]`":
  1. The year rule of item13, answering Q1 of `[DOC r50]` with (b): kept as a precaution; S-14 measures the metadata
     prompt with and without it and drops it if any other field gets worse.
  2. item01/abstract1.jpg, answering Q2 of `[DOC r50]` with (a) for this page: the owner reads its 5 word spans again on
     the comparison page; only those 5 are reopened; corrections go into ds@v2.1.
  3. item10/abstract1.jpg: no second reading for decimal marks. In scoring, a comma, an Arabic comma and the Arabic
     decimal separator count as the same mark, only between two digits; new metric versions, and the V2 baseline and
     S-37's run scored again without a call before any S-14 run. Spans about anything else are counted and reopened too:
     there are none (below).
  4. The smallest useful S-14: the known defects fixed, I-56 included, the year rule tested, then the freeze; the draft
     prompts already score about 99.8% on the abstracts and 72 of 72 fields on ds@v2, so tuning on the same 15 items
     risks overfitting. This session agrees (the spec's Why now).
  5. The budget: $100 of API credit, unused, expiring 2027-01-03 09:29 in Riyadh (06:29 UTC), no payment method; S-14 and
     S-15 estimated apart, a hard cap for each, and whether both fit before that date.
  6. The dev key expires on 2026-12-31: the exact renewal steps, the key never asked for.
- Measured for the spec, read only, on the stored files (counts, ids and character classes only, R-10; previews on
  scratch code, no [eval] evidence; no call, no key read):
  - item10's 15 disputed spans: each differs by one mark between two digits, the Arabic decimal separator in the Opus
    draft and a comma in the Fable draft, and by nothing else: 0 to reopen.
  - item01's 5 spans hold 6 marks, each a full stop in the Opus draft and a hyphen in the Fable draft. Scored both ways in
    memory, the two readings move Sonnet's and Opus's page edits in opposite directions; the numbers are left out here
    so that the owner decides from the photo alone, and round 2's re-score shows them after.
  - The decimal rule on S-37's stored run: page edits over 9 runs a model 391 → 252 (Sonnet) and 201 → 56 (Opus), no
    page-run worse, 0 of 3,150 metadata field scores changed.
  - Its place: folded before punctuation spacing is dropped, a list of numbers with a space on one side only, equal at
    @v2, would differ, against decision 1 of `[DOC r49]`; folded after, it stays equal, and a list's comma counts as the
    same mark too. Both orders give the same edits on all 252 stored pages; the spec takes the second.
  - The loop rule: today's flags 1 of ds@v2's 18 pages and 18 of S-37's 252 outputs, all item10's, whose page prints one
    8-word run 6 times; back to back, none, and none of V2's outputs; the highest share of repeated words on a printed
    page is 27.4%.
  - Two-language keywords: 0 of 6 reference pages with keywords, 0 of 72 stored outputs.
  - The kit can be reopened: comparison.json and decisions.jsonl still have the SHA-256 in eval/manifest.json; `check` PASS.
- The S-14 spec (§9), drafted from its §6 outline (removed, not Done: 6 lines, 655 bytes, SHA-256
  855f860a178e47b7790d6e7f51e62fcdb37aeb0f35ef316307d3f14fa26293fe; git keeps it), the prompt's points, I-54, I-56, I-58 and
  I-60, §0's spec-round rules and the ledger rows its last Decided item lists. The outline's "at most 4 measured
  iterations" gives way to one A/B (decision 4).
- Budget (S-37's measured costs at today's prices, which are the same; no second attempts):

  | Run | Calls | Expected | Time | Cap | The Console check needs (§3.4) |
  |---|---|---|---|---|---|
  | S-14 round 3, the A/B | 180 | $7.21 | about 11 min | $10 a run, $20 for the step | $14.42 |
  | S-15, all 11 setups, 3 runs | 477 | $16.49 | about 41 min | $40 | $32.98 |

  Together about $23.70, at most $60 by the caps, against $100 of credit and the workspace's $80 a month (reset
  2027-01-01 UTC). The money fits. In time, S-14 fits; S-15 fits only if its run ends before 2027-01-03 06:29 UTC, after
  its own spec round and I-06; if it slips, it waits for the next cycle's credit, and only this cycle's rest is lost.
- The dev key's renewal (decision 6), the owner's steps, any time before S-14's paid run:
  1. The Console's API keys page, **Create key** (if it first offers other ways to connect: **Somewhere else**); a name;
     **Expires**: a custom date, 2027-03-31 recommended, later than 2027-01-17 in any case (§3.4's 14 days after the
     credit's last day), since it cannot be changed afterwards; **Linked account**: the owner's own; **Scope**: the
     workspace library-tool-dev, not the organization. The key is shown once: straight into the password manager.
  2. In backend/.env the owner replaces only the value after `=` on the line that begins `PROVIDER_API_KEY=` (no `export`,
     no second line with that name), saves and closes the file before the next prompt.
  3. No key-expiry setting exists yet: `PROVIDER_KEY_EXPIRES` (§4.10) comes with S-18 or S-29, and until then settings
     refuses that name in backend/.env as unknown, so it must not be added.
  4. The §3.4 Console check, then the live check (CLAUDE_V3_BUILT §4.2; 3 calls, $0.0028 when measured).
  5. Once it passes, **Disable** the old key; **Delete** it after S-14's paid run. Claude Code is told the new expiry date
     and that the check passed, never the key.
- External facts verified (pages read 2026-12-22 through a fetch tool, quotes as returned):
  https://platform.claude.com/docs/en/release-notes/overview (December 21, 2026: "We've launched Claude Opus 5.6" and
  "We've launched Claude Sonnet 5.6"; "On models later than Claude 5.5, a response with structured outputs or strict tool
  calls can stop with the new stop reason `schema_enforcement_failed`");
  https://platform.claude.com/docs/en/models/opus-5-6/whats-new-opus-5-6 ("Claude Opus 5.6 requires 30-day data retention
  unless your organization is eligible to use it with zero data retention"; the effort levels are the same five, "but a
  level doesn't mean the same amount of thinking on each");
  https://platform.claude.com/docs/en/about-claude/model-deprecations (claude-opus-5-5 active, retirement "Not sooner than
  September 22, 2027"; claude-sonnet-5-5 "Not sooner than September 28, 2027"; "at least 60 days' notice");
  https://platform.claude.com/docs/en/about-claude/pricing (Sonnet 5.6 and 5.5 $2, $2.50, $0.10 and $10; Opus 5.6 and 5.5
  $4, $5, $0.20 and $20: input, 5-minute cache write, cache hit, output per million tokens, as in settings.toml);
  https://platform.claude.com/docs/en/manage-claude/api-keys ("you can't change the expiration afterward"; "If the key
  lasts at least 3 days, Anthropic emails the key's creator before it expires"; an expired key returns a 401 and "can only
  be deleted, not turned back on"; "**Disable** can be undone", "**Delete** is permanent");
  https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers ("Unused credits expire at the end of each
  billing cycle (or monthly for annual plans) and don't roll over"; "If the organization has no credits left, API
  requests stop until your next monthly API credits arrive"; Claude Code is not covered).
  Unverified: whether the organization limits a key's longest expiry (the Console then offers no later date).
- Found: D-31's revisit trigger "a new Sonnet or Opus model id" fired on 2026-12-21 (R-08): Q4; D-31's row unchanged.
- Owner questions raised in the report, not applied (the round-1 kickoff records the answers in the S-14 spec):
  - Q1 When the year rule is dropped: (a) any field right fewer times with it, of 45 runs, on either model, strict or
    lenient, the year itself on the lenient score only; a tie keeps it (recommended: decision 1 as written, and a chance
    drop costs nothing, since no stored output needs the rule); (b) only from 2 fewer of 45, so one slip does not decide;
    (c) as (a), on the lenient score only.
  - Q2 The loop rule: (a) copies back to back (recommended: no printed page on record trips it, and a loop it misses is
    still on the screen for the librarian, while a false alarm hides the page); (b) (a), or half of the page's words
    repeated (also catches a looped line with a changing number; one new setting, no page on record above 27.4%); (c)
    today's rule with `repeat_times` 7 (one number changed; misses loops of 3 to 6 copies).
  - Q3 I-60's two Arabic pages: (a) read in the same sitting as item01's 5 spans, so 7 units and one ds@v2.1 at most
    (recommended); (b) only the 5 now, the two pages before S-15 (an error found then makes another dataset version and
    another re-score).
  - Q4 Sonnet 5.6 and Opus 5.6, out since 2026-12-21 at the same prices: (a) S-14 and S-15 stay on 5.5, as D-31 stands,
    and 5.6 is checked after S-15 as its own small step, a proposed I-row (recommended: every measurement is on 5.5,
    which stays available until at least September 2027 and leaves little to gain on these items, and the date is tight);
    (b) both 5.6 models join at effort medium: about $7.21 more in S-14 and $6.31 more in S-15 if they use the same tokens,
    with new price rows, the new stop reason and a live check first; (c) 5.6 replaces 5.5: S-37's evidence no longer
    counts, and an indicative run comes first.
  - Q5 Rounds and caps: (a) three rounds; caps $10 a run and $20 in all for S-14, $40 for S-15 (recommended); (b) rounds 1
    and 2 as one, about 2,900 lines at S-12's pace: one commit fewer, a harder review; (c) as (a), but with S-37's stored
    runs as the arm without the rule: $3.60 less, and any change in Anthropic's serving since 2026-11-17 would read as
    the rule's effect.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-14 outline, replaced by the §9 spec; the S-15 outline (the
  adjudication's dataset version, the expected cost); §3.1's adjudication bullet (ds@v2.1 may now be S-14's, so S-15's
  corrections are "ds@v2's next version"); §3.4's prompts bullet (one A/B, decision 4); §7's owner queue; I-06, I-39,
  I-54, I-56, I-58, I-60.
- Current-truth updates (item 10): none of a built part in a spec round; CLAUDE_V3_BUILT §3.1's last bullet names what is
  still open after decisions 2 and 3; CLAUDE_V3 §3.2 gains decision 3 as a target.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.1, §3.2, §3.4; §6 rows S-12 and S-14, the S-14 outline (removed),
  the S-15 outline; §7 owner queue, I-06, I-39, I-54, I-56, I-58, I-60; §9 S-12 (archived), S-14 (spec added).
  CLAUDE_V3_BUILT: header; §3.1 (the pointer to S-12's record; its last bullet); §4.2 (moved). This file: `[S-12
  RECORD]`, `[CORRECTION r51]`, this entry. State changes: S-12 In review → Done; S-14 Proposed → Planned.
- Checked and left unchanged: D-31 (Q4) and D-25; §3.2's to §3.4's @v2 names (round 1 builds @v3); §4.15 (its prices still
  hold; 5.6 waits for Q4); I-13, I-22, I-57; the S-13 and S-16 outlines; CLAUDE.md's rules; the code, the prompts, the
  settings, eval/.
- Dismissed:
  - dismissed: item01's 5 spans can be decided again without `reopen` — true, but unmarked, and `write` would not wait.
  - dismissed: the credit could pay for more prompt iterations — decision 4: the limit is the 15 items, not the money.
- Documentation domains: platform.claude.com
- R-12 (reported, never a stop): docs 399 counted lines (CLAUDE.md 2, CLAUDE_V3.md 216, CLAUDE_V3_BUILT.md 10, this file
  171), the two verbatim moves left out (335 lines of S-12's section, 29 of CLAUDE_V3_BUILT §4.2); no code, no test; a
  spec round has no estimate.
- Size at the end: CLAUDE_V3.md 139,444 bytes and 1,145 lines, over its 125 KB budget and 135 KB limit through this
  round's own text (the S-14 spec, 16,911 bytes), which item 12 allows inside the step (the lint warns), keeping 113,764
  bytes from 684adc8; CLAUDE_V3_BUILT.md 38,692 bytes and 375 lines, under its 40 KB budget; CLAUDE.md 19,914 bytes and
  116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 4,845 lines.
- The block moved from CLAUDE_V3_BUILT §4.2, byte-equal between its fences:
```
Built in S-04 round 1: evals/{scoring, references}.py, the shadda change in evals/abstract_metric.py, flags.py's
public names and tools/check_docs.py's temporary limits (Q11 of `[DOC r33]`), with tests/unit/test_eval_{scoring,
references}.py, test_abstract_metric.py's two adapted tests and test_check_docs.py's limit tests. Round 2:
evals/{runner, records, report, render, run}.py, .gitignore's `eval/runs/*/raw/` and CLAUDE.md §7's command, with
tests/integration/test_eval_runner.py and tests/unit/test_eval_report.py. Built in S-37 round 1: evals/stats.py, the
full plan and `--plan full` (runner.py, run.py), the reference-defect table (references.py), the report's S-37
sections (report.py, render.py), the thinking count (provider/{types, classify, adapter}.py, records.py) and
settings.toml's 280 s, with tests/unit/test_eval_stats.py and the changed tests of S-04 and S-10.
Built in S-39: tools/check_docs.py reads this file (items 1, 2, 5, 6 and 7), counts every §9 STATUS (I-55) and holds
CLAUDE_V3.md's 125 KB and 135 KB again in place of S-04's temporary limits, with tests/unit/test_check_docs_built.py and
test_check_docs.py's restored-limit and I-55 tests.
Built in S-12 round 1: evals/ds_v2/{__init__, __main__, prepare, guard, drafts}.py and instruction.v1.md, with
tests/unit/test_ds_v2_{prepare, guard, drafts}.py; round 1's fix (`[DOC r43]`): `posix_key`, so every relative
path the kit keys by is POSIX on every OS, and the guard reading a pattern the POSIX and the Windows way alike; r45
(`[DOC r45]`): tests of the guard's settings against the documented hook schema and of MCP tools refused. Round 2
(`[DOC r46]`): evals/ds_v2/{compare, sample, decisions, page, views, cards, markup, transcripts}.py and page.css,
`set_sha256` and `drafts_sha256` (__init__.py), the commands compare, sample and serve and I-59's transcript check in
`check` (__main__.py), with tests/unit/test_ds_v2_{compare, sample, transcripts}.py, tests/integration/test_ds_v2_page.py
and tests/ds_v2_synthetic.py (the shared synthetic layouts); test_ds_v2_drafts.py's command test given synthetic
transcripts. Its follow-up (`[DOC r47]`): evals/ds_v2/{bulk, review}.py, the `drafts` choice and the bulk mark
(decisions.py), I-59's recorded verdict (transcripts.py), the command classify, the page's /bulk and /review and its
Referrer-Policy same-origin, with tests/unit/test_ds_v2_bulk.py and tests/integration/test_ds_v2_review.py. Round 3
(`[DOC r49]`): evals/ds_v2/write.py and evals/{dataset, item_scores, named, rescore, baseline}.py, the @v2 metrics
(abstract_metric.py, scoring.py), ds@v2 in references.py, runner.py, run.py, report.py, render.py and stats.py, the
sample's bounds (sample.py), with tests/unit/test_{ds_v2_write, eval_dataset, eval_baseline}.py and
tests/integration/test_eval_ds_v2_runs.py. Round 4 (`[DOC r50]`), field-contract@v2: libtool/extraction/tatweel.py, used
by compose.py; compare.py (the five fields as read), write.py (the rule in the references, what it refuses, the units it
changed) and dataset.py (`FIELD_CONTRACT`), with tests/unit/test_extraction_tatweel.py; eval/ds-v2/ and
eval/manifest.json.
```

## [I-54 CLOSED] 2026-12-22 — Keywords printed in two languages get the two-language flag as their own

Row at closing:
| I-54 | risk | L | Keywords on a two-language abstract page: two_languages_on_page checks the page's text only (decision 1 of `[DOC r30]`), so such a page's keywords may print both languages unflagged, the joined keywords' other_language check finding nothing when neither script holds the 70% share | S-14 round 1 (its spec): the same flag on the keywords, by the same share (decision 2 (a) of `[DOC r31]`) | — |

Answer (S-14 round 1, `[DOC r52]`; decision 2 (a) of `[DOC r31]`): `page_flags` (libtool/extraction/flags.py) checks an
abstract page's keywords by the same share as its text (0.10) and puts two_languages_on_page on the keywords, apart from
the text's own flag. The page's outcome, its place in the abstract and what is composed do not change. The tests failed
first (3 on the flags, 1 through the service). Its hits are tested on synthetic pages only: no page on record prints
such keywords (0 of ds@v2's 6 pages with keywords, 0 of the 72 stored outputs with keywords).

## [I-56 CLOSED] 2026-12-22 — A loop is a passage standing 3 times back to back; item10's printed repetitions no longer hide its page

Row at closing:
| I-56 | bug | H | The loop rule (`[extraction.flags]` `repeat_words` 8, `repeat_times` 3) flags an abstract page that prints a passage repeatedly: item10's page in all 18 of S-37's page-runs, whose ds@v1 reference trips the same rule (`[DOC r38]`), and ds@v2's too, the page printing one 8-word run 6 times (`[DOC r51]`); item03's page prints a passage twice, which the model copied as printed, rightly (field-contract@v1; the same cause, AC-9 of `[DOC r39]`). In the app such a page is suspect and never shown; at S-15 every setup would count 3 looped page-runs where G-A allows none (C3 (a) of `[DOC r39]`, owner, 2026-11-17) | S-14 round 1 (its spec): copies back to back in place of runs found anywhere (Q2 of `[DOC r51]`), tested first (R-28) | S-15 |

Answer (S-14 round 1; decision 2 (a) of `[DOC r52]`, owner, 2026-12-22): abstract_repetition fires when a passage of any
length stands at least `repeat_times` (3) times back to back, `repeat_words` × `repeat_times` (24) words or more in all,
in place of an 8-word run found 3 times anywhere on the page; the settings' two values are unchanged. The tests failed
first (R-28). On the stored outputs [eval] (s14-rescore-20261222T135849Z, no call): item10's page is flagged in 0 of its
18 page-runs, 18 before, and its abstract is composed in all 18; no other page of the 252 was or is flagged. No page of
ds@v2 (18) and none of V2's outputs (17) trips the rule. It misses a passage repeated with other words between and a
looped line with a changing number, as the question said; a loop that runs to the token cap is OUTPUT_TRUNCATED already.

## [DOC r52] 2026-12-22 — S-14 build round 1 of 3: owner decisions 1–5; one decimal mark and @v3 metrics, the loop rule, the keywords' flag, `reopen`; V2 and S-37 scored again; 7 units open; I-54 and I-56 closed, I-61

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-14-prompts-v1 at c77a2b4 (the r51 commit), equal to its origin
  branch; `git fetch`: `origin/v3` still 684adc8, so no merged step to record and nothing to archive; no PR from the
  branch yet; docs at r51 and clean. The definition of ready (A.1) is met: S-12 and S-37 Done, Q1 to Q5 answered below.
- Owner decisions (the prompt, 2026-12-22): (a) for all five questions of `[DOC r51]`, each cited "decision k (a) of
  `[DOC r52]`":
  1. Q1: the year rule is dropped when any other field is right fewer times with it than without it, of 45 runs, on
     either model, strict or lenient, the year itself on the lenient score only; a tie keeps it.
  2. Q2: the loop rule flags copies directly after each other.
  3. Q3: I-60's two pages are read in the same sitting as item01's 5 spans: 7 units, one ds@v2.1 at most.
  4. Q4: S-14 and S-15 stay on the 5.5 models.
  5. Q5: three rounds; caps of $10 a run and $20 in all for S-14, $40 for S-15.
- Owner instruction (the same prompt): Sonnet 5.6 and Opus 5.6 are checked after S-15: I-61.
- Built, the tests first (32 cases, new or changed, failed before their code):
  - The decimal mark (decision 3 of `[DOC r51]`; scoring only): `fold_decimal_marks` (evals/abstract_metric.py) reads a
    comma, U+060C or U+066B between two digits, of either script, as a comma, after the punctuation-spacing rule, on
    both sides of the field, page and plain operands. field_strict, abstract_acc, longest_deletion_run, word_recall and
    edit_burden are @v3; field_lenient@v1 stays, proved equal with and without the fold.
  - The loop rule (I-56): `_loops` (libtool/extraction/flags.py), on the two settings as they are: a passage of any
    length at least 3 times back to back, 24 words or more in all. It equals its plain definition on about 1.23 million
    random texts and takes at most 71 ms on hostile 8,000-word pages.
  - The keywords' flag (I-54): two_languages_on_page on the keywords, by the text's share, as their own.
  - `rescore`: the stored parts composed again, each stored page's flags and outcome set again and the abstract composed
    from them, as the service does (tested equal to its result); run.json counts the abstracts changed apart.
  - `evals.baseline --step`, as `rescore` has it: the new run's id names its step.
  - `reopen <unit> ...` (evals/ds_v2/): one line per named unit added to decisions.jsonl (choice `reopened`), all or
    none; a name that is no unit, given twice or open already is refused. A reopened unit waits for the owner whether or
    not it had to before; its earlier decision stays in the file, no longer counts and is not shown.
  - The page: the overview lists the reopened units with their state, and a reopened full read has both its buttons, so
    I-60's two pages can be confirmed (`[CORRECTION r51]`).
- Found on the page and fixed (R-28, each test failing first):
  - Found by clicking: once a correction was saved, a full read's card still showed the text from before it and started
    its form from that text, so a second correction would have dropped the first, and the "no error" button would have
    withdrawn the correction without saying so. The card now shows the corrected text, the change marked; the form
    starts from it; the button says that it withdraws the correction. S-12's code; no decision was touched, since the
    owner had corrected no page.
  - The closing line counted every line of the file as a saved decision, which `reopened` lines made untrue; it now
    gives the lines, the units decided and the units open.
- Clicked through in Chrome on synthetic data (real clicks on the served page; not §4's [browser-e2e], which is
  Playwright): the real command opened 7 of 10 units; the 5 spans decided by a draft's reading or typed, one by a double
  click, which saved it twice and no other span; one page confirmed by its button; the other corrected, corrected again
  with the first correction kept, then the correction withdrawn; 0 units open, no console error, the earlier lines byte
  for byte the same.
- On the real data (counts, ids and hashes only, R-10), rehearsed first on a copy, since deleted: `reopen` for
  item01/abstract1.jpg/text/1 to /5, item08/abstract1.jpg/page and item03/abstract1.jpg/page; decisions.jsonl 64 → 71
  lines.
  - Its first 64 lines have SHA-256 8349f158bd5386bce6924b93a2c9eee7922033a4025add03611b33a95557b89a, which
    eval/manifest.json recorded for ds@v2: all 60 decisions are in it, byte for byte.
  - 55 of them count as before, each equal; the 5 on item01's spans no longer count. 62 units need the owner; exactly 7
    are open.
  - `serve` on it: the overview and the item pages 200; the 7 links, forms and photos there; no earlier decision shown;
    the file unchanged by the visit. comparison.json and sample.json unchanged.
- Results [eval] (AC-6; ds@v2, the stored outputs, no call, no key). A number of one version is never compared with one
  of another; the edits show what the rules do to the same outputs:

  | Pages, pooled accuracy (edits) | abstract_acc@v2 (`[DOC r50]`) | abstract_acc@v3 |
  |---|---|---|
  | V2, B_abs: 17 pages, 32,440 characters | 96.178% (1,240) | 96.184% (1,238) |
  | V2, B_abs_ar: 8 pages, 14,860 characters | 92.281% (1,147) | 92.295% (1,145) |
  | Sonnet low: 42 page-runs, 75,903 characters, as each below | 99.855% (110) | 99.917% (63) |
  | Sonnet medium | 99.837% (124) | 99.899% (77) |
  | Sonnet high | 99.793% (157) | 99.852% (112) |
  | Opus low | 99.914% (65) | 99.976% (18) |
  | Opus medium | 99.914% (65) | 99.979% (16) |
  | Opus high | 99.906% (71) | 99.971% (22) |
  | S-37's page-runs flagged as a loop, of 252 | 18, all item10's | 0 |

  - Fields: none changed, in V2 (48/72 lenient, 41/72 strict) or in S-37's 3,150 field scores. No page-run has more
    edits, 25 have fewer: item10's 302 → 32 over its 18, item02's 37 → 23. Every pair of setups stays a tie within
    §3.4's margin.
  - Runs: s12-v2-baseline-20261222T103454Z and s12-rescore-20261222T103448Z at @v2, s14-v2-baseline-20261222T135907Z and
    s14-rescore-20261222T135849Z at @v3 (666 executions; 35 composed or flagged otherwise than S-37 stored them: 18
    abstracts by the loop rule, 17 titles by field-contract@v2, as at r50). The two new folders hold ids, fixed labels
    and numbers only; every other file of eval/ has the SHA-256 it had before.
  - I-06's bars do not move at one decimal: 94.2% pooled, 90.3% Arabic, 80% metadata.
  - What the numbers do not support: a model choice (S-37 is indicative: prompts v0, 3 runs a setup, ties; D-31). They
    include item01's page with its 5 spans as ds@v2 holds them, open again now; what the two readings do to the models'
    scores stays out of this entry, as out of `[DOC r51]`, until the owner has decided.
- The owner's sitting, before round 2 (a double click or a stop in between does no harm: each choice is saved at once):
  1. In a terminal at backend/: `.venv/bin/python -X warn_default_encoding -m evals.ds_v2 serve`. It says 71 lines and 7
     units open.
  2. In Chrome: 127.0.0.1:8765. The card of the reopened units links to the 7.
  3. item01/abstract1.jpg/text/1 to /5: each decided from the photo alone, one of the two readings or typed.
  4. item03/abstract1.jpg/page and item08/abstract1.jpg/page: the whole page read against its photo, then confirmed with
     its button, or corrected in the form and saved; the card then shows the page as it will be saved.
  5. Ctrl-C in the terminal: the last line says 62 units decided, 0 units open. Nothing of it is committed
     (eval/local/).
- Corrected in place in the S-14 spec (not Done; CLAUDE.md §5 item 7), the answers taking the place of the questions:
  Decision output; Decided (its binding list, the loop rule, the reopened units, the A/B's rejected control, the
  verdict); Out of scope (5.6: I-61); AC-5 (7 units); Touches (round 1's four further files); Pre-registration (the
  step's cap).
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (the reopened units), §3.2 (the fold, @v3), §3.3 and §3.4 (the
  numbers at @v3, in place of r50's at @v2, which `[DOC r50]` and the old runs keep), §3.5 (`rescore`), §4.2 (the
  commands), §4.3 and §4.4 (the flags), §4.14 (the tests); CLAUDE_V3 §3.2 to §3.4 (the metrics' names; decision 3 no
  longer a target).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.2, §3.3, §3.4; D-31 (its trigger's answer); §6 (S-14's state,
  S-15's Depends without I-56, S-15's outline); §7 the owner queue, I-06, I-22, I-39, I-58, I-60, I-54 and I-56 (moved
  to their closing entries), I-61 (new); §9 S-14 (above; its STATUS). CLAUDE_V3_BUILT: header; the sections above. This
  file: `[I-54 CLOSED]`, `[I-56 CLOSED]`, this entry. State changes: S-14 Planned → In progress; I-54 and I-56 open →
  closed; I-61 opened.
- Checked and left unchanged: the prompts and schemas; the settings' values; write.py, compare.py, sample.py, bulk.py,
  review.py; evals/named.py's cap, round 2's; I-13, I-57; §3.4's gates and margins.
- Dismissed:
  - dismissed: a link to a unit lands with the card's title line under the page's fixed top bar — cosmetic, the choices
    are in view; page.css is outside the round.
  - dismissed: the @v2 numbers in I-58's row and in Done records — measured at r50 and named with their version.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): code 397 counted lines, tests 553 (test_ds_v2_reopen.py 265 new; changed 288), docs 316
  (CLAUDE.md 2, CLAUDE_V3.md 95, CLAUDE_V3_BUILT.md 80, this file 139): 1,266 in all, against round 1's estimate of
  about 720, about 1,600 at S-12's pace. Apart: the two run folders.
- Size at the end: CLAUDE_V3.md 142,051 bytes and 1,160 lines, over its 125 KB budget and 135 KB limit inside the step
  (the lint warns; 139,444 bytes at r51); CLAUDE_V3_BUILT.md 39,977 bytes and 389 lines, under its 40 KB budget (38,692
  at r51); CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 4,984 lines.

## [DOC r53] 2026-12-23 — S-14 build round 2 of 3: the owner's sitting recorded, ds@v2 kept (0 of 5 values changed); the year rule's A/B built, its caps, going on after a stop, its dry run; I-06 as questions

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-14-prompts-v1 at ded3212 (round 1's commit), equal to its origin
  branch; `git fetch`: `origin/v3` still 684adc8, so no merged step to record and nothing to archive; docs at r52 and
  clean. PR #33 is open into `v3` as a Draft, its two CI jobs green on ded3212 (read with `gh`).
- Owner decisions (the prompt, 2026-12-23), in substance, each cited "decision k of `[DOC r53]`":
  1. The sitting is done: 78 lines, 62 units decided, 0 open; item01's 5 spans decided again, item03/abstract1.jpg and
     item08/abstract1.jpg confirmed clean on the page.
  2. ds@v2.1 and a re-score only if one of item01's 5 values changed; if none did, ds@v2 stays.
  3. The year rule's test: both prompt versions, both models, 3 runs of 15 items, the drop rule of decision 1 (a) and
     the caps of decision 5 (a) of `[DOC r52]`. It stops by itself at the cap and goes on without paying twice for a
     finished call.
  4. The round ends with the dry run and the stub tests: the number of calls, the worst-case cost, round 3's command.
  5. I-06 is prepared as plain questions, each with options and a recommendation; nothing of it is decided.
- The sitting (counts, ids and hashes only, R-10): decisions.jsonl 71 → 78 lines, SHA-256 22686f67…, its first 64 still
  the manifest's (8349f158…) and its first 71 still round 1's (6b6a476c…); the 7 new ones saved on 2026-12-22 from
  14:43:21 to 14:44:03 UTC. 62 units decided (opus 28, drafts 21, fable 7, confirmed 5, ds@v1 1), 0 open; the 55 others
  as they were.
  - item01/abstract1.jpg/text/1 to /5: 0 of 5 changed. Each is the Opus draft's reading again, its value identical.
    `write --version ds@v2.1 --dry-run` finds the same: units decided otherwise 0, items whose reference changes 0. So
    ds@v2 stays (manifest 856e3b6d…), nothing was scored again, and round 1's @v3 numbers stand.
  - What the two readings do to the scores, kept out of `[DOC r51]` and `[DOC r52]` until the owner had decided: on
    S-37's stored run (9 runs a model, at @v3) item01's page holds 161 of Sonnet's edits and none of Opus's; by the
    other draft's reading it would hold 90 and 153. All 14 pages give 252 and 56 as decided, 181 and 209 otherwise. So
    these 5 spans, 17 characters on one page, decide which model has fewer page edits. As decided, §3.4's margin still
    calls every pair of setups a tie.
  - What 5 clean pages of 18 support, at 95%, if each was read in full against its photo:
    - Of the 18 pages, at most 7 can still hold an error both drafts share (10 with S-12's 3 pages alone). Arabic: 3 of
      8 read, at most 4 left. English: 2 of 10 read, at most 7.
    - Of the 14 pages a setup reads, the ones S-15 scores, 4 were read (2 of 6 Arabic, 2 of 8 English): at most 6.
    - If errors fell independently: at most 0.037% of the characters (8,179 read) and 0.25% of the words (1,190); on the
      14 pages 0.047%, about 1 character an item. Errors cluster, so the true uncertainty is wider.
    - That is enough for §3.4's bars: S-37's setups were 3.5 points above V2 on the pages both read. It is not enough to
      tell Sonnet from Opus on the pages, which are 0.05 to 0.13 points apart. It does not show that the references hold
      no error, and it says nothing of the metadata, whose guard is ds@v1's disagreement.
    - One more clean page would lower the 7 to 5, three more to 4, four more to 3.
  - What the file cannot show: that a page was read in full. It keeps the clicks. The five confirmations came 74
    (item04), 8 (item07), 5 (item08/abstractEN), 11 (item03) and 14 seconds (item08/abstract1) after the click before
    them, for 142 to 311 words each, so the reading itself was done before or away from those clicks. The button says
    "read in full, no error in it", and the owner's word is the evidence [manual]; Q12 asks for it once, for all five.
- Built:
  - The two arms: libtool/extraction/prompts/metadata.v0-year.md (SHA-256 b5fabeda…) is metadata.v0 with date_printed's
    definition reconciled as the spec words it, and nothing else; v0 and abstract_page.v0 are unchanged and `CURRENT`
    still names them. A prompt's version may carry a suffix. A setup may name a version ("metadata sonnet medium
    v0-year"): its calls send it, and its name, the run record and the plan id carry it with its SHA-256. A plan that
    names none keeps its id (S-04's and S-37's computed again, equal).
  - The verdict (evals/ab.py), by decision 1 (a) of `[DOC r52]`: per setup and field, the item-runs with the field
    right, strict and lenient, the year lenient only; one lower count drops the rule, a tie keeps it; a call that the
    model failed has no field right; an item-run lost to infrastructure leaves both arms, by name, and more than 2 of an
    arm leave no verdict. The report opens with it.
  - The caps (evals/costs.py): $10 a run, $20 for all of S-14's paid runs together, $40 for S-15's. No item-run starts
    whose worst case could pass a cap.
  - Stopping and going on (evals/stored.py, runner.py, run.py): each result is on the disk before the next call. A run
    stops at its cap, on an abort (§3.4) or once two item-runs in a row are lost to an outage, their repeats included.
    The same command then goes on in a new folder, whatever ended the run, a crash included, and calls no finished
    item-run again: only a call that aborted and, after a crash, the one item-run under way. It refuses, without a call,
    a finished plan, a second run beside one still going, less money left than the next item-run's worst case, and a
    stored result that does not read back.
  - ds@v2.1, ready and not needed: `write --version ds@v2.1` (evals/ds_v2/correction.py) writes only when a decision
    changed a value; the named plan, `rescore` and the baseline take `--dataset ds@v2.1`.
- Conflict found and settled in the text (R-06): §3.4 says that an aborted run is not scored, and decision 3 asks for a
  run that goes on. Read as: a stopped run alone is never scored; the run that finishes its plan is, whole. §3.4 says so
  now. A run stopped by its cap was scored until now; no stored run is one.
- Found and fixed (R-28, the test failing first):
  - The cap counted an attempt that reported no cost, a timeout or a lost connection, as free (S-04's code). Anthropic's
    pages do not say whether such a request is billed (read today, below), so it now counts at its call's worst; one
    that was refused before any model read it still counts nothing. S-04's and S-37's runs had no such attempt.
  - Two dry runs at once could be told that another run is still going (this round's code).
- Tests: 112 new cases, 1,719 in all (1,522 unit, 197 integration; 1,607 at r52). The new parts' tests were written with
  their code, so 12 deliberate breaks of it were tried, and each made a test fail: among them an aborted call kept, a
  finished item-run called again, a lost attempt free, a tie that drops the rule, the year's strict count deciding, no
  step cap, both arms sending v0, a stopped run scored.
- Tried beyond the tests, on a fake API and synthetic data: the run command stopped with SIGKILL after 25 of 48 calls. A
  second command beside the live run was refused without a call. The same command afterwards took 24 item-runs as they
  were and finished: 49 requests for 48 calls, the one under way asked again. Once more, it was refused as finished.
- On the real data, no call and nothing written: S-37's run scored again in a scratch folder gives scores.json and
  report.md byte for byte as at r52 (666 executions), and S-04's 61 read too; every file that eval/ held before the
  round has its SHA-256 (487 files; Finder added two .DS_Store files, ignored by git).
- The dry run (AC-11; 2026-12-23): plan 3d519e0c9f17 on ds@v2, 180 item-runs and 180 calls. Expected $7.47 ($7.21 by
  S-37's measured costs). Every call at its 16,000-token cap would be $49.86, with every second attempt $99.73, so the
  worst case is what the caps allow: $10.00 for the run, $20.00 for the step, of which $0.00 is spent. Prices read
  today, unchanged.
- Round 3's command, in `backend/`, on one line; the same command goes on from a stopped run:
```
.venv/bin/python -X warn_default_encoding -m evals.run --plan named --step S-14 --items item01,item02,item03,item04,item05,item06,item07,item08,item09,item10,item11,item12,item13,item14,item15 --setups "metadata sonnet medium v0,metadata sonnet medium v0-year,metadata opus medium v0,metadata opus medium v0-year" --runs 3 --seed 20261222 --confirm 3d519e0c9f17
```
- The dev key and the Console check before round 3, in order. The steps of `[DOC r51]` still hold; only the amount
  moved, to twice the dry run's $7.47:
  1. The Console's API keys page, **Create key** (if it first offers other ways to connect: **Somewhere else**): a name;
     **Expires**, a custom date, 2027-03-31 recommended, later than 2027-01-17 in any case, since it cannot be changed
     afterwards; **Linked account**, the owner's own; **Scope**, the workspace library-tool-dev. The key is shown once:
     straight into the password manager.
  2. In backend/.env the owner replaces only the value after `=` on the line that begins `PROVIDER_API_KEY=`, saves and
     closes the file. No `export`, no second line of that name, and no `PROVIDER_KEY_EXPIRES` (S-18 or S-29; refused
     until then).
  3. The Console check (§3.4): on the Billing page, under **Promotional credits**, at least $14.94 left and the expiry
     2027-01-03 06:29 UTC; at least $14.94 of headroom under the workspace's monthly spend limit; the new key's expiry
     more than 14 days after the run.
  4. The live check on the new key, in `backend/`: `.venv/bin/python -X warn_default_encoding -m scripts.live_check` (3
     calls, $0.0028 when measured).
  5. Once it passes, **Disable** the old key, which expires on 2026-12-31; **Delete** it after round 3.
  6. Round 3's prompt gives the new expiry date, that the live check passed, the credit left and the headroom; never the
     key.
- I-06 for the owner: every number S-15 needs before its run, not decided here. In each, (a) is the recommendation,
  given on principle: a number that was written down before any Claude result was seen is kept, and only what does not
  work is changed (Q2, Q8, Q9 and Q10). On S-37's indicative run every setup passed every bar below and every pair of
  setups tied, so the bars say what is not good enough, while Q8 and Q9 may decide the winner.
  - Q1 How much worse than V2 may a setup read the abstracts? (a) At most 2 points, as planned: at least 94.3% in all
    and 91.1% on the Arabic pages; on an average page, up to 37 more characters to fix than the 68 that V2 leaves
    (recommended: it buys the end of V2's server failures). (b) No worse than V2: 96.3% and 93.1%. The plan's fixed
    minimum of 92.0% is below both and never decides.
  - Q2 On which pages and items are V2 and a setup compared? (a) Those both read: 13 abstract pages, 6 of them Arabic,
    and the metadata of 12 items. What V2 never read (item07's page; the metadata of 03, 07 and 12) is reported apart
    and still counts for failures, wrong years, invented values and the choice between setups (recommended: like with
    like). (b) Each on all it has: V2's 17 pages, 4 of them in the thesis's other language, which V3 does not read,
    against a setup's 14; Q1's bars would be 94.2% and 90.3%, or 96.2% and 92.3%.
  - Q3 How many of the six typed fields must be right? (a) 80%, as planned; V2 has 67% (recommended: it is only a floor,
    and the winner is the setup with the fewest characters to fix). (b) 90%. In both, a field that the thesis does not
    print is right when it is left empty; the language and the keywords are reported apart.
  - Q4 How many wrong years and how many invented values may a setup give in its 45 item-runs? (a) At most 1 of each, as
    planned (recommended: one can be chance, two are a pattern, and a librarian still checks every value). (b) None.
  - Q5 How many of the 45 item-runs may fail through the model itself, its answer broken, empty, cut off, refused or
    looping? (a) At most 1, as planned; a setup that fails on this alone is measured once more before it counts
    (recommended, for Q4's reason). (b) None.
  - Q6 How many of the 45 may be lost to the network or to Anthropic's servers, each after its one repeat? The plan has
    no number. (a) At most 2, as in S-14; with more, the setup is not judged until it has been run again within the cap
    (recommended). (b) None.
  - Q7 How long may an item take? (a) 95 of 100 items within 120 seconds, as planned (recommended: V2 took 51 to 135
    seconds an item, and the measured time is reported in any case). (b) Within 60 seconds.
  - Q8 How small must a difference in characters to fix be to count as a tie? The plan: within twice the standard error,
    or within 5% of the lower number if that is more; but 5% of 1 character is next to nothing. (a) The plan's margin,
    and never less than 1 character an item (recommended: the references themselves cannot be trusted below that, by the
    4 pages read of S-15's 14). (b) The plan's margin alone. (c) Never less than 5 characters an item, about one word:
    then nearly everything is a tie.
  - Q9 In a tie, the owner's order decides: critical errors, stability, speed, one model for both parts, cost. How big
    must a difference be for a step to decide? The plan has no number. (a) 2 critical errors of the 45; 2 items of the
    15 whose three runs agree; 1 second an item; anything smaller passes to the next step (recommended: one error or one
    item can be chance, and nobody at the screen notices less than a second). (b) Any difference decides, however small.
  - Q10 Which places does the owner check against the photo after S-15's runs, before its numbers count? (a) Every place
    where most runs of one model agree with each other against the reference, whatever V2 reads, shown without the
    model's name; a place decided twice already is not shown again (recommended: it can correct the references in either
    model's favour; on S-37's run 7 places on 5 pages and item10's year, item01's 5 spans left out). (b) The two rules
    so far, which need V2 to agree too (§3.1; Q14 (a) of `[DOC r42]`): on S-37's run 0 and 3 places, the 3 a straight
    apostrophe for a curved one.
  - Q11 If no setup passes, even after S-16's tuning round, what happens (D-30)? (a) The abstract is shown labelled a
    draft to proofread (recommended: the librarian checks every value anyway, R-13, so an honest label costs least and
    the tool stays useful). (b) claude-fable-5-1 reads the abstracts, at 2.5 times Opus 5.5's price. (c) Metadata only,
    the abstract typed by hand. (d) The choice of provider opens again. (a) to (c) help only when the abstract is what
    fails; if the metadata fails, (d) is what is left.
  - Decided already, so not asked: the tie-break's order, cost reported and never a bar, the split rule, the
    catastrophic page counts (owner, 2026-10-19 and 2026-10-23); all 11 setups with the cover, 3 runs, 15 items; the 5.5
    models only; the $40 cap; the holdout rule.
  - What the spec will fix without asking, unless the owner objects: run k of a metadata setup goes with run k of an
    abstract setup, 30 configurations in all; an answer the model fails to give counts as nothing right and every
    character to type; today's 280 s and 16,000 tokens a call stay for the run, and S-15 sets the later ones from it
    (I-57); the setups name the frozen prompt version, so the plan id holds its text.
- Two more questions for the owner:
  - Q12 (I-60) Were all five clean pages read in full against their photos? (a) Yes: I-60 closes and the bound above
    stands. (b) Not all: `reopen` opens those pages again and the owner reads them; nothing else changes.
  - Q13 If round 3's run ends through a crash or an outage, may this session go on with the same command by itself? (a)
    Yes, within the run's cap and the step's $20; after the cap or an abort it stops and reports (recommended). (b) No,
    it always stops and asks.
- Corrected in place in the S-14 spec (not Done; CLAUDE.md §5 item 7): Decided (stopping and going on, new; ds@v2 is
  what S-15 gets); Stop conditions (twice the dry run's cost; Q13); Touches (round 2 as built); Pre-registration (the
  dry run, the Console figures, the prices read again). In the S-15 outline: ds@v2, and the setups named with their
  prompt version.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (the sitting, the five clean pages), §3.4 (the item01 notes),
  §3.5 (caps, stopping and going on, the verdict), §4.2 (commands), §4.3 and §4.4 (a trial's prompt version), §4.14
  (tests); CLAUDE_V3 §3.1 (ds@v2's next version) and §3.4 (the accounting of a stopped run).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.1; §3.4; §6 (the S-15 outline); §7 the owner queue, I-06, I-39,
  I-58, I-60; §9 S-14 (above; its STATUS). CLAUDE_V3_BUILT: header; the sections above. This file: this entry. State
  changes: none; I-60 stays open for Q12 alone.
- For round 3: a Windows checkout may turn the prompt files' line ends into CRLF (the repo has no .gitattributes), so
  the test that pins the frozen files' SHA-256 must not depend on them (not verified on the runner).
- External facts verified (pages read 2026-12-23 through a fetch tool, quotes as returned):
  https://platform.claude.com/docs/en/release-notes/overview (the newest entry is of December 22, 2026; nothing on keys,
  credits or the 5.5 models since `[DOC r51]`); https://platform.claude.com/docs/en/manage-claude/api-keys ("you can't
  change the expiration afterward"; unchanged);
  https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers ("Unused credits expire at the end of
  each billing cycle"; the balance and its expiry under **Promotional credits** on the Billing page);
  https://platform.claude.com/docs/en/about-claude/pricing (Sonnet 5.5 $2, $2.50, $0.10 and $10, Opus 5.5 $4, $5, $0.20
  and $20, as in settings.toml; whether a failed, timed-out or dropped request is billed: not stated);
  https://platform.claude.com/docs/en/about-claude/model-deprecations (both 5.5 models active, as at r51);
  https://platform.claude.com/docs/en/api/errors (billing of failed requests: not stated in the part read word for word;
  the page's end was read in summary only); https://platform.claude.com/docs/en/api/rate-limits (a workspace's spend
  limit is on the Workspaces page; limits reset at 00:00 UTC on the 1st).
- Checked and left unchanged: the prompts v0, the schemas, the settings' values, every stored run, ds@v2,
  decisions.jsonl; D-30's exits as worded; §3.4's bars and margin (Q1 to Q11); I-13, I-57, I-61.
- Dismissed:
  - dismissed: a dash that a model writes as a lone tatweel as a question for S-15 (I-58) — read as a dash, it changes
    none of the 308 page edits of S-37's run.
  - dismissed: a straight apostrophe or a short dash for the printed one as a new scoring rule — on S-37's run it costs
    both models about the same (37 and 33 of the edits) and moves no comparison.
- Documentation domains: platform.claude.com
- R-12 (reported, never a stop): code 1,233 counted lines (new files 560, changed 673), tests 1,202 (new files 1,160,
  changed 42), docs 351 (CLAUDE.md 2, CLAUDE_V3.md 99, CLAUDE_V3_BUILT.md 47, this file 203): 2,786 in all, against
  round 2's estimate of about 600, about 1,300 at S-12's pace. The estimate left out going on after a stop and the
  step's cap (decision 3): evals/{stored, costs}.py, test_eval_costs.py and about half of test_eval_ab_runs.py, some 670
  lines.
- Size at the end: CLAUDE_V3.md 143,435 bytes and 1,171 lines, over its 125 KB budget and 135 KB limit inside the step
  (the lint warns; 142,051 bytes at r52); CLAUDE_V3_BUILT.md 42,116 bytes and 406 lines, over its 40 KB budget (39,977
  at r52); CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 5,187 lines.

## [I-60 CLOSED] 2026-12-23 — Five abstract pages read in full without an error both drafts share; at 95% at most 7 of the 18 can still hold one

Row at closing:
| I-60 | risk | M | S-12's sample of 3 abstract pages held one Arabic page, item04's, though 8 of the 18 pages are Arabic: at 95% one clean page leaves up to 7 of the 8 with an error both drafts share. So the owner reads 2 more in full (owner, 2026-12-22, `[DOC r50]`), drawn by the sample's own rule and seed from the Arabic pages not yet read: item08/abstract1.jpg and item03/abstract1.jpg, about 3,650 characters; with item04's, 3 clean pages of 8 would leave at most 4 | both confirmed on the page without an error on 2026-12-22 (`[DOC r53]`). 5 clean pages of 18 leave, at 95%, at most 7 with an error both drafts share (Arabic: 4 of 8), and at most 6 of the 14 pages S-15 scores, 4 of which were read; provided each was read in full against its photo, which the file, a record of clicks, cannot show. Left: the owner's one answer, Q12 of `[DOC r53]`: (a) closes this row; (b) opens the pages again | S-15 |

Answer (the owner, 2026-12-23; Q12 (a) of `[DOC r53]`): all five clean pages were read in full against their photos
[manual]: item04/abstract1.jpg, item07/abstract1.jpg and item08/abstractEN.jpg of S-12's sample, item03/abstract1.jpg and
item08/abstract1.jpg read for this row. So the bound stands: at 95%, at most 7 of the 18 pages (Arabic: 4 of 8), and at
most 6 of the 14 that S-15 scores, can still hold an error both drafts share. That is enough for §3.4's bars and not for
telling apart two setups 0.1 point apart (`[DOC r53]`), and it says nothing of the metadata. ds@v2 did not change. Which
places the owner checks after S-15's runs is Q10 of `[DOC r53]` (I-06).

## [DOC r54] 2026-12-23 — S-14 build round 3 of 3: the one paid run, the year rule kept; prompts v1 and schemas v1 frozen; I-60 closed; In review

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-14-prompts-v1 at 1eddd89 (round 2's commit), equal to its origin
  branch; `git fetch`: `origin/v3` still 684adc8, so no merged step to record and nothing to archive; docs at r53 and
  clean. PR #33 is open into `v3` as a Draft, its two CI jobs green on 1eddd89 (read with `gh`) before any paid call.
- Owner decisions (the prompt, 2026-12-23), in substance, each cited "decision k of `[DOC r54]`":
  1. Q12 (a) of `[DOC r53]`: the owner read all five clean pages in full against their photos; I-60 closes.
  2. Q13 (a) of `[DOC r53]`: after a crash or an outage the session may go on with the same command, within the run's $10
     and the step's $20; after the cap or an abort it stops and reports.
  3. One paid run is approved and no other: plan 3d519e0c9f17 with round 2's command; another plan id would have stopped
     the round before any call.
  4. The verdict is decision 1 (a) of `[DOC r52]` as written, never read anew after the numbers.
  5. Prompts v1 and schemas v1 are frozen, their hashes recorded, and S-14 goes to In review.
- The §3.4 Console check (the owner, 2026-12-23): the new key expires on 2027-03-31 and is scoped to library-tool-dev;
  live_check passed twice with it; the $100 of credit is available and expires 2027-01-03 06:29 UTC; the organization has
  spent $0.01 of its $90 monthly limit. So the credit and, by calculation from its $80 limit (S-03), the workspace's
  headroom were each above the $14.94 asked for, the key had 98 days left and the credit 10. The shell held no
  `ANTHROPIC_` name; backend/.env was loaded by the app and never read by Claude Code (R-11).
- Before the run: the dry run printed the same plan, 3d519e0c9f17, 180 calls, $7.47 expected, $0.00 of the step's $20
  spent; the prices were read again, unchanged. The Pre-registration in the S-14 spec stands as r53 left it.
- The run (AC-12) [eval, live]: s14-named-20261223T083312Z, 08:33:12 to 08:44:52 UTC (11 min 40 s), exit code 0, started
  once and never stopped, so Q13 was not needed. 180 item-runs, 180 calls, 180 attempts: no second attempt, no repeat, no
  failure; each HTTP 200 and `end_turn` from the model asked for, standard tier, inference geo global, no cache tokens;
  anthropic 2.3.0.

  | Arm (45 calls each) | Spent | Per call | Tokens in | Tokens out | Thinking tokens | p50, p95 |
  |---|---|---|---|---|---|---|
  | Sonnet, v0 | $1.1909 | $0.0265 | 552,126 | 8,662 | 0 | 3.4 s, 7.1 s |
  | Sonnet, v0-year | $1.1950 | $0.0266 | 554,106 | 8,674 | 0 | 3.4 s, 4.4 s |
  | Opus, v0 | $2.4254 | $0.0539 | 552,126 | 10,846 | 2,170 | 4.4 s, 6.7 s |
  | Opus, v0-year | $2.4052 | $0.0534 | 554,106 | 9,438 | 643 | 3.1 s, 5.6 s |

  In all $7.2164 against $7.47 expected ($7.21 by S-37's costs). The slowest call took 12.6 s.
- The verdict, by decision 1 (a) of `[DOC r52]`: the rule is kept, no count being lower with it on either model. Right of
  45 item-runs per field and model, null truths included, without → with the rule; ds@v2:

  | Field | Sonnet, field_strict@v3 | Sonnet, field_lenient@v1 | Opus, field_strict@v3 | Opus, field_lenient@v1 |
  |---|---|---|---|---|
  | title | 45 → 45 | 45 → 45 | 44 → 45 | 44 → 45 |
  | author | 45 → 45 | 45 → 45 | 45 → 45 | 45 → 45 |
  | supervisors | 45 → 45 | 45 → 45 | 45 → 45 | 45 → 45 |
  | year | 42 → 42 (reported, not counted) | 45 → 45 | 42 → 42 (reported, not counted) | 45 → 45 |
  | college | 45 → 45 | 45 → 45 | 45 → 45 | 45 → 45 |
  | department | 45 → 45 | 45 → 45 | 45 → 45 | 45 → 45 |
  | language | 45 → 45 | 45 → 45 | 45 → 45 | 45 → 45 |

  The strict year misses are item10's in every arm, all 3 runs. Reported, not gated: edit_burden@v3, the metadata part,
  0.7 → 0.1 characters an item on Opus and 0.1 → 0.1 on Sonnet; critical errors 0 in every arm; every pair of setups a
  tie. Counted again from raw/results.jsonl by a script that shares no code with evals/ab.py: the same counts, cost and
  order of calls.
- What it proves: on these 15 items, at effort medium with the cover, the rule lowered no field of either model, which is
  all the test was built to find.
- What it does not prove:
  - That the rule helps. The one field-run it gained, item13's title in one of Opus's 3 runs (its printed range of years
    left out without the rule, the slip the rule is for), is one of 45 and can be chance.
  - That it never harms. 45 clean item-runs still allow harm in up to 6.4% of them at 95%, in up to 18.1% if an item's 3
    runs count as one.
  - Anything about other efforts, the title page alone, new theses, or which model is better.
- Seen beside the verdict, which does not read the title's parts (ids and counts only): with the rule Sonnet leaves the
  subtitle inside `title_main`, with `title_subtitle` null, in 4 of the 27 item-runs on the 9 items whose reference has a
  subtitle (item07 in 3 of 3, item01 in 1 of 3). Without it: 0 of 27 here, and 0 of Sonnet's 162 in S-37's run (v0, every
  effort, with and without the cover). Opus: 0 of 27 in both arms. The composed title and the language are right in all
  45, because code joins the parts and §2 has one title field. Q1 below.
- The freeze (AC-13): `CURRENT` names v1 for both prompts, so the service, S-11's live smoke and every later plan that
  names no other version send them. SHA-256, of the files' bytes and of the schemas as the adapter records them:

  | Frozen | Same bytes as | SHA-256 | Measured by |
  |---|---|---|---|
  | metadata.v1 | metadata.v0-year | b5fabedaa5ee5854736b32fdaf2ad15b6f1d040fe062e73f2a55023a806bf5ef | this run, 90 calls |
  | abstract_page.v1 | abstract_page.v0 | cd96ebcf54d8ce66b08b23e2f36e19abe314068b77848e58648a63c6cb841cf9 | S-37's run, 252 calls |
  | MetadataV1 | (unchanged) | 4f41161b84da420dc827f74efb7ecf35fcc5a37da62385edddd22296312119db | both runs |
  | AbstractPageV1 | (unchanged) | 5451451f0a0f4ef2ce8d7bbd2cba92aac8f8681166f9d76f10aba0e5728368e6 | S-37's run |

  metadata.v0 (930425155f8b0b336d8cb54aec7316e4d135126904e6e49ddf80fde76c3d82b2) and the two measured files stay beside
  them, so every stored run's record still names its text. From here a change to any of the four, an SDK that builds
  another schema from the same model included, is a new version, measured before it is current (R-21).
- Tests: 4 new cases, 1,723 in all (1,526 unit, 197 integration; 1,719 at r53). The two prompt pins, the current version
  and the integration test that names the version sent failed before the freeze; the two schema pins hold on the
  unchanged schemas. Five deliberate breaks on a scratch copy were each caught: one byte more in metadata.v1, the same
  byte in the measured file too, v1 a copy of v0, `CURRENT` back at v0, one word of a schema's description. Copies with
  CRLF line ends pass.
- After the freeze, no call: S-37's run scored again in a scratch folder gives scores.json byte for byte as at r52, and
  this run the same counts and verdict (only its times differ, by rounding). A dry run of S-15's shape (all 11 setups
  named with v1, 3 runs, 15 items; seed 1, to test the command only) needs no code change: 441 item-runs, 477 calls,
  $18.18 expected by the command ($16.49 by S-37's costs), under the $40 cap.
- Written files (R-10): the run's report.md, run.json and scores.json hold no Arabic letter, plain or escaped, no key, no
  full request or workspace id and none of its values (checked by three-word pieces); raw/ is ignored by git. Every one
  of the 487 files that eval/ held before the run still has its SHA-256.
- Two questions for the owner. Neither changes the verdict or blocks S-14's merge:
  - Q1 Sonnet's subtitle inside `title_main` under the rule (above): what follows? (a) v1 stays as frozen, and S-15
    reports this count for all its setups beside its numbers, deciding nothing by it (recommended: §2 has one title field,
    so no value the librarian sees changes, and S-15's runs show it on 81 more of Sonnet's item-runs on these items
    without an extra call). (b) A metric for the title's parts before S-15: more code, and a new bar after numbers were
    seen. (c) New wording: metadata.v2 and a second paid A/B, which this round's approval does not cover.
  - Q2 A Windows checkout with git's usual setting gives the prompt files CRLF line ends, and the loader would then send
    another text than the frozen one (on a CRLF copy: 1c39e064… and 03b74d3c… in place of b5fabeda… and cd96ebcf…). Every
    paid run so far was on the Mac, and CI sends nothing. (a) A new I-row: a `.gitattributes` that keeps these files at LF,
    in the next build step, S-18, before the tool runs on Windows (recommended). (b) The same in a follow-up round of
    S-14, before its merge. (c) At packaging, S-32.
- What S-15 needs from the owner, in order: this round's commit, both CI jobs green, PR #33 merged; the branch
  v3-step-15-model-decision from `origin/v3`; Q1 to Q11 of `[DOC r53]` (I-06) and Q1 and Q2 above, before its spec round;
  before its paid run, the §3.4 Console check, with at least $36.36 of credit and of headroom (twice the dry run's
  $18.18), the run ending before 2027-01-03 06:29 UTC; after its runs, the check of disputed places against the photos
  (Q10) and the decision itself. The key that expires on 2026-12-31 can be disabled and deleted now. The holdout (S-13,
  I-35) is not needed for S-15.
- Corrected in place in the S-14 spec (not Done; CLAUDE.md §5 item 7): Stop conditions (Q13's answer); Touches (round 3 as
  built); its STATUS. In the S-15 outline: setups named with v1, the dry run's cost.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (the five pages read), §3.4 (the A/B), §3.5 (its run), §4.2 (what a
  setup without a version sends), §4.3 and §4.4 (v1), §4.14 (the pins); CLAUDE_V3 §3.4 (v1 frozen).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.4; §6 (S-14's state, S-15's Depends without I-60, the sentence on
  P1's owner work, S-15's outline); §7 the owner queue, I-39, I-57, I-58, I-60 (moved here); §9 S-14 (above).
  CLAUDE_V3_BUILT: header; the sections above. This file: `[I-60 CLOSED]`, this entry.
- State changes: S-14 In progress → In review; I-60 open → closed (decision 1 of `[DOC r54]`).
- External facts verified (pages read 2026-12-23 through a fetch tool):
  https://platform.claude.com/docs/en/about-claude/pricing (Sonnet 5.5 $2, $2.50, $0.10 and $10, Opus 5.5 $4, $5, $0.20
  and $20 per million tokens, as in settings.toml; no change announced for either; no surcharge at inference geo global);
  https://platform.claude.com/docs/en/release-notes/overview (the newest entry is of December 22, 2026; nothing on the 5.5
  models, structured outputs, effort, thinking or the credit; an entry of December 18 moves the API's TLS certificates to
  P-384 keys and says TLS 1.3 will be required later, for S-06's network test, I-27);
  https://platform.claude.com/docs/en/about-claude/model-deprecations (both models active, retired not sooner than
  September 28, 2027 for Sonnet 5.5 and September 22, 2027 for Opus 5.5).
- Checked and left unchanged: the Pre-registration; the v0 prompts and metadata.v0-year; schemas.py; the settings' values;
  ds@v2 and decisions.jsonl; every stored run; I-06's questions; D-31.
- Dismissed:
  - dismissed: the run's timeout proposals, 450 s (Opus) and 780 s (Sonnet), as a reason to change the 280 s — I-57's known
    effect of one slow short answer; S-15 sets the timeout again from its own runs.
- Documentation domains: platform.claude.com
- R-12 (reported, never a stop): code 18 counted lines, tests 50, docs 274 (CLAUDE.md 2, CLAUDE_V3.md 69,
  CLAUDE_V3_BUILT.md 56, this file 147): 342 in all, against round 3's estimate of about 315, about 700 at S-12's
  pace. Apart: the two frozen prompt files, byte copies (85 lines), and the run folder.
- Size at the end: CLAUDE_V3.md 143,347 bytes and 1,174 lines, over its 125 KB budget and 135 KB limit inside the step (the
  lint warns; 143,435 bytes at r53); CLAUDE_V3_BUILT.md 45,052 bytes and 440 lines, over its 40 KB budget (42,116 at
  r53); CLAUDE.md 19,914 bytes and 116 lines; this file 5,334 lines. S-15's kickoff archives S-14 and compacts both
  (CLAUDE.md §5 items 9 and 12).

## [S-14 RECORD] 2026-12-24 — archived verbatim from CLAUDE_V3 §9 at the S-15 spec kickoff (r55)

### S-14 — Develop and freeze prompts v1 on the dev set
Type: measure · Phase: P1 · Branch: v3-step-14-prompts-v1 · Depends on: S-12, S-37 · Decision output: none (prompts v1
and schemas v1 frozen; Q1 to Q5 of `[DOC r51]` answered (a): decisions 1 to 5 of `[DOC r52]`, owner, 2026-12-22)

Goal: S-15 gets frozen prompts and schemas v1 and a ruler set right: the known defects fixed in code, the year rule kept
or dropped by one measured A/B, and no other word of a prompt changed (decision 4 of `[DOC r51]`, owner).
Why now:
- Observed: S-15 waits for frozen prompts (§3.4), for I-56's fix and for I-60's two pages (its Depends).
- Observed (S-37's run on ds@v2, indicative; effort medium, the cover sent): field_lenient@v1 right in all 45 item-runs
  of every field on both models, pages 99.8% (Sonnet) and 99.9% (Opus) abstract_acc@v2. No prompt text has a known
  defect there, so more tuning on the same 15 items would fit the items, not the library's theses (the owner's point;
  agreed).
- Observed [static]: S-37 sent exactly today's texts, abstract_page.v0 (SHA-256 cd96ebcf…) in 126 calls a model and
  metadata.v0 (93042515…) in 180 (Opus) and 270 (Sonnet), with today's schemas, image and provider code (unchanged since
  aa0a6a9), so the abstract prompt and both schemas can be frozen on that run, without a new one.
- Observed (counts and character classes only, R-10): all 15 of item10's disputed spans differ by a decimal mark between
  two digits and nothing else, so none is reopened; item01's 5 differ by a full stop against a hyphen.
- Observed (I-56): today's rule counts an 8-word run anywhere on the page, and item10's page prints one 6 times, so
  `repeat_times` would have to be 7, which misses a real loop of 3 to 6 copies.
- Plausible (unverified): a rule added to a prompt can disturb other fields (K-40: V2's stricter abstract clause gave
  empty abstracts). item13's year is right in all 30 stored outputs, so the A/B can show harm, never a gain.
Decided (binding: §2, §3.1 to §3.5, D-13, D-25, D-30 to D-32, D-34, R-10, R-11, R-17 to R-19, R-21 to R-28, R-31, R-32,
C1 (a) and C2 (a) of `[DOC r39]`, decision 2 (a) of `[DOC r31]`, decision 1 of `[DOC r49]`, decisions 1 to 6 of
`[DOC r51]` and 1 to 5 of `[DOC r52]`, owner, 2026-12-22):
- Order: the ruler and the reopened spans (round 1), then ds@v2.1 and the A/B's code (round 2), V2's outputs and S-37's
  run scored again without a call before any S-14 run; then the one paid A/B and the freeze (round 3).
- The decimal mark (decision 3; scoring only, R-17): a comma, an Arabic comma (U+060C) and the Arabic decimal separator
  (U+066B) between two digits, of either script, are one mark on both sides of every comparison. They are folded once
  punctuation spacing is dropped (decision 1 of `[DOC r49]`), so the comma between two numbers of a list is read the same
  way; folded before that, a list spaced on one side only would differ again. field_strict, abstract_acc,
  longest_deletion_run, word_recall and edit_burden (its diagnostic without L1 too) become @v3; field_lenient@v1 already
  reads the three as a space and stays, proved by a test. A full stop, the thousands separator (U+066C) and the stored
  references do not change.
- The loop rule (I-56; decision 2 (a) of `[DOC r52]`): abstract_repetition fires when a passage of any length stands at least `repeat_times` (3)
  times back to back, `repeat_words` × `repeat_times` (24) words or more in all, in place of an 8-word run found 3 times
  anywhere. On scratch code it flags 0 of ds@v2's 18 pages and 0 of S-37's 252 page outputs (today's rule: 1 and 18, all
  item10's). It misses a passage repeated with other words between and a looped line with a changing number; a loop that
  runs to the token cap is OUTPUT_TRUNCATED already (K-53, K-175).
- I-54: two_languages_on_page fires on the keywords too, by the same share (0.10†), as its own flag on them; never
  suspect, and which pages enter the abstract (compose.py) does not change. No page with two-language keywords is on
  record (0 of 6 references with keywords, 0 of 72 outputs), so its hits are tested on synthetic pages only.
- `rescore` sets each stored page's flags and outcome again by the current rules and composes the abstract again, as it
  already does the metadata, and counts the records this changes.
- item01's 5 spans (decision 2): `-m evals.ds_v2 reopen <unit> ...` appends one line per named unit to decisions.jsonl
  (choice `reopened`; nothing rewritten), which opens that unit alone again: red on the page, refused by `write` until it
  is decided again, its earlier decision kept in the file and not preselected. Reopened: item01/abstract1.jpg/text/1 to
  /5 and, by decision 3 (a) of `[DOC r52]`, the full reads of item08/abstract1.jpg and item03/abstract1.jpg (I-60), which then get the
  confirm button that only the sample's pages have today (`[CORRECTION r51]`). The owner decides each against the photo;
  no S-37 output is shown (point 4 of the ds@v2 method).
- ds@v2.1, made only if a decision changed a value: eval/ds-v2.1/ with the 15 references and its own manifest, which
  names ds@v2's SHA-256 and the changed units; ds@v2's files never change; the loader, the named plan, `rescore` and the
  baseline take either version. With no change ds@v2 stays and the reading is recorded.
- The year rule (decision 1): metadata.v0 against metadata.v0-year, the same text but for date_printed's definition,
  reconciled, never appended (K-39): "the date of THIS work, its publication, edition or defence date, EXACTLY as printed
  on the page, copied ..." for "the date EXACTLY as printed on the page, copied ...", and at its end "A date or a range of
  years inside the title is part of the title, NEVER this field." One wording and one run: no second wording is tried
  after the results are seen.
- The A/B: metadata only; Sonnet and Opus at effort medium (C1 (a)), title page and cover (C2 (a)), 15 items, 3 runs,
  both arms fresh in one randomised order: 180 calls. Serving can change under one id (I-28) and S-37 ran on 2026-11-17,
  so its stored runs are no control (they would save $3.60; decision 5 (a) of `[DOC r52]`). An arm is a setup with a prompt version; its name,
  the plan id and the run record carry the version and its SHA-256.
- The verdict (decision 1; decision 1 (a) of `[DOC r52]`), computed by code and fixed before the run: per model, of 45 field-runs (null truths
  included), title, author, supervisors, college, department and language on field_strict@v3 and field_lenient@v1, the
  year on field_lenient@v1 alone (item10's strokes after its Hijri marker make its strict score chance: 29 of 30 stored
  outputs miss). Any count lower with the rule, on either model: dropped; otherwise kept. What it cannot see: no harm in
  45 runs still allows harm in up to about 6% of them at 95%, more because an item's 3 runs are not independent.
- Stopping and going on (decision 3 of `[DOC r53]`, owner, 2026-12-23): the run stops by itself at its cap or the step's,
  on an abort, or once two item-runs in a row are lost to an outage; the same command then goes on from what it finished,
  in a new folder, and pays for no finished call again. Nothing is scored before the plan is finished (§3.4).
- The freeze: metadata.v1.md is byte-identical to the winning arm, abstract_page.v1.md to v0, `CURRENT` names v1 for
  both, and a test pins the SHA-256 of both prompts and both schemas (as the adapter records them: MetadataV1 4f41161b…,
  AbstractPageV1 5451451f…); from then on a change to any of them is a new version, measured again (R-21).
- Hands on to S-15: prompts and schemas v1, ds@v2 (no ds@v2.1 was needed), the @v3 bars (B_abs, B_abs_ar, B_meta), `rescore` with
  current flags, and the named plan with S-15's $40 cap, so its paid run needs no change to the runner. S-14's runs are
  never pooled with S-15's.
- Ledger (A.1; both HISTORY files searched for "S-14", "§4.4", "§3.2", "loop", "repetition", "prompt" and "R-21"):
  Decided K-36, K-37 and K-43 (V2's prompt knowledge, in the v0 texts, measured by S-37, frozen here), K-39, K-40, K-53,
  K-55, K-70, K-78, K-84, K-91, K-175, K-200, NC-23; out of scope (home): K-38 and K-44 (S-15), K-50, K-51 and K-183
  (S-16), K-158 (I-09), MF-09 (S-13).
Open for proposal:
- Modules (R-31): evals/ab.py (new: the verdict); a suffix in the prompt loader's versions (`v0-year`); the run ids
  `s14-rescore-`, `s14-v2-baseline-` and `s14-named-<UTC time>`; how the page marks a reopened unit.
Out of scope (home): any other wording (decision 4); the abstract prompt's text and the schemas' shape; item13's title
  range, which Sonnet at effort low leaves out in 2 of its 3 runs with the cover (S-15 measures that setup with the
  frozen prompt); a dash that a model writes as a lone tatweel (S-15's spec round, I-58); gates, margin and model choice
  (S-15, I-06); Sonnet 5.6 and Opus 5.6 (after S-15: I-61); image settings (S-16, D-33); the timeout (S-15, I-57); the holdout, never
  read here (S-13, §3.1); a key-expiry setting (S-18, S-29).
Acceptance criteria:
- AC-1 [unit] (round 1) the three marks are equal between Western and between Arabic-Indic digits, on either side, and in
  a list of numbers spaced on one side only; beside a letter they still differ, as do a full stop and U+066C;
  field_lenient gives the same results with and without the fold; METRICS names @v3. The tests fail first (R-28).
- AC-2 [unit] (round 1) the loop rule, failing first: an 8-word run 6 times with other words between is ok; back to back,
  one word 24 times, an 8-word and a 12-word passage and a whole page 3 times are suspect, 2 copies are not; the code
  equals the plain definition on seeded random texts, and 8,000 words without a loop take under a second (R-32).
- AC-3 [unit] (round 1) I-54: keywords in both languages get the flag on the keywords, the page's outcome and the composed
  abstract unchanged; one-language keywords get none.
- AC-4 [integration, stub] (round 1) `rescore` on a stored run with a page the old rule flagged: the flag, the outcome
  and the composed abstract are the current rules', the change counted, the stored files byte-equal.
- AC-5 [integration] (round 1) `reopen` on synthetic data: exactly the named units open, `write` refuses until each is
  decided again, an unknown unit is refused, nothing is rewritten, a reopened page has both buttons; [static] on the real
  file exactly 7 units open (item01's 5 spans and I-60's 2 pages), its first 64 lines unchanged.
- AC-6 [eval] (round 1, no call) V2's outputs and S-37's run on ds@v2 at @v3, in new folders, each with n, denominators
  and run id; item10's page looped in 0 of 18; never compared with a @v2 number, the rule's effect on the same outputs
  given as edit counts.
- AC-7 [manual] (A, B) the owner reports: the reopened units decided; the new key's expiry date and the live check held;
  the Console's credit, its expiry and the workspace headroom.
- AC-8 [unit, integration] (round 2) ds@v2.1 on synthetic decisions: written only when a value changed, 15 references
  read back through its manifest, ds@v2 untouched, a mismatch refused; [static, eval] on the real data, written or shown
  not needed; if written, AC-6's two runs again on it, without a call.
- AC-9 [unit] (round 2) the arms: metadata.v0-year differs from v0 in date_printed's definition only; the version is
  sent, named and recorded; old plan ids and stored records read as before; the cap is $40 for S-15 and $10 otherwise.
- AC-10 [unit] (round 2) the verdict on synthetic scores: one lower count on either model drops the rule, ties and gains
  keep it, item10's strict year is ignored; a model-attributable failure counts as seven wrong fields; an item-run lost
  to infrastructure leaves both arms and is named.
- AC-11 [integration, stub] (round 2) the whole A/B on fake_api.py's `RoutedAPI`, from the dry run's plan id to the
  verdict in the report; the real dry run prints 180 calls and their cost and calls nothing.
- AC-12 [eval, live] (round 3) the run: the verdict, both arms' counts per field and model, edit_burden@v3, critical
  errors, cost and latency, with the dataset, metric versions, n and run id.
- AC-13 [unit] (round 3) the freeze: v1 byte-identical to the winning arm and to abstract_page.v0, `CURRENT` at v1, the
  four SHA-256 pinned.
- AC-14 [static] (each round) ruff, format and mypy clean; pytest with `-X warn_default_encoding` green; `uv lock
  --check`; modules ≤ 400 lines; `git status --short` only Touches; the R-12 count; doc lint PASS; [manual] the owner
  reports both CI jobs green.
Evidence to show: the AC commands with output; each rule's effect as counts; the plan id, run id, report and verdict
  table; the R-12 count per round.
Rollback: revert the PR; `CURRENT` back to v0 undoes the freeze alone; ds@v2 needs nothing (never changed);
  decisions.jsonl only grows; the old key is disabled, not deleted, until the new one is proved.
Stop conditions: a premise false (a span of item10 that is no decimal mark, a stored file changed); any API call in
  rounds 1 and 2, or in round 3 before the owner's Console figures are in its prompt (R-19); credit or workspace headroom
  under $14.94 (twice the $7.47 the dry run expects), a key that expires within 14 days of the run, or a run that cannot
  end before 2027-01-03 06:29 UTC (it then waits for the next credit, §3.4); a run stopped by its cap or an abort (it goes
  on only on the owner's word, within the step's $20; after a crash or an outage the session may go on by itself, within
  both caps: Q13 (a) of `[DOC r53]`, owner, 2026-12-23); more than 2
  item-runs of an arm lost to infrastructure; an error both
  drafts share on an I-60 page (reported with the new bound; reading more pages is the owner's choice); a change to a
  prompt beyond date_printed's definition, to a schema or to a settings value; a new dependency or a CI change; real
  values in a test, log, doc or committed file beyond R-10's eval/ exception. R-12 and the doc sizes never are.
Touches (expected): round 1: evals/{abstract_metric, scoring, item_scores, rescore, baseline}.py, evals/ds_v2/{decisions,
  cards, views, __main__}.py, libtool/extraction/flags.py, settings.toml (the comments of [extraction.flags] only), their
  tests, two new eval/runs/ folders, and as built evals/ds_v2/{markup, page}.py (the page's copy table, its closing line)
  and evals/{report, stats}.py (docstrings); round 2: evals/ds_v2/write.py, evals/{dataset, runner, named, run, records, report,
  render, baseline, rescore}.py, evals/ab.py (new), libtool/extraction/prompts.py, prompts/metadata.v0-year.md (new),
  their tests and, if written, eval/ds-v2.1/ and two run folders, and as built evals/{costs, stored}.py and
  evals/ds_v2/correction.py (new: the caps, going on after a stop, the corrected dataset), evals/references.py and
  evals/ds_v2/__main__.py (its name and command), but not evals/report.py, and nothing written in eval/; round 3:
  prompts/{metadata, abstract_page}.v1.md (new), prompts.py's `CURRENT`, one run folder, tests, and as built prompts.py's
  docstring and one docstring line of scripts/smoke.py ("the v0 prompts" no longer true, R-23); each round: the CLAUDE.md
  header, CLAUDE_V3.md, CLAUDE_V3_BUILT.md, the newest HISTORY file. Must not touch: eval/item*/, eval/ds-v2/, eval/manifest.json, the stored eval/runs/ files, the v0
  prompts, schemas.py, the settings' values, the rest of libtool/, .github/, .claude/settings.json, pyproject.toml,
  uv.lock, backend/.env, data/, the V2 runtime.
Pre-registration (A.3, round 3's A/B): dataset ds@v2 (manifest 856e3b6d…; the owner's second decisions changed none of
  its values, `[DOC r53]`); claude-sonnet-5-5 and claude-opus-5-5, effort medium, adaptive thinking, max_tokens 16,000,
  title page and cover, each with metadata.v0 and metadata.v0-year; 15 items × 3 runs × 4 = 180 item-runs, one call each;
  one randomised order, seed 20261222; metrics field_strict@v3 and field_lenient@v1 (the verdict's), edit_burden@v3's
  metadata part and critical errors (reported); nothing pooled: counts per field and model, of 45, null truths included,
  language among the fields, no keywords (the abstract calls'); §3.4's accounting: a model-attributable failure counts as
  seven wrong fields, an infrastructure outcome is repeated once and then leaves both arms (named), an abort ends the run
  with nothing scored; no noise margin or tie-break (a tie keeps the rule); stop and abort as above; budget: expected
  $7.21 by S-37's costs (its 90 calls of the same two setups cost $3.60), $7.47 by the dry run of 2026-12-23 (plan
  3d519e0c9f17), in about 11 minutes, run cap $10, step cap $20 (decision 5 (a) of `[DOC r52]`); prices read 2026-12-22
  and 2026-12-23, unchanged since 2026-11-07, and read again before the run; the Console check: credit and workspace
  headroom each ≥ $14.94, the credit's expiry 2027-01-03 06:29 UTC, the key's more than 14 days after the run; reported,
  not gated: burden, tokens, latency, cost and item10's strict year.
Rounds (R-12; counted lines with the docs; S-12's four rounds ran 2.2 times their estimates on average, which the last
column applies; round 1 and round 2 pass R-12's aim of about 600 at that pace, and a finer split would only add commits):

  | Round | Who | What it produces | Estimate | At S-12's pace |
  |---|---|---|---|---|
  | 1 build, no call | Claude Code | the decimal mark and @v3, the loop rule, I-54, `rescore`'s flags, `reopen` and the confirm button of the two pages; V2's outputs and S-37's run scored again; the units reopened | about 720 | about 1,600 |
  | A | the owner | the commit, the Draft PR and its CI; the reopened units decided on the page; the key's renewal (any time before round 3) | 0 | 0 |
  | 2 build, no call | Claude Code | ds@v2.1 if a value changed, everything scored again on it; the arms, the verdict, the A/B's dry run | about 600 | about 1,300 |
  | B | the owner | the live check on the new key; the §3.4 Console check, its figures in round 3's prompt | 0 | 0 |
  | 3 measure, paid | Claude Code | the A/B, its verdict, the freeze; STATUS In review | about 315 | about 700 |
STATUS · written 2026-12-22 on v3-step-14-prompts-v1, updated 2026-12-23 · round 3 of 3, In review
Merged: PR #33 · bafc050 · 2026-12-23
Result: the ruler set right, V2 and S-37 scored again on it (r1); the owner's sitting, ds@v2 kept, the A/B built (r2); the year rule kept by the one paid run, prompts and schemas v1 frozen (r3)
Evidence: - r1 (`[DOC r52]`) [unit] AC-1 13, AC-2 and AC-3 22 cases · [integration, stub] AC-3 1, AC-4 2, AC-5 14 · [eval] AC-6, no call, ds@v2 at @v3: B_abs 96.2%, B_abs_ar 92.3%, B_meta 48/72; 0 pages looped
  - r2 (`[DOC r53]`) [unit] AC-8 11, AC-9 34 and test_extraction_prompts.py, AC-10 39 cases · [integration, stub] AC-11 22 · [static] AC-8 0 units decided otherwise, so no ds@v2.1; the dry run $7.47
  - [manual] AC-7, the owner's word: 7 units decided, the 5 clean pages read in full, the key to 2027-03-31, live_check twice, the credit and the limit · CI green on r1's and r2's commits (`gh`)
  - r3 [eval, live] AC-12, s14-named-20261223T083312Z, ds@v2, 45 item-runs an arm and model, field_strict@v3 and field_lenient@v1: no count lower with the rule, so it is kept; Opus's title 44 → 45, the rest equal
  - r3 its course: 180 calls, no retry, no failure, 11 min 40 s, $7.22 of $7.47 expected; edit_burden@v3 (metadata) 0.7 → 0.1 an item on Opus, 0.1 and 0.1 on Sonnet; no critical error
  - r3 [unit] AC-13: metadata.v1 = v0-year and abstract_page.v1 = v0 byte for byte, `CURRENT` at v1, the four SHA-256 pinned (`[DOC r54]`); 4 cases failed before the freeze
  - [static] AC-14 r3: ruff, format, mypy (146 files), pytest 1,723 passed, `uv lock --check`, modules ≤ 400 lines, doc lint PASS · R-12: r1 1,266 counted lines, r2 2,786, r3 342
Not verified: CI on r3's commit; the pins on a real Windows runner; going on after a stop against the real API (never needed); the rule at other efforts, without the cover and on new theses
Deviations from spec: files beyond the Touches, each listed there or in its round's entry (r1 four, r2 five, r3 one docstring line) · r1: two page defects fixed · r2: a stopped run is no longer scored (§3.4)
Scope proof: `git status --short` and the untracked files → the Touches, those files and the docs; untouched: eval/'s 487 files from before the run (SHA-256), the v0 prompts, schemas.py, the settings,
  .github/, pyproject.toml, uv.lock, backend/.env, data/, the V2 runtime
Current-truth updates: BUILT §3.1 to §3.5, §4.2 to §4.4, §4.14; CLAUDE_V3 §3.1 to §3.4     Rules/decisions: D-31 (its trigger's answer)     Follow-ups: opened I-61 · closed I-54, I-56, I-60 · Q1, Q2 of `[DOC r54]`
Later evidence (r55, 2026-12-24): CI green on r3's commit 6aafdfd, both jobs (read with `gh`); merged by the owner as
  bafc050 (PR #33, a merge commit, 2026-12-23 12:23 +0300)

## [DOC r55] 2026-12-24 — S-15 spec round: kickoff (S-14 Done and archived; compaction); owner decisions 1–13; the S-15 spec, its definitions, checklist and deviation table; I-62

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-15-model-decision at bafc050, equal to `origin/v3` and to its
  origin branch, clean, docs at r54. `git fetch`: S-14's PR #33 is merged into `v3` as a merge commit (bafc050,
  2026-12-23 12:23 +0300, "Merge pull request #33 from MB-1424/v3-step-14-prompts-v1"; parents 684adc8, the previous
  `v3` tip, and 6aafdfd, round 3's commit); no step is In progress or In review on another branch, no other PR is open.
- State changes: S-14 In review → Done (Merged: PR #33 · bafc050 · 2026-12-23); S-15 Proposed → Planned (this spec round;
  the §9 spec replaces its §6 outline); header Now S-15 (Planned), Next S-16 (the lowest-# Proposed or Planned step that is
  not an owner step); D-30's exit path picked, (a) (decision 1); I-62 opened (decision 8).
- S-14's STATUS before the move: the Merged line filled; "Later evidence (r55, 2026-12-24): ..." appended (A.2), CI green
  on 6aafdfd, both jobs, read with `gh`; it keeps A.2's 15 counted lines, which lint item 4 checks in the new record.
- Archival (item 9): `[S-14 RECORD]` (192 lines with its heading, 21,103 bytes, SHA-256
  6988a9db3f51be755d0265df74ac3481582d5cd94bf64994bfdf001d457609e9) moved verbatim, just above this entry; it
  equals §9 lines 933–1121 at bafc050 but for the two kickoff edits above.
- Read for this round: CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md in full to their END lines, by this session;
  CLAUDE_V3.md at r19 (3f4292a), its §3, D-31 and the outlines of S-04, S-14, S-15 and S-37; of HISTORY `[DOC r51]` to
  `[DOC r54]` in full, and by search in both files the passages and ledger rows the spec cites, not the files in full.
- Compaction (item 12): after item 9, CLAUDE_V3.md held 122,547 bytes, under its 125 KB budget: no block of it moved.
  CLAUDE_V3_BUILT.md held 45,052 bytes, over its 40 KB budget. Moved verbatim to the end of this entry, the largest blocks no
  unfinished step relies on, a one-line pointer left for each: §3.1's text on ds@v1's defects, the drafting kit, the
  drafts and their comparison, the bulk acceptance and I-59's verdict (40 lines, 4,608 bytes, SHA-256
  2484fe85ff3c33896c51a05a5876b127678df953d03bd16e1380f9b5aa95e004) and §3.4's text on the year rule's A/B (24 lines,
  2,085 bytes, SHA-256 20adba6ccac19ad3d9d0b378c1a83633711ac7951ecbd85925f894a416b5277c), whose facts
  `[DOC r54]` holds too. CLAUDE_V3_BUILT.md after it: 38,666 bytes. CLAUDE.md: 19,914 bytes, unchanged in size.
- Owner decisions (the prompt, 2026-12-24), in substance, each cited "decision k of `[DOC r55]`":
  1. I-06: option (a) for all eleven questions, Q1 to Q11 of `[DOC r53]`. Among them D-30's exit path: (a), the abstract
     labelled a draft to proofread.
  2. Q1 and Q2 of `[DOC r54]`: (a) for both. The title-parts count is report-only, under a versioned metric name. For the
     record: in Midad the title is typed in one box, so the composed title is what the librarian uses.
  3. Q8's floor: 1 character an item; the spec says where it applies (the selection, the split rule, the holdout check).
  4. Q9's thresholds: each so large that chance alone separates two truly equal models (the best Sonnet against the best
     Opus) in under 10% of runs. An outside simulation found 2 critical errors robust and 2 stable items not (38% to 46%
     when 50% to 70% of the items agree; 4 to 5 items needed). This session shows its own calculation, proposes the
     number, and says whether Sonnet's 3 metadata setups against Opus's 2 tilt it.
  5. Q10's check is blind: readings unlabelled, in random order, the current reference unmarked; the answers this reading,
     that reading, neither, cannot tell; the last two keep the reference and are listed; no model or draft name on the page,
     in the terminal or in the save log. The owner does it before any score is computed or shown. Gates, selection and
     tie-break are scored on ds@v2.1, with ds@v2's results beside them.
  6. Any event that alone would fail a setup (a looped, translated or summarised page, a wrong-digit year, an invented
     value) is shown to the owner against the photo in the same sitting before it counts.
  7. Q5: the plan's wording stands, a failure re-measured once before it counts. Both runs are reported; the first three
     runs feed every other measure; a looped page still fails G-A's zero tolerance, and the spec says so.
  8. Q2 of `[DOC r54]` (the prompt calls it Q13): the new I-row covers the prompt files only (the CSV export is CRLF on
     purpose), asks for `git ls-files --eol` on the Windows job, and for the loader to verify the hash of the exact text it
     sends: I-62.
  9. Selection and tie-break run among one-model pairings only; a mixed pairing is adopted only under the split rule.
  10. A deviation table: every number or rule that differs from r19 (original, change, reason, "set after S-37", expected
      effect); S-15's report also states what the unamended r19 rule would have picked.
  11. Report-only lines of S-15: the title-parts count per setup; every item and field wrong in 2 or more of its 3 runs, per
      finalist; the main score with the draft-disputed spans accepting either reading; the result with each item left out;
      the limits of the evidence (15 items, references drafted by Claude models, 5 of 18 pages read in full, best of many
      configurations).
  12. The order of work: the spec committed, the paid run, the blind sitting, the scoring. The deciding code is tested on
      synthetic fixtures, and on S-37's stored outputs only with the setups' names masked. No rule changes after that
      without the owner's decision and a deviation row.
  13. Standing answers: a stopped run may be gone on from with the same command, within the $40, on the same day; after the
      cap or an abort the session stops and reports. The holdout (I-35) is not collected now, so the decision stays
      provisional. The 5.6 models (I-61): after S-15, the winner against its 5.6 twin, not in this step. The paid run on or
      before 2026-12-28, otherwise it waits for the next credit.
- Conflicts looked for, as the prompt asks, between these answers and r54's §3.1 to §3.4, §3.6, A.3, D-25, D-30, D-31, D-34,
  I-06, I-35, I-58, I-61 and the S-15 outline, quoted in the report: none that stops the spec. Fitted in it:
  - Decision 6 calls a wrong-digit year and an invented value events that fail a setup alone; G-M, by Q4 (a), allows 1 of
    each in 45 item-runs, while one looped, translated or summarised page does fail alone. All five kinds go to the sitting;
    G-M's limits stay.
  - Decision 12 puts the paid run right after the spec, and decision 5 the sitting before any score. Today's command scores
    a finished plan and prints every setup's numbers at its end. So the build rounds come first; the run's command and plan
    id do not change.
  - By decision 9 every candidate has one model, so the tie-break's step "one model for both components" decides nothing.
  - "A failure of G-R or G-L alone" is known only from the scores, which come after the sitting: the second measurement
    follows the run at once, whatever the other gates say later.
- Measured for the spec (read only; counts, seconds and hashes only, R-10; no call, no key read; scratch code, so no [eval]
  evidence; the setups' names masked):
  - The bars at @v3, from s14-v2-baseline-20261222T135907Z (ds@v2), edits over reference characters:

    | Pages | Edits / characters | V2 | Less 2 points |
    |---|---|---|---|
    | the 13 that V2 and a setup both read | 889 / 24,258 | 96.3352% | 94.3352% |
    | the 6 Arabic of them | 817 / 11,916 | 93.1437% | 91.1437% |
    | V2's 17, as r19 has it | 1,238 / 32,440 | 96.1837% | 94.1837% |
    | V2's 8 Arabic | 1,145 / 14,860 | 92.2948% | 90.2948% |

    So in 3 runs at most 4,122 edits on the 39 page-runs and 3,165 on the 18 Arabic. B_meta is 48 of 72, so 80% decides: at
    least 173 of 216 field-runs, 30 of them with a null truth (items 13, 14 and 15).
  - How often an item's three runs agree, as edit_burden@v3 compares them, in S-37's stored run (the cover variant): all 5
    metadata setups on every item but item10 and item13 (4 of 5); of the 6 abstract setups 4 on item01, 3 on item02, 5 on
    item05 and item07, 4 on item10, all 6 on the other seven. The 15 one-model pairings: 11 to 15 of the 15 items, 86% on
    average, above the 50% to 70% of the outside simulation.
  - The stability step (decision 4). Two equal models; each of 15 items agrees in a pairing with the same share, split evenly
    between its metadata and its abstract part, every setup independent; the best of Sonnet's 3 × 3 pairings against the
    best of Opus's 2 × 3; 40,000 draws, seed 20261224. The chance that they are this many items apart:

    | Share of items that agree | 2 items | 3 items | 4 items | 5 items |
    |---|---|---|---|---|
    | 50% | 44.9% | 21.0% | 8.1% | 2.5% |
    | 60% | 43.0% | 18.8% | 6.5% | 1.8% |
    | 70% | 37.9% | 14.0% | 3.8% | 0.7% |
    | 86% | 16.1% | 1.9% | 0.2% | 0.0% |
    | S-37's own rates, item by item | 27.5% | 7.1% | 1.1% | 0.1% |

    It gives the outside 38% to 46% again at 2 items. 4 is the smallest number under 10% at every share from 20% to 95%
    (the highest 8.9%, at 40%): proposed. Its price: a true 60% against 80% is found in 21% of runs, 60% against 90% in 42%,
    50% against 90% in 77% (at 5 items 7%, 18% and 53%). Worst case, a model's setups rising and falling together: 4 items
    then pass 10% unless about 82% of the items agree or more (6.2% at S-37's 86%; 19.1% at 60%), 5 items stay under 10%.
  - The tilt: yes, towards Sonnet, whose best is the best of 9 pairings against 6. When chance alone decides at 4 items, it
    is for Sonnet about 2.5 times as often as for Opus (5.8% against 2.3% at a share of 50%, 0.8% against 0.3% at S-37's
    rates); with 2 metadata setups each the tilt is gone.
  - The other steps. 1 second of p50: 4.6% by chance on S-37's pooled item times (0.75 s: 9.1%; 0.5 s: 16.4%). 2 critical-error
    item-runs: 0.5% at a true rate of 1% of item-runs, 4.6% at 2%, 12.7% at 3%; if an item's three runs err together 2.2%,
    8.6% and 16.9%. So it holds while such errors are rare: 0 in the 405 metadata item-runs with the cover so far (S-37's 225,
    S-14's 180), at 95% a rate under 0.74%, or under 18% if only the 15 items count.
  - The whole tie-break with all 15 one-model pairings tied on burden, at S-37's rates and a critical-error rate of 0.74%: a
    step before the cost separates two equal models in 5.5% of runs; otherwise the cost decides, and Sonnet costs half. On
    S-37's numbers every pair of setups was a tie. So the price is the likely decider, and the owner should know it before
    the run.
- The dry run (2026-12-24, twice, the same; no call): plan 98d6d73fe329 on ds@v2, seed 20261224, 441 item-runs, 477 calls (225
  metadata, 252 abstract pages), $18.18 expected ($16.49 by S-37's costs), about 41 minutes; $123.39 with every call at its
  token cap, so the worst case is the $40 cap; $0.00 of the step's $40 spent. The command is in the spec.
- The S-15 spec (§9), drafted from its §6 outline (removed, not Done: 8 lines, 767 bytes, SHA-256
  8dee3ceade4b6d52aef07dd6640a0a219ed1fe12932b48cae9a66192d3a0e290; git keeps it), the prompt's points, §0's
  spec-round rules and the ledger rows its Decided part lists. Its 18 definitions are proposals until the owner approves
  them; its deviation table has 25 rows, 5 of them and part of a sixth set before S-37's results.
- External facts verified (pages read 2026-12-24 through a fetch tool):
  https://platform.claude.com/docs/en/about-claude/pricing (the whole page: Sonnet 5.5 $2, $2.50, $0.10 and $10, Opus 5.5 $4,
  $5, $0.20 and $20 per million tokens: input, 5-minute cache write, cache hit, output, as in settings.toml; no change
  announced for either; whether a failed or dropped request is billed: not stated);
  https://platform.claude.com/docs/en/release-notes/overview (the newest entries, back past r54's reading: the newest is of
  December 22, 2026, and nothing on the 5.5 models since; the page's older part was not returned);
  https://platform.claude.com/docs/en/about-claude/model-deprecations (the whole page: both models active, retired not
  sooner than September 28, 2027 for Sonnet 5.5 and September 22, 2027 for Opus 5.5).
- Owner questions raised in the report, not applied (round 1's kickoff records the answers):
  - Q1 The S-15 spec's definitions 1 to 18: (a) approved as they stand (recommended); (b) approved with the changes the owner
    names by number. The ones with a real alternative: 2 (if only a mixed pairing passes, it wins, or nothing does and S-16
    follows), 3 (failures counted per pairing, which is stricter, or per setup), 8 (an invented keyword counts, or not), 16
    ("cannot tell" lets an event count, or clears it).
  - Q2 The stability step: (a) 4 items of 15 (recommended: under 10% at every share when setups vary by themselves, and it
    still finds a large true difference); (b) 5 items (under 10% even if a model's setups move together, but it misses most
    true differences, so the step hardly ever speaks).
  - Q3 The rounds: (a) four, with everything that decides committed before the run (recommended: no code that touches the
    result is written after the outputs exist); (b) the paid run straight after round 1 and the blind page after it: the
    run comes a round sooner, the places' rule being fixed by the spec's text alone; (c) rounds 1 and 2 as one, about 3,200
    lines: a commit fewer, a harder review.
  - Q4 A second measurement (definition 4) and a repeated setup (definition 5), both inside the $40: (a) approved together with
    the run in round 3's prompt (recommended: they must follow the run at once, before the sitting); (b) each waits for the
    owner's own word.
- Outside the step's scope, proposed in the report and not applied (R-07): §3.6's drift canary runs on "the 5 fixed dev items",
  which no document names (for I-20 and S-30; S-15 keeps every item's mean, so any 5 can still be chosen); I-19's RunPod
  volume waits on the holdout decision, which decision 13 defers.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-15 outline, replaced by the §9 spec; the S-18 outline (I-62); §3.1's
  adjudication and holdout bullets; §3.2's stability; §3.3's subsets; §3.4's opening, setups, accounting, G-L, selection,
  2-point and holdout bullets; §6's sentence on P1's owner work; §7's owner queue; I-06, I-35, I-39, I-58, I-61.
- Current-truth updates (item 10): none of a built part in a spec round.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.1 to §3.4; D-30; §6 (its opening, rows S-14 and S-15, the S-15 outline
  (removed), the S-18 outline); §7 owner queue, I-06, I-35, I-39, I-58, I-61, I-62 (new); §9 S-14 (archived), S-15 (spec
  added). CLAUDE_V3_BUILT: header; §3.1 and §3.4 (moved). This file: `[S-14 RECORD]`, this entry. State changes: S-14 In
  review → Done; S-15 Proposed → Planned; I-62 opened; D-30 stays Accepted, its exit path picked (explicit, 2026-12-24).
- Checked and left unchanged: D-25, D-31 and D-34; §3.4's bars, its 5% and 2 standard errors, the tie-break's order and the
  page counts; §3.6; A.3; I-20, I-57; the S-13, S-16 and S-30 outlines; CLAUDE.md's rules; the code, the prompts, the settings,
  eval/.
- Dismissed:
  - dismissed: a mixed pairing as a candidate of the tie-break — decision 9: it needs a clear gain, not a tie.
  - dismissed: rebuilding r19's @v1 scores for definition 17 — the user-visible question is which rule picks what, and @v1 would
    also bring back item10's false loop.
- Documentation domains: platform.claude.com
- R-12 (reported, never a stop): docs 513 counted lines (CLAUDE.md 2, CLAUDE_V3.md 328, CLAUDE_V3_BUILT.md 5, this file 178),
  the verbatim moves left out (192 lines of S-14's section, 64 of CLAUDE_V3_BUILT.md); no code, no test; a spec
  round has no estimate.
- Size at the end: CLAUDE_V3.md 149,247 bytes and 1,227 lines, over its 125 KB budget and 135 KB limit through this
  round's own text (the S-15 spec, 25,278 bytes), which item 12 allows inside the step (the lint warns);
  CLAUDE_V3_BUILT.md 38,666 bytes and 379 lines, under its 40 KB budget; CLAUDE.md 19,914 bytes and 116
  lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 5,768 lines.
- The block moved from CLAUDE_V3_BUILT §3.1, byte-equal between its fences:
```
- ds@v1 = eval/ at `v2-final`. Known defects: item01's college reference is wrong; the references of 01, 06, 08, 09
  hold one language of a two-language abstract (Arabic on 01 and 09, English on 06 and 08: each thesis's template
  language, so the right page for field-contract@v1's abstract, while the other page has no reference for per-page
  scores); `year` is stored as a number, not a string, in items 05, 11 and 12 (the three that print a month with it)
  and is null on 07, whose title page prints one; every abstract reference is stored as one line, with no page
  separator, as the full page (header, heading and keywords included); every thesis supervisor reference keeps the
  rank (K-22) and holds 06's and 09's two names as one text; 05's author keeps a degree suffix; conventions unsettled
  before field-contract@v1 (name spacing, degree suffixes, Arabic or English college and department names, letter
  case); item15, a book, has college and department references although it prints neither, and every other metadata
  miss of the S-04 smoke is a reference defect too (AC-9 of `[DOC r36]`; I-05 lists them), as are four of S-37's eight
  misses and the references of the abstract pages of 10, 08 and 03 (AC-9 of `[DOC r39]`). The abstract references
  were transcribed with an AI assistant and never fully proofread against the images.
- ds@v2's drafting kit, built in S-12 round 1 (evals/ds_v2/; `[S-12 RECORD]`): INSTRUCTION.md v1, `prepare`, the
  guard and `check`. `prepare` ran once on 2026-11-21 (41 s; `[DOC r42]`): 15 items, 48 photos (15 title pages, 15
  covers, 18 abstract pages), 84 JPEG copies a session (48 whole pages at 1449 x 2576 px and 4,784 visual tokens, 36
  halves at 1947 x 1904 px and 4,760), the same bytes in both sessions, 42,749,481 bytes a session, every photo's
  SHA-256 the same after as before; values only in the gitignored eval/local/ds-v2/ (R-10). The guard runs from its
  `--settings` file: `claude -p` on synthetic files ran it on Claude Code 2.1.322 and 2.1.330 (a Read allowed, the
  canary refused), and `/hooks` lists it from 2.1.327 (`[DOC r45]`).
- ds@v2's drafts and comparison, S-12 round 2 (`[DOC r46]`; counts and ids only, R-10): D-F and D-O ran on 2026-11-21 on
  Claude Code 2.1.330 (the owner: VS Code's integrated terminal, `/hooks` listing the guard first, `--strict-mcp-config`),
  15 drafts each. `check` PASS: D-F 149 calls (147 allowed; 2 refused, the canary and a chained shell command), D-O 126
  (124; the canary and `ls`/`cat`); I-59's check PASS on both: each transcript's calls matched one to one to the guard
  log's lines, both refusals rejected by the PreToolUse hook and never run, every assistant message on claude-fable-5-2
  (183) or claude-opus-5-5 (163). `compare` (comparison SHA-256 f47e091d…): 105 metadata units, 75 agreed, 30 to decide
  (title 6, author 2, supervisors 3, year 10, college 4, department 5, language 0; the drafts differ on 1, ds@v1 on 28,
  alone on 25; more than one printed form on 07's college and department and 08's department; 4 forced); on the 18 pages
  2 headers, 1 keywords and 24 word spans on 5 pages (15 on one; each 1 or 2 words): 57 units in all. `sample` (seed
  f420ea7a…, the two drafts' SHA-256): item08/abstractEN.jpg, item04/abstract1.jpg, item07/abstract1.jpg. The page:
  `serve` on 127.0.0.1, its status codes checked on the real data (R-10), its design in a browser on synthetic data.
- The bulk acceptance and I-59's verdict, round 2's follow-up (`[DOC r47]`, `[DOC r48]`; counts and ids only): 25 of the 57 units are
  metadata units both drafts give the same value and only ds@v1 disputes. Class A, 9, is a difference field-contract@v1
  alone explains (`classify`: year-marker 7, the years of 01, 02, 03, 04, 09, 10 and 15; title-separator 2, the titles
  of 04 and 14), accepted in one confirmed click; class B, 16, the owner decides row by row on /review, a tatweel-only
  difference outside the year's marker among them (03's supervisors, `[DOC r48]`). A unit on a sample page is that
  page's own, never a metadata unit (`[DOC r48]`). The sample reads abstract pages only and does
  not guard the metadata, where ds@v1's disagreement is the guard against an error both drafts share. I-59's verdict was
  recorded on 2026-12-19 (eval/local/ds-v2/i59.json), so `check` reads no transcript. Until r47 the page refused every
  POST from a browser (its no-referrer policy made Chrome send `Origin: null`); with same-origin, a click and the bulk
  were saved in Chrome on synthetic data, and the bulk saved 9 decisions on a copy of the real data (10 at r47).
```
- The block moved from CLAUDE_V3_BUILT §3.4, byte-equal between its fences:
```
- The year rule's A/B (S-14 round 3, `[DOC r54]`; s14-named-20261223T083312Z [eval, live], 2026-12-23): metadata.v0
  against metadata.v0-year on ds@v2, effort medium, title page and cover, 15 items, 3 runs, so 45 item-runs an arm and
  model, both arms fresh in one random order. No count is lower with the rule on either model, so it is kept. Right of
  45, without → with it:

  | Field | Sonnet, field_strict@v3 | Sonnet, field_lenient@v1 | Opus, field_strict@v3 | Opus, field_lenient@v1 |
  |---|---|---|---|---|
  | title | 45 → 45 | 45 → 45 | 44 → 45 | 44 → 45 |
  | author, supervisors, college, department, language (each) | 45 → 45 | 45 → 45 | 45 → 45 | 45 → 45 |
  | year | 42 → 42 (reported, not counted) | 45 → 45 | 42 → 42 (reported, not counted) | 45 → 45 |

  The one lenient miss is item13's title in one Opus run without the rule, its printed range of years left out, the
  slip the rule is for; one item-run can be chance. The strict year misses are item10's in all 12 of its item-runs (the
  strokes after its Hijri marker). No critical error; edit_burden@v3, the metadata part: 0.7 → 0.1 characters an item on
  Opus, 0.1 in both arms on Sonnet; every pair of setups a tie.
  What it does not support: that the rule helps, or that it never harms (45 clean item-runs still allow harm in up to
  6.4% of them at 95%, in up to 18% if an item's 3 runs count as one); other efforts, the title page alone, new theses;
  a choice between the models.
  Beside the verdict, which does not read the title's parts: with the rule Sonnet leaves the subtitle inside
  `title_main` in 4 of 27 item-runs on the 9 items that have one (item07 3 of 3, item01 1 of 3), without it in none of 27
  and in none of its 162 in S-37's run; Opus in none. The composed title and the language are right in all 45 (§2 has one
  title field).
  Its 180 calls: none retried or failed, 11 min 40 s; 12,203 to 12,387 tokens in (the rule adds 44) and 121 to 641 out;
  $0.0265 (Sonnet) and $0.0537 (Opus) a call, $7.22 in all against $7.47 expected; the slowest 12.6 s.
```

## [I-06 CLOSED] 2026-12-24 — S-15's rule has its numbers, its definitions and its tie-break; the exit path is picked

Row at closing:
| I-06 | question | H | Measurement: the numbers of S-15's rule and the exit path if no setup passes. Answered (owner, 2026-12-24): option (a) for Q1 to Q11 of `[DOC r53]`, refined by decisions 3 to 9 of `[DOC r55]`; the tie-break's order, cost report-only, the split rule and the catastrophic counts since 2026-10-19 and 2026-10-23 (§3.4) | left: the owner's approval of the S-15 spec's 18 definitions (Q1 of `[DOC r55]`) and of the stability number, 4 items proposed (Q2); S-15 round 1's kickoff records both and closes this row | S-15 |

Answer (the owner, 2026-12-24): option (a) for Q1 and Q2 of `[DOC r55]`. The S-15 spec's 18 definitions bind, 15 with the
tie-break's order changed the same day (decision 5 of `[DOC r56]`), and its stability step needs 4 items of 15. With the
answers to Q1 to Q11 of `[DOC r53]` and decisions 3 to 9 of `[DOC r55]` nothing of the question is left: the numbers stand in
CLAUDE_V3 §3.4 and in the S-15 spec (§9), the exit path, (a), in D-30. No S-15 output existed when the last of them was
decided. From here on a rule of S-15 changes only by the owner's decision and a new row in the spec's deviation table.

## [DOC r56] 2026-12-24 — S-15 build round 1 of 4: owner decisions 1–6; the tie-break's order, the lower burden third; the blind run, what is run once more, the deciding code; I-06 closed

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-15-model-decision at 53a0260 (the r55 commit), equal to its origin
  branch; `git fetch`: `origin/v3` still bafc050, so no merged step to record and nothing to archive; no PR from the branch
  yet (`gh`); docs at r55 and clean. The definition of ready (A.1) is met: S-14 Done, I-06 answered below.
- Owner decisions (the prompt, 2026-12-24), in substance, each cited "decision k of `[DOC r56]`":
  1. Q1 of `[DOC r55]`: (a), all 18 definitions approved, except the change to 15 (decision 5).
  2. Q2: (a), the stability step is 4 items of 15.
  3. Q3: (a), four rounds; the run goes first if round 2 is not committed by 2026-12-27.
  4. Q4: (a), a second measurement or a repeated setup is approved in advance, inside the $40 cap, and follows the run
     directly.
  5. The tie-break's order, decided before any S-15 run, because cost does not matter to the owner and accuracy does. Within
     the margin: fewer critical errors (2 item-runs), more stable (4 items), the lower measured burden (any difference),
     faster (1 second of p50), lower cost, lower effort. A deviation row says that it was set after S-37, the owner's reason
     and the effect to expect. S-15's report still states what r19's rule and what r55's order would each have picked.
  6. What round 1 is for: the paid run stores its outputs and stops, without scoring and without printing or writing any
     result per setup, model or pairing that the owner could see before the sitting. Only what G-R and G-L need for the
     second measurement may be computed, and it must not reveal accuracy. The run's command and its plan id stay.
- Decision 5 in the texts, was → is. The owner asked to see any conflict before a text is changed; by mistake these texts
  were changed first. The round's report shows the conflict, and nothing of it binds before the owner's commit.
  - Definition 15 and §3.4: critical errors, stable, faster, (one model for both), cost, and for a last tie the burden and
    the effort → critical errors, stable, the lower burden, faster, cost, effort.
  - D-31's row: "§3.4 (its tie-break and split rule)" → the order named. Its record of 2026-10-19 in CLAUDE_V3_HISTORY.md,
    where cost comes last and the burden has no step, stays as it was written.
  - The spec's "Why now", definition 17 (r55's order beside r19's rule) and deviation table: the tie-break's order leaves the
    list of what is unchanged since r19; rows 18, 19 and 22 no longer say that the price decides; row 26 is new.
  - One conflict: decision 4 of `[DOC r55]` wants every threshold so large that chance alone decides a step in under 10% of
    runs. The mean burdens of two equal models differ by chance in nearly every run, so "any difference" cannot meet that.
    The owner's own words settle it: this step is a named exception, and the 10% stays for critical errors, stability and
    speed.
  - What the new order does on S-37's numbers (indicative; read from its published reports, not through the deciding code):
    it favours Opus. No setup had a critical error and every two setups were a tie. The abstract's burden was 0.2 to 0.4
    characters an item on Opus and 1.5 to 2.0 on Sonnet, while the two steps that came next in r55's order both leaned to
    Sonnet: its abstracts took 5.7 to 6.8 s at p50 against 7.1 to 7.5 s, at half the cost. That lead hangs on item01's 5
    spans alone (I-58): with the other draft's reading of them the page edits are 181 on Sonnet and 209 on Opus, in place of
    252 and 56. S-15's report prints the pick with either reading. Not known: whether the stability step would drop a
    pairing first, since S-37's stability was counted without names (11 to 15 of the 15 items).
  - Speed, cost and effort now decide only between pairings whose mean burdens are exactly equal.
- Built, without a call (AC-1 to AC-5 and AC-13):
  - The blind run (evals/blind.py). After its first call a paid run of S-15 prints one line for every 20 finished item-runs
    (how many, the cost, the minutes) and totals at its end: item-runs, calls, repeats, losses, failures through the model,
    cost and time. Its folder holds raw/ alone: plan.json, results.jsonl, log.jsonl, record.json (run.json's facts) and,
    after an exception nothing handled, crash.json. Each line of them is sealed, compressed and in base64, so whoever opens
    a file reads nothing in it. That is no secrecy: a script opens it at once. The key is searched for before the sealing.
  - What is run once more (evals/followups.py; definitions 4 and 5): `--plan follow-up --step S-15` reads the finished runs
    for outcomes and times alone, compares no output with a reference, and says how many setups it runs, never which. Its
    item-runs, calls and cost are not printed, since they would tell.
  - The decision (evals/decision/): the pairings, the bars, the four gates, the margin, the tie-break, the split rule, beside
    them r55's order and r19's rule, and every report-only line. `--step S-15` refuses, without opening an output, until
    round 2 gives it the sitting; then it writes run.json, scores.json and report.md into the runs' folders and the decision
    into a folder of its own. `--masked <run id>` takes a run that was scored before through all of it, its setups and
    models under random codes, and prints counts alone.
  - `rescore` reads a sealed run once its scoring has written its run.json, which round 4 needs for ds@v2.1.
- How the code reads the definitions where their text leaves room (each is the owner's to change before the run):
  - Every failure of G-R asks for the second measurement: 2 or more failed item-runs, a failure without a code, an exception
    nothing handled. Of a pairing the setups run again are those that had the failure or the exception; for G-L, those with
    an item over 120 s.
  - An answer whose fields are all null is no failure of G-R; every other measure counts it.
  - Of an item-run that lost one part, the other part still counts for failures, events, pages and fields. The burden, the
    time, the cost and the stability need both.
  - When several pairings share the lowest burden, the margin is measured from any of them, and a mixed pairing must beat
    every one of them.
  - A tie that no step breaks gives no pick, and a setup that loses more than 2 item-runs of its new runs too stops the
    scoring: the owner decides both.
  - An event the owner clears counts in no gate and no step, but its characters stay in the burden. A page both looped and
    translated is two events, each judged by itself.
  - r19's rule (definition 17) counts stable items as definition 13 does and puts its own bars on the 13 pages both read.
- Checked (on synthetic photos, references and answers unless a real run or file is named):
  - [static] The spec's command without `--confirm`, on the real data: plan 98d6d73fe329, 441 item-runs, 477 calls (225
    metadata, 252 abstract pages), $18.18 expected, $0.00 of the step's $40 spent, "dry run: no call made"; eval/ holds the
    same files as before. The dry runs of S-04's, S-37's and S-14's plans print what the r55 code printed, line for line.
  - [integration, stub] The blindness (AC-1; 12 cases, test_eval_blind_runs.py). With a wrong year, a wrong author and an
    invented value planted, every line printed after the first call must fit one of 8 forms that hold counts, cost and
    minutes alone, every file must lie in raw/ and every line of it be sealed; the planted errors are then found inside. The
    log, opened, holds no word of a score. Stopped by its cap, an abort, an outage, a crash, an exception or a last line cut
    short, the same command goes on from it and never calls a finished item-run again. A finished plan, `rescore` on an
    unscored run and the scoring before the sitting are refused.
  - [unit, integration] The rules (AC-2 to AC-4): 25 cases for definitions 1 to 12, 19 for 2, 13 to 15 and 17, 9 for the
    report-only lines, 9 through the scoring command, every limit met and then passed by one; a year that misses only by the
    strokes after its Hijri marker, in the scorer's own test and through the decision.
  - [eval, no call] The bars, from V2's stored outputs by the code that will set them: 94.3352%, Arabic 91.1437%, 80%, on 13
    pages and 12 items: at most 4,122 edits of 72,774 characters and 3,165 of 35,748, at least 173 of 216 fields; r19's
    94.1837% and 90.2948%. As definitions 7, 9 and 17 have them.
  - [integration] S-37's stored run, masked (AC-5; s37-full-20261117T054335Z on ds@v2, no call): 441 item-runs and 30
    pairings through the whole decision. 1,350 field-runs, 1,348 right by the lenient score and 1,334 by the strict, 78
    edits; the language 225 of 225; 252 page-runs, 308 edits, none broken; no event, failure or loss. All equal to the
    published totals; all 30 pass; its 70 report lines were made and not printed.
  - [static] The report-only lines on the real drafts, decisions and S-14's stored run (counts and ids only): of the 24 spans
    on which the drafts differed only item01's 5 still differ for the scorer, so the burden with either draft's reading
    moves by these alone; 9 items have a printed subtitle; title_parts@v1 counts 4 of 27 for Sonnet with the year rule and
    0 of 27 in S-14's other three arms, as `[DOC r54]` did.
  - 98 deliberate breaks of the new code, one at a time in throwaway copies of backend/: a test catches each. 8 had slipped
    through the first tests and got their own.
- Found and corrected in this round's own code before its end: G-A's printed count of broken page-runs took a page that was
  looped and below half twice (the gate itself was right); `rescore` could not read a sealed run; a metadata run that
  derives another language was not yet named, as definition 1 asks.
- Asked and confirmed: the spec holds the five report-only lines of decision 11 of `[DOC r55]` (definition 18 and "Reported,
  deciding nothing"); none was missing. r55's order joined them.
- Owner questions raised in the report, not applied (round 2's kickoff records the answers):
  - Q1 The third step, the lower burden "by any difference", against decision 4 of `[DOC r55]` (chance alone decides a step
    in under 10% of runs): (a) a named exception, as the texts now say (recommended: between two equal models either pick is
    as accurate, and between unequal ones the lower burden is the better guess); (b) a smallest gap that the owner sets: a
    smaller one passes to speed and then to cost, which on S-37's numbers leans to Sonnet.
  - Q2 item01's 5 spans in the blind sitting: (a) shown there once more (recommended: since decision 5 they alone can decide
    the pick, and at both earlier readings the card named the model behind each reading, evals/ds_v2/markup.py; 5 more
    places, a change to definition 16 and AC-6 in round 2); (b) left out, as definition 16 says: the report then prints the
    pick with either reading, and if the two differ the owner chooses knowing which model each one favours.
- Corrected in place in the S-15 spec (not Done; CLAUDE.md §5 item 7): "Why now"; Decided; the definitions' heading, 15 and
  17; the budget line; the deviation table (its opening, rows 18, 19 and 22, the new row 26); Open for proposal; AC-4;
  Touches; the rounds' table (round 1's count, round 2's estimate) and its last line; its STATUS (new).
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.4 (the deciding code), §3.5 (blind runs and what follows them), §4.2
  (commands), §4.14 (tests); CLAUDE_V3 §3.4 (the tie-break).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.4; D-31; §6 (row S-15); §7 the owner queue, I-06 (moved to its
  closing entry), I-58; §9 S-15 (above). CLAUDE_V3_BUILT: header; the sections above. This file: `[I-06 CLOSED]`, this
  entry. State changes: S-15 Planned → In progress; I-06 open → closed; D-31 stays Accepted, its row amended (decision 5,
  owner, explicit, 2026-12-24).
- Checked and left unchanged: §3.4's gates, bars, margin and split rule; definitions 1 to 14, 16 and 18; the run's command,
  seed and plan id; the prompts, the schemas, the settings, every stored run, ds@v2; D-30; I-57, I-61.
- Dismissed:
  - dismissed: the run's own report keeps its setup-by-setup margins without the 1-character floor (evals/stats.py) — it
    says itself that it decides nothing, and S-37's and S-14's reports must keep their form (AC-1).
  - dismissed: a follow-up after a resumed run also says that the stopped run's "plan is another" — true, and it names no
    setup.
  - dismissed: the Console shows usage by model, so a follow-up's model could be read there — cost and calls, not accuracy;
    this round's report says so, and the owner can leave that page alone until the sitting is over.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): code 1,706 counted lines (new files 1,525, changed 181), tests 1,612 (new files 1,605,
  changed 7), docs 283 (CLAUDE.md 2, CLAUDE_V3.md 104, CLAUDE_V3_BUILT.md 32, this file 145): 3,601 in all, against round 1's
  estimate of about 1,900. Most of the difference is the proof: the stops, the follow-ups and the limits take as many lines
  as the code they test. Round 2's estimate of about 1,300 is about 2,500 at this pace.
- Size at the end: CLAUDE_V3.md 153,127 bytes and 1,251 lines, over its 125 KB budget and 135 KB limit inside the step
  (the lint warns; 149,247 bytes at r55); CLAUDE_V3_BUILT.md 41,606 bytes and 405 lines, over its 40 KB budget
  (38,666 at r55); CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 5,914
  lines.

## [DOC r57] 2026-12-24 — S-15 build round 2 of 4: owner decisions 1–6; the blind sitting, its search, its page, ds@v2.1 from its answers and the signal that starts the scoring; "cannot tell" at item01's 5 spans

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-15-model-decision at cea5382 (the r56 commit), equal to its origin
  branch; `git fetch`: `origin/v3` still bafc050, so no merged step to record and nothing to archive; PR #34 open, a Draft,
  both CI jobs green on cea5382 (read with `gh`); docs at r56 and clean.
- Owner decisions (the prompt of 2026-12-24, and the answers of the same day to three questions asked before any text was
  changed), in substance, each cited "decision k of `[DOC r57]`":
  1. Q1 of `[DOC r56]`: (a), the tie-break's third step, the lower burden "by any difference", stands as a named exception
     to the 10% rule (decision 4 of `[DOC r55]`).
  2. Q2 of `[DOC r56]`: (a), item01's 5 spans are shown once more in the blind sitting. For these 5 alone "cannot tell" does
     not keep the current reference: the scoring accepts either reading there, so that neither model is charged.
  3. What decision 2 asks of other texts: the exception is named in AC-8, in §3.1 and in the pre-registration. It holds for
     both models and for V2 alike. ds@v2.1 itself still changes only when the owner picks another reading.
  4. The dash: exact characters in the scoring, as on every other page, so a lone stretch stroke is no hyphen and stays
     charged. On the page the stroke and the hyphen are shown as one dash, so that the owner never chooses between two
     readings that look alike; when the dash is picked the reference stores a real hyphen. The deviation row says so.
  5. One count of the search on S-37's stored run, which AC-6 asks for, is allowed: numbers alone, no answer's text shown.
     No other output of a real run is opened in this round.
  6. Of the three readings the owner took up from `[DOC r56]` two stand: a tie that no step breaks comes to the owner, and a
     cleared event keeps its characters in the burden. The third is explained below ("An all-null answer").
- Conflicts, this time reported before any text was changed (the prompt, point 3). The texts said: AC-8, that "cannot tell"
  changes nothing; §3.1 and the pre-registration, that S-15 is scored on ds@v2.1; §3.2's exact comparison, that a stretch
  stroke is not a hyphen, though most of Sonnet's runs write the dash of three of these places as one, so that a model would
  still be charged; AC-6, that S-37's run is counted, against the prompt's "no file under raw/ of a real run is opened".
  Decisions 3 to 5 are the answers. The owner was also told that "neither" keeps the reference on these 5 spans as
  everywhere, and asked for no change.
- The decisions in the texts, was → is:
  - Definition 16: item01's 5 spans "decided twice", not shown → shown once more, in both drafts' readings, whatever the runs
    read there; new: the one dash; at these 5 spans "cannot tell" accepts every reading shown, for each setup and for V2.
  - AC-6: "item01's 5 spans never" → always, "cannot tell" accepting either reading there and nowhere else. AC-8: "change
    nothing" → change no value, these spans named as the one exception, in the scoring alone.
  - §3.1's adjudication and the pre-registration's dataset line name the same exception.
  - The deviation table: row 27 is new (what changed, the reason, the effect to expect); row 26 names the owner's decision 1.
- An all-null answer (the prompt's point 5). §3.4 says: "Accounting: model-attributable outcomes (schema_invalid, empty,
  truncated at `max_tokens`, refused, suspect, a 400 that rejects an image) count toward G-R." `empty` there is the outcome of a
  call that brought back no text at all (OUTPUT_EMPTY, libtool/provider/classify.py): retried, and a failure that counts if
  it stays so, as an abstract page without text is (suspect). `[DOC r56]`'s "an answer whose fields are all null" is another case:
  a complete, valid metadata answer that says of each field that it is not printed. The call is ok, with the result warning
  RESULT_ALL_NULL (§4.12), and it is none of the outcomes named; every other measure counts it, field by field. r19 has the
  same list word for word and the same warning, and its §3.3 tells the two apart ("metadata came back empty on item07 and all
  null on items 03 and 12"). So nothing differs from r19 and no deviation row is due; the round 1 report's words "all-empty
  answer" were unclear, not the rule.
- Built, without a call (AC-6 to AC-8 and AC-13; CLAUDE_V3_BUILT §3.1, §3.4, §3.5 and §4.2 say where):
  - The search (evals/words.py; evals/sitting/{places, events, search}.py; evals/ds_v2/spans.py): the places and the events
    of definition 16 in a step's stored runs, the same cards each time for the same runs.
  - The page (evals/sitting/{cards, page, views}.py on evals/local_page.py, which the ds@v2 kit's page now shares): Arabic,
    right to left, one card a page beside its photo, on this Mac alone. All that it gets of a place or an event is a card
    with a fixed set of 14 facts; which reading is ds@v2's, and which run gave which, never reaches it.
  - The save log (evals/sitting/answers.py): a line an answer, on the disk before the page moves on.
  - ds@v2.1 (evals/sitting/corrected.py, on the checks of ds@v2's own `write`, now in evals/ds_v2/contract.py), and the signal
    (evals/sitting/settle.py): the scoring starts only when every card has an answer and eval/ds-v2.1/ is what the answers make.
  - The commands `evals.sitting find`, `serve`, `write` and `count`; the paid run's last line now names the page's command.
- How the code reads definition 16 where its text leaves room (each is the owner's to change before the run):
  - "More than half of the runs": a call the model failed stays among the runs and reads nothing; a lost one is no run.
  - A place is words read otherwise at one spot of the whole page. Words that only moved between the header, the text and the
    keywords are none, as in G-A's whole-page comparison.
  - The stroke and the hyphen are one dash in that vote too, which can only add places. No other two characters are merged:
    the page names each mark that differs. A place whose readings look alike once so shown is not asked; it stays charged and
    is counted (none on S-37's run).
  - Each of the 5 spans is judged as a whole. When most of a model's runs read words beside a span otherwise too, both stand
    on one card, and "cannot tell" accepts every reading shown there, a third one too.
  - A wrong year or an invented value stands as a reading on its field's card, one card a field; once the reference holds it,
    it is no event any more. For a second measurement the looped pages alone are shown.
  - Where either reading is accepted, each output, and V2's, is scored against the accepted one nearest to it. Everything else is
    scored on the one dataset, and all of it on ds@v2 as it stands beside.
  - A page event judged not to be one is none on ds@v2.1 and on ds@v2 alike. A corrected page that newly shows such an event,
    which stood before nobody, stops the scoring.
  - A chosen title is divided into its parts by code, where they come nearest to the reference's own. A chosen reading that
    the field contract does not hold (a label inside a name) is refused by its field's name; that card can be answered again.
  - The sitting's commands read the runs' outputs too, in memory, since the places are found in them; what they print, save
    and show is what AC-7 lets through.
  - Until the scoring any answer can be changed; from then on the page takes none.
- Checked (on synthetic photos, references and outputs unless a real one is named):
  - [integration] The blindness (AC-7; test_sitting.py): a made-up run with every kind of place and event goes through find,
    the page and the scoring. Every page before, between and after the answers, every address, header and refusal, each line
    of the terminal and of the save log, and every card in the sealed cards' file, are searched in English and Arabic for the
    models, the parts of a setup's name, the drafts, ds@v2 and the word "reference". A line of the terminal must have one of 3 forms
    that hold counts and a card's code alone, the page's start and stop lines are compared word for word, and a line of the
    save log holds exactly a card's code, an answer, a time and the cards' SHA-256.
  - [unit] Two swaps (test_sitting_blind.py): when ds@v2 and a model change places, or the two models, the cards stay the same
    byte for byte, so nothing on them can tell whose a reading is. The readings' order comes from the plan's seed, the place
    and the texts alone.
  - [unit, integration] The rest: 26 cases for the places and events, 16 for the words, 14 for the save log and ds@v2.1, 8 for
    the page's texts, 9 for the commands, 9 for the scoring after real answers.
  - 167 deliberate breaks of the new code, one at a time in throwaway copies of backend/: a test catches each. 12 of
    them put a name where none may stand: a model beside a field, a place or an event; the dataset, or the word "reference",
    on the page; the drafts' folder in a photo's header; the setups or ds@v2's reading in the terminal; the readings in the
    save log; ds@v2's reading in the cards' file; the events in the models' order; a reading in the first model's form.
    34 had slipped through the first tests and got their own.
  - [integration, no call] The one count (decision 5): s37-full-20261117T054335Z, 441 item-runs: 13 cards, 1 field and 12
    places in words on 5 pages, 5 of them item01's spans; no page event; no place left out as looking alike. So 7 places
    beside the spans, and item10's year: the numbers of `[DOC r53]`.
  - [integration, no call] Without any raw/ folder, on the real references, the kit's two drafts and V2's committed outputs, in
    memory and as counts alone: 65 pairs of pages, each turned into the other by the word code and read back; the two drafts
    as if they were the two models' runs, through the whole search and into a ds@v2.1 that was not written; V2's 90 field
    values as chosen readings: 41 are ds@v2's own, 28 composed exactly as chosen, 21 refused by the field contract.
  - [manual] Claude Code: a script clicked a whole made-up sitting of 11 cards through in a headless Chromium (each click one
    saved line, then the next open card, at the end the overview), and pictures of the final page were looked at. No person
    has looked at it yet.
  - [static] The real repository: the dry run still prints plan 98d6d73fe329, 441 item-runs, 477 calls and $18.18, "dry run: no
    call made"; `find`, `serve`, `write` and the scoring refuse, since no S-15 run exists. No file under eval/ was changed.
    The dry run reads raw/plan.json of earlier runs, a plan and no output, as it did before.
  - V2's bars (definition 9) stay as they are if all 5 spans accept either reading: 94.3352%, Arabic 91.1437%.
- Found and corrected in this round's own code before its end: on real texts 15 of the 65 page pairs did not read back. A
  changed word that lost the mark it had ended with was joined to the next word where the two touch ("alpha (beta" without
  its bracket became "alphabeta"), which could have put a wrong word into ds@v2.1; and extra words at the edge of a part could
  land in the other part. Nine failing tests were written first; afterwards none of the 65 fails. The one count was made
  after that, with the final code.
- Not run again: S-37's masked run through the decision (AC-5, round 1), since it opens S-37's outputs (decision 5); its
  synthetic counterpart covers what changed in evals/decision/.
- Owner questions raised in the report: none new.
- Corrected in place in the S-15 spec (not Done; CLAUDE.md §5 item 7): Decided; the definitions' heading and 16; the
  pre-registration's dataset line; the deviation table (row 26's source, the new row 27); Open for proposal; AC-6 and AC-8;
  Touches; the rounds' table (round 2's count); its STATUS (round 1's evidence shortened, round 2's added).
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (how ds@v2.1 is made), §3.4 (the sitting), §3.5 (its two files), §4.2
  (commands), §4.14 (tests); CLAUDE_V3 §3.1 (the adjudication's exception).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.1; §7 the owner queue and I-58; §9 S-15 (above). CLAUDE_V3_BUILT:
  header; the sections above. This file: this entry. State changes: none (S-15 stays In progress).
- Checked and left unchanged: §3.4 with its gates, bars, margin and split rule; definitions 1 to 15, 17 and 18; AC-7; the
  run's command, seed and plan id; D-30, D-31; ds@v2 and its manifest, the prompts, the schemas, the settings, every stored
  run; I-57, I-61.
- Dismissed:
  - dismissed: at item01's 5 spans the owner cannot be fully blind, since the records already say that the full stop is the
    Opus draft's reading and the dash the Fable draft's and Sonnet's — nothing undoes that; the page itself says neither,
    and this round's report asks the owner to judge by the photo alone.
  - dismissed: `evals.ds_v2 write --version ds@v2.1` (S-14) can still write that dataset from the kit's decisions — no unit is
    open there, and the scoring refuses an eval/ds-v2.1/ that the sitting's answers do not make.
  - dismissed: if most of a model's runs looped on one page, that page would give many cards — S-37's run had no loop, and
    `find` prints the number of cards before the owner sits down.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): code 2,861 counted lines (new files 2,263, changed 598), tests
  1,798 (new files 1,672, changed 126), docs 285 (CLAUDE.md 2, CLAUDE_V3.md 100, CLAUDE_V3_BUILT.md
  43, this file 140): 4,944 in all, against the estimate of about 1,300, or about 2,500 at round 1's pace. 159 of
  the deleted lines stand again word for word in the modules that the ds@v2 kit now shares, so about 320 counted lines are
  moves. The rest of the difference is the page, the words' alignment and the proof that nothing names a source.
- Size at the end: CLAUDE_V3.md 155,672 bytes and 1,263 lines, over its 125 KB budget and 135 KB limit inside the
  step (the lint warns; 153,127 bytes at r56); CLAUDE_V3_BUILT.md 45,056 bytes and 436 lines, over its 40 KB
  budget (41,606 at r56); CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file
  6,054 lines.

## [CORRECTION r58] 2026-12-24 — S-15's round 2 report raised one owner question, which `[DOC r57]` leaves out

Was (`[DOC r57]`): "Owner questions raised in the report: none new."
Is: the report asked one, about the round's size (R-12: 4,944 counted lines against an estimate of about 1,300, or 2,500 at
round 1's pace): (a) one commit (recommended: the search, the page and the scoring's start only work together); (b) two
commits, the shared parts first.
Source: the report itself, read again in the session's transcript on 2026-12-24, when the owner answered it.
What follows: nothing else. The answer, (a), is decision 1 of `[DOC r58]`.

## [DOC r58] 2026-12-24 — S-15 build round 3 of 4: the one paid, blind run and the second measurement its rules asked for, finished, sealed and unscored; the sitting's cards counted

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-15-model-decision at cd3cb11 (the r57 commit), equal to its origin
  branch; `git fetch`: `origin/v3` still bafc050, so no merged step to record and nothing to archive; PR #34 open, a Draft,
  both CI jobs green on cd3cb11 (the owner; read with `gh`); docs at r57 and clean.
- Owner decisions (the prompt of 2026-12-24, and the answer of the same day to one question), in substance, each cited
  "decision k of `[DOC r58]`":
  1. Round 2 went in as one commit: (a) of the question in its report (`[CORRECTION r58]`).
  2. The §3.4 Console check is the owner's word: the credit and the workspace headroom each cover $36.36, and the key is valid
     until 2027-03-31. No figures are given; the word stands beside the calculated ones.
  3. The run starts with the spec's exact command, plan 98d6d73fe329; the Mac is kept awake if that does not change the plan.
     $40 caps all of S-15's paid runs.
  4. After an outage, a crash or a closed window the same command goes on, the same day; after the cap or an abort the session
     stops and reports.
  5. A second measurement or a repeated setup is approved in advance, inside the $40, and follows the run directly. The report
     says how many setups ran again, never which.
  6. Nothing is scored, no stored output is opened, `evals.sitting write` and `evals.decision` are not run, and nothing that
     names a model, a setup or a pairing is told.
  7. `evals.sitting find` may be run once, after the runs. Asked while the run was going, because the prompt wanted the number
     of waiting cards and also "no sitting commands", and only such a command counts them.
- The Console check, the owner's word beside the calculation (I-39): about $92.77 of the credit and about $72.77 of the
  workspace's $80 for December, both above the $36.36 asked for; the credit expires on 2027-01-03 06:29 UTC, more than 9 days
  after the run, and the key 97 days after it. The spec's stop condition speaks of the owner's figures; decision 2 puts the
  owner's word in their place, and the text stays, since it served this round alone.
- Before the run: the dry run printed plan 98d6d73fe329, 441 item-runs, 477 calls (225 metadata, 252 abstract pages), $18.18
  expected, $0.00 of the step's $40 spent, "dry run: no call made". Anthropic's price page was read again (by a web-fetch
  agent): both models' prices are settings.toml's, and neither model is marked deprecated or retired. The shell held no
  `ANTHROPIC_` name; backend/.env was loaded by the app and never read by Claude Code (R-11).
- The run (AC-9) [eval, live]: s15-named-20261224T140514Z, from 14:05:14 to 15:00:46 UTC, by the spec's command under
  `caffeinate -ims`, which keeps the Mac awake and is no part of the plan. Started once, never stopped, exit code 0, so
  decision 4 was not needed. 441 of 441 item-runs, 477 calls, 0 repeated, 0 lost, 0 failed through the model; $16.4864 as the
  API reported it, against $18.18 expected by the dry run and $16.49 by S-37's costs; 56 min against about 41.
- The second measurement (definition 4) [eval, live]: the run's last line said that 2 setups are to be run once more. The
  follow-up's dry run printed plan a03893287975, 3 runs each, each setup under $3, and the paid command with that id made
  s15-second-20261224T153135Z, started once, exit code 0, its plan finished. Nothing more is owed.
  It began 31 minutes after the run had ended, not directly: the session was waiting for the answer to decision 7's question.
- Left out here on purpose, as evals/followups.py leaves it out of what it prints: the second measurement's item-runs, calls,
  time and exact cost, and the cent-exact worst case of both runs, since they could tell which setups ran again. The records
  that round 4's scoring writes hold them all.
- The money (evals/costs.py's count, every attempt that reported no cost at its call's worst): under $24 of the step's $40 for
  both runs, the second one's part under $6, so at least $16 of the $40 is left.
- The cards (AC-9; decision 7) [integration, no call]: `evals.sitting find --step S-15`, run once: 14 cards, 1 field and 13
  places in the abstract pages' words; no note on a whole page, and no place left out because its readings look alike. By
  definition 16 item01's 5 spans are among the places. The cards are sealed in raw/cards.json of the first run. The owner's
  own command, in `backend/`, makes the same cards again and shows them on 127.0.0.1, port 8765, on the same Mac:
  `.venv/bin/python -X warn_default_encoding -m evals.sitting serve --step S-15`.
- Nothing scored, nothing opened (decision 6): neither run has a run.json, scores.json or report.md, and eval/ds-v2.1/ does not
  exist. While the runs went on the session looked at file sizes and times alone. The sealed files were read in memory only,
  by the project's own code: the follow-up for outcomes and times, `find` for the places, and evals/stored.py's reader for the
  runs' costs, asked by a line of the session's own that printed yes or no. What they printed is above; no output was shown.
- Checked after the runs, no code having changed (AC-13): ruff and its format check, mypy on 192 files, pytest
  1,893 passed (in three parts side by side), `uv lock --check`, the doc lint.
- Owner questions raised in the report: none new.
- Corrected in place in the S-15 spec (not Done; CLAUDE.md §5 item 7): the rounds' table (round 3's count) and its STATUS
  (round 2's evidence shortened, as `[DOC r57]` holds it; round 3's added).
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.4 (the deciding code and the sitting now have runs to read) and §3.5 (the
  two runs).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §7 the owner queue and I-39; §9 S-15 (above). CLAUDE_V3_BUILT: header; the
  sections above. This file: `[CORRECTION r58]`, this entry. State changes: none (S-15 stays In progress).
- Checked and left unchanged: §3.4 and the spec's definitions, pre-registration, deviation table, criteria and stop conditions;
  ds@v2 and its manifest, the prompts, the schemas, the settings (the price date stays 2026-11-07 until the decision, because
  the plan id holds it), every earlier run, all code and tests; I-57, I-58, I-61.
- Dismissed:
  - dismissed: the run took 56 minutes against about 41 — in its progress lines three stretches of 20 item-runs took about 5
    minutes longer than the others; the sealed files hold each call's time, and the scoring reads them (G-L, I-57), not this
    round.
  - dismissed: the Mac was on battery, 55% when the run started and 13% when the second measurement did — neither run stopped,
    and a stop would have gone on with the same command without paying twice.
  - dismissed: the main command, given again without `--confirm`, would now print the step's total to the cent, the second
    measurement's cost in it (evals/stored.py's `standing_lines` rounds for a hidden plan alone) — nobody needs that command
    again, this round's report asks the owner to leave it until the sitting is over, and afterwards it tells nothing new.
- Documentation domains: platform.claude.com
- R-12 (reported, never a stop): code 0 and tests 0 counted lines, docs 135 (CLAUDE.md 2, CLAUDE_V3.md 34,
  CLAUDE_V3_BUILT.md 10, this file 89): 135 in all, against the estimate of about 150. The two run folders are
  not counted (eval/runs/ artifacts, gitignored).
- Size at the end: CLAUDE_V3.md 155,943 bytes and 1,265 lines, over its 125 KB budget and 135 KB limit inside the
  step (the lint warns; 155,672 bytes at r57); CLAUDE_V3_BUILT.md 45,514 bytes and 440 lines, over its 40 KB
  budget (45,056 at r57); CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file
  6,143 lines.

## [D-36] The model and the effort that read the metadata and the abstract — PROPOSED — 2026-12-26
Provenance: the pick of §3.4's rules, which the owner fixed before any S-15 result (`[DOC r55]` to `[DOC r57]`), run once in
S-15's round 4 and written down by Claude Code in `[DOC r59]`; decided by nobody yet: the model decision is the owner's
(decision 4 of `[DOC r59]`).
Context: S-15 ran the 11 setups that S-37 had left, claude-sonnet-5-5 and claude-opus-5-5 at their efforts, 3 runs each on the
15 dev items, with prompts v1 and schemas v1 (s15-named-20261224T140514Z and s15-second-20261224T153135Z: 522 item-runs, 564
calls, $19.48). On ds@v2.1 all 30 pairings pass all four gates, far above V2: 99.87% to 99.98% abstract_acc@v3 against
96.34%, 215 or 216 of 216 fields against 48 of 72 (field_lenient@v1). The 15 one-model pairings are ties: each within the
margin of the lowest, without a critical error, and nowhere apart by a step's number in stability or speed. The lower
edit_burden@v3 decides: 0.178 characters an item with Opus at effort low for both parts (8 in 45 item-runs), 0.200 with
Sonnet's best, medium and high (9), where the margin is 1.0. 15 of those 17 characters are the shape of three apostrophes on
one page. On ds@v2, by r55's order and by r19's rule the pick would be a Sonnet pairing.
Decision (proposed, not taken): claude-opus-5-5 at effort low reads the metadata and the abstract, with adaptive thinking,
prompts v1 and schemas v1; provisional until the holdout is scored, once, in S-30 (§3.4, I-35). Planning proposals with it:
`max_tokens` 4,000 for both calls and an attempt timeout of 130 s, hence a call deadline of 280 s and a job deadline of 310 s
(I-57); and, since §1.3 takes its accuracy floors from this record, the bars of these gates as the floors, 94.3352%
abstract_acc@v3 (Arabic pages 91.1437%) and 80% field_lenient@v1, until the owner sets the pilot's numbers (I-11).
Alternatives (open until the owner decides; none is rejected yet): claude-sonnet-5-5 at effort medium for the metadata and
high for the abstract — level in accuracy at half the price ($0.047 an item against $0.093); choosing it sets aside the
tie-break's order that the owner fixed before the run (decision 5 of `[DOC r56]`), and the record would say so. A pairing of
both models — the lowest has the same 0.178, not less by more than the margin, so the split rule adopts none. Waiting for the
holdout — every frontend step would wait with it (D-29).
Consequences: + one model and one effort for both calls; + no character to fix in the metadata of Opus's 90 item-runs; − twice
Sonnet's price, about $93 against $47 for 1,000 items; − the lead is chance, so S-30 may show the two level or the other way
round. Once the owner has decided: this decision's state in CLAUDE_V3 §5, settings.toml with its comments and tests (AC-12
of S-15); S-16 is not needed, since every setup passes; I-61 compares the chosen model with its 5.6 twin.
Revisit trigger: the holdout worse than dev by more than the margin (D-25); D-31's triggers (a retirement notice, a
drift-canary alert, a new model id); a payer for whom the price counts (I-03).
Supersedes: — · Superseded by: —

## [DOC r59] 2026-12-26 — S-15 build round 4 of 4: ds@v2.1 from the blind sitting, the decision by the rules fixed before the run, D-36 proposed

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-15-model-decision at 6ca507b (the r58 commit), equal to its origin
  branch; `git fetch`: `origin/v3` still bafc050, so no merged step to record and nothing to archive; PR #34 open, a Draft,
  both CI jobs green on 6ca507b (read with `gh`); docs at r58 and clean.
- Owner decisions (the prompt of 2026-12-26), in substance, each cited "decision k of `[DOC r59]`":
  1. The blind sitting is over: the page shows 14 of 14 cards answered, and its server is stopped.
  2. ds@v2.1 is written from the answers if any changes a value; then both runs are scored as the spec says, gates and choice
     on ds@v2.1, ds@v2 beside them. No paid call.
  3. The decision is run once, as built: no rule, threshold or deciding code changes, and what does not work as specified is
     shown to the owner before it is repaired.
  4. The model decision is the owner's. The report gives the pick of the rules and stops; no model is recorded as chosen, the
     decision record is a proposal, and S-15 is not set Done.
- The sitting (AC-10) [manual, the owner; read from the save log]: 14 cards answered from 10:32:57 to 10:37:10 UTC on
  2026-12-26, in 15 lines, since card 09 was answered twice (its last line counts). 11 answers keep ds@v2's reading, 3 choose
  the other one, none is "neither" or "cannot tell"; so nothing is accepted beside the references, for either model or V2.
  - item01's 5 spans (cards 01 to 05): the full stop each time, ds@v2's reading and the Opus draft's, now for the third time and
    blind. In S-15's runs that favours neither model: 8 of 9 runs of each read it so. In S-37's it had favoured Opus.
  - The other places kept: item02 and item03, 3 cards in the pages' headers, which no field holds; item05's 3 apostrophes, which
    1 of 9 Opus runs and no Sonnet run writes in the printed shape.
  - Changed, all on item10: the year's Hijri marker, one stroke in place of three (card 12); a hyphen in the page's header and an
    em dash in the keywords, both to an en dash (cards 13 and 14).
- ds@v2.1 (AC-8) [eval data, no call]: `evals.sitting write --step S-15`, 15 references and a manifest (SHA-256
  0571f2c77b376bed…), which names ds@v2's (856e3b6d5266a0ad…). Compared by a script of the session's own: the three values
  above, the dataset's name and the provenance differ from ds@v2, nothing else.
- The decision (AC-11) [eval, no call]: `evals.decision --step S-15`, once, 10:46:47 to 10:47:18 UTC, exit code 0, no code
  changed: s15-decision-20261226T104718Z, and the records of both runs. n = 45 item-runs a pairing (36 with an abstract). The
  setups against the gates: CLAUDE_V3_BUILT §3.4; every pairing: its report.md.
  - On ds@v2.1, which decides: 30 of 30 pairings pass. Of the 15 one-model ones the margin leaves 15, critical errors 15,
    stability 15, the lower burden 2, speed 2, cost 1: metadata Opus low with abstract Opus low, 0.178 characters an item. The
    burden dropped 13 pairings, by 0.022 to 1.778; the cost dropped metadata Opus medium, by $0.0004 an item.
  - On ds@v2, beside it: metadata Sonnet low with abstract Sonnet high, at 0.378 level with two Opus pairings and cheaper. The
    same count with one correction at a time: only card 12, item10's year, turns the pick.
  - r55's order: metadata Sonnet medium with abstract Sonnet low on both datasets, at its cost step. r19's rule: metadata Sonnet
    medium with abstract Sonnet high on both, at its speed step, by 0.16 s; its grid has no abstract at effort low.
  - Either draft's reading accepted at the disputed spans: the same pick on both datasets. Each item left out: the same pick 14
    times of 15 on ds@v2.1 (without item05, Sonnet medium and high), 11 of 15 on ds@v2.
  - title_parts@v1, the subtitle left inside the main title, of 27: Opus 0 at both efforts, Sonnet low 3, medium 5, high 1.
- Counted again (AC-11) [eval, no call]: a script of the session's own that shares no code with evals/ or libtool/, frozen before
  any S-15 output was opened (SHA-256 45f5b48131bfdc18…; not committed, as in `[DOC r54]`). Tried first on S-37's run: all 441
  published item-runs equal. Then on S-15, on both datasets: every gate of the 30 pairings, each pairing's burden item by
  item, the picks of the three rules and the 30 picks with an item left out, all equal. It does not count the "either
  draft's reading" line.
- Why two setups ran again (definition 4): 4 of the first run's 477 calls got no answer at the first attempt, 3 of them after the
  whole 280 s, so 3 item-runs took 288 to 295 s: abstract Opus high on item01 and item04, metadata Sonnet medium on item01.
  Their pairing alone failed G-L, p95 242.4 s. Measured again (81 item-runs, 87 calls, no second attempt): 12.4 s, passed. The
  characters to fix, first and second measurement: abstract Opus high 79 and 7, metadata Sonnet medium 0 and 25 (item13's
  title once without its years). By definition 4 the first three runs feed every other measure.
- Money: $16.486446 and $2.996008, $19.482454 in all; $20.517546 of the $40 is left. The cap's own count, with the 4 unanswered
  attempts at their worst, is $20.541644. A setup's costs come from the tokens the API reported.
- The older runs on ds@v2.1, since §3.1 has every stored run scored again: S-37's (666 executions), S-14's (180; the year rule
  stays kept), S-04's (61) and V2's outputs, whose bars do not move. No call; no older file changed (SHA-256 before and after).
- After the fact, deciding nothing:
  - The runs drawn again at random within each item, 1,500 times: on ds@v2.1 the rules pick Opus in 59% of the draws, in 32% when
    the items are drawn again too; on ds@v2 in 39% and 30%.
  - Were the shape of an apostrophe not counted, two Opus pairings and Sonnet medium with high would have no character to fix, and
    the cost would pick Sonnet.
  - The same abstract prompt, the same 44 sent images and the same model ids gave other results than in S-37 (I-28).
- Found outside the scope, proposed as an I-row in the report and not repaired (R-07): libtool/provider/classify.py looks for
  `ssl.SSLError` in a failure's chain before it looks for a timeout, and a read that waits until the attempt timeout carries
  Python's `SSLWantReadError`; so such a wait is recorded as PROVIDER_UNREACHABLE (`tls`) and not as PROVIDER_TIMEOUT. Shown on
  loopback, no call. S-15's numbers do not change by it: both are transient, tried once more and count as infrastructure.
- §1.3's table takes the accuracy floors from this decision's record, and the S-15 spec never defined them: `[D-36]` proposes the
  bars of the gates, for the owner to settle with the pilot's other numbers (I-11).
- Owner questions raised in the report: Q1 the model decision (D-36); Q2 the output cap and the timeout with it (I-57); Q3 whether
  the next version of the metrics reads the shapes of an apostrophe as one; Q4 the I-row above.
- Checked, no code having changed (AC-13): ruff and its format check, mypy on 192 files, pytest 1,893 passed (in three
  parts side by side), `uv lock --check`, the doc lint. The new files of eval/ were searched for keys, full request or
  workspace ids, home paths and, in the run folders, real text: none.
- Corrected in place in the S-15 spec (not Done; CLAUDE.md §5 item 7): the rounds' table (round 4's count) and its STATUS (the
  evidence of rounds 2 and 3 shortened, as `[DOC r57]` and `[DOC r58]` hold it; round 4's added).
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.1 (ds@v2.1), §3.3 (V2 on it), §3.4 (the results and what they do not
  support), §3.5 (the runs scored), §4.2 (`write` has run), §4.6 (S-15's times).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.1 and §3.4 (pointers); §5 D-36; §6 S-15; §7 the owner queue, I-22, I-23,
  I-28, I-39, I-57, I-58; §9 S-15 (above). CLAUDE_V3_BUILT: header; the sections above. This file: `[D-36]`, this entry.
  State changes: S-15 In progress → In review; D-36 new, Proposed (decide at S-15).
- Checked and left unchanged: §3.4's rule and the spec's definitions, pre-registration, deviation table, criteria and stop
  conditions; D-30 and D-31; I-35, I-61, I-62; settings.toml, which waits for the owner's decision; S-16's outline and its place
  as Next until then; ds@v2 and its manifest, the prompts, the schemas, every earlier run, all code and tests.
- Dismissed:
  - dismissed: two re-scorings started in the same second asked for the same folder name — the second refused without writing
    anything and was given again.
  - dismissed: the decision's report says "wrong nothing twice" of a finalist whose abstract is wrong in item05 in 2 or 3 runs —
    that line covers the metadata fields and the keywords; the abstract's edits stand page by page below it.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): code 0 and tests 0 counted lines, docs 240 (CLAUDE.md 2, CLAUDE_V3.md 55,
  CLAUDE_V3_BUILT.md 60, this file 123): 240 in all, against the estimate of about 450. Not counted:
  eval/ds-v2.1/ and the run folders, which the evals commands wrote.
- Size at the end: CLAUDE_V3.md 158,735 bytes and 1,268 lines, over its 125 KB budget and 135 KB limit inside the
  step (the lint warns; 155,943 bytes at r58); CLAUDE_V3_BUILT.md 49,796 bytes and 482 lines, over its 40 KB
  budget (45,514 at r58); CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file
  6,266 lines.

## [I-57 CLOSED] 2026-12-26 — The output cap and the attempt timeout are set with S-15's pick: 4,000 tokens and 130 s

Row at closing:
| I-57 | debt | L | The attempt-timeout proposal (§4.6: the intercept plus 16,000 tokens at the slowest measured seconds per token, plus 30 s†) follows single latency spikes on short outputs: S-37's 702 calls proposed 230 s to 830 s, two above the 600 s limit, while the slowest attempt took 14.1 s (`[DOC r38]`); S-14's 180 metadata calls proposed 450 s and 780 s, the slowest attempt 12.6 s (`[DOC r54]`); S-15's 564 calls proposed 220 s to 980 s, the slowest answered attempt 17.3 s (`[DOC r59]`). Proposed there with D-36: `max_tokens` 4,000, about twice the p99 of a page's output (1,843 tokens; the most, 1,845), at which the same formula gives 122 s (metadata) and 92 s (page) on Opus, so 130 s for both (call deadline 280 s, job deadline 310 s); on Sonnet 270 s. 280 s† and 16,000 stay until the owner decides (C4 (a) of `[DOC r39]`, owner, 2026-11-17) | the owner, with D-36; then settings.toml with its comments and tests | — |

Answer (the owner, 2026-12-26; decision 2 (a) of `[DOC r60]`): `max_tokens` 4,000 and an attempt timeout of 130 s for
both calls, hence a call deadline of 280 s and a job deadline of 310 s; settings.toml, its comments and the tests that
pin it changed the same day. The numbers behind both values: `[DOC r60]`. The formula stays in the evaluation's reports
as a proposal, which will go on following single slow answers; the values are the owner's. What is left, the
evaluation's own output cap, stands in I-61.

## [DOC r60] 2026-12-26 — S-15 follow-up round: the owner's four answers; D-36 Accepted; settings.toml on Opus 5.5 at effort low, 4,000 tokens and 130 s; one live check; I-57 closed, I-63 opened

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-15-model-decision at dcb32d2 (the r59 commit), equal to its
  origin branch; `git fetch`: `origin/v3` still bafc050, so no merged step to record and nothing to archive; PR #34
  open, a Draft, both CI jobs green on dcb32d2 (read with `gh`); docs at r59 and clean.
- Owner decisions (the prompt of 2026-12-26), in substance, each cited "decision k of `[DOC r60]`". 1 to 4 answer Q1 to
  Q4 of `[DOC r59]`, all with (a):
  1. (a) claude-opus-5-5 at effort low reads the metadata and the abstract, provisional until S-30; D-36 becomes
     Accepted. The two models are level on these 15 items, the rules' third step decided, and this is the owner's choice
     by the order that the owner had fixed before the run.
  2. (a) The output cap of 4,000 tokens and the timeout of 130 s, set only after the largest outputs were shown: had
     4,000 been less than twice the chosen setup's largest, the round would have stopped and asked.
  3. (a) All shapes of an apostrophe count as one mark from the next metric version on, never for this decision; nothing
     is scored again now.
  4. (a) A row for the timeout that is logged as a TLS error (I-63), to be fixed before S-22.
  5. settings.toml gets the chosen model, effort, cap and timeout; nothing else that affects accuracy changes.
  6. If R-28 asks for a live smoke run after that change, the live check runs once, up to $0.05, inside S-15's $40;
     otherwise no paid call.
  7. The owner queue keeps in view the 5.6 models against this pick (I-61), the holdout, which is not collected now
     (I-35), and the finding that the models' behaviour changed since November (I-28).
- What decided, in full (`[DOC r59]`): between the two models the third step, the lower burden, 8 characters to fix in
  45 item-runs against 9. After it the cost chose only between two Opus pairings level at 8: effort low for the metadata
  in place of medium, by $0.0004 an item.
- Before the cap was set (decision 2) [eval data, no call]: every answered call of both S-15 runs, counted from their
  run.json files by a script of the session's own. All 564 ended by themselves (`end_turn`).

  | Calls | n | Output tokens: median, p99, most | Twice the most | Slowest answered call |
  |---|---|---|---|---|
  | Metadata, Opus low (chosen) | 45 | 195, 279, 291 | 582 | 6.2 s |
  | Abstract pages, Opus low (chosen) | 42 | 818, 1,843, 1,843 | 3,686 | 13.3 s |
  | All 11 setups | 564 | 236, 1,843, 1,845 | 3,690 | 17.3 s |

  So 4,000 is more than twice the largest, for the chosen setup and overall, and the round went on.
- The timeout: §4.6's formula at 4,000 tokens on S-15's first run gives 122 s for Opus's metadata calls and 92 s for its
  pages. On Sonnet it gives 105 s for the pages and 268 s for the metadata, because one short answer was slow, 11.8 s
  for 168 tokens, and the formula stretches that speed over 4,000.
- settings.toml (AC-12) [static]: both calls on claude-opus-5-5 at effort low with `max_tokens` 4,000;
  `attempt_timeout_s` 130; the comments on them. Thinking, the flags, the image settings, the waits and the prices stay.
  The price table keeps its date, 2026-11-07, which the spec held only until the decision: the prices were read again on
  2026-12-24, unchanged (`[DOC r58]`), the finished plans' ids hold that date, and the next measure step reads and dates
  them again (A.3). Tests first [unit, integration]: five files pin the values; 9 cases failed on the old settings and
  pass on the new ones, no case was added or dropped.
- R-28 asks for the live run: the change touches the provider path, what every call of the app sends and how long it
  waits, and S-15's 564 calls had run at the old cap and timeout. So the live check ran once (decision 6) [integration,
  live], from 11:38:08 to 11:38:16 UTC, exit code 0, all expectations held, each call one attempt, no key in what it
  printed or logged:

  | Call | Model | Synthetic card | Outcome | Input, output tokens | ms | Cost µUSD |
  |---|---|---|---|---|---|---|
  | 1 | claude-sonnet-5-5 | 480 × 160 | ok, "LANTERN" read | 400, 14 | 2,669 | 940 |
  | 2 | claude-opus-5-5 | 480 × 160 | ok, "LANTERN" read | 400, 14 | 905 | 1,880 |
  | 3 | claude-sonnet-5-5 | 3,000 × 3,000 | HTTP 400, PROVIDER_IMAGE_REJECTED | — | 519 | — |

  $0.00282 in all, as in `[DOC r26]`. The script's own values are effort low and 4,000 tokens, so call 2 sent the chosen
  setup's, under settings.toml's new timeout. It sends neither the app's prompts and schemas nor a page.
- The §3.4 Console check before it: no new figures. The owner's word of 2026-12-24 (credit and headroom of $36.36 each,
  the key valid until 2027-03-31), less the $19.48 spent since, leaves at least $16.88 of each, and the owner approved
  this run by name.
- Money: S-15's paid runs $19.482454 and the live check $0.002820, $19.485274 of the $40.
- The finished plan stays closed [no call]: the dry run of S-15's command still prints plan 98d6d73fe329, 477 calls,
  $18.18, and "finished this plan: nothing is left to call". The id holds the evaluation's own cap and the prices' date,
  not the timeout.
- Found outside the scope and not repaired (R-07): the evaluation sends its own output cap, `MAX_TOKENS` 16,000 in
  evals/runner.py, and takes its timeout from settings.toml. Under 130 s an answer that ran on to 16,000 tokens, about
  150 s at the slowest speed of a long Opus answer, would end as a timeout, which counts as infrastructure and is
  repeated, and not as cut off, which counts against the model (D-34). No answer of any run came near it, and no paid
  run is due before I-61's check: so it stands in I-61's list for that check's spec, and in CLAUDE_V3_BUILT §4.5.
  scripts/smoke.py sends 16,000 too.
- S-16 is set Dropped: it exists only for the case that no setup passes, and all 11 pass in every pairing (`[D-36]`, its
  consequences). The owner did not order the state in so many words, and the report says so. The one sweep of image
  sizes that was planned for it (K-50, K-69) goes with it: the sizes stay at Claude's limits, measured again if a
  trigger of D-33 fires. D-33's trigger and a comment in libtool/images/crop.py still name S-16; neither is changed
  here. The header's Next is S-17 by §6's rule.
- The accuracy floors in D-36 stay a planning proposal, since no answer names them (I-11).
- Checked on the changed tree (AC-13): ruff and its format check (198 files), mypy on 192 files, pytest 1,893 passed (in
  three parts side by side), `uv lock --check`, the doc lint.
- Corrected in place in the S-15 spec (not Done; CLAUDE.md §5 item 7): the rounds' table (a row for this round) and its
  STATUS (this round's evidence added, round 4's and the scope proof shortened, as `[DOC r59]` holds them).
- Current-truth updates (item 10): CLAUDE_V3_BUILT §3.4 (the owner's choice), §4.5 (the model, the cap, the live check),
  §4.6 (the timeout and the deadlines).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §3.2 (the apostrophe), §3.4 (the holdout's line), §4.15 (the
  models); §5 D-34 (its values), D-36; §6 S-16, S-22 (I-63 among its dependencies); §7 the owner queue, I-39, I-57,
  I-61, I-63; §9 S-15 (above). CLAUDE_V3_BUILT: header; the sections above. This file: `[I-57 CLOSED]`, this entry.
  State changes: D-36 Proposed → Accepted (explicit, 2026-12-26; decision 1 of `[DOC r60]`); S-16 Proposed → Dropped;
  I-57 open → closed; I-63 opened. S-15 stays In review until its PR is merged.
- Checked and left unchanged: §3.4's rule; the spec's definitions, pre-registration, deviation table and criteria; D-30,
  D-31 and D-33; I-11, I-28, I-35 and I-62; S-16's outline; the prompts, the schemas, the metrics, every reference and
  every stored run; evals/, scripts/ and the rest of libtool/.
- Dismissed:
  - dismissed: by the same formula the older runs would ask more of Opus's metadata calls than 130 s, 161 s (S-37) and
    136 s (S-14) — both come from single slow answers of 170 and 156 tokens; of the 129 Opus answers of 1,000 tokens or
    more in all runs the slowest would write 4,000 tokens in 38 s.
  - dismissed: the live check has no limit on its cost, and two calls that ran to their cap would cost $0.12, over the
    $0.05 approved — it asks for one printed word at effort low, and 14 tokens came back each time it was recorded.
- Owner questions raised in the report: none; S-16's state and the evaluation's cap are flagged there.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): settings.toml 31 and tests 51 counted lines, docs 208 (CLAUDE.md 2, CLAUDE_V3.md 66,
  CLAUDE_V3_BUILT.md 26, this file 114): 290 in all. The spec had planned no such round.
- Size at the end: CLAUDE_V3.md 160,716 bytes and 1,278 lines, over its 125 KB budget and 135 KB limit inside the step
  (the lint warns; 158,735 bytes at r59); CLAUDE_V3_BUILT.md 50,345 bytes and 488 lines, over its 40 KB budget and past
  its 50 KB limit (49,796 at r59); CLAUDE.md 19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this
  file 6,380 lines. The next kickoff has to bring both back (item 12).

## [S-15 RECORD] 2026-12-26 — archived verbatim from CLAUDE_V3 §9 at the S-17 spec kickoff (r61)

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
Merged: PR #34 · 75f75f5 · 2026-12-26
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
Later evidence (r61, 2026-12-26): CI green on the follow-up's commit 18183f0, both jobs (read with `gh`); merged by the
  owner as 75f75f5 (PR #34, a merge commit, 2026-12-26 15:00 +0300)

## [DOC r61] 2026-12-26 — S-17 spec round: kickoff (S-15 Done and archived; both plan docs compacted); owner decisions 1–4; the S-17 spec; S-40 and I-64

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-17-p1-review at 75f75f5, equal to `origin/v3` and to its origin
  branch, clean, docs at r60. `git fetch`: S-15's PR #34 is merged into `v3` as a merge commit (75f75f5, 2026-12-26 15:00
  +0300, "Merge pull request #34 from MB-1424/v3-step-15-model-decision"; parents bafc050, the previous `v3` tip, and
  18183f0, the follow-up round's commit); no step is In progress or In review on another branch.
- State changes: S-15 In review → Done (Merged: PR #34 · 75f75f5 · 2026-12-26); S-17 Proposed → Planned (this spec round; the
  §9 spec replaces its §6 outline); header Now S-17 (Planned), Next S-18 (the lowest-# Proposed or Planned step that is not
  an owner step); S-40 added, Proposed (decision 1); I-64 opened (decision 4); S-16 stays Dropped (decision 3).
- S-15's STATUS before the move: the Merged line filled; "Later evidence (r61, 2026-12-26): ..." appended (A.2), CI green on
  18183f0, both jobs, read with `gh`.
- Archival (item 9): `[S-15 RECORD]` (278 lines with its heading, 31,892 bytes without it, SHA-256
  51646ae4e32051333a11494e0d9b65503495e94e965cd756398774996f5935e4) moved verbatim, just above this entry; it equals §9
  lines 951–1225 at 75f75f5 but for the two kickoff edits above. Its definitions still bind §3.4, which now names the record.
- Compaction (item 12), done before any decision was recorded or any new text written, as the prompt asks. After item 9
  CLAUDE_V3.md held 129,063 bytes, over its 125 KB budget, and CLAUDE_V3_BUILT.md 50,345, past its 50 KB limit. Moved verbatim
  to the end of this entry, a pointer left for each:

  | From | Block | Bytes | SHA-256 |
  |---|---|---|---|
  | CLAUDE_V3_BUILT.md | §4.14, the test files by name (S-04 to S-15) | 2,725 | ad24704694510fdf… |
  | CLAUDE_V3_BUILT.md | §3.4, S-37's stored run on ds@v2, what S-14's rules changed on it, V2 beside it | 2,362 | 1dcbb64bbff5dfc6… |
  | CLAUDE_V3_BUILT.md | §3.4, the code that decides and the blind sitting | 2,253 | f7b97af3ce745563… |
  | CLAUDE_V3_BUILT.md | §4.2, the ds@v2 kit's commands | 1,357 | 97aebf9806bb9e6e… |
  | CLAUDE_V3_BUILT.md | §3.5, S-15's sitting files and its first blind runs | 1,309 | f25ee1e235f3615d… |
  | CLAUDE_V3_BUILT.md | §3.4, the tokens and costs of S-04 and S-37 | 810 | 2f7f010591f65ce0… |
  | CLAUDE_V3_BUILT.md | §3.1, item01's spans decided again and the five full reads | 659 | 1abccd13db1083a0… |
  | CLAUDE_V3_BUILT.md | §3.1, ds@v2's adjudication and `write` | 618 | 1694cc7f9d606ef2… |
  | CLAUDE_V3_BUILT.md | §3.1, how ds@v2.1 is made | 614 | aff1613da116b540… |
  | CLAUDE_V3.md | §3.1, the S-15 adjudication | 909 | f521d2b43a8e513d… |
  | CLAUDE_V3.md | §0, CLAUDE.md §0's exception for S-01 and S-02 | 418 | 343fdca341929db0… |
  | CLAUDE_V3.md | §3.4, the expected cost | 326 | 133e53f8f3125249… |
  | CLAUDE_V3.md | §3.4, the decision runs | 338 | 11343cdbca941985… |
  | CLAUDE_V3.md | §3.4, indicative first | 333 | cb715645fa8e7015… |
  | CLAUDE_V3.md | §6, the outline of S-16 (Dropped) | 272 | e597066f710ea005… |
  | CLAUDE_V3.md | §7, the row I-58 as it stood | 2,774 | 557fbe2ac033c424… |
  | CLAUDE_V3.md | §7, the row I-39 as it stood | 2,717 | 5441c4638e9ba857… |
  | CLAUDE_V3.md | §7, the row I-22 as it stood | 1,314 | 49f186d634d58d1f… |
  | CLAUDE_V3.md | §7, the row I-61 as it stood | 1,152 | 365905fdcc2829d2… |

  | Doc | r60 | after item 9 | after item 12 |
  |---|---|---|---|
  | CLAUDE_V3.md (budget 125,000, limit 135,000) | 160,716 bytes, 1,278 lines | 129,063 | 123,372 bytes, 987 lines |
  | CLAUDE_V3_BUILT.md (budget 40,000, limit 50,000) | 50,345 bytes, 488 lines | 50,345 | 38,879 bytes, 379 lines |
  | CLAUDE.md (limit 20,000) | 19,914 bytes, 116 lines | 19,914 | 19,914 bytes, 116 lines |

  The rows I-22, I-39 and I-58 lost whole passages and gained pointers; I-61's row was then rewritten for decision 1. All
  four stand whole at the end of this entry. No unfinished step relies on a moved block but two that know where it is: S-17
  reviews all of P1, so its sessions read them here, and S-40's outline names this entry for the blind sitting. The proof: a script of the
  session's own found each block exactly once in the r60 file and once in this file's new text, byte for byte, and no longer
  in the living docs.
- Read for this round: CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md in full to their END lines, by this session; of HISTORY
  `[DOC r55]`, `[DOC r60]` and `[S-05 RECORD]` (the earlier diagnose step) in full, and by search in both files the passages
  and ledger rows the spec cites, not the files in full.
- Owner decisions (the prompt, 2026-12-26), in substance, each cited "decision k of `[DOC r61]`":
  1. The 5.6 comparison (I-61) comes after S-17, as a step of its own before the pilot; it is not part of S-17: S-40.
  2. I-39: the old dev key, which would have expired on 2026-12-31, is disabled and deleted, on the owner's word.
  3. S-16 stays Dropped, which `[DOC r60]` had set without an order in so many words.
  4. The evaluation's own output cap of 16,000 tokens, against the app's 4,000 (R-22), is not repaired in passing; the step
     that repairs it is proposed here, and it must be before the next paid run.
- Conflicts looked for between these decisions and the living docs: none that stops the round. Decision 1 fits D-31's
  trigger and I-61, which said "after S-15". Decision 4 replaces decision 20 of `[DOC r4]` (16,000 for both calls), which had
  tied the cap to a timeout derived from it; the 130 s of `[DOC r60]` broke that tie.
- The cap, read again in the code [static]: `MAX_TOKENS` 16,000 in evals/runner.py goes into each call (`extraction_for`),
  the cost ceiling, the plan id and the timeout proposals; scripts/smoke.py has its own 16,000, scripts/live_check.py sends
  4,000. `rescore` reads the cap stored with each run, so old runs keep theirs. With another cap a finished plan gets another
  id: its old paid command is refused, because `--confirm` no longer matches, but the dry run would no longer say "finished"
  and would offer the plan as new. So the repair has to keep it refused, and I-64 says so.
- The S-17 spec (§9), drafted from its §6 outline (removed, not Done: 1 line; git keeps it), the prompt's points, MF-49, §0's
  spec-round rules and `[S-05 RECORD]`'s form. Its premises, checked [static, unit]: 4,427 lines in libtool/, 474 in scripts/,
  11,767 in evals/ and 17,777 in tests/ (tracked files, prompts and page text included); pytest 1,893 passed on the untouched
  tree; the raw outputs of S-04, S-37, S-14 and S-15 are on this Mac (S-15's: 441 lines, counted and not read); each of the 15 run
  folders came in with one commit.
- Owner questions raised in the report, not applied (the next kickoff records the answers):
  - Q1 When S-40 runs: (a) right after S-17, before S-18 (recommended: the classifier of S-22, the retention notice of S-27
    and S-30's holdout then start from the final model; about $8.40 for 3 runs of both models by S-15's costs, if 5.6 writes
    as many tokens); (b) later, before S-30; (c) after S-30 and before the pilot: the holdout, scored once, would have been
    spent on a model that may be replaced.
  - Q2 Where the evaluation's output cap is repaired: (a) S-40's first build round, which makes no call (recommended: S-40 is
    the next step that pays, and it changes the same files); (b) a small fix step of its own right after S-17, with whatever
    S-17 finds in the evaluation: one step, branch and PR more, and the better choice if S-17 finds other faults there.
  - Q3 How the review stays independent: (a) three new Claude Code sessions on an Opus model, in this folder, read-only by the
    spec and shown by hashes (recommended); (b) the same in a separate worktree, as MF-49 has it: the owner creates it (R-03),
    and the venv and the raw outputs, both gitignored, are not in it; (c) as (a), with another model for round 2, because an
    Opus model would check the numbers that picked Opus: it needs the owner's leave from the Opus rule, and AC-4 is
    arithmetic that anyone can repeat.
- Outside the step's scope, reported and not applied (R-07): §3.4, D-30, D-33 and a comment in libtool/images/crop.py still
  name S-16 as a step that could run; they stand in the S-17 spec's list of what is known already.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-17 outline, replaced by the §9 spec; S-34's dependencies (S-40);
  §3.4 (where the S-15 spec lives; decision 4); D-31's trigger; §7's owner queue, I-39 and I-61.
- Current-truth updates (item 10): none of a built part in a spec round; CLAUDE_V3_BUILT §4.5's sentence on the evaluation's
  cap names I-64 in place of I-61, and §3.5 names `[S-15 RECORD]`.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §0 (moved); §3.1 (moved); §3.4; D-31; §6 (rows S-15, S-17, S-34, S-40; the
  outlines of S-16 (moved), S-17 (removed) and S-40 (new)); §7 owner queue, I-22, I-39, I-58, I-61, I-64 (new); §9 S-15
  (archived), S-17 (spec added). CLAUDE_V3_BUILT: header; §3.1, §3.4, §3.5, §4.2 and §4.14 (moved); §3.5 and §4.5 (above).
  This file: `[S-15 RECORD]`, this entry. State changes: above; D-31 and D-36 stay Accepted.
- Checked and left unchanged: D-30, D-33, D-34 and D-36; §3.4's rule; I-28, I-31, I-35, I-62 and I-63; the S-30 outline;
  CLAUDE.md's rules; the code, the prompts, the settings, the tests, eval/.
- Dismissed: none.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): docs 256 counted lines (CLAUDE.md 2, CLAUDE_V3.md 131, CLAUDE_V3_BUILT.md 19, this file 104), the verbatim moves left out; no code, no test; a spec round has no estimate.
- Size at the end: CLAUDE_V3.md 133,152 bytes and 1080 lines, over its 125 KB budget through this round's own text (the S-17 spec, 7,826
  bytes) and under its 135 KB limit; CLAUDE_V3_BUILT.md 38,892 bytes and 379 lines, under its budget; CLAUDE.md
  19,914 bytes and 116 lines; CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 6,959 lines.
- From CLAUDE_V3_BUILT.md §4.14, the test files by name (S-04 to S-15):
```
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
```
- From CLAUDE_V3_BUILT.md §3.4, S-37's stored run on ds@v2, what S-14's rules changed on it, V2 beside it:
```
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
```
- From CLAUDE_V3_BUILT.md §3.4, the code that decides and the blind sitting:
```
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
```
- From CLAUDE_V3_BUILT.md §4.2, the ds@v2 kit's commands:
```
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
```
- From CLAUDE_V3_BUILT.md §3.5, S-15's sitting files and its first blind runs:
```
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
```
- From CLAUDE_V3_BUILT.md §3.4, the tokens and costs of S-04 and S-37:
```
Measured in the S-04 smoke
  (`[DOC r35]`; 4 items, one run, about the same at every effort): 7,529 tokens in (12,282 with the cover) and 149 to
  298 out per metadata call, 6,207 in and 481 to 1,243 out per page; per call $0.017 (Sonnet) and $0.034 (Opus) on
  the title page alone, $0.026 and $0.053 with the cover, $0.021 and $0.041 per page. Measured in the S-37 full run
  (`[DOC r38]`; 15 items, 3 runs, 702 calls, about the same at every effort): 7,472 to 7,552 tokens in (12,203 to
  12,343 with the cover) and 121 to 772 out per metadata call, 6,151 to 6,231 in and 182 to 1,845 out per page; per
  call $0.0169 (Sonnet) and $0.0342 (Opus) on the title page alone, $0.0265 and $0.0533 with the cover, $0.0215 and
  $0.0430 per page; the run $21.86 (Sonnet $8.56, Opus $13.30) against $23.77 expected.
```
- From CLAUDE_V3_BUILT.md §3.1, item01's spans decided again and the five full reads:
```
- Decided again on 2026-12-22 (`[DOC r53]`): item01's 5 word spans, each as before with the same value (I-58), and the full
  reads of item03's and item08's first abstract page, both confirmed. So ds@v2 stays as written. decisions.jsonl:
  78 lines, the first 64 the manifest's byte for byte; 62 units decided, none open. Each of the 5 clean pages was read in
  full against its photo (the owner, 2026-12-23, `[I-60 CLOSED]`): 5 of 18 leave, at 95%, at most 7 with an error both
  drafts share (Arabic: 4 of 8), and at most 6 of the 14 that a setup reads, 4 of which were read: enough for §3.4's
  bars, not for a difference of 0.1 point between two setups.
```
- From CLAUDE_V3_BUILT.md §3.1, ds@v2's adjudication and `write`:
```
- ds@v2's adjudication and `write`, S-12 round 3 (`[DOC r49]`; counts and ids only): the owner finished on 2026-12-22.
  decisions.jsonl holds 64 lines, 60 current: opus 28, drafts 21 (7 in bulk: year-marker 5, title-separator 2), fable 7,
  ds@v1 1, confirmed 3, typed and "not printed" 0. The 3 sample pages (4,524 characters, 641 words) hold no error both
  drafts share. At 95% that bounds the pages with a shared error to at most 10 of the 18; were errors independent, the
  rate to 0.066% of characters and 0.47% of words, but errors cluster, so the true uncertainty is wider; it says nothing
  of the metadata.
```
- From CLAUDE_V3_BUILT.md §3.1, how ds@v2.1 is made:
```
- How ds@v2.1 is made (S-15 round 2, `[DOC r57]`; evals/sitting/corrected.py): ds@v2's references with only the values that
  the owner chose otherwise, composed again by S-11's functions under
  the checks of ds@v2's own `write` (evals/ds_v2/contract.py, one code for both); new files only, the manifest last, with
  the SHA-256 of ds@v2's manifest and of the sitting's two files. A chosen title is divided by code where its parts come
  nearest to the reference's own. A chosen reading that the field contract does not hold is refused by its field's name,
  and its card can be answered again until the scoring.
```
- From CLAUDE_V3.md §3.1, the S-15 adjudication:
```
- Adjudication (pre-registered; the wider rule of Q10 (a), owner, 2026-12-24, decisions 1, 5 and 6 of `[DOC r55]`): after
  the S-15 runs and before any score is computed or shown, the owner checks against the photo, blind, every place where
  most runs of one model agree with each other but not with the reference, whatever V2 reads, and every event that alone
  could fail a setup (the S-15 spec, definition 16); corrections are released as ds@v2's next version, ds@v2.1, since S-14
  needed none (`[DOC r53]`), and every stored run is re-scored without new calls: S-15's gates, selection and tie-break
  read ds@v2.1, ds@v2's results beside them. Where the owner cannot tell at item01's 5 spans, they accept either reading
  there, for both models and V2 alike (decisions 2 and 3 of `[DOC r57]`). Done on 2026-12-26: ds@v2.1 is the dataset's
  current version (`[DOC r59]`). Built: CLAUDE_V3_BUILT §3.1.
```
- From CLAUDE_V3.md §0, CLAUDE.md §0's exception for S-01 and S-02:
```
Exception: S-01 runs on `v2` under R-01 to R-12, §4 and §6 of these docs, started with the bootstrap opener (CLAUDE_V3 §0), because the V3 docs enter the repo only in S-02. S-01 edits no file (no kickoff reconciliation, STATUS, state change or revision bump; its report is the record); S-02 writes S-01's STATUS from the facts its prompt carries and runs the reconciliation its spec defines in place of §5 item 0.
```
- From CLAUDE_V3.md §3.4, the expected cost:
```
- Expected cost (unverified token use, thinking included: about 11k in and 1.5k out per metadata call, 6k in and 3k
  out per abstract page): about $0.09 per item with claude-sonnet-5-5, $0.17 with claude-opus-5-5 (§4.15 prices); the
  S-04 and S-37 grids are costed in their spec rounds (dev budget: the plan credit, I-39). 
```
- From CLAUDE_V3.md §3.4, the decision runs:
```
- Decision runs (S-15): every remaining setup (after S-37 all 11; the metadata call sends the cover whenever the item
  has one, S-15's only variant: C1 (a) and C2 (a) of `[DOC r39]`), 3 runs on all 15 items of ds@v2 with the frozen
  prompts. Item-runs execute in a randomised interleaved order (item × setup × repeat; seed recorded).
```
- From CLAUDE_V3.md §3.4, indicative first:
```
- Indicative first: the S-04 smoke and the S-37 full run measure the D-31 grids on ds@v1, "the beginning, not the
  basis"; after each, only a setup clearly worse on every measure is dropped. They never select the model. The S-04
  `between_tools` arm sat outside the grids and does not join S-37 (AC-9 decision (b) of `[DOC r36]`).
```
- From CLAUDE_V3.md §6, the outline of S-16 (Dropped):
```
- S-16: only if no setup passes: pre-registered matrix (a tighter page crop, two-half tiling of dense abstract pages
  with both halves in the page's one call (D-13), effort), same gates [eval, live]; a prompt-text cause returns once to
  S-14; then the exit path (D-30).
```
- From CLAUDE_V3.md §7, four rows whole, as they stood at r60:
```
| I-58 | risk | M | ds@v2's references come from two Claude models, one of them Opus 5.5, an S-15 candidate (the ds@v2 method of `[DOC r41]`): a misreading both drafts share becomes the reference, which favours Opus over Sonnet in S-15 and lowers V2's bar where print is ambiguous, while §3.1's S-15 adjudication, until r55, checked only spans where every candidate and V2 agree against the reference (Q14 (a) of `[DOC r42]`, owner, 2026-11-21). Measured on S-37's stored run (`[DOC r50]`; ids and counts only): of the 24 disputed word spans the owner settled 21 for the Opus draft. item01's page, all 5 of its spans for that draft: at three places 8 of 9 Sonnet runs write a dash (as a lone tatweel) where the reference holds the Opus draft's full stop, the Fable draft a dash too, no Opus run differs: 41% of Sonnet's edits on the pages. item10's page, all 15 of its spans for that draft: all 18 runs of both models write a comma in 15 decimals, as the Fable draft does, where the reference holds the Arabic decimal separator: 35% of Sonnet's edits, 67% of Opus's | S-15's blind sitting (decisions 1, 5 and 6 of `[DOC r55]`; its spec, definition 16): every place where most runs of either model agree against the reference, whatever V2 reads; on S-37's run 7 places and item10's year, where §3.1's rule before it found none. Its report also gives the burden with the 24 spans taking either draft's reading. Of the 20 spans of these two pages, item10's 15 differ by a decimal mark only, no longer scored since @v3, and item01's 5 the owner decided again on 2026-12-22, each as before (`[DOC r53]`): they stand, and they alone make S-37's page edits 252 (Sonnet) and 56 (Opus) in place of 181 and 209. Since r56 the tie-break's third step is the lower burden by any difference, so these 5 spans can decide the pick (row 26 of the S-15 spec's deviations): the report prints the pick with either reading. At both readings the card named the model behind each choice, so the blind sitting shows them once more, unlabelled, and "cannot tell" there accepts either reading for both models and V2 (decisions 2 and 3 of `[DOC r57]`; row 27). A dash written as a lone tatweel changes no edit of that run; where the hyphen is accepted it costs its one character (decision 4 there). The five full reads bound the rate of shared errors (`[I-60 CLOSED]`). Done (2026-12-26, `[DOC r59]`): item01's 5 spans stand as before, and they no longer matter: 8 of 9 runs of either model read them so in S-15, and the pick is the same with either draft's reading. What decides now is the shape of 3 apostrophes on item05's page, which the owner confirmed as the references have it: 1 of 9 Opus runs and no Sonnet run writes it so. What stays of the risk is an error that both drafts share | — |
| I-39 | risk | M | The dev budget is the owner's plan credit: $100 per billing cycle, expiring at the cycle's end with no rollover, while the Console's spend counters reset on the 1st (UTC); a paid run that crosses the expiry or a limit stops mid-run (requests stop; nothing is charged). The current credit (the owner's Console check, 2026-11-07, `[DOC r26]`): $100.00 of $100.00 promotional credit for the API, granted 2026-11-03 and expiring 2026-12-06 (UTC). The dev-workspace key was replaced on 2026-11-08 (`[DOC r27]`): the old key (expiring 2027-01-19, `[S-03 RECORD]`) was disabled and deleted; the key created 2026-11-08 in workspace library-tool-dev expires 2026-12-31; the key in use, scoped to the same workspace, expires 2027-03-31 and passed the live check twice (the owner, 2026-12-23, `[DOC r54]`). The checks before (the owner's Console check of 2026-11-16, before the S-04 smoke, `[DOC r35]`: $99.85 of the promotional credit left, expiring 2026-12-06 UTC; spend this month $0.16 of a $90 limit that resets 2026-12-01; the S-11 smoke ran after the check of 2026-11-13, without the expiry, `[DOC r30]`; before S-37's run, the owner's check of 2026-11-16, `[DOC r38]`: about $98 of credit and workspace library-tool-dev's spend-limit headroom above $48, its figure not given; S-37's run spent $21.86 on 2026-11-17, so about $76 should remain, which the owner's next check confirms); the credit now (owner, 2026-12-22 and 2026-12-23, `[DOC r51]`, `[DOC r54]`): $100.00, expiring 2027-01-03 06:29 UTC, no payment method; S-14's one run spent $7.22 of it on 2026-12-23, so about $92.77 should remain, and about $72.77 of the workspace's $80 for December, both by calculation, which the owner's next check confirms; before S-15's run the owner's word, without figures (2026-12-24, decision 2 of `[DOC r58]`): the credit and the workspace headroom each cover $36.36; S-15's run and its second measurement then spent $19.48 on 2026-12-24 (cap $40), so about $73.29 of the credit and $53.29 of the workspace's December limit should remain, by calculation, up to $1.06 less if the 4 attempts without an answer were billed, which the owner's next check confirms; the live check of 2026-12-26 cost $0.0028 (`[DOC r60]`) | each paid run inside one cycle; the §3.4 Console check before every paid run; the evaluation (S-04, S-37) uses a later credit cycle, not the one expiring 2026-11-06 (owner, 2026-10-23; decision 19 cancelled); S-04's evaluation, which needs S-11 (I-04 answered 2026-11-07), must run before 2026-12-06 (`[DOC r26]`; the S-11 round plan, `[DOC r27]`); the owner disables and deletes the key that expires 2026-12-31, S-14's run being over, and renews the one in use before 2027-03-31 | — |
| I-22 | risk | H | Claude's abstract transcription falls below the V2 bar (dropped or rewritten lines), with no in-plan fallback; the only public number is third-party (`[S-36 FINDINGS]` F22: Opus 5.5, 10 real scans, one run), none for Sonnet 5.5; indicative on ds@v1 (S-37's full run, `[DOC r38]`; 3 runs over the 14 template-language pages of 12 items, references unproofread): every setup of both models pooled 98.7% abstract_acc@v1, its lowest page 94.6% (item08, the same 97 edits in all 18 page-runs), the longest deletion run 6 words, no page translated or summarised; item10's page flagged as a loop by a rule its own reference tripped (fixed: `[I-56 CLOSED]`); on the pages of 10, 08 and 03 the model's transcription is better than ds@v1's reference (the owner's check by eye, AC-9 of `[DOC r39]`); the same run on ds@v2 (`[DOC r52]`): pooled 99.85% to 99.98% abstract_acc@v3 per setup, the lowest page-run 98.5%, the longest deletion run 4 words, no page looped, against V2's 96.2%, still indicative (I-58); S-15's decision runs on ds@v2.1 (`[DOC r59]`): all six abstract setups pass G-A, 99.87% to 99.98% against its bar of 94.34%, the lowest page-run 96.9%, the longest deletion run 4 words, none translated, summarised or looped | S-15's gates, passed; S-30's holdout, then the D-30 exit path | — |
| I-61 | question | M | Sonnet 5.6 and Opus 5.6 came out on 2026-12-21 at the 5.5 models' prices (`[DOC r51]`), which fired D-31's trigger; S-14 and S-15 stay on the 5.5 models, on which every measurement so far was made (decision 4 (a) of `[DOC r52]`, owner, 2026-12-22). To be settled in the check's own spec: price rows; the new stop reason `schema_enforcement_failed` in the outcome classifier (§4.6); Opus 5.6's 30-day data retention; a live check; its budget and credit cycle (I-39); the metrics' next version (§3.2, the apostrophe); the evaluation's own output cap: evals/runner.py still sends 16,000 tokens, now under the app's 130 s timeout, so an answer that ran on could count as a timeout and not as the model's failure (found in `[DOC r60]`) | after S-15: a small measure step of its own, S-15's chosen setups on 5.5 against the same setups on 5.6, same items, prompts and metrics; another model id is adopted by numbers only (R-21). The owner, 2026-12-24: the winner against its 5.6 twin, not in S-15 (decision 13 of `[DOC r55]`); the winner is Opus 5.5 at effort low for both parts (D-36), so its twin is Opus 5.6 at effort low | — |
```

## [DOC r62] 2026-12-26 — S-17 round 1 of 3: the app's code reviewed against the plan; 20 findings, unchallenged; owner answers Q1 to Q3 of r61

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-17-p1-review at b453b3d (the r61 commit), equal to its origin branch,
  clean, docs at r61. `git fetch`: `origin/v3` still 75f75f5, so no merged step to record and nothing to archive.
- State changes: S-17 Planned → In progress. Next stays S-18 by the lint's rule; S-40 is taken by prompt right after S-17.
- Owner decisions (the prompt, 2026-12-26), the answers to `[DOC r61]`'s questions: Q1 (a), S-40, the 5.6 comparison, runs right
  after S-17; Q2 (a), I-64 is repaired in S-40's first round, before any call; Q3 (a), three new Opus sessions in this folder,
  with hashes proving that nothing changed. Conflicts looked for with the living docs: none (MF-49's worktree is what Q3 decides).
- How: a new session on Opus 5.6 that wrote none of the code. The scratch copy was `git archive` of b453b3d, outside the
  repository; synthetic data only; no provider call, no key, no photo opened, backend/.env not read.
- Findings, unchallenged (round 3 attacks each; the rating is a first one on AC-8's scale: H 0, M 9, L 11). None touches D-36's
  numbers as far as this round can see; round 2 counts them again.

| F | Rating | Where | What is wrong | How it is known |
|---|---|---|---|---|
| F1 | M | classify.py:145-168, adapter.py:118-121 | An answer whose body cannot be unpacked (damaged gzip) is not classified: the SDK's own error leaves the adapter without a code (R-16), the attempt gets no log line and no cost (§4.11), and the item's other calls are lost with it (K-162) | [unit] a damaged answer to the metadata call on the fake API: the service raised, 2 log lines for 3 calls, no result |
| F2 | M (S-22) | adapter.py:59-60 | A call's cost counts an attempt of unknown cost (a timeout) as 0, though the provider may bill it: S-22's budget and job ceiling would read too low. The evaluation counts such attempts at their worst (CLAUDE_V3_BUILT §3.5) | [static] |
| F3 | M (S-23) | duplicates.py:127, 143 | Python's `SequenceMatcher` ignores frequent letters in texts of 200 characters or more (autojunk): a long title with a few misread letters can fall far under 0.90, and a real duplicate gets no warning. VC-16 names the setting, not this effect | [unit] 261 of 700 synthetic titles of 200 to 330 characters with 2 to 8 letters misread fell under 0.90 through this alone (one: 0.021 against 0.967). ds@v2.1's longest title has 166 |
| F4 | M; unsure for the words | year.py:15-18 | A calendar marker that the pattern does not know is dropped without a flag: `1445H - 2024G` gives `1445H / 2024`; also the words هجري and ميلادي, a marker before the digits, a direction mark between them. §2 promises each marker as printed; Q6 of `[DOC r28]` drops other words | [unit]; no "G" in the stored dates of S-04, S-14 and S-37 (S-15's are sealed: round 2) |
| F5 | M (S-28) | flags.py:53-67 | A title or degree written without a space is not flagged as label_leak: `د.محمد`, `أ.د/محمد`, `Dr.John`, `Smith,PhD`; with the space it is. §2 promises that code flags it | [unit]; none in the stored outputs of S-04, S-14 and S-37 |
| F6 | M, unsure | flags.py `page_flags`, service.py:202-212 | A second page that prints only the keywords counts as empty, hence suspect, and the whole abstract, page 1 included, is withheld. The code follows the plan's words; the plan may not have meant this case (S-22, S-28) | [unit]; no such page in the stored outputs of S-04, S-14 and S-37 |
| F7 | M, unsure (H by the letter: it can show part of the key) | settings.py:242-251 | A key with a line break inside is accepted; each call then fails without a code or a log line, and the error's text, if logged, shows the part after the break. Only a key set in the process environment can be so, which R-11 forbids; no line of backend/.env can | [unit] with a made-up key |
| F8 | M | tests | No test notices the loss of five protections of the key: redirects refused (P11), the longer of two secrets first (P19), a logged stack redacted (P20), the key search in the live check's and the smoke's `main` (P24, P25). The code is right today | [unit] planted faults, whole suite green |
| F9 | M | tests | No test notices three faults in failure handling and records: a programming error taken for a cancel (P10), a bare connection error left without a code (P13), the first attempt's model recorded in place of the last's (P08). The code is right today | [unit] as F8 |
| F10 | L | tests | No test notices seven faults in values and images: a rank missing from the labels (P06), a language decided by the department alone (P07), 16-bit transparency (P16), a thumbnail of the uncropped photo (P17), the bottom margin (P18), presentation forms in duplicates (P21), "sent" and "failed" swapped in the CSV (P22) | [unit] as F8 |
| F11 | L | classify.py:134 | A 502 or 503 of type `overloaded_error` gets a second, paid attempt; §4.6 says 502 and 503 are not retried | [unit] |
| F12 | L | settings.py:341, 366 | backend/.env or settings.toml in UTF-16 (a Notepad choice) stops the start with a raw error, not CONFIG_INVALID (R-23); a comment after a value in .env becomes part of the value | [unit] |
| F13 | L | settings.py:40 | `provider_ca_file` in settings.toml is accepted, though that file's comment says a CA file never goes there | [unit] |
| F14 | L (S-19) | passwords.py:134-158 | A stored hash with an enormous n raises instead of failing the login; one cut to 1 byte accepts wrong passwords (6 of 2,000). Only a damaged database holds either | [unit] |
| F15 | L, unsure (S-23) | export_csv.py:87-100 | A value starting with `=`, `+`, `-` or `@` goes out as it is, and Excel reads it as a formula; V2 did the same, and R-17 wants the value unchanged | [unit] |
| F16 | L | live_check.py:177-179, smoke.py:256-258 | When a script stops on an error, the lines and the cost of the paid calls already made are thrown away (R-19) | [static] |
| F17 | L | extraction/__init__.py, schemas.py:3, images/__init__.py, scripts/__init__.py, crop.py:1 | Five comments describe an earlier state: parts still to come, drafts before v1, one script, D-33 "as proposed" | [static] |
| F18 | L | tests | Only the SDK import is guarded by a test (R-24); §4.3's other boundaries (domain imports nothing, extraction knows no HTTP or database) hold today, unguarded, and P2 adds those modules | [static] every import of libtool/ listed |
| F19 | L, unsure | duplicates.py:52, passwords.py:39, crop.py:28-35 | Tunables as constants in code, where R-23 wants typed settings; the first two came from V2 as they are | [static] |
| F20 | L, unsure | logs.py:50-55 | If writing a log line fails, Python's own handler prints the raw message and its arguments, unredacted, to stderr | [unit] with a failing stream and a made-up key |

- AC-1, coverage (283 tracked files):

| Files | Count | Read | Why |
|---|---|---|---|
| backend/libtool/ | 44 | in full | the two v0 prompts by comparison: metadata.v0-year equals v1 and abstract_page.v0 equals v1, byte for byte |
| backend/scripts/, settings.toml, .env.example, pyproject.toml, uv-bootstrap.txt, .github/workflows/ci.yml, tools/check_docs.py | 9 | in full | — |
| backend/tests/: conftest.py, integration/fake_api.py, unit/test_provider_classify.py | 3 | in full | the guard, the fake API, D-34's table |
| backend/tests/: integration/test_{extraction_service, provider_adapter, provider_faults}.py, unit/test_extraction_flags.py | 4 | in part | the cases behind a doubt |
| backend/tests/: the app's other test files and the lint's; crop_scenes.py | 34 | by test names only | the planted faults ask what they notice |
| backend/uv.lock | 1 | not at all | generated; CI checks it |
| backend/evals/, its tests and synthetic helpers, eval/ds-v2/, eval/ds-v2.1/, eval/runs/ | 188 | not at all | round 2 |

- AC-2, promise against code (files under backend/libtool/; tests without `test_`). §4.4's jobs, §4.10's sessions, requests and headers
  and §4.11's HTTP log, health and usage are P2's and not built.

| Promise | Kept by | Noticed by |
|---|---|---|
| §2 title: parts, separator, line breaks | extraction/compose.py:65-71, 98-102 | extraction_compose: the_title_composition |
| §2 year | extraction/year.py:15-40 | the_year_composition; F4 |
| §2 college and department in the template's language | compose.py:74-79 | college_and_department_take_the_template_language |
| §2 supervisors a list in order; null policy; nothing edited (R-17) | extraction/validators.py:59-113 | validators: list_entries_are_trimmed…, no_value_is_edited |
| §2 abstract and keywords joined by page | compose.py:114-143 | two_pages_join_in_page_order… |
| §2 language | extraction/language.py:85-125 | language (9 tests); the department alone: F10 |
| §2 tashkeel, tatweel | extraction/tashkeel.py:18-24, tatweel.py:19-31 | extraction_tashkeel, extraction_tatweel |
| §2 labels flagged, never removed | extraction/flags.py | label_leak_fires, flags_never_change_a_value; F5, F10 |
| §2 accepted types by content | images/sniff.py:31-53 | image_sniff, heic_named_jpg_is_read_by_content |
| §2 duplicates at 0.90 | records/duplicates.py:52, 178-194 | duplicates (25 tests); F3, F10 |
| §4.4 roles, ITEM_INCOMPLETE | extraction/service.py:255-265 | an_item_is_refused_before_any_call, a_cover_stands_in… |
| §4.4 limits before decoding, no metadata, upright | images/decode.py:66-80 | pixel_limit_refuses_before…, no_metadata_survives, exif_orientations… |
| §4.4 size, 10 MB, crop, thumbnail | images/normalize.py:155-209, sizing.py, crop.py:123-208 | image_normalize, image_sizing, image_crop; F10 |
| §4.4 calls together; outcome per component and page | service.py:173-175, 190-214 | the_calls_are_in_flight_together, a_failed_page_keeps…, a_suspect_page; F1, F6 |
| §4.5 the request | provider/contract.py:52-73 | the_whole_body_on_the_wire, provider_contract (8 tests) |
| §4.6 outcomes, two attempts, deadline | provider/classify.py:86-194, policy.py:29-37 | each_row_of_the_d34_table, provider_policy; F1, F9, F11 |
| §4.10 passwords | auth/passwords.py:52-60, 97-162 | passwords; F14 |
| §4.10 the key, names, base URL, proxy (R-11) | settings.py:178-193, 282-286, provider/client.py:91-125 | provider_settings, the_transport_is_built_from_settings_alone; F7, F8 |
| §4.11 one redacted line an attempt; cost | provider/adapter.py, pricing.py:21-44, observability/ | one_redacted_line_per_attempt…, redact, logs, provider_pricing; F2, F8, F20 |
| §4.12 codes | provider/types.py:50-66, images/errors.py:6-10, service.py:41-51 | the tests of each outcome; F1, F12 |
| R-18, R-22 (the app's side) | code composes, derives and flags; one ExtractionService | the prompts' and schemas' tests |
| R-23 | settings.py | settings, provider_settings, extraction_settings; F12, F13, F17, F19 |
| R-24; R-25 | provider/client.py alone imports the SDK | provider_imports; the rest of R-25: F18 |
| R-27 | explicit UTF-8 | conftest.py's flag, warnings as errors |
| R-31; R-32 | 396 lines at most; normalize.py:83-95 off the loop, AsyncAnthropic | none for R-31; image_timeout, the loop rule's speed test |

- AC-3: the untouched suite passed first (1,893, in the scratch copy; ruff, format and mypy clean). Then 25 planted faults, listed at
  12:26:55Z before the first ran (the list's SHA-256 92d52ca281616522…). 9 caught; 1 changes no result (P23, timing alone); 15
  missed by the whole suite, each shown by a probe or by its place in `main` to change what the code does (F8 to F10). They were
  aimed at places that looked thinly tested, so 9 of 25 is no rate for the code as a whole. The missed ones ran in 4 trees of 3 to 5
  faults each, all 1,893 tests a tree.

| P | Module | Planted fault | Result |
|---|---|---|---|
| P01 | settings | an ANTHROPIC_ name in the environment accepted | caught: settings |
| P02 | settings | any port of the API host accepted | caught: provider_settings |
| P03 | extraction | a second supervisor in the other language not flagged | caught: extraction_compose |
| P04 | extraction | pages joined without the blank line | caught: extraction_compose |
| P05 | extraction | the second form of the Hijri marker dropped | caught: extraction_tatweel |
| P06, P07 | extraction | one rank not a label; the department no help for the language | missed (F10) |
| P08 | extraction | the first attempt's model recorded | missed (F9) |
| P09 | provider | a call's cost forgets its first attempt | caught: extraction_service |
| P10, P13 | provider | a bug recorded as a cancel; a bare connection error without a code | missed (F9) |
| P11 | provider | redirects followed | missed (F8) |
| P12 | provider | base64 size counted short | caught: provider_contract |
| P14 | provider | no second attempt when it just fits | caught: provider_policy |
| P15 | settings.toml | a dark board judged as paper | caught: image_crop |
| P16, P17, P18 | images | 16-bit transparency; the thumbnail uncropped; the bottom margin from the width | missed (F10) |
| P19, P20 | observability | the shorter secret first; the stack unredacted | missed (F8) |
| P21, P22 | records | presentation forms not folded; "sent" and "failed" swapped | missed (F10) |
| P23 | auth | the hash comparison not constant-time | no result changes, no test sees it |
| P24, P25 | scripts | the key search skipped in `main` | missed (F8) |

- Also checked, clean: V2's ports (passwords, duplicates, export_csv, edit_distance, the image functions) differ from `v2-final` only as
  their headers say; 389,315 damaged image files gave no error without a code.
- AC-10: `git status --short` names the four docs alone. The hash lists before and after are equal: 423 tracked files (746d2733916f6268…)
  and 379 of eval/local/, data/ and the runs' raw/ (21a091e8c75a45a0…). The scratch copy, the faults and the probes are deleted.
- Dismissed: the price table's date of 2026-11-07 — the prices were read again before each paid run and the date kept on purpose
  (`[DOC r60]`); known already and not counted: I-22, I-23, I-28, I-50, I-58, I-62 to I-64, S-16's leftovers.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §6 row S-17, the S-40 outline; §7 owner queue, I-61, I-64; §9 S-17 (Decided, Open for
  proposal, STATUS). CLAUDE_V3_BUILT: header. This file: this entry. Current-truth updates: none; findings are not yet truth.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): docs 158 counted lines (CLAUDE.md 2, CLAUDE_V3.md 34, CLAUDE_V3_BUILT.md 2, this file 120) of the
  spec's about 200; no code, no test.
- Size at the end: CLAUDE_V3.md 134,407 bytes and 1,092 lines, over its 125 KB budget and just under its 135 KB limit;
  CLAUDE_V3_BUILT.md 38,892 bytes; CLAUDE.md 19,914 bytes; this file 7,079 lines.

## [DOC r63] 2026-12-26 — S-17 round 2 of 3: the measurement and the model decision counted again; D-36's numbers hold; 7 findings, unchallenged

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-17-p1-review at cc2fa11 (the r62 commit), equal to its origin branch,
  clean, docs at r62. `git fetch`: `origin/v3` still 75f75f5, so no merged step to record and nothing to archive. PR #35 open, a
  Draft; both CI jobs green on cc2fa11 (read with `gh`).
- State changes: none. S-17 stays In progress and Now; Next stays S-18, with S-40 taken by prompt right after S-17.
- Owner decisions (the prompt, 2026-12-26): the text of every script behind a finding or a planted fault is kept in this entry,
  so that round 3 can run it again. Conflicts looked for: none (the spec's "Evidence to show" asks for the same text).
- How: a new session on Opus 5.6 that wrote neither the code nor round 1. The scratch copy was `git archive` of cc2fa11, outside
  the repository; the runs' raw/ was read where it lies and never written; no provider call, no key, no photo opened, backend/.env
  not read. The commands `evals.decision`, `evals.sitting` and `evals.rescore` were not run.
- AC-4 [eval, no call]: PASS; the pick and every gate stand. `recount.py` was written from §3.2, §3.4 and definitions 1 to 18 of
  `[S-15 RECORD]` with the standard library alone, and frozen at 13:27:10Z (SHA-256 39ee6a1190c68fce…) before evals/ was read; the
  other scripts came after. Compared with the published files, on both datasets:

| Compared | Values | Different |
|---|---|---|
| s15-decision's scores.json: each pairing's burden, critical errors, stable items, p50, cost, result and burden by item; the pick | 1,262 | 0 |
| the same file: each gate's result and printed numbers, r55's and r19's picks, the 15 picks with an item left out | 516 | 0 |
| S-15's item-run scores, first and second run | 9,516 | 0 |
| S-37, S-14 and S-04 scored again, on ds@v2.1 and (without S-04) ds@v2 | 39,084 | 0 |
| V2's baselines on both datasets | 642 | 2: item04's longest deletion run, 8 published, 11 counted (F21); that page is broken either way |

  D-36's own numbers:

| D-36 | Published | Counted again |
|---|---|---|
| item-runs, calls, cost | 522, 564, $19.48 | 522, 564, $19.482454 (from the tokens too) |
| pairings that pass all four gates | 30 of 30 | 30 of 30; one after its second measurement (242.4 s, then 12.4 s) |
| abstract_acc@v3, the setups; V2 | 99.87% to 99.98%; 96.34% | 99.8667% to 99.9766%; 96.3352% |
| fields right, the setups; V2 | 215 or 216 of 216; 48 of 72 | the same |
| Opus low and low, characters to fix | 8 in 45 item-runs, 0.178 | 8, 0.1778 |
| Sonnet medium and high | 9, 0.200 | 9, 0.2000 |
| margin; the 15 one-model pairings | 1.0; all within it | 1.000; 15 of 15 |
| critical errors; what is left after each step | none; the third step decides | 0; 15, 15, 15, 2, 2, 1 |
| characters that are the shape of an apostrophe on one page | 15 of 17 | 15 of 17, item05 |
| the lowest pairing of both models | 0.178, none adopted | 0.1778, none adopted |
| on ds@v2; by r55's order; by r19's rule | a Sonnet pairing each | low and high; medium and low; medium and high |
| $ an item, Opus; Sonnet | 0.093; 0.047 | 0.09316; 0.04656 |
| characters in Opus's 90 metadata item-runs | 0 | 0 |
| the bars taken as floors | 94.3352%, 91.1437%, 80% | the same; 80% is the rule's floor, V2 has 66.7% |
| longest answer, behind `max_tokens` 4,000 | 1,845 tokens | 1,845; none of the 564 answers was cut |
| behind the timeout of 130 s: the proposal at 4,000 tokens, Opus | 122 s and 92 s | 122.3 s and 92.4 s |

  Each cell of CLAUDE_V3_BUILT §3.4's table of the 11 setups is the same too. The two numbers that decide nothing and are not met
  exactly are F27's.
- AC-5 [static]: PASS (`chain.py`).
  - 48 photos and 15 references of each dataset match their manifests; ds@v2.1's names ds@v2's (856e3b6d5266a0ad…); its own is
    0571f2c77b376bed…. The comparison, the drafts (15 and 15) and the instruction behind ds@v2 match its manifest; its
    decisions file does in its first 64 lines, and the 14 lines after them are S-14's reopened units (`[DOC r53]`).
  - Both runs: the sealed record equals run.json; prompts, schemas and references match, the schemas made again from the code
    (4f41161b…, 5451451f…); the order and the plan ids 98d6d73fe329 and a03893287975 made again from the seed; results.jsonl
    agrees with the record in 441 and 81 lines; the 44 photos sent are the items' own; the model asked is the model returned.
  - The decision names its two source runs, references, cards and answers by the right SHA-256. The answers were saved from
    10:32:57Z to 10:37:10Z, the scoring began at 10:47:18Z; no card names a model or a setup.
  - Each of the 15 run folders entered git in one commit and never changed.
  - The rules came first: r55, r56 and r57 were committed on 2026-12-24 at 07:34:07Z, 09:07:04Z and 13:40:41Z; GitHub's own CI
    started on r57's commit at 13:40:52Z; the paid run began at 14:05:14Z. The 18 definitions are the same text there and in
    `[S-15 RECORD]`; no file of backend/, .github/ or tools/ changed between that commit and the scoring's.
- AC-6 [static]: one path. Images, prompts, schemas, thinking, retries, checks and flags are the app's own modules and settings.
  What the evaluation or a script sends, waits for or composes otherwise:

| What | Evaluation or script | App | What it can change |
|---|---|---|---|
| output cap | 16,000 (runner.py:42, smoke.py:53) | 4,000 | known, I-64; in S-15 nothing: the longest answer has 1,845 tokens |
| attempt timeout | 280 s when S-15 ran | 130 s now, one setting for both | 3 attempts waited longer, all without an answer: the app would ask again sooner; only slow times change |
| calls side by side | one component an item-run; the item's time is the longer one | both components together | times under real load are not measured; no accuracy |
| what the clock counts | the calls alone, photos already prepared | the user also waits for upload and preparation | the published seconds are not the user's wait (R-14, S-26) |
| items at once | one | two workers planned (S-21) | times and rate limits; no accuracy |
| language of the abstract | the reference's | derived from the metadata | nothing: 270 of 270 metadata item-runs gave the reference's |
| pages sent | the template language's alone | whatever is uploaded | a page in the other language is not covered by S-15 (Q7 (a) of `[DOC r33]`) |
| a page flagged as a loop | its text is scored (definition 6) | the abstract is withheld | the burden would read too low; no page of S-15 was flagged |
| an item-run lost to the network | made once more, whole | the user asks again | the cost; none was lost in S-15 |
| an attempt without an answer | counted at its ceiling | counted as 0 | known, F2 |
| settings | a paid run also reads the environment and .env (key, base URL, proxy, CA); scoring reads settings.toml alone | both | nothing: no other setting can come from there |
| prompt version | named v1 | the default, v1, same SHA-256 | nothing |
| the smoke (smoke.py) | effort low on both models, one page, cap 16,000 | D-36's | no number of D-36 uses it |
| the live check (live_check.py) | its own request and schema through the adapter alone | the extraction service | it shows that the API answers, not that extraction works |

- Findings, unchallenged (round 3 attacks each; first ratings on AC-8's scale: H 0, M 3, L 4). None changes D-36's numbers or pick.

| F | Rating | Where | What is wrong | How it is known |
|---|---|---|---|---|
| F21 | M (S-40, S-30) | evals/scoring.py:240-273 | `longest_deletion_run` follows one of several equally good alignments, so a dropped line that repeats a word standing beside it is cut in two and reads shorter: G-A's check on 8 words in a row can stay silent. The characters are still counted right | [unit] made-up words: 10 dropped, 6 reported, no check fires. On ds@v2.1's pages, a stretch cut out at every 6th word: of 8 words 37 of 809 places unseen, of 10 words 26 of 803, of 12 words 16 of 796. V2's item04: 8 published, 11 counted. S-15: at most 4 over every best alignment, so no gate moves |
| F22 | M (S-40) | tests of evals/decision/ | No test notices four faults in the deciding rules: a pairing that passed G-L judged by the second measurement all the same (P15), a critical error beside a lost part not counted (P22), G-M's bar from V2's strict matches (P24), the margin as 5% of the higher burden (P26). The code is right today | [unit] whole suite green with all four planted; `probe_missed.py` shows that each changes a result. None could have changed S-15's |
| F23 | L | tests of evals/ | No test notices three more: either draft's reading ignored (P35), a stored run that lacks a newer field with a value (P41), an outage hiding a refused key or an empty balance on the item's other page, so the run goes on (P45). The code is right today | [unit] as F22 |
| F24 | M (S-40) | evals/named.py:87-88, costs.py:22, run.py:354 | The blind run, the $40 cap, the cap over a step's runs together and the second measurement hang on the name "S-15". The same command with `--step S-40` prints and scores each result at once, has $10 a run and no cap over its runs together, and refuses the second measurement | [static] and a dry run of both names in the scratch copy, no call |
| F25 | L | evals/run.py:259-289 | run.json lacks parts of the settings fingerprint that §3.5 and §8 promise: the timeouts, the crop and JPEG settings (the sent bytes' SHA-256 stands for these) and the base URL; nor does it name the code's commit. That S-15 ran under 280 s is known from git and the docs alone | [static] every key of the record listed |
| F26 | L | evals/runner.py:11, 45 | Two comments still say that the language and the dev set are ds@v1's; since S-14 the runs read ds@v2 or ds@v2.1 | [static] |
| F27 | L, unsure | `[DOC r59]`, "After the fact" | The redraws of items: 32% and 30% for Opus are published; drawn again independently they come to 39% and 34% (6,000 draws), and to 35% and 29% if an item drawn twice keeps its drawn runs, which the text does not say. The script is lost. The redraws of runs alone agree (59% and 39%; 60% and 40%). They decide nothing | [eval, no call] `recount4.py`, parts draw3 to draw6; at 1,500 draws chance is about 1.2 points |

- Round 1's open questions on S-15's sealed outputs (270 metadata, 294 page results): F4, 0 dates with a Latin G, the words
  hijri or miladi, or a direction mark; F5, 0 of 522 names with a rank or degree without a space; F6, 0 pages with keywords alone
  or without text.
- AC-3 [unit]: the untouched suite passed first (1,893, no skip, in five parts side by side). Then 56 planted faults, listed at
  13:41:37Z before the first ran (`faults2.py`, SHA-256 2c076655e46014b9…), each planted alone. 48 caught; 1 changes nothing (P02:
  the loader turns an empty list of supervisors into null before it is scored); 7 missed by the whole suite (F22, F23).

| Module of evals/ | Faults | Caught | Not caught |
|---|---|---|---|
| scoring, abstract_metric, item_scores | P01 to P11 | 10 | P02, no effect |
| decision/ parts, gates | P12 to P25 | 11 | P15, P22, P24 |
| decision/ choice, readings, verdict | P26 to P37 | 10 | P26, P35 |
| costs, stored, followups, runner | P38 to P46 | 7 | P41, P45 |
| report, dataset, rescore, baseline | P47 to P50 | 4 | — |
| sitting/, blind, named | P51 to P56 | 6 | — |

  Each fault met the tests nearest to its module first, and the whole suite when those missed it: P16 was caught only there, by
  test_sitting_places. The other 8 were then planted together and all 1,893 tests stayed green, so each of them is missed.
- AC-1, coverage of round 2's 188 files (round 1's are in `[DOC r62]`):

| Files | Count | Read | Why |
|---|---|---|---|
| backend/evals/ without ds_v2/: the Python files | 45 | in full | they send, score and decide |
| backend/evals/sitting/page.css | 1 | not at all | looks alone |
| backend/evals/ds_v2/ | 22 | write.py in part, 21 not at all | it has done its work (the spec): its results by hash, each whole field against its parts |
| tests and helpers of evals/ | 44 | decision_synthetic.py in full, test_eval_scoring.py in part, 42 by test names | the planted faults ask what they notice |
| eval/ds-v2/, eval/ds-v2.1/ | 31 | all by script | hashes; whole fields against parts; the two datasets differ in item10's year, page header and keywords alone |
| eval/runs/ | 45 | by script: 15 run.json; 10 of 15 scores.json value by value; s15-decision's report.md in full | the other 5 scores.json (S-04's, S-37's and S-12's own) are replaced by rescores that were compared; 14 reports not read |

  Read again for AC-6, in full: libtool/extraction/service.py, provider/contract.py, settings.toml, both scripts.
- AC-10: `git status --short` names the four docs alone. The hash lists before (13:24:07Z) and after are equal, and equal to round
  1's: 423 tracked files (746d2733916f6268…) and 379 of eval/local/, data/ and the runs' raw/ (21a091e8c75a45a0…). The scratch
  copies, the planted faults and the probes are deleted; their text is below.
- Dismissed: differences of word_recall in 68 page-runs — my script split each mark of a run of marks, §3.2 does not; item10's pages of
  S-37 read as empty — my script took the old loop flag for a failure; item13's title one character shorter than its parts — §2's
  tatweel rule; ds@v2's decisions file other than its manifest says — later lines only. Known already and not counted: I-22, I-23,
  I-28 (its numbers counted again: the same), I-50, I-58, I-62 to I-64.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §7 owner queue; §9 S-17 STATUS. CLAUDE_V3_BUILT: header. This file: this entry.
  Current-truth updates: none; findings are not yet truth.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): docs 172 counted lines (CLAUDE.md 2, CLAUDE_V3.md 15, CLAUDE_V3_BUILT.md 2, this entry's own text 153) of the
  spec's about 200, and 957 lines of scripts as text, which the owner asked for; no code, no test.
- Size at the end: CLAUDE_V3.md 135,180 bytes and 1,097 lines, over its 125 KB budget and its 135 KB limit (allowed inside a step; the next
  kickoff resolves it); CLAUDE_V3_BUILT.md 38,892 bytes; CLAUDE.md 19,914 bytes; this file 8,189 lines.
- Scripts (the owner's request). None holds a value, a name or a title of a thesis; what they print is counts, ids and hashes. To
  take them out again into a new folder, from the repository's root, each checked against its SHA-256:

```sh
python3 - <new folder> <<'PY'
import hashlib, pathlib, re, sys
text = pathlib.Path("CLAUDE_V3_HISTORY_2026Q4.md").read_text(encoding="utf-8"); text = text[text.index("## [DOC r63]"):]
for name, sha, body in re.findall(r"^- `([\w.]+)`[^\n]*?SHA-256 ([0-9a-f]{16})[^\n]*\n\n```\w+\n(.*?)^```$", text, re.M | re.S):
    data = body.encode("utf-8"); print(name, "ok" if hashlib.sha256(data).hexdigest().startswith(sha) else "DIFFERS")
    pathlib.Path(sys.argv[1], name).write_bytes(data)
PY
```

  Then: `python3 recount.py <repo root> mine.json` (first; the next four import it or read its file), `compare.py <repo root>
  mine.json`, `recount2.py <repo root> x`, `recount3.py <repo root> x`, `recount4.py <repo root> x <part>`, `chain.py <repo root>`. The
  faults and probes need the venv's Python and a `git archive HEAD` unpacked in a scratch folder; each names its usage.

- `recount.py` (AC-4: the frozen recount; 320 lines; SHA-256 39ee6a1190c68fce…)

```python
"""S-17 round 2, AC-4: D-36 counted again from the raw outputs. Stdlib only, nothing of the repository imported.
Written from CLAUDE_V3 3.2/3.4 and [S-15 RECORD]'s definitions before evals/ was read. Prints numbers and ids only."""
import base64, collections, itertools, json, math, pathlib, random, re, statistics, sys, unicodedata, zlib
from fractions import Fraction as F
ROOT = pathlib.Path(sys.argv[1]); EV = ROOT / 'eval'; RUN1 = 's15-named-20261224T140514Z'; RUN2 = 's15-second-20261224T153135Z'
ITEMS = [f'item{i:02d}' for i in range(1, 16)]
def load(p): return json.loads(pathlib.Path(p).read_text(encoding='utf-8'))
def lines(p):
    out = []
    for ln in pathlib.Path(p).read_text(encoding='utf-8').split('\n'):
        if ln.strip():
            v = json.loads(ln)
            out.append(json.loads(zlib.decompress(base64.b64decode(v))) if isinstance(v, str) else v)
    return out
# ---- text rules (3.2)
ALEF = '\u0627'; HM = {'\u0653', '\u0654', '\u0655'}
def is_mark(c): return c in '.,;:?!\u060c\u061b\u061f"\'' or unicodedata.category(c) in ('Pi', 'Pf', 'Ps', 'Pe')
def drop_marks(s):
    out = []; base = ''
    for c in unicodedata.normalize('NFD', s):
        if unicodedata.combining(c) or unicodedata.category(c) in ('Mn', 'Me'):
            if c in HM and base != ALEF: out.append(c)
            continue
        base = c; out.append(c)
    return unicodedata.normalize('NFC', ''.join(out))
def ws(s): return ' '.join(s.split())
def L1(s): return ws(drop_marks(s or ''))
def punct(s):
    out = []
    for i, c in enumerate(s):
        if c == ' ' and ((i and is_mark(s[i-1])) or (i+1 < len(s) and is_mark(s[i+1]))): continue
        out.append(c)
    return ''.join(out)
def dec(s): return re.sub(r'(?<=\d)[,\u060c\u066b](?=\d)', ',', s)
def fkey(s): return dec(punct(L1(s)))                       # fields: strict and burden
def L2(s): return s.replace('\u0649', '\u064a').replace('\u0629', '\u0647')
def pkey(s): return dec(punct(L2(L1(s))))                   # whole pages
def raw_key(s):                                             # burden "without L1": only tashkeel ignored
    return re.sub('[\u064b-\u0652\u0670]', '', s or '')
def lenient(s, dash_is_space=True):
    s = L1(s).replace('\u0640', ''); out = []
    for c in s:
        cat = unicodedata.category(c)
        if cat == 'Nd': out.append(str(unicodedata.digit(c)))
        elif cat == 'Pd' or c == '\u2212': out.append(' ' if dash_is_space else '-')
        elif cat[0] == 'P': out.append(' ')
        else: out.append(c)
    return ws(''.join(out).casefold())
def words(key):
    return [w for chunk in key.split() for w in re.findall(MARKRX, chunk)]
MARKSET = ''.join(re.escape(chr(i)) for i in range(0x110000) if is_mark(chr(i)))
MARKRX = f'[^{MARKSET}]*[{MARKSET}]|[^{MARKSET}]+'
# ---- distances
def lev(a, b):                                              # Myers' bit vectors on Python's integers
    if a == b: return 0
    if not a or not b: return len(a) + len(b)
    m = len(a); full = (1 << m) - 1; top = 1 << (m-1); peq = {}
    for i, c in enumerate(a): peq[c] = peq.get(c, 0) | (1 << i)
    pv, mv, d = full, 0, m
    for c in b:
        eq = peq.get(c, 0); xv = eq | mv; xh = (((eq & pv) + pv) ^ pv) | eq
        ph = mv | (~(xh | pv) & full); mh = pv & xh
        if ph & top: d += 1
        elif mh & top: d -= 1
        ph = ((ph << 1) | 1) & full; mh = (mh << 1) & full
        pv = mh | (~(xv | ph) & full); mv = ph & xv
    return d
def lev_plain(a, b):
    p = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        q = [i]
        for j, y in enumerate(b, 1): q.append(min(p[j]+1, q[-1]+1, p[j-1]+(x != y)))
        p = q
    return p[-1]
def deletion_run(ref, out):
    """(least, most) longest run of deleted reference words over all optimal alignments' own longest runs: 'most' only
    is needed for the gate; computed with DP over states (longest current run of deletions)."""
    n, m = len(ref), len(out); D = [[0]*(m+1) for _ in range(n+1)]
    for i in range(n+1): D[i][0] = i
    for j in range(m+1): D[0][j] = j
    for i in range(1, n+1):
        for j in range(1, m+1):
            D[i][j] = min(D[i-1][j]+1, D[i][j-1]+1, D[i-1][j-1]+(ref[i-1] != out[j-1]))
    # longest run of vertical moves that lies on some optimal path
    B = [[0]*(m+1) for _ in range(n+1)]                     # distance from (i,j) to the end
    for i in range(n, -1, -1):
        for j in range(m, -1, -1):
            if i == n: B[i][j] = m-j; continue
            if j == m: B[i][j] = n-i; continue
            B[i][j] = min(B[i+1][j]+1, B[i][j+1]+1, B[i+1][j+1]+(ref[i] != out[j]))
    best = 0
    for j in range(m+1):
        run = 0
        for i in range(1, n+1):
            on = D[i-1][j] + 1 + B[i][j] == D[n][m]
            run = run+1 if on else 0; best = max(best, run)
    return best
def loops(ws_):
    n = len(ws_)
    for p in range(1, n//3+1):
        run = 0
        for i in range(n-p):
            run = run+1 if ws_[i] == ws_[i+p] else 0
            if run >= 2*p and ((run // p)+1)*p >= 24: return True
    return False
def script(s):
    ar = sum(1 for c in s if c.isalpha() and 'ARABIC' in unicodedata.name(c, '')); la = sum(1 for c in s if c.isalpha() and 'LATIN' in unicodedata.name(c, ''))
    return None if ar == la else ('arabic' if ar > la else 'english')
random.seed(7)
for _ in range(300):
    a = ''.join(random.choice('abcd') for _ in range(random.randrange(0, 40))); b = ''.join(random.choice('abcd') for _ in range(random.randrange(0, 40)))
    assert lev(a, b) == lev_plain(a, b)
assert deletion_run('a b c d e'.split(), 'a e'.split()) == 3 and loops(('x y z ' * 8).split()) and not loops(('x y z ' * 7).split())
# ---- data
META = ['title', 'author', 'supervisors', 'year', 'college', 'department']; ALL8 = META + ['abstract', 'keywords']
def join(v): return None if v is None or v == [] else ('\n'.join(v) if isinstance(v, list) else v)
class Ref:
    def __init__(s, ds):
        s.name = ds; s.doc = {i: load(EV / f'ds-{ds}' / i / 'expected.json') for i in ITEMS}
        s.pages = {i: sorted((p for p in s.doc[i]['abstract_pages']), key=lambda p: p['index']) for i in ITEMS}
        s.tpl = {i: [p for p in s.pages[i] if p['lang'] == s.doc[i]['language']] for i in ITEMS}
        s.field = {i: {f: join(s.doc[i][f]) for f in ALL8} for i in ITEMS}
        for i in ITEMS: s.field[i] = {f: (v if v else None) for f, v in s.field[i].items()}
def whole(p): return '\n'.join(x for x in (p.get('header'), p.get('text'), p.get('keywords')) if x)
V2ITEMS = [i for i in ITEMS if i not in ('item03', 'item07', 'item12')]
PRICE = {'claude-sonnet-5-5': (2, 10), 'claude-opus-5-5': (4, 20)}
def runs_of(name):
    out = {}
    for r in lines(EV / 'runs' / name / 'raw' / 'results.jsonl'):
        s = r['setup'].replace(' v1', ''); out.setdefault(s, {})[(r['item'], r['repeat'])] = r
    return out
def calls(r):
    x = r['result']
    return ([x['metadata']['call']] if x['metadata'] else []) + [p['call'] for p in (x['abstract'] or {}).get('pages', [])]
def token_cost(r):                                          # micro-dollars, from the tokens the API reported
    t = F(0)
    for c in calls(r):
        for a in c['attempts']:
            if a['usage']:
                i, o = PRICE[c['model']]; t += a['usage']['input_tokens']*i + a['usage']['output_tokens']*o
    return t
def out_fields(r):
    x = r['result']; d = {}
    if x['metadata']:
        ok = x['metadata']['outcome'] == 'ok'; m = x['metadata']['result'] if ok else {}
        for f in META: d[f] = join(m.get(f)) or None
    if x['abstract']:
        ps = sorted(x['abstract']['pages'], key=lambda p: p['index']); ok = all(p['outcome'] == 'ok' for p in ps)
        d['abstract'] = ('\n\n'.join(p['page']['text'] for p in ps if p['page']['text']) or None) if ok else None
        d['keywords'] = ('\n\n'.join(p['page']['keywords'] for p in ps if p['page']['keywords']) or None) if ok else None
    return d
def failed(r):
    x = r['result']; bad = []
    if x['metadata'] and x['metadata']['outcome'] != 'ok': bad.append(('metadata', x['metadata']['code']))
    for p in (x['abstract'] or {}).get('pages', []):
        if p['outcome'] != 'ok': bad.append(('page', p['code']))
    return bad
def nums(s): return [''.join(str(unicodedata.digit(c)) for c in y) for y in re.findall(r'(?<!\d)\d{4}(?!\d)', s or '')]
RANKS = [L1(w) for w in ('الدكتور','الدكتورة','الأستاذ','الاستاذ','البروفيسور','سعادة','الطالب','الطالبة','الباحث','الباحثة','إعداد','اعداد','إشراف','اشراف','المشرف','تأليف','المؤلف','أ.د','ا.د','د','أ','م','أد','Dr','Prof','Professor','PhD','Ph','MSc','Mr','Mrs','Ms','By','Supervisor','Supervised','Student','Author','Researcher')]
def label_in_name(v):
    if not v: return False
    toks = {t.casefold() for t in re.split(r'[\s./,:()\-]+', L1(v)) if t}
    return bool(toks & {r.casefold() for r in RANKS if '.' not in r})
LABELS = [L1(w).casefold() for w in ('المستخلص','الملخص','ملخص','مستخلص','الكلمات المفتاحية','كلمات مفتاحية','الكلمات الدالة','Abstract','Keywords','Key words')]
def label_at_start(v): return bool(v) and any(L1(v).casefold().startswith(x) for x in LABELS)
def score(runs, ref, sub=None):
    """per setup and (item, run): what the definitions need. sub = {item: [alternative template pages]} accepts the nearest."""
    S = {}
    for s, rr in runs.items():
        T = S[s] = {}
        for (it, k), r in rr.items():
            o = out_fields(r); e = ref.field[it]; q = T[(it, k)] = {'sec': r['seconds'], 'cost': token_cost(r), 'fail': failed(r)}
            q['key'] = {f: fkey(v) for f, v in o.items()}
            alts = [e] + ([{**e, 'abstract': a} for a in sub[it]] if sub and it in sub else [])
            q['ed'] = {f: min(lev(fkey(a[f]), fkey(v)) for a in alts) for f, v in o.items()}
            q['ed_raw'] = {f: lev(raw_key(e[f]), raw_key(v)) for f, v in o.items()}
            q['strict'] = {f: fkey(e[f]) == fkey(v) for f, v in o.items()}
            q['len'] = {f: lenient(e[f]) == lenient(v) for f, v in o.items()}
            q['len2'] = {f: lenient(e[f], False) == lenient(v, False) for f, v in o.items()}
            q['invented'] = [f for f, v in o.items() if e[f] is None and v]
            q['wrongyear'] = 'year' in o and bool(nums(e['year'])) and bool(nums(o['year'])) and nums(e['year']) != nums(o['year'])
            stored = [f for c in ('metadata', 'abstract') if r['result'][c] for f in ((r['result'][c]['result'] or {}).get('flags') or [])]
            stored += [f for p in (r['result']['abstract'] or {}).get('pages', []) for f in p['flags']]
            q['flags'] = [f if isinstance(f, str) else (f.get('name') or f.get('flag') or f.get('kind') or json.dumps(sorted(f))) for f in stored]
            q['label_mine'] = [f for f in ('author', 'supervisors') if f in o and any(label_in_name(x) for x in (o[f] or '').split('\n'))] + [f for f in ('abstract', 'keywords') if f in o and label_at_start(o[f])]
            if r['result']['metadata']:
                m = r['result']['metadata']; q['lang_ok'] = bool(m['result']) and m['result']['language'] == ref.doc[it]['language']; q['parts'] = m['parts']
            if r['result']['abstract']:
                q['pages'] = []
                ps = sorted(r['result']['abstract']['pages'], key=lambda p: p['index']); tp = ref.tpl[it]
                assert len(ps) == len(tp), (s, it, len(ps), len(tp))
                for n, (p, t) in enumerate(zip(ps, tp)):
                    a, b = pkey(whole(t)), pkey(whole(p['page'] or {})); wa, wb = words(a), words(b)
                    ed = lev(a, b)
                    if sub and it in sub: ed = min([ed] + [lev(pkey(whole({**t, 'text': x})), b) for x in sub[it]])
                    miss = collections.Counter(wa) - collections.Counter(wb)
                    q['pages'].append({'id': f'{it}/{t["photo"]}', 'ar': t['lang'] == 'arabic', 'ed': ed, 'n': len(a),
                        'empty': not b, 'del': deletion_run(wa, wb) if ed else 0, 'recall': 1 - sum(miss.values())/max(1, len(wa)),
                        'loop': loops(b.split()) or 'abstract_repetition' in p['flags'], 'transl': bool(b) and script(whole(p['page'])) != script(whole(t)), 'short': bool(b) and len(b)*2 < len(a)})
    return S
# ---- V2's bars (3.3, definitions 7 and 9)
def v2(ref):
    pages = {}; meta = {}; f_l = collections.Counter(); f_s = collections.Counter(); per = collections.Counter(); burden = 0; wy = 0; inv = 0
    for i in ITEMS:
        d = load(EV / i / 'actual' / 'ocr.json'); res = d.get('result') or {}
        ps = [p for p in re.split(r'\n\s*\n', res.get('abstract') or '') if p.strip()]
        if ps and len(ps) == len(ref.pages[i]):
            for p, t in zip(ps, ref.pages[i]):
                a, b = pkey(whole(t)), pkey(p); pages[f'{i}/{t["photo"]}'] = (lev(a, b), len(a), t['lang'] == 'arabic', t['lang'] == ref.doc[i]['language'], deletion_run(words(a), words(b)))
        elif ref.pages[i]: print('  V2: no page scored for', i, len(ps), 'of', len(ref.pages[i]))
        if i in V2ITEMS:
            got = {**{f: res.get(f) for f in META}, 'supervisors': res.get('supervisor')}
            for f in META:
                v = got[f]; v = str(v) if v not in (None, '') else None; e = ref.field[i][f]
                f_l[f] += lenient(e) == lenient(v); f_s[f] += fkey(e) == fkey(v); burden += lev(fkey(e), fkey(v))
                if e is None and v: inv += 1
                if f == 'year' and nums(e) and nums(v) and nums(e) != nums(v): wy += 1
            per['language'] += res.get('language') == ref.doc[i]['language']
    def acc(sel): e = sum(x[0] for x in sel); n = sum(x[1] for x in sel); return e, n, F(n-e, n)
    P = list(pages.values()); both = {k: v for k, v in pages.items() if v[3]}
    return {'all17': acc(P), 'ar8': acc([x for x in P if x[2]]), 'both13': acc(list(both.values())), 'both_ar6': acc([x for x in both.values() if x[2]]),
            'n17': len(P), 'n_both': len(both), 'pages': set(both), 'broken_both': [k for k, v in both.items() if v[4] >= 8 or v[0]*2 > v[1]], 'worst_del': max((v[4], k) for k, v in pages.items()),
            'len': f_l, 'strict': f_s, 'language': per['language'], 'burden': burden, 'wrongyear': wy, 'invented': inv}
# ---- gates and choice
EFF = {'low': 0, 'medium': 1, 'high': 2}
def pct(v, q): v = sorted(v); x = (len(v)-1)*q; lo = math.floor(x); hi = math.ceil(x); return v[lo] + (v[hi]-v[lo])*(x-lo)
class Pair:
    def __init__(s, m, a, SM, SA, bars, items=ITEMS, r19=False):
        s.m, s.a = m, a; s.name = f'{m} + {a}'; ks = sorted({k for _, k in SM}); s.ks = ks; ka = sorted({k for _, k in SA}); kmap = dict(zip(ks, ka))
        s.one = m.split()[1] == a.split()[1]; s.t = []; s.c = []; s.item = {}; s.crit = 0; s.stable = 0; s.fail = 0; s.wy = 0; s.inv = 0; s.label = 0; lens = 0; s.len_n = 0
        for i in items:
            tot = []; keys = []
            for k in ks:
                x = SM[(i, k)]; y = SA.get((i, kmap[k])); both = [z for z in (x, y) if z]
                s.t.append(max(z['sec'] for z in both)); s.c.append(sum(z['cost'] for z in both)); tot.append(sum(sum(z['ed'].values()) for z in both))
                keys.append(tuple(sorted((f, v) for z in both for f, v in z['key'].items()))); s.fail += any(z['fail'] for z in both)
                w = x['wrongyear']; n = any(z['invented'] for z in both); l = any('label_leak' in z['flags'] or z['label_mine'] for z in both); s.wy += w; s.inv += n; s.label += l; s.crit += bool(w or n or l)
                if i in V2ITEMS: lens += sum(x['len'][f] for f in META); s.len_n += 6
            s.item[i] = F(sum(tot), len(tot)); s.stable += len(set(keys)) == 1
        s.lens = lens; s.burden = sum(s.item.values())/len(items); s.total = sum(s.item.values())*len(ks); s.p95 = pct(s.t, .95); s.p50 = pct(s.t, .5); s.cost = sum(s.c)/len(s.c)
        pg = [(p, k) for (i, k), q in SA.items() if i in items for p in q['pages']]; inb = [p for p, _ in pg if p['id'] in bars['pages']]
        s.ed = sum(p['ed'] for p in inb); s.n = sum(p['n'] for p in inb); s.ed_ar = sum(p['ed'] for p in inb if p['ar']); s.n_ar = sum(p['n'] for p in inb if p['ar'])
        s.never = sum(p['loop'] or p['transl'] or p['short'] for p, _ in pg); br = [p['id'] for p, _ in pg if p['empty'] or p['ed']*2 > p['n'] or p['del'] >= 8]; s.broken = len(br); s.twice = len(br) != len(set(br))
        A, AR = (bars['all17'][2], bars['ar8'][2]) if r19 else (bars['both13'][2], bars['both_ar6'][2])
        bm = F(sum(bars['len'].values()), 72)
        s.ga = F(s.n-s.ed, s.n) >= max(F(92, 100), A-F(2, 100)) and F(s.n_ar-s.ed_ar, s.n_ar) >= AR-F(2, 100) and not s.never and s.broken <= 3 and not s.twice
        s.gm = F(s.lens, s.len_n) >= max(F(8, 10), bm) and s.wy <= 1 and s.inv <= 1; s.gr = s.fail <= 1; s.gl = s.p95 <= 120
def margin(p, q, floor=1, ddof=1):
    d = [float(p.item[i]-q.item[i]) for i in p.item]; mu = sum(d)/len(d); sd = math.sqrt(sum((x-mu)**2 for x in d)/(len(d)-ddof))
    return max(2*sd/math.sqrt(len(d)), .05*float(min(p.burden, q.burden)), floor)
def choose(c, steps, floor=1, log=None, ddof=1):
    if not c: return None
    lo = min(p.burden for p in c); best = [p for p in c if p.burden == lo]
    left = [p for p in c if any(float(p.burden-b.burden) <= margin(p, b, floor, ddof) for b in best)]
    if log is not None: log.append(('margin', len(left)))
    for name, key, gap in steps:
        b = min(key(p) for p in left); left = [p for p in left if (key(p)-b < gap if gap else key(p) == b)]
        if log is not None: log.append((name, len(left)))
    return left[0] if len(left) == 1 else None
eff = lambda c: lambda p: EFF[(p.m if c == 'm' else p.a).split()[2]]
CRIT = lambda g: ('critical', lambda p: p.crit, g); STAB = lambda g: ('stable', lambda p: -p.stable, g); BUR = ('burden', lambda p: p.burden, 0); FAST = lambda g: ('speed', lambda p: p.p50, g); COST = ('cost', lambda p: p.cost, 0)
RULE = [CRIT(2), STAB(4), BUR, FAST(1), COST, ('effort m', eff('m'), 0), ('effort a', eff('a'), 0)]
R55 = [CRIT(2), STAB(4), FAST(1), COST, BUR, ('effort m', eff('m'), 0), ('effort a', eff('a'), 0)]
R19 = [CRIT(0), STAB(0), FAST(0), ('one model', lambda p: not p.one, 0), COST]
def with_split(P, steps, floor, log=None):
    ones = [p for p in P if p.one]; pick = choose(ones, steps, floor, log)
    if not ones: return choose(P, steps, floor, log), []
    lo = min(p.burden for p in ones); best = [p for p in ones if p.burden == lo]
    ad = [p for p in P if not p.one and all(float(b.burden-p.burden) > margin(p, b, floor) for b in best)]
    return (choose(ad, steps, floor) if ad else pick), ad
def r19_pick(P, log=None):
    P = [p for p in P if p.a.split()[2] != 'low']; pick = choose(P, R19, 0, log)
    if pick is not None and not pick.one:
        ones = [p for p in P if p.one]; lo = min(p.burden for p in ones); b = [p for p in ones if p.burden == lo]
        if not all(float(x.burden-pick.burden) > margin(pick, x, 0) for x in b): pick = choose(ones, R19, 0)
    return pick
def pairs(S, S2, bars, items=ITEMS, r19=False):
    ms = sorted(s for s in S if s.startswith('meta')); ab = sorted(s for s in S if s.startswith('abs')); out = []
    for m in ms:
        for a in ab:
            p = Pair(m, a, S[m], S[a], bars, items, r19); p.first = (p.gr, p.gl); p.second = None
            if (not p.gr or not p.gl) and S2 is not None:
                again = lambda s: any(q['fail'] or q['sec'] > 120 for q in S[s].values()); p.need = [s for s in (m, a) if again(s)]
                q = Pair(m, a, S2.get(m, S[m]) if m in p.need else S[m], S2.get(a, S[a]) if a in p.need else S[a], bars, items, r19); p.second = q; p.gr, p.gl = p.gr or q.gr, p.gl or q.gl
            p.ok = p.gr and p.ga and p.gm and p.gl; out.append(p)
    return out
if __name__ == '__main__':
    R1, R2 = runs_of(RUN1), runs_of(RUN2); res = {}
    for ds in ('v2.1', 'v2'):
        print(f'\n===== ds@{ds}'); ref = Ref(ds); bars = v2(ref)
        for k in ('all17', 'ar8', 'both13', 'both_ar6'): e, n, a = bars[k]; print(f'V2 {k}: {e} / {n} = {float(a)*100:.4f}%  bar {float(a)*100-2:.4f}%')
        e, n, a = bars['both13']; print('most edits in 3 runs', math.floor(3*n*(1-(a-F(2, 100)))), 'of', 3*n, '| Arabic', math.floor(3*bars['both_ar6'][1]*(1-(bars['both_ar6'][2]-F(2, 100)))), 'of', 3*bars['both_ar6'][1])
        print('V2 lenient', sum(bars['len'].values()), dict(bars['len']), 'strict', sum(bars['strict'].values()), dict(bars['strict']), 'language', bars['language'], 'burden', bars['burden'], 'wrong years', bars['wrongyear'], 'invented', bars['invented'], 'broken of 13:', len(bars['broken_both']), 'worst deletion', bars['worst_del'], 'pages', bars['n17'], bars['n_both'])
        S1, S2 = score(R1, ref), score(R2, ref)
        for tag, S in (('first', S1), ('second', S2)):
            for s in sorted(S):
                q = list(S[s].values()); ed = sum(sum(x['ed'].values()) for x in q); sec = [x['sec'] for x in q]; line = f'{tag} {s}: n={len(q)} failed={sum(bool(x["fail"]) for x in q)} p95={pct(sec,.95):.1f} max={max(sec):.1f} chars={ed} raw={sum(sum(x["ed_raw"].values()) for x in q)} ${float(sum(x["cost"] for x in q)/len(q))/1e6:.4f}'
                if s.startswith('meta'):
                    v = [x for (i, _), x in S[s].items() if i in V2ITEMS]; line += f' lenient={sum(x["len"][f] for x in v for f in META)}/{len(v)*6} (dash kept {sum(x["len2"][f] for x in v for f in META)}) strict={sum(x["strict"][f] for x in v for f in META)} all15={sum(x["len"][f] for x in q for f in META)}/{len(q)*6} strict {sum(x["strict"][f] for x in q for f in META)} wrongyear={sum(x["wrongyear"] for x in q)} lang={sum(x["lang_ok"] for x in q)}'
                else:
                    pg = [p for x in q for p in x['pages']]; b = [p for p in pg if p['id'] in bars['pages']]; ar = [p for p in b if p['ar']]; acc = lambda z: 100*(1-sum(p['ed'] for p in z)/sum(p['n'] for p in z))
                    line += f' acc13={acc(b):.4f} ar={acc(ar):.4f} all14={acc(pg):.4f} pages={len(pg)} worst={min(100*(1-p["ed"]/p["n"]) for p in pg):.2f} maxdel={max(p["del"] for p in pg)} broken={sum(p["empty"] or p["ed"]*2 > p["n"] or p["del"] >= 8 for p in pg)} never={sum(p["loop"] or p["transl"] or p["short"] for p in pg)} pageedits={sum(p["ed"] for p in pg)} recall={100*sum(p["recall"] for p in pg)/len(pg):.2f}'
                print(line, 'invented', sum(bool(x['invented']) for x in q), 'labels', sum(bool(x['label_mine']) for x in q), 'flags', dict(collections.Counter(f for x in q for f in x['flags'])))
        P = pairs(S1, S2, bars); P19 = pairs(S1, S2, bars, r19=True); log = []; pick, ad = with_split([p for p in P if p.ok], RULE, 1, log)
        print('pass', sum(p.ok for p in P), 'of', len(P), '| one-model passing', sum(p.ok and p.one for p in P), '| second measurement:', [(p.name, p.first, round(p.p95, 1), p.need, round(p.second.p95, 1)) for p in P if p.second])
        for p in sorted(P, key=lambda p: (not p.one, p.burden)): print(f'  {p.name:42s} one={p.one:d} ok={p.ok:d} total={int(p.total)} burden={float(p.burden):.4f} margin_to_best={max(margin(p, b) for b in P if b.one and b.burden == min(x.burden for x in P if x.one)):.3f} crit={p.crit} stable={p.stable} p50={p.p50:.2f} p95={p.p95:.1f} cost={float(p.cost)/1e6:.5f} acc={100*(1-p.ed/p.n):.4f} ar={100*(1-p.ed_ar/p.n_ar):.4f} len={p.lens}/{p.len_n}')
        print('PICK', pick and pick.name, log, 'mixed adopted', [p.name for p in ad], '| lowest mixed', float(min(p.burden for p in P if not p.one)))
        l55 = []; p55, _ = with_split([p for p in P if p.ok], R55, 1, l55); l19 = []; p19 = r19_pick([p for p in P19 if p.ok], l19); print('r55', p55 and p55.name, l55, '| r19', p19 and p19.name, l19)
        out = {}
        for i in ITEMS:
            Q = pairs(S1, S2, bars, [x for x in ITEMS if x != i]) ; okn = {p.name for p in P if p.ok}; out[i] = with_split([q for q in Q if q.name in okn], RULE, 1)[0]
        print('left out:', {i: (p.name if p else None) for i, p in out.items() if not p or p.name != pick.name}, 'same', sum(bool(p) and p.name == pick.name for p in out.values()))
        sd0 = max(margin(p, q, 0, 1) for p in P for q in P if p is not q); print('largest 2SE-or-5% margin of any two pairings', round(sd0, 3), '| among one-model', round(max(margin(p, q, 0) for p in P for q in P if p.one and q.one and p is not q), 3))
        res[ds] = {'pairs': {p.name: {'ok': p.ok, 'burden': str(p.burden), 'item': {i: str(v) for i, v in p.item.items()}, 'crit': p.crit, 'stable': p.stable, 'p50': p.p50, 'p95': p.p95, 'cost': str(p.cost), 'ed': p.ed, 'n': p.n, 'ed_ar': p.ed_ar, 'n_ar': p.n_ar, 'len': p.lens, 'broken': p.broken, 'fail': p.fail, 'gates': [p.gr, p.ga, p.gm, p.gl]} for p in P}, 'pick': pick and pick.name,
                   'runs': {f'{s}|{i}|{k}': {'ed': q['ed'], 'pages': [[p['id'], p['ed'], p['n'], p['del'], round(p['recall'], 6)] for p in q.get('pages', [])], 'len': q['len'], 'strict': q['strict'], 'sec': q['sec'], 'cost': str(q['cost'])} for tag in (S1, S2) for s, T in tag.items() for (i, k), q in T.items()}}
    subs = {'item01', 'item02', 'item03', 'item04', 'item07', 'item10', 'item13', 'item14', 'item15'}; S1 = score(R1, Ref('v2.1')); ref = Ref('v2.1')
    print('\nitems with a printed subtitle', sorted(i for i in ITEMS if ref.doc[i]['title_subtitle']), sorted(subs))
    for s in sorted(S1):
        if s.startswith('meta'): print('title_parts', s, sum(1 for (i, k), q in S1[s].items() if i in subs and fkey(ref.doc[i]['title_subtitle']) in fkey(q['parts']['title_main'])), 'of', sum(1 for (i, k) in S1[s] if i in subs))
    pathlib.Path(sys.argv[2]).write_text(json.dumps(res, ensure_ascii=False), encoding='utf-8')
```

- `compare.py` (AC-4: against the published decision; 20 lines; SHA-256 ebeae948470b4ee8…)

```python
"""AC-4: s15-decision's scores.json against recount.py's mine.json. usage: compare.py <repo root> <mine.json>"""
import json,sys,collections
from fractions import Fraction as F
R=sys.argv[1]+'/eval/runs/'; mine=json.load(open(sys.argv[2],encoding='utf-8')); D=R+'s15-decision-20261226T104718Z/'
pub=json.load(open(D+'scores.json',encoding='utf-8')); pub=pub if isinstance(pub,list) else [pub]
n=bad=0; worst=collections.Counter()
def eq(what,a,b,tol=0):
    global n,bad; n+=1; d=abs(a-b) if not isinstance(a,(str,bool,list)) else (0 if a==b else 1)
    if d>tol: bad+=1; print('DIFF',what,a,b)
for block in (pub[0] if isinstance(pub[0],list) else pub):
    ds=block['dataset'].replace('ds@',''); M=mine[ds]; strip=lambda s:s.replace(' v1','')
    print(ds,'example items row',block['pairings'][0]['items']['item05'],'| pick',[strip(x) for x in block['picks']['pick']],M['pick'])
    eq('pick',[strip(x) for x in block['picks']['pick']],[M['pick']])
    for p in block['pairings']:
        name=strip(p['pairing']); q=M['pairs'][name]
        eq(name+' burden',p['burden'],float(F(q['burden'])),1e-9); eq(name+' crit',p['critical'],q['crit']); eq(name+' stable',p['stable'],q['stable']); eq(name+' p50',p['p50_s'],q['p50'],1e-6); eq(name+' cost',p['cost_micro_usd'],float(F(q['cost'])),1e-3); eq(name+' passes',p['passes'],q['ok'])
        for g,(a,b) in p['gates'].items():
            pass
        for i,v in p['items'].items(): eq(f'{name} {i} burden',v[0],float(F(q['item'][i])),1e-9)
print('decision file: values compared',n,'different',bad)
```

- `recount2.py` (AC-4: item-run scores, either draft's reading, apostrophes, item10's corrections one at a time; 71 lines; SHA-256 73ee42a75beda839…)

```python
"""AC-4, the second part: item-run scores and the claims around D-36. Uses recount.py's functions; prints numbers and ids only."""
import sys, json, collections, itertools, difflib, random, re
from fractions import Fraction as F
import recount as r
R = r.EV / 'runs'; R1, R2 = r.runs_of(r.RUN1), r.runs_of(r.RUN2); V21, V2 = r.Ref('v2.1'), r.Ref('v2')
r.raw_key = lambda s: r.dec(r.punct(' '.join(re.sub('[\u064b-\u0652\u0670]', '', s or '').split())))
S21, S2 = r.score(R1, V21), r.score(R1, V2); S2b = r.score(R2, V2)
# A. item-run scores as published (ds@v2)
n = bad = 0; diffs = collections.Counter()
for run, S in ((r.RUN1, S2), (r.RUN2, S2b)):
    for e in r.load(R/run/'scores.json'):
        q = S[e['setup'].replace(' v1', '')][(e['item'], e['repeat'])]
        chk = [('burden', e['burden'], sum(q['ed'].values())), ('burden_plain', e['burden_plain'], sum(q['ed_raw'].values())), ('seconds', round(e['seconds'], 3), round(q['sec'], 3)), ('cost', e['cost_micro_usd'], int(q['cost']+F(1, 2))), ('wrong_year', e['wrong_year'], q['wrongyear']), ('labels', bool(e['labels']), bool(q['label_mine']))]
        for f in e['fields']:
            if f['field'] in r.META: chk += [('strict', f['strict'], q['strict'][f['field']]), ('lenient', f['lenient'], q['len'][f['field']]), ('field edits', f['edits'], q['ed'][f['field']]), ('invented', f['invented'], f['field'] in q['invented'])]
        for p, m in zip(e['pages'], q.get('pages', [])): chk += [('page edits', p['edits'], m['ed']), ('page chars', p['reference_chars'], m['n']), ('deletion_run', p['deletion_run'], m['del']), ('word_recall', round(p['word_recall'], 9), round(m['recall'], 9)), ('broken', bool(p['catastrophic']), m['loop'] or m['transl'] or m['short'] or m['empty'])]
        for w, a, b in chk:
            n += 1
            if a != b: bad += 1; diffs[w] += 1
            if a != b and diffs[w] <= 3: print('  DIFF', run[:10], e['item'], e['setup'], e['repeat'], w, a, b)
print('A item-run values compared', n, 'different', bad, dict(diffs))
# B. either draft's reading at the disputed spans
def draft(who, i): return r.load(r.EV/'local'/'ds-v2'/who/'drafts'/f'{i}.json')
def alternatives(ref):
    sub = {}; spans = 0; live = 0
    for i in r.ITEMS:
        o, f = draft('opus', i), draft('fable', i); po = {p['photo']: p for p in o['pages']}; pf = {p['photo']: p for p in f['pages']}
        for t in ref.pages[i]:
            a, b, c = ((po[t['photo']]['text'] or '').split(), (pf[t['photo']]['text'] or '').split(), (t['text'] or '').split())
            ops = [x for x in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if x[0] != 'equal']; spans += len(ops)
            if t not in ref.tpl[i] or not ops: continue
            ao = {}; [ao.update({x[1]+k: x[3]+k for k in range(x[2]-x[1])}) for x in difflib.SequenceMatcher(None, a, c, False).get_opcodes() if x[0] == 'equal']
            bo = {}; [bo.update({x[1]+k: x[3]+k for k in range(x[2]-x[1])}) for x in difflib.SequenceMatcher(None, b, c, False).get_opcodes() if x[0] == 'equal']
            ch = []
            for _, i1, i2, j1, j2 in ops:                    # the span's place in the reference: between its equal neighbours
                lo = ao.get(i1-1, bo.get(j1-1)); hi = ao.get(i2, bo.get(j2)); lo = -1 if lo is None and i1 == 0 else lo; hi = len(c) if hi is None and i2 == len(a) else hi
                if lo is None or hi is None: print('  B: span not placed', i, t['photo'], i1); continue
                here = ' '.join(c[lo+1:hi]); alts = [x for x in (' '.join(a[i1:i2]), ' '.join(b[j1:j2])) if r.fkey(x) != r.fkey(here)]
                if alts: ch.append((lo+1, hi, [here] + alts)); live += 1
            if ch:
                out = []
                for combo in itertools.product(*[x[2] for x in ch]):
                    z = list(c)
                    for (lo, hi, _), w in sorted(zip(ch, combo), key=lambda q: -q[0][0]): z[lo:hi] = w.split()
                    out.append(' '.join(z))
                sub.setdefault(i, []); sub[i] += out
                if len(ref.tpl[i]) > 1: print('  B: more than one page', i)
    print('B spans on which the drafts differ', spans, '| still different for the scorer on template pages', live, {k: len(v) for k, v in sub.items()}); return sub
pub = {b['dataset']: b for b in r.load(R/'s15-decision-20261226T104718Z'/'scores.json')}
for ref in (V21, V2):
    sub = alternatives(ref); SE = r.score(R1, ref, sub); bars = r.v2(ref); P = r.pairs(SE, r.score(R2, ref, sub), bars); pk = r.with_split([p for p in P if p.ok], r.RULE, 1)[0]
    block = pub['ds@'+ref.name]; d = [(p['pairing'], i) for p in block['pairings'] for q in P if q.name == p['pairing'].replace(' v1', '') for i, v in p['items'].items() if abs(v[1]-float(q.item[i])) > 1e-9]
    print('B', ref.name, 'pick', pk and pk.name, '| published', block['picks']['either'], '| item burdens different', len(d), d[:3])
# C. apostrophes
AP = '\u2018\u2019\u201a\u201b\u02bc\u02b9\u2032\u00b4\u0060'; fold = lambda s: re.sub(f'[{AP}]', "'", s)
def tot(S, m, a, f=None): return sum(sum(q['ed'].values()) for s in (m, a) for q in S[s].values())
S_real = r.fkey; r.fkey = lambda s: r.dec(r.punct(fold(r.L1(s)))); SF = r.score(R1, V21); P = r.pairs(SF, r.score(R2, V21), r.v2(V21)); r.fkey = S_real
one = sorted((p.burden*45, p.name) for p in P if p.one); print('C with the apostrophe folded, one-model pairings (characters):', [(int(b), nm) for b, nm in one][:6], 'pick', r.with_split([p for p in P if p.ok], r.RULE, 1)[0].name)
for m, a in (('metadata opus low', 'abstract opus low'), ('metadata sonnet medium', 'abstract sonnet high')): print('C', m, '+', a, 'characters', tot(S21, m, a), 'folded', tot(SF, m, a), 'on item05', sum(sum(q['ed'].values()) for (i, k), q in S21[a].items() if i == 'item05'))
ref5 = V21.field['item05']['abstract']; print('C item05 runs with every apostrophe as printed:', {mod: sum(S21[s][('item05', k)]['ed']['abstract'] == SF[s][('item05', k)]['ed']['abstract'] for s in S21 if s.startswith('abstract '+mod) for k in (1, 2, 3)) for mod in ('opus', 'sonnet')}, 'of 9 each; apostrophes in the reference', sum(c in AP+"'" for c in ref5), 'shapes', sorted({f'U+{ord(c):04X}' for c in ref5 if c in AP+"'"}))
# H. metadata of Opus
print('H Opus metadata item-runs', sum(len(S21[s]) for s in S21 if s.startswith('metadata opus')), 'characters', sum(sum(q['ed'].values()) for s in S21 if s.startswith('metadata opus') for q in S21[s].values()))
# O. one correction at a time
for tag, f in (('year only', lambda d, p: ('year',)), ('header only', None), ('keywords only', None)):
    ref = r.Ref('v2'); a, b = ref.doc['item10'], V21.doc['item10']; k = tag.split()[0]
    if k == 'year': ref.field['item10']['year'] = V21.field['item10']['year']
    else:
        ref.tpl['item10'][0][k] = V21.tpl['item10'][0][k]
        if k == 'keywords': ref.field['item10'][k] = V21.field['item10'][k]
    P = r.pairs(r.score(R1, ref), r.score(R2, ref), r.v2(ref)); print('O ds@v2 with item10', tag, '->', r.with_split([p for p in P if p.ok], r.RULE, 1)[0].name)
dv = [(i, k) for i in r.ITEMS for k in V2.doc[i] if V2.doc[i][k] != V21.doc[i][k] and k not in ('dataset', 'provenance')]; print('O fields that differ between ds@v2 and ds@v2.1:', dv)
```

- `recount3.py` (AC-4: S-37 beside S-15, tokens, times, money; 81 lines; SHA-256 b6b53d4719e3fa5b…)

```python
"""AC-4, the third part: S-37 against S-15 (I-28), tokens and times (r60, 4.6), money, redraws (r59). Numbers and ids only."""
import sys, collections, random, statistics, math
from fractions import Fraction as F
import recount as r
R1, R2 = r.runs_of(r.RUN1), r.runs_of(r.RUN2); V2, V21 = r.Ref('v2'), r.Ref('v2.1')
rows = [x for x in r.lines(r.EV/'runs'/'s37-full-20261117T054335Z'/'raw'/'results.jsonl')]
S37 = {}
for x in rows:
    if x['variant'] == 'title page alone': continue
    x.setdefault('seconds', 0); S37.setdefault(x['setup'], {})[(x['item'], x['repeat'])] = x
for tag, runs in (('S-37', S37), ('S-15', R1)):
    ab = {s: v for s, v in runs.items() if s.startswith('abstract')}; S = r.score(ab, V2); S_ = r.score(ab, V21)
    for mod in ('sonnet', 'opus'):
        T = [q for s in S if mod in s for q in S[s].values()]; T1 = [q for s in S_ if mod in s for q in S_[s].values()]
        print('I-28', tag, mod, 'ds@v2: abstract field', sum(q['ed']['abstract'] for q in T), 'abstract and keywords', sum(q['ed']['abstract']+q['ed']['keywords'] for q in T), 'whole pages', sum(p['ed'] for q in T for p in q['pages']), '| ds@v2.1:', sum(q['ed']['abstract'] for q in T1), sum(q['ed']['abstract']+q['ed']['keywords'] for q in T1), sum(p['ed'] for q in T1 for p in q['pages']))
        if tag == 'S-37' or True:
            t = V2.tpl['item01'][0]['text']; import re, difflib
            o = {p['photo']: p for p in r.load(r.EV/'local'/'ds-v2'/'opus'/'drafts'/'item01.json')['pages']}['abstract1.jpg']['text'].split(); f = {p['photo']: p for p in r.load(r.EV/'local'/'ds-v2'/'fable'/'drafts'/'item01.json')['pages']}['abstract1.jpg']['text'].split()
            sp = [x for x in difflib.SequenceMatcher(None, o, f, False).get_opcodes() if x[0] != 'equal']; cnt = collections.Counter()
            for s in ab:
                if mod in s:
                    for k in (1, 2, 3):
                        w = ab[s][('item01', k)]['result']['abstract']['pages'][0]['page']['text'].split(); eq = {}
                        for x in difflib.SequenceMatcher(None, o, w, False).get_opcodes():
                            if x[0] == 'equal': eq.update({x[1]+z: x[3]+z for z in range(x[2]-x[1])})
                        odd = 0
                        for _, i1, i2, j1, j2 in sp:
                            here = all(z in eq for z in range(i1, i2)); odd += not here
                        cnt[odd] += 1
            print('   item01, runs by how many of the', len(sp), 'spans are not the Opus draft\'s:', dict(cnt))
same = {}
for tag, runs in (('S-37', S37), ('S-15', R1)):
    for s, v in runs.items():
        for x in v.values():
            for c in r.calls(x):
                for im in c['images']: same.setdefault(tag, set()).add((x['item'], im['role'], im['index'], im['source_sha256'], im['width'], im['height'], im['visual_tokens']))
print('same sources and sizes of the sent images in both runs:', len(same['S-37'] & same['S-15']), 'of', len(same['S-15']), len(same['S-37']))
# tokens, stops, times, attempts without an answer
allc = [(tag, s, i, k, c) for tag, runs in (('first', R1), ('second', R2)) for s, v in runs.items() for (i, k), x in v.items() for c in r.calls(x)]
att = [(tag, s, i, k, c, a) for tag, s, i, k, c in allc for a in c['attempts']]
print('calls', len(allc), 'attempts', len(att), 'item-runs', sum(len(v) for v in R1.values())+sum(len(v) for v in R2.values()), 'stop reasons', collections.Counter(a['classification']['stop_reason'] for *_, a in att), 'outcomes', collections.Counter((a['classification']['outcome'], a['classification']['code'], a['classification']['kind']) for *_, a in att))
print('models asked, returned', collections.Counter((c['model'], c['returned_model'], c['effort'], c['thinking'], c['max_tokens'], c['prompt']) for *_, c in allc)); print('tier, geo, cache', collections.Counter((a['usage']['service_tier'], a['usage']['inference_geo'], a['usage']['cache_creation_input_tokens'], a['usage']['cache_read_input_tokens']) for *_, a in att if a['usage']))
print('no answer:', [(tag, s, i, k, a['number'], round(a['duration_s'], 1), c['attempts'][-1]['number'], round(c['attempts'][-1]['duration_s'], 1)) for tag, s, i, k, c, a in att if not a['usage']])
def pq(v, q): return round(r.pct(v, q))
for nm, sel in (('metadata opus low', lambda t, s: s == 'metadata opus low'), ('abstract opus low', lambda t, s: s == 'abstract opus low'), ('all', lambda t, s: True)):
    z = [(a['usage']['output_tokens'], a['duration_s']) for t, s, i, k, c, a in att if a['usage'] and sel(t, s)]; o = [x for x, _ in z]; print('tokens out', nm, 'n', len(o), 'median', statistics.median(o), 'p99', pq(o, .99), 'most', max(o), 'slowest', round(max(d for _, d in z), 1))
print('tokens in', min(a['usage']['input_tokens'] for *_, a in att if a['usage']), max(a['usage']['input_tokens'] for *_, a in att if a['usage']))
for nm, runs in (('first', R1), ('second', R2)): print('money', nm, sum(int(c['cost_micro_usd'] or 0) for v in runs.values() for x in v.values() for c in r.calls(x)), 'from tokens', float(sum(r.token_cost(x) for v in runs.values() for x in v.values())), 'charged for the cap', sum(x['charged_micro_usd'] for v in runs.values() for x in v.values()))
print('composed again from the parts, values that differ from the stored:', end=' ')
TK = re.compile('[\u064b-\u0652\u0670]'); d = collections.Counter(); n = 0
def tw(s, title=False): return s if s is None else re.sub('\u0640', '', re.sub('(?<=\u0647)\u0640+(?=[\\s)\\]/,،.]|$)', '\0', s) if title else s).replace('\0', '\u0640')
for runs in (R1, R2):
    for v in runs.values():
        for x in v.values():
            m = x['result']['metadata']
            if not m: continue
            p, q = m['parts'], m['result']; one = lambda s: ' '.join(s.split()) if s else s; t = one(p['title_main'])
            if p['title_subtitle']: t = t + (p['title_separator'] or ' ') + one(p['title_subtitle'])
            for f, a, b in (('title', t, q['title']), ('author', p['author'], q['author']), ('supervisors', '\n'.join(p['supervisors']), '\n'.join(q['supervisors'])), ('year', [w for w in r.nums(p['date_printed'])], r.nums(q['year']))):
                n += 1; k = (lambda s: r.fkey(s).replace('\u0640', '')) if f != 'year' else (lambda s: s)
                d[f] += k(a) != k(b)
print(dict(d), 'of', n)
# r59's redraws: runs drawn again within each item, 1,500 times; and the items too
P = {}
def redraw(ref, items_too, N, seed):
    S1 = r.score(R1, ref); rnd = random.Random(seed); ms = [s for s in S1 if s.startswith('meta')]; ab = [s for s in S1 if s.startswith('abs')]; C = collections.Counter()
    B = {s: {i: [(sum(S1[s][(i, k)]['ed'].values()), S1[s][(i, k)]['sec'], S1[s][(i, k)]['cost'], tuple(sorted(S1[s][(i, k)]['key'].items()))) for k in (1, 2, 3) if (i, k) in S1[s]] for i in r.ITEMS} for s in S1}
    class Q: pass
    ones = [(m, a) for m in ms for a in ab if m.split()[1] == a.split()[1]]
    for _ in range(N):
        its = [rnd.choice(r.ITEMS) for _ in r.ITEMS] if items_too else r.ITEMS; D = {s: [[rnd.choice(B[s][i]) for _ in range(3)] if B[s][i] else None for i in its] for s in S1}; c = []
        for m, a in ones:
            q = Q(); q.m, q.a, q.one = m, a, True; q.item = {}; t = []; cost = 0; q.stable = 0; q.crit = 0
            for n_, i in enumerate(its):
                x, y = D[m][n_], D[a][n_]; q.item[n_] = sum(z[0] for z in x)/3 + (sum(z[0] for z in y)/3 if y else 0)
                for k in range(3): t.append(max(x[k][1], y[k][1] if y else 0)); cost += float(x[k][2]) + (float(y[k][2]) if y else 0)
                q.stable += len({z[3] for z in x}) == 1 and (not y or len({z[3] for z in y}) == 1)
            q.burden = round(sum(q.item.values())/15, 9); q.p50 = r.pct(t, .5); q.cost = cost; c.append(q)
        pk = r.choose(c, r.RULE, 1); C[pk.m.split()[1] if pk else None] += 1
    return {k: round(100*v/N) for k, v in C.items()}
for ref in (V21, V2): print('redraw', ref.name, 'runs', redraw(ref, False, 1500, 1), 'runs and items', redraw(ref, True, 1500, 2))
```

- `recount4.py` (AC-4: gates, baselines, older runs, timeouts, redraws; round 1's questions; 132 lines; SHA-256 6a4d4353f058c69d…)

```python
"""AC-4, the fourth part. usage: python3 recount4.py <repo root> <out> <part>; parts: gates, base, s37, s37b, old, rest, draw1..draw4. Numbers and ids only."""
import sys, collections, functools, itertools, math, random, re, statistics, unicodedata
from fractions import Fraction as F
import recount as r
r.lev = functools.lru_cache(None)(r.lev); _dr = r.deletion_run; _c = functools.lru_cache(None)(lambda a, b: _dr(a, b)); r.deletion_run = lambda a, b: _c(tuple(a), tuple(b))
r.words = lambda k: [w for ch in k.split() for w in re.findall(f'[^{r.MARKSET}]*[{r.MARKSET}]+|[^{r.MARKSET}]+', ch)]   # 3.2: a word ends after a RUN of marks
r.raw_key = lambda s: r.dec(r.punct(' '.join(re.sub('[\u064b-\u0652\u0670]', '', s or '').split())))
PART = sys.argv[3]; RUNS = r.EV/'runs'; strip = lambda s: s.replace(' v1', '')
class Count:
    def __init__(s, name): s.name, s.n, s.bad, s.k = name, 0, 0, collections.Counter()
    def eq(s, what, a, b, tol=0):
        s.n += 1; same = a == b if not tol or a is None or b is None else abs(a-b) <= tol
        if not same:
            s.bad += 1; s.k[what[-1]] += 1
            if s.k[what[-1]] <= 2: print('   DIFF', *what, 'published', a, 'mine', b)
    def end(s): print(f'{s.name}: {s.n} values compared, {s.bad} different', dict(s.k))
def tw(s, title): return s if s is None else re.sub('\u0640', '', re.sub('(?<=\u0647)\u0640+(?=[\\s)\\]/,\u060c.\\-]|$)', '\0', s) if title else s).replace('\0', '\u0640')
def ready(rows, recompose):
    """{variant: {setup: {(item, repeat): row}}}; a page whose text was kept counts as answered, since no page loops by 3.4's rule (checked)."""
    out = {}; loops = 0
    for x in rows:
        x.setdefault('repeat', 1); x.setdefault('seconds', 0); ab = x['result']['abstract']; m = x['result']['metadata']
        for p in (ab or {}).get('pages', []):
            if p['page']: loops += r.loops(r.pkey(r.whole(p['page'])).split()); p['outcome'] = 'ok'; p['flags'] = []
        if m and m['result'] and recompose:
            for f in ('title', 'author', 'college', 'department'): m['result'][f] = tw(m['result'][f], f == 'title')
            m['result']['supervisors'] = [tw(z, False) for z in m['result']['supervisors']]
        out.setdefault(x['variant'], {}).setdefault(strip(x['setup']), {})[(x['item'], x['repeat'])] = x
    return out, loops
def against(name, rows, pubrun, ds, recompose):
    ref = r.Ref(ds); V, loops = ready(rows, recompose); C = Count(f'{name} on ds@{ds} against {pubrun}'); S = {v: r.score(x, ref) for v, x in V.items()}; pages = 0
    for e in r.load(RUNS/pubrun/'scores.json'):
        if e['repeated'] or e['verdict'] != 'scored': print('   not compared', e['item'], e['setup'], e['verdict']); continue
        q = S[e['variant']][strip(e['setup'])][(e['item'], e['repeat'])]; at = (e['item'], e['setup'], e['repeat'])
        C.eq((*at, 'burden'), e['burden'], sum(q['ed'].values())); C.eq((*at, 'burden_plain'), e['burden_plain'], sum(q['ed_raw'].values())); C.eq((*at, 'wrong_year'), e['wrong_year'], q['wrongyear'])
        for f in e['fields']:
            if f['field'] in r.META:
                for w, m in (('strict', q['strict'][f['field']]), ('lenient', q['len'][f['field']]), ('edits', q['ed'][f['field']]), ('invented', f['field'] in q['invented'])): C.eq((*at, f['field'], w), f[w], m)
        for p, m in itertools.zip_longest(e['pages'], q.get('pages', [])):
            pages += 1; C.eq((*at, m['id'], 'page edits'), p['edits'], m['ed']); C.eq((*at, m['id'], 'chars'), p['reference_chars'], m['n']); C.eq((*at, m['id'], 'deletion_run'), p['deletion_run'], m['del']); C.eq((*at, m['id'], 'word_recall'), p['word_recall'], m['recall'], 1e-9)
            C.eq((*at, m['id'], 'broken'), bool(p['catastrophic']), bool(m['loop'] or m['transl'] or m['short'] or m['empty'] or m['ed']*2 > m['n'] or m['del'] >= 8))
    C.end(); print('   page-runs', pages, 'looping by my rule', loops)
    for mod in ('sonnet', 'opus'):
        T = [q for s, v in S.get('abstract pages', {}).items() if mod in s and 'between' not in s for q in v.values()]
        if T: print('  ', name, mod, 'abstract and keywords, characters to fix', sum(q['ed']['abstract']+q['ed']['keywords'] for q in T), 'over', len(T), 'item-runs')
def redraw(ref, mode, N, seed):
    R1 = r.runs_of(r.RUN1); S1 = r.score(R1, ref); rnd = random.Random(seed); C = collections.Counter(); ms = [s for s in S1 if s.startswith('meta')]; ab = [s for s in S1 if s.startswith('abs')]
    B = {s: {i: [(sum(S1[s][(i, k)]['ed'].values()), S1[s][(i, k)]['sec'], float(S1[s][(i, k)]['cost']), tuple(sorted(S1[s][(i, k)]['key'].items()))) for k in (1, 2, 3) if (i, k) in S1[s]] for i in r.ITEMS} for s in S1}
    class Q: pass
    ones = [(m, a) for m in ms for a in ab if m.split()[1] == a.split()[1]]
    for _ in range(N):
        its = r.ITEMS if mode == 'runs' else [rnd.choice(r.ITEMS) for _ in r.ITEMS]
        if mode == 'distinct': its = sorted(set(its))
        idx = {(i, s): [rnd.randrange(3) for _ in range(3)] for i in r.ITEMS for s in S1} if mode == 'same runs' else None
        D = {s: [([B[s][i][k] for k in idx[(i, s)]] if idx else [rnd.choice(B[s][i]) for _ in range(3)]) if B[s][i] else None for i in its] for s in S1}; c = []
        for m, a in ones:
            q = Q(); q.m, q.a, q.one = m, a, True; q.item = {}; t = []; cost = 0; q.stable = 0; q.crit = 0
            for n_, i in enumerate(its):
                x, y = D[m][n_], D[a][n_]; q.item[n_] = F(sum(z[0] for z in x) + (sum(z[0] for z in y) if y else 0), 3)
                for k in range(3): t.append(max(x[k][1], y[k][1] if y else 0)); cost += x[k][2] + (y[k][2] if y else 0)
                q.stable += len({z[3] for z in x}) == 1 and (not y or len({z[3] for z in y}) == 1)
            q.burden = sum(q.item.values())/len(its); q.p50 = r.pct(t, .5); q.cost = cost; c.append(q)
        pk = r.choose(c, r.RULE, 1); C[pk.m.split()[1] if pk else None] += 1
    print('redraw', ref.name, mode, N, {k: f'{100*v/N:.1f}%' for k, v in C.items()})
if PART == 'gates':
    R1, R2 = r.runs_of(r.RUN1), r.runs_of(r.RUN2); C = Count('gates, picks, left out'); D = {b['dataset']: b for b in r.load(RUNS/'s15-decision-20261226T104718Z'/'scores.json')}
    for ds in ('v2.1', 'v2'):
        ref = r.Ref(ds); bars = r.v2(ref); S1, S2 = r.score(R1, ref), r.score(R2, ref); P = r.pairs(S1, S2, bars); P19 = r.pairs(S1, S2, bars, r19=True); b = D['ds@'+ds]; by = {p.name: p for p in P}
        for p in b['pairings']:
            q = by[strip(p['pairing'])]
            for g, m in zip(('G-R', 'G-A', 'G-M', 'G-L'), (q.gr, q.ga, q.gm, q.gl)): C.eq((ds, q.name, g), p['gates'][g][0], bool(m))
            C.eq((ds, q.name, 'G-R text'), p['gates']['G-R'][1], f'{q.fail} failed'); C.eq((ds, q.name, 'G-A text'), p['gates']['G-A'][1], f'{100*(1-q.ed/q.n):.2f}%, Arabic {100*(1-q.ed_ar/q.n_ar):.2f}%, broken {q.broken+q.never}')
            C.eq((ds, q.name, 'G-M text'), p['gates']['G-M'][1], f'{q.lens} of {q.len_n}, wrong years {q.wy}, invented {q.inv}'); C.eq((ds, q.name, 'G-L text'), p['gates']['G-L'][1], f'{q.p95:.1f} s' + (f'; again {q.second.p95:.1f} s' if q.second else ''))
        ok = [p for p in P if p.ok]; pick = r.with_split(ok, r.RULE, 1)[0]
        C.eq((ds, 'pick'), [strip(x) for x in b['picks']['pick']], [pick.name]); C.eq((ds, 'r55'), [strip(x) for x in b['picks']['r55']], [r.with_split(ok, r.R55, 1)[0].name]); C.eq((ds, 'r19'), [strip(x) for x in b['picks']['r19']], [r.r19_pick([p for p in P19 if p.ok]).name])
        for i in r.ITEMS:
            Q = r.pairs(S1, S2, bars, [x for x in r.ITEMS if x != i]); names = {p.name for p in ok}; C.eq((ds, i, 'left out'), [strip(x) for x in b['left_out'][i]], [r.with_split([q for q in Q if q.name in names], r.RULE, 1)[0].name])
    C.end()
if PART == 'base':
    for ds, run in (('v2.1', 's15-v2-baseline-20261226T105536Z'), ('v2', 's14-v2-baseline-20261222T135907Z')):
        ref = r.Ref(ds); C = Count(f'V2 on ds@{ds} against {run}'); b = r.load(RUNS/run/'scores.json'); r1 = {}
        for i in r.ITEMS:
            res = r.load(r.EV/i/'actual'/'ocr.json')['result'] or {}; ps = [p for p in (res.get('abstract') or '').split('\n\n')] if res.get('abstract') else []
            for p, t in zip(ps, ref.pages[i]): a, z = r.pkey(r.whole(t)), r.pkey(p); wa, wz = r.words(a), r.words(z); r1[(i, t['photo'])] = (r.lev(a, z), len(a), r.deletion_run(wa, wz), sum((collections.Counter(wa) & collections.Counter(wz)).values())/len(wa))
        for p in b['pages']:
            m = r1.pop((p['item'], p['photo'])); s = p['score']; C.eq((p['item'], p['photo'], 'edits'), s['edits'], m[0]); C.eq((p['item'], p['photo'], 'chars'), s['reference_chars'], m[1]); C.eq((p['item'], p['photo'], 'deletion_run'), s['deletion_run'], m[2]); C.eq((p['item'], p['photo'], 'word_recall'), s['word_recall'], m[3], 1e-9)
        C.eq((ds, 'pages left'), 0, len(r1))
        for f in b['fields']:
            res = r.load(r.EV/f['item']/'actual'/'ocr.json')['result']; s = f['score']; v = res['supervisor' if s['field'] == 'supervisors' else s['field']]; e = ref.field[f['item']].get(s['field'], ref.doc[f['item']].get(s['field']))
            C.eq((f['item'], s['field'], 'strict'), s['strict'], r.fkey(e) == r.fkey(v)); C.eq((f['item'], s['field'], 'lenient'), s['lenient'], r.lenient(e) == r.lenient(v)); C.eq((f['item'], s['field'], 'edits'), s['edits'], r.lev(r.fkey(e), r.fkey(v)))
        C.end()
S37 = RUNS/'s37-full-20261117T054335Z'/'raw'/'results.jsonl'
if PART == 's37': against('S-37', r.lines(S37), 's15-rescore-20261226T105531Z', 'v2.1', True)
if PART == 's37b': against('S-37', r.lines(S37), 's14-rescore-20261222T135849Z', 'v2', True)
if PART == 'old':
    against('S-04', r.lines(RUNS/'s04-smoke-20261116T064411Z'/'raw'/'results.jsonl'), 's15-rescore-20261226T105556Z', 'v2.1', True); against('S-14', r.lines(RUNS/'s14-named-20261223T083312Z'/'raw'/'results.jsonl'), 's15-rescore-20261226T105601Z', 'v2.1', True); against('S-14', r.lines(RUNS/'s14-named-20261223T083312Z'/'raw'/'results.jsonl'), 's14-named-20261223T083312Z', 'v2', True)
    for run in (r.RUN1, r.RUN2): against('S-15', r.lines(RUNS/run/'raw'/'results.jsonl'), run, 'v2', False)
if PART == 'rest':
    R1, R2 = r.runs_of(r.RUN1), r.runs_of(r.RUN2)
    for tag, runs, cap in (('first', R1, 4000), ('first', R1, 16000), ('second', R2, 16000)):
        g = {}
        for s, v in runs.items():
            for x in v.values():
                for c in r.calls(x):
                    for a in c['attempts']:
                        if a['usage'] and a['classification']['outcome'] == 'ok': g.setdefault((c['model'][7:13], 'metadata' if s[0] == 'm' else 'page'), []).append((a['duration_s'], a['usage']['output_tokens']))
        for k, z in sorted(g.items()):
            mt, ms = statistics.fmean(t for _, t in z), statistics.fmean(d for d, _ in z); b = sum((t-mt)*(d-ms) for d, t in z)/sum((t-mt)**2 for _, t in z); i0 = max(0., ms-b*mt); slow = max(((d-i0)/t, t, d) for d, t in z)
            print('timeout', tag, 'cap', cap, k, 'n', len(z), f'intercept {i0:.2f} slowest {slow[0]:.5f} s a token (answer of {slow[1]} tokens in {slow[2]:.1f} s) proposal {i0+cap*slow[0]+30:.1f} s')
    # F4, F5, F6 of [DOC r62] on S-15's outputs
    c = collections.Counter(); shapes = collections.Counter()
    for runs in (R1, R2):
        for s, v in runs.items():
            for (i, k), x in v.items():
                m, ab = x['result']['metadata'], x['result']['abstract']
                if m and m['parts']:
                    c['metadata'] += 1; d = m['parts']['date_printed'] or ''; y = m['result']['year'] or ''
                    c['date with a Latin G after digits'] += bool(re.search(r'\d\s*G(?![A-Za-z])', d)); c['date with the words hijri or miladi'] += bool(re.search('\u0647\u062c\u0631|\u0645\u064a\u0644\u0627\u062f', d)); c['marker before the digits'] += bool(re.search(r'(?:\u0647\u0640*|\u0645|AH|AD|H|G)\s*\d{4}', d)); c['direction mark in the date'] += any(ch in d for ch in '\u200e\u200f\u202a\u202b\u202c\u2066\u2067\u2069')
                    shapes[re.sub(r'[^\W\d_]', 'x', re.sub(r'\d', '9', unicodedata.normalize('NFKC', d)))[:1] and re.sub(r'\d+', lambda z: str(len(z.group())), re.sub(r'[^\W\d_]+', 'w', d))] += 1
                    for n in [m['result']['author'], *m['result']['supervisors']]:
                        if n: c['names'] += 1; c['name with a rank or degree without a space'] += bool(re.search(r'(?:^|[\s/])(?:\u062f|\u0623|\u0627|\u0645)\s*\.\s*(?=\S)|(?i:\b(?:dr|prof|mr|mrs|ms|eng)\.(?=\S))|,(?i:ph\.?d|m\.?sc|m\.?a|m\.?d)\b', n))
                for p in (ab or {}).get('pages', []):
                    q = p['page'] or {}; c['pages'] += 1; c['page with keywords alone'] += bool(q.get('keywords') and not q.get('text')); c['page with an empty text'] += not q.get('text'); c['page flagged'] += bool(p['flags'])
    print(dict(c)); print('date shapes (digits by count, words as w):', dict(shapes))
    lang = collections.Counter(); ref = r.Ref('v2')
    for runs in (R1, R2):
        for s, v in runs.items():
            for (i, k), x in v.items():
                if x['result']['metadata']: lang[x['result']['metadata']['result']['language'] == ref.doc[i]['language']] += 1
    print('language derived as the reference has it', dict(lang)); print('longest edge of the raised limit: attempts over 130 s', sum(a['duration_s'] > 130 for runs in (R1, R2) for v in runs.values() for x in v.values() for cc in r.calls(x) for a in cc['attempts']), '| answers over 4,000 tokens', sum((a['usage'] or {'output_tokens': 0})['output_tokens'] > 4000 for runs in (R1, R2) for v in runs.values() for x in v.values() for cc in r.calls(x) for a in cc['attempts']))
if PART.startswith('draw'):
    ds, mode, seed = {'draw1': ('v2.1', 'distinct', 11), 'draw2': ('v2', 'distinct', 12), 'draw3': ('v2.1', 'items', 13), 'draw4': ('v2', 'items', 14), 'draw5': ('v2.1', 'same runs', 15), 'draw6': ('v2', 'same runs', 16)}[PART]; redraw(r.Ref(ds), mode, 1500, seed)
```

- `chain.py` (AC-5; 93 lines; SHA-256 55954a4ca8bb8a64…)

```python
"""AC-5: the chain of evidence of S-15, from the files alone. Standard library only; prints counts, ids and hashes.
usage: python3 chain.py <repo root>"""
import base64, hashlib, itertools, json, random, sys, zlib
from datetime import datetime
from pathlib import Path
R = Path(sys.argv[1]); E = R / "eval"; RUNS = E / "runs"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
def opened(t): return zlib.decompress(base64.b64decode(json.loads(t))).decode() if t.startswith('"') else t
load = lambda p: json.loads(opened(Path(p).read_text(encoding="utf-8")))
def say(name, good, note=""): print(("ok   " if good else "DIFF ") + name + (f": {note}" if note else ""))
m2, m21 = load(E / "manifest.json"), load(E / "ds-v2.1/manifest.json")
for name, m in (("ds@v2", m2), ("ds@v2.1", m21)):
    files = {**m["photos"], **m["references"]}
    bad = [f for f, h in files.items() if sha(E / f) != h]
    say(f"{name}: {len(m['photos'])} photos and {len(m['references'])} references by SHA-256", not bad, f"{len(bad)} differ")
say("ds@v2.1 names ds@v2's manifest", m21["corrects"]["manifest_sha256"] == sha(E / "manifest.json"), sha(E / "manifest.json")[:16])
print("     ds@v2.1 manifest", sha(E / "ds-v2.1/manifest.json")[:16])
say("same photos in both", m2["photos"] == m21["photos"])
def diff(a, b, at=""):
    if type(a) is not type(b): return [at]
    if isinstance(a, dict): return [x for k in sorted(set(a) | set(b)) for x in diff(a.get(k), b.get(k), f"{at}/{k}")]
    if isinstance(a, list): return [at] if len(a) != len(b) else [x for i, (p, q) in enumerate(zip(a, b)) for x in diff(p, q, f"{at}/{i}")]
    return [] if a == b else [at]
for i in range(1, 16):
    a, b = (load(E / d / f"item{i:02d}/expected.json") for d in ("ds-v2", "ds-v2.1"))
    d = [x for x in diff(a, b) if x != "/dataset" and not x.startswith("/provenance")]
    if d: print(f"     item{i:02d} differs in {d}")
on_disk = {p.relative_to(E).as_posix() for p in E.glob("item*/*.jpg")}
say("every photo on disk is in the manifest", on_disk == set(m2["photos"]), f"{len(on_disk)} photos")
P = R / "backend/libtool/extraction/prompts"
ds2refs = {f"item{i:02d}": m2["references"][f"ds-v2/item{i:02d}/expected.json"] for i in range(1, 16)}
photos_of = {i: {h for f, h in m2["photos"].items() if f.startswith(i)} for i in ds2refs}
total_exec = 0
for run in sorted(p.name for p in RUNS.glob("s15-*") if (p / "raw").is_dir()):
    d = RUNS / run; rec, raw = load(d / "run.json"), load(d / "raw/record.json"); print("--", run)
    say("raw/record.json against run.json", raw == {k: rec[k] for k in raw if k in rec} and set(raw) <= set(rec), f"fields only in run.json: {sorted(set(rec) - set(raw))}; differing: {[k for k in raw if rec.get(k) != raw[k]]}")
    say("references", rec["references"] == ds2refs)
    say("prompts by file", all(sha(P / f"{n}.md") == h for n, h in rec["prompts"].items()), str({n: h[:8] for n, h in rec["prompts"].items()}))
    plan = [tuple(x) for x in rec["plan"]]; ex = rec["executions"]
    say("executions in the plan's order", [(e["item"], e["setup"], e["variant"], e["repeat"]) for e in ex if not e["repeated"]] == plan, f"{len(plan)} item-runs, {len(ex)} executions, {sum(e['repeated'] for e in ex)} repeated, carried {sum(e['carried_from'] is not None for e in ex)}")
    setups = [f"{c} {m} {e} v1" for c, ms in (("metadata", (("sonnet", "low medium high"), ("opus", "low medium"))), ("abstract", (("sonnet", "low medium high"), ("opus", "low medium high")))) for m, es in ms for e in es.split()]
    if rec["plan_kind"] == "second": setups = sorted({x[1] for x in plan})
    variant = {x[1]: x[2] for x in plan}; withpages = {x[0] for x in plan if x[1].startswith("abstract")}
    reps = sorted({x[3] for x in plan})
    built = [(i, s, variant[s], k) for k in reps for i in rec["items"] for s in setups if s.startswith("metadata") or i in withpages or not withpages]
    random.Random(rec["seed"]).shuffle(built)
    say("the order drawn again from the seed", built == plan, f"seed {rec['seed']}, repeats {reps}, setups {len(setups)}")
    images = {i: [p["sent_sha256"] for p in rec["photos"] if p["item"] == i] for i in rec["items"]}
    names = {}
    for x in plan: names.setdefault(x[1], None)
    arms = {s: [f"claude-{s.split()[1]}-5-5", "v1", rec["prompts"][("metadata" if s.startswith("metadata") else "abstract_page") + ".v1"]] for s in names}
    canon = {"seed": rec["seed"], "max_tokens": rec["max_tokens"], "prices": rec["prices"]["verified"], "order": [list(x) for x in plan], "references": rec["references"], "images": images, "arms": arms}
    pid = hashlib.sha256(json.dumps(canon, sort_keys=True).encode()).hexdigest()[:12]
    say("the plan id made again", pid == rec["plan_id"], pid)
    lines = [json.loads(opened(l)) for l in (d / "raw/results.jsonl").open(encoding="utf-8")]
    n = bad = 0; ph, pr, sc, mo = set(), set(), set(), set(); out = 0
    for line, e in itertools.zip_longest(lines, ex):
        n += 1
        same = all(line[k] == e[k] for k in ("item", "setup", "variant", "repeat", "repeated", "charged_micro_usd", "carried_from")) and round(line["seconds"], 3) == e["seconds"]
        calls = [(line["result"]["metadata"] or {}).get("call")] if line["result"]["metadata"] else [p["call"] for p in line["result"]["abstract"]["pages"]]
        kept = [e["metadata"]["call"]] if "metadata" in e else [p["call"] for p in e["abstract"]["pages"]]
        for c, k in itertools.zip_longest(calls, kept):
            same &= all(c[x] == k[x] for x in ("label", "model", "effort", "prompt_sha256", "schema_sha256")) and c["images"] == k["images"] and len(c["attempts"]) == len(k["attempts"])
            same &= all(a["cost_micro_usd"] == b["cost_micro_usd"] and round(a["duration_s"], 3) == b["duration_s"] and a["usage"] == b["usage"] for a, b in zip(c["attempts"], k["attempts"]))
            ph |= {(e["item"], im["source_sha256"]) for im in c["images"]}; pr.add((c["prompt"], c["prompt_sha256"])); sc.add((c["schema"], c["schema_sha256"][:8])); mo.add((c["model"], c["returned_model"]))
            out += sum(1 for a in c["attempts"])
        bad += not same
    say("raw/results.jsonl against the record, line by line", not bad, f"{n} lines, {bad} differ, {out} attempts")
    say("every photo sent is the item's own in the manifest", all(h in photos_of[i] for i, h in ph), f"{len(ph)} photos")
    say("prompt hashes of the calls", all(rec["prompts"][a] == b for a, b in pr), f"schemas {sorted(sc)}, models {sorted(mo)}")
    log = [json.loads(x) for l in (d / "raw/log.jsonl").open(encoding="utf-8") for x in opened(l).splitlines() if x.strip()]
    print("     log lines", len(log), "started", rec["started_utc"][:19], "finished", rec["finished_utc"][:19])
    total_exec += n
dec = RUNS / next(p.name for p in RUNS.glob("s15-decision-*")); D = load(dec / "run.json")
say("the decision's source runs by SHA-256", all(sha(RUNS / n / "raw/results.jsonl") == h for n, h in D["source_runs"].items()), str({n: h[:16] for n, h in D["source_runs"].items()}))
say("the decision's references", D["references"]["ds@v2"] == ds2refs and D["references"]["ds@v2.1"] == {i: m21["references"][f"ds-v2.1/{i}/expected.json"] for i in ds2refs})
raw = RUNS / D["sitting"]["run"] / "raw"
cards = opened((raw / "cards.json").read_text(encoding="utf-8")); ch = hashlib.sha256(cards.encode()).hexdigest()
say("the cards by SHA-256", ch == D["sitting"]["cards_sha256"] == m21["made_from"]["cards_sha256"], ch[:16])
say("the answers by SHA-256", sha(raw / "answers.jsonl") == D["sitting"]["answers_sha256"] == m21["made_from"]["answers_sha256"], sha(raw / "answers.jsonl")[:16])
C = json.loads(cards); A = [json.loads(l) for l in (raw / "answers.jsonl").open(encoding="utf-8")]
t = [datetime.fromisoformat(a["time"]) for a in A]
say("the answers: given on these cards, in order, one a card or changed", all(a["cards"] == ch for a in A) and t == sorted(t), f"{len(A)} lines, {len({a['card'] for a in A})} of {len(C['cards'])} cards, {t[0]:%H:%M:%SZ} to {t[-1]:%H:%M:%SZ}")
say("answers before the scoring", t[-1] < datetime.fromisoformat(D["started_utc"]), D["started_utc"][:19])
say("the cards name no model or setup", not any(w in cards.lower() for w in ("sonnet", "opus", "claude", "qwen", "effort")))
for r in sorted(RUNS.glob("*/run.json")):
    j = load(r)
    if "source_sha256" in j:
        s = RUNS / j["source_run"]; good = all(sha(s / f) == h for f, h in j["source_sha256"].items()) if (s / "raw").is_dir() else None
        say(f"{r.parent.name}: source {j['source_run']} by SHA-256", bool(good))
    if "outputs_sha256" in j:
        say(f"{r.parent.name}: V2's outputs by SHA-256", all(sha(E / i / "actual/ocr.json") == h for i, h in j["outputs_sha256"].items()))
print("executions", total_exec)
```

- `faults2.py` (AC-3: the list of the 56 faults, as stamped; 86 lines; SHA-256 2c076655e46014b9…)

```python
"""S-17 round 2, AC-3: faults planted one at a time in a scratch copy of the tree (git archive HEAD); never in the repo.
usage: faults2.py <backend of the scratch tree> <venv python> <out dir> <workers> [names, for the whole suite]"""
import pathlib, queue, re, shutil, subprocess, sys, threading, time
F = [  # id, file under backend/, the text (exactly once), what stands in its place, what it breaks
("P01","evals/scoring.py","strict=expected == output,","strict=lenient_operand(reference) == lenient_operand(actual),","field_strict reads leniently"),
("P02","evals/scoring.py","invented=not expected and bool(output),","invented=reference is None and bool(output),","supervisors invented where the reference's list is empty are not seen"),
("P03","evals/scoring.py","and expected != output\n","and expected[:1] != output[:1]\n","only the first of a date's two years is compared"),
("P04","evals/scoring.py","if run >= DELETION_RUN_WORDS:","if run > DELETION_RUN_WORDS:","a dropped line of exactly 8 words passes"),
("P05","evals/scoring.py","for name in names)\n\n    return EditBurden(","for name in names if name in output)\n\n    return EditBurden(","a field the output lacks costs nothing"),
("P06","evals/scoring.py","len(actual) < SUMMARY_SHARE * len(expected)","len(actual_words) < SUMMARY_SHARE * len(expected)","a summary is told by words against characters"),
("P07","evals/abstract_metric.py","if ch in _HAMZA_MARKS and prev_base != _ALEF:","if ch in _HAMZA_MARKS and prev_base not in (_ALEF, '\\u0648'):","the hamza on waw is folded"),
("P08","evals/abstract_metric.py",'[,\\u060c\\u066b](?=\\d)','[,\\u060c](?=\\d)',"the Arabic decimal mark is no decimal mark"),
("P09","evals/abstract_metric.py",', "ة": "ه"})','})',"layer 2 no longer folds the teh marbuta"),
("P10","evals/item_scores.py","for page in result.abstract.pages if page.page is not None}","for page in result.abstract.pages if page.outcome == \"ok\"}","a suspect page's text leaves the burden"),
("P11","evals/item_scores.py","page_operand(expected.header, expected.text, expected.keywords)","page_operand(None, expected.text, expected.keywords)","a page is scored without its printed header"),
("P12","evals/decision/parts.py",'all(outcome == "ok" for outcome in found)','all(outcome != "failed" for outcome in found)',"a suspect page is no failure for G-R"),
("P13","evals/decision/parts.py",'method="inclusive"','method="exclusive"',"the p95 by another interpolation"),
("P14","evals/decision/parts.py","else max(part.seconds for part in parts)","else sum(part.seconds for part in parts)","an item's time is the sum of its two parts"),
("P15","evals/decision/parts.py","if first.passed or not again:","if not again:","a pairing that passed the first measurement is judged by the second"),
("P16","evals/decision/parts.py","block == (AGAIN if replaced else FIRST)","block in (FIRST, AGAIN)","replaced runs still feed the measures"),
("P17","evals/decision/parts.py",'failed = len({(part.item, part.run) for part in parts if part.state == "failed"})','failed = sum(part.state == "failed" for part in parts)',"an item-run with both parts failed counts twice"),
("P18","evals/decision/gates.py","and len(set(counted)) == len(counted) and not never","and not never","the same page broken twice passes G-A"),
("P19","evals/decision/gates.py","whole >= bars.accuracy and arabic >= bars.arabic","whole >= bars.accuracy and whole >= bars.arabic","the Arabic bar is held against all pages"),
("P20","evals/decision/gates.py","reading.fields[name][0]\n","reading.fields[name][1]\n","G-M counts strict matches"),
("P21","evals/decision/gates.py","for reading in _readings(parts, read)))\n","for reading in _readings(parts[:1], read)))\n","an invented keyword of the abstract part is not seen by G-M"),
("P22","evals/decision/gates.py","for reading in _readings(parts, read)) for parts in runs),","for reading in _readings(parts, read)) for parts in whole),","a critical error beside a lost part is not counted"),
("P23","evals/decision/gates.py"," and None not in next(iter(values)),",",","three failed runs count as stable"),
("P24","evals/decision/gates.py","Fraction(sum(field.lenient for field in typed)","Fraction(sum(field.strict for field in typed)","G-M's bar from V2's strict matches"),
("P25","evals/decision/gates.py","if page.lang in (reference.language, None)","if page.lang is not None","V2's bar takes in the pages a setup never reads"),
("P26","evals/decision/choice.py","SHARE * min(lower.burden, higher.burden))\n    return","SHARE * max(lower.burden, higher.burden))\n    return","the margin is 5% of the higher burden"),
("P27","evals/decision/choice.py","step.of(entry) - best < step.behind]","step.of(entry) - best <= step.behind]","two critical errors behind stays in"),
("P28","evals/decision/choice.py","spread / (count - 1) / count if","spread / count / count if","the standard error of a population"),
("P29","evals/decision/choice.py","all(beyond(e, best, rule.floor) for best in _lowest(single))","all(e.burden < best.burden for best in _lowest(single))","a mixed pairing is adopted for any lower burden"),
("P30","evals/decision/choice.py","row.agrees is True for","row.agrees is not False for","an item without three runs counts as stable"),
("P31","evals/decision/choice.py",'(CRITICAL, STABLE, BURDEN, FASTER, CHEAPER, EFFORT))\nRULE_R55','(CRITICAL, STABLE, BURDEN, CHEAPER, FASTER, EFFORT))\nRULE_R55',"cost decides before speed"),
("P32","evals/decision/choice.py","return gap > least and gap * gap","return gap > least or gap * gap","past one part of the margin is past the margin"),
("P33","evals/decision/readings.py","execution, score, reference) if one not in cleared}","execution, score, reference)}","an event the owner cleared still counts"),
("P34","evals/decision/readings.py",'| ({"label"} if score.labels else set())','| set()',"a label in a value is no critical error"),
("P35","evals/decision/readings.py","either = min([burden, *ways])","either = burden","either reading accepted changes nothing"),
("P36","evals/decision/readings.py","None if failed else digest.hexdigest(),","digest.hexdigest(),","failed runs can agree"),
("P37","evals/decision/verdict.py","entry_of(p, all(gate.passed for gate in gated[p])","entry_of(p, any(gate.passed for gate in gated[p])","one gate passed is enough"),
("P38","evals/costs.py",'"connect_timeout", "auth"','"connect_timeout", "timeout", "tls", "auth"',"an attempt that ran and never answered counts as free"),
("P39","evals/stored.py",'own + plan["worst_item_run_micro_usd"]','own',"a crashed run counts without the item-run it died in"),
("P40","evals/stored.py","if any(call.prompt_sha256 != prompt for call in calls_of(execution.result)):","if False:","a stopped run goes on under another prompt"),
("P41","evals/stored.py","if key in stored else value is None for key","if key in stored else True for key","a field the stored run lacks is made up unseen"),
("P42","evals/followups.py","if count > MOST_LOST}","if count >= MOST_LOST}","two lost item-runs make a setup run again whole"),
("P43","evals/runner.py","outcome.charged_micro_usd + 2 * sum(ceilings) > cap_micro_usd","outcome.charged_micro_usd + sum(ceilings) > cap_micro_usd","the cap leaves no room for the second attempt"),
("P44","evals/runner.py","MAX_TOKENS = 16_000","MAX_TOKENS = 8_000","the evaluation asks with another output cap"),
("P45","evals/runner.py",'for kind in ("abort", "infrastructure"):','for kind in ("infrastructure", "abort"):',"an outage hides an abort"),
("P46","evals/runner.py",'language = ready.reference.template if run.setup.component == "abstract" else None','language = None',"the abstract is composed without its language"),
("P47","evals/report.py","slowest = max((seconds - intercept) / count for","slowest = max(seconds / count for","the timeout proposal counts the intercept twice"),
("P48","evals/dataset.py","return None if sha256_of(root / path) == sha256 else","return None if sha256 else","a changed reference or photo is not noticed"),
("P49","evals/rescore.py","    if is_suspect(flags):","    if is_suspect(page.flags):","a rescore keeps the page's old state"),
("P50","evals/baseline.py","if any(values[name] for name in METADATA_BURDEN):","if any(values.values()):","V2's item with a guessed language alone enters B_meta"),
("P51","evals/sitting/settle.py","if given.answer == NO else set()","if given.answer != YES else set()","'cannot tell' clears a page event"),
("P52","evals/sitting/settle.py","any(event.kind in PAGE_EVENTS for event in after - before)","any(event.kind in PAGE_EVENTS for event in before - after)","a page event that the correction makes passes unseen"),
("P53","evals/sitting/corrected.py","(root / name).read_bytes() != data","(root / name).read_bytes() == b\"\"","ds@v2.1 changed after the sitting is not noticed"),
("P54","evals/sitting/cards.py","ordered = sorted(readings, key=drawn)","ordered = list(readings)","ds@v2's own reading always stands first on a card"),
("P55","evals/blind.py","if not self._hidden:\n            states","if True:\n            states","a hidden plan's totals tell which setups run again"),
("P56","evals/named.py",'blind=step == "S-15")','blind=False)',"S-15's run is scored and printed at once"),
]
def main():
    tree, py, out, n, names = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]), int(sys.argv[4]), sys.argv[5:]
    for i, f, old, new, _ in F:
        c = (tree / f).read_text(encoding="utf-8").count(old); assert c == 1 and old != new, (i, c)
    if sys.argv[-1] == "check": return print(len(F), "faults, each text found once")
    out.mkdir(exist_ok=True); jobs = queue.Queue(); rows = {}
    tests = sorted(str(p.relative_to(tree)) for p in (tree / "tests").rglob("test_*.py") if names or re.search(r"evals|blind_world|sitting", p.read_text(encoding="utf-8")))
    for f in [("P00", None, "", "", "the control: nothing planted"), *F]:
        if not names or f[0] in names: jobs.put(f)
    def work(k):
        own = out / f"w{k}"; subprocess.run(["cp", "-cR", str(tree.parent), str(own)], check=True); b = own / "backend"
        while True:
            try: i, f, old, new, what = jobs.get_nowait()
            except queue.Empty: break
            kept = None
            if f: kept = (b / f).read_bytes(); (b / f).write_text(kept.decode("utf-8").replace(old, new), encoding="utf-8")
            t = time.monotonic()
            r = subprocess.run([py, "-X", "warn_default_encoding", "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "--basetemp", str(out / f"t{k}"), *tests], cwd=b, capture_output=True, text=True, encoding="utf-8", env={"PATH": "/usr/bin:/bin:/opt/homebrew/bin", "HOME": str(own), "PYTHONDONTWRITEBYTECODE": "1"})
            if kept: (b / f).write_bytes(kept)
            hit = re.findall(r"^(?:FAILED|ERROR) (\S+?)(?: - .*)?$", r.stdout, re.M); last = [x for x in r.stdout.splitlines() if re.search(r"passed|failed|error", x)][-1:]
            rows[i] = f"{i} {'MISSED' if r.returncode == 0 else 'caught' if r.returncode == 1 else 'EXIT %d' % r.returncode} {time.monotonic() - t:5.1f}s {what} | {f} | {(hit or last or ['?'])[0]}"; print(rows[i], flush=True)
        shutil.rmtree(own); shutil.rmtree(out / f"t{k}", ignore_errors=True)
    ts = [threading.Thread(target=work, args=(k,)) for k in range(n)]; [t.start() for t in ts]; [t.join() for t in ts]
    print("missed:", *sorted(i for i, r in rows.items() if " caught " not in r and i != "P00"))
main()
```

- `faults2_run.py` (AC-3: runs the list, `near` or `together`; `together` without ids is the untouched suite; 33 lines; SHA-256 6a6fff475f7d3784…)

```python
"""Runs faults2.py's list, nearest test files first (stage 1, -x), one fault a time in a scratch copy.
usage: faults2_run.py <backend of the scratch tree> <venv python> <out dir> <workers> near <ids...> | together <ids...>
`together` plants all the named faults in one tree and runs the whole suite in parallel parts: green means that every one of them is missed."""
import pathlib, queue, re, shutil, subprocess, sys, threading, time
text = pathlib.Path(__file__).with_name("faults2.py").read_text(encoding="utf-8"); scope = {}
exec(text[text.index("F = ["):text.index("def main")], scope); F = {f[0]: f for f in scope["F"]}
NEAR = {"evals/scoring": "unit/test_eval_scoring unit/test_words unit/test_eval_references integration/test_decision_command", "evals/abstract_metric": "unit/test_abstract_metric unit/test_eval_scoring", "evals/item_scores": "unit/test_eval_report integration/test_decision_command integration/test_eval_ds_v2_runs", "evals/decision/": "unit/test_decision_choice unit/test_decision_gates unit/test_decision_extras integration/test_decision_command integration/test_sitting_scoring integration/test_eval_blind_runs", "evals/costs": "unit/test_eval_costs integration/test_eval_ab_runs integration/test_eval_runner", "evals/stored": "unit/test_eval_blind integration/test_eval_ab_runs integration/test_eval_blind_runs", "evals/followups": "unit/test_decision_gates integration/test_eval_blind_runs", "evals/runner": "unit/test_eval_ab integration/test_eval_runner integration/test_eval_ab_runs integration/test_eval_ds_v2_runs", "evals/report": "unit/test_eval_report unit/test_eval_stats", "evals/dataset": "unit/test_eval_dataset unit/test_ds_v2_write", "evals/rescore": "integration/test_eval_ds_v2_runs integration/test_eval_ab_runs integration/test_decision_command", "evals/baseline": "unit/test_eval_baseline", "evals/sitting": "unit/test_sitting_answers unit/test_sitting_blind unit/test_sitting_page integration/test_sitting_scoring integration/test_sitting", "evals/blind": "unit/test_eval_blind integration/test_eval_blind_runs", "evals/named": "unit/test_eval_named integration/test_eval_blind_runs"}
tree, py, out, n, how, ids = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]), int(sys.argv[4]), sys.argv[5], sys.argv[6:]
def plant(b, i):
    _, f, old, new, _ = F[i]; t = (b / f).read_text(encoding="utf-8"); assert t.count(old) == 1, i; (b / f).write_text(t.replace(old, new), encoding="utf-8"); return f, t
def pytest(b, base, tests, *more): return subprocess.run([py, "-X", "warn_default_encoding", "-m", "pytest", "-q", *more, "-p", "no:cacheprovider", "--basetemp", str(base), *tests], cwd=b, capture_output=True, text=True, encoding="utf-8", env={"PATH": "/usr/bin:/bin:/opt/homebrew/bin", "HOME": str(b.parent), "PYTHONDONTWRITEBYTECODE": "1"})
hits = lambda r: re.findall(r"^(?:FAILED|ERROR) (tests/\S+)", r.stdout, re.M)
last = lambda r: [x for x in r.stdout.splitlines() if re.search(r"\d+ (passed|failed|error)", x)][-1:]
shutil.rmtree(out, ignore_errors=True); out.mkdir(); jobs = queue.Queue(); missed = []
def near(k):
    own = out / f"w{k}"; subprocess.run(["cp", "-cR", str(tree.parent), str(own)], check=True); b = own / "backend"
    while True:
        try: i = jobs.get_nowait()
        except queue.Empty: return
        f, kept = plant(b, i); t = time.monotonic(); r = pytest(b, out / f"t{k}", [f"tests/{x}.py" for x in next(v for m, v in NEAR.items() if f.startswith(m)).split()], "-x"); (b / f).write_text(kept, encoding="utf-8")
        state = {0: "missed near", 1: "caught"}.get(r.returncode, f"EXIT {r.returncode}"); missed.extend([i] * (r.returncode == 0)); print(i, state, f"{time.monotonic() - t:.0f}s", F[i][4], "|", f, "|", *(hits(r) or last(r) or r.stdout.splitlines()[-1:])[:1], flush=True)
def part(k, files, res): res[k] = pytest(out / "all" / "backend", out / f"t{k}", files)
if how == "near":
    for i in ids: jobs.put(i)
    ts = [threading.Thread(target=near, args=(k,)) for k in range(n)]
else:
    subprocess.run(["cp", "-cR", str(tree.parent), str(out / "all")], check=True); b = out / "all" / "backend"; res = {}
    for i in ids: plant(b, i)
    files = sorted((str(p.relative_to(b)) for p in (b / "tests").rglob("test_*.py")), key=lambda p: -(b / p).stat().st_size); ts = [threading.Thread(target=part, args=(k, files[k::n], res)) for k in range(n)]
[t.start() for t in ts]; [t.join() for t in ts]
if how == "near": print("missed near:", *sorted(missed))
else: print("together", *ids, "|", *(x for k in sorted(res) for x in last(res[k])), "|", *(h for r in res.values() for h in hits(r)))
shutil.rmtree(out)
```

- `probe_missed.py` (F22, F23; 30 lines; SHA-256 58f6a1136d1e6cdc…)

```python
"""What the missed faults change, on made-up numbers. Run in the backend folder of a clean and of a planted tree: PYTHONPATH=. python probe_missed.py"""
from fractions import Fraction
from types import SimpleNamespace as N
from evals.baseline import Baseline, V2Field
from evals.decision import readings
from evals.decision.choice import Entry, Row, beyond
from evals.decision.gates import bars_of
from evals.runner import verdict
from evals.scoring import score_field
from evals.stored import _reads_back
from libtool.provider.types import Code
from tests.decision_synthetic import A_X, A_Y, M_X, M_Y, MIXED, X, World
w = World()
for item, side in (("item01", M_X), ("item02", M_X), ("item03", A_X)): w.part(side, item, 1, seconds=300.0)
w.measured_again(M_X, A_X)
for item in ("item01", "item02", "item03", "item04"): w.part(M_X, item, 1, second=True, seconds=300.0)
print("P15 the mixed pairing passed G-L the first time (2 slow item-runs) and passes now:", w.gates(MIXED)["G-L"], "| the other failed twice:", not w.gates(X)["G-L"])
w = World(); w.reads(M_X, "item01", 1, events=frozenset({"wrong_year"})); w.part(A_X, "item01", 1, state="lost")
print("P22 critical errors of a pairing with a wrong year beside a lost abstract:", w.entry(X).critical)
v2 = Baseline((), tuple(V2Field(f"item{n:02d}", score_field("college", "Alpha", "alpha" if n < 10 else "beta", scored=True)) for n in range(1, 11)), ())
print("P24 G-M's bar where V2 has 9 of 10 leniently and 0 strictly:", bars_of(v2, {}).fields)
entry = lambda burden: Entry(X, True, {f"item{n:02d}": Row(Fraction(burden), Fraction(burden), 0, True, (1.0,), Fraction(1)) for n in range(1, 16)})
print("P26 100 against 105.1 characters an item, past the margin of 5% of the lower:", beyond(entry(100), entry("105.1"), 1))
execution = N(item_run=N(item="item01", setup=N(name="s"), repeat=1), result=N(metadata=None, abstract=N(outcome="ok", pages=())), verdict="scored")
readings.score_execution = lambda *a, **k: N(burden=4, fields=(), pages=(), labels=(), wrong_year=False, keywords_invented=False); readings.output_values = lambda *a: {"abstract": "Beta", "keywords": None}
truth = N(references={"item01": N(item="item01", abstract="Alpha", keywords=None, pages=())}, subtitles={}, either={"item01": ("Alpha", "Beta")}, accepted={})
print("P35 characters to fix with either draft's reading, where the output is the other draft's:", readings.read(execution, truth, None, ()).either)
print("P41 a stored run that lacks a field now set to 5 reads back as it was stored:", _reads_back({"a": 1}, {"a": 1, "b": 5}))
page = lambda code: N(call=N(attempts=[N(classification=N(code=code, retry_after_s=None))]))
print("P45 one page met an outage, the other a refused key:", verdict(N(metadata=None, abstract=N(pages=(page(Code.PROVIDER_UNREACHABLE), page(Code.PROVIDER_AUTH)))))[0])
```

- `probe_deletion.py` (F21, made-up words; 7 lines; SHA-256 1a19023413c65254…)

```python
"""F: a dropped line that longest_deletion_run does not see. Made-up words only. Run in <tree>/backend with the venv's python."""
from evals.scoring import longest_deletion_run, score_page
w = lambda *n: [f"alpha{i}" for i in n]
ref = w(*range(1, 41)); ref[9] = ref[15] = "same"          # words 11 to 20 are one printed line; the word before it stands in it again
out = ref[:10] + ref[20:]
print("line of 10 words dropped, no word repeated:", longest_deletion_run(w(*range(1, 41)), w(*range(1, 11), *range(21, 41))))
print("the same line dropped, the word before it repeated inside it:", longest_deletion_run(ref, out), "checks", score_page(" ".join(ref), " ".join(out), looped=False, deciding_share=0.7).catastrophic)
```

- `probe_dropped.py` (F21, how often; 18 lines; SHA-256 d42a7d79e14bde3d…)

```python
"""F21's rate: a stretch of n words cut out of each page of ds@v2.1, and what longest_deletion_run then finds. Real text stays in memory; counts only.
usage: PYTHONPATH=<tree>/backend python probe_dropped.py <repo root>"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from evals.abstract_metric import normalize_for_scoring
from evals.scoring import longest_deletion_run, page_operand, word_tokens
def one(path):
    out = []
    for p in json.loads(Path(path).read_text(encoding="utf-8"))["abstract_pages"]:
        w = word_tokens(normalize_for_scoring(page_operand(p["header"], p["text"], p["keywords"])))
        for n in (8, 10, 12):
            for at in range(0, len(w) - n + 1, 6): out.append((n, longest_deletion_run(w, w[:at] + w[at + n:])))
    return out
if __name__ == "__main__":
    files = sorted(str(p) for p in Path(sys.argv[1], "eval/ds-v2.1").glob("*/expected.json"))
    with ProcessPoolExecutor(5) as pool: rows = [x for r in pool.map(one, files) for x in r]
    for n in (8, 10, 12): z = [f for k, f in rows if k == n]; print(f"{n} words cut: {len(z)} places, reported shorter {sum(f < n for f in z)}, under 8 (the check stays silent) {sum(f < 8 for f in z)}")
```

- `hashes.sh` (AC-10; 7 lines; SHA-256 c71bcbfa2414d3bc…)

```sh
#!/bin/zsh
# usage: hashes.sh <outdir>; run at the repo root. Same lists as round 1 (r62, AC-10).
mkdir -p "$1"
git ls-files -z | tr '\0' '\n' | grep -vE '^(CLAUDE\.md|CLAUDE_V3\.md|CLAUDE_V3_BUILT\.md|CLAUDE_V3_HISTORY_2026Q4\.md)$' | LC_ALL=C sort | tr '\n' '\0' | xargs -0 shasum -a 256 > "$1/tracked.txt"
{ find eval/local data -type f; find eval/runs -type f -path '*/raw/*'; } | LC_ALL=C sort -u | tr '\n' '\0' | xargs -0 shasum -a 256 > "$1/untracked.txt"
wc -l "$1"/*.txt
shasum -a 256 "$1"/*.txt
```

## [S-17 FINDINGS] 2026-12-27 — The independent review after P1: 24 findings stand, none severe; D-36 holds; P1's exit criteria are met

The owner's page.

- What was found: three sessions that wrote none of this code read it, tried to break it and counted the model decision again. They
  listed 27 possible faults. The third session tried to prove each one wrong: 24 are real, 1 is not a fault (it was decided long
  ago), 2 stay open (one waits for the owner's choice, the other changes nothing). None is severe.
- What is safe:
  - The model decision. Every number behind it came out the same when counted by separate code. One caution is not new: on these 15
    items Opus and Sonnet are level, 8 against 9 characters to fix in 45 readings, so the choice stays provisional until new photos.
  - The values. In S-15's runs of the chosen setup no year was wrong and nothing was invented.
  - The key. No fault shows it in normal use. Five of its protections work but have no test that would notice their loss.
  - The docs. 119 numbers traced, all right; one more, in the text about V2's results, is wrong and decides nothing.
- What must be repaired, and when:
  - Before S-40's paid run (8 findings): the measuring tool. Its S-15 rules hang on that step's name, so S-40 would run under others;
    one check can overlook a dropped line, about 1 in 22 of the 8-word ones; and rules that work have no test.
  - Before librarians use the app (15 findings), each inside a step already planned: a missed warning for a duplicate with a very
    long title, network failures counted as free, a calendar mark lost in a rare print, and smaller ones.
  - Later (2 findings and five sentences of the docs).
- P1's exit criteria: all five met, the last one by this round, so P1 ends when PR #35 is merged.

1. The 27 findings, attacked. Ratings on AC-8's scale; groups: A before S-40's paid run, B before librarians use the app, C later.

| F | Verdict | Rating: first → final | Group | Row | What the attack showed |
|---|---|---|---|---|---|
| F1 | stands | M → L | B, S-22 | I-65 | Reproduced: 3 requests, 2 log lines, no result. A body cut short is classified, and TLS protects the body, so only a device that opens TLS can cause it |
| F2 | stands | M | B, S-22 | I-66 | A timeout, then an answer: attempts [none, 3,664], call 3,664; two timeouts: 0. The attempts keep "none", so the fact is not lost |
| F3 | stands | M | B, S-23 | I-67 | 838 of 1,000 synthetic pairs of 200 to 330 characters fall under 0.90, 0 without autojunk; of 1,000 under 200 characters, 0. No real title is that long yet (131; 166) |
| F4 | stands, narrower | M | B, S-22 | I-68 | "G", the words, a no-break space and a direction mark lose the marker; A.D., C.E., AH and AD keep it. A marker printed before the digits falls: §2 keeps the one printed after them |
| F5 | stands | M → L | B, S-22 | I-69 | 8 forms without a space unflagged, their spaced forms flagged; none among the 522 names of S-15's runs. A second net only: the reviewer sees the name |
| F6 | unsure | M | B, S-22 | I-70 | Reproduced, and the code does what §4.4 says; the prompt itself tells the model to answer no_text there. Whether that is wanted is the owner's to say |
| F7 | stands, narrower | M → L | B, S-18 | I-71 | Only a line break in the process environment, which R-11 forbids; from backend/.env it is refused, and other odd characters give a clean PROVIDER_AUTH. The part shows in a full traceback, not in the error's own text |
| F8 | stands | M | A | I-72 | 5 faults rebuilt from their description, all 1,893 tests green, each changes what the code does |
| F9 | stands | M | B, S-22 | I-73 | 3 rebuilt, as F8 |
| F10 | stands | L | C | I-74 | 7 rebuilt, as F8 |
| F11 | stands | L | B, S-22 | I-75 | 502 and 503 with `overloaded_error`: 2 attempts; with `api_error`: 1. D-34's accepted table names both statuses as never |
| F12 | stands | L | B, S-18 | I-76 | UTF-16: a raw UnicodeDecodeError. UTF-8 with a mark at the start is fine |
| F13 | stands | L | B, S-18 | I-77 | Accepted; the proxy's URL is refused there |
| F14 | stands | L | B, S-19 | I-78 | 2**70 raises, 2**40, 3, 0 and -1 do not; 11 of 4,000 wrong passwords pass a 1-byte hash; an empty hash fails as it should |
| F15 | stands as a fact | L | B, S-23 | I-79 | All four signs go out as they are. R-17 and V2 speak for it, Excel against it: the owner's choice |
| F16 | stands | L | A | I-80 | A second call that hit a bug: exit 4, one line, nothing of the first, paid call |
| F17 | stands | L | C | I-81 | All five seen |
| F18 | stands | L | B, S-18 | I-82 | 2 imports planted against R-25: all tests green. No such import today |
| F19 | falls | L → none | — | — | Decided: 0.90 stays in the module until S-23 (Q8 of `[DOC r8]`, S7 of `[DOC r9]`), the crop's parts are the method's own (`[DOC r14]`), the password length is I-07's |
| F20 | stands, narrower | L | B, S-18 | I-83 | A third party's `%` argument is printed; the app's own form (`extra=`) is not |
| F21 | stands | M | A | I-84 | 10 words dropped, 6 reported. Unseen: 37 of 809 cuts of 8 words, 26 of 803 of 10, 16 of 796 of 12. §3.2's letter is kept ("a" shortest alignment), its purpose is not |
| F22 | stands | M | A | I-85 | 4 planted with F23's 3: all tests green, each changes a result |
| F23 | stands | L | A | I-86 | as F22 |
| F24 | stands | M | A | I-87 | Dry runs of both names: caps $10 and $40, a common cap and the "blind" line for S-15 alone; the follow-up refuses S-40. New: both names print the same plan id |
| F25 | stands | L | A | I-88 | Every key of run.json listed; it does hold the crop, the SDK, the service tier and the geography |
| F26 | stands | L | A | I-89 | Both seen |
| F27 | unsure | L → none | — | — | Three readings of the lost script give 39% and 34%, 35% and 29%, 40% and 36%; published 32% and 30%. The second comes nearest, 3 points and 1 point off where chance is 1.2 points at 1,500 draws; none settles it. It decides nothing |

2. The docs traced (AC-7).
- Numbers: 64 of S-15's runs, both datasets and their manifests (`trace_numbers.py`) and the 55 cells of CLAUDE_V3_BUILT §3.4's table
  (`trace_table.py`, against round 2's recount run again), 0 different. D-36's row, §3.3's baselines, §3.4's text and §4.6's timeout
  proposals read beside the reports: all as published but T1. §3.3's 13 misses that "hold the right words" do, by words.
- Claims of §4: 45 names and classes, 4 frozen hashes and what the tests pin, both schemas, every setting and each of 22 rows of the
  classifier asked of the code (`trace_claims.py`, `probe_doc.py`); the rest read beside it.
- Commands: 22 of §4.2 run in the scratch copy (ruff twice, mypy, pytest, the photo check, five dry runs of evals.run, evals.decision
  twice, evals.sitting five times, evals.rescore three times, evals.baseline twice). The decision, run again, wrote the same scores.json
  and report. `uv sync --locked --dry-run` would change nothing. Not run, since they pay: the live check, the smoke, any `--confirm`.
- Wrong, out of date or imprecise:

| T | Where | It says | It is |
|---|---|---|---|
| T1 | CLAUDE_V3_BUILT §3.3 | item04's page: 8 words in a row missing | 11 over every best alignment (F21); 8 is what the metric printed. The page fails either way |
| T2 | CLAUDE_V3_BUILT §4.6; D-34 | no second attempt for 502 and 503 | one when the body says `overloaded_error` (F11) |
| T3 | CLAUDE_V3_BUILT §4.4 | a title, rank or degree in a name is flagged | not when written without a space (F5) |
| T4 | CLAUDE_V3_BUILT §4.2 | the sitting's `serve` and `find` as commands to use | both refuse since the scoring; only `write`'s refusal is told |
| T5 | CLAUDE_V3_BUILT §4.4, §4.6 | the body cap at the API, the original's deletion, JOB_DEADLINE_EXCEEDED, "the UI says" | plan text in the as-built file: no code holds them yet (S-20 to S-22, S-27) |
| T6 | CLAUDE_V3 §3.5 | a run's folder holds the settings fingerprint | in part (F25) |
| T7 | CLAUDE_V3 §6, P1's criteria | evidence on ds@v2 | the deciding numbers are on ds@v2.1, ds@v2 corrected, as the S-15 spec fixed before the run |
| T8 | CLAUDE_V3_BUILT §4.6 | the classifier reads message prefixes | an image refusal is found by the word "image" anywhere in the message, on purpose (`[DOC r26]`) |

3. P1's exit criteria (§6).

| Criterion | Met | Evidence |
|---|---|---|
| The indicative evaluation reported | yes | s04-smoke-20261116T064411Z and s37-full-20261117T054335Z, each with its report; `[DOC r35]`, `[DOC r38]` |
| The setups carried to S-14 recorded | yes | C1 (a) of `[DOC r39]`: all 11 |
| The model decision record accepted under the pre-registered rule, with [eval, live] evidence on ds@v2 | yes | D-36, accepted on 2026-12-26 (`[DOC r60]`); 564 live calls; the rules committed before the run. The deciding numbers are on ds@v2.1 (T7). On ds@v2 every pairing passes too, but the rules pick a Sonnet one, as D-36's record says |
| field-contract@v2, prompts v1 and schemas v1 frozen | yes | §2's version line; the four hashes made again and pinned by tests |
| S-17's findings recorded as I-rows | yes, with this round | I-65 to I-90 |

4. The repairs. Counted lines, tests included, estimated; S-15's two build rounds came out at about two and four times theirs.

| Group | Findings | Where | Rough size |
|---|---|---|---|
| A, before S-40's paid run | F8, F16, F21 to F26 | S-40's build without a call, beside I-64 | about 700 lines, two rounds |
| B, before librarians use the app | F1 to F7, F9, F11 to F15, F18, F20 | inside S-18 (about 200), S-19 (40), S-22 (430), S-23 (70) | about 750 lines, no round of their own |
| C, later | F10, F17; T1, T4, T5, T7, T8 | with the step that next opens each file; the sentences at the next kickoff | about 200 lines |

5. Not verified: ds@v2 against the photos (none opened; I-58); anything live; how often a librarian will meet F4, F6 or F15, since the
  15 items hold none; that a TLS-opening device damages a body as F1 needs; CI on this round's commit.

## [DOC r64] 2026-12-27 — S-17 round 3 of 3: every finding attacked, the docs traced, P1's exit criteria; 26 issue rows; S-17 In review

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-17-p1-review at fa2b1f8 (the r63 commit), equal to its origin branch,
  clean, docs at r63. `git fetch`: `origin/v3` still 75f75f5, so no merged step to record and nothing to archive. PR #35 open, a
  Draft; both CI jobs green on fa2b1f8 (read with `gh`).
- State changes: S-17 In progress → In review. Next stays S-18 by the lint's rule; S-40 is taken by prompt right after S-17.
- Owner decisions: none new. The prompt fixes the three repair groups and asks for a rough size of each. Conflicts looked for: none.
- How: a new session on Opus 5.6 that wrote neither the code nor rounds 1 and 2. The scratch copy was `git archive` of fa2b1f8,
  with the runs' raw/ copied in for §4.2's commands; synthetic data for every probe; V2's database opened read-only for the lengths of its titles; no
  provider call, no key, no photo opened by eye, backend/.env not read. The untouched suite passed first (1,893). Run again later with
  §4.2's flag, one test failed on a link to the venv that this session had put into the copy; without the link it passes.
- Results: `[S-17 FINDINGS]`.
- Dismissed: F19 — each constant was decided and has its step (`[DOC r8]`, `[DOC r9]`, `[DOC r14]`, I-07, I-10). F27 — it decides
  nothing, the script is lost, and one reading comes near the published numbers. CLAUDE_V3_BUILT §4.4 naming
  field-contract@v1 for the schema — §2 says that such a citation still binds. evals.decision's second run in the scratch copy — a
  check, no new decision. Known already and not counted: I-22, I-23, I-28, I-50, I-58, I-62 to I-64, S-16's leftovers.
- Questions raised in the report (the owner's answers come with the next prompt):
  - Q1 Group A's repairs: (a) in S-40's build without a call, two rounds (recommended); (b) a fix step of its own before S-40; (c) only
    F21 and F24 before the paid run, the rest later.
  - Q2 F4, a calendar marker the code does not know: (a) keep every marker printed after the year, the words too (recommended); (b)
    "G" and the invisible marks only, the words dropped but flagged; (c) as it is.
  - Q3 F6, a page with the keywords alone: (a) a good page: the abstract is shown and the page flagged (recommended); (b) withheld, as now.
  - Q4 F15, a value that Excel reads as a formula: (a) the value exact, a note for Excel users (recommended); (b) a sign in front of it in
    the CSV alone.
  - Q5 The docs' sentences T1, T4, T5, T7 and T8: (a) corrected at the next kickoff (recommended); (b) left.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §6 row S-17, the S-40 outline; §7 owner queue, I-65 to I-90 added; §9 S-17 STATUS.
  CLAUDE_V3_BUILT: header. This file: `[S-17 FINDINGS]`, this entry. Current-truth updates: none; the false sentences wait for Q5.
- AC-10: `git status --short` names the four docs alone. The hash lists before (05:19:34Z) and after are equal, and equal to rounds 1
  and 2: 423 tracked files (746d2733916f6268…) and 379 of eval/local/, data/ and the runs' raw/ (21a091e8c75a45a0…). The scratch copies
  and the planted faults are deleted; the scripts' text is below.
- Documentation domains: none read this round.
- R-12 (reported, never a stop): docs 201 counted lines (CLAUDE.md 2, CLAUDE_V3.md 61, CLAUDE_V3_BUILT.md 2, this file's two entries 136) of the
  spec's about 300, and 400 lines of scripts as text, kept because a repair starts
  from the case that fails (R-28) and round 1's scripts were lost; no code, no test.
- Size at the end: CLAUDE_V3.md 145,438 bytes and 1,122 lines, over its 125 KB budget and its 135 KB limit (allowed inside a step; the next kickoff
  resolves it); CLAUDE_V3_BUILT.md 38,892 bytes; CLAUDE.md 19,914 bytes; this file 8,770 lines.
- Scripts. None holds a value, a name or a title of a thesis; the names in the probes are made up. `[DOC r63]`'s command takes them out
  again when its heading reads "## [DOC r64]". They need the venv's Python and a `git archive HEAD` unpacked in a scratch folder;
  `faults3.py` also reads round 2's `faults2.py` beside it (../r2/).

- `probe_app.py` (F1, F2, F4 to F7, F11 to F15, F20; 136 lines; SHA-256 ee31f40c078c7165…)

```python
"""S-17 round 3: F1 to F20 of [DOC r62] reproduced by a session that did not make them. Synthetic data, no network, no key.
usage: in <scratch tree>/backend: PYTHONPATH=.:tests/integration python -X warn_default_encoding probe_app.py"""
import asyncio, gzip, io, json, logging, random, re, sys, tempfile, contextlib
from decimal import Decimal
from pathlib import Path
import httpx2
from PIL import Image
import fake_api as fa
from libtool.extraction.flags import metadata_flags, page_flags, FlagName, is_suspect
from libtool.extraction.compose import compose_metadata
from libtool.extraction.service import ExtractionService, ItemImages
from libtool.extraction.year import compose_year
from libtool.extraction.validators import validate_metadata, validate_page
from libtool.images.normalize import ImageRole, normalize_image
from libtool.observability.logs import configure_logging, reset_logging
from libtool.provider.adapter import Adapter
from libtool.provider.client import build_client
from libtool.settings import load_settings, SettingsError
def head(x): print(f"\n== {x}")
def photo(role, s):
    b = io.BytesIO(); Image.effect_noise((900, 1200), 40).convert("RGB").save(b, format="JPEG"); return normalize_image(b.getvalue(), role, s.images)
S = fa.provider_settings()
IM = ItemImages(photo(ImageRole.TITLE_PAGE, S), None, {0: photo(ImageRole.ABSTRACT_PAGE, S), 1: photo(ImageRole.ABSTRACT_PAGE, S)})
META = json.dumps(dict(title_main="Alpha study", title_separator=None, title_subtitle=None, title_parallel=None, author="Sam Doe", supervisors=["Ann Roe"], date_printed="2024", college_forms=["College of Tests"], department_forms=["Department of Probes"]))
page = lambda text, kw=None, st="transcribed": json.dumps(dict(page_status=st, header=None, text=text, keywords=kw))
LONG = " ".join(f"word{i} thing{i}" for i in range(60))
def service(routes, settings=S):
    api = fa.RoutedAPI(routes); log = io.StringIO(); configure_logging(settings, stream=log)
    async def run():
        c = build_client(settings, transport=api.transport(), environ={})
        async def nosleep(_): return None
        try: return await ExtractionService(Adapter(settings, c, rng=fa.seeded_rng(), sleep=nosleep), settings.extraction).extract(IM)
        finally: await c.close()
    try: r = asyncio.run(run()); err = None
    except BaseException as e: r, err = None, e
    finally: reset_logging()
    return r, err, [json.loads(x) for x in log.getvalue().splitlines()], api
def leaves(e): return [y for x in e.exceptions for y in leaves(x)] if isinstance(e, BaseExceptionGroup) else [e]

head("F1 a damaged gzip body")
def damaged(cut):
    raw = gzip.compress(json.dumps(fa.message(META)).encode()); raw = raw[:20] + b"\x00\xff\x13" * 9 + raw[47:] if not cut else raw[:len(raw)//2]
    async def answer(_): return httpx2.Response(200, headers={"content-encoding": "gzip", "content-type": "application/json", "request-id": "req_s"}, stream=Body(raw))
    return answer
class Body(httpx2.AsyncByteStream):
    def __init__(self, b): self.b = b
    async def __aiter__(self): yield self.b
for name, cut in (("damaged", False), ("cut short", True)):
    r, err, log, api = service({"Title page": [damaged(cut)] * 2, "Abstract page 1": [fa.ok(page(LONG))], "Abstract page 2": [fa.ok(page(LONG))]})
    print(name, "| result", None if r is None else (r.metadata.outcome, r.metadata.code, r.abstract.outcome), "| raised", [type(e).__name__ + " <- " + type(e.__cause__).__name__ for e in leaves(err)] if err else None, "| requests", len(api.requests), "| log lines", len(log), [x["fields"].get("label") for x in log])

head("F2 the cost of a call whose first attempt timed out")
r, _, _ = fa.run_call([httpx2.ReadTimeout("synthetic"), fa.ok()]); print("attempt costs", [a.cost_micro_usd for a in r.attempts], "call cost", r.cost_micro_usd)
r, _, _ = fa.run_call([httpx2.ReadTimeout("s"), httpx2.ReadTimeout("s")]); print("both timed out: attempt costs", [a.cost_micro_usd for a in r.attempts], "call cost", r.cost_micro_usd)

head("F4 the year")
for d in ("1445H - 2024G", "1445هـ - 2024م", "1445 هجري - 2024 ميلادي", "1445 هجرية", "هـ1445", "1445\u200fهـ", "2024 G", "2024 A.D.", "2024 C.E.", "1445 AH / 2024 AD", "1445\u00a0هـ"):
    y = compose_year(d); f = [x.name.value for x in metadata_flags(validate_metadata(dict(title_main="x", date_printed=d)), rules=S.extraction.flags) if x.field == "year"]; print(ascii(d), "->", ascii(y), f)

head("F5 titles and degrees without a space")
for a in ("د. محمد", "د.محمد", "د/محمد", "أ.د/محمد", "أ.د. محمد", "Dr. John", "Dr.John", "Prof.Dr. John Smith", "Smith, PhD", "Smith,PhD", "م.محمد", "Smith (PhD)", "Smith,MSc"):
    m = metadata_flags(validate_metadata(dict(title_main="x", author=a)), rules=S.extraction.flags); print(ascii(a), any(x.name is FlagName.LABEL_LEAK and x.field == "author" for x in m))

head("F6 a second page with keywords alone")
for st, text in (("transcribed", None), ("no_text", None), ("transcribed", "")):
    r, err, log, _ = service({"Title page": [fa.ok(META)], "Abstract page 1": [fa.ok(page(LONG))], "Abstract page 2": [fa.ok(page(text, "one, two, three", st))]})
    print(st, repr(text), "| abstract", r.abstract.outcome, "| pages", [(p.outcome, str(p.code)) for p in r.abstract.pages], "| shown", r.abstract.result is not None)

head("F7 a key that no header can carry")
def key_case(name, key, env_file):
    try:
        if env_file:
            with tempfile.TemporaryDirectory() as d:
                p = Path(d, ".env"); p.write_text(f"PROVIDER_API_KEY={key}\n", encoding="utf-8"); s = load_settings(fa.BACKEND / "settings.toml", p, {})
        else: s = load_settings(fa.BACKEND / "settings.toml", None, {"PROVIDER_API_KEY": key})
    except SettingsError as e: return print(name, "refused:", e.problems)
    r, err, log, api = service({"Title page": [fa.ok(META)], "Abstract page 1": [fa.ok(page(LONG))], "Abstract page 2": [fa.ok(page(LONG))]}, s)
    e = leaves(err)[0] if err else None; text = ""
    if e is not None:
        seen, chain = e, []
        while seen is not None: chain.append(seen); seen = seen.__cause__ or seen.__context__
        import traceback; text = "".join(traceback.format_exception(e))
        from libtool.observability.redact import redact_text
        shown = redact_text(text, known_secrets=(key,)); tail = "TAILPART9"
        print(name, "| accepted; raised", [type(c).__name__ for c in chain], "| requests", len(api.requests), "| log lines", len(log), "| after the redaction the text still holds the key's last part:", tail in shown)
    else: print(name, "| accepted; no error", r.metadata.outcome)
K = "-".join(["sk", "ant", "test", "z" * 24])
key_case("line break, process environment", K + "\nTAILPART9", False)
key_case("line break, backend/.env", K + "\nTAILPART9", True)
key_case("zero-width space at the end, backend/.env", K + "TAILPART9\u200b", True)
key_case("zero-width space inside, process environment", K[:20] + "\u200b" + "TAILPART9", False)
key_case("a comment after the key, backend/.env", K + "TAILPART9   # the dev key", True)

head("F11 502 and 503 with overloaded_error")
for st, ty in ((502, "overloaded_error"), (503, "overloaded_error"), (502, "api_error"), (503, "api_error"), (529, "overloaded_error"), (500, "overloaded_error")):
    r, f, w = fa.run_call([fa.error(st, ty), fa.ok()]); print(st, ty, "attempts", len(r.attempts))

head("F12 F13 settings files")
base = (fa.BACKEND / "settings.toml").read_text(encoding="utf-8")
def load(toml=None, env=None, enc="utf-8"):
    with tempfile.TemporaryDirectory() as d:
        t = Path(d, "settings.toml"); t.write_bytes((toml or base).encode(enc if toml else "utf-8")); e = None
        if env is not None: e = Path(d, ".env"); e.write_bytes(env.encode(enc))
        try: return load_settings(t, e, {})
        except BaseException as x: return f"{type(x).__name__}: {str(x)[:90]}"
print("env utf-16:", load(env=f"PROVIDER_API_KEY={K}\n", enc="utf-16")); print("toml utf-16:", load(toml=base, enc="utf-16")); print("env utf-8 with BOM:", type(load(env=f"\ufeffPROVIDER_API_KEY={K}\n")).__name__)
s = load(env=f"PROVIDER_API_KEY={K} # note\n"); print("a comment after the value becomes part of the key:", s.provider_api_key.get_secret_value().endswith("# note"))
with tempfile.NamedTemporaryFile("w", suffix=".pem", encoding="utf-8") as ca:
    ca.write(fa.SYNTHETIC_CA); ca.flush(); s = load(toml=f'provider_ca_file = "{ca.name}"\n' + base); print("provider_ca_file in settings.toml:", "accepted" if not isinstance(s, str) else s)
    s = load(toml=f'provider_proxy_url = "http://127.0.0.1:9"\n' + base); print("provider_proxy_url in settings.toml:", "accepted" if not isinstance(s, str) else s)

head("F14 stored hashes")
import base64, hashlib
from libtool.auth.passwords import hash_password, verify_password
h = hash_password("synthetic-pass"); sch, n, r_, p, salt, hh = h.split("$")
for name, n2 in (("n = 2**40", 2**40), ("n = 2**70", 2**70), ("n = 3", 3), ("n = -1", -1), ("n = 0", 0)):
    try: print(name, verify_password("synthetic-pass", "$".join([sch, str(n2), r_, p, salt, hh])))
    except BaseException as e: print(name, "raises", type(e).__name__)
one = hashlib.scrypt(b"synthetic-pass", salt=base64.b64decode(salt), n=2**4, r=8, p=1, dklen=1); enc = "$".join([sch, "16", "8", "1", salt, base64.b64encode(one).decode()])
print("1-byte hash: wrong passwords accepted", sum(verify_password(f"wrong-{i}", enc) for i in range(4000)), "of 4000")
enc0 = "$".join([sch, "16", "8", "1", salt, ""])
try: print("empty hash part:", verify_password("anything", enc0))
except BaseException as e: print("empty hash part raises", type(e).__name__)

head("F15 a value that Excel reads as a formula")
from libtool.records.export_csv import records_to_csv
print([c for c in records_to_csv([dict(id=1, title="=1+1", author="-x", abstract="@y", year="+2")]).splitlines()[1].split(",") if c[:1] in "=+-@"])

head("F20 a log stream that fails")
class Broken(io.StringIO):
    def write(self, *_): raise OSError("disk full")
err = io.StringIO(); configure_logging(fa.provider_settings(), stream=Broken())
with contextlib.redirect_stderr(err): logging.getLogger("third.party").warning("sent %s", fa.KEY)
reset_logging(); print("the made-up key stands in stderr:", fa.KEY in err.getvalue()); err = io.StringIO(); configure_logging(fa.provider_settings(), stream=Broken())
with contextlib.redirect_stderr(err): logging.getLogger("libtool.provider").info("provider attempt", extra={"note": fa.KEY})
reset_logging(); print("the app's own form (extra=):", fa.KEY in err.getvalue())
```

- `probe_more.py` (F3, F7, F16, F18; 90 lines; SHA-256 b82c0a257408c6e6…)

```python
"""S-17 round 3: F3, F7 on a real loopback transport, F16, F18. Synthetic data; the only server is this process's own on 127.0.0.1.
usage: as probe_app.py, then the repository's root as the argument (V2's database is opened read-only, immutable: lengths and counts alone)."""
import ast, asyncio, contextlib, io, json, random, sqlite3, string, sys, tempfile, traceback
from difflib import SequenceMatcher
from pathlib import Path
import fake_api as fa
from libtool.observability.redact import redact_text
from libtool.provider.adapter import Adapter
from libtool.provider.client import build_client
from libtool.records.duplicates import normalize, similarity
from libtool.settings import load_settings, SettingsError
ROOT = Path(sys.argv[1])
def head(x): print(f"\n== {x}")

head("F3 autojunk")
rnd = random.Random(3); AR = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
def title(n, letters):
    out = ""
    while len(out) < n: out += "".join(rnd.choice(letters) for _ in range(rnd.randint(2, 8))) + " "
    return out[:n].strip()
def misread(t, k, letters):
    c = list(t)
    for i in rnd.sample([i for i, x in enumerate(c) if x != " "], k): c[i] = rnd.choice(letters)
    return "".join(c)
for name, letters in (("Arabic", AR), ("Latin", string.ascii_lowercase)):
    for lo, hi in ((100, 199), (200, 330)):
        low = plain = 0; worst = (1, 1)
        for _ in range(500):
            a = title(rnd.randint(lo, hi), letters); b = misread(a, rnd.randint(2, 8), letters); x, y = similarity(a, b), SequenceMatcher(None, normalize(a), normalize(b), autojunk=False).ratio()
            low += x < 0.90; plain += y < 0.90; worst = min(worst, (round(x, 3), round(y, 3)))
        print(name, f"{lo}-{hi} characters, 500 pairs: under 0.90 as built {low}, without autojunk {plain}; the worst (as built, without)", worst)
print("identical long titles still match:", all(similarity(t, t) == 1 for t in (title(300, AR) for _ in range(50))))
db = sqlite3.connect(f"file:{ROOT}/data/library.db?mode=ro&immutable=1", uri=True)
n = [len(normalize(json.loads(r[0]).get("title") or "")) for r in db.execute("select final_json from records")]; db.close()
print("V2's database: rows", len(n), "| normalized titles of 200 characters or more", sum(x >= 200 for x in n), "| the longest", max(n))
t = [len(normalize(json.loads(p.read_text(encoding="utf-8"))["title"] or "")) for p in sorted((ROOT / "eval/ds-v2.1").glob("*/expected.json"))]; print("ds@v2.1: titles", len(t), "| 200 or more", sum(x >= 200 for x in t), "| the longest", max(t))

head("F7 on a real transport")
async def serve(seen):
    async def handle(r, w):
        with contextlib.suppress(Exception):
            h = await r.readuntil(b"\r\n\r\n"); seen.append(h); size = int(next(x for x in h.lower().split(b"\r\n") if x.startswith(b"content-length")).split(b":")[1]); await r.readexactly(size)
            b = json.dumps({"type": "error", "error": {"type": "authentication_error", "message": "invalid x-api-key"}}).encode(); w.write(b"HTTP/1.1 401 Unauthorized\r\ncontent-type: application/json\r\ncontent-length: %d\r\n\r\n" % len(b) + b); await w.drain()
        w.close()
    return await asyncio.start_server(handle, "127.0.0.1", 0)
K, TAIL = "-".join(["sk", "ant", "test", "z" * 24]), "TAILPART9"
def one(name, key, env):
    async def run():
        seen = []; server = await serve(seen); url = f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}"
        try:
            if env:
                with tempfile.TemporaryDirectory() as d:
                    p = Path(d, ".env"); p.write_text(f"PROVIDER_API_KEY={key}\nPROVIDER_BASE_URL={url}\n", encoding="utf-8"); s = load_settings(fa.BACKEND / "settings.toml", p, {})
            else: s = load_settings(fa.BACKEND / "settings.toml", None, {"PROVIDER_API_KEY": key, "PROVIDER_BASE_URL": url})
            c = build_client(s, environ={})
            try: r = await Adapter(s, c, sleep=fa.Sleeps()).call(fa.REQUEST, label="x"); print(name, "|", r.outcome.value, r.code.value, "| requests", len(seen))
            finally: await c.close()
        except SettingsError as e: print(name, "| refused:", e.problems)
        except Exception as e:
            text = redact_text("".join(traceback.format_exception(e)), known_secrets=(key,)); short = redact_text(str(e), known_secrets=(key,))
            print(name, "| raised", type(e).__name__, "<-", type(e.__cause__).__name__, "| requests", len(seen), "| the key's last part after the redaction: in the traceback", TAIL in text, ", in str(error)", TAIL in short)
        finally: server.close()
    asyncio.run(run())
one("a plain key", K + TAIL, True); one("line break inside, process environment", K + "\n" + TAIL, False); one("line break inside, short first part", "sk-ant\n" + TAIL * 3, False); one("line break inside, backend/.env", K + "\n" + TAIL, True)
one("tab inside, backend/.env", K + "\t" + TAIL, True); one("zero-width space inside, backend/.env", K + "\u200b" + TAIL, True); one("a control character inside, backend/.env", K + "\x01" + TAIL, True); one("a comment after it, backend/.env", K + TAIL + " # note", True)

head("F16 a script that stops after a paid call")
import httpx2, scripts.live_check as lc, scripts.smoke as sm
def stopped(module, script, name):
    fake = fa.FakeAPI(script); real = module.build_client; module.build_client = lambda s, **k: real(s, transport=fake.transport(), environ={})
    ld = module.load_settings; module.load_settings = lambda *a: fa.provider_settings(); out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out): code = module.main()
    finally: module.build_client, module.load_settings = real, ld
    print(name, "| exit", code, "| requests", len(fake.requests), "| printed:", out.getvalue().strip()[:120])
card = fa.ok('{"word": "LANTERN"}'); boom = RuntimeError("synthetic bug")
stopped(lc, [card, boom], "live_check")

head("F18 boundaries")
def imports(p):
    for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
        if isinstance(n, ast.Import): yield from (a.name for a in n.names)
        elif isinstance(n, ast.ImportFrom) and n.module: yield n.module
lib = fa.BACKEND / "libtool"; edges = {}
for p in lib.rglob("*.py"):
    own = p.relative_to(lib).parts[0].removesuffix(".py")
    for m in imports(p):
        if m.startswith("libtool."): edges.setdefault(own, set()).add(m.split(".")[1])
        elif m.split(".")[0] in ("httpx2", "sqlite3", "fastapi", "starlette", "anthropic", "evals", "scripts", "core"): edges.setdefault(own, set()).add("!" + m)
for k in sorted(edges): print(k, "->", sorted(edges[k] - {k}))
```

- `faults3.py` (F8 to F10, F18, F22, F23: the rebuilt faults; 35 lines; SHA-256 7c51bc6d3b17c42e…)

```python
"""S-17 round 3: round 1's 15 missed faults rebuilt from [DOC r62]'s words, 2 for F18, and round 2's 7; planted together, the whole suite.
usage: faults3.py <backend of the scratch tree> <venv python> <out dir> <parts> <ids... | r1 | r2 | f18>"""
import pathlib, re, shutil, subprocess, sys, threading
F = {
"R06": ("libtool/extraction/flags.py", '"معالي", ', '', "F10 a rank missing from the labels"),
"R07": ("libtool/extraction/language.py", "part for part in (college, department) if part", "part for part in (college,) if part", "F10 the department no help for the language"),
"R08": ("libtool/extraction/service.py", "returned_models[-1] if", "returned_models[0] if", "F9 the first attempt's model recorded"),
"R10": ("libtool/provider/adapter.py", "            if classification is None:\n                raise\n", "            if classification is None:\n                self._log(label, model, Attempt(number, CANCELLED, self._clock() - began), None)\n                raise asyncio.CancelledError from error\n", "F9 a bug taken for a cancel"),
"R11": ("libtool/provider/client.py", "follow_redirects=False", "follow_redirects=True", "F8 redirects followed"),
"R13": ("libtool/provider/classify.py", "httpx2.RemoteProtocolError, ConnectionError)", "httpx2.RemoteProtocolError)", "F9 a bare connection error without a code"),
"R16": ("libtool/images/decode.py", '        image.info.pop("transparency", None)\n', '', "F10 16-bit transparency kept"),
"R17": ("libtool/images/normalize.py", "small = _resize_to_max_edge(sized,", "small = _resize_to_max_edge(decoded.image,", "F10 the thumbnail of the uncropped photo"),
"R18": ("libtool/images/crop.py", "line = math.ceil(edge + margin * size[1])", "line = math.ceil(edge + margin * size[0])", "F10 the bottom margin from the width"),
"R19": ("libtool/observability/redact.py", "key=len, reverse=True", "key=len", "F8 the shorter secret first"),
"R20": ("libtool/observability/logs.py", 'redact_text(record.stack_info, known_secrets=known)', 'record.stack_info', "F8 the stack unredacted"),
"R21": ("libtool/records/duplicates.py", '"NFKC", str(text)', '"NFC", str(text)', "F10 presentation forms not folded"),
"R22": ("libtool/records/export_csv.py", '"submitted": "مُرسَل",\n    "failed": "فشل"', '"submitted": "فشل",\n    "failed": "مُرسَل"', "F10 sent and failed swapped"),
"R24": ("scripts/live_check.py", "if not holds_no_key(searched, key):", "if False:", "F8 the live check's key search skipped"),
"R25": ("scripts/smoke.py", "if not holds_none(lines, log.getvalue(), text, key):", "if False:", "F8 the smoke's key search skipped"),
"B1": ("libtool/domain/edit_distance.py", "\ndef levenshtein(", "\nimport libtool.observability.redact  # noqa: E402, F401\n\n\ndef levenshtein(", "F18 domain imports another libtool module"),
"B2": ("libtool/extraction/service.py", "import hashlib\n", "import hashlib\nimport sqlite3  # noqa: F401\n", "F18 extraction imports a database"),
}
tree, py, out, n, ids = pathlib.Path(sys.argv[1]), sys.argv[2], pathlib.Path(sys.argv[3]), int(sys.argv[4]), sys.argv[5:]
r2 = pathlib.Path(__file__).parent.parent / "r2/faults2.py"; text = r2.read_text(encoding="utf-8"); scope = {}; exec(text[text.index("F = ["):text.index("def main")], scope)
F |= {f[0]: f[1:] for f in scope["F"] if f[0] in ("P15", "P22", "P24", "P26", "P35", "P41", "P45")}
sets = {"r1": [k for k in F if k[0] == "R"], "r2": [k for k in F if k[0] == "P"], "f18": ["B1", "B2"]}; ids = [i for x in ids for i in sets.get(x, [x])]
if __name__ == "__main__":
    shutil.rmtree(out, ignore_errors=True); out.mkdir(); subprocess.run(["cp", "-cR", str(tree.parent), str(out / "all")], check=True); b = out / "all" / "backend"
    for i in ids:
        f, old, new, what = F[i]; t = (b / f).read_text(encoding="utf-8")
        assert t.count(old) == 1, (i, t.count(old)); (b / f).write_text(t.replace(old, new), encoding="utf-8")
    files = sorted((str(p.relative_to(b)) for p in (b / "tests").rglob("test_*.py")), key=lambda p: -(b / p).stat().st_size); res = {}
    def part(k): res[k] = subprocess.run([py, "-X", "warn_default_encoding", "-m", "pytest", "-q", "-p", "no:cacheprovider", "--basetemp", str(out / f"t{k}"), *files[k::n]], cwd=b, capture_output=True, text=True, encoding="utf-8", env={"PATH": "/usr/bin:/bin:/opt/homebrew/bin", "HOME": str(out), "PYTHONDONTWRITEBYTECODE": "1"}).stdout
    ts = [threading.Thread(target=part, args=(k,)) for k in range(n)]; [t.start() for t in ts]; [t.join() for t in ts]
    print(len(ids), "planted:", *ids); print("passed", sum(int(x) for r in res.values() for x in re.findall(r"(\d+) passed", r)), "| failed:", *(h for r in res.values() for h in re.findall(r"^(?:FAILED|ERROR) (\S+)", r, re.M)))
```

- `probe_planted.py` (what each rebuilt fault changes; 39 lines; SHA-256 5f3967775f54e63b…)

```python
"""What round 1's 15 rebuilt faults change: run in a clean and in a planted tree and compare the lines. Synthetic data."""
import asyncio, contextlib, io, json, logging, os
import httpx2
from PIL import Image
import fake_api as fa
from libtool.extraction.flags import is_label_word
from libtool.extraction.language import derive_language
from libtool.images import crop, decode, normalize
from libtool.observability.logs import configure_logging, reset_logging
from libtool.observability.redact import redact_text
from libtool.provider.client import build_client
from libtool.records.duplicates import normalize as dup
from libtool.records.export_csv import STATUS_LABELS
import scripts.live_check as lc, scripts.smoke as sm
print("R06", is_label_word("\u0645\u0639\u0627\u0644\u064a"))
print("R07", derive_language(None, None, "Department of Tests", deciding_share=0.7).language)
print("R11", build_client(fa.provider_settings(), environ={})._sdk._client.follow_redirects)
def call(script):
    try: r, f, w = fa.run_call(script); return r.outcome.value, r.code and r.code.value, len(r.attempts)
    except BaseException as e: return "raised " + type(e).__name__
print("R10", call([ValueError("synthetic bug")]))
from libtool.provider.classify import classify_failure
print("R13", classify_failure(ConnectionResetError("s"), proxy_configured=False))
im = Image.new("I;16", (4, 1)); [im.putpixel((x, 0), v) for x, v in enumerate((0, 200, 51200, 65535))]; im.info["transparency"] = 200; print("R16", list(decode._to_rgb(im).getdata()))
s = fa.provider_settings().images; import crop_scenes
print("R18", crop._cut_line(crop.Side.BOTTOM, 3000, (1000, 4000), 0.03))
print("R19", redact_text("key=abcdefgh-LONGER", known_secrets=("abcdefgh", "abcdefgh-LONGER")))
out = io.StringIO(); configure_logging(fa.provider_settings(), stream=out); logging.getLogger("x").warning("e", stack_info=False, extra={}); r = logging.LogRecord("x", 30, "", 0, "e", None, None); r.stack_info = "stack " + fa.KEY; logging.getLogger("x").handle(r); reset_logging(); print("R20 the key stands in the log:", fa.KEY in out.getvalue())
print("R21", ascii(dup("\ufefb")), "R22", ascii(STATUS_LABELS["submitted"]))
def leak(module, script):
    fake = fa.FakeAPI(script); real, ld, res = module.build_client, module.load_settings, None; module.build_client = lambda s, **k: real(s, transport=fake.transport(), environ={}); module.load_settings = lambda *a: fa.provider_settings(); o = io.StringIO()
    try:
        with contextlib.redirect_stdout(o): code = module.main()
    finally: module.build_client, module.load_settings = real, ld
    return code, fa.KEY in o.getvalue()
print("R24 exit and the key printed:", leak(lc, [fa.ok(json.dumps({"word": fa.KEY})), fa.ok('{"word": "LANTERN"}'), fa.error(400, "invalid_request_error", "image too large")]))
import inspect; print("R25 the smoke's main searches:", "holds_none(lines" in inspect.getsource(sm.main))
print("R08 the model recorded: attempt", "last" if "returned_models[-1]" in inspect.getsource(__import__("libtool.extraction.service", fromlist=["x"])) else "first")
print("R17 the thumbnail is made from:", "sized" if "_resize_to_max_edge(sized" in inspect.getsource(normalize.normalize_decoded) else "the whole photo")
```

- `probe_doc.py` (AC-7: the classifier's rows; 12 lines; SHA-256 a6f0dabf99047c45…)

```python
"""AC-7: behaviour that CLAUDE_V3_BUILT 4.4 to 4.6 states, asked of the code. Synthetic values only. Run by run.sh."""
import json
from pathlib import Path
from libtool.provider.classify import classify_response
from libtool.settings import load_settings
s = load_settings(Path("settings.toml"), None, {})
print("deadlines", s.provider.attempt_timeout_s, s.provider.call_deadline_s, s.provider.job_deadline_s)
def ask(status, kind, message="x", headers=None, code=None):
    body = {"type": "error", "error": {"type": kind, "message": message, **({"details": {"error_code": code}} if code else {})}}
    c = classify_response(status, headers or {}, body, schema_valid=None, retry_after_max_s=s.provider.retry_after_max_s)
    print(f"{status} {kind:22} {message[:34]:34} {headers or ''} -> {c.code}, second attempt {c.transient}")
for a in [(400, "invalid_request_error"), (400, "invalid_request_error", "messages.0: the image is too large"), (400, "invalid_request_error", "tools: imagery not allowed"), (400, "invalid_request_error", "max_tokens: too many for an image model"), (401, "authentication_error"), (402, "billing_error"), (403, "permission_error"), (404, "not_found_error"), (409, "conflict_error"), (413, "request_too_large"), (429, "rate_limit_error"), (429, "rate_limit_error", "x", {"retry-after": "20"}), (429, "rate_limit_error", "x", {"retry-after": "21"}), (500, "api_error"), (500, "timeout_error"), (502, "api_error"), (503, "api_error"), (502, "overloaded_error"), (503, "overloaded_error"), (504, "timeout_error"), (504, "api_error"), (529, "overloaded_error")]: ask(*a)
```

- `trace_numbers.py` (AC-7: the numbers; 37 lines; SHA-256 b00b5f0377cad964…)

```python
"""S-17 round 3, AC-7: each number of D-36's row, CLAUDE_V3 3.3/3.4/I-rows and CLAUDE_V3_BUILT 3.1, 3.3 and 3.4 against the stored files. Numbers and ids only.
usage: python3 trace_numbers.py <repo root>"""
import collections, hashlib, json, pathlib, re, statistics, sys
R = pathlib.Path(sys.argv[1]); E = R / "eval"; load = lambda p: json.loads(p.read_text(encoding="utf-8")); rows = []
def check(what, doc, got, tol=0):
    ok = (abs(doc - got) <= tol) if tol else doc == got; rows.append(ok); print("ok  " if ok else "DIFF", what, "| doc", doc, "| file", got if not isinstance(got, float) else round(got, 6))
D = {b["dataset"]: b for b in load(E / "runs/s15-decision-20261226T104718Z/scores.json")}; print("decision file keys", list(D["ds@v2.1"])[:12])
r1, r2 = (load(E / f"runs/{n}/run.json") for n in ("s15-named-20261224T140514Z", "s15-second-20261224T153135Z"))
ex = r1["executions"] + r2["executions"]
calls = lambda x: ([x["metadata"]["call"]] if x.get("metadata") else []) + [p["call"] for p in (x.get("abstract") or {}).get("pages", [])]
allc = [c for x in ex for c in calls(x)]; att = [a for c in allc for a in c["attempts"]]
check("item-runs", 522, len(ex)); check("calls", 564, len(allc)); check("cost $", 19.48, sum(c["cost_micro_usd"] for c in allc) / 1e6, .005)
check("cost of the first run", 16.486446, sum(c["cost_micro_usd"] for x in r1["executions"] for c in calls(x)) / 1e6, 1e-6); check("cost of the second", 2.996008, sum(c["cost_micro_usd"] for x in r2["executions"] for c in calls(x)) / 1e6, 1e-6)
out = [a["usage"]["output_tokens"] for a in att if a["usage"]]; check("answered calls", 564, len(out)); check("longest output", 1845, max(out))
low = [a["usage"]["output_tokens"] for x in ex for c in calls(x) for a in c["attempts"] if a["usage"] and c["model"] == "claude-opus-5-5" and c["effort"] == "low"]; check("longest output of the chosen setup", 1843, max(low))
lost = [a for a in att if not a["usage"]]; check("attempts without an answer", 4, len(lost)); print("     their outcome, kind, seconds:", [(a["outcome"], a["kind"], round(a["duration_s"])) for a in lost])
check("slowest answered attempt s", 17.3, max(a["duration_s"] for a in att if a["usage"]), .05)
second = [c["attempts"][1]["duration_s"] for c in allc if len(c["attempts"]) > 1]; print("     second attempts, s:", [round(s, 1) for s in second])
check("prices' date", "2026-11-07", str(r1.get("prices", {}).get("verified") if isinstance(r1.get("prices"), dict) else r1.get("prices_verified")))
S1 = collections.defaultdict(list); [S1[x["setup"]].append(x) for x in r1["executions"]]
S2 = collections.defaultdict(list); [S2[x["setup"]].append(x) for x in r2["executions"]]
def p95(v): q = sorted(v); k = .95 * (len(q) - 1); i = int(k); return q[i] + (q[min(i + 1, len(q) - 1)] - q[i]) * (k - i)
DOC = {"metadata opus low": (5.9, 6.2, .0531), "metadata opus medium": (6.4, 7.2, .0535), "metadata sonnet low": (4.9, 5.9, .0266), "metadata sonnet medium": (6.6, 287.5, .0266), "metadata sonnet high": (5.6, 11.8, .0266), "abstract opus low": (13.2, 13.4, .05), "abstract opus medium": (12.6, 13.1, .05), "abstract opus high": (86.3, 294.5, .0501), "abstract sonnet low": (10.4, 10.8, .025), "abstract sonnet medium": (11.0, 12.0, .025), "abstract sonnet high": (10.4, 12.5, .025)}
for s, (a, b, c) in DOC.items():
    v = next(v for k, v in S1.items() if k.removesuffix(" v1") == s); sec = [x["seconds"] for x in v]
    check(f"{s} p95", a, p95(sec), .051); check(f"{s} most", b, max(sec), .051); check(f"{s} $ an item", c, sum(z["cost_micro_usd"] for x in v for z in calls(x)) / 1e6 / len(v), .00006)
for s, m in (("metadata sonnet medium", 7.9), ("abstract opus high", 13.1)): check(f"{s} again p95", m, p95([x["seconds"] for x in next(v for k, v in S2.items() if k.startswith(s))]), .051)
P = D["ds@v2.1"]; key = next(k for k in P if isinstance(P[k], list) and P[k] and isinstance(P[k][0], dict)); print("     pairings under", key, "with", list(P[key][0])[:14])
print("     pick", {k: P[k] for k in P if "pick" in k.lower()} if any("pick" in k.lower() for k in P) else "-")
for name, folder, sha in (("ds@v2 manifest", "manifest.json", "856e3b6d"), ("ds@v2.1 manifest", "ds-v2.1/manifest.json", "0571f2c7")): check(name, sha, hashlib.sha256((E / folder).read_bytes()).hexdigest()[:8])
for ds in ("ds-v2", "ds-v2.1"):
    x = {p.parent.name[4:]: load(p) for p in sorted((E / ds).glob("*/expected.json"))}; pg = [(i, q) for i, d in x.items() for q in d["abstract_pages"]]
    check(f"{ds} references", 15, len(x)); check(f"{ds} pages", (18, 8, 10), (len(pg), sum(q["lang"] in ("ar", "arabic") for _, q in pg), sum(q["lang"] in ("en", "english") for _, q in pg)))
    check(f"{ds} keywords on", ["01", "02", "09", "10"], sorted(i for i, d in x.items() if d["keywords"])); check(f"{ds} two supervisors on", ["06", "09"], sorted(i for i, d in x.items() if len(d["supervisors"]) == 2)); check(f"{ds} no supervisors on", ["13", "14", "15"], sorted(i for i, d in x.items() if not d["supervisors"])); check(f"{ds} no college or department", ["13", "14", "15"], sorted(i for i, d in x.items() if not d["college"] and not d["department"])); check(f"{ds} no year on", ["14"], sorted(i for i, d in x.items() if not d["year"])); check(f"{ds} template language's pages", 14, sum(q["lang"][:2] == d["language"][:2] for d in x.values() for q in d["abstract_pages"]))
for n in ("s14-v2-baseline-20261222T135907Z", "s15-v2-baseline-20261226T105536Z"):
    b = load(E / f"runs/{n}/scores.json"); print("     baseline", n, json.dumps({k: v for k, v in b.items() if not isinstance(v, (list, dict))})[:500], list(b)[:12])
print(len(rows), "checked,", rows.count(False), "different")
```

- `trace_table.py` (AC-7: §3.4's table; 13 lines; SHA-256 47f87c9625834e9c…)

```python
"""AC-7: every cell of CLAUDE_V3_BUILT 3.4's table of setups against round 2's recount, run again. usage: trace_table.py <repo> <recount output>"""
import pathlib, re, sys
built = (pathlib.Path(sys.argv[1]) / "CLAUDE_V3_BUILT.md").read_text(encoding="utf-8"); rec = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8"); n = bad = 0
def same(what, doc, got):
    global n, bad; n += 1; ok = doc == got; bad += not ok; None if ok else print("DIFF", what, doc, got)
def run(kind, setup): return dict(re.findall(r"([\w$]+)=([^\s]+)", m.group(1))) | {"$": re.search(r"\$([\d.]+)", m.group(1)).group(1), "inv": re.search(r"invented (\d+)", m.group(1)).group(1)} if (m := re.search(rf"^{kind} {setup}: (.*)$", rec, re.M)) else None
for row in re.findall(r"^  \| ((?:metadata|abstract) (?:Opus|Sonnet) \w+) \|(.*)\|$", built, re.M):
    s = row[0].lower(); c = [x.strip() for x in row[1].split("|")]; a, b = run("first", s), run("second", s)
    same(s + " G-R", c[0], f"{a['failed']} of {a['n']}")
    if s.startswith("metadata"): same(s + " G-M", c[1], f"{a['lenient'].replace('/', ' of ')}, {a['wrongyear']}, {a['inv']}")
    else: same(s + " G-A", c[1], f"{a['acc13']}%, {a['ar']}%, {a['broken']}")
    same(s + " p95", c[2], f"{a['p95']} ({a['max']}" + (f"; again {b['p95']}" if b else "") + ")"); same(s + " characters", c[3], a["chars"] + (f" (again {b['chars']})" if b else "")); same(s + " $", c[4], a["$"])
print(n, "cells of the 11 setups,", bad, "different"); v = re.search(r"^  \| V2, July 2026 \|(.*)\|$", built, re.M).group(1); print("V2's row:", v.strip()[:200])
```

- `trace_claims.py` (AC-7: §4's claims; 30 lines; SHA-256 ea8fd3f16659434f…)

```python
"""S-17 round 3, AC-7: CLAUDE_V3_BUILT 4.2 to 4.14 against the code. Run in <tree>/backend with the venv's Python (run.sh)."""
import dataclasses, hashlib, inspect, json, pathlib, re, sys
import libtool.settings as settings_module
from libtool.extraction import prompts, schemas
from libtool.provider import client as client_module, policy, pricing
B = pathlib.Path.cwd(); src = {str(p.relative_to(B)): p.read_text(encoding="utf-8") for d in ("libtool", "scripts", "evals") for p in (B / d).rglob("*.py")}; bad = []
def check(what, ok, note=""): print("ok  " if ok else "DIFF", what, note); None if ok else bad.append(what)
lib = "\n".join(t for k, t in src.items() if k.startswith("libtool"))
for name in "derive_language validate_metadata validate_page metadata_flags page_flags is_suspect compose_title compose_year choose_form compose_metadata compose_abstract load_prompt holds_two_languages strip_tashkeel strip_tatweel cost_micro_usd build_arguments read_envelope wants_schema_check classify_response classify_failure second_attempt_wait build_client output_schema sniff_format decode_image normalize_image decide_crop normalize_image_async redact redact_fields redact_text configure_logging reset_logging write_startup_error load_settings refused_names require_provider_key".split():
    check("4.3 " + name, re.search(rf"^(async )?def {name}\b", lib, re.M) is not None)
for cls, m in (("ExtractionService", "extract"), ("ProviderClient", "send"), ("Adapter", "call"), ("MetadataV1", None), ("AbstractPageV1", None), ("CallResult", None), ("ItemResult", None)): check(f"4.3 class {cls}", re.search(rf"^class {cls}\b", lib, re.M) is not None and (m is None or re.search(rf"^    async def {m}\b", lib, re.M) is not None))
sdk = [k for k, t in src.items() if re.search(r"^\s*(import anthropic|from anthropic)", t, re.M)]; check("R-24, 4.3 one module imports the SDK", sdk == ["libtool/provider/client.py"], sdk)
priv = re.findall(r"anthropic\._\w+|from anthropic\.\w+", src["libtool/provider/client.py"]); check("4.5 no private SDK module", not [p for p in priv if "._" in p], priv)
for k, t in ("metadata.v1", "b5fabeda"), ("abstract_page.v1", "cd96ebcf"): check(f"4.4 {k} hash", hashlib.sha256((B / f"libtool/extraction/prompts/{k}.md").read_bytes()).hexdigest()[:8] == t)
same = lambda a, b: (B / f"libtool/extraction/prompts/{a}.md").read_bytes() == (B / f"libtool/extraction/prompts/{b}.md").read_bytes()
check("4.4 metadata.v1 = v0-year", same("metadata.v1", "metadata.v0-year")); check("4.4 abstract_page.v1 = v0", same("abstract_page.v1", "abstract_page.v0"))
tests = "\n".join(p.read_text(encoding="utf-8") for p in (B / "tests").rglob("*.py")); [check(f"4.4 a test pins {h}", h in tests) for h in ("b5fabeda", "cd96ebcf", "4f41161b", "5451451f")]
for m in (schemas.MetadataV1, schemas.AbstractPageV1):
    s = client_module.output_schema(m); text = json.dumps(s); props = s["properties"]; unions = sum("anyOf" in json.dumps(p) or isinstance(p.get("type"), list) for p in props.values())
    check(f"4.4 {m.__name__}: all required, {unions} unions, no extra keys", s["required"] == list(props) and unions <= 16 and s["additionalProperties"] is False, list(props)); check("     no numeric or length limits", not re.search(r'"(minimum|maximum|minLength|maxLength|maxItems|multipleOf|pattern)"', text) and not re.search(r'"minItems": ([2-9])', text))
st = settings_module.load_settings(B / "settings.toml", B / "none.env", environ={})
def flat(o, p=""):
    for k, v in (o.model_dump() if hasattr(o, "model_dump") else dataclasses.asdict(o)).items(): yield from (flat_d(v, p + k + ".") if isinstance(v, dict) else [(p + k, v)])
def flat_d(d, p):
    for k, v in d.items(): yield from (flat_d(v, p + str(k) + ".") if isinstance(v, dict) else [(p + str(k), v)])
for k, v in flat(st):
    if not re.search("key|proxy", k): print("     setting", k, "=", v)
print("     retry policy constants:", {k: v for k, v in vars(policy).items() if k.isupper()}); print("     flags named in code:", sorted(set(re.findall(r'"([a-z]+(?:_[a-z]+)+)"', src["libtool/extraction/flags.py"] + src["libtool/extraction/compose.py"] + src["libtool/extraction/service.py"]))))
print("     original deleted, body cap in libtool:", [k for k, t in src.items() if k.startswith("libtool") and re.search(r"unlink|os\.remove|content.length|max_body", t, re.I)])
print(len(bad), "different:", bad)
```

- `trace_words.py` (AC-7: §3.3's 13 misses; 8 lines; SHA-256 963a2632100e65dc…)

```python
"""AC-7: CLAUDE_V3_BUILT 3.3's "13 hold the right words": is every word of the reference in V2's stored value? Counts and ids only. usage: trace_words.py <repo>/eval"""
import json, pathlib, re, sys, unicodedata
E = pathlib.Path(sys.argv[1]); flat = lambda t: re.sub(r"[\u064B-\u0652\u0640\u200e\u200f]", "", unicodedata.normalize("NFKC", " ".join(t) if isinstance(t, list) else (t or ""))).translate(str.maketrans("أإآ", "ااا"))
words = lambda t: re.findall(r"[^\W\d_]+|\d+", flat(t)); order = lambda a, b: all(w in iter_b for iter_b in [iter(b)] for w in a)
ref = {i: json.loads((E / f"ds-v2.1/item{i}/expected.json").read_text(encoding="utf-8")) for i in (f"{k:02}" for k in range(1, 16))}
v2 = {i: json.loads((E / f"item{i}/actual/ocr.json").read_text(encoding="utf-8"))["result"] for i in ref if (E / f"item{i}/actual/ocr.json").exists()}
old = {"supervisors": "supervisor"}; say = lambda f, ids: print(f, {i: ("all words, in order" if order(words(ref[i][f]), words(v2[i].get(old.get(f, f)))) else "not all") + f", V2 has {len(words(v2[i].get(old.get(f, f)))) - len(words(ref[i][f])):+} words" for i in ids})
print("V2's keys:", sorted(k for k in next(iter(v2.values())) if len(k) < 30)); say("supervisors", ["01", "02", "04", "05", "06", "10", "11", "08", "09"]); say("author", ["13", "15", "10"]); say("year", ["05", "11", "09", "15", "04"]); say("title", ["02", "04", "10"])
```

## [S-17 RECORD] 2026-12-27 — archived verbatim from CLAUDE_V3 §9 at the S-18 spec kickoff (r65)

### S-17 — Independent review after P1 (read-only)
Type: diagnose · Phase: P1 · Branch: v3-step-17-p1-review · Depends on: S-15 · Decision output: none (findings as I-rows;
the owner decides what is repaired, and in which step)

Goal: before P2 builds on it, the owner knows whether P1's code does what the plan says, whether the numbers behind the
model's choice (D-36) are right, and whether the docs tell the truth, from sessions that built none of it.
Why now:
- Observed: Claude Code wrote P1's code together with its tests: about 4,900 lines of app code and scripts, 11,800 of
  evaluation code and 17,800 of tests (at 75f75f5). The owner cannot judge them line by line (§1.2), and no record names
  another reader.
- Observed: all 1,893 tests pass, and S-15's last two rounds still came upon two faults in passing: a timeout logged as a
  TLS error (I-63) and the evaluation's own output cap (I-64).
- Observed: D-36 rests on 1 character in 45 item-runs, found by deciding code that ran once.
- Plausible (unverified): tests share the misunderstandings of the code they were written with (I-31); after 60 revisions
  some text no longer matches the code; the evaluation differs from the app in more than its cap (R-22).
Decided (binding: R-04, R-05, R-07, R-10, R-11, R-19, R-21, R-22 and decisions 1 to 4 of `[DOC r61]`, owner, 2026-12-26):
- Read-only: no code, test, setting, workflow, reference or stored run changes. A fault is reported, never repaired, not
  even I-64's. Scripts, planted faults and commands that write a run folder live in a scratch copy outside the repository,
  made from tracked files (so never backend/.env) and, where a script needs them, the runs' raw/; deleted at the round's end.
- No provider call and no key; the network only for `git fetch` and reading with `gh`.
- Real text stays where it is: the terminal, the docs and the report get counts, ids and hashes. No thesis photo is opened.
- Independence (owner, 2026-12-26, Q3 (a) of `[DOC r61]`): three new Opus sessions in this folder, with hashes proving that
  nothing changed.
- Not in this step: the 5.6 models (S-40); any new measurement; the holdout (S-13, S-30).
- Ledger (A.1; both HISTORY files searched for "S-17", "MF-49", "phase exit" and "independent"): MF-49, whose "separate
  worktree" is Q3 of `[DOC r61]`.
Open for proposal:
- The order of reading, the planted faults and the form of the findings are the reviewing session's.
- Known already, so checked but not reported as new: I-22, I-23, I-28, I-50, I-58, I-62 to I-64; S-16's leftovers after its
  drop (§3.4, D-30, D-33, a comment in libtool/images/crop.py); the drift canary's 5 items, which no document names (§3.6).
Out of scope: repairing anything; style that no rule names; V2's runtime; new features.
Acceptance criteria:
- AC-1 [static] (r1, r2) coverage: every tracked file of backend/, tools/, .github/, eval/ds-v2/, eval/ds-v2.1/ and eval/runs/
  is listed as read in full, in part or not at all, with the reason. Read in full: libtool/, scripts/, settings.toml, CI and
  the evaluation code that sends, scores and decides; evals/ds_v2/, which has done its work, by its results and samples.
- AC-2 [static] (r1) promise against code: for each built promise of §2, §4.4 to §4.6 and §4.10 to §4.12, and each rule of
  CLAUDE.md that P1's code must keep, the line that keeps it and the test that would notice its loss, or a finding.
- AC-3 [unit] (r1, r2) do the tests notice? The untouched suite passes first. Then at least 30 planted faults, 15 a round,
  listed before the first one runs and spread over the modules; each is caught by a test, shown to change nothing, or a
  finding.
- AC-4 [eval, no call] (r2) D-36 counted again from the raw outputs of s15-named-20261224T140514Z and
  s15-second-20261224T153135Z, on ds@v2.1 and ds@v2, by a script written from §3.2 and the definitions of `[S-15 RECORD]`
  before evals/ is read (its file format apart) and importing nothing of the repository: V2's bars, the four gates, the
  burden of all 30 pairings, the margin, each step of the tie-break, the pick. Every number equals
  s15-decision-20261226T104718Z's, or the difference is explained.
- AC-5 [static] (r2) the chain of evidence: photos, references, prompts, schemas and stored runs match the SHA-256 that the
  manifests and records name; each run folder entered git once and never changed; the rules were committed before the run,
  and the owner's answers saved before the scores.
- AC-6 [static] (r2) one path (R-22): every value that the evaluation or a script sends, waits for or composes otherwise than
  the app does is listed, with what it can change in a result.
- AC-7 [static] (r3) the docs: each number in D-36 and in CLAUDE_V3_BUILT §3.3 and §3.4 traced to its file; each claim of its
  §4 to the code; each command of its §4.2 that makes no call run as written (one that writes, in the scratch copy); P1's
  exit criteria (§6) each met or not, with the evidence.
- AC-8 [static, unit] (r3) every finding of rounds 1 and 2 is attacked by round 3's session, which did not make it: confirmed
  by a failing input or by file and line, or dropped with the reason. Severity by effect: H would change D-36, lose or
  invent a value, spend money, or show a secret or real data; M goes wrong in a case that P2 or P3 will meet; L the rest.
- AC-9 [static] (r3) `[S-17 FINDINGS]` holds the results; each finding that stands is an I-row (A.4) with the step proposed for
  its repair and what happens if nobody repairs it, each other one a "dismissed" line; one page in plain words tells the
  owner what is sound, what is not and what to decide.
- AC-10 [static] (each round) read-only, shown: `git status --short` names docs alone; the SHA-256 of every other tracked file,
  of eval/local/, of the runs' raw/ and of data/ are the same before and after; doc lint PASS; the R-12 count; [manual] the
  owner reports both CI jobs green.
Evidence to show: the lists of AC-1, AC-2 and AC-3 with their counts; AC-4's table beside the published one; the scripts' text
  in the round's report, since they stay out of the repository; the scope proof (A.2).
Rollback: revert the PR (docs only).
Stop conditions: a finding that would change D-36's pick or fail one of its gates (reported at once; nothing is scored again
  or repaired without the owner); a secret, or real text where R-10 forbids it (the place is named, never the value); the
  untouched suite fails; the raw outputs are missing or do not match their records; a call, a dependency or a change
  outside the Touches would be needed; binding texts conflict (R-06). R-12 and the doc sizes never are.
Touches: CLAUDE.md (header), CLAUDE_V3.md, CLAUDE_V3_BUILT.md (header; its false sentences are findings first, corrected only as
  the owner decides), the newest HISTORY file. Must not touch: everything else.
Rounds (R-12; docs only, counted lines; S-15's two rounds without code came to 135 and 240, estimated at 150 and 450):

  | Round | Who | What it answers | Read | Estimate |
  |---|---|---|---|---|
  | 1 diagnose | Claude Code, a new session | does the app's code do what the plan says? AC-1 to AC-3 | about 4,900 lines of code, 7,500 of tests | about 200 |
  | A | the owner | commits round 1, opens the Draft PR | — | 0 |
  | 2 diagnose | Claude Code, another new session | are D-36's numbers right? AC-1, AC-3 to AC-6 | about 11,800 lines of code, 10,200 of tests, the stored runs | about 200 |
  | 3 diagnose | Claude Code, a third new session | do the docs tell the truth, and which findings stand? AC-7 to AC-9; STATUS In review | the three living docs, rounds 1 and 2's findings, the code they name | about 300 |
  | B | the owner | decides each H and M finding, merges on green | the one page of AC-9 | 0 |

  Rounds 1 and 2 list their findings (F1, F2, ...) unchallenged in their `[DOC rN]` entries.

STATUS · written 2026-12-27 on v3-step-17-p1-review · round 3 of 3, In review
Merged: PR #35 · 48a59a3 · 2026-12-27
Result: 27 findings attacked: 24 stand, 1 falls (F19), 2 stay unsure (F6, F27); H 0, M 9. None touches D-36; nothing repaired: I-65 to I-90
Evidence: - r1 [static, unit] AC-1 283 files listed · AC-2 25 promises · AC-3 25 planted faults, 9 caught, 1 without effect, 15 missed (`[DOC r62]`)
  - r2 [eval, no call] AC-4 every deciding number and the pick the same · [static] AC-5, AC-6 · [unit] AC-3 56 planted faults, 48 caught, 1 without effect, 7 missed (`[DOC r63]`)
  - r3 [static] AC-7 119 numbers traced by script, 0 different; 8 sentences wrong, old or loose (T1 to T8), T1 a number; 22 commands of §4.2 run; P1's five exit criteria met
  - r3 [static, unit] AC-8 each finding attacked with new failing inputs or rebuilt faults; F1, F5 and F7 lowered to L · AC-9 `[S-17 FINDINGS]`, 26 I-rows, two "dismissed" lines, the owner's page
  - each round [static] AC-10 `git status --short`: the docs alone; the SHA-256 of 423 other tracked files and 379 of eval/local/, data/ and the runs' raw/ unchanged; doc lint PASS
Not verified: ds@v2 against the photos (none opened; I-58); anything live (no call by the spec): the live check, the smoke, a paid run; the setup of a new venv; CI on round 3's commit
Later evidence (r63, r64): CI green on cc2fa11 and fa2b1f8, both jobs (PR #35, a Draft; read with `gh`)
Deviations from spec: none
Scope proof: AC-10's, each round; the scratch copies and planted faults are deleted, the scripts kept as text in `[DOC r63]` and `[DOC r64]`
Current-truth updates: none (the false sentences wait for the owner, I-90)     Rules/decisions: none     Follow-ups: opened I-65 to I-90
Later evidence (r65, 2026-12-27): CI green on round 3's commit cf683bb, both jobs (read with `gh`); merged by the owner as
  48a59a3 (PR #35, a merge commit, 2026-12-27 08:54 +0300), which ends P1

## [DOC r65] 2026-12-27 — S-18 spec round: kickoff (S-17 Done and archived; the plan compacted); owner decisions 1–7; five sentences corrected; the S-18 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-18-backend-app at 48a59a3, equal to `origin/v3` and to its origin
  branch, clean, docs at r64. `git fetch`: S-17's PR #35 is merged into `v3` as a merge commit (48a59a3, 2026-12-27 08:54
  +0300, "Merge pull request #35 from MB-1424/v3-step-17-p1-review"), both CI jobs green (read with `gh`); no step is In
  progress or In review on another branch. The doc lint passed at the start.
- State changes: S-17 In review → Done (Merged: PR #35 · 48a59a3 · 2026-12-27), which ends P1; S-18 Proposed → Planned (this
  spec round; the §9 spec replaces its §6 outline); header Now S-18 (Planned), Next S-19 (the lowest-# Proposed or Planned
  step that is not an owner step); S-40 stays Proposed, its phase P2 → P3, and S-30 now depends on it (decision 1). S-18's
  branch in §6 is the one the owner made, v3-step-18-backend-app, in place of v3-step-18-app-and-db.
- S-17's STATUS before the move: the Merged line filled; "Later evidence (r65, 2026-12-27): ..." appended (A.2).
- Archival (item 9): `[S-17 RECORD]` (100 lines with its heading, 9,816 bytes without it, SHA-256
  06a2b9724541f015bae5f35c2cd7eeeee85ad61de31fc7a93cecfac0faa64534) moved verbatim, just above this entry; it equals §9
  lines 973–1068 at 48a59a3 but for the two kickoff edits above.
- Compaction (item 12), done before any decision was recorded or any new text written, as the prompt asks. At r64 CLAUDE_V3.md
  was over its 135 KB limit; after item 9 it was still over the limit. CLAUDE_V3_BUILT.md was under its budget and gave
  nothing. 19 blocks, 25,072 bytes, moved verbatim to the end of this entry, a pointer left for each:

  | Block of CLAUDE_V3.md | Bytes | SHA-256 |
  |---|---|---|
  | §7, the rows I-65 to I-90 as they stood at r64 | 10,400 | 6b9d9640e8402124… |
  | §3.3, the baseline's rules | 1,406 | f6445231c7aeefec… |
  | §3.1, ds@v2 as repaired in S-12 | 1,256 | 6433b7401cd1ea90… |
  | §5, the seven superseded rows (D-02, D-06, D-11, D-12, D-15 to D-17) | 2,262 | 19607e8e549692d5… |
  | §7, the row I-18 as it stood | 1,162 | 13c24304fb22c1c1… |
  | §7, the row I-39 as it stood | 1,673 | 24218c89467256cb… |
  | §7, the row I-58 as it stood | 896 | 911612e75d4850d4… |
  | §7, the row I-28 as it stood | 683 | 6899a81693b82fae… |
  | §7, the row I-22 as it stood | 593 | 6731ec9af5e3a70b… |
  | §5, the row D-05 as it stood | 914 | de9a71346913500b… |
  | §5, the row D-31 as it stood | 1,245 | 97f016b651fb00db… |
  | §7, the row I-61 as it stood | 746 | fd437998b1c1b05e… |
  | §7, the row I-23 as it stood | 412 | d2af143b68a903f3… |
  | §6, P0's exit criteria | 220 | 1280cce912396e63… |
  | §3.1, the photos' abstract pages and the 49th photo | 336 | 3e9ff94bf48c4a20… |
  | §4.15, why anthropic is pinned at 2.3.0 | 342 | 78ec5ec0d3d7954f… |
  | §3.2, how the metrics became @v2 | 200 | ecd41b3f2040e0fd… |
  | §3.2, how they became @v3 | 153 | 1d50d7a7dd0215ae… |
  | §3.4, the 2-point margin's reason | 173 | 5c05940b7409c5d0… |

  | Doc | r64 | after item 9 | after item 12 |
  |---|---|---|---|
  | CLAUDE_V3.md (budget 125,000, limit 135,000) | 145,438 bytes, 1,122 lines | 135,846 | 124,942 bytes, 999 lines |
  | CLAUDE_V3_BUILT.md (budget 40,000, limit 50,000) | 38,892 bytes, 379 lines | unchanged | unchanged |
  | CLAUDE.md (limit 20,000) | 19,914 bytes, 116 lines | unchanged | unchanged |

  The rows I-65 to I-90 stay in §7, shortened by leaving words out: what is gone is each row's evidence and what happens if
  nobody repairs it. The other rows named above keep their state and lost whole passages. No unfinished step relies on a moved
  block without a pointer to it: S-40, S-30 and S-13 may need three of them, and §3.1 and §3.3 say so. The proof: a script of
  the session's own found each block exactly once in the r64 file (the seven superseded rows one by one: they are not
  neighbours there) and once in this file's new text, byte for byte, and no longer whole in the living docs; this file's r64 bytes are the beginning of the new one.
- Read for this round: CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md in full to their END lines, by this session; of HISTORY
  `[S-17 FINDINGS]`, `[DOC r62]` and `[DOC r64]` in full, `[DOC r61]` for the most part, and by search the ledger rows and
  passages the spec cites, not the files in full.
- Owner decisions (the prompt, 2026-12-27), in substance, each cited "decision k of `[DOC r65]`":
  1. The 5.6 comparison (S-40) is postponed: it no longer comes right after S-17 but later, before S-30. This replaces the
     answer Q1 (a) of `[DOC r61]`.
  2. Q1 of `[DOC r64]`, (a): the repairs of group A and I-64 stay inside S-40's build, before any paid call.
  3. Q2 there (F4), (a): every calendar mark printed after the year is kept, the words included (I-68).
  4. Q3 there (F6), (a): a page with only keywords shows the abstract and is flagged (I-70).
  5. Q4 there (F15), (a): the CSV keeps the exact value, with a note for Excel users (I-79).
  6. Q5 there, (a): T1, T4, T5, T7 and T8 are corrected now, in this kickoff.
  7. No paid run of any kind starts before the repairs marked "before S-40's paid run" are done. What it covers (the owner's
     answer in this session, before any edit): the measuring tools only, so every evaluation run, the monthly drift check, the
     live check script and the smoke script wait; the few live items that S-22, S-27 and S-28 need through the app itself
     are allowed.
- The conflict found before any edit, and asked: read word for word, "no paid run of any kind" would have stopped the live job of
  S-22, P2's exit criterion (one live extraction through HTTP), the live items of S-27 and S-28 and the live smoke of R-28,
  because decision 1 puts S-40 after them. Decision 7's second sentence settles it. No other decision contradicts a living text.
- Decision 7 also bears on R-28 for the steps before S-40: a step that touches the provider path needs one live smoke run before it
  is Done, and scripts/smoke.py waits. S-18 does not touch that path (its spec says how that is shown). S-22 does: its own
  live job is allowed, and its spec settles whether that job counts as the smoke. Flagged, not decided.
- Decision 3 checked against what is stored [static]: 880 printed dates in the raw outputs of the five runs (S-04, S-37, S-14
  and S-15's two, the sealed ones opened with evals/blind.py), counted without printing any date: a letter mark after a
  year is always one the code keeps today (ه with or without its tatweel, م, AH, AD), and none is lost; none of the
  15 references holds another mark. So S-22 can expect the stored scores to stay as they are, and it checks that.
- The five sentences (decision 6), all in place:
  - T1, CLAUDE_V3_BUILT §3.3: item04's page has "11 words in a row missing (the metric printed 8, I-84)"; it said 8.
  - T4, CLAUDE_V3_BUILT §4.2: S-15's sitting is over since 2026-12-26; `serve`, `find` and `write` refuse now, `count` still
    runs; it said so of `write` alone.
  - T5, CLAUDE_V3_BUILT §4.4 and §4.6: four things were written as if built: the request body cap, storing the normalized
    file and deleting the original, "retried once" in the UI, and what ends at the job's deadline. They are now "not built
    yet", with the step that builds each; the targets stand in CLAUDE_V3 §4.4 and §4.6.
  - T7, CLAUDE_V3 §6, P1's exit criteria: the evidence is on ds@v2.1, not on ds@v2.
  - T8, CLAUDE_V3_BUILT §4.6: the classifier knows an image refusal by the word "image" anywhere in the message, on purpose.
  T2, T3 and T6 stay as they are until I-75, I-69 and I-88 make them true (I-90).
- The S-18 spec (§9), drafted from its §6 outline (removed, not Done: 4 lines; git keeps it), the prompt's points,
  `[S-17 FINDINGS]`, the ledger rows it names and §4.3 and §4.8 to §4.12. Its premises, checked:
  - V2's real database, opened read-only and immutable [static]: `user_version` 0, rollback journal, `quick_check` ok, 9
    records, 1 account; SHA-256 c265d3bd144d04fd9ba214d5140bbd8352acf05c70c3b14a080c4fd59f46158d, the same before and after.
  - The venv's Python 3.14.10 brings SQLite 3.50.4. sqlite.org's page on WAL (section 11) names a bug in 3.7.0 to 3.51.2,
    fixed in 3.51.3, 3.50.7 and 3.44.6: two connections that write or checkpoint at the same instant can, rarely, damage the
    file. CPython's 3.14 branch still names 3.50.4 in its Windows and macOS build files. The bug was not reproduced.
  - On synthetic files, with that SQLite: `user_version` and a script of several statements roll back with their transaction; WAL
    cannot be switched on inside one; ADD COLUMN takes REFERENCES and refuses UNIQUE and NOT NULL without a default; a
    backup of a WAL file is a WAL file.
  - PyPI, read on 2026-12-27: the 7-day rule gives fastapi 0.168.3 (2026-12-17; the newest is 0.168.5), starlette 1.11.2
    (2026-12-19) and uvicorn 0.58.0 (2026-12-16); MIT or BSD; no known vulnerability listed; they bring click and annotated-doc.
    §4.15 keeps its older numbers until round 1 installs.
  - httpx2, already pinned, has `ASGITransport`, so the tests need no new package.
- Where the review's findings go: S-18 repairs I-71, I-76, I-77, I-82 and I-83, with I-50 and I-62; S-19: I-78; S-20: the image
  part of I-74; S-22: I-63, I-65, I-66, I-68, I-69, I-70, I-73, I-75; S-23: I-67, I-79 (its note by the button: S-29);
  S-40: I-64 and group A (I-72, I-80, I-84 to I-89); with the step that opens the file: the rest of I-74, I-81, I-90.
- Owner questions raised in the report, not applied (the next kickoff records the answers):
  - Q1 The SQLite bug: (a) WAL as planned, one writing connection behind one lock, read-only connections beside it, so two can
    never write or checkpoint at once (recommended: it keeps §4.8's plan and adds no package); (b) the older rollback
    journal, where the bug cannot occur and a reader and the writer wait for each other; (c) a separate SQLite package in a
    fixed version: one more dependency to keep up to date on three systems.
  - Q2 Backups: (a) one a day, 30 kept, and one before each migration, 10 kept, in DATA_DIR/backups, each checked, with an
    optional second copy in BACKUP_DIR (recommended: a month to notice a mistake; V2's 9 records take next to no room);
    (b) the same with 7 days; (c) BACKUP_DIR required: safer against a lost disk, but the app would not start without a second place.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-18 outline, replaced by the §9 spec; the outlines of S-19, S-20, S-22,
  S-23, S-29 and S-40; §2's year row; §3.2 and §3.4 to §3.6 where decisions 1 to 3 and 7 touch them; D-31's trigger; P1's exit
  criteria (T7); §7's owner queue and the rows I-50, I-61, I-64, I-68, I-70, I-79 and I-90. I-68 and I-70 are bugs now, and
  I-79 a debt: their questions are answered.
- Current-truth updates (item 10): none of a built part in a spec round; CLAUDE_V3_BUILT §3.3, §4.2, §4.4 and §4.6 by
  decision 6, §4.5 by decision 7 (I-64 comes before the measuring tools' next paid run).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §2 (year; the version note); §3.1 to §3.4 (moved; §3.2, §3.4 also changed); §3.6;
  §4.4 and §4.6 (the targets not built yet); §4.15 (moved); §5 D-02, D-05, D-06, D-11, D-12, D-15, D-16, D-17 (moved) and
  D-31; §6 (rows S-17, S-18, S-30, S-40; the exit criteria of P0 (moved) and P1; the outlines above); §7 owner queue, I-18,
  I-22, I-23, I-28, I-39, I-50, I-58, I-61, I-64 to I-90; §9 S-17 (archived), S-18 (spec added). CLAUDE_V3_BUILT: header;
  §3.3, §4.2, §4.4, §4.5, §4.6. This file: `[S-17 RECORD]`, this entry. State changes: above; D-31 stays Accepted.
- Checked and left unchanged: field-contract@v2's version (above); D-08, D-18, D-19, D-23, D-24, D-27, D-34 and D-36; I-62 and
  I-63; CLAUDE.md's rules; the code, the prompts, the settings, the tests, eval/, V2's files.
- Dismissed: none.
- Documentation domains: www.sqlite.org, pypi.org, uvicorn.dev, raw.githubusercontent.com, docs.python.org, www.python.org
- R-12 (reported, never a stop): docs 450 counted lines (CLAUDE.md 2, CLAUDE_V3.md 231, CLAUDE_V3_BUILT.md 27, this file 190), the verbatim moves left out; no code, no test; a spec round has no estimate.
- Size at the end: CLAUDE_V3.md 136,684 bytes, 1,097 lines, over its 125 KB budget and its 135 KB limit through this round's own text (the S-18
  spec, about 10,500 bytes), which item 12 allows inside a step: the kickoff of the step after S-18 brings it down;
  CLAUDE_V3_BUILT.md 39,116 bytes, 380 lines, under its budget; CLAUDE.md 19,914 bytes, 116 lines;
  CLAUDE_V3_HISTORY.md 4,716 lines, frozen; this file 9,144 lines.
- From CLAUDE_V3.md §7, the rows I-65 to I-90 as they stood at r64:
```
| I-65 | bug | L | An answer whose body cannot be unpacked (damaged gzip) gets no code: provider/adapter.py raises the SDK's own error, the attempt has no log line, and the item's other paid answers are lost with it (F1). A body merely cut short is classified. TLS protects the body, so only a device that opens TLS on the way can cause it (I-27) | B (before librarians use the app): S-22, with I-63, the damaged body as the test that fails first. Unrepaired: on such a network one bad answer costs the whole item, without a coded message (R-16) | S-22 |
| I-66 | bug | M | A call's cost counts an attempt that got no answer as 0, though the provider may bill it; the attempt itself keeps "unknown" (F2; provider/adapter.py:58-60). The evaluation counts such an attempt at its worst | B (before librarians use the app): S-22, which builds the budget and the job's ceiling on this number. Unrepaired: both read too low exactly when the network is bad | S-22 |
| I-67 | bug | M | Python's `SequenceMatcher` ignores frequent letters in texts of 200 characters or more, so a long title with a few misread letters falls far under 0.90 and a real duplicate gets no warning (F3; records/duplicates.py:127, 143). Synthetic titles of 200 to 330 characters: 838 of 1,000 pairs missed, 0 with `autojunk=False`; under 200 none. Identical titles still match. No title so far is that long: at most 131 characters in V2's database, 166 in ds@v2.1 | B (before librarians use the app): S-23, before I-10 measures 0.90 again. Unrepaired: a second record of a long-titled thesis is saved without a warning | S-23 |
| I-68 | question | M | A calendar marker that extraction/year.py does not know is dropped without a flag: `1445H - 2024G` gives `1445H / 2024` (F4); so are the words هجري and ميلادي, and a marker behind a no-break space or a direction mark. §2 keeps each marker "as printed"; whether the words count, it does not say. None seen in the stored outputs | owner: do the words count as markers? Then B (before librarians use the app): S-22, the stored runs scored again without a call (R-21). Unrepaired: such a year is saved without its calendar, and only the reviewer can see it | S-22 |
| I-69 | bug | L | A title or degree written without a space is not flagged (label_leak): `د.محمد`, `أ.د/محمد`, `Dr.John`, `Smith,PhD`; with the space it is (F5; extraction/flags.py:53-67). None among the 522 names of S-15's runs | B (before librarians use the app): S-22. Unrepaired: the reviewer sees the name without a warning | S-22 |
| I-70 | question | M | A second abstract page that holds only the keywords counts as empty, so the whole abstract is withheld, page 1 included (F6; extraction/flags.py:131-133, service.py:211-212). The code follows §4.4's words; no such page among the 15 items | owner: is such a page a good one? Then B (before librarians use the app): S-22 (its message: S-28). Unrepaired: the librarian types an abstract that Claude read correctly | S-22 |
| I-71 | bug | L | A key with a line break inside, set in the process environment (which R-11 forbids), is accepted; each call then fails without a code, and a full traceback would show the part after the break (F7; settings.py `_key_is_trimmed`). A line of backend/.env cannot hold one | B (before librarians use the app): S-18: refused at the start. Unrepaired: a wrong installation shows no clear message | — |
| I-72 | debt | M | No test notices the loss of five protections of the key: redirects refused, the longer of two secrets hidden first, a logged stack redacted, the key search in the live check and in the smoke (F8). The code is right today | A (before S-40's paid run): five tests; S-40 changes the smoke and uses the key next. Unrepaired: a later edit can remove one unseen | S-40's paid run |
| I-73 | debt | M | No test notices three faults in failure handling: a programming error taken for a cancel, a bare connection error left without a code, the first attempt's model recorded in place of the last's (F9). The code is right today | B (before librarians use the app): S-22, with I-63. Unrepaired: S-21 and S-22 build on behaviour that nothing guards | S-22 |
| I-74 | debt | L | No test notices seven faults in values and images: a rank missing from the labels, a language decided by the department alone, 16-bit transparency, the thumbnail of the uncropped photo, the bottom margin, presentation forms in duplicates, "sent" and "failed" swapped in the CSV (F10). The code is right today | C (later): each with the step that next touches its module (S-20, S-22, S-23). Unrepaired: as I-73, with smaller effects | — |
| I-75 | bug | L | A 502 or 503 whose body says `overloaded_error` gets a second, paid attempt; D-34 and its table say 502 and 503 never do (F11; provider/classify.py:134) | B (before librarians use the app): S-22, with I-63: the code follows D-34, or the owner amends it. Unrepaired: at most one more attempt a call | S-22 |
| I-76 | bug | L | backend/.env or settings.toml saved as UTF-16 (a Notepad choice) stops the start with a raw error, not CONFIG_INVALID; a comment behind a value in .env becomes part of the value (F12; settings.py) | B (before librarians use the app): S-18, before anyone but the owner installs. Unrepaired: the operator cannot tell what is wrong (R-16, R-23) | — |
| I-77 | bug | L | `provider_ca_file` in settings.toml is accepted, though that file's comment says it never goes there (F13; settings.py:40) | B (before librarians use the app): S-18. Unrepaired: a machine's path can reach git | — |
| I-78 | bug | L | A stored password hash with an enormous cost raises instead of failing the login, and one cut to 1 byte accepts wrong passwords (11 of 4,000). Only a damaged database holds either (F14; auth/passwords.py:145-158) | B (before librarians use the app): S-19. Unrepaired: a damaged row gives an error page or a weak login | — |
| I-79 | question | L | A value that starts with `=`, `+`, `-` or `@` goes into the CSV as it is, and Excel reads it as a formula (F15; records/export_csv.py:87-100). V2 did the same; R-17 wants the value unchanged | owner, with I-10, B (before librarians use the app): S-23. Unrepaired: such a cell shows wrong in Excel; the saved record stays right | — |
| I-80 | bug | L | When the live check or the smoke stops on an error, the lines and the cost of the calls already paid are lost (F16; live_check.py:177-179, smoke.py:256-258) | A (before S-40's paid run): S-40 runs a live check. Unrepaired: money spent without a record (R-19) | S-40's paid run |
| I-81 | debt | L | Five comments describe an earlier state (F17): extraction/__init__.py, extraction/schemas.py:3, images/__init__.py, scripts/__init__.py, images/crop.py:1 | C (later): with the next step that opens each file. Unrepaired: a reader is misled (R-23) | — |
| I-82 | debt | L | Only the SDK's import is guarded by a test. A planted import of the database in the extraction, and of another module in the domain, left all 1,893 tests green (F18). The boundaries of R-25 and §4.3 hold today | B (before librarians use the app): S-18, the first step that adds HTTP and the database. Unrepaired: P2 can mix the layers unseen | — |
| I-83 | bug | L | If writing a log line fails (a full disk), Python's own handler prints a third party's message and its arguments to stderr, unredacted; the app's own lines do not leak that way (F20; observability/logs.py:50-55) | B (before librarians use the app): S-18, with the log files. Unrepaired: a library's message could show a secret on the console | — |
| I-84 | bug | M | `longest_deletion_run` follows one of several equally good alignments, so a dropped line can read shorter than it is and G-A's check on 8 words in a row stays silent: 37 of 809 cuts of 8 words unseen (F21; evals/scoring.py:240-273). The characters are counted right. S-15 is not touched: at most 4 words over every alignment | A (before S-40's paid run): in the metrics' next version (§3.2), the stored runs scored again. Unrepaired: S-40 or S-30 can pass a model that drops lines | S-40's paid run |
| I-85 | debt | M | No test notices four faults in the deciding rules: the second time measurement used after a pass, a critical error beside a lost part, G-M's bar from V2's strict matches, the margin as 5% of the higher burden (F22). The code is right today, and none could have changed S-15 | A (before S-40's paid run): four tests, `probe_missed.py` of `[DOC r63]` gives the cases. Unrepaired: S-40's edits of these rules can break one unseen | S-40's paid run |
| I-86 | debt | L | No test notices three more: either draft's reading ignored, an older run without a newer field, an outage that hides a refused key or an empty balance (F23). The code is right today | A (before S-40's paid run), with I-85. Unrepaired: as I-85, with smaller effects | S-40's paid run |
| I-87 | bug | M | The blind run, the $40 cap, the cap over a step's runs together and the second measurement hang on the name "S-15" (F24; evals/named.py:87-88, costs.py:22, run.py:354). With `--step S-40` the run shows each result at once, has $10 and no common cap, and refuses the second measurement. The plan id does not hold the step's name | A (before S-40's paid run): each a setting of the plan, not of a name. Unrepaired: S-40 runs under other rules than S-15 did, its results in sight while it runs | S-40's paid run |
| I-88 | bug | L | run.json lacks parts of the fingerprint that §3.5 and §8 promise: the timeouts, the JPEG quality, the crop's margin, the long edge, the base URL and the code's commit (F25; evals/run.py:259-289) | A (before S-40's paid run): a few more keys, needed to compare S-40 with S-15. Unrepaired: how a run was made is known from git alone | S-40's paid run |
| I-89 | debt | L | Two comments in evals/runner.py (11, 45) still name ds@v1; the runs read ds@v2.1 (F26) | A (before S-40's paid run), with I-64 in the same file. Unrepaired: a reader is misled | — |
| I-90 | debt | L | Eight sentences of the docs are wrong, out of date or imprecise (T1 to T8 of `[S-17 FINDINGS]`), one number among them: CLAUDE_V3_BUILT §3.3 has 8 words missing in a row on item04's page, and it is 11 | C (later): T1, T4, T5, T7 and T8 corrected at the next kickoff, if the owner agrees; T2, T3 and T6 become true with I-75, I-69 and I-88. Unrepaired: the next step reads them as current truth | — |
```
- From CLAUDE_V3.md §3.3, the baseline's rules:
```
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
of `[DOC r42]`; I-05). 
```
- From CLAUDE_V3.md §3.1, ds@v2 as repaired in S-12:
```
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
```
- From CLAUDE_V3.md §5, the seven superseded rows (D-02, D-06, D-11, D-12, D-15 to D-17):
```
| D-02 | Superseded (by D-30) | OpenAI is the only model provider, for metadata and abstract (owner). Planning addition (I-06): an exit path is recorded before S-15 | Cross-provider comparison or a second provider (owner declined); PP-OCRv5 for the abstract; Surya OCR 2 (owner: never re-propose) | No candidate passes S-15 after S-16; deprecation notice; the owner asks |
| D-06 | Superseded (by D-31) | The model is chosen by measurement between gpt-6-luna and gpt-6.1-sol (owner); method in §3.4 | GPT-5 family (shuts down 2026-12-11); GPT-4o (owner; the "retiring" premise was overstated, see record). Not a candidate (planning): gpt-6-astra, kept as exit option | Deprecation notice; canary alert (§3.6); a new model in the same tier |
| D-11 | Superseded (by D-35) | Docs: CLAUDE.md rules, CLAUDE_V3.md plan, append-only HISTORY; V1 spec kept as CLAUDE_V1.md; CLAUDE_V2.md frozen | One growing plan file as in V2; rules inside CLAUDE_V3.md with CLAUDE.md as a pointer; many small files under docs/ (shelved) | CLAUDE_V3.md fails its lint budget, or compaction (CLAUDE.md §5 item 12) no longer clears the warning; a second developer |
| D-12 | Superseded (by D-32) | Responses API with strict structured outputs through the openai SDK (exact pin) | Chat Completions; JSON mode without a schema | SDK major version; Responses deprecation |
| D-15 | Superseded (by D-33) | The backend normalizes and sizes every image per slot; `detail="original"`; HEIC decoded on the server | Provider auto-sizing; one size for all slots; client-side processing | OpenAI documents Luna/Sol sizing; a sweep favours another setting |
| D-16 | Superseded (by D-32) | Request contract §4.5: `store=false`, default service tier, caching off, explicit effort and output cap, no temperature or seed | SDK and account defaults | Background mode adopted; zero data retention granted |
| D-17 | Superseded (by D-34) | Retry policy and deadlines §4.6: SDK retries off; at most one visible retry, only for the transient classes listed there (timeouts, network, 408, 409, 5xx, 429 slow_down or code-less, schema_invalid, empty); never on other 4xx, refusals, filters, truncation or billing codes | SDK default retries; no retries at all | Measured transient failure rate above 2% |
```
- From CLAUDE_V3.md §7, the row I-18 as it stood:
```
| I-18 | question | L | Parked ideas: batch or queue UI; RAG search; server sync; born-digital PDF lookup, the owner's Option B (owner, 2026-10-19 and 2026-10-23): take the abstract (and its keywords, as field-contract@v1 defines them) from the library's thesis-PDF repository, matched by title and author; PDF text extraction is unreliable for Arabic, so a later design would render the matched abstract page to an image and use the same abstract call; nothing is built now (D-29); the questions for the library come later. The owner's wider aim (2026-10-29): Saudi public and municipal libraries, books as well as theses. Parked with it: the back of a Saudi book's title page usually carries the ISBN, the legal-deposit number, the publisher and King Fahd National Library's cataloguing-in-publication data (KFNL issues the deposit number before publication, is the national ISBN centre and has its cataloguing card printed in the work, `[DOC r8]`; the placement on the back of the title page is unverified); these fields are outside the current contract (classification, which Midad requires, is I-53's); nothing is built now (D-29) | after the pilot | — |
```
- From CLAUDE_V3.md §7, the row I-39 as it stood:
```
| I-39 | risk | M | The dev budget is the owner's plan credit: $100 per billing cycle, expiring at the cycle's end with no rollover, while the Console's spend counters reset on the 1st (UTC); a paid run that crosses the expiry or a limit stops mid-run (requests stop; nothing is charged). The credits and keys before (workspace library-tool-dev): HISTORY `[DOC r61]`; the older key, which would have expired on 2026-12-31, is disabled and deleted (the owner's word, 2026-12-26, decision 2 of `[DOC r61]`); the key in use, scoped to the same workspace, expires 2027-03-31 and passed the live check twice (the owner, 2026-12-23, `[DOC r54]`). Of the money: the credit now (owner, 2026-12-22 and 2026-12-23, `[DOC r51]`, `[DOC r54]`): $100.00, expiring 2027-01-03 06:29 UTC, no payment method; S-14's one run spent $7.22 of it on 2026-12-23, so about $92.77 should remain, and about $72.77 of the workspace's $80 for December, both by calculation, which the owner's next check confirms; before S-15's run the owner's word, without figures (2026-12-24, decision 2 of `[DOC r58]`): the credit and the workspace headroom each cover $36.36; S-15's run and its second measurement then spent $19.48 on 2026-12-24 (cap $40), so about $73.29 of the credit and $53.29 of the workspace's December limit should remain, by calculation, up to $1.06 less if the 4 attempts without an answer were billed, which the owner's next check confirms; the live check of 2026-12-26 cost $0.0028 (`[DOC r60]`) | each paid run inside one cycle; the §3.4 Console check before every paid run; (the plans for S-04 and S-37: HISTORY `[DOC r61]`); the owner renews the key in use before 2027-03-31 | — |
```
- From CLAUDE_V3.md §7, the row I-58 as it stood:
```
| I-58 | risk | M | ds@v2's references come from two Claude models, one of them Opus 5.5, an S-15 candidate (the ds@v2 method of `[DOC r41]`): a misreading both drafts share becomes the reference, which favours Opus over Sonnet in S-15 and lowers V2's bar where print is ambiguous (what S-37's run showed of it: HISTORY `[DOC r61]`) | S-15's blind sitting checked it (how: HISTORY `[DOC r61]`). The five full reads bound the rate of shared errors (`[I-60 CLOSED]`). Done (2026-12-26, `[DOC r59]`): item01's 5 spans stand as before, and they no longer matter: 8 of 9 runs of either model read them so in S-15, and the pick is the same with either draft's reading. What decides now is the shape of 3 apostrophes on item05's page, which the owner confirmed as the references have it: 1 of 9 Opus runs and no Sonnet run writes it so. What stays of the risk is an error that both drafts share | — |
```
- From CLAUDE_V3.md §7, the row I-28 as it stood:
```
| I-28 | risk | M | Model behaviour changes under the same id through serving changes (the weights are pinned; the router, safety classifiers and sampling can change), or a retirement forces a change (at least 60 days' notice). A change seen, after the fact, between S-37 (2026-11-17) and S-15 (2026-12-24) with the same abstract prompt, the same sent images and the same model ids (`[DOC r59]`; ds@v2, 9 runs a model): the characters to fix in the abstracts went from 199 to 59 on Sonnet and from 37 to 105 on Opus, and Sonnet's dashes at item01's 5 spans from 8 of 9 runs to 1; whether serving or chance did it is unknown | fingerprints, drift canary, correction telemetry | — |
```
- From CLAUDE_V3.md §7, the row I-22 as it stood:
```
| I-22 | risk | H | Claude's abstract transcription falls below the V2 bar (dropped or rewritten lines), with no in-plan fallback; the only public number is third-party (`[S-36 FINDINGS]` F22: Opus 5.5, 10 real scans, one run), none for Sonnet 5.5; S-37's indicative numbers: HISTORY `[DOC r61]`; S-15's decision runs on ds@v2.1 (`[DOC r59]`): all six abstract setups pass G-A, 99.87% to 99.98% against its bar of 94.34%, the lowest page-run 96.9%, the longest deletion run 4 words, none translated, summarised or looped | S-15's gates, passed; S-30's holdout, then the D-30 exit path | — |
```
- From CLAUDE_V3.md §5, the row D-05 as it stood:
```
| D-05 | Accepted (explicit, 2026-10-10; drafting sessions 2026-11-21) | Sending thesis photos to the model provider (Anthropic, D-30) is acceptable: names and abstracts are already public on the library website (owner; the basis applies to Anthropic, owner, 2026-10-19). Planning addition (accepted with I-02, 2026-10-16): a university deployment also needs the university's approval. S-12's drafting sessions (owner, 2026-11-21, `[DOC r44]`, superseding Q1 (a) of `[DOC r42]`): the theses' title pages, names and abstracts are public data, published on the university library's open website, so their photo copies go to Anthropic through the owner's Claude Code subscription with claude.ai's model-improvement setting on, as the owner keeps it; no account setting is a precondition; R-10 unchanged | V1 "No cloud APIs, ever" (superseded) | The university refuses; typical photos found to carry non-public data |
```
- From CLAUDE_V3.md §5, the row D-31 as it stood:
```
| D-31 | Accepted (explicit, 2026-10-19; grids and rule 2026-10-23; abstract low 2026-11-15; the tie-break's order 2026-12-24) | claude-sonnet-5-5 and claude-opus-5-5 are compared by numbers (owner). The indicative S-04 smoke and S-37 full run on ds@v1 drop only setups clearly worse on every measure; S-15 compares the remaining setups on ds@v2 with frozen prompts, 3 runs each, and picks the winner by §3.4: within the noise margin fewer critical errors, then more stable, then the lower measured burden, then faster, lower cost and lower effort (accuracy matters, cost does not: owner, 2026-12-24, before any S-15 run, decision 5 of `[DOC r56]`); then the split rule. Grids: metadata Sonnet at effort low, medium and high, Opus at low and medium; abstract both at low, medium and high (low added: Q4 (a) of `[DOC r33]`); adaptive thinking | claude-haiku-5-5 as a candidate (owner, 2026-10-19) | A retirement notice; a drift-canary alert (§3.6); production cost matters (Haiku); a new Sonnet or Opus model id (fired on 2026-12-21 by the 5.6 models: S-14 and S-15 stay on 5.5, decision 4 (a) of `[DOC r52]`, owner, 2026-12-22; 5.6 after S-17, in S-40, a step of its own before the pilot: owner, 2026-12-26, decision 1 of `[DOC r61]`; I-61) |
```
- From CLAUDE_V3.md §7, the row I-61 as it stood:
```
| I-61 | question | M | Sonnet 5.6 and Opus 5.6 came out on 2026-12-21 at the 5.5 models' prices (`[DOC r51]`), which fired D-31's trigger; S-14 and S-15 stay on the 5.5 models, on which every measurement so far was made (decision 4 (a) of `[DOC r52]`, owner, 2026-12-22). The comparison is S-40's: right after S-17, a step of its own before the pilot (owner, 2026-12-26, decision 1 and Q1 (a) of `[DOC r61]`); what its spec settles: its outline (§6); this row as it stood: HISTORY `[DOC r61]` | S-40: the winner against its 5.6 twin (owner, 2026-12-24, decision 13 of `[DOC r55]`), Opus 5.5 against Opus 5.6, both at effort low for both parts (D-36), same items, prompts and metrics; another model id is adopted by numbers only (R-21) | S-34 |
```
- From CLAUDE_V3.md §7, the row I-23 as it stood:
```
| I-23 | risk | H | A broken or too-small ruler picks the wrong model, or prompts overfit the 15 items. Seen in S-15 (`[DOC r59]`): both models are far above every bar, and the 15 items cannot tell them apart (their best pairings are 0.022 characters an item apart, the margin 1.0), so the rules' pick between them is chance | proofread ds@v2, adjudication, 3 runs, noise margin, frozen prompts, holdout | — |
```
- From CLAUDE_V3.md §6, P0's exit criteria:
```
- P0: tag `v2-final`; V3 docs on `v3` with the doc lint passing; deny rules active; inventory done (it stands in for a
  P0 review); plan credit linked and a dev workspace with a spend limit (S-03); S-06 questions sent.
```
- From CLAUDE_V3.md §3.1, the photos' abstract pages and the 49th photo:
```
; abstract pages on items 01–12, none on 13–15; two-page
abstracts on 01, 05, 06, 08, 09, 12 (01, 06, 08, 09 bilingual). A 49th photo, item10's second abstract image
(abstractEN.jpg), was deleted in V2 Step 20 and exists only in git history; it does not return: 48 photos
are kept (Q11 (a) of `[DOC r40]`; `[S-05 FINDINGS]` VC-19).
```
- From CLAUDE_V3.md §4.15, why anthropic is pinned at 2.3.0:
```
anthropic 2.3.0 (installed, S-10 round 1, by the 7-day rule:
  2.4.0 to 2.6.0 were under 7 days old at install, `[DOC r21]`; 2.4.0, uploaded 2026-11-02T19:08:03Z, passes it from
  2026-11-09 19:08 UTC, an upgrade being its own step, R-26, `[DOC r25]`; the 2.x line sends API version 2026-10-21; Python
  ≥ 3.10, 3.14 listed; Apache-2.0) · 
```
- From CLAUDE_V3.md §3.2, how the metrics became @v2:
```
 Every metric but
  `field_lenient@v1`, which already read a mark as a space, became @v2 before any baseline was computed; the @v1
  numbers (S-04's and S-37's reports) are never compared with @v2's.
```
- From CLAUDE_V3.md §3.2, how they became @v3:
```
 Every metric but `field_lenient@v1`, which
  already read the three alike, is @v3 by it; the @v2 numbers (S-12's reports) are never compared with @v3's.
```
- From CLAUDE_V3.md §3.4, the 2-point margin's reason:
```
- The 2-point margin trades a little abstract accuracy for removing V2's whole server failure class; the owner accepted
  it explicitly (Q1 (a) of `[DOC r53]`, 2026-12-24).
```

## [I-50 CLOSED] 2026-12-27 — A home folder's path becomes `~` in every log line

Row at closing:
| I-50 | risk | M | Absolute file paths in log lines (traceback frames, a `py.warnings` line's source) carry the OS account name; no redaction class covers a home-directory path (`[DOC r19]`, `[DOC r20]`) | S-18, round 1: a home folder's path becomes `~` in every log line | — |

Answer (S-18 round 1, `[DOC r66]`): the redaction turns a home folder's path of macOS, Linux and Windows, with either slash and
doubled backslashes, into `~`, in values, keys, messages, tracebacks and stacks. Guarded by
test_a_home_folder_becomes_a_tilde_in_values_keys_and_text (15 paths), test_other_paths_stay (test_redact.py) and
test_a_home_folder_never_reaches_a_line (test_logs.py). What stays: the second word of a Windows account name with a space,
when the path ends an unquoted text.

## [I-71 CLOSED] 2026-12-27 — A key with anything but printable ASCII is refused at the start

Row at closing:
| I-71 | bug | L | A key with a line break inside, set in the process environment (which R-11 forbids), is accepted; each call then fails without a code, and a full traceback would show the part after the break (F7; settings.py `_key_is_trimmed`). A line of backend/.env cannot hold one | B: S-18: refused at the start. | — |

Answer (S-18 round 1, `[DOC r66]`): the key may hold printable ASCII characters only, so a line break, an invisible character or
a letter of another script stops the start with CONFIG_INVALID, which names the setting and never the value. Guarded by three
cases of test_refusals_name_the_setting_never_the_value (test_settings.py).

## [I-76 CLOSED] 2026-12-27 — A settings file that is not UTF-8, or a comment behind a value in .env, is refused by name

Row at closing:
| I-76 | bug | L | backend/.env or settings.toml saved as UTF-16 (a Notepad choice) stops the start with a raw error, not CONFIG_INVALID; a comment behind a value in .env becomes part of the value (F12; settings.py) | B: S-18, before anyone but the owner installs. | — |

Answer (S-18 round 1, `[DOC r66]`): both files are named with the way out ("save the file as UTF-8"), and Python's own error, which
carries the file's bytes, is neither quoted nor chained; a comment behind a value is refused with its line number. A `#` inside a
value (`one#two`) or inside quotes stays part of it. Guarded by test_a_file_that_is_not_utf_8_is_refused_by_name (6 cases),
four cases of test_refusals_name_the_setting_never_the_value and test_a_hash_that_starts_no_comment_stays_in_the_value.

## [I-77 CLOSED] 2026-12-27 — A CA file in settings.toml is refused

Row at closing:
| I-77 | bug | L | `provider_ca_file` in settings.toml is accepted, though that file's comment says it never goes there (F13; settings.py:40) | B: S-18. | — |

Answer (S-18 round 1, `[DOC r66]`): `provider_ca_file` is refused there like the key and the proxy, with its own reason, a path
of one machine; DATA_DIR gets the same rule. Guarded by two cases of test_refusals_name_the_setting_never_the_value.

## [I-82 CLOSED] 2026-12-27 — Every boundary that an import can break has a test

Row at closing:
| I-82 | debt | L | Only the SDK's import is guarded by a test. A planted import of the database in the extraction, and of another module in the domain, left all 1,893 tests green (F18). The boundaries of R-25 and §4.3 hold today | B: S-18, the first step that adds HTTP and the database. | — |

Answer (S-18 round 1, `[DOC r66]`): tests/unit/test_module_boundaries.py holds seven boundaries of R-22, R-25 and §4.3 against the
source of libtool/, evals/, scripts/ and tests/; the extraction's is followed through other modules. Each forbidden import is planted
in a synthetic tree and found, in every form Python has. What no import shows is named at the head of the file. The real
code broke none.

## [I-83 CLOSED] 2026-12-27 — A log line that cannot be written leaves a fixed line, never the message

Row at closing:
| I-83 | bug | L | If writing a log line fails (a full disk), Python's own handler prints a third party's message and its arguments to stderr, unredacted; the app's own lines do not leak that way (F20; observability/logs.py:50-55) | B: S-18, with the log files. | — |

Answer (S-18 round 1, `[DOC r66]`): the console's and the files' handlers write one fixed JSON line to stderr, with the error's
type and number, in place of Python's own report; when stderr fails too, nothing is raised. Guarded by
test_a_line_that_cannot_be_written_leaves_a_fixed_line_never_the_message and test_a_line_that_stderr_itself_refuses_stops_nothing
(test_logs.py), and test_a_write_that_fails_costs_that_line_only_and_never_shows_it (test_log_files.py).

## [DOC r66] 2026-12-27 — S-18 build round 1 of 4: owner decisions 1 and 2; the server's packages, its settings and log files; seven repairs of the review; I-50, I-71, I-76, I-77, I-82 and I-83 closed

- Kickoff (CLAUDE.md §5 items 0 and 2): branch v3-step-18-backend-app at 0a7e991 (the r65 commit), equal to its origin branch;
  `git fetch`: `origin/v3` still 48a59a3, so no merged step to record and nothing to archive; no PR for S-18 yet; docs at r65
  and clean; the doc lint passed. CLAUDE.md, CLAUDE_V3.md and CLAUDE_V3_BUILT.md read in full to their END lines.
- Owner decisions (the prompt, 2026-12-27), each cited "decision k of `[DOC r66]`":
  1. Q1 of `[DOC r65]`, (a): WAL as planned; only one connection ever writes, and the others only read.
  2. Q2 there, (a): one backup a day with 30 kept, one before each database upgrade with 10 kept, and an optional second folder.
- State changes: S-18 Planned → In progress; I-50, I-71, I-76, I-77, I-82 and I-83 open → closed; I-62 stays open until the Windows
  CI job shows LF. No decision row changed.
- The packages (AC-1), read again on PyPI on 2026-12-27 at 07:12 UTC, so nothing uploaded after 2026-12-20 07:12 UTC:

  | Package | Uploaded | Licence | Why it is needed |
  |---|---|---|---|
  | fastapi 0.168.3 | 2026-12-17 | MIT | the routes and the check of what they receive (D-08) |
  | starlette 1.11.2 | 2026-12-19 | BSD-3-Clause | what FastAPI is built on; the middleware uses it directly, so it has its own pin |
  | uvicorn 0.58.0 | 2026-12-16 | BSD-3-Clause | the web server that opens the port |
  | click 8.5.1 | 2026-11-06 | BSD-3-Clause | uvicorn needs it |
  | annotated-doc 0.0.7 | 2026-11-18 | MIT | FastAPI needs it |

  None is withdrawn or has a known vulnerability listed; all are pure Python. Four name Python 3.14 themselves; click names no
  single version and asks for 3.10 or newer. The lock file gained these five and changed no other package. One lock for the three
  systems, counted from uv.lock itself: 34 packages on macOS (arm64) and Linux (x86_64), 35 on Windows (colorama only there), each
  with a wheel for that system and its SHA-256, the shared 34 at the same version. FastAPI answers a request through httpx2's
  `ASGITransport` with warnings as errors, and loads no OpenTelemetry SDK.
- Chosen in this round, inside what the spec leaves open:
  - DATA_DIR must be there already; the server never makes it. A mistyped path, or a disk that is not connected, would otherwise
    become a new and empty database without a word (R-15). The logs folder inside it is made.
  - The host is a loopback address, never the name localhost, whose meaning the system decides; the port is 1024 or higher.
  - A full log file is renamed once, to the UTC time, and not numbered: Python's own numbering renames every older file first, and
    on Windows, while another program holds the newest one, each new try would push an older one out until none is left.
  - The boundary test follows the extraction's imports through other modules. For the other boundaries it reads direct imports:
    a route, for one, reaches the provider through the extraction, as planned.
- The repairs' tests, run first on the code before them: 32 failed, each for its own fault (I-50, I-62, I-71, I-76, I-77, I-83), and
  168 of the same files passed. I-82 is a missing test, not a fault: its proof is the planted imports.
- Checked:
  - [unit, integration] 2,051 tests pass (1,893 at r65): 59 new in test_settings.py, 10 in test_log_files.py (new), 3 in
    test_logs.py, 20 in test_redact.py, 62 in test_module_boundaries.py (new), 2 in test_extraction_prompts.py, 1 each in
    test_environment.py and test_extraction_service.py. The same with the temporary folder under a home folder's path, as on the
    Windows runner. ruff, format, mypy (196 files) and `uv lock --check` are clean.
  - [integration, stub] The two requests of a synthetic item are byte for byte those of the untouched tree (SHA-256 a630137b0f6e710c…
    and c94b2ef890f6b2df…; the headers alike), now pinned by a test: the provider path is untouched (R-28, decision 7 of `[DOC r65]`).
  - 58 deliberate breaks in scratch copies: 24 in the settings, 15 in the logs, 6 in the home-folder rule, 3 in the prompt files, 9 in
    the boundaries and 1 on the wire; each caught. The first run caught 52 of 56: 2 had found gaps in the tests, a link to a
    folder inside V2's data and a package's own file behind a module, which got their cases; 1 had not been applied and 1 was
    misread by the script. The last run had two breaks more.
- Found and corrected in this round's own code before its end: a URL of the form file:///Users/… lost its scheme's last letter with
  the home folder; after a turn-over whose close failed, every later line would have been lost with it; the boundary test let the
  domain import anything at first, which its planted cases showed.
- For whoever has a backend/.env: a comment behind a value now stops the start, with the line's number. This session cannot know
  whether the owner's file has one (it is never read, R-11).
- Proposed in the report as a new issue row, not added (R-07): risk, M: nothing refuses a DATA_DIR on a network share, which §4.8 rules out; SQLite's
  WAL needs one machine. A path that names its server is easy to refuse, a mapped drive is not.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-18 spec: Q1 and Q2 moved from "Open for proposal" to Decided, Touches
  (libtool/server_settings.py and settings_files.py), round 1's count, its STATUS (new); §4.8; §4.15's three pins as installed; §7's owner
  queue and I-62.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §4.3 (settings, extraction, observability), §4.11 (the log files, the fixed line, the
  home folders), §4.14 (tests, `.gitattributes`, CI); CLAUDE_V3 §4.8, §4.11, §4.15.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.8; §4.11; §4.15; §6 (row S-18); §7 the owner queue, I-62, and I-50, I-71,
  I-76, I-77, I-82, I-83 (moved to their closing entries); §9 S-18 (above). CLAUDE_V3_BUILT: header; the sections above. This
  file: six closing entries and this one.
- Checked and left unchanged: R-11, R-23, R-25, R-31 and §4.3's table; §4.12, whose request codes round 4 confirms; I-90.
- Dismissed:
  - dismissed: tests/unit/test_provider_imports.py and the new boundary test read imports in two ways — each says what the other
    guards, and one shared reader would tie R-24's guard to a file that changes with every new module.
  - dismissed: the console's fixed line repeats for every line that fails — each is a line that is missing, and the console is not kept.
  - dismissed: fastapi 0.168.5 is newer — uploaded 2026-12-25, inside the 7 days.
- Documentation domains: pypi.org
- R-12 (reported, never a stop): code 398 counted lines (new files 124, of which 41 moved from settings.py; changed 274), tests 793 (new
  files 404, changed 389), docs 220: 1,411 in all, against the estimate of about 550. Two thirds is the proof, as in S-15. The lock
  file is not counted. At this pace round 2's estimate of about 600 is about 1,500.
- Size at the end: CLAUDE_V3.md 137,221 bytes and 1,107 lines, CLAUDE_V3_BUILT.md 41,817 bytes and 396 lines and CLAUDE.md 19,914 bytes and 116 lines, against budgets of 125,000 and 40,000 bytes and
  limits of 135,000, 50,000 and 20,000; inside a step nothing stops for it.

## [DOC r67] 2026-12-27 — S-18, fix round after round 1: the red Windows CI job; one test timed the machine and not the code; no product code changed

- Before the edits (CLAUDE.md §5 item 2): branch v3-step-18-backend-app at 553211d (round 1's commit), equal to its origin branch
  and to the head of PR #36 (a Draft, open); docs at r66 and clean; the doc lint passed. CLAUDE.md, CLAUDE_V3.md and
  CLAUDE_V3_BUILT.md read in full to their END lines. A fix round inside a step: no kickoff, nothing to archive.
- From the prompt (owner, 2026-12-27): on 553211d backend-linux is green and backend-windows red; the owner's own backend/.env passes
  the stricter settings check of round 1.
- What failed (the job's log, read with gh): the step "Unit tests", 1 of 1,813: tests/unit/test_image_timeout.py,
  `test_slow_work_times_out_within_the_timeout_with_one_log_record`, line 56: `assert ticks >= 5`, `assert 0.0 >= 5`. The error code,
  the time (0.2 to 1.0 s) and the one log record were right. Every other step and test passed, round 1's own included: the prompt files
  have LF line ends in the Windows checkout, and a log file turns over while a reader holds it.
- The cause, in the test and not in the product: to show that the event loop stays free while a photo's decoding hangs, it counted
  how often a 10 ms timer fired within a real 0.2 s. The 0.2 s begin before the decoding thread is started, and Python waits
  there until the system has started it. When that takes about 0.2 s, the timeout is due before the timer's first turn: 0 ticks. So it
  measured the speed of the machine. The test is S-09's (2026-10-31) and had passed in every other of the last 40 CI runs; the
  runner's speed varies: the same 1,656 tests took it from 40.5 to 74.6 s in five earlier runs.
- Shown on the Mac, on the unchanged test: with the thread's start delayed by 0.19 s or more it fails with the same line and the same 0.0,
  by 0.15 s with 4.0, and by 0.05 s or not at all it passes. With 120 test runs at once on 8 cores it failed 60 of 60 times, 25
  of them with 0.0; 30 failed on its other limit, `elapsed < 1.0`: the same fault. What the log cannot show is which step in
  those 0.2 s was slow on the runner; the thread's start is the only one that waits for the system.
- The product is right: `normalize_image_async` gave the right error in every such run. Its real timeout is 20 s.
- The repair (tests/unit/test_image_timeout.py alone): the test sets the event loop's clock itself (`loop.time`), so the timeout is due when the
  test says so, and it checks an order: the loop answers a call from the hung thread; at 0.18 s nothing has ended; at 0.2 s the error is
  there, while the thread still hangs. It runs once more with each thread started 0.3 s late, which the old one fails. A pause of the
  function's own on the loop, which the old upper limit could notice, has a test of its own: the shortest of five tries, under 0.5 s.
- Not looser, shown with 14 planted faults in scratch copies: the new tests catch all 14, the old one 11. It missed a timeout one and a half
  times or four times too long, and a pause of 0.6 s. A first version of the repair missed the pause of 1 s that the old one
  caught; the test of the shortest try closes that.
- Checked: [unit, integration] 2,053 tests pass (2,051 at r66: one test became two, and one of them runs twice); ruff, format, mypy (196 files) and
  `uv lock --check` clean; the new tests 60 of 60 under the load above, with one stall of 9 s, and with a clock step of 15.6 ms,
  as Windows had it. Only CI can show them on Windows.
- Rounds 2 to 4: the same fault can hide where a test waits: AC-7 (a held file), AC-8 (a second process), AC-9 (a day passes) and most of all AC-11
  (200 ms). The guard stands in the S-18 spec, under "Open for proposal"; how AC-11 counts its 200 ms is asked in the report.
- Proposed in the report as new issue rows, not added (R-07):
  - debt, L: test_extraction_flags.py's `< 1.0` for a long page is one try in real time. It takes 0.02 s here, so only a pause of
    about a second would fail it. Proposed: the shortest of five tries, in round 2.
  - risk, L: a photo's 20 s include the wait for a free thread. Decodes that hang keep theirs, so when all are taken (12 on the
    Mac; the number of cores plus 4) a good photo ends as IMAGE_DECODE_TIMEOUT without having been opened; shown with synthetic bytes. For S-20.
- The other red run of the last 40, on c9f98c7 (2026-11-21, S-12), had another cause: a path's separator in test_ds_v2_prepare.py.
- State changes: none; S-18 stays In progress. I-62 stays open until the Windows job is green.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-18 spec: "Open for proposal" (the tests that wait), the rounds table (this round), the
  STATUS (CI, this round, what is not verified); §7's owner queue and I-62.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §4.14.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §7 the owner queue and I-62; §9 S-18 (above). CLAUDE_V3_BUILT: header; §4.14. This
  file: this entry.
- Checked and left unchanged: R-28, R-32; §4.4 and BUILT §4.4 (the decode timeout); AC-11's text; test_logs.py's test of the same timeout, which
  asks for no speed.
- Dismissed:
  - dismissed: fewer ticks, a longer timeout or another try on Windows — each leaves the test measuring the machine.
  - dismissed: skipping the test on Windows, or marking it as expected to fail there — it fails on a busy Mac too.
- Documentation domains: none read this round
- R-12 (reported, never a stop): tests 46 counted lines, docs 71, code 0: 117 in all.
- Size at the end: CLAUDE_V3.md 138,260 bytes and 1,114 lines, CLAUDE_V3_BUILT.md 42,041 bytes and 398 lines and CLAUDE.md 19,914 bytes
  and 116 lines; over the budgets of the first two, as at r66: the next kickoff's compaction.

## [I-62 CLOSED] 2026-12-27 — The prompt files keep their LF line ends in a Windows checkout

Row at closing:
| I-62 | risk | M | A Windows checkout with git's usual setting can give the prompt files CRLF line ends, and the loader would then send another text than the frozen one (seen on a CRLF copy, `[DOC r54]`); every paid run so far was on the Mac, and CI sends nothing. The prompt files only: the CSV export is CRLF on purpose (owner, 2026-12-24, decisions 2 and 8 of `[DOC r55]`) | Built in S-18's round 1: `.gitattributes` keeps the files at LF, the loader refuses any bytes but the ones it knows, and the Windows CI job shows `git ls-files --eol`; closed when that job is green (on round 1's commit this step passed and one test failed, `[DOC r67]`) | — |

Answer (S-18, `[DOC r68]`): on ce0ac8b both CI jobs are green, and the Windows job's own output was read before this was closed: the step
"The prompt files kept their LF line ends (I-62)" ran and lists the five prompt files, each `i/lf w/lf attr/text eol=lf`. Guarded by
`.gitattributes`, by that step, which fails on any other line end or when it finds no file, and by the loader, which refuses a prompt
whose SHA-256 it does not know. Since round 2 all three hold for the migrations' SQL files too.

## [I-91 CLOSED] 2026-12-27 — A limit in real seconds no longer rests on one try

Row at closing (added and closed in the same round; owner, 2026-12-27, decision 2 of `[DOC r68]`):
| I-91 | debt | L | test_extraction_flags.py times the loop rule on a long page once, in real time, against 1 s. The rule takes 0.02 s on the Mac, so only a pause of the machine of about a second would fail it: the fault of `[DOC r67]` in small | S-18, round 2: the shortest of five tries | — |

Answer (S-18 round 2, `[DOC r68]`): the test counts the shortest of five tries. With the first try held up for 1.2 s the old test fails and the
new one passes; with the rule itself made that slow, both fail.

## [DOC r68] 2026-12-27 — S-18 build round 2 of 4: the database, its upgrades, one writer, one process per data folder; owner decisions 1 to 5; I-62 and I-91 closed; I-92 and I-93 added

- Before the edits (CLAUDE.md §5 item 2): branch v3-step-18-backend-app at ce0ac8b (the fix round's commit), equal to its origin branch
  and to the head of PR #36 (a Draft, open); `git fetch`: `origin/v3` still 48a59a3; docs at r67 and clean; the doc lint passed. A
  round inside a step: no kickoff, nothing to archive.
- From the prompt (owner, 2026-12-27): both CI jobs are green on ce0ac8b (read with gh: so they are), and the owner's own backend/.env
  passes the stricter settings check, which also answers what `[DOC r66]` could not know.
- Owner decisions (the prompt, 2026-12-27), each cited "decision k of `[DOC r68]`":
  1. AC-11, (a): the backup and the write stay open until /api/health has answered; of 20 answers the middle value is under 200 ms, and the
     slowest is reported.
  2. Both points of `[DOC r67]` become issue rows: the test limit (I-91), repaired in this round, and the wait for a free thread (I-92), S-20's.
  3. The guard for tests that wait is accepted for rounds 2 to 4.
  4. The point of `[DOC r66]` becomes a row (I-93), and this round refuses a DATA_DIR given as a network path; mapped drives stay for S-32.
  5. I-62 closes on the green Windows job, once its output shows that the line-end check ran.
- State changes: I-62 open → closed; I-91 new → closed; I-92 and I-93 new, open. S-18 stays In progress. No decision row changed.
- AC-6, the proof on V2's real database (by hand on the Mac, on a copy in a temporary folder, twice; the second time on the final code):
  records 9 before and 9 after, all 7 of V2's columns equal in type and bytes, `extracted_json` 9 of 9 and `final_json` 9 of 9 byte for byte;
  users 1 and 1, 5 of 5 columns; whole-table fingerprints a65b0d766a9193d4 and 9b86e362a8cc7b4e, the same before and after; the backup made
  before the upgrade holds the same values; a second start changed no byte; 1 account with the role admin, which owns all 9 records;
  `integrity_check` ok. The original: SHA-256 c265d3bd144d04fd9ba214d5140bbd8352acf05c70c3b14a080c4fd59f46158d, its size, time and folder the
  same before and after. The script opens it only as bytes, never with SQLite. The copy is deleted.
- AC-5, a failed upgrade (synthetic files): a third migration adds a column, overwrites every record's JSON, deletes the account and then
  fails; another breaks a reference, which only the end of the transaction notices. Each on V2's file and on this version's: the
  file's SHA-256 is the one before, the backup beside it holds the same values, and the program starts on it afterwards. An upgrade
  killed after it had already written into the file is undone by the next start.
- Chosen in this round, inside what the spec leaves open:
  - A new database gets no backup: nothing is there to copy. R-29 says "each preceded by an automatic backup"; the report names this.
  - All missing migrations run in one transaction, so there is no state between two of them; the backup is made inside it, so nothing
    can change between the copy and the upgrade.
  - The file keeps V2's name, library.db. V3's columns are nullable. V2's rows keep NULL in `created_at_utc` and `updated_at_utc`.
  - A file with no account or with several gives nobody a role or a record. V2 made exactly one; if a file with none ever comes, S-19's
    setup decides who owns its records.
  - The backup before an upgrade is built here, since AC-5 needs it; the daily one, the numbers kept, BACKUP_DIR and the restore are
    round 3's. A start that meets a program about to write makes its backup and then ends as DB_BUSY; round 3's turn-over limits these.
- Found while building, not in the spec, and closed here:
  - SQLite replays the `library.db-wal` of a crashed database over another file that was copied to the same name, without a word: a V2
    file put there would have been overwritten by the old tables. The start refuses it (tested). For two V3 files it cannot tell:
    noted for round 3's restore.
  - SQLite opens a file it may not write without an error, and would fail at the first save. The start asks first.
  - Python's backup call tries again without end while another program holds the file. The start begins to read first, so it ends as DB_BUSY.
- The guard (decision 3), test by test: every wait is for a line from the other process, an event, or a thread's result, with a limit of 60 s
  that only ends a test that would hang; no test sleeps or measures a time.
  - DB_BUSY: the other program holds the file until the test tells it to let go, after the error has come; the 50 ms wait may end late.
  - The second start: the first one says "runs" while it holds the lock, and is killed only after the second one has said INSTANCE_LOCKED.
  - Turns: the first write ends after the second thread has said that it comes; the order is checked, not a time.
  - Eight writers, four readers: how many are inside a write is counted inside it; the readers stop on an event.
  - The killed upgrade: it says "halfway" from inside the migration's SQL and is killed there.
  - Run as decided, all 52 tests: with every thread started 0.3 s and 1 s late, and 64 whole runs, 32 at once on 8 cores: all pass. An
    earlier set of 32 had one run without a result: pytest's own clearing of the temporary folder that all 32 shared; each has its own since.
- Checked:
  - [unit, integration] 2,117 tests pass (2,053 at r67): 52 in tests/integration/server (36 the start, 7 the writer, 3 the lock, 6 the check's
    script on synthetic files), 11 new in test_settings.py, 1 in test_module_boundaries.py. ruff, format, mypy (210 files) and
    `uv lock --check` are clean; no package was added; the two requests on the wire keep their exact bytes.
  - The repairs before them: the 5 network paths were accepted by the code of r67 and are refused now (R-28); I-91, above.
  - 70 deliberate breaks in scratch copies, each caught: 5 in the lock, 22 in the open database, 17 in the checks and the upgrade, 4 in the
    backup, 4 in how a connection is opened, 2 in the failures, 3 in the settings, 7 in the migrations' SQL, 4 in the check's script, 1 at
    the boundary and 1 against the time limit (I-91). A first run caught 62 of 67: one had hit a check that nothing needed, now removed,
    and four had found gaps in the tests, now closed.
  - The whole suite failed once before the end: a log call chose between two messages, against S-38's rule of one literal message. It has one
    now, and a test of its own: the versions and the backup's name, never a path.
- One slip, without harm: a copy of backend/ into this session's private scratch folder took backend/.env along; the same command deleted
  it there again. It was not opened or printed. Copies are made from git's own file list since.
- Asked in the report, before round 3: a DATA_DIR that holds backups but no library.db (the S-18 spec, "Open for proposal").
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-18 spec: the guard from "Open for proposal" to Decided, the network path, round 3's two
  points, AC-11, the rounds table, the STATUS; the outlines of S-20 and S-32; §4.8's pointer; §4.12; §7's owner queue.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §4.2, §4.3, §4.8 (new), §4.12, §4.14; CLAUDE_V3 §4.8, §4.12.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.8; §4.12; §6 (outlines S-20, S-32); §7 the owner queue, I-62 (moved to its closing
  entry), I-92, I-93; §9 S-18 (above). CLAUDE_V3_BUILT: header; the sections above. This file: two closing entries and this one.
- Checked and left unchanged: R-15, R-29, R-32; §4.1 (the lock), §4.3's table; D-19; AC-5 to AC-8 as written: nothing in the spec failed to work.
- Dismissed:
  - dismissed: V2's columns retyped or its local times turned into UTC — R-17 and R-29; a guess would look like a fact.
  - dismissed: a lock file that is deleted at the end — two processes could then lock two different files.
  - dismissed: a separate check of the references after an upgrade — the end of the transaction refuses a broken one by itself.
- Documentation domains: none read this round
- R-12 (reported, never a stop): code 527 counted lines (libtool/db/ 403, the check's script 98, changed 26), tests 777, docs 156: 1,460 in all, against
  the estimate of about 600 and the 1,500 or so that `[DOC r66]` expected.
- Size at the end: CLAUDE_V3.md 139,816 bytes and 1,123 lines, CLAUDE_V3_BUILT.md 46,304 bytes and 430 lines and CLAUDE.md 19,914 bytes and 116 lines;
  over the budgets of the first two, as at r67: the next kickoff's compaction.

## [DOC r69] 2026-12-27 — S-18, round 2's fix round: a start right after a crash waits until Windows lets go of the database's shared-memory file

- Before the edits (CLAUDE.md §5 item 2): branch v3-step-18-backend-app at f256a63 (round 2's commit), equal to its origin branch and to
  the head of PR #36 (a Draft, open); `git fetch`: `origin/v3` still 48a59a3; docs at r68 and clean; the doc lint passed. A round inside
  a step: no kickoff, nothing to archive.
- From the prompt (owner, 2026-12-27): a fix round for the red Windows job only; no work of round 3, no paid call; no test skipped,
  loosened or expected to fail on Windows without the owner's choice. None was.
- CI on f256a63 (read with gh): backend-linux green. backend-windows: the line-end step passed, naming 2 SQL and 5 prompt
  files with LF; of the 1,879 tests one failed, test_what_a_crash_left_beside_a_refused_file_stays_too: the start should have
  said "from a newer program" and said "the file cannot be used (SQLITE_IOERR_TRUNCATE)", DATABASE_UNUSABLE. The lock, a file that another
  program holds, the killed upgrade and the restart after a kill passed there, for the first time on Windows.
- The cause is a fault in the product, in two parts:
  1. The first program that opens a WAL database after a crash empties `library.db-shm`, a helper file that SQLite keeps mapped into memory.
     Windows refuses to shorten a file while any program has it mapped (Microsoft's pages on SetEndOfFile and on system error 1224); macOS
     and Linux do not. The test kills the first program and starts again within milliseconds. SQLite 3.50.4 tries again when Windows
     refuses to open, read, write or delete a file, not when it refuses this step (its os_win.c). So the start called a sound database
     unusable. The log does not say who still had the file mapped: most likely the ended program, whose end Windows completes a moment
     after the kill; a virus scanner is possible.
  2. Found while looking, and so on every system: `connect` turned off the write-back at closing only after its first statements. When one
     of these failed, closing wrote the crash's WAL into the file and deleted it, although a refused file keeps every byte (CLAUDE_V3_BUILT
     §4.8). Shown on the Mac with the failure made by hand. The failing test would have met it at its next line.
- What it would have meant for a librarian: no data lost by either part, since the WAL's records either stay in it or are written into the
  database. Locked out for one start, right after a crash, by a message that sounds final; the next try works, or, if a scanner held the
  file, the first try after it let go. Nobody was affected: no app starts yet (round 4).
- The repair (libtool/db/connection.py, database.py):
  - The start's first look at the file is tried again when, and only when, SQLite reports SQLITE_IOERR_TRUNCATE, for as long as a write
    would wait (`busy_timeout_ms`, 5 s), with a hundredth of that between two tries. After that it ends as DB_BUSY: the file is in use, not
    unusable. No new setting, no new code.
  - Closing never writes a WAL back unless `open_database` has found the file to be ours; set before the first statement.
- Tests (R-28): 4 new in test_database_start.py; the one that failed keeps what it asserts.
  - One holds a real mapping of `library.db-shm`. On Windows the start must first end as DB_BUSY with every byte kept, then wait, and go on
    with the record once the mapping is gone. On macOS and Linux it only shows that nothing waits: Windows alone can prove it.
  - Three act the refusal out on every system, with a clock of their own: refused for a moment, refused throughout, another failure of the
    disk (not waited for). On f256a63's code all three fail, the first with CI's error line word for word.
  - The guard (decision 3 of `[DOC r68]`): tests that expect a good end now wait up to 60 s, a limit that only ends one that hangs; the short
    wait of 50 ms stays only where DB_BUSY is expected and the file is held until it has come. This includes the test that failed.
- Checked, on the final code:
  - [unit, integration] 2,121 tests pass (2,117 at r68), 1,883 of them in the set that the Windows job runs; ruff, format, mypy (210 files) and
    `uv lock --check` are clean; the two requests on the wire keep their exact bytes.
  - All 56 tests of tests/integration/server with every thread started 0.3 s and 1 s late, and 64 whole runs, 32 at once: all pass.
  - 76 deliberate breaks in scratch copies, each caught: 68 of round 2's 70 again and 8 new ones for this repair.
  - AC-6 again, since the start changed: V2's real database on a copy, everything equal, the same two fingerprints as in `[DOC r68]`; the
    original's SHA-256, size and time unchanged.
- Not verified: anything on Windows, until CI runs on this round's commit.
- For later rounds (the S-18 spec, "Open for proposal"): the restore removes the same side files, and Windows can refuse that for a moment
  too (round 3); Microsoft's page on LockFileEx says that the lock of a program that died may be freed a little later, so a restart right
  after a crash could once say INSTANCE_LOCKED though nothing runs (round 4). This has not been seen; the test for it passed on Windows.
- State changes: none. S-18 stays In progress. No decision row, rule or issue row changed.
- Still open from the report on `[DOC r68]`: a DATA_DIR with backups but no library.db (needed before round 3), and whether a new
  database gets a backup.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-18 spec: "Open for proposal", the rounds table, the STATUS; §7's owner queue.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §4.8, §4.12, §4.14.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §7 the owner queue; §9 S-18 (above). CLAUDE_V3_BUILT: header; the sections above. This
  file: this entry.
- Dismissed:
  - dismissed: a pause or a second try in the test alone — the start would still turn a librarian away after a crash.
  - dismissed: the test skipped or expected to fail on Windows — it had found a fault.
  - dismissed: every disk error tried again — a failing disk would be met 5 s later and called busy.
  - dismissed: `library.db-shm` deleted by the start — Windows refuses that too while it is mapped, and SQLite owns the file.
  - dismissed: mypy's one error for Windows in evals/stored.py (`fcntl`) — a tool for the Mac only, not of this round; CI's type check runs on Linux.
- Documentation domains: raw.githubusercontent.com, learn.microsoft.com
- R-12 (reported, never a stop): code 29 counted lines, tests 130, docs 85: 244 in all; the round was not planned.
- Size at the end: CLAUDE_V3.md 140,498 bytes and 1,127 lines, CLAUDE_V3_BUILT.md 46,965 bytes and 434 lines and CLAUDE.md 19,914 bytes and 116 lines;
  over the budgets of the first two, as at r68: the next kickoff's compaction.

## [DOC r70] 2026-12-27 — S-18, build round 3 of 4: one backup a day and one before each upgrade, each checked, and a restore command

- Before the edits (CLAUDE.md §5 item 2): branch v3-step-18-backend-app at 14f7ca0 (round 2's fix), equal to its origin branch and to the
  head of PR #36 (a Draft, open); `git fetch`: `origin/v3` still 48a59a3; docs at r69 and clean; the doc lint passed. A round inside a
  step: no kickoff, nothing to archive.
- CI on 14f7ca0 (the owner's report, read again with gh): backend-linux and backend-windows green. So the start's wait after a crash holds on
  Windows, where a real mapping of `library.db-shm` was refused and then let go: the open point of `[DOC r69]` is closed.
- Decided by the owner (2026-12-27, in the prompt), on the two questions left open since `[DOC r68]`:
  1. Decision 1 (a): a DATA_DIR that holds backups but no library.db refuses to start and names the restore command.
  2. Decision 2 (a): a brand-new database gets no backup.
- Decision 2 beside R-29 ("each preceded by an automatic backup") and §4.8: named to the owner in the report on `[DOC r68]` and answered. A
  file that holds something is always backed up before an upgrade; R-29's text stays as it is.
- The code before this round, tried on synthetic files: with backups but no library.db it started with a new, empty database of 0 records,
  without a word; a V3 backup copied by hand beside the WAL of a crash had 9 records, and 10 with the later texts after the start, since
  SQLite wrote the old WAL over it. Both are refused now, every byte kept.
- Built (libtool/db/backup.py, restore.py, waiting.py; database.py; scripts/restore.py):
  - A backup is made by SQLite itself, whole even while the file is in use, read back from the disk, checked (`quick_check`; the same
    version, tables and row counts) and only then named: `library-<UTC time>-<daily or before-upgrade>-<16 digits of its SHA-256>.db`.
  - An old one goes only after the new one has its name, only of the same kind, only under such a name, and never the new one itself.
  - BACKUP_DIR gets a copy byte for byte, read back too, with the same turn-over. When that fails, or the daily one does, the program goes on:
    a log line, and `backups.problem` for readiness (round 4). The next call makes up for it.
  - The restore, with the program stopped: the backup is copied to `library.restoring` and checked; `library.db-shm` is deleted; library.db,
    its `-wal` and its `-journal` move, in this order, into a folder of DATA_DIR, `replaced-<UTC time>`; last, the copy gets the name
    library.db. While there is no library.db the program does not start, so no start sees the restored file beside an old WAL.
  - `python -m scripts.restore` lists the backups of both folders and says which are damaged; with a name it restores that one, from
    whichever folder has a good copy. It prints names, times and counts, never a path or a value.
  - The wait of round 2's fix moved to waiting.py and serves the start, the backup and the restore.
- Chosen in this round, inside what the spec and the decisions leave open:
  - Decision 1 also covers a DATA_DIR without library.db where BACKUP_DIR alone holds backups (a new disk), or where a WAL, a journal or a
    stopped restore is left. The owner is asked to confirm the first in the report.
  - Decision 2 also holds for the daily backup: none while there is neither an account nor a record.
  - The digits in the name: SQLite's own check finds nothing wrong with a backup in which one letter changed; the digits do. The price: a
    renamed backup is refused until it has its name back.
  - A backup carries no mark of a file that uses a WAL. That is what lets the start refuse one that is copied by hand beside an old WAL.
  - The replaced files are moved, not copied (no space needed, and it works for a file that can no longer be read), and never deleted by
    the program: their number has no limit.
  - A day is a day in UTC. A missing BACKUP_DIR is not made, since it may be a disk that is not connected. It may be a network share, and
    on Windows its path is not looked up when the settings load, so a server that does not answer cannot hold up every tool.
- The proof that a restore brings back the exact rows [integration]:
  - 9 records and 1 account, backed up; then 2 records added, 1 changed, 1 deleted, and 1 more that a killed program left in the WAL alone.
    After the restore every value of every table is the one before, in type and bytes, and so are the last ids given, the tables' text and the
    version; the file's SHA-256 is the backup's; the next start changes none of it. The replaced pair is whole, with the WAL's record.
  - Killed at each of its five changes to a file's name or place: the old database starts as if nothing had happened, or the start is refused and
    names the command; the same command then ends it, with the same exact rows and the old database whole in one folder.
  - V2's real database, on a copy (AC-6's check, longer by one line): its backup restored over the upgraded copy gives the same values.
- What happens to a damaged backup [integration]: one changed letter, one missing byte, an empty file, another name: refused with "nothing was
  changed", and no byte in DATA_DIR changed. With a good copy in BACKUP_DIR the restore takes that one. Today's damaged one is made again.
- The proof of the rule [integration]: 35 days leave exactly the newest 30, each with its own day's records, each whole; 13 upgrades leave the
  newest 10; neither kind counts or deletes the other; four files of other names stay. A backup that fails (disk full, a lost record, a
  lost page) deletes nothing, also when the newer ones are damaged and the third is the newest good one. With the clock set back by
  years the new one stays, though its name is the oldest.
- The guard (decision 3 of `[DOC r68]`), test by test: no test waits for a day or for a time.
  - The backups: the day is passed in; the backup during a write is made inside that write.
  - The killed restore: the other process says "stopped" before the change in question and is killed there; one test counts the five changes.
  - The program that runs: it says "runs with 10", and is stopped only after the restore has been refused.
  - Windows' refusals: acted out, with a clock that only a wait moves. Those with a real open file let it go at the first wait.
  - Run as decided, all 148 tests: with every thread started 0.3 s and 1 s late, and 64 whole runs, 32 at once on 8 cores: all pass.
    After the 64 runs one message got a clearer text and a test helper lost an unused parameter; the late runs were repeated after that.
- Checked, on the final code:
  - [unit, integration] 2,230 tests pass (2,121 at r69), 1,992 of them in the set that the Windows job runs; ruff, format, mypy (217 files) and
    `uv lock --check` are clean; no package was added; the two requests on the wire keep their exact bytes.
  - 141 deliberate breaks in scratch copies, each caught: 66 new (33 in the backups, 16 in the restore, 6 in the start's refusal, 5 in the
    command, 3 in the wait, 3 in the settings) and 75 of the 76 before; the 76th changed a backup's old name, which is gone.
    A first run caught 64 of the 66: two gaps in the tests, now closed.
  - AC-6 again: V2's real database on a copy, everything equal, the same two fingerprints as in `[DOC r68]`; the original's SHA-256, size and time
    unchanged.
- What only the Windows job can show, part by part: a backup's rename and an old one that another program has open (it stays until the next
  turn); the restore's deletion of `library.db-shm` and its moves of library.db and the WAL while a program really has them open; the move of
  the folder; a backup beside a write; the killed restore; Windows paths in the settings. On macOS nothing refuses these.
- Not verified: anything on Windows, until CI runs on this round's commit; a real network share or a second disk that is unplugged (acted out by
  a missing folder); a power cut in the middle (a killed process was tried); how long Windows waits for a share that does not answer.
- Limits, for the runbook (S-32): two installations must not share one BACKUP_DIR, since each would delete the other's. On macOS and Linux
  nothing stops a restore while another program has library.db open, and SQLite there could delete the restored database's WAL: close it first.
- For round 4 (the S-18 spec, "Open for proposal"): the start hands BACKUP_DIR on, makes the daily backup, makes it again as long as the app runs,
  and readiness shows `problem` and the newest one's age: AC-9's "shown in readiness" ends there.
- State changes: none. S-18 stays In progress. No D- row, rule or issue row changed.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-18 spec: Decided (the two decisions, DATABASE_UNUSABLE's further cause), "Open for
  proposal" (round 3's points gone, round 4's added), the rounds table, the STATUS; §4.8's backups and pointer; §7's owner queue.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §4.2, §4.3, §4.8, §4.12, §4.14; CLAUDE_V3 §4.8.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.8; §7 the owner queue; §9 S-18 (above). CLAUDE_V3_BUILT: header; the sections above.
  This file: this entry.
- Checked and left unchanged: R-15, R-29, R-32; AC-9 as written: nothing in the spec failed to work.
- Dismissed:
  - dismissed: the restore writes into library.db in place — a stop halfway would leave neither the old nor the new one.
  - dismissed: an empty `library.db-wal` that SQLite can leave after a start that only read — it holds nothing, and the next start uses it.
  - dismissed: the replaced folders turned over too — they may be the only copy of the last day's work; a person deletes them.
  - dismissed: a restore from inside the running app — it would have to close its own database under its users.
- Documentation domains: none read this round
- R-12 (reported, never a stop): code 393 counted lines, tests 1023, docs 143: 1,559 in all, against the estimate of about 400.
- Size at the end: CLAUDE_V3.md 140,895 bytes and 1,130 lines, CLAUDE_V3_BUILT.md 49,907 bytes and 454 lines and CLAUDE.md 19,914 bytes and 116 lines;
  over the budgets of the first two, as at r69: the next kickoff's compaction.

## [CORRECTION r71] 2026-12-27 — the second red Windows job: the program that still held the file had not ended yet; the test had killed and awaited its starter

Was (`[DOC r69]`, the cause, 1): "The log does not say who still had the file mapped: most likely the ended program, whose end Windows
completes a moment after the kill; a virus scanner is possible." And, on a dead program's lock, for later rounds: "This has not been seen".
Is: most likely the program itself, while it was still ending. On Windows the test's helper had killed the virtual environment's starter,
whose child the program is, and had waited for the starter alone. The lock's case has been seen since, on 216facf, for the same reason.
Source: `[DOC r71]`.
What follows: nothing for the code of r69. A virus scanner can hold the file as well, so the wait stays right; and closing must never write a
WAL into a file that is refused, on any system.

## [DOC r71] 2026-12-27 — S-18, round 3's fix round: on Windows the tests killed the environment's starter, not the program

- Before the edits (CLAUDE.md §5 item 2): branch v3-step-18-backend-app at 216facf (round 3's commit), equal to its origin branch and to
  the head of PR #36 (a Draft, open); `git fetch`: `origin/v3` still 48a59a3; docs at r70 and clean; the doc lint passed. A round inside
  a step: no kickoff, nothing to archive.
- From the prompt (owner, 2026-12-27): a fix round for the red Windows job only; no work of round 4, no paid call; no test skipped,
  loosened or expected to fail on Windows without the owner's choice. None was.
- CI on 216facf (read with gh): backend-linux green. backend-windows: the line-end step passed; of the 1,992 tests one failed,
  test_no_restore_while_the_program_runs, in its second half. The restore had been refused while the other program ran, and no byte had
  changed; then the test ended that program and took the lock at once, and was told INSTANCE_LOCKED, "the program already runs".
- The cause is a fault in the tests' helper, `child` in database_world.py, not in the product:
  - On Windows the python.exe of a virtual environment is a starter: it runs the real Python as its child and waits for it (CPython 3.14.10,
    PC/venvlauncher.c). Killed, it takes the child with it, but nobody waits for the child. The helper killed the starter and waited for the
    starter. So at the failing line the program was most likely still ending, held the lock, and "already runs" was true.
  - Python's own multiprocessing knows this and starts the real Python in its place (bpo-35797). On macOS and Linux the two are one process.
  - Shown on the Mac with a stand-in for the starter, in scratch only: the code of 216facf fails with CI's line word for word, and of its 148 server
    tests 33 fail when the program ends right after the starter, 46 when it ends 0.3 s later. On Windows 45 of the 46 passed by luck.
  - The log holds no process number, so for CI's own run this stays the most likely cause and not a proven one.
- Windows and the Mac, exactly: on Windows a program that is started from its environment is two processes, and for a moment after the first
  is killed the second still runs. What that means for a librarian on a Windows desktop:
  - No backup and no data can be lost by it. The lock is asked before any file is opened or moved, so a start or a restore in that moment
    changes nothing. It even protects: a restore would otherwise move files that the old program still holds.
  - Locked out: for that moment only, by a message that sounds final. Trying again helps; something that restarts the program by itself and
    tries once would stay down. Nobody is affected: no app starts yet (round 4).
- The repair (tests/integration/server/database_world.py): on Windows `child` starts the real Python for the same environment, in
  multiprocessing's way. Now "killed" means killed in every test. No test asserts less than before.
  - The two names this uses are not public ones of Python. Should an upgrade change them, the new test names it.
- Tests (R-28): 1 new in test_instance_lock.py: the process that a test kills is the program itself. With the stand-in it fails on 216facf's helper
  and passes on the repaired one; only the Windows job can show it for real.
- The three red Windows jobs of this step have one thing in common: a moment. Each time a test took something for over that on Windows was
  not over yet: a thread's start (553211d), a killed program's end (f256a63 and 216facf, the same cause twice). In none did a rename, a
  move or a deletion fail as feared: those tests passed at their first run. The second job also led to two real faults of the product
  (`[DOC r69]`).
- How to see such a fault before a commit, tried in scratch and not built:
  - A. Every file operation of libtool/db refused in turn on the Mac, for a moment and for good (the owner's example). Tried: 148 lines, 1 s, 40
    operations in a start with an upgrade, a start after a crash, the daily backup, the restore and the list. Every rename and deletion waits, or
    its refusal does no harm. Six lines give up at once: the lock; opening instance.lock; opening library.db to write at the start (it is
    then called unusable); copying a backup, two; reading one (the list then calls it damaged). No data is lost at any. It would have
    found none of the three red jobs: a clock, a step of SQLite's own, and the helper. Cost: about 120 test lines, and about 40 lines of
    code for the six.
  - B. The stand-in starter in between. In less than a minute it finds the tests that were red in the second and the third job. Not needed
    any more: the helper goes past the starter.
  - C. A try on CI's Windows machine from a side branch. It would have found all three, as the PR's job did. Cost: about 5 lines in ci.yml,
    and in each round one more push by the owner and about 4 minutes; a red try needs the same fix round as a red commit.
  - D. The Windows job runs the server tests three times, so a rare fault shows in the round that brings it. Cost: about 2.5 minutes a run.
  - Proposed: A, at the start of round 4, together with its six repairs.
- Asked before round 4 (the S-18 spec, "Open for proposal"): (a) the six lines wait as the renames do, the lock among them, and A checks it
  (recommended; the price: a real second start is told "already runs" after up to 5 s, not at once); (b) only the lock waits; (c) none.
- Checked, on the final code:
  - [unit, integration] 2,231 tests pass (2,230 at r70), 1,993 of them in the set that the Windows job runs; ruff, format, mypy (217 files) and
    `uv lock --check` are clean; no package was added.
  - All 149 tests of tests/integration/server with a starter in between, its program ending at once and 0.3 s later: 29 and 47 fail with the
    helper as it was, none with the repaired one. CPython's own test of a program started this way on Windows passes here.
  - The guard (decision 3 of `[DOC r68]`): the 149 with every thread started 0.3 s and 1 s late, and in 64 whole runs, 32 at once: all pass.
  - The 141 deliberate breaks of `[DOC r70]`, again: each caught.
  - Not repeated: AC-6 on V2's real database, since of the product's code only a comment changed.
- Not verified: anything on Windows, until CI runs on this round's commit. Microsoft's page on LockFileEx says that the lock of a program that
  has ended may be freed a little late; if that is so even for one that was waited for, a test that starts right after a kill could fail again, rarely.
- State changes: none. S-18 stays In progress. No decision row, rule or issue row changed.
- Still open from the report on `[DOC r70]`: whether decision 1 also covers a new disk where BACKUP_DIR alone holds backups (built so,
  recommended), and R-29's wording beside decision 2 (recommended: leave it).
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-18 spec: "Open for proposal", the rounds table, the STATUS; §7's owner queue.
- Current-truth updates (item 10): CLAUDE_V3_BUILT §4.8, §4.14.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §7 the owner queue; §9 S-18 (above). CLAUDE_V3_BUILT: header; the sections above. This
  file: `[CORRECTION r71]`, this entry.
- Dismissed:
  - dismissed: the lock's wait built now, as the repair — the red test had met a program that still ran, so the refusal was right; what a second
    start is told, and when, is round 4's.
  - dismissed: a pause or a second try in the red test alone — 45 other tests stood on the same ground.
  - dismissed: the other program ends itself on a word instead of being killed — it needs no private name, but every test that kills would
    change, and one that is still running at a test's end would be killed through the starter all the same.
  - dismissed: CI's environment made without the starter (`--symlinks`) — it would not be the one that people have.
- Documentation domains: raw.githubusercontent.com, learn.microsoft.com
- R-12 (reported, never a stop): code 1 counted line, tests 14, docs 104: 119 in all; the round was not planned.
- Size at the end: CLAUDE_V3.md 141,387 bytes and 1,134 lines, CLAUDE_V3_BUILT.md 50,306 bytes and 457 lines and CLAUDE.md 19,914 bytes and 116 lines;
  CLAUDE_V3.md over its limit, as at r70, and CLAUDE_V3_BUILT.md now too: allowed inside a step, the next kickoff's compaction (§5 item 12).
