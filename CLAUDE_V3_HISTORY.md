# CLAUDE_V3_HISTORY.md — Library Tool V3 · Append-only records

Rules for this file (CLAUDE.md §5):
- Append only. New entries go at the end; nothing is edited or deleted. A correction is a new `[CORRECTION rN]` entry.
- Entry headings: `[DOC rN]` (one per Claude Code session: IDs changed, state changes, dismissed findings), `[D-xx]`
  (decision record), `[S-xx RECORD]` (archived spec and STATUS), `[S-xx FINDINGS]` (diagnose and measure results),
  `[I-xx CLOSED]`, `[CORRECTION rN]`, `[V2 FINAL STATE]`, `[CARRY-OVER LEDGER]`.
- Current state lives in the CLAUDE_V3 registers. A `[D-xx]` record keeps the state it had when written; later state
  changes are listed in `[DOC rN]` entries ("D-12 Proposed → Accepted (explicit, 2026-10-12; I-02)").
- Binding only where CLAUDE.md or CLAUDE_V3.md cites an ID. If this file passes about 5,000 lines, continue in a new file
  per quarter (`CLAUDE_V3_HISTORY_2027Q1.md`).
- Decision-record template:
```
## [D-xx] <title> — <ACCEPTED|PROPOSED|SUPERSEDED> — <YYYY-MM-DD>
Provenance: proposed by <owner|planning chat|Claude Code> in <where>; decided by owner — <explicit|non-objection|measured>
Context: problem, forces, evidence (numbers with metric@version).
Decision: one normative paragraph (owner's words first; planning additions labelled).
Alternatives rejected (do not re-propose unless the revisit trigger fires): <alt> — <reason>. "None discussed" if none.
Consequences: + ... / − ... / follow-up work.
Revisit trigger: an observable condition.
Supersedes: — · Superseded by: —
```

## [DOC r1] 2026-10-10 — Doc set created: CLAUDE.md, CLAUDE_V3.md, CLAUDE_V3_HISTORY.md (committed in S-02)

- Created: CLAUDE.md (rules R-01 to R-32), CLAUDE_V3.md (decisions D-01 to D-29, steps S-01 to S-35, issues I-01 to
  I-35), this file (decision records, V2 final state, carry-over ledger). The V1 spec moves to CLAUDE_V1.md by
  `git mv`; CLAUDE_V2.md is frozen.
- Origin: a planning session in claude.ai on 2026-10-09 and 2026-10-10. All nine chats of the project (about 1,485
  turns) were read and reconciled into a master timeline and a reliability dossier. Then: research on OpenAI facts and
  on the stack; a V2 carry-over inventory; an analysis of CLAUDE_V2.md's writing style; an independent architecture
  proposal; a pre-mortem; three independent reviews of the drafts (architecture and future consequences; executability
  and owner workflow; fact-check); then a verification wave (a cold start of S-01 and S-02, a ledger audit, internal
  consistency, and an audit of how the review findings were applied). Findings were applied before delivery, except
  those dismissed or changed below. The planning notes are not in the repo; every fact the plan relies on is restated
  in these docs with its date or source.
- External facts were verified on 2026-10-10. Main sources:
  - OpenAI models, pricing, deprecations, changelog: https://developers.openai.com/api/docs/models ,
    https://developers.openai.com/api/docs/pricing , https://developers.openai.com/api/docs/deprecations ,
    https://developers.openai.com/api/docs/changelog
  - OpenAI images, structured outputs, errors, rate limits, data, spend limits, caching:
    https://developers.openai.com/api/docs/guides/images-vision , https://developers.openai.com/api/docs/guides/structured-outputs ,
    https://developers.openai.com/api/docs/guides/error-codes , https://developers.openai.com/api/docs/guides/rate-limits ,
    https://developers.openai.com/api/docs/guides/your-data , https://developers.openai.com/api/docs/guides/spend-limits ,
    https://developers.openai.com/api/docs/guides/prompt-caching
  - openai-python v3.28.0 source and README: https://github.com/openai/openai-python
  - Package versions: https://pypi.org and https://registry.npmjs.org (retrieved 2026-10-10)
  - FastAPI `app.frontend` and release notes: https://fastapi.tiangolo.com/release-notes/ ; Starlette middleware:
    https://starlette.dev/middleware/
  - SQLite WAL and pragmas: https://www.sqlite.org/wal.html , https://www.sqlite.org/pragma.html
  - Secure contexts and the clipboard: https://developer.mozilla.org/en-US/docs/Web/Security/Defenses/Secure_Contexts
  - Windows code signing and SmartScreen: https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options
  - Claude Code permissions and memory: https://code.claude.com/docs/en/permissions , https://code.claude.com/docs/en/memory
  - pillow-heif and pi-heif packages and bundled licences: https://pypi.org/project/pillow-heif/ ,
    https://pypi.org/project/pi-heif/
  - Third-party Arabic OCR benchmark: the "arabic-ocr-bench" repository on GitHub (2026-10-07), cited by name.
- Documentation domains: developers.openai.com, code.claude.com, developer.mozilla.org, fastapi.tiangolo.com, starlette.dev, www.sqlite.org, learn.microsoft.com, pypi.org, registry.npmjs.org, github.com
- Review findings dismissed or changed (the rest were applied):
  - dismissed: a pooled word-recall gate — one character error makes a word "missing"; replaced by the deletion-run
    gate, and word recall stays a diagnostic (CLAUDE_V3 §3.2, §3.4).
  - dismissed: retrying an incomplete_tokens page once — with the cap near 2 × p99, hitting it usually means a loop
    (CLAUDE_V3 §4.6).
  - dismissed: dropping "not the full theses" from [D-05] — the owner's own words (2026-10-10).
  - dismissed: replacing day-level decision dates with "2026-10-09/10" — the dates are those of the owner's messages.
  - dismissed: keeping the inventory note "keep as the fallback" on K-58 — R-24 reads only `output_parsed`.
  - dismissed: denying `git worktree` and `git update-ref` — rare commands, not habits; the deny list guards habits.
  - dismissed: a lint warning for ledger rows a spec does not cite — the definition of ready (A.1) covers it.
  - dismissed: replacing «عبد الله» as the name-spacing example — a common name element that identifies no one.
  - changed: CLAUDE_V3.md budget warn 115 KB and fail 135 KB (proposed 100/120 KB) — r1 is about 111 KB with six full
    specs in §9; with the usual two to four specs the file is estimated at 100–110 KB; the compaction pass (CLAUDE.md
    §5 item 12) handles a warning.
  - changed: headroom and key-expiry checks before a paid run are the owner's dashboard checks (CLAUDE_V3 §3.4, A.3),
    not a new setting — reading the hard limit needs an admin key.
  - changed: the S-02 deny list is stated as required coverage and Claude Code writes the exact patterns from the
    current permissions docs (proposed: a fixed pattern list, `git stash list` only in S-01) — pattern syntax is checked
    live, and `git stash list` stays allowed.
  - changed: the legacy-row placeholders, the tall abstract area and the duplicate-banner link stay in the ledger homes
    of K-32, K-135 and K-125, which the S-28 and S-29 spec rounds read (CLAUDE_V3 §0), instead of new §4.13 text
    (proposed) — CLAUDE_V3.md size budget.
  - changed: the holdout questions moved from I-06 to a new I-35 that blocks S-13 (proposed: a separate holdout step).

## [V2 FINAL STATE] — V2 as recorded up to 2026-09-02 (`v2` HEAD 4b243bb)

Where V2 ran:
- A Streamlit app on the owner's Mac (localhost; Python 3.13.5 venv; Streamlit 1.58.0; about 3,129 lines in app.py).
- A rented RunPod GPU pod (RTX A6000, EU region), started by hand, running qwen3-vl:32b through Ollama for metadata, and
  PP-OCRv5 behind FastAPI for the abstract (the OCR service started by hand on each pod start); both reached through
  the provider's public proxy without authentication.
- SQLite `data/library.db` (9 rows by 2026-08-29); local single-account login (scrypt); records page with fuzzy
  duplicate warnings and CSV export; the "Huna Aseer" design; 205 unit tests.

Data flow: upload of up to 3 slots (cover, inner page, 1–2 abstract pages) → images split by position → Call 1: cover
and inner page to qwen3-vl (JSON mode, streamed) → parse and validate (8 keys; literal year; language derived from the
title in code) → Call 2: each abstract page to PP-OCRv5, texts joined with a blank line (as reported; VC-12) → review
(null states, per-field copy with server-side pyperclip, duplicate banner) → save (`extracted_json` and `final_json`,
status `extracted`) → values pasted into Midad by hand. If Call 2 failed, the whole item reportedly failed, metadata
included (Claude Code's report at adoption; not exercised by the review; VC-06).

V2 step final states:

| V2 step | Final state |
|---|---|
| V1 build 1–6 | Done on `main` (skeleton, extraction, image processing, database, UI, disabled Midad scaffold) |
| 1 Retry/timeout | Merged (PR #1): SDK retries 0, timeout 360 s |
| 2 Test image | Done on `main` before `v2` existed (no PR); the file is still in git history |
| 3 keep_alive | Merged (PR #2); had no effect through Ollama's OpenAI-compatible endpoint |
| 4 Self-hosted fonts | Merged (PR #3) |
| 5 health_check order | PR #4 merged into `main` by mistake (6ca4c4f); never merged into `v2` |
| 6 Honest UI | Merged (PR #5); its "local processing" copy became false from V2 Step 20 on |
| 7 Eval set | PR #6 merged into `main` by mistake; reached `v2` through a manual merge |
| 8 Structured JSON | Merged (PR #7): JSON mode, parse 7/15 → 14/15 on the 3B model |
| 18 Year as printed, no translation | Merged (PR #8) |
| 9 Unit tests | Merged (PR #9) |
| 19 Language derived in code | Merged (PR #10); later 13/15 (bilingual covers → "mixed") |
| 13–17 UI fixes | Absorbed into V2 Step 22 (PR #16); the Step 15 copy fix landed in PR #17; the Step 17 edit path was never built |
| 10 Abstract split | Merged (PR #11); judged on one item; superseded by Steps 20 and 21 |
| 20 GPU server | Merged (PR number not recorded) |
| 21 OCR abstract | Merged (PR #14); STATUS reverted by 9342ab1 and restored on 2026-08-29 |
| 22 Design "Huna Aseer" | Merged (PR #16) |
| 23 Local login | Merged (PR #17) |
| 11 Records page | Merged (PR #18) |
| 12 Midad automation | Deferred: no Midad access |
| Required-fields branch | `fix-empty-field-validation`: merge state unknown (S-01) |
| `v2` → `main` | Never merged |

V2 reference numbers (external review, 2026-09-01, `v2` at 4b243bb, qwen3-vl:32b + PP-OCRv5; one run; ds@v1):

| Measure | Result |
|---|---|
| Field accuracy strict / lenient (of 15) | title 7/9 · author 11/11 · supervisor 12/12 · year 1/9 · college 9/9 · department 10/8 (as reported; lenient below strict is anomalous) · language 13/13 |
| Abstract accuracy (1 − CER), single-language items | 02 95.1 · 03 92.7 · 04 80.5 · 05 99.9 · 07 99.6 · 10 92.2 · 11 99.6 · 12 99.5 → mean 94.9% (Arabic 80.5–95.1%, English 99.5–99.9%) |
| Items 01, 06, 08, 09 | not comparable: one-language reference for a two-language abstract |
| Items 13–15 (no abstract page) | empty, which is correct |
| Robustness | 15/15 valid JSON; 0 timeouts (in July: item07 empty, items 03 and 12 all-null metadata) |
| Latency | mean 87 s per item (51–135 s); 21.2 minutes for the set; cold model load 51.8 s |
| Abstract edits | about 200 character edits per Arabic page at 92% accuracy |

External review verdict (2026-09-01): "ready for a supervised pilot once it runs on university hardware; not ready for
unattended daily use".
- High: H1 any interaction during the wait ran the extraction twice; H2 a corrupt upload showed a raw traceback; H3 the
  UI claimed local, private processing while photos went to unauthenticated public endpoints; timing copy stale.
- Medium: M1 Step 5 never merged and Steps 1–6 had no STATUS; M2 no edit path; M3 language "mixed" on bilingual covers;
  M4 metadata drift at temperature 0 (11/15 items); M5 the eval understates accuracy; M6 the app bound to all network
  interfaces; M7 about 200 edits per Arabic abstract page.
- Low: L1 config comments promised removed env overrides; L2 stale README and leftover pod scripts; L3 headings fell back
  to another font; L4 upload hint, silent config fallback, a vestigial flag, deprecated APIs; L5 real data in git; L6 a
  click callback fired several times.

The owner's complaint at the end of V2: some theses extract and others fail with nothing extracted. No failing-run data
exists (V2 logged no failures). Documented mechanisms that fit: empty or all-null Call 1 output; an OCR failure failing
the whole item; cold model loads past the proxy's 120 s cut; a service not started; retries disabled.

## [D-01] React single-page app replaces Streamlit — ACCEPTED — 2026-10-09
Provenance: owner, planning chat, 2026-10-09 ("Streamlit was the biggest failure"); explicit.
Context: Streamlit's rerun model produced one class of bugs in V2: any interaction during the wait re-ran the paid
extraction (review H1); the copy button wrote an empty string while tests passed; the duplicate banner vanished on a
theme change; a dialog reopened. app.py reached about 3,129 lines. The owner is strong in React.
Decision: The V3 UI is a React single-page app in TypeScript (D-07). Streamlit and its workarounds are retired on the v3
line.
Alternatives rejected (do not re-propose): keep Streamlit (owner); a PySide6 desktop port (V2 plan, superseded).
Consequences: + explicit state, real-browser tests, the owner can review the frontend, state rebuilt from the server after
a reload. − a Node toolchain at build time; every V2 UI behaviour is re-implemented (ledger rows K-133 to K-160); the backend must
expose an HTTP API.
Revisit trigger: none foreseen.
Supersedes: V1 spec "DO NOT CHANGE: Streamlit" · Superseded by: —

## [D-02] OpenAI is the only model provider — ACCEPTED — 2026-10-10
Provenance: owner, planning chat, 2026-10-09 (one ChatGPT model for everything; accuracy and reliability first) and
2026-10-10 (declined a comparison with Gemini or Claude); explicit. The exit-path clause is a planning addition (I-06).
Context: V2 depended on a rented GPU pod (metadata) and a second service (PP-OCRv5, abstract) that had to be started by
hand, with cold loads, a 120 s proxy cut, unauthenticated endpoints and no failure logging. PP-OCRv5 was the best
abstract engine V2 found (single-language mean 94.9%) but needs the pod.
Decision (owner): every model call, for metadata and abstract, goes to the OpenAI API; candidates and the choice are D-06.
Planning addition (proposed, I-06): before S-15 starts, the owner records which exit path applies if no candidate passes
the gates after S-16: (a) adopt the best model with the abstract labelled a draft to proofread (an explicit lowered bar);
(b) try gpt-6-astra for the abstract only (about 5 × Sol's price; G-C does not apply and the owner accepts the cost
explicitly); (c) release metadata only, with manual abstract entry; (d) reopen this decision. A failure of G-R, G-L or
G-C alone is re-measured once before any exit path applies.
Alternatives rejected (do not re-propose): a cross-provider comparison or a second provider (owner declined); keeping
PP-OCRv5 for the abstract (needs the pod and breaks the one-provider decision); Surya OCR 2 (owner, in V2: never
re-propose).
Consequences: + one account, one network path, one failure surface; no servers to operate. − no in-plan fallback for an
accuracy gap or an outage; personal data processed outside Saudi Arabia (no Saudi residency region); behaviour can
change under the same model id; the abstract returns to a vision model, which V2 had moved away from (S-04 tests this
first).
Revisit trigger: no candidate passes S-15 after S-16; a deprecation notice for the chosen model; the owner asks.
Supersedes: V2's two-engine design (V2 Steps 20, 21) · Superseded by: —

## [D-03] Not from scratch: V2 knowledge carries into V3 — ACCEPTED — 2026-10-10
Provenance: owner, planning chat, 2026-10-10 (reuse the rules, algorithms, error handling and prompting); explicit. The
ledger and port-by-copy mechanics are planning additions.
Context: V2 holds tested pure Python (password hashing, duplicates, CSV export, language derivation, image processing,
the CER metric), a 15-item eval set and many measured lessons.
Decision (owner): V2's rules, algorithms, error-handling lessons and prompting knowledge carry over. Planning addition:
every V2 artefact is classified in the carry-over ledger (this file) as PORT-CODE, KEEP-RULE, RE-VALIDATE, DROP or
OWNER-DECISION; PORT-CODE items are copied into the V3 tree with a provenance header (R-25); the NC list is never ported.
Alternatives rejected: rebuilding without V2 knowledge (owner).
Consequences: + tested code and measured knowledge reused; + "nothing forgotten" becomes checkable. − risk of porting
dead Ollama- or Streamlit-era paths: S-05 confirms the facts first and every porting step cites the NC list.
Revisit trigger: —
Supersedes: — · Superseded by: —

## [D-04] Same repository; V3 alongside V2 — ACCEPTED — 2026-10-10
Provenance: owner, planning chat, 2026-10-10 (same repo, same VS Code project, CLAUDE_V3 next to the V2 docs); explicit.
The branch, tag and default-branch arrangement is a planning proposal (I-01, I-02).
Decision (owner): V3 is developed in the same private repository and VS Code project, alongside V2, with CLAUDE_V3.md
next to the V2 docs. Planning proposal: branch `v3` is cut from tag `v2-final` and becomes the GitHub default branch;
step branches `v3-step-NN-slug` open PRs into `v3`; `v2` is frozen; `main` stays as it is until S-35.
Alternatives rejected: a new repository (owner).
Consequences: + one history and one eval set. − V2 files stay visible on the v3 line until S-31 (R-25); the auto-loaded
CLAUDE.md must change before any V3 work (D-11); a PR could target the wrong base (the default branch mitigates this; V2
had two PRs merged into `main` by mistake).
Revisit trigger: —
Supersedes: — · Superseded by: —

## [D-05] Sending thesis photos to OpenAI is acceptable — ACCEPTED — 2026-10-10
Provenance: owner, planning chat, 2026-10-10 (just names and abstracts, not the full theses, and already published on
the university library website); explicit. The university-approval clause is a planning addition.
Context: V1 required "No cloud APIs, ever". In practice V2 had sent photos to a rented server abroad since V2 Step 20
while the UI claimed local processing (review H3).
Decision (owner): cover, title-page and abstract photos may be sent to the OpenAI API (`store=false`, D-16). Planning
addition: this covers development and pilots run by the owner; a university deployment also needs the university's
approval (S-06 item 3), because the university then sends personal data abroad under the Saudi PDPL transfer rules;
whether already-public data is treated differently is unverified.
Alternatives rejected: local-only processing (the V1 rule, superseded).
Consequences: the UI says photos are sent to OpenAI (R-14); OpenAI's abuse-monitoring logs may keep prompts and responses
for up to 30 days regardless of `store`, or longer where required by law or needed to protect its services or others;
there is no Saudi data-residency region; some abstract headers print a student ID number (I-04); a holdout photographed
by staff rests on the same basis.
Revisit trigger: the university refuses; S-06 item 2 shows that typical photos carry non-public data.
Supersedes: V1 spec "No cloud APIs, ever" · Superseded by: —

## [D-06] The model is chosen by measurement: gpt-6-luna vs gpt-6.1-sol — ACCEPTED — 2026-10-10
Provenance: owner, planning chat, 2026-10-10 (measure the cheap and mid tiers on the eval set and choose by numbers);
explicit. The exclusion of gpt-6-astra as a default candidate is a planning reading of that choice.
Context (verified 2026-10-10): OpenAI lists three flagship models: gpt-6-astra, gpt-6.1-sol, gpt-6-luna. Per 1M tokens
(input / output): Luna $0.10 / $0.50; 6.1 Sol $2.00 / $10.00; Astra $10.00 / $50.00. None has a dated snapshot. The
GPT-5 family, o3 and o3-pro shut down on 2026-12-11.
Decision (owner): Luna and Sol are measured and the model is chosen by the numbers; the method is CLAUDE_V3 §3.4 (D-25)
in S-15; the winner and its settings become a new decision record.
Alternatives rejected (do not re-propose): the GPT-5 family (shuts down 2026-12-11); GPT-4o (owner, on a premise that
was overstated: only the snapshot gpt-4o-2024-05-13 shuts down on 2026-10-23; the `gpt-4o` alias is not deprecated; the
owner may revisit this with the corrected fact). Not a candidate (planning): gpt-6-astra, about 5 × Sol's price, kept
only as exit option (b) of D-02.
Correction (r1): during planning the owner was told that GPT-4o "retires on 23 October"; that is true only of the
2024-05-13 snapshot.
Consequences: + a choice backed by evidence. − behaviour can change under the same id (an image-encoding fix changed
gpt-6-luna and the older gpt-6-sol on 2026-09-25; gpt-6.1-sol was released after it, on 2026-09-29) → fingerprints and
the drift canary; Sol supports neither effort `none` nor `temperature`.
Revisit trigger: a deprecation notice; a drift-canary alert (CLAUDE_V3 §3.6); a new model in the same tier (optional
re-run).
Supersedes: — · Superseded by: —

## [D-07] Frontend in TypeScript with Vite — ACCEPTED (non-objection) — 2026-10-10
Provenance: proposed by the planning chat on 2026-10-09; the owner did not object.
Context: the owner is strong in React and TypeScript; Vite 8 is the current standard React build tool.
Decision: the frontend is written in TypeScript (strict) and built with Vite.
Alternatives rejected: none discussed.
Consequences: Node is needed at build time only; at runtime FastAPI serves static files.
Revisit trigger: —
Supersedes: — · Superseded by: —

## [D-08] Backend in Python with FastAPI — ACCEPTED (non-objection) — 2026-10-10
Provenance: proposed by the planning chat on 2026-10-09 (to reuse the tested V2 Python); the owner did not object.
Context: V2's pure Python modules and their tests can be reused; FastAPI 0.138+ can serve the SPA build itself.
Decision: the backend is a FastAPI application in Python.
Alternatives rejected: none discussed.
Consequences: + reuse of tested code. − if the tool must run on each library PC, packaging Python for Windows becomes
the hard part (CLAUDE_V3 §4.16).
Revisit trigger: —
Supersedes: — · Superseded by: —

## [D-09] SQLite stays the database — ACCEPTED (non-objection) — 2026-10-10
Provenance: proposed by the planning chat on 2026-10-09; the owner did not object.
Context: V2's `data/library.db` holds real rows; write volume is tiny.
Decision: V3 keeps SQLite, upgrading V2 databases in place (D-19).
Alternatives rejected: none discussed.
Consequences: + no database server; one file. − one writer at a time; local disk only (never a network share); per-PC
databases fragment the records; a multi-library product would need a server database.
Revisit trigger: a multi-library or multi-server deployment.
Supersedes: — · Superseded by: —

## [D-10] Order of work: close V2 first, then measure — ACCEPTED (non-objection) — 2026-10-10
Provenance: proposed by the planning chat ("first close V2, then measure Luna vs Sol"); the owner did not object.
Context: V2 had loose ends (an unmerged step, a possibly uncommitted branch); the model choice is V3's core bet.
Decision: close V2 first, then measure Luna vs Sol. The P0 steps in between (docs bootstrap, account, spike, inventory,
fact-finding) are the plan of record in CLAUDE_V3 §6, not part of this decision.
Alternatives rejected: none discussed.
Consequences: + V3 starts from a tagged, clean base. − a few days pass before product code.
Revisit trigger: —
Supersedes: — · Superseded by: —

## [D-11] Documentation architecture — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat after an analysis of CLAUDE_V2.md's writing style; decide at S-02.
Context: V2's plan file grew from 304 to 791 lines in 11 weeks and mixed plan, decisions, status, history and runbook;
15 of 23 steps had no STATUS; there were 11 different status labels for about 5 real states; content was lost twice when
whole files prepared from stale project copies replaced the repo file (the Step 19 section in 3ecd15e; the Step 21
STATUS in 9342ab1), while Claude Code's in-place edits never lost anything; the auto-loaded CLAUDE.md contradicted V2
practice in at least six places ("No cloud APIs, ever", the "DO NOT CHANGE" stack, year as an integer, and more). Worth
keeping from V2: docs first; risk notes with scenarios; numbers in decisions; "do not re-propose" lists; scope discipline
with git-diff proof; honest "not verified" wording; in-place edits by Claude Code; lean prompts that cite the docs.
Decision: three living docs with one writer (Claude Code): CLAUDE.md (rules, auto-loaded, ≤ 200 lines), CLAUDE_V3.md
(plan of record, read in pages to its END line) and this append-only file. Stable IDs R-, D-, S-, I-; evidence tags;
STATUS of at most 15 lines; one step index; one issue register; a doc set revision counter; kickoff reconciliation; a doc
lint that compares against the integration branch; Done set from git; a compaction pass when the lint's size warning
fires (CLAUDE.md §5 item 12). The V1 spec becomes CLAUDE_V1.md (git mv); CLAUDE_V2.md is frozen.
Alternatives rejected: keep the V2 shape (auto-loaded contradictions, unbounded growth); rules inside CLAUDE_V3.md with
CLAUDE.md as a pointer (rules read through a tool can be lost at /compact; only the root CLAUDE.md is re-read). SHELVED:
many small files under docs/ (against the owner's few-files preference); reconsider at the revisit trigger.
Consequences: + rules survive compaction; + content loss is detectable mechanically. − one more file; − a lint to
maintain; − CLAUDE_V3.md is read in several pages.
Revisit trigger: CLAUDE_V3.md fails its lint budget, or compaction no longer clears the size warning; a second
developer joins.
Supersedes: V2's two-file layout · Superseded by: —

## [D-12] Responses API with strict structured outputs — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (OpenAI research and architecture review); decide at S-02.
Context: OpenAI recommends the Responses API for new projects (Chat Completions is still supported). The SDK (openai
3.28.0, 2026-10-09; HTTPX2 since 3.0.0) offers `responses.parse` with Pydantic models: every field becomes required,
Optional fields become null unions, and extra keys are forbidden. `output_parsed` excludes commentary-phase text;
`output_text` includes it. V2 used JSON mode without a schema (15/15 valid JSON on its last model).
Decision: every call uses `responses.parse` with a versioned Pydantic schema through the adapter (R-24); results come
only from `output_parsed`; the SDK version is pinned exactly.
Alternatives rejected: Chat Completions (not recommended for new projects); JSON mode without a schema (NC-24); the
OpenAI Evals platform and reusable prompts (both shut down 2026-11-30).
Consequences: + schema-valid output or a typed failure. − a new schema adds latency to its first request; − SDK churn,
absorbed by one adapter.
Revisit trigger: a new SDK major version; a Responses API deprecation.
Supersedes: V2 JSON mode · Superseded by: —

## [D-13] Call design: one metadata call plus one call per abstract page — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat from V2 evidence; decide at S-02.
Context: in V2, one call with all images broke the JSON on long abstracts and overflowed the context; separate calls
made "metadata ok, abstract failed" representable (V2 Steps 8, 10, 20, 21). Per-page calls bound output length and loop
risk.
Decision: one metadata call (cover and title page) and one call per abstract page, run concurrently; the abstract is
shown only when every page succeeded; outcomes per component and page; an abstract retry re-runs only the pages without an ok outcome. One
model serves both components by default; different models per component need the owner's approval (I-06).
Alternatives: one call with all images — SHELVED until an optional single-call arm in S-16 shows a lower edit burden.
Consequences: + wall-clock time close to the slowest call; + partial results. − more requests (each may be billed); two
prompts to maintain; no cross-page context.
Revisit trigger: S-16 data.
Supersedes: V2 `ABSTRACT_MODE` modes · Superseded by: —

## [D-14] Title in three parts; code composes the title and derives the language — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (independent architecture); decide at S-02.
Context: in V2 the title matched strictly on 7/15 items, mostly because subtitles or English parallel titles were or
were not included; language came out "mixed" on Arabic theses with an English title line (items 03, 04); prompt-only
steering of language had no effect (V2 Step 19), so language moved into code.
Decision: the metadata schema returns `title_main`, `title_subtitle` and `title_parallel`; code composes `title` by the
field-contract rule (I-04) and derives `language` from `title_main`; ds@v2 stores the parts.
Alternatives rejected: one title string judged by the prompt (the cause of the V2 errors).
Consequences: + a later change of the title rule needs re-scoring, not new model calls; + a cleaner key for duplicate
matching. − the model must split the parts correctly (measured in S-15); − the ground truth needs the parts (I-05).
Revisit trigger: I-04 makes the parts irrelevant.
Supersedes: — · Superseded by: —

## [D-15] The backend normalizes and sizes every image — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (OpenAI and stack research); decide at S-02.
Context: OpenAI accepts PNG, JPEG, WEBP and non-animated GIF, not HEIC; it rejects patch-based images over 30,000 patches
instead of resizing them; sizing and `detail="original"` support for Luna and Sol are undocumented; the model ignores
metadata, so EXIF orientation must be applied first; Chrome and Edge cannot decode HEIC; V2's eval photos are HEIC files
named .jpg. V2 measured that resolution is engine-specific (OCR accuracy 76.6% at 1600 px vs 92.2% at 3200 px on item10)
and that CLAHE cost OCR accuracy.
Decision: the backend detects the type by content, decodes, orients, strips metadata, resizes per slot, asserts the
patch limit, encodes JPEG, sends `detail="original"` (accepted per the live smoke) and serves thumbnails and full images.
Alternatives rejected: provider auto-sizing; one size for all slots (NC-11); client-side processing.
Consequences: + predictable tokens and no rejected images. − slot sizes must be measured (marked †); − originals are
deleted, so a later size change cannot reach existing items without new photos.
Revisit trigger: OpenAI documents Luna/Sol sizing; a sweep favours another detail setting.
Supersedes: V2's shared 1600 px constant · Superseded by: —

## [D-16] Request contract — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (OpenAI research); decide at S-02.
Context (verified 2026-10-10): `store` defaults to true (kept at least 30 days); `service_tier` "auto" follows the
project setting, which could be Fast at 2 × price; implicit caching writes cost 1.25 × input, and one-off image prompts
plausibly pay that with no reuse (unverified in practice); `max_output_tokens` includes reasoning tokens; Sol does not
support effort `none` or `temperature`; the Responses API has no seed.
Decision: the contract in CLAUDE_V3 §4.5.
Alternatives rejected: SDK and account defaults.
Consequences: + predictable cost and retention.
Revisit trigger: background mode adopted; zero data retention granted.
Supersedes: — · Superseded by: —

## [D-17] Retry policy and deadlines — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (OpenAI research, V2 lessons, architecture review); decide at S-02.
Context: SDK defaults retry twice on 408, 409, 429 and 5xx with a 10-minute timeout (up to about 30 minutes per call)
and retry billing 429s unless the server says otherwise; OpenAI documents no idempotency keys, so a retry is a new,
billable request. V2 used 0 retries and 360 s, which made every transient error final. Hitting a production output cap
set near 2 × p99 usually means a loop.
Decision: the policy in CLAUDE_V3 §4.6: at most two attempts per call; the second only for the transient classes listed
there (timeout, unreachable, 408, 409, 5xx, 503 server_is_overloaded, 429 slow_down or a 429 without a code,
schema_invalid, empty); never for other 4xx, refusals, filters, truncation, billing codes or anything unlisted; attempt
timeout derived from measured p95, with call and job deadlines derived from it and enforced at startup.
Alternatives rejected: SDK default retries (silent, long, billed); no retries at all (NC-05).
Consequences: + visible, bounded cost. − a second transient failure ends the component; the user retries explicitly.
Revisit trigger: a measured transient failure rate above 2%.
Supersedes: V2 Step 1 settings · Superseded by: —

## [D-18] Jobs in SQLite with an in-process worker — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (stack research, V2 review H1, architecture review); decide at S-02.
Context: an extraction takes tens of seconds; V2's blocking loop re-ran extractions on any interaction. FastAPI
BackgroundTasks has no status and is lost on restart; Celery and RQ do not support Windows; Huey needs a separate consumer
process; OpenAI background mode has a higher time to first token and stores data for about 10 minutes; SSE and WebSocket
have proxy and connection-limit pitfalls on a LAN. A standard uvicorn start runs the app lifespan before binding the
port, so a second instance would touch the database before failing.
Decision: the job model in CLAUDE_V3 §4.7 and §4.1: one instance per DATA_DIR (lock file before migrations); jobs claimed
with a boot id; every running job from an earlier boot becomes interrupted at startup; a deadline sweeper; two-layer
idempotency; polling.
Alternatives rejected: BackgroundTasks; Celery, RQ, Huey. SHELVED: OpenAI background mode; SSE or WebSocket progress.
Consequences: + survives reloads; no duplicate paid calls; the same behaviour per PC or on a server. − one process only
(enough at library volume, expected well under one job per minute); a restart interrupts running jobs.
Revisit trigger: more than one process needed; restart losses observed.
Supersedes: V2's in-script polling loop · Superseded by: —

## [D-19] Plain sqlite3 with user_version migrations — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (stack research); decide at S-02.
Context: V2 uses raw sqlite3 with an idempotent init_db and no migration tool; real rows exist. Alembic needs SQLAlchemy
and batch mode on SQLite.
Decision: the data model and migration rules in CLAUDE_V3 §4.8; only additive changes to V2 tables until S-35 (R-29);
`user_id` from day one, with legacy rows assigned to the single account at migration.
Alternatives rejected: SQLAlchemy and Alembic.
Consequences: + V3 reads V2 databases; small. − hand-written migrations (the 12-step table rebuild for complex changes);
V2's legacy columns stay until cutover.
Revisit trigger: more than 15 migrations, or a move to another database.
Supersedes: — · Superseded by: —

## [D-20] Server-side sessions and request security — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (stack research); decide at S-02.
Context: Starlette's SessionMiddleware is a signed cookie that cannot be revoked; multipart uploads are CORS "simple"
requests, so other sites can post them unless a custom header is required; ports do not isolate cookies; DNS rebinding
applies to local servers; an open first-run setup route on a central server would let the first visitor create the
account.
Decision: accounts, sessions and request checks as in CLAUDE_V3 §4.10 and R-30 (setup only in single-account mode,
before any user exists, on a loopback bind).
Alternatives rejected: signed-cookie sessions; JWT; separate origins with CORS.
Consequences: + revocable sessions; + a refresh keeps the session (V2 forced a new login). − a sessions table.
Revisit trigger: a second client application.
Supersedes: V2 session-state login · Superseded by: —

## [D-21] Image retention — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat; decide at S-20 (I-08).
Context: V2 stored no photos, so a failed item could not be retried or re-extracted (the V2 retry button was disabled
honestly). The review screen needs the photos large beside the fields.
Decision: keep normalized images (never the originals) until N days after the record is saved (proposed 30) or until the
item is discarded; then delete the files and keep their hashes.
Alternatives rejected: storing no images.
Consequences: + retry, partial retry, re-extraction and review against the source. − real photos stay on local disk for
N days.
Revisit trigger: the I-08 answer.
Supersedes: — · Superseded by: —

## [D-22] Frontend libraries and Node — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (stack research); decide at S-25 after re-verifying the pinned stack.
Context (2026-10-10): React Aria Components is stable since 2023 with monthly releases, RTL keyboard handling, Arabic
strings and Windows screen-reader testing; Radix had no stable release from August 2025 to June 2026; TypeScript 7.0
ships without a compiler API and typescript-eslint requires TypeScript below 6.1; the Huna Aseer design exists as plain
CSS; Node 24 is the active LTS until 2026-10-20 and Node 26 becomes LTS on 2026-10-28.
Decision: React Aria Components, TanStack Query, react-router (library mode), CSS Modules with the ported tokens,
TypeScript 6.0.x, Node 24 LTS (or 26 if the S-25 re-verification favours it).
Alternatives rejected: Radix (release gap); a global store library; TypeScript 7 now; a CSS framework (the tokens already
exist as CSS).
Consequences: + accessible RTL primitives. − React Aria's API to learn.
Revisit trigger: the S-25 re-verification; TypeScript 7.1 with an API and tooling support.
Supersedes: — · Superseded by: —

## [D-23] Arabic copy lives in the frontend catalog — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat; decide at S-02.
Context: V2's generic error message blamed photo clarity for every failure; an honesty scan works best on one catalog.
Decision: the backend returns stable codes and safe English detail; the frontend holds every Arabic string in one catalog
keyed by code; a test fails when an API code has no Arabic copy.
Alternatives rejected: Arabic messages built in the backend.
Consequences: + one place to review wording and honesty. − codes must stay stable.
Revisit trigger: a second UI language.
Supersedes: — · Superseded by: —

## [D-24] Python 3.14 in a new venv — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (stack research); decide at S-02.
Context: Python 3.13 is security-only and 3.15 was released on 2026-10-09; fastapi and openai list 3.14 but not 3.15;
the V1 spec forbids modifying the V2 venv.
Decision: a new venv `backend/.venv` on Python 3.14 (installed by the owner from python.org before S-04); the V2 venv is
untouched.
Alternatives rejected: reusing the V2 3.13 venv.
Consequences: one more interpreter on the Mac.
Revisit trigger: fastapi and openai support Python 3.15.
Supersedes: — · Superseded by: —

## [D-25] Measurement methodology — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (architecture, pre-mortem, architecture review); decide at S-02.
Context: the V2 eval had known reference defects, and its abstract references were transcribed with an AI assistant and
never fully proofread; V2 adopted changes on single-item or single-run evidence (V2 Steps 10, 19, 20); metadata drifted on
11/15 items at temperature 0; review time is dominated by edits, above all abstract proofreading; dropped lines are the
suspected GPT-6.x Arabic failure (one third-party benchmark, Sol only).
Decision: CLAUDE_V3 §3: ds@v2 with a manifest and per-page, proofread abstract references; pre-registered adjudication;
edit burden as the primary metric; deletion runs gated; prompts developed with measured iterations and frozen (S-14);
screen, then 3 new confirm runs in randomised order; model and infrastructure failures counted apart; gates, selection and
tie-break pre-registered in the S-15 spec; a holdout scored only at decision points.
Alternatives rejected: ad-hoc comparison; a single accuracy number; one run.
Consequences: + a decision that survives scrutiny. − owner work on the ground truth (I-05); about $7 of API calls.
Revisit trigger: the holdout shows overfitting.
Supersedes: — · Superseded by: —

## [D-26] Deployment decided at a gate before the catalog UI — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (stack research, pre-mortem, architecture review); decide at S-02.
Context: never decided in V2. Per-PC needs packaging, code signing (Azure Artifact Signing is not offered in Saudi
Arabia) and a key on every PC; central needs IT hosting and HTTPS (the clipboard API requires a secure context, and plain
http on a LAN address is not one). The choice changes how photos arrive (phone browser vs transfer to a PC), so it must
precede the catalog UI. See CLAUDE_V3 §4.16.
Decision: decide at S-24, as soon as S-06 and IT have answered and before S-27; until then the design stays
deployment-agnostic (one origin; configuration-driven bind, HTTPS, accounts, proxy and data directory); any non-loopback
origin uses HTTPS; the upload screen also works at 360 px; backend unit tests also run on Windows in CI.
Alternatives rejected: deciding now without IT.
Consequences: + no premature packaging work. − a late answer from IT can delay the catalog UI.
Revisit trigger: IT's answers; pilot timing.
Supersedes: — · Superseded by: —

## [D-27] CI on GitHub Actions — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat; decide at S-02.
Context: V2 relied on local runs and reports; GitHub Free includes 2,000 Actions minutes per month for private
repositories (Linux 2-core is the cheapest rate).
Decision: CI from the first code step (S-07); Linux runners, plus Windows for backend unit tests until S-24 rules it out;
the doc lint as its own step against the PR base; no secrets, no live calls; the owner merges only on green.
Alternatives rejected: local runs only.
Consequences: + regressions caught before merge. − workflows to maintain; Windows minutes cost more.
Revisit trigger: —
Supersedes: — · Superseded by: —

## [D-28] HEIC decoder — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (pre-mortem); decide at S-09.
Context: pillow-heif's binary wheels are GPLv2 because they bundle the x265 encoder; pi-heif 1.4.0 is a decode-only build
with LGPLv3 wheels, listed for Windows and macOS only; V3 only decodes. The legal effect on distribution and on the SAIP
filing is unverified (not legal advice).
Decision: use pi-heif if it decodes every eval photo with the same dimensions and pixels as pillow-heif and installs on
every target (Linux CI and server included); otherwise pillow-heif, and nothing is distributed with it before licence
advice (I-15).
Alternatives rejected: none discussed.
Consequences: + a simpler licence position for any per-PC bundle. − if pi-heif has no Linux wheel, CI needs a source
build or pillow-heif on Linux.
Revisit trigger: licence advice; pi-heif maintenance stops.
Supersedes: — · Superseded by: —

## [D-29] Measure before build: no frontend step before the model decision — PROPOSED — 2026-10-10
Provenance: proposed by the planning chat (pre-mortem); decide at S-02 (I-02, after I-16).
Context: the pre-mortem ranked scope creep before the measurement among the top risks. V2 spent its later steps on UI
(Steps 13–17 via Step 22, then 23 and 11) after its engine choice, while the engine's failures were never logged or
diagnosed.
Decision: no frontend step (S-25 onward) starts before the S-15 decision record is accepted; backend API steps that do
not depend on the model choice (S-18 to S-21, S-23), and the deployment decision S-24 (D-26), may run while P1 waits
on owner work.
Alternatives rejected: building UI parity first.
Consequences: + the core bet is tested before UI investment. − a demo of the new UI comes later (I-16).
Revisit trigger: the owner needs a demo earlier (I-16).
Supersedes: — · Superseded by: —

## [CARRY-OVER LEDGER] — V2 → V3, r1

Purpose: make "not from scratch" (D-03) and "nothing forgotten" checkable. Every V2 artefact has one row and one V3 home.
Sources: the planning inventory of V2 (rules, decisions, algorithms, workarounds, open items, review findings) and the
pre-mortem; cell texts are carried in full, with planning-note citations removed, real personal names and pod
identifiers redacted, and a few factual corrections from the ledger audit; classes and homes are V3 planning decisions. A home
is a rule (R-), a decision (D-), a section of CLAUDE_V3.md (§), a step (S-), an issue (I-), or "not carried" with the
reason. Status and home columns are a snapshot at r1; later status is in the cited step records and findings.

### L.1 Ledger (V2 artefact → class → V3 home)

Classes: PORT-CODE (copy the V2 code), KEEP-RULE (re-implement the behaviour), RE-VALIDATE (re-measure with OpenAI),
DROP (not carried; reason in NC or the home column), OWNER-DECISION (an I-row).

| ID | V2 item | Class | V3 home |
|---|---|---|---|
| K-01 | Mission and throughput. ~5 min of manual typing → ~30 s of review per item. The employee goes from typist to verifier. Target 20–30 theses/person/day (≤ 10 today) | KEEP-RULE | §1.1, §1.3, I-11 |
| K-02 | Output = 7 bibliographic fields (title, author, supervisor, year, college, department, abstract) + helper language | KEEP-RULE | §2 |
| K-03 | Human-in-the-loop hard gate. The AI suggests, the employee decides. Nothing reaches Midad without an explicit approval click. No auto-submit path | KEEP-RULE | R-13 |
| K-04 | Simple over clever. Plain sequential pipeline. Agent frameworks (LangGraph/CrewAI/AutoGen) are forbidden | KEEP-RULE | §1.5 (never agent frameworks; the pipeline is plain sequential code) |
| K-05 | Reliable over fast. "Handle every error gracefully". The operator never sees a raw stack trace. Every external operation is in try/except | KEEP-RULE | R-16 |
| K-06 | Built to migrate. Endpoints and model live in one config place; moving to a server is a config change, not a code change | KEEP-RULE | R-23; §4.1 |
| K-07 | "Local-first & private. No cloud APIs, ever." "Nothing leaves the university network" | DROP | superseded by D-05 |
| K-08 | "Do not upgrade to a larger model"; M1 hardware section; 3B-class ceiling | DROP | superseded by D-06 |
| K-09 | Out of scope: DDC/classification (no field, no logic, no UI); barcode generation and scanning | KEEP-RULE | §1.5 |
| K-10 | Auth scope as amended by Step 23. A single local account is allowed. Multi-user accounts, roles and server-side auth remain out of scope | OWNER-DECISION | §4.10 (single-account mode by default; multi-account mode); §1.5 (multi-user roles and an admin UI not now); D-20; I-07; I-12 |
| K-11 | "Propose, don't unilaterally implement." Claude Code is encouraged to propose better approaches; the owner decides | KEEP-RULE | R-02 |
| K-12 | Midad is the target system. Its browser automation is a disabled scaffold (no Midad access). Per-field copy is the real daily path. Ask the Midad admin about MARC21/CSV import before investing in selectors | OWNER-DECISION | I-14; §1.5 |
| K-13 | Save before any submission, and handle four failure scenarios explicitly. "Data is never lost": SQLite is written before any submission. Scenarios: corrupt image → "re-take the photo"; submit failure or network drop → status failed, copy buttons remain; duplicate → warn, employee decides; browser closed mid-submit → mark failed | KEEP-RULE | R-15; §2 save rules (duplicates warn); §4.12 (upload and save codes; edits stay on screen); §4.13 (state rebuilt after a reload) |
| K-14 | Batch/queue processing: upload several items, process in the background, review as they finish | OWNER-DECISION | §1.5; I-18 |
| K-15 | Target users and deployment. Non-technical staff on old Windows 10/11 desktops, no GPU, no terminal. The library PC is a pure UI that only makes HTTP calls | OWNER-DECISION | §1.2; D-26; I-12 |
| K-16 | Long-term vision. A generic extraction + review platform; only the export connector differs per library system (Midad for KKU) | KEEP-RULE | §4.3 (export boundary) |
| K-17 | Honest-UI principle. The interface never claims anything untrue: fake processing steps, a fake user chip, fake success or fabricated ids, local processing, security overclaims | KEEP-RULE | R-14 |
| K-18 | Core logic decoupled from the UI. Pure functions in core/; config.py is the single source and no other module hardcodes values | KEEP-RULE | R-25; §4.3 |
| K-19 | RTL, Arabic-first UI. All operator-facing text in clear Arabic. RTL via logical properties, never hardcoded left/right. Code, identifiers and comments in English | KEEP-RULE | R-20; R-09 |
| K-20 | title = the full title as printed, Arabic preserved. The V2 prompt asks for the full title *including subtitle lines* | KEEP-RULE | §2 title; D-14; I-04 |
| K-21 | author = the student's name (printed under «إعداد»). Never the label («إعداد الطالب» / «إعداد الطالبة»), and never the cited or studied author | KEEP-RULE | §2 author; I-04 |
| K-22 | supervisor = the name as printed, in the document's language (no translation or transliteration), from «إشراف». May be absent → null. The ground truth keeps the academic title before the name (for example «د.») | KEEP-RULE | §2 supervisor; I-04 |
| K-23 | year = the literal string exactly as printed on the cover (any script or format, e.g. "١٤٤٣ه - ٢٠٢٢م"), trimmed. No Hijri↔Gregorian conversion; no integer coercion | KEEP-RULE | §2 year; R-17 |
| K-24 | college = as printed (usually Arabic); never translated | KEEP-RULE | §2 college; I-04 |
| K-25 | department = as printed (below the college); never translated | KEEP-RULE | §2 department; I-04 |
| K-26 | abstract = the FULL abstract page transcribed verbatim, top to bottom (header block, summary paragraph, keywords), in its original language. Never translated, summarized or "corrected" | KEEP-RULE | §2 abstract; I-04 |
| K-27 | Multi-page and bilingual abstracts. Three positions conflict: CLAUDE_V1.md §4 "capture both"; the owner in June "one image, as-is, no merging"; the shipped app accepts 1–2 abstract pages and joins them | OWNER-DECISION | §2 abstract; I-04 |
| K-28 | language = helper (arabic / english / mixed / None). Its only consumer is Midad template selection, which is disabled. Derived in code from the title's script, not judged by the model | KEEP-RULE | §2 language; D-14; I-04 |
| K-29 | Never translate, never transliterate. Every field stays in the document's original language | KEEP-RULE | R-17; §2 |
| K-30 | Not visible / not present → null; never invent data | KEEP-RULE | §2 general rules |
| K-31 | Preserve Arabic exactly in stored values. Normalization is only for scoring and matching | KEEP-RULE | R-17 |
| K-32 | Required at save: title AND author. Whitespace-only counts as empty and is stored as None. An Arabic banner names the missing fields. Legacy empty rows render «بدون عنوان» / «بدون مؤلف» | KEEP-RULE | §2 save rules; S-28, S-29 (legacy empty rows show «بدون عنوان» / «بدون مؤلف»; the stored value stays empty); I-04 |
| K-33 | Inputs: up to 3 phone photos per item: front cover, first inner (title) page, abstract page(s). Slot order is fixed | KEEP-RULE | §2 inputs; §4.4 |
| K-34 | Real inputs are iPhone HEIC files often renamed .jpg (49/49 eval photos), 2268×4032 to 4536×8064 px, 1–7 MB | KEEP-RULE | §2 inputs; §4.4; D-15 |
| K-35 | Items without an abstract page (13–15) → an empty abstract is correct | KEEP-RULE | §3.2 (empty semantics, confirm in S-05) |
| K-36 | Header-stack layout hint for Saudi thesis covers: country → ministry → university → college → department; student under «إعداد»; supervisor under «إشراف»; year at the very bottom | RE-VALIDATE | S-11 draft prompts; measured in S-14 and S-15 |
| K-37 | Extraction prompt structure: describes the 3 images; defines all 8 keys with where-to-find hints; "Read ALL of the images carefully and extract these fields into one JSON object". Strict rules: JSON only (no fences), null for missing, preserve Arabic, no transliteration | RE-VALIDATE | S-11 draft prompts (start from the V2 file); S-14 |
| K-38 | Obedience to the no-translate rule is model-dependent. The 3B ignored it for the abstract: vlm_split translated the long Arabic body into English despite a focused "never translate" prompt. The 32B obeyed for metadata (item13: all Arabic, literal year) | RE-VALIDATE | §3.2 (field_strict/lenient per field and configuration); §3.4 G-A (translated page); S-15 |
| K-39 | When replacing a rule, reconcile rather than append. Step 18 found contradictory year rules in the old prompt ("year-as-integer", "will be converted automatically") and replaced them | KEEP-RULE | R-21 (prompt edits are measured changes); §4.4 prompts (a new version reconciles, never appends) |
| K-40 | Over-constraining backfires. Step 18's abstract clause ("Transcribe, never rewrite or summarize" + "include BOTH verbatim" + "MUST be Arabic") made the 3B return EMPTY abstracts: item11 99.9 → 0, item12 39.9 → 0; only 05 and 07 kept text | RE-VALIDATE | §4.4 abstract_empty flag (page outcome suspect); §3.4 G-A (empty while a page exists); §4.6 (empty); NC-23 |
| K-41 | Prompt-only steering cannot fix a holistic judgment. "Judge language by the title, ignore the seal" had zero effect (8/15), because the Arabic seal «جامعة الملك خالد» is on every cover. The fix was to derive language in code | KEEP-RULE | R-18 |
| K-42 | language prompt instruction reduced to one line; the model's value is only a fallback | DROP | not carried: §2 language and R-18 (never asked of the model); MetadataV1 has no language key (D-14) |
| K-43 | Abstract transcription prompt prompts/abstract_prompt.txt (28 lines): "You are a precise transcription engine (OCR)…" with 6 strict rules: (1) every line top to bottom, incl. headings, labels, names, numbers, keywords; (2) original language, never translate or transliterate; (3) never summarize, shorten, paraphrase, clean up or correct; (4) if both Arabic and English abstracts are present, transcribe both in full one after the other; (5) keep RTL, digits as printed, punctuation; (6) output only the text: no JSON, quotes or markdown | RE-VALIDATE | S-11 draft prompts (V2 rules 1–5 as written; rule 6 restated for the schema's text field, D-12); S-14; S-15 |
| K-44 | Split by tool type. Metadata needs layout understanding (a VLM); the abstract needs verbatim transcription, which a traditional OCR engine cannot rewrite. The V2 review: "the single decision that made the tool usable" | RE-VALIDATE | D-02 (reversed by owner); §3.4 G-A |
| K-45 | Separate calls. Call 1: cover + inner → JSON metadata (structured output). Call 2: abstract pages → plain text (no response_format) | KEEP-RULE | D-13 |
| K-46 | Structured output: response_format={"type":"json_object"} (no schema, no enum), with the parser kept as a fallback | RE-VALIDATE | D-12 |
| K-47 | Temperature 0.0 is not determinism. 11/15 items' metadata differed from the July outputs at temperature 0. Prompt-token counts for identical item10 input were 5660 vs 4681 | RE-VALIDATE | §3.4 (3 repeats); NC-35 |
| K-48 | Thinking/reasoning. qwen3-vl thinking could not be disabled: think:false was ignored on /v1 and the Modelfile attempts failed (Ollama #12906). Reasoning arrived on delta.reasoning_content and was discarded. "Thinking eats the budget → loops/empty output" remained a hypothesis | DROP | not carried (Ollama); lesson in §4.5 (output cap incl. reasoning tokens; incomplete reason checked) and §4.8 (token counts per attempt) |
| K-49 | Token/context budgeting. ~2,500 tokens per 1600-px image on qwen3-vl. Inline 3 images = 8178/8192 tokens → truncated JSON. Call 1 used ~4.7–5.8k | DROP | not carried (model-specific numbers); lesson in §4.4 (patch assert), §4.5 |
| K-50 | Resolution is engine-specific and a first-class accuracy variable. VLM metadata at 1600 px. PP-OCRv5 sweep (Arabic-only %): 34.7 / 29.9 / 82.9 / 86.9 / 91.7 / 76.9 / 73.5 at 1600 / 2000 / 2400 / 2800 / 3200 / 4000 / 5712 px → 3200 chosen. Applying the VLM's 1600-px constant to the OCR image was a bug. Caveat: the sweep was scored with the pre-CER Arabic-only ratio; CER later confirmed item10 at 76.6% (1600 px) → 92.2% (3200 px, unenhanced) | RE-VALIDATE | §4.4 (†); S-09, S-16 |
| K-51 | Image enhancement (CLAHE + sharpen). Meant to help a VLM read dim covers. At 3200 px it cost the OCR 3.2 CER points (89.0 → 92.2 without it) and inflated the payload (1456 KB → 803 KB without it). On the 3B it shuffled which fields were right | RE-VALIDATE | §4.4 step 5 (off by default; an A/B only if a measure step adds it); NC-12 |
| K-52 | Label words leak into values («إعداد الطالبة», «بإشراف الدكتور»; item09 author = «إعداد الطالب») | KEEP-RULE | §4.4 label_leak flag |
| K-53 | A VLM transcribing the abstract loops or truncates. The same item10 input once completed (stop) and once looped to the token cap (finish_reason length) | RE-VALIDATE | §4.4 abstract_repetition; §4.6 |
| K-54 | Call 1 abnormal shapes: a completely EMPTY response (item07) and ALL-null metadata alongside a good abstract (items 03, 12) in the July full eval. Absent in Sept. Never root-caused | RE-VALIDATE | §4.6 (empty); §4.12 RESULT_ALL_NULL |
| K-55 | Prompts live in files (prompts/*.txt), loaded by loader functions rather than at import time, so they can be edited without code changes | PORT-CODE | §4.4 prompts |
| K-56 | The model id is a single config value, overridable by env for A/B without code changes (MODEL_NAME; Step 8's env-overridable toggle; Step 20's "model-size flexibility") | KEEP-RULE | R-23; §4.5 |
| K-57 | /no_think appended at prompt-load time (_apply_no_think()); "think": false in extra_body (_build_extra_body()) | DROP | not carried (NC-02) |
| K-58 | _parse_model_json: strips json and bare fences, slices the outermost {…}, runs json.loads. Raises a catchable ExtractionError on empty, malformed or no-object output | DROP | not carried: R-24 and §4.5 read only output_parsed, never json.loads(output_text); strict schemas replace the fallback parser (D-12; NC-24) |
| K-59 | _validate_and_fill: returns exactly 8 keys (+ year_converted). Missing → None; extras dropped; blanks → None. Year kept as a trimmed literal string. language = _derive_language(title), falling back to _normalize_language(model value). A non-dict input raises ExtractionError | PORT-CODE | S-08 port, adapted to MetadataV1 (D-14): no year_converted, no language fallback, language from title_main; its tests change accordingly; §4.4 validators |
| K-60 | _normalize_language: lower-case and trim; ar / arab / العربية → arabic; en / eng → english; both / bilingual / arabic-english → mixed; anything else → None ("Engilsh" → None) | DROP | not carried: the model returns no language (D-14, §2); K-59 drops the fallback that called it |
| K-61 | _derive_language(title) with _count_scripts, _in_ranges, Arabic/Latin Unicode-range constants and a 15% "substantial" threshold. Counts letters only (digits, spaces and punctuation ignored). Arabic only → arabic; Latin only → english; both ≥ 15% → mixed; no letters → None | PORT-CODE | S-08 port; §2 language; rule per I-04 |
| K-62 | _coerce_year: Gregorian → Hijri integer; returned (hijri, converted) since Step 6 | DROP | not carried (NC-22) |
| K-63 | year_converted flag and the UI hint «≈ محوّل من ميلادي تقريبًا» | DROP | not carried (NC-22); legacy key tolerated (§4.8) |
| K-64 | Multi-page abstract assembly: one call per abstract page, texts joined in upload order with "\n\n" into one abstract. Never a partial abstract | KEEP-RULE | §2 abstract; §4.4 |
| K-65 | Null-field detection for the review UI: computed from the extraction result (the fields that came back None) | KEEP-RULE | §4.13 null state |
| K-66 | ExtractionError: one catchable exception for every extraction failure (server down, empty response, bad JSON, non-object, stream break) | KEEP-RULE | §4.6 typed outcomes; §4.12 |
| K-67 | ImageProcessingError for undecodable images | KEEP-RULE | §4.12 IMAGE_UNREADABLE |
| K-68 | None-safety in records and duplicates. _load_records() coerces a missing title/author to ""; the duplicate check skips blank fields | KEEP-RULE | S-08 (blank guard ported with the duplicates module and its tests); S-23 (records API: a missing title or author reads as empty; serializers tolerate None) |
| K-69 | core/image_processing.py: register_heif_opener(); preprocess_image(…, enhance=True) (EXIF orientation, CLAHE/sharpen when enhance, longest-edge resize, base64 JPEG); preprocess_for_extraction(meta, abstract) per-slot policy (metadata 1600 px enhanced; abstract 3200 px unenhanced in ocr mode). Pure functions | PORT-CODE | S-09 port (sizes are † starting values; swept only in S-16) |
| K-70 | EXPECTED_FIELDS / LANGUAGE_VALUES: a single validation source in config | KEEP-RULE | §4.4 schemas (MetadataV1 is the single field source) |
| K-71 | 15-item eval set eval/item01–15/: books, master's and PhD theses, Arabic and English. 49 photos (HEIC renamed .jpg). Abstract pages for 01–12, none for 13–15. Two-page abstracts on 01, 05, 06, 08, 09, 12 | PORT-CODE | §3.1 |
| K-72 | expected.json conventions: 7 fields + language. Year = the literal printed string. language lower-case (arabic / english / mixed), aligned with the title rule. Abstract = the full page verbatim, as one string; never nulled where a page exists; null/empty where there is no page. No translation | KEEP-RULE | §3.1; §2 |
| K-73 | Known ground-truth defects: item01 college («كلية الملك خالد للعلوم والآداب» vs the cover's «كلية الأعمال»; the model was right); 4 bilingual references hold one language (01, 06, 08, 09); unsettled conventions («عبد الله» spacing 03/04; "MSc" 05; Arabic vs English college/department names 05/07/11/12; letter case); item14 'Engilsh' typo (owner says fixed) | OWNER-DECISION | §3.1; I-05 |
| K-74 | Ground-truth provenance and caveats. Drafts came from the model and were then owner-corrected; the anchoring risk was never raised. Abstracts were transcribed in a separate Claude.ai chat from *_converted.jpg copies kept outside the repo. Two transcriptions of item01 differed (student-ID digits, supervisor surname) and were never adjudicated. Claude's placeholder "Full English abstract text here" once leaked into item01 | KEEP-RULE | §3.1 (human-checked ground truth) |
| K-75 | Abstract metric: CER-accuracy = 1 − Levenshtein(expected, actual) / len(expected), clamped to [0, 1], computed on normalized operands. Owned pure-Python two-row DP; no new dependency | PORT-CODE | S-08 port; §3.2 abstract_acc@v1 |
| K-76 | difflib SequenceMatcher.ratio() retired. Default autojunk excluded 85.3% of the abstract, and ratio rewards contiguity: a 60%-truncated text scored 75.0 while a complete noisy one scored 30.3 (CER-accuracy 60.0 vs 80.8). The difflib-Arabic cross-check was also retired (100% on English items: empty vs empty) | DROP | not carried (NC-20); §3.2 defines abstract_acc@v1 as 1 − CER |
| K-77 | Three-layer Arabic normalization. L1 (shared normalize_basic = _norm; metadata + abstract): NFD → drop combining marks (Mn) except shadda; the hamza/madda marks (U+0653/U+0654/U+0655) are dropped only on an alef base (أ إ آ → ا) and kept on waw/ya (ؤ/ئ stay; the owner: they matter in titles) → NFC. L2 (abstract only): ى → ي, ة → ه (~5 points; at most 5.7% of characters). L3 (dropping ال or shadda): rejected. Whitespace collapsed | PORT-CODE | S-08 port; §3.2 L1/L2 |
| K-78 | Strict vs lenient exact match (the V2 review M5). Year 1/15 strict vs 9/15 lenient once tatweel (ه/هـ), dash forms and Arabic-Indic digits are normalized; lenient also folds punctuation and case. Title 7 → 9. Department 10 strict vs 8 lenient (anomalous) | KEEP-RULE | §3.2 |
| K-79 | Persisted raw outputs: eval/itemNN/actual/<abstract_mode>.json = {item, abstract_mode, model_name, saved_at, error, result} (the full result dict). run_eval.py --rescore re-scores offline with no model call; --only itemNN runs one item | PORT-CODE | §3.5 |
| K-80 | The July actual/ocr.json set is a snapshot, not golden: it includes item07's failed VLM response and the 4 bilingual items | KEEP-RULE | §3.3 |
| K-81 | The eval runs the exact production path (preprocess_for_extraction(raw[:2], raw[2:]) → extract_fields). A separate spot-check script had hidden that run_eval still OCR'd at 1600 px | KEEP-RULE | R-22 |
| K-82 | The eval is tooling, separate from core/ and the app, and never depends on the UI | KEEP-RULE | §4.2 (backend/evals) |
| K-83 | Eval coverage gaps. Never exercised: the UI click/rerun path, warm-up, idle gaps, a server down / starting / returning 403, corrupt uploads, concurrency. The V2 review's UI coverage was 2 extractions | KEEP-RULE | §4.14 (fault injection; integration: 20 parallel POSTs, restart recovery; browser E2E: one-call test, corrupt file, two tabs) |
| K-84 | No adoption on thin evidence. vlm_split was judged on one item; Step 20 shipped with no full eval; PP-OCRv5 was adopted after one page; Step 19's "100%" came from one run (13/15 later) | KEEP-RULE | R-21 |
| K-85 | Report denominators honestly: overall /15 and parsed-only; name the failed or timed-out items. Timeouts confounded the Step 8, 18 and 19 comparisons | KEEP-RULE | §3.5 |
| K-86 | V2 reference numbers (V2 review, 2026-09-01, 4b243bb, qwen3-vl:32b + PP-OCRv5): see [V2 FINAL STATE] | KEEP-RULE | §3.3; [V2 FINAL STATE] |
| K-87 | July Step 21 eval (same stack): 7 clean items mean 94.2%, median 95.1%, 6/7 ≥ 90%. Call 1 abnormal on 3/15 (item07 empty; 03 and 12 all-null). item06 181 s, item08 79 s. ≈ $0.19 per run | KEEP-RULE | §3.3 (July Call 1 caveat for B_meta); figures recorded only in this row (history, never a gate) |
| K-88 | Historical 3B-era baselines (Step 7: parse 7/15, 238 s/item; the Step 8 A/B; the Step 18/19 tables) | DROP | not carried (never compared) |
| K-89 | Eval scripts: verify_images.py (every photo passes preprocess_image), run_eval.py, eval_common.py (shared helpers + a 900 s warm_up_model + draft salvage), generate_drafts.py (model drafts for new ground truth) | PORT-CODE | S-12 port (runner, rescore, shared helpers; NC-21: no warm-up, no salvage); S-08 (metric); S-09 (image check: every eval photo normalizes); generate_drafts.py not ported (a draft helper only if re-implemented under §3.1: a model output never becomes ground truth unchecked) |
| K-90 | Draft-only JSON salvage (repairing orphan ", lines) and structured output used only for the 4 straggler drafts | DROP | not carried |
| K-91 | Report time and cost with every eval: per-item time, total time, $ | KEEP-RULE | §3.2; §3.5 |
| K-92 | SQLite data/library.db (gitignored). init_db() is idempotent and runs at every startup | PORT-CODE | D-09; §4.8; S-18 (V2 DDL as the user_version 0 baseline; migrations replace init_db, D-19) |
| K-93 | records table: (id PK, created_at, extracted_json TEXT, final_json TEXT, midad_record_id TEXT NULL, status TEXT, error TEXT NULL). Functions save_record, update_record_status, get_all_records (newest first); DatabaseError; status constants | PORT-CODE | §4.8 (V2 columns kept); S-18 (table); S-23 (record functions) |
| K-94 | extracted_json vs final_json. extracted_json = the validated model output (provenance); final_json = the operator-approved values after edits | KEEP-RULE | §4.8 invariants |
| K-95 | Status values: extracted / submitted / failed. All 9 saved rows are extracted. A failed extraction writes no row | KEEP-RULE | §4.8 (V2 status kept; every attempt logged in provider_calls) |
| K-96 | created_at is stored as naive local time. Fable 5 suggested UTC storage with local display | OWNER-DECISION | §4.8 (UTC storage for new timestamps, D-19, decided at S-02 via I-02; legacy created_at kept as stored); local display per §4.13 |
| K-97 | Stable persistence API. save_record() kept its signature through all of V2, so the eval harness and the app never broke | KEEP-RULE | R-22; §4.3 |
| K-98 | No update function for reviewed fields. The Step 17 edit path is therefore impossible, and fixing a typo after saving means re-cataloguing the item (a duplicate row) | KEEP-RULE | §4.8 revisions; S-23 |
| K-99 | Photos are not stored, so a failed record cannot be retried | OWNER-DECISION | D-21; I-08 |
| K-100 | users table: (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, display_name TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT (datetime('now','localtime'))), created in init_db(). Functions: account_exists, create_account (refuses if a row exists), get_account (never returns the hash), verify_credentials, update_display_name, update_password | PORT-CODE | §4.8; DDL confirmed in S-05; S-18 (table); S-19 (account functions) |
| K-101 | records has no user_id (one account per device) | DROP | superseded by D-19 (user_id from day one; legacy rows get the single account's user_id, §4.8) |
| K-102 | Existing real data: 9 rows by 29 Aug. Ids 5 and 6 were re-processed as 7 and 8; on id 9 the owner typed in the college and department | KEEP-RULE | §4.8 lossless migration; R-10 |
| K-103 | Password hashing: stdlib hashlib.scrypt; self-describing format scrypt$n$r$p$<salt_b64>$<hash_b64>; verification with hmac.compare_digest; pure module core/auth.py (no I/O). Plaintext storage forbidden | PORT-CODE | §4.10; S-08 port (password hashing with its tests; n, r, p per VC-15); S-19 uses it (setup, login, password change, rehash below target) |
| K-104 | Mechanical rule tests: the raw .db bytes never contain the typed password (they do contain scrypt$); the returned account dict is exactly {id, username, display_name, created_at}; no security-overclaim words in visible copy (مشفّرة / محمية / تشفير / encrypted); a second create_account() raises | PORT-CODE | S-08 (inside the V2 auth tests; the S-05 port map splits them); S-19 (no plaintext in the database bytes, no hash in the account dict, second setup refused); S-26 (overclaim scan on the built bundle) |
| K-105 | One account per device. First run (no users row) → create an account (display name, username, password + confirm) → logs straight in. Later runs → login. No self-registration and no sign-up button | KEEP-RULE | §4.10 single-account mode; I-07 |
| K-106 | The password is never displayed. Settings: display name editable; username display-only (lock icon, "غير قابل للتغيير"); change password (current + new + confirm). The custom reveal toggle was omitted | KEEP-RULE | S-26 |
| K-107 | Mandatory local admin reset scripts/reset_password.py. No interactive "forgot password" (an explanatory sentence only, not a link). No "remember me" | PORT-CODE | §4.10; S-08 port (the reset script); S-26 (no 'forgot password' link: one sentence says the operator resets passwords; no 'remember me'); I-07 |
| K-108 | Validation: username ^[a-zA-Z0-9._-]{3,}$; password ≥ 6 characters | PORT-CODE | S-19; I-07 |
| K-109 | Wrong credentials: one unified Arabic message; the password field is cleared; the username is kept | KEEP-RULE | §4.12 AUTH_INVALID_CREDENTIALS; S-26 (password cleared, username kept) |
| K-110 | The session lives only in Streamlit session_state, so a refresh means logging in again (an accepted trade-off). Cookie persistence was recorded as a V3 candidate | OWNER-DECISION | §4.10 sessions; I-07 |
| K-111 | Honest-security framing: "a lock on a door, not a safe". SQLite is unencrypted. No «بياناتك محمية», no shield or vault icons. The design session was bound by the same rule | KEEP-RULE | R-14 |
| K-112 | Sign-out is included: it ends the session and returns to the login gate | KEEP-RULE | S-26 |
| K-113 | Nothing before login may call the model servers (the warm-up was moved below the gate) | KEEP-RULE | R-30 |
| K-114 | The topbar chip shows the real display name. «مستخدم غير مسجّل» was the honest pre-login placeholder | KEEP-RULE | S-26 |
| K-115 | The pre-auth gate is a stripped, centered branded card: sadu band, glyph, wordmark, theme toggle (a device preference). No topbar, subnav or records count before login. Settings is a modal opened from the user chip | KEEP-RULE | S-26 (design reference only) |
| K-116 | Records view on real data: all rows from get_all_records(), newest first, loaded once per render, so the nav badge, summary strip, table, filters and modal always agree | KEEP-RULE | S-29 |
| K-117 | Arabic timestamps: «اليوم» / «أمس» + clock time; otherwise day + Arabic month name + year in Arabic-Indic digits (e.g. ١٩ أغسطس ٢٠٢٦) | KEEP-RULE | §4.13 (Arabic-Indic digits, pinned) |
| K-118 | The Midad-id column shows "—" when it is null (nothing was ever submitted) | KEEP-RULE | S-29 |
| K-119 | The table shows the first line of multi-line (bilingual) titles. The tooltip, the modal and the CSV carry the whole title. Without this, the RTL ellipsis made rows read "…tudy" | KEEP-RULE | §4.13 |
| K-120 | Search by title or author; status filter chips (all / today / extracted / submitted / failed); summary strip; designed empty state; row-click detail modal (with copy buttons and the failed row's error) | KEEP-RULE | S-29 |
| K-121 | Duplicate normalization: alef, teh-marbuta and alef-maksura folding; diacritics and tatweel stripped; Arabic-Indic and Persian digits unified; punctuation and line breaks flattened; Latin casefolded | PORT-CODE | S-08 port with its V2 tests; kept separate from the scoring normalization of §3.2 (§2 save rules); used by the S-23 duplicate check |
| K-122 | Duplicate rule: fuzzy similarity ≥ 0.90 on BOTH title AND author. Measured on real rows: 5↔7 = 1.0 / 1.0; 6↔8 = 0.9962 / 1.0 ("Saudi Arabia" → "Saudi Arbia"); closest non-duplicate = 0.3442 / 0.7297. Any threshold from about 0.4 to 0.99 gives the same answers. AND, because the author alone reached 0.73 on an unrelated pair. An exact match would have missed half the real duplicates | PORT-CODE | §2 save rules; S-08 port; S-23 (duplicate check); I-10 |
| K-123 | Blank guard: empty-vs-empty would score 1.0 (SequenceMatcher("","").ratio() = 1.0), so blank fields are skipped | PORT-CODE | S-08 port with its V2 tests (VC-16); used by the S-23 duplicate check |
| K-124 | Duplicate check cost: one new record against the stored records (linear), ≈ 2.3 ms at 8 rows, 67 ms at 500, 647 ms at 5,000. A pre-filter (length or first token) only above ~5,000 | KEEP-RULE | S-23 (server-side check) |
| K-125 | The duplicate banner is a caution, never a block. Amber, role="status" (not alert); saving stays enabled; the human decides. Arabic count forms. «عرض في السجل» opens the records view filtered to the matches. The banner clears on edit and returns on restore | KEEP-RULE | §4.13 review; §2 save rules (never blocks); S-28 (the banner follows the current title and author; «عرض في السجل» opens the records page filtered to the matches); S-29 (that filter) |
| K-126 | The duplicate check must always read the current field values. The Streamlit theme toggle emptied the f_* widgets, the check saw "", and the banner vanished ("a warning that disappears is worse than no warning at all") | KEEP-RULE | §4.13; S-28 E2E |
| K-127 | CSV export (core/records_export.py; pure; the single implementation): 13 Arabic-headed columns (the first is 'رقم السجل'), including all 7 bibliographic fields. UTF-8 with BOM (EF BB BF); CRLF line endings; a plain comma (the Arabic Saudi Windows list separator; no sep= preamble); stdlib csv quoting (titles contain newlines; abstracts contain commas and quotes). Dated filename library-records-YYYY-MM-DD.csv. Verified in real Excel | PORT-CODE | §4.9; S-08 port with its V2 tests (VC-13); S-23 serves the download (bytes match V2's test vectors); I-10 |
| K-128 | Always export ALL records, never filtered by search or chips. Tooltip: «يُصدّر جميع السجلات كاملةً — لا يتأثر بالبحث أو المرشِّحات» | KEEP-RULE | §4.9 (export.csv = all records); S-23; S-29 (export button and tooltip); I-10 |
| K-129 | Fake actions are disabled, never fabricated. The records modal's «إرسال إلى Midad» and the failed row's «إعادة المحاولة» are shown disabled, with honest tooltips («الإرسال التلقائي معطّل مؤقتًا…»; retry cannot be implemented without stored photos). Never invent MIDAD-2026-04xxx ids or a «مُرسَل» status | KEEP-RULE | R-14 |
| K-130 | Untrusted text in markup: JSON embedded in an inline script escapes </; placeholder substitution in a single regex pass | KEEP-RULE | R-30 |
| K-131 | No mock data and no hardcoded records or ids (Step 22's mock data was removed in Step 11) | KEEP-RULE | R-14; S-25 (design mock data stays out) |
| K-132 | The records page is an st.components.v1.html iframe with a self-measured height (ResizeObserver + allow-same-origin) and a modal anchored to the clicked row | DROP | not carried (NC-19); S-29 keeps the behaviours: one page scroll context and the detail modal beside the clicked row |
| K-133 | Null-field empty state. A field that came back null shows «لم يُستخرج — يُرجى الإدخال يدويًا» with a subtle amber border. It returns to normal once the reviewer types. It looks different from a field the operator cleared | KEEP-RULE | §4.13 |
| K-134 | Copy. A per-field copy control at the field edge. A persistent «نُسِخ ✓» per field for the session; it reverts to «نسخ» when that field is edited and clears on reset / next item. It copies the LIVE (edited) value. Never show a success toast for an empty or failed copy | KEEP-RULE | §4.13 |
| K-135 | Bilingual abstract area: much taller than 180 px, with a light AR/EN separation cue. Presentation only; it never alters the stored value | KEEP-RULE | S-28 (tall abstract area on the review screen) |
| K-136 | Done-state lock. After save, all 7 fields are read-only (zero editable inputs); «حفظ السجل» disappears; «عالج التالي» is the primary action (framed as "next item", not "discard"). Copy still works on the read-only fields | KEEP-RULE | §4.13; S-28 |
| K-137 | «تعديل هذا السجل» (secondary action): re-enables editing of the just-saved record and UPDATES the same SQLite row, never a duplicate | KEEP-RULE | §4.8 revisions; S-23, S-28 |
| K-138 | No stale or "ghost" elements during the wait. In V1 the disabled button and the upload help text stayed visible under the spinner for 5:45 | KEEP-RULE | S-27 |
| K-139 | Honest waiting. An indeterminate bar plus a live mm:ss timer. No fake ETA (V1's EXPECTED_SECONDS = 90 bar sat at ~95%) and no fake step labels ("reading the cover…"). Messages stay generic and honest. Any time estimate must match measurements: the copy says 2–3 min, the V2 review measured 1–2 min, and a cold 3B run once took over 5:45 | KEEP-RULE | §4.13; R-14 |
| K-140 | The processing-location copy must be true and config-driven. These V2 strings have been false since Step 20: «تتم المعالجة محليًا»; «تتم المعالجة محليًا على الجهاز وتستغرق نحو دقيقتين إلى ثلاث دقائق»; «تتم المعالجة محليًا على هذا الجهاز للحفاظ على خصوصية البيانات» | KEEP-RULE | R-14; I-09 |
| K-141 | Error state. The photos are kept and a retry is offered («يمكنك المحاولة مرة أخرى — الصور محفوظة»). But the generic message «تعذّر استخراج البيانات، تأكد من وضوح الصور» blames image clarity for every failure. «إدخال البيانات يدويًا» is shown as a placeholder button | KEEP-RULE | R-15; §4.12 |
| K-142 | Corrupt or misnamed upload: an Arabic message inside the slot; the slot is treated as empty; extraction stays disabled; no traceback | KEEP-RULE | §4.12; S-20, S-27 |
| K-143 | The upload hint must match what is accepted. The hint said JPG/PNG up to 10 MB; the uploader accepted HEIC/WEBP; Streamlit's default limit is 200 MB | KEEP-RULE | §2 inputs (one config source) |
| K-144 | Upload screen: three labelled slots (cover / first inner page / abstract), custom thumbnails, the native file chip hidden, a coherent filled-slot card, a drag-and-drop hint | KEEP-RULE | S-27 |
| K-145 | No interaction during an extraction may start a second extraction. The theme toggle, nav tabs and user chip were all live during the wait | KEEP-RULE | §4.7; §4.13 |
| K-146 | Design system "Huna Aseer" («هنا عسير»): warm paper surfaces, bronze/gold chrome, Najdi sadu weave, IBM Plex Sans Arabic, RTL with logical properties, light + dark themes. Reference bundle DesignV2/ (README.md, Library Tool - Refined.html, brand-refined.css, brand-refined.js, image-slot.js). Example tokens: --gold rgb(193,136,53); dark-theme green_text rgb(83,206,145) | PORT-CODE | §4.13; S-25 (port tokens) |
| K-147 | Theme and view persistence, applied before first paint (no flash). The reference keeps data-theme / data-view in localStorage; Streamlit had to use query parameters | KEEP-RULE | §4.13 |
| K-148 | Self-hosted fonts: 12 woff2 files (284 KB), IBM Plex Sans Arabic + IBM Plex Mono, in static/fonts/. Zero Google Fonts requests. The Aref Ruqaa Ink wordmark font was dropped (CDN-only) | KEEP-RULE | §4.13 fonts; §4.10 (no third-party requests); S-25 (IBM Plex Sans Arabic from the §4.15 @fontsource pin; IBM Plex Mono self-hosted from the V2 files or a pinned package); I-17 (Aref Ruqaa) |
| K-149 | Headings must use the brand font. Streamlit's heading rule beat the * selector, so .lt-sec-head and .lt-auth-head h1 fell back to Source Sans | KEEP-RULE | §4.13 |
| K-150 | Audit dark-mode legibility for every coloured text: green headings, the warm-up message, the footer, settings helper text, focus rings. WCAG ratios were measured (e.g. helper text 3.15 → 6.44 light, 5.56 → 8.37 dark) | KEEP-RULE | §4.13 (contrast per token) |
| K-151 | Low-contrast secondary text: --ink-faint #9AA098 on #F6F4EE (an accessibility issue; the first V2.2 item) | OWNER-DECISION | I-17 |
| K-152 | Arabic counting grammar: the dual for 2 («سجلَّين», not «يطابق ٢ سجلات»), the plural for 3–10, the singular accusative for 11+. The required-fields banner uses the dual for two fields («الحقلان التاليان مطلوبان») and the singular for one | KEEP-RULE | §4.13 helper |
| K-153 | Navigation: two views, «فهرسة جديدة» and «السجلّات», with a record-count badge | KEEP-RULE | S-25, S-29 |
| K-154 | The settings modal must really close on Escape, ✕ or an outside click. In Streamlit, an on_dismiss desync made it reopen on the next rerun | KEEP-RULE | §4.13 dialogs |
| K-155 | Topbar and footer chrome: glyph + «مكتبة الجامعة» wordmark; tool name «نظام فهرسة الكتب والرسائل العلمية»; theme toggle; user chip. Footer «أداة فهرسة المكتبة · الإصدار…» | KEEP-RULE | S-25 |
| K-156 | Layout acceptance criteria: no horizontal overflow at 700 px; zero browser console errors | KEEP-RULE | §4.13 |
| K-157 | Required-fields banner copy: «⚠️ لم يُحفظ السجل. الحقلان التاليان مطلوبان: «العنوان الكامل» و«اسم الطالب / المؤلف» — أكمِل البيانات ثم اضغط «حفظ السجل» مرة أخرى.» | KEEP-RULE | S-28; §2 save rules |
| K-158 | Field-level review signals: flag a year whose digits are not on the images; flag titles containing a script that is neither Arabic nor Latin (Hebrew letters in item03); show a crop of the source next to each field | OWNER-DECISION | §4.4 flags (foreign_script, year_no_digits, year_implausible); I-09 (scope of review flags); §1.5 (field crops: not now) |
| K-159 | Manual-entry path when extraction fails. Deferred ("the reviewer, not a data-enterer") | OWNER-DECISION | I-09 |
| K-160 | Regroup the review fields by meaning (identity / affiliation / content), with the title primary and the 1–7 numbering dropped | DROP | not carried (the owner did not select it; the Huna Aseer layout stays unless the owner re-raises it) |
| K-161 | Double extraction on any interaction during the wait. item02 went from 66 s to 127.7 s; the first result was thrown away. Cause: Streamlit's StopException is a BaseException, so except Exception missed it, pending_extract stayed True, and the rerun resubmitted the job. Fable 5 flagged it in June; it was never scheduled | KEEP-RULE | D-18; §4.7; S-22; S-27 one-call test |
| K-162 | One failed call fails the whole item. V1 inline: one parse error lost every field. Step 21: an OCR failure raised and discarded the metadata, contradicting the Step 21 spec (abstract = None + an Arabic error). The PR text then called this a "no-partial-results principle" | KEEP-RULE | §4.4 partial results |
| K-163 | No failure logging at any layer. The DB stores saves only; the Ollama log was not persisted; the OCR log was truncated on every start; eval logs lived in /tmp. The owner's complaint therefore has zero run data | KEEP-RULE | §4.11 attempt log |
| K-164 | max_retries=0 + a 360 s timeout fixed the ~9-minute silent SDK retry hang (V1 default: 2 retries × 180 s), but made every transient error final | KEEP-RULE | D-17 |
| K-165 | Timeouts disagreed with the intermediaries and with each other: 360 s client vs a 120 s Cloudflare cut; app warm-up 3 × 115 s vs eval warm-up 900 s | KEEP-RULE | D-17 (one policy) |
| K-166 | Silent 403. Cloudflare's WAF blocked script-like User-Agents on POST before the request reached the server, so nothing appeared in the server log | KEEP-RULE | §4.6, §4.11 (log status and body) |
| K-167 | Stale endpoints. A dead pod URL was left in config.py twice; the env overrides were removed while the comments still promised them | KEEP-RULE | R-23 |
| K-168 | Silent fallback on an unknown config value. A typo in ABSTRACT_MODE fell back to inline mode, which put 3 images in one call and overflowed the 8192-token context | KEEP-RULE | R-23 |
| K-169 | Positional image split with a duplicated literal 2 (extraction.py:65, app.py:1199, run_eval.py:138). A wrong upload order or count silently feeds the wrong images to each call | KEEP-RULE | §2 inputs (roles); NC-07 |
| K-170 | Hard dependency on a second server that did not auto-start: "everything will fail silently until you remember" | KEEP-RULE | §4.11 health view |
| K-171 | Raw tracebacks reach the operator | KEEP-RULE | R-16; §4.9 envelope (S-18 global handler); §4.13 top-level error boundary |
| K-172 | Nondeterministic drift at temperature 0, with plausible, silent errors (11/15 items) | KEEP-RULE | §3.4 repeats; §3.6 canary; R-13 |
| K-173 | The eval diverged from the real app: the eval OCR'd at 1600 px while the app used 3200; separate spot-check scripts; a different warm-up; browser checks run with the GPU stubbed | KEEP-RULE | R-22; S-30 |
| K-174 | Empty output and all-null metadata are silent failure shapes (item07 empty; items 03 and 12 all-null) | KEEP-RULE | §4.6; §4.12 RESULT_ALL_NULL |
| K-175 | Truncation and loops: finish_reason length risked being treated as success; the abstract looped up to the token cap | KEEP-RULE | §4.5, §4.6; §4.4 flags |
| K-176 | Generic error copy hid which step failed. The warm-up banner said "the pod is off" even when the pod was only cold | KEEP-RULE | §4.12 (stage-specific) |
| K-177 | Concurrency was never examined: Ollama NUM_PARALLEL=1; a shared OCR singleton; the app listening on all interfaces; possible queuing | KEEP-RULE | §4.7; S-21, S-22 |
| K-178 | The on_click callback fired up to 10× per click. Harmless for an idempotent copy; dangerous for save or submit | KEEP-RULE | §4.7, §4.9 (Idempotency-Key on writes) |
| K-179 | The rerun-lifecycle bug class. The copy-wrote-"" bug, the vanishing banner and the double extraction are "the same class". The V2 review: app.py at ~3,100 lines is past the point where reruns can be reasoned about | KEEP-RULE | D-01; §4.13 state machine |
| K-180 | Verification theatre. AppTest, computed-CSS and "Playwright-verified" claims vs the real browser: 3 of 6 visual fixes had not landed; the copy was "verified" while it wrote "" | KEEP-RULE | R-05, R-28 |
| K-181 | Failures were never diagnosed: item06 failing twice (> 5 min) and the 524 (a diagnosis prompt was written but never sent); the empty / all-null Call 1 outputs; the 29 Aug hang (the warm-up hypothesis was never confirmed) | KEEP-RULE | R-04; §4.11 |
| K-182 | Item duration varies widely: 51–135 s per item in the V2 review; item06 took > 5 min twice in the live app, consistent with the 360 s client timeout | KEEP-RULE | §4.6 deadlines; §4.13 timer |
| K-183 | Payload and network cost: base64 adds ~33%; a 7.4 MB photo took 20.25 s round trip vs 3.04 s server-side; resizing cut the abstract payload to 803 KB | RE-VALIDATE | §4.4 resize; S-15 |
| K-184 | A prepaid balance of −$0.02 terminated the pod; no billing protection was ever set up | KEEP-RULE | §4.6 cost guards; S-03; I-03 |
| K-185 | Version drift: ollama/ollama:latest unpinned; the Paddle stack unpinned | KEEP-RULE | R-26; §4.15 |
| K-186 | A refresh drops the session (by design). After the 29 Aug refresh the app landed on the upload page (unexplained) | KEEP-RULE | §4.10 sessions |
| K-187 | Cold starts and warm-up: model loads of 51.8–197.9 s; idle unload after ~5 min; 7 warm-up timeouts in the 29 Jun outage | DROP | not carried (NC-04) |
| K-188 | Bind to localhost by default. Streamlit printed Network/External URLs and was reachable from the library LAN | KEEP-RULE | R-30 |
| K-189 | Unauthenticated endpoints: RunPod's Ollama and OCR (OLLAMA_API_KEY empty; no FastAPI auth) | KEEP-RULE | §4.10 |
| K-190 | Secrets and live URLs stay out of code and docs. CLAUDE_V1.md §5/§9; two docs held dead URLs; the Step 21 text says "do not treat any URL written into this document as live" | KEEP-RULE | R-11 |
| K-191 | _step20_connectivity.py / _step20_spotcheck.py sit in the repo root with a hard-coded pod URL | DROP | S-31 (the root _step20_*.py files are in the §4.2 V2-runtime list); NC-26; VC-21 |
| K-192 | Real thesis data in git: 83 files under eval/ (15 image sets with real student and supervisor names); committed ocr.json abstracts; a student ID in item01's ground truth; data/test_cover.png still in history at 749803a. Step 7's own text asked for a gitignore; the owner overrode it (private repo). Claude rated this at least medium, not low | OWNER-DECISION | I-13; R-10 |
| K-193 | Ad-hoc transfers of real images: a public Google Drive link; an attempt via 0x0.st | KEEP-RULE | R-10 |
| K-194 | The whole static/ folder was served (enableStaticServing = true) | DROP | §4.1 (only the build output is served) |
| K-195 | pyperclip writes the clipboard of the machine running Python. On a central server, every user would share one server-side clipboard | DROP | not carried (NC-13) |
| K-196 | V3 privacy decision: sending photos to OpenAI is acceptable, because the names and abstracts are already public on the library website | KEEP-RULE | D-05 |
| K-197 | Public SSH ports on the pod's IPs; container/pod security | DROP | not carried (no pod in V3); the exposure ends when the pod is stopped (I-19) and deleted (S-35) |
| K-198 | Docs first: a step is written in the plan before any code. Claude Code reads CLAUDE.md and the plan first | KEEP-RULE | §0; R-01 |
| K-199 | One step at a time; each step revertible in isolation; explicit owner confirmation between steps; no bundling. Owner-approved exceptions: Tier 3.5 folded into Step 22; the copy fix on the Step 23 branch | KEEP-RULE | R-01, R-12 |
| K-200 | Accuracy-affecting changes sit behind toggles and are judged on the eval set. Numbers, not vibes; report the numbers before adopting | KEEP-RULE | R-21 |
| K-201 | STATUS discipline. Every step gets a STATUS block after verification, in the same pattern each time, saying exactly what was verified and how (AppTest-only vs browser). Never "verified" without evidence. Steps 1–6 had no STATUS, which hid the unmerged Step 5 | KEEP-RULE | Appendix A.2; CLAUDE.md §5 |
| K-202 | Doc-edit protocol. Claude Code edits docs in place on the branch, from the real file. Print the target section; record SHA-256 + line count before and after; use unique edit targets; propose before writing; keep the diff to the target; pull first. Never paste whole files from project snapshots: that is how Step 19 was deleted (3ecd15e) and how the Step 21 STATUS was reverted (9342ab1) | KEEP-RULE | CLAUDE.md §5 |
| K-203 | Rules go into the plan file, not "in mind" | KEEP-RULE | §5 (a decision exists only as a D-row) |
| K-204 | The owner commits manually via VS Code Source Control and opens PRs on github.com. Claude Code never commits or pushes (it did for Steps 18, 19 and 20: violations) | KEEP-RULE | R-03 |
| K-205 | PR base = the integration branch, never main by accident (PR #4 for Step 5 and PR #6 for Step 7 landed on main). After each merge: git switch <integration> && git pull | KEEP-RULE | D-04; §0; S-02 (default branch) |
| K-206 | Commits: short plain-word titles, bullet bodies, whole-file commits (no hunk splitting), one topic per commit. Prefixes feat(v2-stepNN): …, test(…), docs(…), fix(…) | KEEP-RULE | §0 naming |
| K-207 | PR text: English, short, canonical format: ## V2 StepNN — Title / Goal / Changes (N files only) / a results table / Scope | KEEP-RULE | §0 naming |
| K-208 | Canonical Claude Code prompt format (owner-approved, saved to memory), in order: (1) "Read CLAUDE.md and CLAUDE_V2.md fully", plus a clause on what is new; (2) the branch and its state; (3) a one-line scope; (4) numbered points; (5) "Show me:" bullets, including "anything you flagged, disagreed with, or found suspicious"; (6) "Stop there. Do NOT commit — I commit manually via VS Code." Rules: no === … === sections and no "HOW TO READ THIS PROMPT" block; don't restate CLAUDE.md rules, reference the docs instead; suggest, don't dictate the implementation | KEEP-RULE | §0 canonical prompt |
| K-209 | Diagnosis prompts are diagnosis-only. Say explicitly when a prompt will change code | KEEP-RULE | R-04 |
| K-210 | UI behaviour is verified in a real browser; the owner's eye is the final judge. "Don't report success on a fix unless the rendered result visibly shows it" | KEEP-RULE | R-05, R-28; CLAUDE.md §4 |
| K-211 | Claude Code runs on Opus (a Sonnet session's changes were reverted) | KEEP-RULE | §0 (Claude Code runs on Opus) |
| K-212 | Everything Claude Code reads is English; chat with the owner is in Arabic with English technical terms | KEEP-RULE | R-09 |
| K-213 | Coding standards: English comments on every major block explaining the why; type hints; small single-purpose functions; pinned dependencies; Arabic UI strings | KEEP-RULE | R-31, R-26 |
| K-214 | Pre-merge branch review by Claude Code: every file created or modified, throwaway files removed, git status, git diff --stat <integration>. Scope proof in STATUS via git diff --name-only (the untouched-files list) | KEEP-RULE | Appendix A.2 scope proof |
| K-215 | Never write the real data/library.db in tests or browser runs; use a copy | KEEP-RULE | R-10 |
| K-216 | Answer Claude Code's AskUserQuestion items directly; Claude supplies the exact English text for "Other" | KEEP-RULE | planning chat practice (not a repo rule) |
| K-217 | Don't re-propose rejected options ("never bring up Surya again") | KEEP-RULE | R-08; D-02 Rejected (Surya OCR 2 listed by name) |
| K-218 | Design workflow: a Claude Design bundle → Claude greps it against the requirements → Claude Code re-implements it faithfully. The bundle is reference only; mock data stays mock until wired | KEEP-RULE | S-25 (bundle is reference only) |
| K-219 | Step numbering may go out of sequence to keep branch names clean (step-NN-name) | KEEP-RULE | §6 (IDs are names; order lives in the index) |
| K-220 | Chat-side working rules: explain Claude Code's output first (translate → explain → options → pros/cons → recommendation with a negative-impact check); the owner decides; one point at a time; separate "decisions needed from me" from "changes made"; save credits; remind the owner about running costs | KEEP-RULE | planning chat practice (not a repo rule) |
| K-221 | The RunPod pod: EU region, RTX A6000, a network volume. Pod-id churn, Connect-tab URLs, exposed ports 11434/8000, GPU capacity, prepaid billing | DROP | not carried; stop the pod now and delete the volume after the holdout decision (I-19); S-35 deletes the RunPod resources |
| K-222 | The Ollama server and the quirks of its OpenAI-compatible /v1 endpoint (it ignores per-request num_ctx, keep_alive and think) | DROP | not carried (the openai SDK stays, pointed at OpenAI) |
| K-223 | Models and Modelfiles: qwen3-vl:32b (custom build: num_ctx 8192 + a TEMPLATE appending " /no_think"); qwen2.5vl:3b; qwen2.5vl-3b-ctx16k; the V1 Modelfile (16k) in the repo | DROP | not carried; the V1 Modelfile in the repo is removed in S-31 (§4.2 V2-runtime list) |
| K-224 | The PP-OCRv5 FastAPI service: /workspace/ocr_server.py; GET /health; POST /ocr (base64 → {text, latency_seconds}); venv paddle-env; models PP-LCNet_x1_0_textline_ori, PP-OCRv6_medium_det, arabic_PP-OCRv5_mobile_rec; a 4000-px detector cap; never PP-OCRv5_server_det (it broke reading order) | DROP | not carried; its outputs stay as the V2 baseline (§3.3); if the owner keeps the optional holdout baseline (S-13, I-19), run it with this configuration and V2's 3200 px unenhanced input |
| K-225 | start_services.sh (28 lines, run manually) and the pod env vars (OLLAMA_CONTEXT_LENGTH=8192, CUDA_VISIBLE_DEVICES=0, OLLAMA_FLASH_ATTENTION=1, OLLAMA_NUM_PARALLEL=1, …) | DROP | not carried (NC-26); S-31 removes start_services.sh if it is in the repo |
| K-226 | The Cloudflare/RunPod proxy window (100 s in the docs vs 120 s observed), the 524s, and the "stream to survive the proxy" rationale | DROP | not carried (RunPod-specific); lesson → I-27: a campus proxy may cut long requests the same way, which the S-32 live run on the target shows |
| K-227 | The browser User-Agent header for /ocr (OCR_HTTP_HEADERS) | DROP | not carried (NC-03) |
| K-228 | Warm-up: warm_up_model() (3 × 115 s + 2 × 5 s); _ensure_warm(); the banners «السيرفر غير متاح — يرجى تشغيل الـ pod أولاً» and «جارٍ تجهيز النموذج على الخادم…»; the eval's 900 s warm-up | DROP | not carried (NC-04) |
| K-229 | OLLAMA_KEEP_ALIVE ("30m"), OLLAMA_NUM_CTX (8192 clamp), DISABLE_THINKING, _build_extra_body(), _apply_no_think() | DROP | not carried (NC-01, NC-02, NC-06) |
| K-230 | The ABSTRACT_MODE toggle (inline / vlm_split / ocr), METADATA_IMAGE_COUNT, and the mode plumbing | DROP | not carried; D-13 |
| K-231 | _run_completion(): a streaming assembler that keeps delta.content and discards delta.reasoning_content | DROP | not carried |
| K-232 | scripts/check_ollama.py | DROP | not carried; §4.11 provider check |
| K-233 | Explored and rejected engines: QARI-OCR v0.2 (shelved), Surya OCR 2 (rejected; never re-propose), PaddleOCR-VL, Tesseract (Arabic CER 0.436), Apple Vision, Windows.Media.Ocr, PP-OCRv6 unified | DROP | not carried (history); Surya OCR 2 stays rejected for good (owner): D-02 Rejected |
| K-234 | The Streamlit UI layer: app.py (≈ 3,129 lines); .streamlit/config.toml (base="light", a fixed textColor, primaryColor "#0E7C66", enableStaticServing, no server.address); the Streamlit 1.58.0 pin; the AppTest suites (tests/test_auth_gate.py, the Tier 3.5 regression checks) | DROP | not carried (D-01); behaviours in §4.13 |
| K-235 | Local M1 inference constraints: 8 GB, fanless thermal throttling, a 3B ceiling, the 16k Modelfile | DROP | not carried |
| K-236 | Pins requests==2.34.2 (the OCR client) and pyperclip==1.11.0 | DROP | not carried |
| K-237 | The Midad automation scaffold core/midad_automation.py: Playwright sync API; 14 TODO_INSPECT_MIDAD selectors; the _configuration_error() guard; _login → _select_template → _fill_fields → _save_and_get_id; a screenshot on error; result {success, midad_record_id, error, screenshot_path}; health_check(), whose order fix exists on step-05-health-check-order (6ca4c4f; also merged into main by mistake), not on v2 | OWNER-DECISION | I-14 (port it later or not); I-01 (the Step 5 fix 6ca4c4f: merge into v2 or record as abandoned); §1.5 (no Midad automation now) |
| K-238 | The V2.2 deferred items: de-decoration, st.navigation + sidebar, design-token extraction (PySide6 prep) | DROP | I-17; otherwise not carried |
| K-239 | The PySide6 desktop-port plan | DROP | not carried (D-01) |
| K-240 | V3 ideas parked during V2: born-digital PDF lookup for abstracts ("Method B"), a RAG library search, cookie sessions, multi-user accounts with user_id, server sync | OWNER-DECISION | I-18 (PDF lookup, RAG search, server sync); D-20 (cookie sessions, proposed); D-19 (user_id from day one, proposed); I-07 (single or multiple users) |
| K-241 | Runtime: a Python 3.13.5 venv on the Mac. CLAUDE_V1.md §7 says the venv "ALREADY EXISTS — never modify or recreate" | OWNER-DECISION | D-24 (the owner judges it in I-02); Node toolchain: D-22, §4.15, S-25 |

### L.2 Not carried (NC): V2 workarounds that would harm V3 if copied

| ID | Do not port | Why | V3 replacement |
|---|---|---|---|
| NC-01 | OLLAMA_NUM_CTX 8192 clamp / "never send num_ctx > 8192" | A pod-specific memory guard that was already a no-op on Ollama /v1; meaningless for OpenAI and would mislead future readers | — |
| NC-02 | /no_think prompt suffix and "think": false in extra_body (_apply_no_think, _build_extra_body) | Qwen/Ollama hacks that never worked; they would pollute the prompts sent to OpenAI and could change its output | §4.4 prompts |
| NC-03 | Mozilla User-Agent header (OCR_HTTP_HEADERS) | A Cloudflare-WAF workaround for the RunPod proxy; spoofing a browser UA toward OpenAI is pointless and misleading | — |
| NC-04 | Warm-up loop (warm_up_model 3 × 115 s + back-off, _ensure_warm, the eval's 900 s warm-up) | A cold-GPU workaround; against a paid API it costs money and adds minutes of spinner | — |
| NC-05 | max_retries=0 as the whole retry policy (V2 Step 1: no retry at any layer, so every transient error was final) | Right for a deterministic local Ollama; against a cloud API it turns every transient 429/5xx/timeout into a whole-item failure (use bounded, visible retries, K-164) | D-17 (the SDK's own retries stay off, max_retries=0 in §4.5; the adapter retries once per §4.6) |
| NC-06 | OLLAMA_KEEP_ALIVE / per-request keep_alive | Ignored by /v1 even in V2; meaningless for OpenAI | — |
| NC-07 | Positional image split (images[:2] / images[2:], literal 2 in extraction.py:65, app.py:1199, run_eval.py:138) | It silently misroutes images when the order or count differs; use role-tagged inputs | §2 inputs (roles) |
| NC-08 | ABSTRACT_MODE modes (inline / vlm_split / ocr) and the silent fallback to inline on unknown values | Plumbing for engines that no longer exist; the fallback caused context overflow | D-13 |
| NC-09 | MODEL_TIMEOUT_SECONDS = 360 copied as-is | Tuned for a slow local/pod model behind a 120 s proxy; derive V3 timeouts from measurements | D-17 (measured timeouts) |
| NC-10 | Streaming justified by the proxy (USE_STREAMING "to survive the ~120 s proxy timeout") | It solved a Cloudflare idle cut that doesn't exist with OpenAI; adopt streaming only if measured useful (OD-12) | §4.5 (non-streaming responses.parse); I-27 |
| NC-11 | One shared MAX_IMAGE_EDGE_PX = 1600 across engines | Exactly the bug that cost OCR accuracy (item10 CER-accuracy 76.6% at 1600 px vs 92.2% at 3200 px); sizes must be per-slot and per-model, measured | §4.4 per-slot sizes |
| NC-12 | CLAHE/sharpen on every image by default | It hurt OCR accuracy (−3.2 points) and doubled the payload; untested for OpenAI vision | §4.4 step 5 |
| NC-13 | pyperclip (server-side clipboard) | It copies to the machine running Python, not the user's browser; wrong for any web UI | §4.13 copy |
| NC-14 | st.rerun() inside click branches and anything that reads widget values after it | Produced the "copy writes empty string" and "duplicate banner vanishes" bugs; React must never act on stale or unsynced state | D-01 |
| NC-15 | Non-widget "shadow keys" mirroring field values (_sync_dup_key) | A Streamlit workaround; React state is the single source of truth | D-01 |
| NC-16 | _reset() deleting every f_* key; the a_ key-prefix convention | A Streamlit session-state namespace hack | D-01 |
| NC-17 | Blocking polling loop in the UI script (ThreadPoolExecutor + while not future.done() + pending_extract) | The root of the ghost button and the double extraction; long work belongs to a backend job | D-18 |
| NC-18 | st.empty() ghost-button fix; call-time st.dialog(...)(...)() decorator; on_dismiss handler | Streamlit lifecycle workarounds (the module-level dialog even hung AppTest) | D-01 |
| NC-19 | Records iframe (st.components.v1.html) with self-resize via window.frameElement + allow-same-origin, a Python-derived height fallback, query-param theme/view | Streamlit embedding hacks; React renders the records page natively | S-29 |
| NC-20 | difflib SequenceMatcher.ratio() as an abstract metric; the difflib-Arabic cross-check | Proven wrong: autojunk dropped 85.3% of the text, contiguity inverts rankings, and empty-vs-empty scores 100% | §3.2 |
| NC-21 | eval_common.warm_up_model (900 s) and the draft-only JSON salvage (orphan ", repair) | Pod-era and 3B-era hacks | S-12 |
| NC-22 | _coerce_year, the year_converted flag and the «≈ محوّل من ميلادي تقريبًا» hint | Dead since Step 18; would reintroduce year conversion against the literal-year rule | R-17; §4.8 |
| NC-23 | Step 18's strict abstract clause ("Transcribe, never rewrite… / include BOTH verbatim / MUST be Arabic") inside the metadata prompt, if still present (VC-03) | It produced empty abstracts on the 3B; abstract handling belongs to its own call and prompt, measured | §4.4 prompts |
| NC-24 | response_format={"type":"json_object"} without a schema | Weaker than a schema; re-decide the structured-output mode for the chosen OpenAI model (K-46) | D-12 |
| NC-25 | Hard-coded endpoints/model in config.py without env override; comments promising overrides that don't exist | "Every redeploy is a code change" (V2 review L1); docs that lie about code | R-23 |
| NC-26 | scripts/check_ollama.py, _step20_connectivity.py, _step20_spotcheck.py, start_services.sh | Pod-era tools; the _step20 files also carry a pod URL | S-31 (§4.2 V2-runtime list) |
| NC-27 | CSS keyed to Streamlit internals (data-testid such as stFileChips, stBaseButton-secondary; the stTooltipHoverTarget wrapper; > escaped to &gt; in st.markdown) and the light-base .streamlit/config.toml | Fragile across versions and irrelevant in React; the light base caused the recurring dark-mode bugs | D-01 |
| NC-28 | use_container_width, st.components.v1.html and other deprecated Streamlit APIs | Streamlit-only and deprecated | D-01 |
| NC-29 | AppTest (or computed CSS) as proof of UI behaviour | It passed while the browser was broken (copy, banner, dialog, 3 of 6 visual fixes) | R-05; CLAUDE.md §4 |
| NC-30 | Generic «تعذّر استخراج البيانات، تأكد من وضوح الصور» for every failure; the "start the pod" banner | Misdirects staff (image clarity, pod) when the real cause is network, provider or parse | §4.12 |
| NC-31 | "Local processing" copy (the three V2 review H3 strings) and any "not sent to any server" line unless still true in V3 | Would be false the moment photos go to OpenAI; honesty is binding | R-14 |
| NC-32 | Whole-item failure presented as a "no-partial-results principle" (Step 21 PR text) | Misnames a defect; the spec was abstract = None and metadata kept (K-162) | §4.4 partial results |
| NC-33 | Model-specific prompt hacks for Qwen (Modelfile TEMPLATE, /no_think) and the "Engilsh" synonym idea | Irrelevant to OpenAI; "Engilsh" was a typo in a ground-truth file | — |
| NC-34 | Process anti-patterns: whole-file doc replacement from project snapshots; Claude Code committing or pushing; PR base defaulting to main; declaring success on proxy evidence (e.g. counting expected.json files); mixed "diagnose + fix" prompts | Each one caused a recorded incident (Step 19 deletion, Step 21 STATUS revert, PR #4/#6 on main) | CLAUDE.md §5; R-03; R-04; R-05; D-04 (PR base v3) |
| NC-35 | Treating temperature = 0 as a determinism guarantee | False: 11/15 items drifted at temperature 0 | §3.4 repeats |
| NC-36 | A literal dummy API key in code (the V1 sample used the string "ollama") (CLAUDE_V1.md §6) | V3 needs a real secret from the environment; a literal key in code invites a real key being hardcoded the same way | R-11 |

### L.3 Verify in code (VC): facts S-01/S-05 must confirm before porting

| ID | What to verify | Suggested check | Status |
|---|---|---|---|
| VC-01 | Is the fix-empty-field-validation work (title + author required, whitespace → None, banner, «بدون عنوان») in v2? | grep REQUIRED_FIELDS, _render_required_banner, tests/test_required_fields.py on v2; git log fix-empty-field-validation; git stash list | open (S-01) |
| VC-02 | Full current text of prompts/extraction_prompt.txt | Read the file at HEAD | open (S-05) |
| VC-03 | Is the Step 18 strict abstract clause still in extraction_prompt.txt? | Read the file; git show 45da6eb -- prompts/extraction_prompt.txt | open (S-05) |
| VC-04 | Exact config.py values at HEAD: OLLAMA_BASE_URL, MODEL_NAME, OCR_BASE_URL (did 4b243bb update it?), OCR timeout, OCR headers, MODEL_TIMEOUT_SECONDS, MODEL_TEMPERATURE, USE_STRUCTURED_OUTPUT, USE_STREAMING, DISABLE_THINKING, OLLAMA_KEEP_ALIVE, OLLAMA_NUM_CTX, ABSTRACT_MODE (≈ line 224), OCR_IMAGE_EDGE_PX (≈ 80), MAX_IMAGE_EDGE_PX (≈ 69), EXPECTED_FIELDS, LANGUAGE_VALUES — and which os.getenv overrides remain; for URL-valued settings report only the host kind (loopback, pod proxy, tunnel, other) and whether 4b243bb changed it, never the value (R-11) | Read config.py; git show 4b243bb | open (S-05) |
| VC-05 | Does the openai client send a custom User-Agent (default_headers)? | Read the client construction in core/extraction.py (documents what is being dropped) | open (S-05) |
| VC-06 | What does extract_fields do when the abstract/OCR call fails: a whole-item ExtractionError, or abstract = None? | Read the OCR branch and its callers (no new test; S-05 Decided) | open (S-05) |
| VC-07 | Does the app allow extraction after a failed warm-up, and what does the user see? | Read _ensure_warm() and its caller (to document V2 behaviour only) | open (S-05) |
| VC-08 | _derive_language: exact Unicode ranges, how the 15% threshold is computed (minority share of all letters?), tie handling | Read core/extraction.py and tests/test_derive_language.py | open (S-05) |
| VC-09 | Test count and inventory on v2. Expected 205 = 8 + 23 + 18 + 15 + 32 (metric) + 40 (auth) + 22 (gate) + 2 (dismiss) + 31 (dup) + 14 (export). Which tests are pure Python (port) and which are AppTest (drop)? | pytest --collect-only -q | open (S-01 AC-2: count; S-05: inventory) |
| VC-10 | File paths and public functions of every module to port (see the list in the next column) | ls, grep for def in each file; list the public functions. Modules: core/extraction.py (_parse_model_json, _validate_and_fill, _normalize_language, _derive_language, _count_scripts, _in_ranges, ExtractionError); core/image_processing.py; core/database.py; core/auth.py; core/duplicates.py; core/records_export.py; scripts/reset_password.py; eval/run_eval.py; eval/abstract_metric.py; eval/verify_images.py; eval/eval_common.py; tests/*; prompts/*; DesignV2/; design_handoff_accounts/; static/fonts/ | open (S-05) |
| VC-11 | preprocess_image details: EXIF handling, CLAHE parameters, sharpen, JPEG quality, resize method, output format | Read core/image_processing.py | open (S-05) |
| VC-12 | The abstract page-join separator ("\n\n"?) and the page order in extract_fields | Read the code | open (S-05) |
| VC-13 | The 13 CSV column names, their order, and value formatting (dates, status labels) | Read core/records_export.py and its tests | open (S-05) |
| VC-14 | The users and records DDL as shipped (types, defaults, created_at format) | Read core/database.py; sqlite3 data/library.db .schema on a copy | open (S-05) |
| VC-15 | scrypt parameters (n, r, p), salt length and dklen | Read core/auth.py | open (S-05) |
| VC-16 | The duplicate similarity function (difflib SequenceMatcher? something else), the exact normalization code, the blank guard (≈ line 168) | Read core/duplicates.py and its tests | open (S-05) |
| VC-17 | Is the V2 review's lenient scorer in the repo? | grep eval/ for a lenient mode | open (S-05) |
| VC-18 | How cer_accuracy and run_eval handle an empty expected abstract (items 13–15) and a None actual | Read eval/abstract_metric.py and eval/run_eval.py | open (S-05) |
| VC-19 | State of expected.json and the image files: item14 'Engilsh' fixed? casing fixed? item01 placeholder gone? Is item10's abstractEN.jpg present (an unstaged deletion existed at the Step 20 commit)? Which items have two abstract pages, and under what file names? Reconcile the photo count (49 recorded; the listed structure gives 48). | ls eval/item*/; read each expected.json | open (S-04 for the files it uses; S-05 for the rest) |
| VC-20 | data/test_cover.png in history at 749803a; the exact list of real-data files in git (83 under eval/, actual/ocr.json) | git log --all --full-history -- data/test_cover.png; git ls-files eval \| wc -l | open (S-05) |
| VC-21 | Are _step20_connectivity.py / _step20_spotcheck.py committed, and do they hold pod or tunnel URLs (report yes or no and the host kind, never the URL; R-11)? | git ls-files \| grep _step20 | open (S-05) |
| VC-22 | requirements.txt pins, incl. the openai SDK version, pillow-heif==1.3.0, pytest==8.3.4, requests==2.34.2, pyperclip==1.11.0, streamlit==1.58.0, opencv-headless, pillow | Read requirements.txt | open (S-05) |
| VC-23 | The repo CLAUDE.md: expected 358 lines, SHA-256 4633c1718d032619d04921c3e9201e5ce7ff6744051c4d4f86b0ff23749a63f0, with §2/§8 amended by Step 23 | on v2: wc -l CLAUDE.md; shasum -a 256 CLAUDE.md | open (S-01; S-02 re-checks before the rename) |
| VC-24 | The repo CLAUDE_V2.md: ≈ 791 lines; last recorded SHA-256 a2684fc3bdbb577a9ca12f0b0a91d420e7f23a1a25b74fb67c5ed23606d83223, taken before a small clarification edit | on v2: wc -l; shasum -a 256 CLAUDE_V2.md; diff against the project copy (after S-02: git show v2-final:CLAUDE_V2.md) | open (S-01; S-02 re-checks before the banner) |
| VC-25 | Step 5: does 6ca4c4f exist on step-05-health-check-order / main, and is midad_automation.health_check on v2 still in the old order? | git branch -a --contains 6ca4c4f; read health_check | open (S-01) |
| VC-26 | Branch topology after 2 Sep: the v2 HEAD (still 4b243bb?), any later commits, whether v2 was merged into main, the stale step branches | git log --oneline --graph --all \| head -50 | open (S-01) |
| VC-27 | Does the repo CLAUDE.md contain the planned V1 "Failure scenarios — handle all four explicitly" and copy-fallback text? | on v2: grep Failure scenarios / duplicate in CLAUDE.md (after S-02: CLAUDE_V1.md) | open (S-01) |
| VC-28 | How app.py computes the null-field flags and the copy state (copied_snapshot, revert-on-edit, reset), to port the exact semantics | Read _enter_review, _render_review, _do_copy, _handle_copy, _reset | open (S-05) |
| VC-29 | The records payload: _load_records() fields, status labels («مُستخرَج», …), the Arabic date formatter and where it lives | Read _load_records and the records component | open (S-05) |
| VC-30 | Every current Arabic UI string (wait, error, banners, tooltips, empty state, auth copy), to port or rewrite deliberately | grep the Arabic literals in app.py | open (S-05) |
| VC-31 | The eval/run_eval.py CLI (--only, --rescore, mode selection via env), output file naming, the report format; what generate_drafts.py does | Read the scripts and their argparse definitions; do not run them (R-25) | open (S-05) |
| VC-32 | The real DB on the owner's Mac: schema, row count (≥ 9), whether rows contain year_converted | Inspect a copy of data/library.db | open (S-05) |
| VC-33 | Is the 31-check Tier 3.5 regression suite a committed test file or an ad-hoc script? | ls tests/; grep | open (S-05) |
| VC-34 | Are DesignV2/ and design_handoff_accounts/ present and complete in the repo, and is there no self-hosted Aref Ruqaa font? | ls both folders and static/fonts/ | open (S-05) |
| VC-35 | Does eval/item*/actual/ocr.json hold the abstract per page, or one joined string? Can page boundaries be recovered unambiguously (needed for B_abs_ar)? Does item07's July output hold an abstract? | Read the files and V2's join code (VC-12) | open (S-05) |

### L.4 External review of V2 (2026-09-01) → V3 home

| Finding | V2 problem | V3 home |
|---|---|---|
| H1 | Any interaction during the wait ran the extraction twice | D-18; §4.7; S-22; S-27 (one-call test) |
| H2 | A corrupt or misnamed upload showed a raw traceback | §4.4; §4.12; R-16; S-20, S-27 |
| H3 | The UI claimed local processing while photos went to open endpoints; timing copy stale | R-14; §4.10; I-09 |
| M1 | V2 Step 5 never merged; Steps 1–6 without STATUS | S-01; I-01; Appendix A.2 (every step has a state) |
| M2 | No way to edit a saved record | §4.8 (revisions); S-23, S-28 |
| M3 | Language "mixed" on bilingual covers | D-14; §2 (language); I-04 |
| M4 | Metadata drift at temperature 0 | §3.4 (repeats); §3.6 (canary); R-13 |
| M5 | The eval understates accuracy (references, strict year scoring) | §3.1, §3.2; S-12; I-05 |
| M6 | The app listened on all network interfaces | R-30 |
| M7 | About 200 edits per Arabic abstract page | §3.4 (G-A); S-04; S-15 |
| L1 | Config lost its env overrides; comments still promised them | R-23 |
| L2 | Stale README; leftover pod scripts with a pod address | S-31 (§4.2 V2-runtime list, including the pod-era root scripts) |
| L3 | Headings fell back to another font | §4.13 |
| L4 | Upload hint wrong; silent config fallback; vestigial flag; deprecated APIs | §2 (inputs); R-23; §4.8; D-01 |
| L5 | Real thesis data in git | I-13; R-10 |
| L6 | A click callback fired several times | §4.7, §4.9 (idempotent writes) |

### L.5 Planning questions → V3 home

Inventory questions (OD) and pre-mortem questions (NQ) from the planning notes, each with its V3 home.

| ID | Question | V3 home |
|---|---|---|
| OD-01 | Language rule for titles that carry an English line: first title line only? Arabic majority wins? Keep the current 15% "mixed" rule? And what is Midad's actual convention (never confirmed with cataloguing staff)? | I-04; S-06 item 6 |
| OD-02 | Title definition: main title only, main + subtitle, or including the English parallel title? | I-04 |
| OD-03 | Name conventions: «عبد الله» spacing; degree suffixes ("MSc"); supervisor honorifics and ranks (د. / أ.د., slashes). Exactly "as printed", or normalized? | I-04 |
| OD-04 | Required fields: title + author (built, merge unknown). Should college/department also be required? | I-04 |
| OD-05 | College/department for English theses: Arabic or English name? | I-04 |
| OD-06 | Abstract pages: how many (1–2? more?), join order and separator, bilingual handling | I-04 |
| OD-07 | Image retention: keep the photos (enables retry, re-extraction, edit-with-source, field crops) or discard them (privacy, disk)? | I-08; D-21 |
| OD-08 | Deployment model: per-PC (backend + UI on each library PC) or one central server? | I-12; D-26 |
| OD-09 | Accounts: a single account per device (V2), or multi-user with user_id on records? | I-07 |
| OD-10 | Password policy (≥ 6 characters today) and the V3 reset path | I-07 |
| OD-11 | Session persistence: re-login on refresh (V2) or a persistent cookie/token (listed as a V3 candidate)? | D-20; I-07 (expiry) |
| OD-12 | Call design and streaming: keep two calls (metadata + abstract; V2 evidence favours this) or test a single call? Stream or not, decided by measurement? | D-13; §4.5 (no provider streaming) |
| OD-13 | Abstract acceptance bar for the OpenAI transcription. Baseline: PP-OCRv5 single-language mean 94.9%; item10 92.2% ≈ 200 edits/page. The owner rejected 70% ("not paste-and-go") and accepted PP-OCRv5 as a "good draft". With one provider binding, what happens if neither Luna nor Sol reaches the bar? | I-06 |
| OD-14 | Cost and billing: per-item and monthly budget; spend limits and alerts on the OpenAI account | I-03 |
| OD-15 | Processing-location wording (Arabic copy), and the provider data settings to use | I-09 (wording); D-16 (settings) |
| OD-16 | Ground-truth fixes before measuring Luna vs Sol: item01 college; the 4 bilingual references (owner's manual work); conventions (OD-03, OD-05); casing | I-05 |
| OD-17 | Real thesis data in git: purge the history (git filter-repo / BFG) of eval images and test_cover.png before sharing with IT, or accept the risk? Rule for adding new real data in V3? | I-13 |
| OD-18 | Manual-entry path when extraction fails? | I-09 |
| OD-19 | created_at: local time, or UTC storage with local display? | §4.8 (UTC storage, D-19); local display per §4.13 |
| OD-20 | Record failed extraction attempts? (rows with status failed, or a separate attempts table) | proposed by design: every attempt in provider_calls (§4.8; D-18 and D-19, decide at S-02) |
| OD-21 | Measurable acceptance for throughput and latency (e.g. wall-clock per item including review; target per day) | I-11 |
| OD-22 | Scope of field-level review signals: year digits check, script check, source crops | I-09 |
| OD-23 | Waiting screen: honest real stages (metadata → abstract) or timer only? | I-09 |
| OD-24 | Midad scaffold: port it to V3 (disabled, with the Step 5 fix) or leave it in V2 until Midad access exists? And ask the Midad admin about MARC21/CSV import first? | I-14 |
| OD-25 | Batch/queue processing in V3 scope? | §1.5; I-18 |
| OD-26 | Self-host the Aref Ruqaa Ink wordmark font? | I-17 |
| OD-27 | V2.2 visual items in the React build: de-decoration; the --ink-faint contrast fix | I-17 |
| OD-28 | Parked V3 ideas: born-digital PDF lookup, RAG search, server sync | I-18 |
| OD-29 | Git/branching for V3: how to close V2 (merge Step 5? apply any V2 review hotfixes? merge v2 → main?); the name of V3's integration branch; the step/commit prefix (e.g. feat(v3-stepNN)); where V3 code lives in the repo next to V2 | I-01; I-02 |
| OD-30 | Luna-vs-Sol protocol: how to weight field accuracy (strict/lenient), abstract accuracy, empty/null failure rate, run-to-run stability, latency and $/item; how many runs | I-06; §3.4 |
| OD-31 | Duplicate threshold 0.90: keep, or re-measure on V3 outputs first? | I-10 |
| OD-32 | CSV: keep the 13 columns and export-all as they are? Add V3 fields? | I-10 |
| OD-33 | Is language still needed? Its only consumer is the disabled Midad template selection | I-04 |
| OD-34 | "Full abstract page" includes the header block, which on some pages carries the student's university ID number. Keep it verbatim? | I-04 |
| OD-35 | Python/Node environments: reuse the existing venv (CLAUDE_V1.md §7: "never modify or recreate") for the FastAPI backend, or create a new one? Node/npm toolchain for React? | D-24; I-02 |
| NQ-01 | How do photos get from the phone to the tool, and whose phones are they (personal or library-owned)? | I-12 |
| NQ-02 | Who owns and pays for the production OpenAI account? Which mailbox receives alerts and notices? How long do keys live? | I-03 |
| NQ-03 | Who is the named operator during the pilot? | I-20 |
| NQ-04 | Who asks IT and the data office, and when? | S-06; I-12 |
| NQ-05 | What is the exit path if no candidate meets the abstract bar? | I-06; D-02 |
| NQ-06 | How often does the drift canary run, and where (GitHub Actions with the key as a secret, or a local command)? | I-20 |
| NQ-07 | How large is the holdout, and who photographs it? | I-35 |
| NQ-08 | When is the dean demo, what must it show, and on which machine? | I-16 |
| NQ-09 | During the pilot, who audits which sample? | I-21 |
| NQ-10 | Switch HEIC decoding to pi-heif? Get a lawyer's view before any per-PC distribution? | D-28; I-15 |
| NQ-11 | Which IP arrangement applies before accepting university resources? Which version goes to SAIP, and when? | I-15 |
| NQ-12 | Run PP-OCRv5 on the holdout items before the pod is retired? | I-19 |
| NQ-13 | Confirm the measure-before-build rule (no React step before the model decision) | D-29; I-02 |
| NQ-14 | Change the GitHub default branch to the V3 integration branch and tag v2-final? | S-01; S-02 |

### L.6 Pre-mortem foundations (MF) → V3 home

| ID | Foundation | V3 home |
|---|---|---|
| MF-01 | Before any UI work, the owner sets the pilot acceptance numbers: hands-on minutes per item (capture → Midad), extraction p95 seconds, per-field accuracy floors, an abstract floor, and items per person per day (OD-21) | I-11; §1.3 |
| MF-02 | List the pilot-minimum features (upload, extract, review, save, edit-saved, copy, records, CSV, login, health); anything beyond them needs a new decision record | §1.4 |
| MF-03 | The one-provider decision record carries an exit path, chosen by the owner before the measurement run, for the case where no candidate meets the abstract bar (e.g. a metadata-only release with manual abstract entry, or reopening the decision) | D-02 (exit path) |
| MF-04 | Measure before building: the script-level Luna-vs-Sol measurement is Done, and the model (or the exit path) chosen, before the first React step starts | D-29 |
| MF-05 | Settle OD-01/02/03/05/06 and version the field contract (field-contract@v1) before the first paid run; the ground truth follows the contract | §2; S-11 readiness (the paid S-04 spike precedes field-contract@v1 by design and is indicative only) |
| MF-06 | Repair the ground truth first: fix item01's college; complete the 4 bilingual references, using V2's persisted PP-OCRv5 English-page output as a human-verified draft (K-80); check every edit against the image (K-74) | S-12; I-05 |
| MF-07 | Pre-register the decision rule in the step spec: metrics and weights; a small fixed parameter grid; at least 3 runs per item per configuration; a difference counts only if it exceeds run-to-run spread; ties go to the cheaper model | §3.4 (changed in planning: within the margin the owner's tie-break, I-06, applies; the cheaper model no longer wins by default) |
| MF-08 | Abstract metric v2 = 1 − CER (primary, comparable to V2's 94.9 %) plus word recall, word precision and the longest run of missing words. Re-score V2's PP-OCRv5 outputs with the same code to set the bar (K-75, K-86) | §3.2 abstract_acc@v1 and word_recall@v1 (diagnostic); deletion runs gated in §3.4 G-A (changed in planning: edit_burden@v1 is primary; word precision not adopted) |
| MF-09 | The 15 items are the dev set only. Add a frozen holdout of new items photographed by library staff on their own phones, scored only at decision points (size: NQ-07) | §3.1 holdout; I-35 |
| MF-10 | Every eval run and every production call records a config fingerprint (model id, response.model, prompt and schema versions, effort, verbosity, detail, image long side, SDK version). Raw outputs are kept per run id and never overwritten (K-79) | §3.5; §3.6; §8 |
| MF-11 | The measurement reports, per item and per model, latency p50/p95, tokens (input, cached, cache-write, output, reasoning) and $, next to accuracy (K-91) | §3.2 |
| MF-12 | Eval/app parity: the eval calls the same backend extraction service as the API (preprocessing, prompts, parameters), plus one HTTP end-to-end variant (K-81, K-173) | R-22; S-30 |
| MF-13 | Before the RunPod pod or volume is retired, decide whether to run PP-OCRv5 on the holdout items; without that, they have no V2 baseline (NQ-12) | I-19 |
| MF-14 | Drift canary: re-run a 5-item mini-eval monthly, and after any OpenAI changelog entry for the chosen model; alert when results fall outside the baseline spread (where it runs: NQ-06) | §3.6 (changed in planning: band and two-consecutive rule); I-20 |
| MF-15 | Correction telemetry: for every saved record, store a per-field changed flag and the edit distance between the extracted and approved values (abstract: 1 − CER); a weekly per-field correction report (CLI or records page) | §3.6; S-23 (stored); S-29 (weekly report) |
| MF-16 | One deployment-agnostic process: FastAPI serves /api and the built SPA on one origin. Bind address, HTTPS, data directory, auth mode and provider key are configuration, never code forks | §4.1 |
| MF-17 | §4 holds the per-PC vs central consequences table: key custody, capture path, clipboard/HTTPS, multi-user, duplicate-check scope, backups, updates, signing/antivirus, GPL distribution, IT's role. OD-08 is decided before the packaging step | §4.16 |
| MF-18 | Provider adapter: one backend module owns every OpenAI call (SDK pinned), returns typed outcomes, and is the only code that knows model ids and parameters; tests inject a fake provider through it | R-24 |
| MF-19 | Request contract, unit-tested on every call: Responses API; store=False; service_tier="default"; explicit reasoning.effort, detail and max_output_tokens; no temperature, top_p or seed; X-Client-Request-Id = attempt id; results read only from output_parsed | §4.5; D-16 |
| MF-20 | Outcome taxonomy, derived from HTTP status, error.code, response.status, incomplete reason and refusal: network, TLS, timeout, rate limit, billing/quota, auth/expired key, model not found, bad image, truncated, refused, empty, parse. Each gets an Arabic message, a retry rule and a short reference code shown to the user (K-66, K-171, K-176) | §4.6; §4.12 |
| MF-21 | Retries: SDK max_retries=0. The job layer retries once, only for timeout, connection, 5xx and slow_down, honouring Retry-After within a total deadline sized from measured p95. Never retry billing, auth or other 4xx. Every attempt is visible (K-164) | D-17 (changed in planning: §4.6 also retries 408, 409, a code-less 429, schema_invalid and empty) |
| MF-22 | Jobs: a persistent jobs table and one in-process worker thread; a client idempotency key per upload set; single-flight per item; a reload re-attaches to the running job. Tests prove that /api/health answers in under ~200 ms during an extraction and that each extraction makes exactly one provider call (K-161) | D-18; §4.7 |
| MF-23 | Partial results: metadata and abstract are independent outcomes, each retryable alone. Photos are kept for the job's lifetime; longer retention is OD-07 (K-162) | §4.4 |
| MF-24 | Normalise every image: decode by content (JPEG/PNG/WEBP/HEIF), apply exif_transpose, strip metadata, resize to the measured long side for its slot, encode as JPEG, assert at most 30,000 patches, and enforce body and pixel limits. Never send originals (K-142) | §4.4; D-15 |
| MF-25 | Decode HEIC with pi-heif (decode-only, LGPLv3 wheels) if a decode-parity test on all 49 eval photos passes; otherwise use pillow-heif only where nothing is distributed | D-28 |
| MF-26 | Attempt log (a SQLite table): attempt, job and user ids; call kind; model and response.model; image dimensions and bytes; duration; usage; outcome code; provider request id. No secrets, no image bytes, no abstract text (lengths and hashes only) (K-163) | §4.8; §4.11 |
| MF-27 | Health/admin panel: provider reachability (DNS, TLS and HTTP failures told apart), key validity, whether the configured model exists, a key-expiry countdown (from config), month-to-date spend (from the attempt log), and the age of the last backup (K-170) | §4.11 health view |
| MF-28 | Validate all config at startup (model id, key, price table, enums, paths, TLS and proxy settings) and fail fast with a clear message; no silent fallbacks (K-167, K-168) | R-23 |
| MF-29 | SQLite: WAL, synchronous=FULL, foreign_keys=ON, busy_timeout, short IMMEDIATE writes, user_version migrations with an automatic backup before each migration; never on a network share | §4.8 |
| MF-30 | A daily automatic backup through the SQLite backup API to a configured second location, with rotation; a restore command tested once; quick_check at startup | §4.8 backups |
| MF-31 | Records carry created_by, approved_at, the model id and the prompt version from day one, even while there is only one account | §4.8 (user_id, provenance) |
| MF-32 | Per-item timing telemetry (uploaded, ready, review opened, saved, each copy), stored locally, so the pilot can compute hands-on minutes per item | §4.11 timing telemetry |
| MF-33 | Review screen: source photos large and zoomable beside the fields. Mechanical flags only: non-Arabic/Latin script, label words, year shape and plausibility, abstract empty or of abnormal length, all fields null. No model-reported confidence (K-52, K-158, K-174) | §4.13 review |
| MF-34 | Copy requires a secure context (127.0.0.1 or HTTPS). A failed copy shows a visible failure state, never a success toast. Tested end to end on the real deployed origin (K-134) | §4.13 copy |
| MF-35 | Manual entry: the review form works with zero extracted values (provider down, quota reached) and says so honestly (OD-18) | I-09 (manual entry) |
| MF-36 | Security baseline: server-side sessions; HttpOnly and SameSite=Strict cookies (plus Secure on HTTPS); a custom-header CSRF check that also covers multipart uploads; TrustedHost; bind to 127.0.0.1 by default; no CORS middleware; scrypt at OWASP parameters | §4.10 |
| MF-37 | Honest copy is config-driven and tested: the UI says photos go to OpenAI (wording: OD-15), and a test scans the built bundle for banned claims (local processing, encrypted, protected) and for unmeasured timing claims (K-104, K-140) | R-14; S-26 bundle scan |
| MF-38 | UTF-8 everywhere: every file open or read passes encoding="utf-8" (enforced by a lint check), and any launcher sets PYTHONUTF8=1. If the backend will run on Windows, a Windows CI job runs the backend tests before the pilot | R-27; §4.14 (Windows CI); S-07 (lint rule); S-32 (launcher) |
| MF-39 | Two OpenAI projects (dev/eval and production), each with its own key (expiry date recorded in config), a hard monthly spend limit, and 50/80 % alerts sent to a monitored mailbox. At least the Build tier, since GPT-6 is not available on Free | S-03; I-03 |
| MF-40 | Record who owns and pays for the production OpenAI organisation (pilot vs production). Switching accounts means a new key in env plus a live smoke test, with no code change (NQ-02) | I-03 |
| MF-41 | Open a blocker issue on the pilot listing the university approvals (data protection and transfer assessment, IT security, hosting), each with an owner and a date (NQ-04) | I-12 |
| MF-42 | Before accepting university hosting, funding or staff time, put the IP arrangement in writing with the KKU IP office. File with SAIP on the pilot-ready V3 ("final form"), with a license inventory of all dependencies (NQ-11) | I-15 |
| MF-43 | A 1–2 page IT/data fact sheet generated from §4: data flow, endpoints (api.openai.com:443 only), retention (store=False; 30-day abuse logs), auth, backups, licenses | S-32 |
| MF-44 | An operator runbook of at most one page (install, start/stop, backup/restore, rotate the key, switch the model, read the health panel), verified by a fresh install on a clean machine; a named operator (NQ-03) | S-32; I-20 |
| MF-45 | Pilot protocol: a senior cataloguer re-checks a fixed sample of approved records against the photos, and error and timing numbers are reported (sample size: NQ-09) | S-34; I-21 |
| MF-46 | Every STATUS claim carries a live or stub tag. A step that touches the provider path records one [integration, live] smoke run (1 item, real API) before it is Done | R-28; CLAUDE.md §4 |
| MF-47 | CI on GitHub Actions (Linux) from the first code step: backend tests; frontend typecheck, lint and tests; Playwright against the built SPA served by FastAPI with the fake provider; the doc lint; a forbidden-pattern scan (sk-, live URLs) | D-27; §4.14 |
| MF-48 | Size budgets: a step's diff stays under ~600 changed lines (excluding lockfiles and generated code) and fits in one Claude Code session; modules warn at ~400 lines; going over budget means splitting the step | R-12; R-31 |
| MF-49 | An independent read-only review (a fresh Opus session in a separate worktree, as in the V2 review) at each phase exit and before the pilot; findings become I-## rows | §6 phase exits; S-17; S-33 |
| MF-50 | A pinned stack table (verified 2026-10-10) with exact versions and lockfiles. Upgrades happen only in dedicated steps that end with a live smoke test. TS 7, Python 3.15 and Node 26 wait until their revisit triggers fire | §4.15; R-26 |
| MF-51 | Bootstrap the docs before any code: rewrite CLAUDE.md (dropping "No cloud APIs, ever" and the "DO NOT CHANGE" stack); add the doc lint; deny git commit/git push in .claude/settings.json; set the GitHub default branch to the V3 integration branch; tag v2-final (NQ-14) | S-02 |
| MF-52 | An early fact-finding step covering the pre-mortem's seven field assumptions: egress to api.openai.com, publicity of the data, approval, the capture path, review-and-paste throughput, Midad import, library PCs (one library visit plus one question to IT and the data office); results are recorded in §7 before the deployment part of §4 is final | S-06 |
| MF-53 | Real-data rule: no new real images or abstracts in git, cassettes, CI artifacts or logs without an owner decision (OD-17). Record cassettes with filter_headers=['authorization'] and scrub them | R-10 |

### L.7 Pre-mortem top risks (PM) → V3 home

| ID | Risk | V3 home |
|---|---|---|
| PM-01 | V3 never leaves the owner's Mac | I-24 |
| PM-02 | Throughput disappoints (capture, wait, proofreading, 7 pastes) | I-25 |
| PM-03 | University data-protection or IT rules block or delay the pilot | I-24 |
| PM-04 | Abstract worse than V2's PP-OCRv5, with no pre-agreed exit | I-22 |
| PM-05 | Plausible errors pass review and reach Midad | I-26 |
| PM-06 | Model chosen on a broken or too-small ruler; prompts overfit | I-23 |
| PM-07 | Campus network or TLS inspection blocks api.openai.com | I-27 |
| PM-08 | Scope creep and demo pressure push the pilot out | I-30 |
| PM-09 | Nobody owns operations (billing, key expiry, deprecation mail, restarts, backups) | I-29 |
| PM-10 | Silent drift under the same model ID, invisible in production | I-28 |
| PM-11 | AI-written code drifts; tests pass on stubs while live fails | I-31 |
| PM-12 | Ownership and continuity: personal account, IP entanglement, GPL bundle, bus factor | I-32 |
| PM-13 | Docs and repo drift again (stale constitution, V2/V3 tangle, PR base errors) | D-11; D-04; S-02 (mitigated by design) |
| PM-14 | V2 reliability classics return: duplicate paid jobs, frozen event loop, lost partial results, oversized images | D-17; D-18; R-32; §4.4 (mitigated by design) |
| PM-15 | Privacy or honesty breach: provider retention default, real-data spread, false copy | R-10; R-14; D-16 (mitigated by design) |

## [I-01 CLOSED] 2026-10-16 — Close V2: answered (option B)

Row at closing:
| I-01 | question | H | Close V2: merge the V2 Step 5 fix (affects only the disabled Midad scaffold) or record it as abandoned; keep the required-fields branch (possibly uncommitted) as a branch or drop it (V3 re-implements it); any V2 hotfix (recommended: none); `main` untouched until cutover (recommended) | S-01 report, then owner | S-02 (and the tag) |

Answer (owner, 2026-10-16): option B. step-05-health-check-order is not merged into `v2`; its fix (6ca4c4f) stays on
`main`, and I-14 now says to port it with the scaffold. fix-empty-field-validation is abandoned and deleted (its work was
never committed); the worktree branch claude/project-v2-review-test-bf4e34 is removed. No V2 hotfix. `v2` was tagged
`v2-final` at 4b243bb and then merged into `main` by PR #19 (merge commit), which replaces "`main` untouched until S-35"
in D-04; `v3` was created from `v2-final` and set as the default branch.

## [I-02 CLOSED] 2026-10-16 — Decision bundle and naming: accepted

Row at closing:
| I-02 | question | H | Accept as a bundle the decisions marked "decide at S-02" (default: accepted unless you object to a specific ID). Yours to judge directly: D-29 (no new UI before the model decision; depends on I-16), D-24 (install Python 3.14 now; Node later at S-25), D-11 (doc layout), D-26 (deployment decided later with IT); the naming and prompt opener in §0 | owner, before S-02 | S-02 |

Answer (owner, 2026-10-16, explicit): every decision marked "decide at S-02" is accepted as a bundle (D-11 to D-20, D-23
to D-27 and D-29), and so is the naming in CLAUDE_V3 §0. The planning additions of D-03 and D-05 name no I-row and are
accepted with this answer (CLAUDE_V3 §5 preamble); the planning addition of D-02 names I-06 and stays Proposed until then.

## [I-16 CLOSED] 2026-10-16 — Dean demo: none until the project is finished

Row at closing:
| I-16 | question | M | Dean demo: when, what it must show, on which machine | owner, before I-02 | D-29 |

Answer (owner, 2026-10-16): no dean or library demo until the project is finished. D-29 applies without an exception;
its revisit trigger (the owner needs an earlier demo) has not fired.

## [DOC r2] 2026-10-16 — S-02 reconciliation: docs copied into the repo; S-01 Done; I-01, I-02 and I-16 answered

- Copied in S-02: CLAUDE.md, CLAUDE_V3.md and this file from the r1 drafts with `cp` (SHA-256 equal to the drafts); the
  V1 spec renamed to CLAUDE_V1.md by `git mv` without content change; a 3-line frozen banner added to CLAUDE_V2.md.
- IDs changed: R-10 (exception for the real content already in V2's tests and data; owner, 2026-10-16); D-03, D-04 and
  D-05 (planning clauses settled); D-11 to D-20, D-23 to D-27 and D-29 (states); S-01 ("Why now" corrected in place
  before it became Done: `main` held six V2 PRs, #1–#6, not two; STATUS written); S-02 (state; STATUS written); I-14 and I-19
  (updated); I-36, I-37 and I-38 (added); CLAUDE_V3 §0 (naming accepted) and §7 (owner queue).
- State changes:
  - S-01 Planned → Done (Merged: n/a, tag v2-final at 4b243bb); S-02 Planned → In progress → In review;
    header Now S-02 (In review), Next S-04.
  - D-11, D-12, D-13, D-14, D-15, D-16, D-17, D-18, D-19, D-20, D-23, D-24, D-25, D-26, D-27, D-29 Proposed → Accepted
    (explicit, 2026-10-16; I-02). Ledger row OD-20 is settled with D-18 and D-19.
  - D-03 and D-05 planning additions Proposed → Accepted (with I-02, 2026-10-16; confirmed by the owner, 2026-10-16).
    D-04 branch clause decided (I-01,
    2026-10-16): `v2` merged into `main` by PR #19 after the tag, replacing "`main` untouched until S-35".
  - I-01, I-02 and I-16 closed (entries above).
- Ledger rows settled by the owner's actions: K-205 and NQ-14 (tag `v2-final` on 4b243bb; default branch `v3`).
- Extended on 2026-10-17 in the same session: S-02 AC-5 completed and the owner's decisions of 2026-10-16 recorded.
- Outside the repo (S-02 AC-5, approved by the owner, 2026-10-16): the auto-memory folder of the repo's old Desktop path
  (MEMORY.md and four V2-only notes on qwen2.5vl and Ollama, the V2 Step 7 baseline, the RunPod GPU server and the V2
  review) was deleted on 2026-10-17; their facts are in [V2 FINAL STATE] and ledger L.4. The memory folder of the current
  path was empty. The owner's untracked `.claude/settings.local.json` was narrowed from `Bash(git remote *)` to
  `Bash(git remote show *)` and `Bash(git remote -v)` (owner, 2026-10-16; no I-row).
- Doc lint design beyond the spec (Open for proposal in S-02): step-type, issue-type and severity vocabularies and "Now is
  not an owner step" in item 3; tombstones exempt from the state and record checks; URL hosts matched exactly.
- Dismissed:
  - dismissed: S-02 above R-12 (about 673 changed lines outside the copies; the lint alone 466 lines, above R-31's about
    400) — accepted by the owner (2026-10-16): the spec defines what the lint checks; no split.
  - dismissed: the local `origin/HEAD` still points to `origin/main` after the default branch became `v3` — cosmetic
    (owner, 2026-10-16).
  - dismissed: deleting the old session transcripts under the old Desktop path — the owner leaves them alone (2026-10-16).
  - dismissed: CLAUDE_V3.md is about 90 bytes under its 115 KB warning — the compaction pass (CLAUDE.md §5 item 12)
    handles the warning by design.
  - dismissed: the AC-4 subagent's note that the deny rules need a restart — `git commit --dry-run -m test` was refused
    in the same session.
  - dismissed: the AC-4 subagent's note that the drafts sat inside the repo — a deviation the owner allowed; v3-drafts/
    was deleted before AC-1.
  - dismissed: the AC-4 answer named only D-03, D-04 and D-27 as rows without a revisit trigger (D-07, D-08 and D-10
    have none either) — harmless; the register itself is correct.
  - dismissed: this session started with the V1 CLAUDE.md in context — the next session loads r2 automatically.

## [S-36 FINDINGS] 2026-10-19 — Spec round: provider impact map, decision structure, verified facts

Written by Claude Code in the S-36 spec round (r3) on v3-step-36-claude-provider. Non-binding until the S-36 build round
applies it (CLAUDE_V3 §9 S-36 cites it as the default plan, R-02). Labels: A = impact rows, B = new decision rows,
N = new issue rows, F = facts, P = pages; real D and I numbers are assigned in the build round (next free: D 30, I 39).

### Part A — Impact map (every provider-dependent statement in CLAUDE.md and CLAUDE_V3.md)

| # | Location | Says now (short) | Proposed change | Source |
|---|---|---|---|---|
| A01 | CLAUDE.md R-11 | "the OpenAI API key exists only in the backend environment (an untracked backend/.env or the OS keyring)" | "the Anthropic API key exists only in the backend environment: an untracked backend/.env or the OS keyring, loaded by the app at runtime. It is never exported in a shell profile or a terminal session: Claude Code would use an `ANTHROPIC_API_KEY` from its environment instead of the owner's subscription once approved, and the plan's API credits do not cover Claude Code." Rest unchanged; tag adds "owner, 2026-10-19" | owner (prompt point 2); F18, F21 |
| A02 | CLAUDE.md R-14 | "(photos are sent to OpenAI)" | "(photos are sent to Anthropic for Claude to read)" | B1; D-05 |
| A03 | CLAUDE.md R-19 | "retried only as the retry policy allows (D-17)" | cite B5 | B5 |
| A04 | CLAUDE.md R-24 | "One adapter module owns every OpenAI call ... checks status, incomplete reason, refusal and error" | "One adapter module owns every Anthropic API call and is the only code that imports the `anthropic` SDK. Results are read only from the parsed structured output, after the HTTP status, error type and `stop_reason` (end_turn, max_tokens, refusal) are checked (CLAUDE_V3 §4.5)." | B3; F5, F15 |
| A05 | CLAUDE.md R-25 | "the frontend never calls OpenAI" | "the frontend never calls the model provider" | B1 |
| A06 | CLAUDE.md R-32 | "async code calls OpenAI only through the async client" | "async code calls the Anthropic API only through `AsyncAnthropic`" | F13 |
| A07 | CLAUDE.md §4 live/stub row | "Whether the real OpenAI API was called" | "Whether the real Anthropic API was called" | B1 |
| A08 | §1.5 | "A second model provider or fallback routing [D-02 trigger]" | "[B1 trigger]"; add: Anthropic's server-side refusal `fallbacks` count as fallback routing (off, B1) | B1; F15 |
| A09 | §1.5 | "OpenAI Batch, Flex, background mode, fine-tuning, file search" | "the Message Batches API (half price, but an eval-only path is barred by R-22), the Files API, server tools, Managed Agents, fast mode" | F1 |
| A10 | §1.5 Never | "the OpenAI Evals platform ..., reusable prompts and Agent Builder ..." | drop the three OpenAI items (moot under B1); keep the rest | B1 |
| A11 | §3.1 adjudication | "where all candidates and V2 agree with each other" | "where the three acceptance runs and V2 agree with each other" | B2 |
| A12 | §3.3 | "candidates are compared on the same subsets" | "the configuration is scored on the same subsets" | B2 |
| A13 | §3.4 opener | "the numbers, the tie-break and the pre-registration checklist" | drop "the tie-break" | B2 |
| A14 | §3.4 prompts frozen | "Prompts v1 and schemas v1 ... frozen in S-14" | add "with the configuration: model, effort, thinking mode, image settings" | B2 |
| A15 | §3.4 Screen | the Luna/Sol screen | delete | B2 |
| A16 | §3.4 Confirm | "3 new runs of each selected configuration ... interleaved" | "Acceptance: 3 runs of the one configuration, each in a randomised item order (seed recorded)" | B2 |
| A17 | §3.4 Accounting | OpenAI outcome classes, codes and the dashboard check | model-attributable: schema_invalid, empty, truncated (`max_tokens`), refused, suspect, an image rejection; infrastructure (reported, item-run repeated once): timeout, unreachable, 500, 504, 529, a 429 with `retry-after`; abort, nothing scored: 400 (the spend-limit and credit-balance messages included), 401, 402, 403, 404, 413, a 429 without `retry-after`. Pre-run Console check: credit balance and workspace spend-limit headroom ≥ 2 × the run's expected cost; the run ends before the credit's expiry date; the key expires in more than 14 days | F10, F11, F18–F20; N1 |
| A18 | §3.4 Gates | "45 item-runs per model" | "per configuration"; G-C stays $0.15 per item and I-06 confirms it knowing the Opus estimate of A21 | B2; I-06 |
| A19 | §3.4 Selection | selection, noise margin, tie-break | "pass → the configuration is accepted (decision record); fail → S-16 (levers, then the Opus escalation, same gates); a prompt-text cause returns once to S-14; then the exit path (B1). The bar is never lowered silently." Keep a noise margin for the holdout and the canary (proposal): max(2 × standard error of the per-item run-to-run differences, 5% of the mean burden) | B1, B2 |
| A20 | §3.4 components; holdout | "Different models per component ..."; "scored once with each selected configuration" | "only under exit (b) or an owner allowance (I-06)"; "with the accepted configuration" | B1, B2 |
| A21 | §3.4 expected cost | "by OpenAI's prices ... about $7 ... $9 ... budget $15" | Expected, unverified token use (about 11k input and 1.5k output per metadata call; 6k input and 3k output per abstract page): claude-sonnet-5-5 about $0.09 per item and $1.3 per 15-item run; claude-opus-5-5 about $0.17 per item; S-04 about $0.6 (+$1.2 if escalated); S-14 at most 4 runs about $5; S-15 3 runs plus the holdout about $5; S-16 with the escalation $10–15; P0 and P1 about $11 without S-16, about $25 with it, inside the $100 monthly credit | F1, F4, F18 |
| A22 | §3.6 drift canary | "after any OpenAI changelog or deprecation entry" | "after any Anthropic deprecation or release-notes entry for the model in use (weights pinned; router, safety classifiers and sampling can change)" | F2, F3 |
| A23 | §4.1 | "The OpenAI Responses API is the only external service" | "The Anthropic Messages API (api.anthropic.com) is the only external service" | B3; F23 |
| A24 | §4.3 provider row | "one OpenAI call → typed outcome" | "one Messages API call → typed outcome" | B3 |
| A25 | §4.4 step 4 | "cover 2048 px†, title page 2048 px†, abstract page 3072 px†. Assert ceil(w/32) × ceil(h/32) ≤ 30,000 (OpenAI rejects ...)" | "Crop to the page† (deterministic edge detection with a margin; the uncropped image when unsure; default set by measurement in S-14), then resize, never enlarging, so that the long edge ≤ 2576 px and ⌈w/28⌉ × ⌈h/28⌉ ≤ 4,784 (Claude's high-resolution tier); per-slot targets† at or below the cap; assert both. The raw photos (up to 8064 px) exceed the API's 8000 px maximum and are never sent unresized; JPEG ≤ 10 MB" | B4; F4 |
| A26 | §4.4 calls and schemas | text labels before images; MetadataV1 all required, string or null | keep; add: images first, each after its text label, the instruction after the images; MetadataV1's 8 nullable fields are 8 union-typed parameters (limit 16), none optional (limit 24); no numeric or length constraints; no field that asks for reasoning | F4, F5, F15 |
| A27 | §4.4 prompts | "Never carried: `/no_think`, ..." | add "an assistant prefill (400)" | F6 |
| A28 | §4.5 (whole) | Responses API contract: `responses.parse`, `reasoning.effort`, `store=false`, `service_tier="default"`, caching explicit mode, `detail="original"`, `max_output_tokens` 25,000, `text.verbosity`, `X-Client-Request-Id`, `output_parsed`, `OPENAI_PROXY_URL` | Messages API contract (B3): `AsyncAnthropic` `messages.parse` with the Pydantic model as `output_format`, through `with_raw_response` (request id and headers before parsing); exact model id from settings; explicit `output_config.effort` and `thinking` (Sonnet: adaptive or `between_tools` as measured; Opus: adaptive only); explicit `max_tokens`, which includes thinking: 16,000 during evaluation (non-streaming ceiling about 21,333, F8), then about 2 × measured p99; never temperature, top_p, top_k (removed in SDK 1.x), a prefill, tools or tool_choice; no `cache_control`, confirmed by `cache_creation_input_tokens == 0` and `cache_read_input_tokens == 0` in the live smoke; `service_tier: "standard_only"`; `inference_geo: "global"` explicit; no `fallbacks`; base64 JPEG image blocks with `transformations: {"oversized_image": "error"}`; log `request-id`, `anthropic-workspace-id`, `usage.service_tier`, `usage.inference_geo`; read `parsed_output` only when `stop_reason == "end_turn"` (max_tokens → truncated; refusal → refused with `stop_details.category`; a parse failure → schema_invalid); error bodies redacted; client `max_retries=0`, explicit timeouts, explicit key and base URL from settings so that no SDK environment default applies (which variables the SDK reads: S-10 verifies), optional proxy through `DefaultAsyncHttpxClient(proxy=...)`; TLS trust source verified in S-10 | B3; F4–F10, F13–F16 |
| A29 | §4.6 outcomes | "ok, incomplete_tokens, filtered, refused, schema_invalid, empty, provider_error (kind from HTTP status and `error.code`), ..." | "ok, truncated, refused, schema_invalid, empty, provider_error (kind from HTTP status and `error.type`), timeout, unreachable, cancelled" | F10, F15 |
| A30 | §4.6 retries | OpenAI classes (`server_is_overloaded`, `slow_down`, billing codes); "OpenAI documents no idempotency keys" | B5's lists; mappings: a second 504 or timeout → PROVIDER_TIMEOUT; 529 → PROVIDER_OVERLOADED; 500 → PROVIDER_SERVER_ERROR; a 429 with `retry-after` → PROVIDER_RATE_LIMITED; 402, the two budget 400s, the credit-balance message and the spend-cap 429 → PROVIDER_QUOTA_EXHAUSTED (message prefixes and `error_code` matched in one classifier with recorded fixtures); "no idempotency key was found for the Messages API (F12)" | B5; F10–F12 |
| A31 | §4.6 cost guards | "a hard monthly limit on the OpenAI project (S-03)" | "the dev workspace's monthly spend limit (S-03; the default workspace cannot take one) and the plan credit itself (requests stop at zero; nothing is charged to the plan)" | F18, F19 |
| A32 | §4.7 cancel | "tokens already generated may still be billed" | keep; mark unverified for Anthropic | — |
| A33 | §4.8 `provider_calls` | "effort, verbosity, detail, max_output_tokens, ... incomplete reason, provider request id, service tier" | "effort, thinking mode, max_tokens, crop and image sizes, stop_reason and refusal category, `request-id`, `anthropic-workspace-id`, service tier and inference geo returned, input, output (thinking included), cache-creation and cache-read tokens" | F7, F10, F14, F16 |
| A34 | §4.10 secrets | "`OPENAI_API_KEY` ...; a project key with an expiry date (`OPENAI_KEY_EXPIRES` ...)" | "`PROVIDER_API_KEY`† (proposed; never the SDK's default name) from backend/.env or the OS keyring, passed explicitly to the client, never exported (R-11); a key scoped to the dev workspace with an expiry set at creation (custom duration, proposed 90 days; fixed afterwards); `PROVIDER_KEY_EXPIRES` holds its date (countdown in the health view)" | F20, F21 |
| A35 | §4.10 provider data | "`store=false` ... OpenAI's abuse-monitoring logs ... 30 days ... no Saudi data-residency region" | "Anthropic does not train on API inputs and outputs by default and deletes them within 30 days; content flagged by its trust-and-safety systems may be kept up to 2 years (scores up to 7), or longer where law requires; zero data retention needs a sales agreement. `inference_geo` offers only global (default, any geography) and us: requests are processed outside Saudi Arabia. Both facts go into the UI notice (I-09) and the IT fact sheet" | F16, F17 |
| A36 | §4.12 component outcomes | OUTPUT_FILTERED; quota codes | drop OUTPUT_FILTERED (no separate class; a refusal carries a category); PROVIDER_QUOTA_EXHAUSTED covers 402, the budget 400s, the credit-balance message and the spend-cap 429 | F10, F11, F15 |
| A37 | §4.14 unit | classifier "(completed, incomplete, refusal, failed, commentary phase)" | "(end_turn, max_tokens, refusal with stop_details, a thinking block before the text, parse failure, empty)" | F7, F15 |
| A38 | §4.14 integration | "the OpenAI client injected through an httpx2 mock transport" | "the `AsyncAnthropic` client injected through an httpx2 mock transport" | F13 |
| A39 | §4.14 browser E2E | "`OPENAI_BASE_URL` pointing to a local fake provider" | "`PROVIDER_BASE_URL`† passed to the client" | A34 |
| A40 | §4.14 live smoke | "both models, ... `detail="original"` accepted, `store=false`, verbosity accepted, cache writes zero, service tier returned" | "key and workspace id; the configured model and one claude-opus-5-5 call; structured output with images; an oversized synthetic image rejected under `oversized_image: "error"`; effort and thinking settings accepted; cache-creation and cache-read tokens 0; service tier and inference geo returned; one real metadata call and one abstract call" | F4, F9, F14, F16 |
| A41 | §4.14 fault injection | 429 slow_down, 429 billing codes, 503 with Retry-After, incomplete, content filter, commentary phase | 429 with `retry-after` then success; the spend-cap 429 without `retry-after`; 402; the two budget 400s and the credit-balance message; 529 then success; 500 twice; 504; stop_reason max_tokens; a refusal with a category; a thinking-only response; the rest unchanged | F10, F11, F15 |
| A42 | §4.15 backend | "openai 3.28.0 (httpx2; OS trust store)"; header "(verified 2026-10-10 ...)" | "anthropic 1.15.0 (httpx2; Python ≥ 3.10, 3.14 listed; 2026-10-15)"; header adds "provider rows re-verified 2026-10-19" | F13 |
| A43 | §4.15 Models | gpt-6-luna, gpt-6.1-sol, prices, "GA or preview is checked in S-04" | claude-sonnet-5-5 default ($2 / $2.50 / $0.10 / $10 per 1M: input / 5-min cache write / cache hit / output); claude-opus-5-5 escalation ($4 / $5 / $0.20 / $20; thinking always on); claude-haiku-5-5 not a candidate ($0.10 / $0.125 / $0.01 / $0.50 up to 100k-token prompts); claude-fable-5-1 exit (b) only ($10 / $12.50 / $0.25 / $50); pinned snapshots; ≥ 60 days' notice; earliest retirements 2027-09-01 to 2027-10-07; all Active; prices re-read before every measure step (A.3) | F1–F3 |
| A44 | §4.16 | table row "OpenAI key"; "campus egress to api.openai.com" | "Anthropic API key"; "api.anthropic.com" | F23 |
| A45 | §5 D-02, D-06, D-12, D-15, D-16, D-17 | Accepted | state → Superseded (by B1–B5, numbered) | part B |
| A46 | §5 D-05 | "Sending thesis photos to OpenAI is acceptable" | "Sending thesis photos to the model provider (OpenAI; Anthropic from 2026-10-19, owner) is acceptable" | decision e |
| A47 | §5 D-10 | "then measure Luna vs Sol" | "then measure (S-04, S-15)" | B2 |
| A48 | §5 D-13 trigger | "An optional single-call arm in S-16 shows lower edit burden" | owner chooses: keep the arm as an optional S-16 lever, or "a measured need for cross-page context" (recommended: decision d lists the S-16 levers without it) | decision d |
| A49 | §5 D-18 Rejected | "OpenAI background mode (shelved)" | "provider background or batch modes (shelved; R-22)" | B1 |
| A50 | §5 D-24 trigger | "fastapi and openai support Python 3.15" | "fastapi and anthropic support Python 3.15" | F13 |
| A51 | §5 lock-in table | "D-02 one provider"; "D-06 GPT-6 models ... OpenAI changelog" | B1 row (add: the dev budget is the owner's plan credit, N1, N2); B2 row "weights pinned per id, serving can change; retirement with ≥ 60 days' notice \| deprecations page; canary; correction rates" | F2, F3, F18 |
| A52 | §6 S-03 row | "OpenAI account, dev project, key and limits" | "Claude Console: plan credit, dev workspace, key and limits" | decision f |
| A53 | §6 S-15 row | "Measure Luna vs Sol; model decision record" | "Acceptance run of the chosen configuration; decision record" | decision d |
| A54 | §6 S-16 row | "(only if no model passes)" | "(only if the configuration fails)" | decision d |
| A55 | §6 P0 exit | "dev project with a hard limit" | "plan credit linked; dev workspace with a spend limit" | decision f |
| A56 | §6 P1 exit | "the model decision record accepted under the pre-registered rule" | "the configuration's acceptance record under the pre-registered rule" | decision d |
| A57 | §6 outline S-09 | "every eval photo normalizes under the patch limit" | "within Claude's image limits (2576 px, 4,784 visual tokens)" | B4 |
| A58 | §6 outline S-10 | "one live call per model" | "one live call with the configured model" | B2 |
| A59 | §6 outline S-11 | "live smoke on both models" | "live smoke on claude-sonnet-5-5 plus one claude-opus-5-5 call (the escalation needs no code change)" | B2 |
| A60 | §6 outline S-14 | "with Luna at effort low and one Sol check of the final version" | "with claude-sonnet-5-5 starting at effort low; effort and thinking mode set by the iterations; ends by freezing prompts v1, schemas v1 and the configuration" | decision c |
| A61 | §6 outline S-15 | "the §3.4 protocol ...; decision record with gates and selection numbers" | "the §3.4 acceptance protocol: 3 runs of the configuration; adjudication → ds@v2.1; decision record with the gate numbers" | decision d |
| A62 | §6 outline S-16 | "abstract long edge 3072/4096 × verbosity × effort, optional single-call arm" | "tight page crop, two-half tiling of dense abstract pages (both halves in the page's one call, D-13), effort; then the claude-opus-5-5 escalation; same gates" | decision d |
| A63 | §7 I-03 | OpenAI account, projects, hard limits, budget $15 | "Anthropic account: development on the owner's Max 5x plan credit ($100 a month, linked Console organization); who owns and pays for production (pilot vs production; likely a university-owned Console organization); dev and prod workspaces with monthly spend limits (proposed $25 dev); alert recipient (kept outside the repo); key lifetime (proposed 90 days)" | F18–F20 |
| A64 | §7 I-06 | "...the within-margin tie-break and cost cap; the exit path if no model passes (D-02)..." | "the abstract bar and the 2-point margin; gate numbers and noise floor; G-C knowing the Opus estimate; which exit path (a)–(d) applies (B1); whether metadata and abstract may use different models" | B1, B2 |
| A65 | §7 I-09 | "photos sent to OpenAI; abuse-log retention as in §4.10" | "photos sent to Anthropic; retention as in §4.10" | F17 |
| A66 | §7 I-22 | "OpenAI's abstract transcription ... GPT-6.x ... Sol only" | "Claude's abstract transcription falls below the V2 bar (dropped or rewritten lines); the only public number is third-party (F22: Opus 5.5, 10 real scans, one run); none for Sonnet 5.5 \| S-04, the S-15 gates, the Opus escalation, then the exit path" | F22 |
| A67 | §7 I-27 | "api.openai.com" | "api.anthropic.com" | F23 |
| A68 | §7 I-28 | "(it happened to gpt-6-luna on 2026-09-25)" | "Behaviour changes under the same id through serving changes (weights pinned; router, safety classifiers and sampling can change), or a retirement forces a change (≥ 60 days' notice)" | F2, F3 |
| A69 | §7 I-32 | "personal account" | add "the API credit belongs to the owner's personal plan (N2)" | F18 |
| N1 | §7 new row (risk, M) | — | "The dev budget is the owner's plan credit: $100 per billing cycle, expiring at the cycle's end with no rollover, while Console spend caps reset on the 1st; a paid run that crosses the expiry or the limit stops mid-run (requests stop; nothing is charged) \| plan runs inside one cycle; the §3.4 pre-run check reads the expiry date \| —" | F18 |
| N2 | §7 new row (risk, H) | — | "The API credit is tied to the owner's personal Max plan and one linked Console organization (changed only through support): if the plan lapses or the owner leaves, new credits stop; it cannot fund production or a university deployment \| I-03 names a production payer and organization before S-34; switching is a new key plus a live smoke, no code change \| S-34" | F18 |
| A70 | §8 Attempt | "one HTTP call to OpenAI" | "one HTTP call to the Anthropic API" | B1 |
| A71 | §8 Fingerprint | "effort, verbosity, detail, ... max_output_tokens" | "effort, thinking mode, crop, ... max_tokens, ... service tier, inference geo" | B3 |
| A72 | §8 Luna, Sol, Effort, Detail, Patch | OpenAI terms | "Sonnet, Opus, Haiku, Fable: the four ids of §4.15. Effort: `output_config.effort`. Thinking mode: the `thinking` setting (adaptive; Sonnet's `between_tools`). Visual tokens: ⌈w/28⌉ × ⌈h/28⌉ per image. Escalation: Opus in place of Sonnet (B2). Acceptance run (S-15)" | F4, F7 |
| A73 | §9 S-03 | OpenAI Platform checklist | the Console checklist S03-1 to S03-4 below | decision f |
| A74 | §9 S-04 | Luna and Sol, `detail`, verbosity, cache writes | Goal: "whether claude-sonnet-5-5 can transcribe ..."; Why now cites F22; claude-sonnet-5-5 at effort low, two runs; claude-opus-5-5 (two runs) only if Sonnet misses the go bar; images per §4.4 under Claude's limits; the §4.5 contract with `max_tokens` 16,000; AC-2 live facts: structured output with images, `oversized_image: "error"` accepted, `response.model`, `usage.service_tier` and `inference_geo`, cache tokens 0, input tokens per image size, the exact codes of any 4xx, the status of a credit-exhausted reply if one occurs; budget under $2, stop at $3; verdicts for Sonnet, and for Opus if run | decisions c, d; F1, F4–F10 |
| A75 | §9 S-06 item 1 | "open https://api.openai.com/v1/models" and the curl line | the same check against api.anthropic.com/v1/models (a JSON error means reachable); if item 1 was already done against api.openai.com, repeat it | F23 |
| A76 | §9 S-06 item 3 | "processed by OpenAI outside Saudi Arabia, `store=false`, abuse-monitoring retention ..." | "processed by Anthropic outside Saudi Arabia; deleted within 30 days (flagged content up to 2 years); not used for training by default" | F16, F17 |
| A77 | A.3 | "the price table re-read from OpenAI's pricing page"; "the owner's dashboard check" | "Anthropic's pricing page"; "the owner's Console check: credit balance and expiry, workspace spend-limit headroom, key expiry" | F1, F18 |
| A78 | §9 S-02 lint item 6 (Done) | "... and api.openai.com" | unchanged (Done text; CLAUDE.md §5 item 7); the new rule lives in the S-36 spec and the lint | — |
| A79 | §4.9 "detail" (error envelope; record detail) | not provider-related | unchanged; an AC-2 grep hit with this reason | — |
| A80 | HISTORY ledger | class RE-VALIDATE "(re-measure with OpenAI)"; homes D-02, D-06, D-12, D-15, D-16, D-17; rows MF-19, MF-39, MF-40, MF-43, MF-52, PM-07, OD-13, OD-30, NQ-02, K-44, K-46, K-196, NC-24 | append-only: a `[DOC rN]` note says these homes resolve through B1–B5, RE-VALIDATE means re-measure with Claude, and MF-39 and MF-40 now mean Console workspaces and keys (S-03) | CLAUDE.md §5 item 6 |
| A81 | tools/check_docs.py | `ALWAYS_ALLOWED_HOSTS = {"api.openai.com"}`; reads only `[DOC r1]`'s domains line; docstring cites S-02 | add api.anthropic.com; read the "Documentation domains" line of every `[DOC rN]` entry; the missing-line warning names all entries; docstring "item 6 as amended in S-36" | S-36 spec |

Proposed S-03 checklist (owner, in the browser; decision f):

| # | Item |
|---|---|
| S03-1 | Link the Max 5x plan's monthly API credit to one Console organization: claude.ai → Settings → Billing → API credits → choose or create the organization → accept the program terms (needs 7 days on the plan; only support can change the link later, so pick the organization this project keeps). Check Console → Billing → Promotional credits shows $100 and its expiry date. Proposed: buy no credits and leave auto-reload off, so the used-up credit stops requests instead of charging (R-19). |
| S03-2 | A workspace for development and evaluation (not the default workspace: it cannot take a spend limit) with a monthly spend limit (proposed $25) and spend alerts to a mailbox you read, if the Console offers them (address kept outside the repo). |
| S03-3 | An API key scoped to that workspace with an expiration (custom duration, proposed 90 days; it cannot be changed later); note the expiry date for the key-expiry setting. Keep the key in a password manager until S-04 asks for it; never paste it into a chat, prompt, document, shell profile or terminal (R-11). |
| S03-4 | Later, before the pilot: a production payer with its own organization or workspace, key, limit and alerts (I-03, N2). Done when: the owner reports items 1–3 (organization linked, credit and expiry date, workspace name, spend limit, alert thresholds, key expiry date; never the key); Claude Code records them at its next doc edit. |

### Part B — Decision structure

Rule: a row whose choice changes is superseded by a new row with its own record; a row whose choice stands but names
OpenAI gets a wording edit listed in `[DOC rN]`. B1 and B2 are owner decisions (2026-10-19). B3–B5 are planning
proposals: the owner accepts them in the build prompt (then Accepted, explicit) or they stay Proposed (decide at S-10).

| B | Supersedes | Decision (draft) | Rejected (do not re-propose) | Revisit trigger |
|---|---|---|---|---|
| B1 | D-02 | Claude (Anthropic) is the only model provider, for metadata and abstract (owner). Planning addition (I-06): before S-15 the owner records which exit path applies if the configuration fails after S-16: (a) the abstract labelled a draft to proofread; (b) claude-opus-5-5 or claude-fable-5-1 for the abstract only, the owner accepting the cost explicitly; (c) metadata only, with manual abstract entry; (d) reopen the provider decision (OpenAI as the alternative). A failure of G-R, G-L or G-C alone is re-measured once first | A cross-provider comparison or a second provider, and a multi-model selection run (owner, 2026-10-19); Gemini (owner, 2026-10-10); PP-OCRv5 for the abstract; Surya OCR 2 (owner: never re-propose); server-side refusal fallbacks to another model (planning: a silent model switch breaks the measured configuration, R-21; owner confirms) | The configuration fails S-15 after S-16 and the owner picks (d); a retirement notice for the model in use; the plan credit ends (N2); the owner asks |
| B2 | D-06 | claude-sonnet-5-5 is the default; claude-opus-5-5 is the escalation, used only if Sonnet misses the S-04 go bar or the S-15 gates; claude-haiku-5-5 is not a candidate (a cost option to revisit if production cost matters); effort is set in S-14 by measured iterations, starting at low (owner). S-04 stays the cheap feasibility check (Sonnet; Opus only as escalation); S-15 becomes the acceptance run of the one configuration (3 runs, same gates; no screen, selection or tie-break); S-16 stays the bounded tuning round (tight page crop, two-half tiling of dense abstract pages, effort) with the escalation (owner). Planning addition: the thinking mode is measured with effort in S-14 | A multi-model selection run (owner, 2026-10-19); claude-haiku-5-5 as a candidate now (owner; revisit trigger below). Moot under B1, kept in D-06: the GPT-5 family, GPT-4o, gpt-6-astra | A retirement notice; a drift-canary alert; production cost matters (Haiku); a new Sonnet model id |
| B3 | D-12, D-16 | Every call uses the Messages API through the `anthropic` SDK (exact pin) with structured outputs (`messages.parse`, a versioned Pydantic model sent as `output_config.format`) under the request contract of CLAUDE_V3 §4.5 (row A28) | SDK and account defaults; JSON parsed from free text (NC-24); forced tool use or a prefill to obtain JSON (400, F6); the Message Batches API for evals (an eval-only path, R-22). Moot under B1, kept in D-12: Chat Completions | A new SDK major version; Anthropic changes structured outputs or the parameters a model accepts; zero data retention granted |
| B4 | D-15 | The backend normalizes and sizes every image per slot within Claude's documented limits (§4.4, row A25): decode by content (HEIC on the server), orient, strip metadata, crop to the page† (default by measurement), resize to a long edge ≤ 2576 px and ≤ 4,784 visual tokens, encode JPEG; each image block sets `oversized_image: "error"`, so the provider never downscales silently | Provider auto-sizing (Claude's silent downscale); one size for all slots; client-side processing | Anthropic changes the image limits or tiers; S-14 or S-16 measurements favour another size or crop |
| B5 | D-17 | Retry policy and deadlines (§4.6, row A30): SDK retries off; at most two attempts per call; the second only for timeout, unreachable, 500, 504, 529, a 429 with `retry-after` ≤ 20 s, schema_invalid and empty; never for 400 (the spend-limit and credit-balance messages included), 401, 402, 403, 404, 409, 413, a 429 without `retry-after` (tier spend cap), refusals, truncation or anything unlisted; deadlines from measured p95 | SDK default retries (2 automatic retries, 10-minute timeout); no retries at all (NC-05) | A measured transient failure rate above 2% |

Wording edits (no new record; listed in `[DOC rN]`): D-05 (A46), D-10 (A47), D-13 (A48, owner chooses), D-18 (A49),
D-24 (A50); lock-in table (A51). D-25: the row stays; the screen, selection and tie-break of its record no longer apply (B2).

### Part C — Verified external facts (retrieved 2026-10-19)

Pages (official unless marked):
- P1 pricing: https://platform.claude.com/docs/en/about-claude/pricing.md
- P2 model IDs: https://platform.claude.com/docs/en/about-claude/models/model-ids-and-versions.md
- P3 deprecations: https://platform.claude.com/docs/en/about-claude/model-deprecations.md
- P4 vision: https://platform.claude.com/docs/en/build-with-claude/vision.md
- P5 structured outputs: https://platform.claude.com/docs/en/build-with-claude/structured-outputs.md
- P6 errors: https://platform.claude.com/docs/en/api/errors.md
- P7 rate and spend limits: https://platform.claude.com/docs/en/api/rate-limits.md
- P8 plan credits: https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers.md
- P9 commercial retention (updated 2026-07-01): https://privacy.claude.com/en/articles/7996866-how-long-do-you-store-my-organization-s-data
- P10 API retention: https://platform.claude.com/docs/en/manage-claude/api-and-data-retention.md
- P11 Claude Code authentication: https://code.claude.com/docs/en/authentication
- P12 SDK package: https://pypi.org/pypi/anthropic/json ; source: https://github.com/anthropics/anthropic-sdk-python
- P13 read by a fact-checking subagent (WebFetch summaries, not re-read in full): thinking.md, effort.md,
  prompt-caching.md, service-tiers.md, refusals-and-fallback.md, data-residency.md, manage-claude/authentication.md,
  workspaces.md (all under https://platform.claude.com/docs/en/), the training article
  https://privacy.claude.com/en/articles/7996868-is-my-data-used-for-model-training and https://www.anthropic.com/legal/aup
- P14 third party, cited by name: the "arabic-ocr-bench" repository on GitHub, results/2026-10-07-openrouter/summary.md

| F | Fact | Pages | Status |
|---|---|---|---|
| F1 | Per 1M tokens (input / 5-min cache write / cache hit / output): claude-sonnet-5-5 $2 / $2.50 / $0.10 / $10; claude-opus-5-5 $4 / $5 / $0.20 / $20; claude-haiku-5-5 $0.10 / $0.125 / $0.01 / $0.50 for prompts up to 100,000 tokens ($0.50 / $0.625 / $0.05 / $2.50 above); claude-fable-5-1 $10 / $12.50 / $0.25 / $50. Batch API half price. `inference_geo: "us"` × 1.1; "global" (default) standard. Images cost their visual tokens at the input price | P1, P4 | verified |
| F2 | "Each Claude model ID identifies a pinned version of the model"; "Anthropic does not update the weights or configuration of an existing model ID"; "the serving infrastructure around the model can change over time" (request router, safety classifiers, sampling logic) | P2 | verified |
| F3 | At least 60 days' notice before retirement of publicly released models; all four Active; tentative retirement not sooner than: claude-fable-5-1 2027-09-01, claude-opus-5-5 2027-09-22, claude-sonnet-5-5 2027-09-28, claude-haiku-5-5 2027-10-07 (Anthropic-operated platforms) | P3 | verified |
| F4 | JPEG, PNG, GIF and WebP only; 10 MB per image (base64, Claude API); 8000 × 8000 px maximum; 32 MB per Messages request; more than 20 images in a request lowers the per-image limit (2000 px); visual tokens ⌈w/28⌉ × ⌈h/28⌉; high-resolution tier ("Claude 4.7 and later models"): long edge 2576 px, 4,784 visual tokens; larger images "are downscaled before processing" unless the image block's `transformations` field sets `"oversized_image": "error"`; Claude reads no image metadata; images before text work best; several images each after a text label ("Image 1:") | P4 | verified (the exact nesting of `transformations` comes from the vision-coordinates page via the subagent; the live smoke confirms it) |
| F5 | Structured outputs GA: `output_config.format` with `type: "json_schema"`; Python `client.messages.parse(..., output_format=<Pydantic model>)` returns `parsed_output`; per request at most 20 strict tools, 24 optional parameters and 16 union-typed parameters (e.g. `["string", "null"]`), else 400 "Schema is too complex for compilation"; numeric and length constraints and `additionalProperties` other than false unsupported; on `refusal` or `max_tokens` the output may not match the schema; the first use of a schema compiles a grammar (extra latency; cached 24 h from last use); supported on claude-sonnet-5-5, claude-opus-5-5, claude-haiku-5-5 | P5 | verified |
| F6 | A non-default `temperature`, `top_p` or `top_k` returns 400 on Claude 4.7 and later; the Python SDK 1.x removes the three (TypeError); an assistant prefill returns 400 on Claude 4.6 and later; forced `tool_choice` (`any`, `tool`) returns 400 on Opus 5.5, Sonnet 5.5 and Fable 5.1 (not Haiku 5.5) | P3, P6 | verified |
| F7 | Omitting `thinking` runs adaptive thinking; Opus 5.5 cannot disable it (400); Sonnet 5.5's lowest setting is `thinking: {"type": "between_tools"}` ("The model does not think before responding"), 400 at effort xhigh or max, and effort cannot change mid-conversation with it; Haiku 5.5 accepts `{"type": "disabled"}` under the same limits; thinking is billed as output and counts toward `max_tokens`; thinking text is omitted by default; `output_config.effort` low to max; default effort Opus 5.5 medium, Sonnet 5.5 high, Haiku 5.5 medium | P6, P13 | verified (billing and defaults: subagent) |
| F8 | The Python SDK raises ValueError ("Streaming is required for operations that may take longer than 10 minutes") when 3600 × max_tokens / 128,000 > 600 s, so a non-streaming `max_tokens` above about 21,333 fails before sending | P12 (`_base_client.py`), P6 | verified (the threshold is derived from the formula; the number is not printed) |
| F9 | Caching is enabled by top-level automatic `cache_control` or explicit breakpoints; "if both [cache fields] are 0, the prompt was not cached"; minimum cacheable prompt 512 tokens on the 5.5 models | P13 | verified (subagent); "nothing is cached without `cache_control`" is an inference that the live smoke confirms |
| F10 | 400 invalid_request_error, also when a spend limit you set is reached ("You have reached your specified API usage limits", or "... workspace API usage limits"); 401 authentication_error (malformed, revoked or expired key); 402 billing_error; 403 permission_error; 404 not_found_error; 409 conflict_error (resource state; "Resolve the conflict, then retry"); 413 request_too_large (returned before the API); 429 rate_limit_error: a rate limit, with `retry-after` when present, or the tier's monthly spend cap, with no `retry-after` and `error.details.error_code` = `enforced_spend_limit_reached`, paused until 00:00 UTC on the 1st; 500 api_error; 504 timeout_error; 529 overloaded_error. Errors are JSON with `request_id`; every response carries `request-id`; `anthropic-workspace-id` names the workspace the key resolved to | P6, P7 | verified |
| F11 | An exhausted balance returns "Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrade or purchase credits." | P8 | message verified; HTTP status and error type not stated (unverified) |
| F12 | No idempotency key or client request-id header for the Messages API was found | P6, P13 | not found |
| F13 | `anthropic` 1.15.0, uploaded to PyPI 2026-10-15; Requires-Python ≥ 3.10; classifier Python 3.14; depends on `httpx2` (≥ 2.0, < 3) and pydantic; `AsyncAnthropic`; default timeout 10 minutes (connect 5 s); 2 automatic retries on connection errors, 408, 409, 429 and ≥ 500, honouring `retry-after`; `with_raw_response` for headers; `_request_id` | P12, P6 | verified; TLS trust source and custom CA not found |
| F14 | `service_tier` takes "auto" (default) or "standard_only"; Priority Tier is not supported on Opus 5.5, Sonnet 5.5 or Haiku 5.5 and is no longer sold; `usage.service_tier` reports the tier | P13 | verified (subagent) |
| F15 | A refusal is HTTP 200 with `stop_reason: "refusal"` and `stop_details` (category cyber, bio, frontier_llm, reasoning_extraction, general_harms or null; explanation); its tokens are billed; server-side `fallbacks` are opt-in per request (beta `server-side-fallback-2026-07-01`); Haiku 5.5 has none; a schema field that asks for reasoning can trigger reasoning_extraction refusals | P5, P13 | verified (fallbacks and categories: subagent) |
| F16 | `inference_geo` is only "global" (default; "may run in any available geography") or "us" (US-only, × 1.1); no other region; both share one rate-limit pool; a workspace geo can be set ("us" only) | P1, P7, P13 | verified |
| F17 | Not used for training by default ("By default, we will not use your inputs or outputs from our commercial products ... to train our models"); inputs and outputs deleted "within 30 days of receipt or generation", except: flagged by trust-and-safety systems → up to 2 years (classification scores up to 7 years); as required by law; agreed otherwise (zero data retention by sales agreement, per organization; not for Console or playground use). The vision FAQ says image uploads are "not stored beyond the duration of the API request"; the 30-day rule is the conservative wording for the UI and the IT fact sheet | P9, P10, P4, P13 | verified |
| F18 | Max 5x includes $100 a month; claimed on claude.ai Settings > Billing > API credits by linking one Console organization (roles: the Max subscriber; Console Owner, Admin or Billing), after 7 days on the plan; shown in Console Billing > Promotional credits with amount and expiry date; expires at the end of each billing cycle, no rollover; spent before purchased credits; with none left "API requests stop until your next monthly API credits arrive. Usage is never charged to your Claude plan."; covers the Claude API, Managed Agents, the Agent SDK and the playground, not Claude Code; one plan links to one organization, changeable only through support; every key and workspace in that organization shares the balance; spend caps reset on the 1st of the calendar month while credits follow the billing cycle; a cancelled or downgraded plan stops new credits and existing ones last until they expire; linked organizations move to at least the Start tier ($500 cap) | P8, P7 | verified |
| F19 | Custom spend and rate limits per workspace; "You can't set limits on the default Workspace"; a spend limit you set returns the 400 of F10; spend alerts exist (thresholds and recipients not verified) | P7, P13 | verified; alerts in part |
| F20 | API keys can be scoped to one workspace; the expiry is chosen at creation (presets 3 hours, 1, 7 or 30 days, a custom duration, or never) and cannot be changed; an expired key returns 401 authentication_error; creating a key needs a developer role, not admin | P6, P13 | verified (presets and roles: subagent) |
| F21 | Claude Code's credential order puts `ANTHROPIC_AUTH_TOKEN` and `ANTHROPIC_API_KEY` before the subscription login; "In interactive mode, you are prompted once to approve or decline the key, and your choice is remembered"; "In non-interactive mode (-p), the key is always used when present"; `unset ANTHROPIC_API_KEY` and `/status` restore and check; a Claude Code session against an organization holding only plan credits shows "Credit balance too low" | P11, P8 | verified |
| F22 | Third party (P14): small set of 10 real scans with human ground truth, 0 failures, called through OpenRouter at reasoning effort low with 16,384 output tokens: Claude Opus 5.5 CER 2.8%, WER 3.5%, word recall 97.7%, 11.8 s/page; GPT-6.1 Sol 4.3%, 10.4%, 91.0%, 17.7 s/page; raw CER 6.6% vs 6.5% (the gap appears under the "standard" normalization); one results folder (repeat count not stated); no Sonnet 5.5 or Haiku 5.5 | P14 | verified (third party, not Anthropic) |
| F23 | The API host is api.anthropic.com (every request example) | P4, P6 | verified |
| F24 | The Usage Policy has nothing specific on transcribing published text; its personal-data rules concern privacy violations and non-public data | P13 | verified (subagent) |
| F25 | Owner-reported: a colleague's tests found Claude reads Arabic text in images better | — | unverified (owner report) |

### Part D — Build-round size (R-12)

Estimate (changed lines = insertions + deletions): CLAUDE.md about 18; CLAUDE_V3.md about 465 (§3.4 about 65, §4.5
about 37, §4.6 about 40, §4.14 about 28, §5 about 33, §6 about 34, §7 about 18, S-03 about 27, S-04 about 60, S-06 about
16, the S-36 STATUS about 15, the rest about 90); HISTORY about 165 (five D records about 65, `[DOC rN]` about 40, the
rest notes); tools/check_docs.py about 15. Total about 660, plus the verbatim archival of S-01 at the kickoff (about
112 lines moved). Above R-12's about 600. Split option: S-36 keeps the rules, §5, §3, §4.4–§4.6, §4.15, §7, S-03, S-04,
A.3 and the lint (about 400); a new docs step before S-07 takes §1.5, §4.1, §4.3, §4.8, §4.10, §4.12, §4.14, §4.16, the
§6 outlines and exit criteria, §8 and S-06 (about 260). Cost of the split: S-36's goal and AC-2 hold only for what P0
uses, and the docs carry known OpenAI text between the two PRs (an R-06 stop for any session that reads it).

## [DOC r3] 2026-10-19 — S-36 spec round: S-02 Done; the owner switches the provider to Claude; S-36 added and specified

- Kickoff (CLAUDE.md §5 item 0): branch v3-step-36-claude-provider at origin/v3 (c6e5b73), clean, docs at r2.
  `git fetch`: S-02's PR #20 is merged into `v3` (merge commit c6e5b73, 2026-10-17, naming v3-step-02-bootstrap).
- State changes:
  - S-02 In review → Done (Merged: PR #20 · c6e5b73 · 2026-10-17).
  - S-36 added (Proposed, owner decision b) → Planned (spec written). Header: Now S-36 (Planned), Next S-04.
  - S-04 depends on S-36 as well (owner decision b): §6 row and the §9 header line.
- Archival (item 9): none; §9 holds two Done specs (S-01, S-02), the two most recent. Compaction (item 12): not
  triggered at this kickoff (CLAUDE_V3.md 114,966 bytes, under the 115 KB warning; the lint gave 0 warnings). The S-36
  spec takes the file over 115 KB, so the lint warns and the S-36 build kickoff compacts (S-01 first).
- S-36 row placement: # 36, last row of the index. The # equals the ID number on every row; renumbering would touch 33
  rows, and placing # 36 between # 2 and # 3 would break the index order. The Next rule is unaffected: S-36 is Now until
  it is Done, and S-04, the next by #, depends on it.
- Owner decisions (owner, 2026-10-19, explicit). D-02's revisit trigger "the owner asks" fired (R-08). The D-row and
  section changes they cause come in the S-36 build round (`[S-36 FINDINGS]`):
  - a. Claude (Anthropic) replaces OpenAI as the only model provider, for metadata and abstract. No OpenAI-vs-Claude
    comparison and no multi-model selection run (owner declined both). The owner's reasons: Claude reads Arabic text in
    images better (third-party evidence: `[S-36 FINDINGS]` F22; a colleague's tests: owner-reported, unverified), and
    the owner's Claude plan includes $100 of Claude API credit per month (F18).
  - b. New step S-36 (docs, P0, depends on S-02, branch v3-step-36-claude-provider); S-04 also depends on S-36.
  - c. Models: claude-sonnet-5-5 is the default; claude-opus-5-5 is the escalation, used only if Sonnet misses the S-04
    go bar or the S-15 gates; claude-haiku-5-5 is not a candidate (a cost option to revisit if production cost matters).
    Effort is set in S-14 by measured iterations (start: low).
  - d. Measurement stays, simplified: S-04 stays the cheap feasibility check on the library's own pages (Sonnet; Opus
    only as escalation); S-15 becomes the acceptance run of the one chosen configuration (3 runs, same gates; no screen,
    no selection, no tie-break); S-16 stays the bounded tuning round with Claude-specific levers (tight page crop,
    two-half tiling of dense abstract pages, effort) and the escalation.
  - e. D-05's basis (the names and abstracts are already public) applies to sending the photos to Anthropic.
  - f. S-03 becomes the Claude Console checklist (credit linked to the Console organization; a dev workspace with a
    monthly spend limit and alerts; a personal API key scoped to that workspace, with an expiry date). The owner reports
    its results before the build round.
  - g. Outside the docs: the untracked `.claude/settings.local.json` keeps only read-only `git symbolic-ref` forms (R-03).
- IDs changed: S-02 (state; STATUS Merged line), S-04 (Depends, in §6 and §9), S-36 (added; spec), CLAUDE_V3 §7 owner
  queue (S-03 before the S-36 build round). Added: `[S-36 FINDINGS]` (impact map, decision structure, facts, size).
- Outside the repo (decision g, 2026-10-19): `.claude/settings.local.json` (untracked; ignored globally): the allow rule
  `Bash(git symbolic-ref *)` was replaced by four exact rules, `Bash(git symbolic-ref HEAD)`,
  `Bash(git symbolic-ref --short HEAD)`, `Bash(git symbolic-ref refs/remotes/origin/HEAD)` and
  `Bash(git symbolic-ref --short refs/remotes/origin/HEAD)`; a rule without `*` matches one exact command, so the forms
  that set or delete a ref (a second argument, `-d`, `-m`) are no longer allowed.
- Documentation domains: platform.claude.com, support.claude.com, privacy.claude.com, www.anthropic.com
- The line above takes effect when the S-36 build round makes lint item 6 read every entry's line; until then item 6
  warns for these hosts (expected).
- Dismissed:
  - dismissed: archiving S-01 now — item 9 keeps the two most recent Done specs and item 12 had not fired at kickoff.
  - dismissed: the cached Claude API reference's Sonnet 5.5 cache-hit price of $0.20 per 1M tokens — Anthropic's
    pricing page says $0.10 (F1).
  - dismissed: a fact-checking subagent's "not found" for the benchmark's WER and word recall — they are in the linked
    results summary (F22), read directly.

## [S-01 RECORD] 2026-10-23 — archived verbatim from CLAUDE_V3 §9 at the S-36 build kickoff (r4)

### S-01 — Close V2: verify the final state; owner tags v2-final
Type: chore · Phase: P0 · Branch: none (read-only on `v2`) · Depends on: — · Decision output: I-01 answered

Goal: V2 ends at a known, tagged commit, so V3 starts from a clean, recoverable base.
Why now:
- Observed: the record ends on 2026-09-02 at `v2` HEAD 4b243bb; the V2 Step 5 fix (6ca4c4f) reached `main` but never
  `v2`; the required-fields work on `fix-empty-field-validation` may never have been committed; `main` holds V1 plus six
  V2 PRs (#1–#6), #4 and #6 merged there by mistake (K-205).
- Plausible (unverified): uncommitted work is lost when the owner switches branches to create `v3`.
Decided (binding for this step):
- Started with the bootstrap opener (§0); runs on `v2` under the drafts' R-01 to R-12, §4 and §6. Claude Code changes
  nothing: no doc edit, STATUS or state change (CLAUDE.md §0). The report ends with the Handoff line "r1 · Now S-01
  (report delivered; STATUS written in S-02) · Next S-02 · owner items due: I-19, I-01, I-16, I-02".
- No V2 feature work or hotfix unless the owner decides otherwise in I-01. V2 stays runnable as it is.
- The owner tags `v2-final` on the chosen commit (owner bootstrap checklist, §0). If anything is merged into `v2` after
  the report, a short follow-up re-runs AC-2 on the new HEAD and re-takes the AC-1 line counts and SHA-256s before
  tagging.
Open for proposal: anything else worth recording before the tag.
Out of scope: merging `v2` into `main`; deleting branches; any code or doc edit.
Acceptance criteria:
- AC-1 [static] Report: current branch; `git status`; `git stash list`; untracked files (`git ls-files --others
  --exclude-standard`); HEAD sha and whether it contains 4b243bb (`git merge-base --is-ancestor`); commits on `v2` after
  4b243bb (`git log --oneline 4b243bb..origin/v2`); all local and remote branches with their last commit and whether each
  is merged into `v2`; where `fix-empty-field-validation`, `step-05-health-check-order` (6ca4c4f) and `main` stand; line
  count and SHA-256 of CLAUDE.md and CLAUDE_V2.md, and whether CLAUDE.md contains "Failure scenarios" (VC-01, VC-23,
  VC-24, VC-25, VC-26, VC-27).
- AC-2 [unit] The V2 test suite on `v2` in the V2 venv (its path in the report; the V1 spec describes it). First show by
  grep that the tests use temporary or copied databases (if any test could open data/library.db, stop before running)
  and record the SHA-256 and modification time of data/library.db; then run `PYTHONDONTWRITEBYTECODE=1 <venv>/bin/python
  -m pytest -q -p no:cacheprovider`: count (205 expected; 217 if the required-fields work of VC-01 is on `v2`; VC-09) and
  failures. data/library.db and `git status --short` are unchanged afterwards, else stop (R-10).
- AC-3 [static] For each loose end: options (merge, keep as a branch, record as abandoned) with consequences and a
  recommendation, so the owner can answer I-01.
Evidence to show: the report; the pytest summary.
Rollback: nothing to undo.
Stop conditions: uncommitted changes to tracked files or stashes exist (report and wait; to keep the work without the
terminal: VS Code "Create Branch..." `wip-v2-<date>`, stage only the files the report lists as work to keep, commit,
Publish Branch; for every other listed change the report says whether to discard it (Source Control → right-click →
Discard Changes; never Stash); check out `v2` again, then re-run the S-01 prompt; untracked files are listed but do not
stop S-01); `v2` has commits after 4b243bb that are not understood (report).
Touches: nothing.
STATUS · written 2026-10-16 on v3-step-02-bootstrap, from the S-01 report and its two follow-ups (carried by the S-02 prompt)
Merged: n/a (tag v2-final at 4b243bb)
Result: V2 ends at the annotated tag `v2-final` on 4b243bb; `v3` was created from the tag and is the default branch; `v2`
  was then merged into `main` by PR #19 (merge commit). I-01 answered: option B.
Evidence: - [static] `v2` = `origin/v2` = 4b243bb, clean, no stashes, no commits after 4b243bb (VC-26); 6ca4c4f only on
  `main` and step-05-health-check-order, `v2` keeps the old health_check order (VC-25); the required-fields work was never
  committed, lost (VC-01) — `git status`, `git stash list`, `git log 4b243bb..origin/v2`, `git branch -a --contains 6ca4c4f`
  - [unit] V2 suite on `v2`: 205 passed (VC-09 breakdown confirmed); data/library.db SHA-256 c265d3bd144d04fd9ba214d5140bbd8352acf05c70c3b14a080c4fd59f46158d
  and mtime 2026-08-29 16:35:39 unchanged — `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest -q -p no:cacheprovider`
  - [static] CLAUDE.md 358 lines, SHA-256 = VC-23, no "Failure scenarios" (VC-27); CLAUDE_V2.md 791 lines, SHA-256 = VC-24
Not verified: PR states in GitHub's web UI (no gh CLI; PR refs were read with `git ls-remote`).
Deviations from spec: branch deletion was out of scope, but the owner authorized it (I-01, 2026-10-16): fix-empty-field-validation
  deleted; the review worktree (repaired after the repo moved out of iCloud to ~/Developer/library-tool on 2026-10-16) and its branch removed.
Scope proof: S-01 edited no file; `git status --short` on `v2` listed only the untracked drafts folder.
Current-truth updates: none     Rules/decisions: none     Follow-ups: closed I-01 (in S-02)

## [S-02 RECORD] 2026-10-23 — archived verbatim from CLAUDE_V3 §9 at the S-36 build kickoff (r4)

### S-02 — Bootstrap the V3 docs and guardrails
Type: docs · Phase: P0 · Branch: v3-step-02-bootstrap · Depends on: S-01, I-01, I-02 · Decision output: states of the decisions
marked "decide at S-02"

Goal: the V3 rules and plan are in the repo, load automatically, and are checked mechanically, before any V3 code.
Why now:
- Observed: the auto-loaded CLAUDE.md on `v2` says "No cloud APIs, ever" and lists Streamlit, qwen2.5vl:3b and Ollama as
  "DO NOT CHANGE"; every V3 session would load rules that contradict V3.
- Observed: V2 lost doc content twice by replacing whole files from stale copies (the Step 19 section in 3ecd15e; the
  Step 21 STATUS in 9342ab1).
Decided (binding for this step):
- Started with the bootstrap opener (§0). The prompt carries S-01's report facts and the owner's I-01, I-16 and I-02
  answers.
- First checks: `v2-final` on origin (`git ls-remote origin 'refs/tags/v2-final*'`) is the commit chosen in S-01, and
  `origin/v3` equals `v2-final^{commit}`; CLAUDE.md and CLAUDE_V2.md have the line counts and SHA-256s that S-01 or
  its follow-up reported (VC-23, VC-24).
- Ledger rows (A.1): MF-51 and PM-13 (this step); K-205 and NQ-14 (tag and default branch set by the owner, §0
  checklist (5)–(6), checked in First checks and AC-5); OD-20 (decision states from I-02).
- `git mv CLAUDE.md CLAUDE_V1.md` with no content change; then copy exactly the three drafts (CLAUDE.md, CLAUDE_V3.md,
  CLAUDE_V3_HISTORY.md) into the repo with `cp` (never retype) and show `shasum -a 256` equal to the drafts. They are new
  files on this branch, so whole-file creation is allowed (CLAUDE.md §5 item 1).
- Then reconcile in place as r2 (`[DOC r2] S-02 reconciliation: ...`): S-01 → Done with its STATUS from the carried
  facts ("Merged: n/a (tag v2-final at <sha7>)"); header "Now: S-02 (In progress)" and Next per §6; decision states from
  I-02, dated with the answer; close I-01, I-02 and I-16 into HISTORY; update the §0 and §7 lines the answers settle
  (naming, owner queue).
- Add a 3-line banner at the top of CLAUDE_V2.md: frozen at `v2-final`, not binding for V3, see CLAUDE.md. No other
  change to CLAUDE_V1.md or CLAUDE_V2.md.
- `.claude/settings.json` (the owner approves the file; a guardrail against habit, not a security boundary) denies at
  least `git` commit, push, pull, merge, rebase, reset, revert, checkout, switch, restore, clean, add, rm and
  cherry-pick; every `git stash` form except `git stash list`; branch deletion, renaming and forcing; tag deletion and
  option-led tag creation (`-a`, `-s`, `-m`, `-f`, `-d`, `--delete`; a bare `git tag <name>` stays forbidden by R-03
  only, because no pattern can deny it while `git tag --list` stays allowed); and `Read(./backend/.env)`. Claude Code
  writes the exact patterns after checking the current Claude Code permissions docs and shows which commands each
  pattern matches.
- Doc lint `tools/check_docs.py`, standard library only (any python3 ≥ 3.9); it reads the three docs from the current
  directory. Conventions: KB = 1,000 bytes; an ID is `[RDSI]-` plus digits, not preceded by a letter, digit or hyphen
  and not followed by a digit. Checks:
  1. the three docs exist; the doc set revision (a line starting `Doc set revision: rN`) is the same in both headers and
     equals the highest N among HISTORY lines starting `## [DOC rN]`; the last non-empty line of CLAUDE_V3.md is exactly
     `END OF CLAUDE_V3.md`;
  2. IDs: each R-, D-, S- and I- ID has exactly one definition: a line starting `- R-nn ` in CLAUDE.md; a table line in
     CLAUDE_V3.md §5 or §7 whose first cell is exactly the ID (`| D-nn |`, `| I-nn |`), or a §6 index line whose second
     cell is exactly the ID (`| n | S-nn |`); or a HISTORY line starting `## [I-nn CLOSED]` (an issue is a §7 row or
     closed, never both). A definition whose text after the ID starts with `RETIRED →` is a tombstone: the ID stays
     defined and is never reused. `[S-nn RECORD]` archives a spec and is not a definition. Every ID cited in any of the three files is defined; each D row has a `## [D-nn]` heading
     in HISTORY; each S row in state Planned, In progress, In review or Done has a `### S-nn` section in §9 or a
     `## [S-nn RECORD]` heading (an owner step may keep its `- S-nn:` outline as its checklist instead); each Proposed S
     row has a `- S-nn:` outline line in §6;
  3. step and decision states come from the §6 and §5 vocabularies (an Accepted state carries a date); the header's Now
     and its state match §6; Next is the lowest-# step other than Now that is Proposed or Planned and not of type owner;
  4. every Done step whose spec is still in §9 has a STATUS (from "STATUS ·" to the next heading) whose "Merged:" value
     does not start with "—" and which has a "Not verified:" line; neither its Merged: nor its Result: line says
     "pending merge" or "not started"; at most 15 non-blank lines, not counting lines that start with "Later evidence" or
     "Correction" and their indented continuation lines; §9 holds at most two Done specs;
  5. against a base (`--base <ref>`, default `git merge-base HEAD origin/v3`, used in CI; `--base-dir <folder>` in tests;
     both feed the same comparison): if a doc is absent at the base or the base CLAUDE.md has no "Doc set revision" line,
     print "bootstrap" and skip this item; otherwise the base HISTORY is a byte prefix of the working HISTORY, every ID
     defined in any base file is defined in some working file (closing an issue or archiving a spec passes), and if any
     of the three files changed, the revision went up;
  6. failures: `(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}`; a case-insensitive `api_key` set with `=` or `:` to a quoted
     value not starting with `<`; a host name made of a subdomain plus one of the suffixes proxy.runpod.net,
     trycloudflare.com, ngrok.io, ngrok.app, ngrok-free.app, loca.lt (the bare suffixes in this line pass); IPv4
     addresses with a port, except 127.0.0.1. Warnings, which never fail: URL hosts
     outside the "Documentation domains" line of HISTORY `[DOC r1]` and api.openai.com;
  7. budgets: CLAUDE.md ≤ 200 lines and ≤ 20 KB; CLAUDE_V3.md warns above 115 KB and fails above 135 KB; lines ≤ 220
     Unicode characters in CLAUDE_V3.md and HISTORY outside tables and code blocks.
- Auto memory: list Claude Code's auto-memory notes for this repository; propose deleting or marking [V2-only] notes
  about RunPod, Ollama, Streamlit and PP-OCRv5; apply the deletions the owner approves.
Open for proposal: lint design and messages; extra checks; anything in the drafts that conflicts with itself or the repo.
Out of scope: code outside `tools/`; V2 files beyond the banner; README (S-31).
Acceptance criteria:
- AC-1 [static] Before the owner stages anything, `git status --short` shows exactly `R  CLAUDE.md -> CLAUDE_V1.md`,
  ` M CLAUDE_V2.md` (+3 lines), `?? .claude/` (or `?? .claude/settings.json` if a file under `.claude/` is already
  tracked), `?? CLAUDE.md`, `?? CLAUDE_V3.md`, `?? CLAUDE_V3_HISTORY.md` and `?? tools/`, plus only untracked entries
  already listed in S-01's report; `git status --short -uall .claude tools` lists only `.claude/settings.json`, files
  under `tools/` and `.claude/` entries already listed in S-01's report (the PR will show CLAUDE.md rewritten and
  CLAUDE_V1.md new; `git log --follow` keeps the V1 history).
- AC-2 [static] One diff per doc against its draft, captured before the S-02 STATUS is written, shows only the
  reconciliation edits.
- AC-3 [static] The doc lint passes; a copy of the working docs in a folder under `tools/`, linted from that folder with
  `--base-dir <drafts>` (so only the seeded fault differs), fails with the expected item for each of five seeded faults:
  a deleted definition (items 2 and 5), a dangling reference (2), an edited HISTORY entry (5), a forbidden pattern (6),
  an ID removed with all its citations (5); no repository or commit is created; the copy is then deleted.
- AC-4 [static] A general-purpose subagent (fresh context; CLAUDE.md loaded) given only "Read CLAUDE.md and CLAUDE_V3.md
  fully — expect r2" states, without reading code or HISTORY: the current step and its acceptance criteria; the binding
  IDs for it; what must not be re-proposed; the open High issues; how to run the doc lint. Its answer is in the report.
- AC-5 [static] `git remote show origin` shows HEAD branch `v3`; `git commit --dry-run -m test` is refused by the deny
  rule (if it is not refused, the owner restarts Claude Code in the repo and AC-5 is re-run in a follow-up prompt;
  R-03 allows this dry run, which creates no commit); the approved auto-memory deletions are applied.
Evidence to show: the diffs; checksums; lint output (pass and seeded failures); the subagent's answer.
Rollback: revert the PR; `v2-final` is untouched.
Stop conditions: CLAUDE.md or CLAUDE_V2.md on the branch differs from what S-01 or its follow-up reported (VC-23,
VC-24), report before `git mv`; a draft conflicts with itself or the repo: list it as a proposed I-row and continue, unless it changes an
action of this step (then stop); the lint would need a dependency, stop.
Touches: root docs, `.claude/settings.json`, `tools/`; outside the repo, only the auto-memory notes the owner approved
for deletion or marking. Must not touch: anything else. R-12 does not apply to the copies.
STATUS · written 2026-10-16 on v3-step-02-bootstrap; updated 2026-10-17 (AC-5 completed)
Merged: PR #20 · c6e5b73 · 2026-10-17
Result: The V3 rules, plan and records are in the repo at r2 and load automatically; a stdlib doc lint checks them; deny rules guard git habits.
Evidence: - [static] AC-1 `git status --short`: `R  CLAUDE.md -> CLAUDE_V1.md`, ` M CLAUDE_V2.md` (+3 lines), `??` .claude/, CLAUDE.md,
  CLAUDE_V3.md, CLAUDE_V3_HISTORY.md, tools/ and nothing else; drafts copied with `cp`, `shasum -a 256` equal; v3-drafts/ deleted
  - [static] AC-2 one diff per doc against its draft, taken before this STATUS: only the [DOC r2] reconciliation edits
  - [static] AC-3 `python3 tools/check_docs.py` (python 3.9.6) → PASS, r2, 134 IDs, item 5 "bootstrap"; a copy under tools/ linted
  with `--base-dir` the drafts failed the five seeded faults in items 2+5, 2, 5, 6 and 5 as expected; copy deleted; no repo or commit
  - [static] AC-4 a fresh subagent named Now S-02 and its ACs, the binding IDs, the rejected alternatives, the 17 open H issues and the
  lint command · AC-5 `git remote show origin` → HEAD branch v3; `git commit --dry-run -m test` refused by the deny rule; the approved auto-memory deletions applied (5 files)
Not verified: `Read(./backend/.env)` not exercised (no such file; R-11).
Deviations from spec: drafts in the repo (v3-drafts/, owner), deleted after AC-2/AC-3; extra deny patterns; R-12: ~673 changed lines (lint 466), owner-accepted
Scope proof: `git status --short` → the AC-1 list; untouched: V2 runtime, eval/, CLAUDE_V1.md content (SHA-256 = VC-23)
Current-truth updates: none (CLAUDE.md §7 and CLAUDE_V3 §4.2 already name tools/check_docs.py and .claude/settings.json)
Rules/decisions: R-10 exception; D-03, D-04, D-05 clauses; 16 D states (I-02)     Follow-ups: opened I-36, I-37, I-38 · closed I-01, I-02, I-16

## [D-30] Claude (Anthropic) is the only model provider — ACCEPTED — 2026-10-19
Provenance: owner, planning chat, 2026-10-19 (switch from OpenAI to Claude; no cross-provider comparison) and 2026-10-23
(exit option (b) Fable only; server-side fallbacks off); explicit. Recorded in S-36 (r4).
Context: D-02 made OpenAI the only provider; its revisit trigger "the owner asks" fired on 2026-10-19 (R-08). The
owner's reasons: Claude reads Arabic text in images better (third-party evidence, `[S-36 FINDINGS]` F22; a colleague's
tests, owner-reported, unverified, F25) and the owner's Max plan includes $100 of API credit per billing cycle (F18;
S-03). Server-side fallbacks are opt-in per request (F15).
Decision (owner): every model call, for metadata and abstract, goes to the Anthropic API (Messages API, D-32); the
models and how they are chosen are D-31. Server-side model fallbacks are off everywhere (owner, 2026-10-23). Before
S-15 the owner records which exit path applies if no setup passes after S-16 (I-06): (a) the abstract labelled a draft
to proofread (an explicit lowered bar); (b) claude-fable-5-1 for the abstract only, the owner accepting the cost
explicitly (Opus is a candidate under D-31, not an exit); (c) metadata only, with manual abstract entry; (d) reopen the
provider decision (OpenAI as the alternative). A failure of G-R or G-L alone is re-measured once before any exit path
applies.
Alternatives rejected (do not re-propose unless the revisit trigger fires): a cross-provider comparison (owner,
2026-10-19) or a second provider (owner, 2026-10-10); Gemini (owner, 2026-10-10); PP-OCRv5 for the abstract (needs the
pod and breaks the one-provider decision); Surya OCR 2 (owner, in V2: never re-propose); server-side fallbacks to
another model (owner, 2026-10-23: a silent model switch would break the measured setup, R-21).
Consequences: + one account, one network path, one failure surface; the dev budget is the plan credit (I-39). − no
in-plan fallback for an accuracy gap or an outage; personal data processed outside Saudi Arabia (`inference_geo` offers
only global and us); the serving around a model id can change; the credit belongs to the owner's personal plan (I-40);
the abstract returns to a vision model, which V2 had moved away from (S-04 and S-37 test it first).
Revisit trigger: no setup passes S-15 after S-16 and the owner picks (d); a retirement notice for a model in use; the
plan credit ends (I-40); the owner asks.
Supersedes: D-02 · Superseded by: —

## [D-31] Sonnet 5.5 and Opus 5.5 are compared by numbers — ACCEPTED — 2026-10-19
Provenance: owner, planning chat, 2026-10-19 (compare Sonnet and Opus; two evaluations) and 2026-10-23 (decisions 6, 7,
9, 10, 18 and 23 of `[DOC r4]`); explicit. Recorded in S-36 (r4). It replaces decisions c and d of `[DOC r3]`.
Context: D-06 chose between two OpenAI models by measurement; D-30 moves the provider to Anthropic, which lists four
current models (`[S-36 FINDINGS]` F1–F3). The only public Arabic number is third-party, for Opus 5.5 (F22); none exists
for Sonnet 5.5.
Decision (owner): claude-sonnet-5-5 and claude-opus-5-5 are compared by numbers; claude-haiku-5-5 is not a candidate.
Two evaluations: an indicative one on ds@v1 ("the beginning, not the basis": the S-04 smoke on 2–3 items, approved by
the owner, then the S-37 full run on all 15 items), after which only setups clearly worse on every measure are dropped;
and the decision run S-15 on ds@v2 with frozen prompts, 3 runs per setup, which picks the winner by the CLAUDE_V3 §3.4
rule. Grids: metadata Sonnet at effort low, medium and high, Opus at low and medium; abstract Sonnet and Opus at medium
and high; adaptive thinking on both. Within the noise margin the tie-break is fewer critical errors, then more stable
across runs, then faster, then one model for both; cost last. Metadata and abstract may use different models only if
each passes its component's gates and the split beats one model by more than the noise margin.
Alternatives rejected (do not re-propose unless the revisit trigger fires): claude-haiku-5-5 as a candidate now (owner,
2026-10-19; a cost option if production cost matters). Moot under D-30, kept in D-06's record: the GPT-5 family,
GPT-4o, gpt-6-astra.
Consequences: + a choice backed by numbers on the library's own pages; + the indicative runs show early whether Claude
can do the abstract. − more paid runs than one configuration (cost is reported, not gated; the credit expires each
cycle, I-39); − weights are pinned per id, but the serving around them can change (fingerprints, drift canary).
Revisit trigger: a retirement notice; a drift-canary alert (CLAUDE_V3 §3.6); production cost matters (Haiku); a new
Sonnet or Opus model id.
Supersedes: D-06 · Superseded by: —

## [D-32] Messages API with structured outputs under the request contract — ACCEPTED — 2026-10-23
Provenance: proposed by Claude Code in the S-36 spec round (`[S-36 FINDINGS]` part B, B3); accepted by the owner,
2026-10-23 (decision 1; explicit). Recorded in S-36 (r4).
Context (`[S-36 FINDINGS]` part C, verified 2026-10-19, and `[DOC r4]`, verified 2026-10-23): structured outputs are GA
(`output_config.format`; `messages.parse` with a Pydantic model returns `parsed_output`; at most 24 optional and 16
union-typed parameters; no numeric or length constraints) (F5); sampling parameters and an assistant prefill return 400
(F6; from API version 2026-10-21 even at their defaults); adaptive thinking is the default on both candidates, Opus 5.5
cannot turn it off, and `max_tokens` includes thinking (F7); a non-streaming `max_tokens` above about 21,333 fails in the
SDK (F8); nothing is cached without `cache_control` (F9, inference); `service_tier` and `inference_geo` are set
explicitly to avoid defaults (F14, F16); server-side fallbacks are opt-in per request (F15); images larger than the
high-resolution tier are downscaled unless the block sets `oversized_image: "error"` (F4). The SDK reads
`ANTHROPIC_API_KEY` and `ANTHROPIC_BASE_URL` from the environment unless a key and base URL are passed. `anthropic`
2.0.0 (2026-10-21) moved to API version 2026-10-21 after the spec round; its changes do not touch this contract.
Decision: every call uses the Messages API through the `anthropic` SDK (exact pin) with structured outputs
(`messages.parse`, a versioned Pydantic model sent as `output_config.format`) under the request contract of CLAUDE_V3
§4.5: explicit effort, thinking and `max_tokens` (16,000 during evaluation); no sampling parameters, prefill or tools;
caching off; `service_tier: "standard_only"`; `inference_geo: "global"`; no server-side fallbacks; oversized images
rejected, never downscaled; the key and base URL passed explicitly from `PROVIDER_API_KEY` and `PROVIDER_BASE_URL`, so
no SDK environment default applies (owner, 2026-10-23, decisions 3, 4 and 20).
Alternatives rejected (do not re-propose unless the revisit trigger fires): SDK and account defaults (as in D-16); JSON
without a schema or parsed from free text (NC-24; as in D-12); forced tool use or a prefill to obtain JSON (400, F6);
the Message Batches API for evals (an eval-only path, R-22). Moot under D-30, kept in D-12's record: Chat Completions,
the OpenAI Evals platform and reusable prompts.
Consequences: + schema-valid output or a typed failure; + predictable cost and retention. − a new schema compiles a
grammar on first use (extra latency, cached 24 h, F5); − SDK churn, absorbed by one adapter (R-24).
Revisit trigger: a new SDK major version; Anthropic changes structured outputs or the parameters a model accepts; zero
data retention granted.
Supersedes: D-12, D-16 · Superseded by: —

## [D-33] Images normalized and sized within Claude's limits — PROPOSED — 2026-10-23
Provenance: proposed by Claude Code in the S-36 spec round (`[S-36 FINDINGS]` part B, B4); kept Proposed by the owner
(decision 1, 2026-10-23), decided at S-09 (owner, 2026-10-23, S-36 follow-up); the page crop with a full-photo
fallback is the owner's (decision 15). Recorded in S-36 (r4).
Context (part C, F4): JPEG, PNG, GIF and WebP only; 10 MB per image; 8000 × 8000 px maximum; visual tokens ⌈w/28⌉ ×
⌈h/28⌉; high-resolution tier: long edge 2576 px and 4,784 visual tokens; larger images are downscaled before processing
unless `oversized_image: "error"` is set; Claude reads no image metadata. The eval photos are HEIC files up to 4536 ×
8064 px (K-34), above the 8000 px maximum.
Decision: the backend detects the type by content, decodes (HEIC on the server, D-28), orients, strips metadata, crops
to the page† (automatic; the full photo when the crop is unsure), resizes to a long edge ≤ 2576 px and ≤ 4,784 visual
tokens (per-slot targets† at or below the cap), encodes JPEG and sets `oversized_image: "error"` on every image block;
thumbnails and full images are served from the normalized files.
Alternatives rejected (do not re-propose unless the revisit trigger fires): provider auto-sizing (Claude's silent
downscale); one size for all slots (NC-11); client-side processing.
Consequences: + predictable tokens and no silently downscaled image. − crop and slot sizes must be measured (†); a crop
library would be a new dependency (owner approval, R-26); − originals are deleted (D-21), so a later size or crop change
cannot reach existing items without new photos.
Revisit trigger: Anthropic changes the image limits or tiers; S-14 or S-16 measurements favour another size or crop.
Supersedes: D-15 · Superseded by: —

## [D-34] Retry policy and deadlines on the Anthropic API — PROPOSED — 2026-10-23
Provenance: proposed by Claude Code in the S-36 spec round (`[S-36 FINDINGS]` part B, B5); kept Proposed by the owner
(decide at S-10; decision 1, 2026-10-23); the timeout rule is the owner's (decision 20). Recorded in S-36 (r4).
Context (part C, F10–F13): Anthropic's error classes (400 also for a spend limit you set; 401, 402, 403, 404, 409, 413;
429 with `retry-after` for a rate limit, without it for the tier's monthly spend cap; 500; 504; 529); an exhausted
credit returns a "credit balance is too low" message (status unverified); no idempotency key was found for the Messages
API, so a retry is a new, billable request; the SDK retries twice by default and waits up to 10 minutes.
Decision: the policy in CLAUDE_V3 §4.6: SDK retries off; at most two attempts per call; the second only for timeout,
unreachable, 500, 504, 529, a 429 with `retry-after` ≤ 20 s, schema_invalid and empty; never for 400 (the spend-limit
and credit-balance messages included), 401, 402, 403, 404, 409, 413, a 429 without `retry-after`, refusals, truncation
or anything unlisted. The attempt timeout outlasts a call that runs to `max_tokens` at the measured speed, so such a
call ends as a model failure (truncated), never as an infrastructure timeout (owner, 2026-10-23); call and job
deadlines derive from it and are enforced at startup.
Alternatives rejected (do not re-propose unless the revisit trigger fires): SDK default retries (silent, long, billed);
no retries at all (NC-05).
Consequences: + visible, bounded cost. − a second transient failure ends the component; the user retries explicitly.
− long attempt timeouts while `max_tokens` is 16,000 (evaluation only).
Revisit trigger: a measured transient failure rate above 2%.
Supersedes: D-17 · Superseded by: —

## [I-41 CLOSED] 2026-10-23 — The indicative evaluation and R-22, R-24: resolved by ordering

Row at closing (added and closed in the same session, S-36):
| I-41 | risk | M | The S-04 and S-37 pipeline planned in `backend/spikes/s04/` would call the SDK outside the R-24 adapter and evaluate outside the R-22 extraction service, with no written exception (S-05 has one for R-25) | the S-04 spec round: a bounded exception, or a minimal adapter first | S-04 |

Answer (owner, 2026-10-23): rules first, no spike exception. S-04, and so S-37, waits for the real pipeline: the
evaluation calls Claude only through the R-24 adapter and evaluates through the R-22 extraction service. S-04 depends
on S-09, S-10 and S-11 as well as S-36; its runner lives in `backend/evals/` and is never spike-only code. Decision 19
of 2026-10-23 (spend the current credit before it expires) is cancelled; the evaluation uses a later credit cycle
(I-39).

## [DOC r4] 2026-10-23 — S-36 build: kickoff (S-03 Done; S-01 and S-02 archived); owner decisions; the docs bind Claude

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-36-claude-provider at 92f5da8, equal to its origin and one
  commit ahead of `origin/v3` (c6e5b73), clean, docs at r3; `git fetch`: no step In review, no other step branch open.
- S-03 recorded Done from the owner's report (owner, 2026-10-23; no names, R-10): the Max-plan API credit is linked to
  the owner's Console organization ($100, granted 2026-10-17, expires 2026-11-06 UTC, no rollover); organization on the
  Start tier; no payment method on file, no purchased credits, auto-reload off; dev workspace `library-tool-dev` with a
  monthly spend limit of $80; organization spend limit $90; spend counters reset on the 1st of each month (UTC); one
  personal API key scoped to that workspace, expiring 2027-01-19, kept in the owner's password manager (never in the
  repo or a chat). Its spec was corrected in place before it became Done (`[S-36 FINDINGS]` A52, A73): the OpenAI
  Platform checklist became the Console checklist the owner ran (S03-1 to S03-4). Spend alerts were not reported.
- Compaction (item 12; the lint warned at 121,880 bytes): with S-03 Done, every Done spec except the most recent (S-03)
  moved verbatim, S-01 first: `[S-01 RECORD]` (56 lines) and `[S-02 RECORD]` (111 lines), byte-equal to the §9 blocks
  at 92f5da8. CLAUDE_V3.md was 105,327 bytes after the moves, under the 115 KB warning, so no further block moved.
  At the end of the build CLAUDE_V3.md is 115,731 bytes, 731 over the warning: the next kickoff's item 12 archives
  S-03 (about 2.5 KB) once S-36 is Done.
- Owner decisions (explicit), recorded as given; they replace decisions c and d of `[DOC r3]`, and the 2026-10-19
  decision also replaces the clause of decision a that declined a multi-model selection run:
  - 2026-10-19: Sonnet 5.5 and Opus 5.5 are compared by numbers (Haiku 5.5 not included). Two evaluations: S-04 is
    indicative (ds@v1, "the beginning, not the basis"), S-15 is final (ds@v2, frozen prompts). S-04 starts with a smoke
    on 2–3 items; the owner reads the report and approves; then the full run on all 15 items. Metadata effort low and
    medium, abstract effort medium and high, chosen by numbers. The cost gate G-C becomes report-only (revisit before
    the pilot, I-03). Two-half tiling of dense pages is deferred to S-16. The owner's two-call proposal matches D-13,
    and D-13 stays. The owner's idea "Option B" (the abstract taken from the library's thesis-PDF repository, matched by
    title and author) is recorded for the future.
  - 2026-10-23, numbered as the owner answered them:
    1. D-32 Accepted now; D-33 and D-34 stay Proposed (decide at S-10).
    2. R-12: S-36 does the switch to Claude only; S-04 gets its own spec round for the new evaluation design.
    3. Server-side model fallbacks: off everywhere.
    4. The key setting is named `PROVIDER_API_KEY` and passed to the SDK explicitly (the SDK and Claude Code both read
       `ANTHROPIC_API_KEY` from the environment).
    5. D-13's revisit trigger: per-page results show errors that context from the other page would fix, on 2 or more
       items.
    6. S-15 re-compares the remaining Sonnet and Opus setups on ds@v2 with frozen prompts and picks the winner by
       numbers.
    7. S-15 runs per configuration: 3 (as D-25).
    8. Catastrophic abstract pages: zero tolerance for translated, summarised or looping pages; a small rate, scaled
       with the run count, for empty, below-50% and dropped-line (`longest_deletion_run` ≥ 8 words) pages.
    9. Tie-break within the noise margin: fewer critical errors, then more stable across runs, then faster, then one
       model for both; cost last.
    10. Different models for metadata and abstract only if each passes its component's gates and the split beats one
        model by more than the noise margin.
    11. The S-04 smoke includes a Sonnet abstract arm with up-front thinking off (`between_tools`, 3 calls); it joins
        the full run only if thinking clearly adds time and nothing else.
    12. Results reach the librarian progressively through the existing polling: the metadata reviewable as soon as it
        is ok; the abstract shown only when every page is ok; Save disabled, with the reason shown, until the job ends;
        no token streaming to the UI (R-14).
    13. Option B: record the idea only now (expand I-18); the questions for the library come later.
    14. S-04 is split at the owner's smoke approval: S-04 = pipeline, smoke, report; a new step S-37 = full run,
        statistics, report.
    15. S-04 uses an automatic page crop with a full-photo fallback when unsure; identical images for every setup; the
        owner inspects the crops in the smoke; any new dependency needs owner approval (R-26).
    16. Spend limits as reported for S-03 above.
    17. S-16 opens only if no setup passes (plan as written).
    18. Metadata grid: Sonnet at effort low, medium and high, Opus at low and medium; abstract grid: Sonnet and Opus at
        medium and high; adaptive thinking on both.
    19. The smoke and the full run use the current credit, before it expires on 2026-11-06 UTC; before the full run the
        owner confirms in the Console that the remaining credit is at least twice the expected cost (§3.4), otherwise
        it waits for the next credit.
    20. `max_tokens` 16,000 for both call types in S-04; the attempt timeout is derived from that cap and the speed
        measured in the smoke, so a model that thinks until the cap is classified as a model failure, not as an
        infrastructure timeout.
    21. No warm-up call (§4.4 already forbids it).
    22. No plain-text abstract arm in S-04; JSON only.
    23. After S-04, drop only configurations that are clearly worse on every measure.
- State changes:
  - S-36 Planned → In progress → In review; header Now S-36 (In review), Next S-04.
  - S-03 Planned → Done (owner step; Merged: n/a (owner step)).
  - S-04 Planned → Proposed (decisions 2 and 14): its §9 spec removed, an outline in §6.
  - S-37 added, Proposed (decision 14).
  - D-02 Accepted → Superseded (by D-30); D-06 Accepted → Superseded (by D-31); D-12 and D-16 Accepted → Superseded
    (by D-32); D-15 Accepted → Superseded (by D-33); D-17 Accepted → Superseded (by D-34).
  - D-30 and D-31 added, Accepted (explicit, 2026-10-19; completed 2026-10-23); D-32 added, Accepted (explicit,
    2026-10-23; decision 1); D-33 and D-34 added, Proposed (decide at S-10; decision 1).
- IDs changed: CLAUDE.md R-11, R-14, R-19, R-24, R-25, R-32 and the §4 live/stub row. CLAUDE_V3: D-02, D-05, D-06,
  D-10, D-12, D-13, D-15, D-16, D-17, D-18 and D-24 (state or wording), D-30 to D-34 (added) and the lock-in table;
  S-03, S-04, S-06 (items 1 and 3), S-09, S-10, S-14 (outline; it also depends on S-37), S-15, S-16, S-27, S-28, S-36
  (spec corrected; STATUS) and S-37 (added); I-03, I-06, I-09, I-18, I-22, I-27, I-28 and I-32 (updated), I-39 and I-40
  (added); §1.5, §3.4, §3.6, §4.1, §4.3, §4.4, §4.5, §4.6, §4.7, §4.8, §4.10, §4.12, §4.13, §4.14, §4.15, §4.16, the §6
  phase exits, the §7 owner queue, §8 and A.3. tools/check_docs.py item 6. This file: `[S-01 RECORD]`,
  `[S-02 RECORD]`, `[D-30]` to `[D-34]` and this entry.
- S-36 spec corrected in place before the build (not Done; CLAUDE.md §5 item 7): decision output (B1–B5 → D-30 to D-34
  with their states); goal (the models compared; S-04's design moved out); Why now (the comparison is back; no default
  model; S-03 no longer a next step); Decided (the decision list, the D-rows and states, exit option (b) Fable only,
  the Rejected list with decision 3, R-11 with decision 4, the §3.4, §4.4, §4.5, §4.6, §4.13, §6 and §7 items, I-39 and
  I-40); Open for proposal (setting names and the noise-margin question settled by decisions 4 and 6; the
  script-mismatch rule and the catastrophic counts added); Out of scope (S-04's design); AC-3 and AC-4 (D-30 to D-34;
  the models compared; S-03, S-04 and S-37; r4).
- `[S-36 FINDINGS]` part A applied as adjusted by the decisions; rows changed or not applied, with the reason:
  - A11, A12 (adjudication and baseline subsets for one configuration): text kept; candidates are back (decision 6).
  - A13 to A20 (§3.4 for one configuration): replaced by the decided rule: indicative runs that only drop clearly worse
    setups (23); S-15 compares setups, 3 runs (6, 7); the catastrophic counts (8; proposed: at most once per run); the
    tie-break (9); the split rule (10); cost report-only (2026-10-19); the noise margin stays for selection, the split
    and the holdout. A17's pre-run Console check is applied, covers S-04 and S-37 (19) and keeps A17's workspace
    spend-limit headroom next to the remaining credit.
  - A21 (cost): the per-item estimates stay; the grids are costed in the S-04 and S-37 spec rounds.
  - A25 (crop): applied per decision 15 (used from S-04 on; the full photo when unsure); "default set by measurement in
    S-14" dropped.
  - A28 (contract): applied with decisions 3, 4, 18 and 20; `thinking: {"type": "adaptive"}` on both models,
    `between_tools` only as the S-04 arm; no client request-id header (F12).
  - A34, A39 (setting names): `PROVIDER_API_KEY` decided (4); `PROVIDER_BASE_URL` and `PROVIDER_KEY_EXPIRES` follow it.
  - A40 (live smoke): both models (6).
  - A42 (SDK): the anthropic 2.x line instead of 1.15.0; 2.x appeared after part C (facts below; follow-up 2).
  - A43 (models): Sonnet and Opus both candidates; Fable exit (b) only; no escalation.
  - A48 (D-13 trigger): decision 5.
  - A53, A54, A56, A58 to A62 (S-15, S-16, the P1 exit, S-10, S-11, S-14): S-15 compares the remaining setups; S-16
    "(only if no setup passes)" with crop, tiling and effort and no escalation; the P1 exit keeps "the model decision
    record"; S-10 keeps "one live call per model" and names D-33 and D-34; S-11 keeps "live smoke on both models";
    S-14 runs on both models.
  - A63 (I-03): with the S-03 results, whose limits live in §4.6 ($80 workspace limit, not the proposed $25).
  - A64 (I-06): the tie-break, cost and split rule are decided; the gate numbers and the exit-path choice stay open.
  - A66 (I-22): S-04 and S-37, the S-15 gates, S-16, then the D-30 exit path.
  - A72 (§8): setup, configuration and indicative evaluation instead of escalation and acceptance run.
  - A73 (S-03 §9): applied at the kickoff, before S-03 became Done.
  - A74 (S-04 §9): not applied; the spec is removed and S-04 is Proposed with an outline (decisions 2 and 14).
  - A78: the S-02 spec text is unchanged; it now lives in `[S-02 RECORD]`.
  - N1 and N2: added as I-39 and I-40, with the S-03 facts.
- Beyond the map: §4.14 filters both credential headers (`authorization`, `x-api-key`), since SDK 1.x sends the key as
  `X-Api-Key` and 2.x as `Authorization: Bearer`; §4.4's script-mismatch rule (shown as a flag, never hides a page);
  §4.7 returns each finished component while the job runs; S-14 also depends on S-37; the S-04 outline keeps the
  ledger rows L.4 M7 and MF-05 that were homed to the removed spec.
- Fixed after the AC-4 subagent's review (fresh context; it read the r4 files): §3.4 accounting made exhaustive (a 400
  that rejects an image counts toward G-R, any 5xx is infrastructure, any other 4xx aborts; r3 had "any other 400"); the
  S-04 `between_tools` arm sits outside the D-31 grids under its own rule (decision 11 beside decision 23); the §3.4
  Console check is named before the S-04 smoke too (S-04 and S-37 outlines, owner queue); R-11 allows the owner's
  password manager (S-03); the dates in §4.15's header and I-06. Raised, not fixed (S-04's own spec round): the spike
  pipeline in `backend/spikes/s04/` would call the SDK outside the R-24 adapter and evaluate outside the R-22
  extraction service.
- Moot under D-30 (the superseded rows and records keep them): D-06's GPT-5 family, GPT-4o and gpt-6-astra; D-12's Chat
  Completions, the OpenAI Evals platform and reusable prompts (with Agent Builder, also dropped from §1.5 "Never").
  Every other Rejected item reappears in its successor: D-02's in D-30; D-12's JSON without a schema and D-16's SDK and
  account defaults in D-32; D-15's in D-33; D-17's in D-34.
- D-25's row stays (3 runs); the screen, selection and tie-break of its record are replaced by D-31 and §3.4.
- S-04's §9 spec (the OpenAI spike of r3) was removed, not archived: it was never Done, so item 7 allows the in-place
  change and items 9 and 12 do not apply; git keeps it (`git show 92f5da8:CLAUDE_V3.md`, lines 986–1039).
- Ledger (`[S-36 FINDINGS]` A80): homes D-02, D-06, D-12, D-15, D-16 and D-17 resolve through D-30, D-31, D-32, D-33,
  D-32 and D-34; class RE-VALIDATE now means re-measure with Claude; MF-39 and MF-40 mean Console workspaces and keys
  (S-03); the S-04 homes L.4 M7 and MF-05 move to S-04's outline and its spec round.
- External facts added or changed in this session, verified 2026-10-23 (part C holds the rest):
  - https://platform.claude.com/docs/en/build-with-claude/thinking.md : on Opus 5.5 and Sonnet 5.5 an omitted
    `thinking` and `{"type": "adaptive"}` both give adaptive thinking; Sonnet 5.5's `between_tools` turns up-front
    thinking off at effort high or below and takes no other field; `display` defaults to "omitted" on both.
  - https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python.md and the README at
    https://github.com/anthropics/anthropic-sdk-python : the key defaults to `ANTHROPIC_API_KEY` and the base URL can
    come from `ANTHROPIC_BASE_URL`; `DefaultAsyncHttpxClient(proxy=...)` configures a proxy; `with_raw_response` gives
    the headers.
  - https://platform.claude.com/docs/en/api/migration-2026-10-21.md : Python `anthropic` 2.0.0 is the first version to
    send API version 2026-10-21 (earlier versions send 2023-06-01); for this contract the changes are that
    `temperature`, `top_p` and `top_k` return 400 even at their defaults, the key goes out as `Authorization: Bearer`
    instead of `X-Api-Key` (the API accepts either), and a client holds one credential (one passed in code is the only
    one used; with none, `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_PROFILE`, workload identity variables,
    then the active profile on disk); the SDK is Apache-2.0 from 2.0.0.
  - https://pypi.org/pypi/anthropic/json : 1.16.0 and 1.17.0 on 2026-10-20, 2.0.0 and 2.1.0 on 2026-10-21, 2.2.0 on
    2026-10-23 (latest); Requires-Python ≥ 3.10; classifiers up to 3.14; httpx2 ≥ 2.0, < 3.
  - https://platform.claude.com/docs/en/build-with-claude/fast-mode.md : `speed: "fast"`, GA on Opus 5.5 (not on Sonnet
    5.5), $8 / $40 per 1M input / output tokens, twice the standard Opus 5.5 rates.
  - https://platform.claude.com/llms.txt : the docs index lists the Files API, server tools, Managed Agents, the Message
    Batches API, the Models API (`GET /v1/models`) and the API release notes.
  - Unverified, marked in the text: whether the tokens of a cancelled call are billed (§4.7); the TLS trust source and a
    custom CA (S-10); that PDF text extraction is unreliable for Arabic (I-18, a planning assessment given by the owner);
    the token use behind the §3.4 cost estimate.
- S-36 stop condition checked, not met: no official page contradicts a part C fact that a decision rests on. F13 named
  1.15.0 as the latest SDK on 2026-10-19; 2.x came out after it, so D-32's revisit trigger "a new SDK major version" had
  fired before the owner accepted D-32 and before any code exists. The 2026-10-21 changes do not touch the §4.5 contract
  (it sends no sampling parameters, documents or citations), so D-32 stands; which SDK line S-07 pins is an owner
  decision raised in the S-36 report.
- Documentation domains: platform.claude.com, pypi.org, github.com
- Dismissed:
  - dismissed: archiving the removed S-04 spec into this file — it was never Done, so the protocol does not ask for it;
    git keeps it (pointer above).
  - dismissed: giving §3.6's drift canary the §3.4 noise margin — the canary keeps its own wider band (max(3 × standard
    error, 10%)); the §3.4 margin serves selection, the split and the holdout.
  - dismissed: S-36 above R-12 (1052 changed lines besides the archival moves; the lint 36 of them) — accepted by the
    owner as an exception (2026-10-23), as in S-02.
- Follow-up in the same session (the owner's answers to the S-36 report, 2026-10-23; nothing had been committed):
  1. R-12: the build is accepted as an owner exception, as in S-02 (dismissed line above; S-36 STATUS).
  2. SDK: the anthropic 2.x line; the exact pin is re-read on PyPI at install time (S-07, R-26), so §4.15 names the line
     and the re-check, not a number. D-32 stands although its trigger "a new SDK major version" fired before any code
     existed (2.0.0, 2026-10-21); the trigger stays for the next major version. PyPI re-read at 19:40 UTC: 2.2.0 was
     uploaded at 13:10 UTC (2.0.0 and 2.1.0 on 2026-10-21), so a check before 13:10 UTC saw 2.1.0 as the latest.
  3. Catastrophic rule (§3.4): at most one non-zero-tolerance catastrophic page-run per run, and never the same page in
     two runs.
  4. Rules first, no spike exception: I-41 added and closed as `[I-41 CLOSED]` (the protocol's form for a closed
     issue: §7 preamble, lint item 2); I-42 added. S-04 depends on S-09, S-10 and S-11 as well as S-36; the S-04 and S-37
     outlines name the `backend/evals/` runner, the S-11 service and the S-10 adapter, and carry no date. Decision 19
     is cancelled; the evaluation uses a later credit cycle (I-39). The owner queue puts I-04 before S-11, which now
     also gates S-04 and S-37.
  5. D-33 is decided at S-09 (its row, its record written in this session, the S-09 and S-10 outlines). The R-11
     password-manager clause is accepted. Spend alerts are set on the organization at $45 and $72: S-03's STATUS has
     "Later evidence (r4, 2026-10-23)" and no longer lists alerts as not verified; §4.6 lists them.
- Consequential changes by Claude Code (flagged in the report): S-04 and S-37 move from phase P0 to P1 and the
  indicative evaluation from the P0 to the P1 exit criteria, since S-04 now follows S-11; the owner queue and I-36 move
  the Python 3.14 install and the disk space from before S-04 to before S-07, the first step that creates the venv
  (D-24's record says "before S-04"); I-03 keeps only the production alerts open; I-06 lists the catastrophic counts as
  decided; the S-36 spec's Decided list names D-33 at S-09 and I-41, I-42.
- State changes (follow-up): D-33 Proposed (decide at S-10) → Proposed (decide at S-09); S-04 Depends adds S-09, S-10
  and S-11; S-04 and S-37 phase P0 → P1; I-41 added and closed; I-42 added.
- Next stays S-04: the §6 rule and lint item 3 take the lowest-# Proposed or Planned step that is not an owner step and
  ignore dependencies; S-04 cannot start before S-09, S-10 and S-11 are Done, so the first startable step is S-05. Every
  Depends cell cites defined IDs, and the dependencies form no cycle (checked).
- AC-4 re-run after the follow-up (a fresh subagent; it read the r4 files): it named Claude, Sonnet vs Opus, S-03 Done,
  S-04 in P1 after S-09 to S-11 through the `backend/evals/` runner, the S-11 service and the S-10 adapter, and S-37
  after S-04; no instruction requires OpenAI. Fixed from its review: CLAUDE.md §7 names S-04, or S-12 if it comes
  first, for the eval run; S-04's runner and §3.2 scorers live in `backend/evals/`, shared with S-12's harness (S-04
  and S-12 outlines); §4.5 lets `between_tools` go wherever its arm qualifies (§3.4); §4.6 starts the attempt timeout
  at 450 s† until the S-04 smoke measures the speed (what the SDK assumes for 16,000 tokens, `[S-36 FINDINGS]` F8);
  §4.14 injects the mock transport into the adapter's client, so tests import no SDK (R-24). Raised, not fixed: Next
  is S-04 while its dependencies are open (above); per-page scoring on ds@v1, whose references are one string per item
  and one language on the bilingual items, is for the S-04 spec round; S-04's branch slug still says "spike".
- Size at the end of the follow-up: CLAUDE_V3.md 116,987 bytes (the item 7 warning above stands).

## [S-03 RECORD] 2026-10-24 — archived verbatim from CLAUDE_V3 §9 at the S-05 build kickoff (r5)

### S-03 — Claude Console: plan credit, dev workspace, key and limits (owner)
Type: owner · Phase: P0 · Branch: — · Depends on: I-03 · Decision output: I-03 (dev part) answered

Goal: the owner's plan credit funds a budget-capped Console workspace and key, so the evaluation runs safely.
Checklist (owner, in the browser; `[S-36 FINDINGS]` S03-1 to S03-4):
1. Link the Max plan's monthly API credit to one Console organization (claude.ai → Settings → Billing → API credits; only
   support can change the link later); check Console → Billing → Promotional credits for the amount and expiry date. Buy
   no credits and leave auto-reload off, so a used-up credit stops requests instead of charging (R-19).
2. A workspace for development and evaluation (not the default workspace: it cannot take a spend limit) with a monthly
   spend limit, and spend alerts to a mailbox you read if the Console offers them (address kept outside the repo).
3. An API key scoped to that workspace with an expiration (fixed at creation); note the date for the key-expiry
   setting. Keep the key in a password manager; never paste it into a chat, prompt, document, shell profile or terminal
   (R-11).
4. Later, before the pilot: a production payer with its own organization or workspace, key, limit and alerts (I-03,
   I-40).
Done when: the owner reports items 1–3 (never the key); Claude Code records them at its next doc edit.
STATUS · written 2026-10-23 on v3-step-36-claude-provider, from the owner's report (owner, 2026-10-23)
Merged: n/a (owner step)
Result: The owner's plan credit funds a Console organization with a dev workspace, spend limits and one workspace key;
  with no payment method on file, use beyond the credit stops instead of being charged.
Evidence: - [manual] owner, 2026-10-23: credit linked ($100, granted 2026-10-17, expires 2026-11-06 UTC, no rollover);
  organization on the Start tier; no payment method, no purchased credits, auto-reload off; workspace `library-tool-dev`
  with a $80 monthly spend limit; organization spend limit $90; spend counters reset on the 1st (UTC); one personal key
  scoped to that workspace, expiring 2027-01-19, kept in the owner's password manager
Not verified: Claude Code saw no Console page and no key (R-11); item 4 is open (I-03, I-40).
Deviations from spec: none
Scope proof: owner step; no repository change
Current-truth updates: §4.6 (cost guards), §7 I-03 and I-39
Rules/decisions: none     Follow-ups: opened I-39 and I-40 (in S-36)
Later evidence (r4, 2026-10-23): spend alerts are set on the organization at $45 and $72 (owner, 2026-10-23).

## [I-37 CLOSED] 2026-10-24 — The real V2 database has an off-machine copy

Row at closing:
| I-37 | risk | H | data/library.db (the real V2 records) has no off-machine copy (owner, 2026-10-16); a disk failure or a mistaken delete loses them | owner, now: copy it to a backup outside git and public file-sharing hosts (R-10) | — |

Answer (owner, 2026-10-24): an off-machine copy of data/library.db exists in the old project folder on the iCloud-synced
Desktop, which the owner keeps until the copy is moved elsewhere. By the owner's instruction Claude Code did not open or
read that copy, so whether it matches the current file is not verified.

## [I-33 CLOSED] 2026-10-24 — V2 facts verified in S-05

Row at closing:
| I-33 | debt | M | V2 facts used by the plan are unverified (ledger VC list in HISTORY) | S-05 | — (S-05 resolves it) |

Answer (S-05, 2026-10-24): every VC row of the ledger is answered in `[S-05 FINDINGS]` part A (28 confirmed, 4 different,
3 not found). The facts that change V3 text are corrected in place or raised to the owner (`[DOC r5]`).

## [S-05 FINDINGS] 2026-10-24 — V2 inventory: VC answers, port map, V2 facts for the Claude-era plan

Written by Claude Code in the S-05 build (r5) on v3-step-05-v2-inventory, read-only (R-04). The V2 files on this branch
are byte-identical to `v2-final` (4b243bb): `git diff --stat v2-final HEAD` outside the V3 docs, tools/ and .claude/ is
empty, so a file:line below holds for `git show v2-final:<path>`. Real data (R-10): structure, counts and booleans only,
never field values; URLs and hosts by kind only (R-11). Labels: confirmed = as the ledger or plan states (for an open
question: found and recorded); different = a ledger or plan statement is wrong, with the real value; not found = absent
at `v2-final`.

### Part A — VC answers (35 rows: 28 confirmed, 4 different, 3 not found)

| VC | Result | Answer and evidence |
|---|---|---|
| VC-01 | not found | The required-fields work (title and author required, whitespace → None, the banner, «بدون عنوان») is not in `v2-final`: no `REQUIRED_FIELDS` or `_render_required_banner` in app.py, no tests/test_required_fields.py, no fix-empty-field-validation branch, no stash (S-01: never committed, lost); `_save_and_continue` saves blank fields unvalidated (app.py:2391-2417) |
| VC-02 | confirmed | prompts/extraction_prompt.txt: 75 lines, SHA-256 0600e2f015f9be98f1eaafda2daf55dffb2cf1faf3fb0b8417853acb17bcfa8d. Role and three-photo framing (1-7), Saudi header-stack hint (9-23), "Read ALL of the images carefully and extract these fields into one JSON object." (25), the eight keys with where-to-find hints (27-48), strict rules 1-5 (50-63), JSON shape (65-75); S-11 reads it with `git show v2-final:prompts/extraction_prompt.txt` |
| VC-03 | confirmed | Still present: rule 3 ends "If the abstract page is in Arabic, the abstract value MUST be Arabic; if a page contains both languages, include BOTH verbatim. Transcribe, never rewrite or summarize." (55-60), added by 45da6eb (V2 Step 18). In "ocr" mode the metadata call got no abstract image, so the clause was sent but inert |
| VC-04 | confirmed | config.py at `v2-final`: `OLLAMA_BASE_URL` (43) and `OCR_BASE_URL` (288) are hard-coded pod-proxy hosts on one pod (ports 11434 and 8000) with no env override; 4b243bb (2026-08-31) moved both to a new pod and kept the previous host as a comment (42); the commented local default (36) and `MIDAD_URL`'s default (338) are loopback. `MODEL_NAME` "qwen3-vl:32b" (57, no override); `OCR_TIMEOUT_SECONDS` 90 (307, env); `OCR_REQUEST_HEADERS` JSON content type plus a browser User-Agent (297-300); `MODEL_TIMEOUT_SECONDS` 360 (89); `MODEL_TEMPERATURE` 0.0 (83); `USE_STRUCTURED_OUTPUT` true (180, env); `USE_STREAMING` true (266, env); `DISABLE_THINKING` true (246, env); `OLLAMA_KEEP_ALIVE` "30m" (154, env); `OLLAMA_NUM_CTX` min(env, 8192) (106); `ABSTRACT_MODE` "ocr" (224, env); `OCR_IMAGE_EDGE_PX` 3200 (80); `MAX_IMAGE_EDGE_PX` 1600 (69); `EXPECTED_FIELDS` title, author, supervisor, year, college, department, abstract, language (356-365); `LANGUAGE_VALUES` arabic, english, mixed (368). Remaining env overrides: OLLAMA_API_KEY (default "ollama", NC-36), OLLAMA_NUM_CTX, OLLAMA_KEEP_ALIVE, USE_STRUCTURED_OUTPUT, ABSTRACT_MODE, DISABLE_THINKING, USE_STREAMING, OCR_TIMEOUT_SECONDS, MIDAD_URL, MIDAD_USERNAME, MIDAD_PASSWORD, MIDAD_HEADLESS. Comments at 12 and 32 promise an OLLAMA_BASE_URL override that does not exist (NC-25) |
| VC-05 | confirmed | The openai client sends no custom User-Agent: `_build_client` and `warm_up_model` build `OpenAI(base_url, api_key, timeout, max_retries=0)` without `default_headers` (core/extraction.py:401-416, 133-138); the browser User-Agent goes only on the OCR POST (`headers=config.OCR_REQUEST_HEADERS`, 331-336) |
| VC-06 | confirmed | A whole-item ExtractionError: `_extract_split` assigns `result["abstract"] = transcribe_abstract(...)` with no handler (core/extraction.py:249-250) and `_ocr_one_page` raises on a network error, a non-200 or a bad body (337-356), so call 1's metadata is discarded; app.py catches it and shows the message (app.py:1274-1283). The docstring (297-301) says the abstract stays None, which the code does not do (K-162) |
| VC-07 | confirmed | `_ensure_warm` runs once per session after the login gate (app.py:3018-3035, 3063-3064, 3082), shows «جارٍ تجهيز النموذج على الخادم… قد يستغرق هذا دقيقة عند أول تشغيل», keeps any failure in `warm_error` and sets `warm_done` regardless (no retry in that session). The catalog view then shows «⚠️ السيرفر غير متاح — يرجى تشغيل الـ pod أولاً.» (3089-3093), but upload and Extract stay enabled; each extraction then fails on its own call |
| VC-08 | different | `_derive_language` (core/extraction.py:649-734): Arabic letters = `str.isalpha()` characters in U+0600–06FF, 0750–077F, 08A0–08FF, FB50–FDFF, FE70–FEFF; Latin = A–Z, a–z, U+00C0–024F. Each script's share of the Arabic plus Latin letters ≥ 0.15 → "mixed"; otherwise the larger script ("arabic" on a tie, unreachable since a tie is mixed); no Arabic or Latin letter → None (the caller then falls back to the model's value, 606-610, which V3 drops). Letters of other scripts are ignored, not counted; tatweel (U+0640, category Lm) counts as Arabic. §2 and K-61 say "both scripts ≥ 15% of letters" and "Arabic only → arabic": the real denominator excludes other scripts, and a minority under 15% is ignored rather than undefined |
| VC-09 | confirmed | `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest --collect-only -q -p no:cacheprovider` → 205 = 8 parse_model_json + 23 normalize_language + 18 validate_and_fill + 15 derive_language + 32 abstract_metric + 40 auth + 24 auth_gate (the ledger's "22 gate + 2 dismiss" are both in tests/test_auth_gate.py) + 31 duplicates + 14 records_export. Streamlit AppTest (dropped, K-234): test_auth_gate.py, 24 items; pure Python: the other 181 (part B) |
| VC-10 | confirmed | Every listed module and folder exists at `v2-final` with the listed functions; public functions, line counts and dependencies are in part B |
| VC-11 | confirmed | `preprocess_image` (core/image_processing.py:61-104): `pillow_heif.register_heif_opener()` at import, silently skipped if the plugin is missing (41-46); `Image.open` on the bytes (any format Pillow reads; no allow-list, no pixel limit before decoding beyond Pillow's decompression-bomb default, no decode timeout) (89); `ImageOps.exif_transpose` (176); downscale only, so the long edge ≤ `max_edge_px` (default 1600), LANCZOS, sizes by `round()` (179-195); if `enhance` (default True): CLAHE on the L channel of LAB (clipLimit 2.0, tile 8×8), then Brightness 1.05 and Sharpness 1.3, through OpenCV and numpy (198-224); `convert("RGB")` (alpha dropped, not flattened on white) and JPEG quality 90 with Pillow's default subsampling and no EXIF or ICC argument (227-233); base64 text without a data-URL prefix. `preprocess_for_extraction` (107-152): metadata images 1600 px enhanced; abstract images 3200 px unenhanced in "ocr" mode, else 1600 px enhanced. No unit test; eval/verify_images.py only checks that every photo passes the default path |
| VC-12 | confirmed | Abstract pages are sent one by one in upload order (`images_b64[2:]`, core/extraction.py:241, 305-308) and joined with "\n\n", then the whole text is trimmed (312); each page text is trimmed and a blank page becomes "" (359), so a blank page vanishes from the join without an error |
| VC-13 | confirmed | 13 columns in order (core/records_export.py:65-79): رقم السجل (id), تاريخ الإضافة (created_at), العنوان, المؤلف, المشرف, السنة, الكلية, القسم, الملخّص, اللغة, رقم مداد (midad_record_id), الحالة, الخطأ. None → empty cell; status → مُستخرَج / مُرسَل / فشل and language → عربي / إنجليزي / مختلط, unknown codes raw (49-58, 82-95); created_at written as stored ("YYYY-MM-DD HH:MM:SS", local time), no date formatting; U+FEFF prefix, CRLF, stdlib csv (excel dialect). Values come from final_json (app.py:1779-1829); the name library-records-YYYY-MM-DD.csv is set in app.py:2368 |
| VC-14 | confirmed | core/database.py:27-37 and 48-56, and the real database (copy) holds the same DDL: records (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime')), extracted_json TEXT NOT NULL, final_json TEXT NOT NULL, midad_record_id TEXT, status TEXT NOT NULL, error TEXT) and users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL, display_name TEXT NOT NULL, created_at TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))), plus sqlite_sequence and sqlite_autoindex_users_1; created_at is "YYYY-MM-DD HH:MM:SS" on every row of both tables. `_connect` (71-82) sets no PRAGMA: journal mode delete, foreign keys off, Python's default 5 s busy timeout |
| VC-15 | confirmed | core/auth.py:48-59: n = 2^14, r = 8, p = 1, salt 16 bytes (`os.urandom`), dklen 64, maxmem 64 MiB in both `hash_password` (92-100) and `verify_password` (141-149); stored as "scrypt$n$r$p$<salt_b64>$<hash_b64>" (standard base64); verify takes n, r, p from the stored string, dklen = len(expected) and `hmac.compare_digest`, and fails closed on a malformed value or a ValueError |
| VC-16 | confirmed | core/duplicates.py: `SequenceMatcher(None, a, b).ratio()` (default autojunk, active on strings of 200+ characters) on `normalize()`d text (82-116). `normalize`: NFKC; Arabic-Indic and Persian digits → ASCII; strip U+0610–061A, U+064B–065F, U+0670, U+06D6–06ED and tatweel U+0640; fold أ إ آ ٱ → ا, ة → ه, ى → ي, ؤ → و, ئ → ي; punctuation → space; whitespace collapsed; casefold (K-121 omits NFKC and the ٱ, ؤ, ئ folds). Blank guard: `similarity` is 0.0 and `_similar_enough` False with a blank side; `find_duplicates` returns [] when the normalized title or author is blank (167-169); author compared before title (178-181); threshold 0.90 on both (47) |
| VC-17 | not found | No lenient scorer: run_eval.py has only exact match after trim + L1 (`_exact_match`, 85-87) and a case-insensitive language check (207-211); the one "lenient" in eval/ is docstring prose (eval/abstract_metric.py:142) |
| VC-18 | confirmed | `cer_accuracy` (eval/abstract_metric.py:188-200): empty reference → 1.0 if the output is empty too, else 0.0; otherwise 1 − Levenshtein/len(reference), clamped to [0, 1]. `abstract_cer_accuracy` (203-215) normalizes both sides (L1, whitespace collapse, L2) and returns None when both are empty ("correct-empty"). run_eval passes None for a failed item (213-215); items 13–15 (reference null) score None with an empty output and 0.0 ("invented an abstract") otherwise; a missing output against a reference scores 0.0 and counts in the mean, which covers only items with a reference (324-350). K-35 confirmed |
| VC-19 | different | 48 photos at `v2-final`, not 49: eval/item10/abstractEN.jpg was added in 8a47dba (V2 Step 7) and deleted in cd85237 (V2 Step 20); it survives only in history. All 48 are HEIF (HEVC) named .jpg, 9:16: 32 at 4536×8064, 15 at 3213×5712, 1 at 2268×4032 (item13 cover), 1.04–7.33 MB (`file`, `sips`). Two abstract pages on 01, 05, 06, 08, 09, 12: abstract1.jpg + abstractEN.jpg on 01, 06, 08, 09; abstract1.jpg + abstract2.jpg on 05, 12. expected.json: 'Engilsh' gone, language values lower case, the item01 placeholder gone; still present: item01's college (equal to K-73's value), "MSc" in item05's author, «عبد الله» spaced in item03's author and joined in item04's, English college names on 05, 07, 11, 12. Not in K-73: `year` is a JSON number in 05, 11, 12; every abstract reference is one line (no newline, so no page break); the bilingual references hold Arabic on 01, 09 and English on 06, 08 |
| VC-20 | confirmed | data/test_cover.png was added in 749803a (2026-06-08) and deleted in 63c1c83 (2026-06-11): not in `v2-final`, retrievable from history. eval/ tracks 83 files: 48 photos, 15 expected.json and 15 actual/ocr.json (real names and abstracts; 7+-digit numbers, likely student-ID lines (unverified), in the references of 01, 02, 03, 04, 10 and V2's outputs of 01, 02, 03, 10), 5 scripts. No other tracked image, database or CSV file; history also keeps eval/item10/abstractEN.jpg |
| VC-21 | different | Both files are committed (cd85237) but hold no pod or tunnel URL, at `v2-final` or in their one commit: _step20_connectivity.py reads `config.OLLAMA_BASE_URL` (41, 71) and _step20_spotcheck.py contains no URL. K-191 and NC-26 say they carry a pod URL; their removal in S-31 stands (pod-era throwaways). start_services.sh is not in the repository |
| VC-22 | confirmed | requirements.txt: streamlit==1.58.0, openai==2.41.0, pyperclip==1.11.0, playwright==1.60.0, pillow==12.2.0, pillow-heif==1.3.0, opencv-python-headless==4.13.0.92, requests==2.34.2, pytest==8.3.4; numpy unpinned (transitive; 2.4.6 in the venv). The V2 venv (Homebrew Python 3.13.5, venv/pyvenv.cfg) holds exactly these versions |
| VC-23 | confirmed | `git show v2-final:CLAUDE.md` and CLAUDE_V1.md: 358 lines, SHA-256 4633c1718d032619d04921c3e9201e5ce7ff6744051c4d4f86b0ff23749a63f0 |
| VC-24 | confirmed | `git show v2-final:CLAUDE_V2.md`: 791 lines, SHA-256 a2684fc3bdbb577a9ca12f0b0a91d420e7f23a1a25b74fb67c5ed23606d83223; on v3 it differs only by the 3-line banner (S-02) |
| VC-25 | confirmed | 6ca4c4f is only on main and step-05-health-check-order, not in `v2-final` (`git branch -a --contains 6ca4c4f`, `git merge-base --is-ancestor`) |
| VC-26 | confirmed | origin/v2 = 4b243bb = `v2-final^{}`, no commits after it; main = 17a9724, the merge of PR #19 from v2; the V2 step branches remain on origin |
| VC-27 | confirmed | 0 matches for "Failure scenarios" in CLAUDE_V1.md (the V1 CLAUDE.md of `v2-final`) |
| VC-28 | different | Null flags: `_enter_review` puts "f_<key>" in `null_fields` for each of the seven fields that came back None or blank (app.py:1316-1321); a field shows the empty state (tag «لم يُستخرج», placeholder «لم يُستخرج — يُرجى الإدخال يدويًا», amber border) only while it is in `null_fields` and still blank (1371-1399); in the done state a blank field reads «— لم يُدخَل —» (1412-1423). Copy: `_do_copy` copies the live value with pyperclip (the server's clipboard, NC-13), stores it in `copied_snapshot[key]` and queues the toast «تم النسخ ✓», or «تعذّر النسخ: …» on an exception (2442-2472); the label reads «نُسِخ ✓» while the value is non-blank and equal to the snapshot, so an edit reverts it to «نسخ» (1336-1339); a new extraction (1326) and `_reset` (2420-2439) clear the snapshot. Different from K-134: copying an empty field still shows the success toast |
| VC-29 | confirmed | `_load_records` (app.py:1779-1829): `get_all_records()` newest first; per row the seven fields and language from final_json (title and author "" when missing; an unreadable final_json reads as {}), plus id, created_at, midad_record_id, status, error and the Arabic date parts; a database error returns ([], message). Status labels: the records script (`LABEL`, app.py:2130) and records_export.STATUS_LABELS. The date formatter lives in app.py (1719-1777): «اليوم» or «أمس» with a 12-hour Arabic-Indic clock and ص/م, otherwise day, Gregorian month name in Arabic and year in Arabic-Indic digits; an unparseable value shows as stored |
| VC-30 | confirmed | 155 Arabic-bearing string literals in app.py (about 219 phrases once the CSS, markup and script templates are split), in 51 functions and constants; plus 3 OCR error messages in core/extraction.py (339-356) and the CSV headers and labels in core/records_export.py. Inventory method: an `ast` walk of `git show v2-final:app.py` collecting Arabic-bearing constants. Rewrite, never port: the local-processing claims (85, 1173, 1267-1268), the 2–3 minute timing (1173, 1268), the pod banner (3091), the warm-up spinner (3027), «السنة (هجري)» (109, 1620; the year is as printed since V2 Step 18), «≈ محوّل من ميلادي تقريبًا» (1403; never fires), «خطأ غير متوقع: {exc}» (1282, 3034; raw exception text), the upload hint «صيغ JPG وPNG حتى ١٠ ميغابايت» (1114; the uploader takes HEIC and WEBP and Streamlit's default 200 MB) |
| VC-31 | confirmed | eval/run_eval.py CLI (367-378): `--only ITEM…`, `--rescore` (scores saved artifacts: no model call, no warm-up); the mode comes from the ABSTRACT_MODE env var through config; output eval/itemNN/actual/<mode>.json = {item, abstract_mode, model_name, saved_at (UTC), error, result}, UTF-8 with ensure_ascii off and indent 2, overwritten on every run of that mode (153-177); the report goes to stdout only (259-364). eval/generate_drafts.py (`--force`, `--only`, `--structured`) writes model drafts of the eight fields to expected.json, skipping existing files unless `--force`, after a warm-up and with the draft-only JSON salvage (not ported, K-89) |
| VC-32 | confirmed | Copy of the real database (deleted afterwards): user_version 0, journal mode delete, UTF-8, 16 pages of 4,096 bytes; tables records (9 rows, ids 1–9), users (1 row) and sqlite_sequence; midad_record_id and error are null on all 9 rows; every extracted_json and final_json is valid JSON with the eight keys; `year_converted` (bool) is in 6 of 9 extracted_json rows and in no final_json row; every row has status "extracted" |
| VC-33 | not found | No committed Tier 3.5 regression suite: tests/ holds 10 files and the only AppTest file is tests/test_auth_gate.py (V2 Step 23); "Tier 3.5" appears only in CLAUDE_V2.md (Steps 13–17, absorbed into V2 Step 22) |
| VC-34 | confirmed | DesignV2/ (README.md, Library Tool - Refined.html, brand-refined.css, brand-refined.js, image-slot.js) and design_handoff_accounts/ (README.md, Library Tool - Accounts.html, auth-refined.css, auth-refined.js) are present and every local reference in them resolves; their only external host is one Google Fonts import (DesignV2/brand-refined.css:7). static/fonts/: 12 woff2 files (IBM Plex Sans Arabic 300–700, Arabic and Latin subsets; IBM Plex Mono 500 and 600, Latin), 267,388 bytes (K-148's 284 KB is the on-disk size); no Aref Ruqaa file anywhere in the working tree |
| VC-35 | confirmed | actual/ocr.json holds one joined abstract per item (`result.abstract`), saved on 2026-07-20 by qwen3-vl:32b in "ocr" mode. Page boundaries are recoverable: each two-page abstract contains exactly one "\n\n" and no single-page abstract contains one, so a split yields as many pages as images (page 1 Arabic and page 2 English on 01, 06, 08, 09; both English on 05, 12). 17 of the 18 abstract pages have a V2 output, 8 of them Arabic (page 1 of 01, 06, 08, 09; 02, 03, 04, 10). item07's July output holds no abstract: result null, error "The model returned an empty response." (call 1 failed, so the OCR never ran) |

### Part B — Port map (AC-2)

Every artefact the ledger marks PORT-CODE, plus the test files and the folders VC-10 lists. Destinations follow §4.2;
module names marked "proposed" are for the spec round of the step named.

| V2 artefact (lines) | Ledger | Public API | Depends on | V2 tests (collected items) | V3 destination · step | NC items inside; port notes |
|---|---|---|---|---|---|---|
| core/extraction.py (734); ported part only: `_validate_and_fill` 567-612, `_clean_text` 615-622, `_derive_language` with `_count_scripts`, `_in_ranges` and the range constants 649-734 | K-59, K-61 (K-66 KEEP-RULE) | ExtractionError, extract_fields, warm_up_model (none ported as is); the ported helpers are private | ported part: config.EXPECTED_FIELDS (→ MetadataV1 keys); file: openai, requests, json, re, time, config | test_derive_language 15 (unchanged); test_validate_and_fill 18 (6 change or drop: year_converted ×5, language fallback ×1; the key set becomes MetadataV1's); test_parse_model_json 8 and test_normalize_language 23 dropped with K-58 and K-60 | backend/libtool/extraction/validators.py (proposed) · S-08 | Not ported: NC-01 (437-440), NC-02 (366-378, 441-442), NC-03 (334), NC-04 (110-161), NC-05 (406-416), NC-06 (438), NC-07 (59-65, 240-241), NC-08 (94-107; silent fallback to inline 105-107), NC-09 (414), NC-10 (469-526), NC-22 (594-598, inside `_validate_and_fill`), NC-24 (190-192), NC-32 (297-301), K-58 (529-564), K-60 (625-646; the fallback call 606-610) |
| core/image_processing.py (233) | K-69 | ImageProcessingError, preprocess_image, preprocess_for_extraction; private _to_bytes, _correct_orientation, _resize_to_max_edge, _enhance_legibility, _encode_base64_jpeg | Pillow (Image, ImageOps, ImageEnhance), pillow_heif (optional), OpenCV, numpy, base64, io, config | none (eval/verify_images.py only) | backend/libtool/images/ · S-09 | NC-11 (default 1600 px: 63, 180), NC-12 (enhance=True by default: 64), NC-08 (141-143), NC-07 (positional [metadata…, abstract…]: 107-152). Port orient, resize (LANCZOS, never enlarge) and encode; `_enhance_legibility` only behind a pre-registered A/B (OpenCV and numpy would be new dependencies, R-26); part C1 |
| core/database.py (390) | K-92, K-93, K-100 | DatabaseError, init_db, save_record, update_record_status, get_all_records, account_exists, get_account, create_account, verify_credentials, update_display_name, set_password, change_password; STATUS_EXTRACTED, STATUS_SUBMITTED, STATUS_FAILED; DDL 27-37, 48-56 | sqlite3, config, core.auth | test_auth storage group, 15 (test inventory below); test_auth_gate indirectly | DDL → the user_version 0 baseline in backend/libtool/db/ · S-18; record functions → backend/libtool/records/ · S-23; account functions → backend/libtool/auth/ · S-19 | No NC item. K-101 (no user_id) is superseded by D-19, so test_records_table_untouched_by_auth (it asserts the 7 V2 columns) changes in S-18; K-100's "update_password" is `set_password` plus `change_password`; one connection per call, no PRAGMA (VC-14) |
| core/auth.py (157) | K-103, K-108 | is_valid_username, is_valid_password, hash_password, verify_password; MIN_PASSWORD_LENGTH 6, USERNAME_PATTERN ^[a-zA-Z0-9._-]{3,}$ | stdlib only (base64, hashlib, hmac, os, re) | test_auth pure group, 25 (11 functions, including test_hash_does_not_contain_the_plaintext and test_auth_module_has_no_database_import) | backend/libtool/auth/passwords.py (proposed) · S-08; used by S-19 | No NC item; part C7 (maxmem) |
| core/duplicates.py (183) | K-121, K-122, K-123 | normalize, similarity, find_duplicates; DUPLICATE_THRESHOLD 0.90 | stdlib (difflib, re, unicodedata) | test_duplicates 31 (25 functions; its real rows stay under the R-10 exception) | backend/libtool/records/duplicates.py (proposed) · S-08; used by S-23 | No NC item (difflib here is the duplicate rule, not NC-20's abstract metric) |
| core/records_export.py (115) | K-127 | records_to_csv; BOM, LINE_TERMINATOR, STATUS_LABELS, LANGUAGE_LABELS, COLUMNS | stdlib (csv, io) | test_records_export 14 | backend/libtool/records/export_csv.py (proposed) · S-08; served by S-23 | No NC item; its Arabic headers and labels live in the backend (I-44) |
| scripts/reset_password.py (116) | K-107 | main (`--show`); private _print_account, _prompt_new_password | argparse, getpass, config, core.auth, core.database (get_account, set_password) | none (test_auth::test_set_password_is_the_admin_reset_path covers `set_password` only) | backend/scripts/reset_password.py · S-19 (moved from S-08: it needs the account storage of S-18 and S-19) | No NC item |
| eval/abstract_metric.py (215) | K-75, K-77 | strip_combining_marks, fold_arabic_letters, collapse_ws, normalize_basic, normalize_for_scoring, levenshtein, cer_accuracy, abstract_cer_accuracy | stdlib (re, unicodedata) | test_abstract_metric 32 (15 functions) | backend/evals/ scorers · S-08 (proposed: `levenshtein` and `cer_accuracy` in a shared pure module, since S-23's correction telemetry also needs 1 − CER, §3.6; the normalizers stay scoring-only, R-17) | No NC item. `normalize_basic` is trim + L1 without internal whitespace collapse (V2 collapses only the abstract operand), so S-12's field_strict@v1 adds the collapse that §3.2 puts in L1 |
| eval/run_eval.py (425) | K-79, K-89 | main; CLI `--only`, `--rescore` | abstract_metric, eval_common, core.extraction, core.image_processing, config, difflib, statistics | none | backend/evals/ runner · S-12 (or S-04 if it builds the runner first) | NC-07 (138), NC-04 and NC-21 (warm-up, 395-400), NC-20 (legacy difflib, 90-108), NC-08 (one output file per mode, 175). Carry the ideas (rescore without calls, per-item records, honest denominators), not the layout: V2 overwrote actual/<mode>.json, §3.5 never overwrites |
| eval/eval_common.py (288) | K-89 | ItemRun, warm_up_model, iter_item_dirs, gather_images, run_item, run_item_draft | config, core.extraction, core.image_processing, openai (local import) | none | backend/evals/ · S-12 (item discovery only; the manifest replaces the name sort) | NC-04 and NC-21 (82-117, 176-288), NC-24 (224-225), NC-01 and NC-06 (230-233). `run_item` sends every image at 1600 px enhanced, unlike run_eval and the app (a K-173 case inside V2's tooling); `gather_images` orders cover, inner, then abstract* by name (abstract1 < abstract2 < abstractEN) |
| eval/verify_images.py (157) | K-89 | main | Pillow, core.image_processing | none | S-09's "every eval photo normalizes" [integration] | Checks V2's default path only (1600 px enhanced) |
| eval/generate_drafts.py (162) | K-89 | main | eval_common, config | none | not ported (K-89) | Draft salvage and structured drafts (NC-21) |
| prompts/extraction_prompt.txt (75; SHA-256 0600e2f0…bcfa8d) | K-36, K-37, K-55 | — | read per call by config.load_extraction_prompt (374-384, UTF-8) | none | S-11 draft prompt v0 (backend/libtool/extraction/prompts/, §4.4) | NC-23 (55-60); the abstract and language keys (K-42), the JSON-only and no-fences rules (51-52, 65-75) and the three-photo framing (3-8) do not fit MetadataV1 under structured outputs. Keep the header-stack hint (9-23), the per-field definitions (28-46), the null rule (53-54), no-translate (55-58), year as printed (36-41, 61-62) |
| prompts/abstract_prompt.txt (27; SHA-256 c8b65913c380aeeaccb9353115dc78d54bd72de2963118082757cd5324ad67d7) | K-43 | — | config.load_abstract_prompt (387-397) | none | S-11 abstract prompt v0 | Rules 1–5 as written (9-22); rule 6 (23-25) restated for the schema's text field (§4.4); K-43 says 28 lines |
| eval/item01–15 (83 files) | K-71, K-79, K-80 | — | — | — | stays in eval/ as ds@v1 (§4.2); S-12 adds manifest.json and ds@v2 (I-05) | Parts C4, C5 |
| tests/ (9 test files, conftest.py) | K-104; "each with its V2 tests" | — | pytest 8.3.4; conftest.py only puts the project root on sys.path | 205 | test inventory below | The AppTest file is dropped (K-234) |
| DesignV2/ (5 files, 2,407 lines) | K-146 | — | — | — | tokens → frontend/src/styles/ · S-25 (reference only) | brand-refined.css:7 imports Google Fonts: not carried (§4.10: fonts self-hosted, no third-party requests); mock data stays out (K-131) |
| design_handoff_accounts/ (4 files, 1,145 lines) | K-115 (KEEP-RULE) | — | — | — | reference for S-26 | — |
| static/fonts/ (12 woff2, 267,388 bytes) | K-148 (KEEP-RULE) | — | — | — | S-25: IBM Plex Sans Arabic from the §4.15 @fontsource pin; IBM Plex Mono from these files or a pinned package | No Aref Ruqaa file (I-17) |

Test inventory (205 collected, 205 passed): S-08 ports 117 items unchanged (abstract_metric 32, derive_language 15,
duplicates 31, records_export 14, the pure group of test_auth 25) and adapts 18 (validate_and_fill). S-18, S-19 and S-23
take the 15 storage items of test_auth; three of them are K-104's mechanical rules for S-19
(test_password_never_stored_in_plaintext, test_returned_account_never_includes_the_password_hash,
test_only_one_account_per_device), and test_records_table_untouched_by_auth changes in S-18 (D-19). Dropped, 55:
test_parse_model_json 8 (K-58), test_normalize_language 23 (K-60), test_auth_gate 24 (AppTest; S-26 re-implements its
behaviours in the browser, including K-104's overclaim scan, test_no_security_overclaim_anywhere).

### Part C — V2 facts that bear on the Claude-era plan

- C1 Images (S-09, D-33). All 48 photos are HEIF and 9:16. Resized to a 2576 px long edge each is 1449 × 2576 px =
  ⌈1449/28⌉ × ⌈2576/28⌉ = 52 × 92 = 4,784 visual tokens, exactly the high-resolution cap, so for a full photo both
  limits bind together and any page crop lowers the count; 32 photos have an 8064 px long edge, above the API's 8000 px
  maximum. V2's per-slot sizes (metadata 1600 px enhanced; abstract 3200 px unenhanced, for PP-OCRv5) do not carry: 3200
  px is above the 2576 px tier and the OCR resolution sweep (K-50) says nothing about Claude. S-09 ports orientation,
  downscaling and encoding, and adds what V2 lacked: a type allow-list by content, a pixel limit before decoding, a
  decode timeout, an explicit metadata strip, alpha flattened on white, the page crop, the token cap and thumbnails. V2
  skipped HEIF support silently when the plugin was missing; a required decoder checked at startup fits R-23. V2
  decoded with pillow-heif 1.3.0, the comparison point for D-28.
- C2 Config by host kind (S-07, S-10). V2's two endpoints were hard-coded pod-proxy hosts without the env override that
  its comments promise (NC-25); V3 reads PROVIDER_BASE_URL and every tunable from typed settings (R-23). V2's 360 s model
  timeout and 90 s OCR timeout were tuned to the pod proxy's cut of about 100–120 s (NC-09, K-226); §4.6 derives V3's
  from measurement (450 s† until S-04). Temperature 0.0 is never sent to Claude (400, §4.5); thinking switches,
  streaming, keep-alive, context size and the abstract mode are not carried (NC-01, NC-02, NC-06, NC-08, NC-10).
- C3 Pins (S-07). V3's backend lock shares only Pillow with V2 (12.2.0 there, 12.3.0 in §4.15); pillow-heif 1.3.0 gives
  way to D-28's choice (pi-heif 1.4.0 or pillow-heif 1.8.0); pytest 8.3.4 becomes 9.1.1; OpenCV and numpy return only if
  a measured CLAHE A/B is adopted (new dependencies, R-26); openai, requests, streamlit, pyperclip and playwright are not
  carried. The V2 venv runs Homebrew Python 3.13.5, so the python.org 3.14.9 install leaves it untouched (D-24).
- C4 Abstract per page (§3.3, §3.4; S-04, S-12, S-37). V2's outputs are joined but recoverable per page (VC-35): B_abs
  can use the 17 pages with a V2 output and B_abs_ar the 8 Arabic pages once ds@v2 holds per-page references, so the
  fallback of §3.3 to items 02, 03, 04 and 10 is not needed. The ds@v1 references are not per page: one line per item
  without a page break, one language on the bilingual items (Arabic on 01 and 09, English on 06 and 08) and two English
  pages run together on 05 and 12. Per-page scoring, which the catastrophic page-runs of §3.4 need, therefore works on
  ds@v1 (S-04, S-37) only for the single-page items 02, 03, 04, 07, 10, 11 and the reference-language page of 01, 06,
  08 and 09; 05 and 12 need a page boundary (for the S-04 spec round). B_meta's subset: the 12 items with valid V2
  metadata (all but 03, 07 and 12).
- C5 Dataset (§3.1; I-05). 48 photos at `v2-final` (VC-19); the 49th, item10's abstractEN.jpg, survives in history
  (8a47dba). Defects beyond §3.1's list: `year` stored as a number in 05, 11 and 12; one-line abstract references.
  Still present: item01's college and the conventions of K-73.
- C6 Language rule (§2; I-04). The exact V2 computation is VC-08's answer; §2's wording differs in the denominator and
  in the minority rule.
- C7 Passwords (S-08, S-19). V2 hashes at n = 2^14 with maxmem 64 MiB in both functions. §4.10's target (N = 2^17,
  r = 8) needs 128 MiB, so a port that raises N must raise maxmem in `verify_password` as well, or every new hash fails
  closed at login (`verify_password` returns False on the ValueError). Existing V2 hashes keep verifying, since the
  parameters are read from the stored string, and are rehashed on login (§4.10).
- C8 Ledger statements that are wrong at `v2-final` (the ledger is append-only; every V3 home stands):
  - K-27, K-33 and the data flow of `[V2 FINAL STATE]`: the shipped upload screen has exactly three single-file slots
    (cover, title page, one abstract page), all required before Extract is enabled (app.py:69-73, 1134-1139,
    1161-1176); two abstract pages, and items without an abstract page, reached extract_fields only through
    eval/run_eval.py.
  - K-32 and K-157: the «بدون عنوان» / «بدون مؤلف» placeholders and the required-fields banner are not in `v2-final`
    (VC-01); S-28 and S-29 keep them as V3 requirements.
  - K-43: abstract_prompt.txt has 27 lines. K-71 and K-34: 48 photos (VC-19). K-72: three references store `year` as a
    number. K-100: `set_password` and `change_password`, no `update_password`. K-148: 267,388 bytes of fonts (284 KB on
    disk). K-227 and NC-03: the constant is OCR_REQUEST_HEADERS. K-191 and NC-26: no pod URL in the _step20 files
    (VC-21). K-134: success toast on an empty copy (VC-28).
  - K-141 and NC-30: the generic «…تأكد من وضوح الصور» message and the «إدخال البيانات يدويًا» button are not in
    `v2-final`; the banner shows «⚠️ تعذّر استخراج البيانات:» with the error text and «يمكنك المحاولة مرة أخرى — الصور
    محفوظة.» (app.py:1098-1103).

### Part D — Runs and precautions

- V2's suite, under this step's exception to R-25. Before running: the tests touch only `tmp_path` databases
  (tests/test_auth.py:24-28, tests/test_auth_gate.py:41-45; every app or database test takes `temp_db` directly or
  through `account`, checked with an `ast` walk), and the gate tests skip the warm-up by seeding `warm_done`
  (tests/test_auth_gate.py:49-52), so no network call. `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest
  --collect-only -q -p no:cacheprovider` → 205 collected; the same with `-q` → 205 passed in 12.27 s (the console
  scripts still fail, I-38). data/library.db before and after: SHA-256
  c265d3bd144d04fd9ba214d5140bbd8352acf05c70c3b14a080c4fd59f46158d, mtime 2026-08-29 16:35:39, 65,536 bytes, no -wal or
  -journal file: unchanged, and equal to S-01's values. `git status --short` and the list of ignored files: unchanged.
- The real database: copied into the session's scratchpad folder outside the repository, opened read-only
  (`mode=ro&immutable=1`); schema, counts and key names only (VC-14, VC-32); the copy deleted; the original unchanged.

### Conclusion and next steps

- The inputs of the port are confirmed: the pure modules S-08 ports exist as the ledger says, with 117 test items to
  keep unchanged and 18 to adapt; the reset script belongs to S-19 (outline corrected).
- Later specs read: C1 for S-09 and D-33; C2 and C3 for S-07 and S-10; C4 for the S-04, S-12 and S-37 spec rounds; C5
  for I-05; C6 for I-04; C7 for S-08 and S-19.
- Raised to the owner in the S-05 report: the §3 facts (C4, C5) and the §2 wording (C6); I-43 and I-44 added.

## [I-44 CLOSED] 2026-10-24 — The CSV's Arabic headers are export-format data in the backend

Row at closing (added and closed in the same session, S-05):
| I-44 | question | L | The CSV export (V2's core/records_export.py, ported in S-08 and served by S-23 per §4.9) keeps the Arabic headers and the status and language labels in the backend, while R-09 and D-23 keep staff-facing Arabic text in the frontend catalog | owner, at the S-23 spec round: treat the CSV's Arabic text as export-format data (as §4.9 plans; recommended) or take it from the catalog | S-23 |

Answer (owner, 2026-10-24): the CSV's Arabic headers and labels are export-format data and may live in the backend;
R-09 and D-23 cover UI messages, not file formats. The details (the exact headers and how they match Midad's columns)
are decided at S-23; I-10 carries them, so no open row is kept here.

## [DOC r5] 2026-10-24 — S-05 build: kickoff (S-36 Done; S-03 archived; owner answers); the V2 inventory

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-05-v2-inventory at cc8a588, equal to `origin/v3`, clean,
  docs at r4. `git fetch`: S-36's PR #21 is merged into `v3` (merge commit cc8a588, 2026-10-23, naming
  v3-step-36-claude-provider); no step In progress and no other step In review.
- State changes:
  - S-36 In review → Done (Merged: PR #21 · cc8a588 · 2026-10-23).
  - S-05 Planned → In progress → In review; header Now S-05 (In review), Next S-04 (the lowest-# Proposed or Planned
    step that is not an owner step; it waits on S-09, S-10 and S-11).
  - I-33 and I-37 closed (`[I-33 CLOSED]`, `[I-37 CLOSED]`); I-43 (debt) and I-44 (question) added.
- Archival and compaction (items 9 and 12; the lint warned at 116,987 bytes): with S-36 Done, §9 held two Done specs,
  S-03 and S-36; item 12 archives every Done spec except the most recent, so `[S-03 RECORD]` (30 lines) moved verbatim,
  byte-equal to §9 lines 886–915 at cc8a588 (SHA-256 268854d4ee65c59a609177d7ad4f7e7ecd2f5c48995c2be12cd8e66d5fb772b6).
  CLAUDE_V3.md was 114,366 bytes after the move, under the 115 KB warning, so no further block moved.
- Owner answers (owner, 2026-10-24), recorded as given:
  - I-37: an off-machine copy of data/library.db exists in the old project folder on the iCloud-synced Desktop, kept
    until the copy is moved elsewhere; closed (`[I-37 CLOSED]`). Claude Code did not open or read that copy.
  - Python 3.14.9 is installed from the python.org macOS installer, with Install Certificates run: recorded in D-24's
    row, §4.15 and the §7 owner queue. Seen read-only by Claude Code: /Library/Frameworks/Python.framework/Versions/3.14
    reports Python 3.14.9, and its etc/openssl/cert.pem links to certifi's cacert.pem (both dated 2026-10-24).
  - I-36 ("disk space has been freed; close it"): not closed. Stop and report under R-06 for this item only, because
    the premise is not borne out: `df -h` shows 3.8 GiB available on the data volume (98% used), and Foundation's
    important-usage capacity, which counts purgeable space, shows 4.5 GiB, against about 3.6 GiB on 2026-10-16; there
    are no local snapshots. The row now records the owner's report and the measurement; the owner decides (report).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.15; D-24 (wording); §6 rows S-05 and S-36; §6 outlines S-08
  and S-19 (corrected); §7 owner queue; I-04, I-05 and I-36 (updated); I-43 and I-44 (added); I-33 and I-37 (closed);
  §9 S-03 (archived), S-05 (STATUS) and S-36 (Merged line). This file: `[S-03 RECORD]`, `[I-37 CLOSED]`,
  `[I-33 CLOSED]`, `[S-05 FINDINGS]` and this entry.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-08 outline no longer ports the reset script, and its test
  count cites the S-05 port map; the S-19 outline ports the script, because V2's version calls `database.get_account`
  and `database.set_password`, the account storage V3 builds in S-18 and S-19 (K-107's home "S-08 port" now resolves
  to S-19). I-04 notes V2's single required abstract page and points at the exact language rule; I-05 adds the year
  numbers and item10's deleted second abstract image.
- Ledger: `[S-05 FINDINGS]` part C8 lists the ledger statements that are wrong at `v2-final` (K-27, K-32, K-33, K-34,
  K-43, K-71, K-72, K-100, K-134, K-141, K-148, K-157, K-191, K-227, NC-03, NC-26, NC-30 and the data flow of
  `[V2 FINAL STATE]`). The ledger is append-only and no V3 home changes.
- Raised to the owner in the report, not applied: the §3 facts (`[S-05 FINDINGS]` C4 and C5: 48 photos, the year
  numbers and one-line references, V2's outputs recoverable per page) and the §2 language wording (C6).
- Dismissed:
  - dismissed: porting V2 behaviours that V3 requirements already replace — the success toast on an empty copy and the
    «عربي» default for a null language (app.py:1310, 2401) (§4.13 copy and null states), raw exception text in
    «خطأ غير متوقع: …» (R-16), the docstring that says the abstract stays None after an OCR failure (§4.4 partial
    results), config comments that promise env overrides (R-23), the design bundle's Google Fonts import (§4.10).
  - dismissed: separate I-rows for the per-step port notes of `[S-05 FINDINGS]` parts B and C (for example `run_item`'s
    1600 px path, `normalize_basic`'s whitespace, the maxmem of C7) — each names its step, whose spec round greps
    this file for its ID.
  - dismissed: the merged step branches still on origin (v3-step-02-bootstrap, v3-step-36-claude-provider) — cosmetic;
    the owner may delete them on GitHub.
  - dismissed: the first baseline lint of this session ran on the V2 venv's python3 (the shell had the V2 venv active,
    I-43) — the lint uses the standard library only and imports nothing from V2; later runs used /usr/bin/python3.
- Size at the end: CLAUDE_V3.md 117,224 bytes, 2,224 over the item 7 warning: the next kickoff's item 12 archives S-36
  once S-05 is Done.
- Follow-up in the same session (the owner's answers to the S-05 report, 2026-10-24; nothing had been committed),
  recorded as given:
  1. I-36 stays open. The owner deals with it before the UI phase, not before S-07: S-07 needs well under 1 GB and the
     measured free space is 3.8–4.5 GiB. Its gate moves from "before S-07" to "before S-24" in the I-36 row and in the
     §7 owner queue, the only places that stated it: the S-07 outline, S-07's Depends cell and the P0 and P1 exit
     criteria never named it, and the "before S-07" of `[DOC r4]` stays as history. The Python 3.14.9 prerequisite of
     S-07 stays as it was (D-24, §4.15 and its own item at the head of the owner queue). Once S-05 merges, S-07 is the
     first startable step; Next stays S-04 by the §6 rule.
  2. The §3 eval-set facts are corrected from `[S-05 FINDINGS]` (VC-19, VC-35): §3.1 states 48 photos at `v2-final`,
     with item10's abstractEN.jpg in git history only; ds@v1's known defects add `year` stored as a number in 05, 11
     and 12, the one-line abstract references without a page separator and the language each bilingual reference
     holds; in §3.3, B_abs_ar covers the 8 Arabic pages instead of the 4 single-language Arabic items, B_abs the 17
     pages with a V2 output and B_meta the 12 items with valid V2 metadata. I-05 lists the new defects; restoring
     item10's abstractEN.jpg stays an open owner question there.
  3. §2's language rule is not reworded: one pointer says the exact V2 rule (characters outside Arabic and Latin not
     counted; a script below 15% ignored) is recorded in `[S-05 FINDINGS]` VC-08 and that the wording is amended under
     I-04 (field-contract@v1); I-04 carries the same item.
  4. I-44 is closed (`[I-44 CLOSED]`): the CSV's Arabic headers and labels are export-format data, allowed in the
     backend; R-09 and D-23 cover UI messages, not file formats; the exact headers and their match to Midad's columns
     are decided at S-23. Closed rather than kept open: its question is answered, and I-10, which already blocks S-23
     and tracks the 13 CSV columns, now carries those details, so a second open row would duplicate it. A clarifying
     clause for R-09 is proposed in the report and not applied.
  5. The reset-script move from the S-08 to the S-19 outline is confirmed. The S-19 outline now also names the
     password trap: raising the scrypt cost to §4.10's N=2^17 raises maxmem in `verify_password` with it
     (`[S-05 FINDINGS]` C7).
- State changes (follow-up): I-44 added and closed in this session; I-36's gate moves from before S-07 to before S-24.
- IDs changed (follow-up): CLAUDE_V3 §2 (language row), §3.1, §3.3, §6 outline S-19, §7 owner queue; I-04, I-05,
  I-10 and I-36 (updated); I-44 (closed); §9 S-05 (STATUS updated). This file: `[I-44 CLOSED]`, placed before this
  entry as `[I-41 CLOSED]` was in S-36, and this follow-up.
- Size at the end of the follow-up: CLAUDE_V3.md 118,146 bytes, 3,146 over the item 7 warning: the next kickoff's
  item 12 archives S-36 once S-05 is Done.
- Second follow-up in the same session (the owner's answers to the four points flagged in the follow-up report,
  2026-10-24; nothing had been committed), recorded as given:
  1. Password trap in S-08 too: the password functions are ported in S-08, so the S-08 outline names the same trap
     (raising the scrypt cost to §4.10's N=2^17 raises maxmem in `verify_password` with it; V2 passes 64 MiB;
     `[S-05 FINDINGS]` C7) and adds a test to its scope: a hash made at N=2^17 verifies and a wrong password fails. The
     S-19 outline keeps a short clause that points to S-08 instead of repeating the trap (Claude Code's choice: one
     place owns the fix and its test).
  2. I-36 stays a soft gate exactly as now (owner queue "before S-24"; row "before S-24 and again before S-25"); no
     Depends or Blocks change.
  3. R-09 takes the clause proposed in the follow-up report, unchanged: "…lives only in the frontend copy catalog;
     export file formats (the CSV's Arabic headers and labels) are data owned by the backend export module (owner,
     2026-10-24)."
  4. The done Python 3.14.9 item leaves the head of the §7 owner queue, which now starts with the S-06 visit; the
     install stays recorded in D-24 and §4.15.
- IDs changed (second follow-up): CLAUDE.md R-09; CLAUDE_V3 §6 outlines S-08 and S-19, §7 owner queue, §9 S-05
  (STATUS: Rules/decisions names R-09). No state change.
- Size at the end of the second follow-up: CLAUDE_V3.md 118,328 bytes, 3,328 over the item 7 warning: the next
  kickoff's item 12 archives S-36 once S-05 is Done. CLAUDE.md 18,630 bytes and 119 lines, inside its budget.

## [S-36 RECORD] 2026-10-29 — archived verbatim from CLAUDE_V3 §9 at the S-07 spec kickoff (r6)

### S-36 — Bind the docs to Claude (Anthropic) as the only model provider
Type: docs · Phase: P0 · Branch: v3-step-36-claude-provider · Depends on: S-02 · Decision output: D-30 to D-34 (they
supersede D-02, D-06, D-12, D-15, D-16 and D-17)

Goal: after S-36 the docs bind Claude (Anthropic) everywhere: provider, the models compared, request contract, image
limits, errors, costs and the owner's Console setup; no binding text still requires OpenAI; S-04's evaluation design
waits for its own spec round.
Why now:
- Observed: the owner switched the model provider from OpenAI to Claude (owner, 2026-10-19, explicit; `[DOC r3]`
  decision a); D-02's revisit trigger "the owner asks" fired (R-08). The owner then answered the spec-round questions and
  replaced `[DOC r3]` decisions c and d: Sonnet 5.5 and Opus 5.5 are compared by numbers (owner, 2026-10-19 and
  2026-10-23; `[DOC r4]`).
- Observed: 95 lines in CLAUDE.md (6) and CLAUDE_V3.md (89) name OpenAI, its models, API, parameters or prices (AC-2
  grep at r3; impact map, `[S-36 FINDINGS]` part A); S-04, the next step, would follow them as written.
- Observed (third party, results 2026-10-07; part C, F22): the only public Claude number on Arabic printed pages is
  Opus 5.5 on 10 real scans, one run (CER 2.8% normalized, 6.6% raw); there is none for Sonnet 5.5.
Decided (binding for this step):
- The owner decisions a, b, e, f and g of `[DOC r3]` and those of `[DOC r4]` (2026-10-19; 1–23 of 2026-10-23), which
  replace c and d. S-03 is done (owner, 2026-10-23; results in its STATUS).
- Decision rows: D-30 (supersedes D-02) and D-31 (supersedes D-06), Accepted; D-32 (supersedes D-12 and D-16),
  Accepted (decision 1); D-33 (supersedes D-15) and D-34 (supersedes D-17), Proposed (decide at S-09 and at S-10).
  Each has a `## [D-nn]` record with a Supersedes line; superseded rows keep their text and read "Superseded (by
  D-nn)". Every Rejected item of a superseded row reappears in its successor (Surya OCR 2: never re-propose), except
  items about OpenAI models and APIs, which `[DOC r4]` lists as moot under D-30. D-30's exit path (a)–(d) is in its
  row, (b) now claude-fable-5-1 only and (d) reopening the provider decision; server-side fallbacks join its Rejected
  list (decision 3). Wording edits: D-05, D-10, D-13 (trigger, decision 5), D-18, D-24 and the lock-in table; D-25's
  row stays (its record's screen, selection and tie-break are replaced by D-31 and §3.4).
- CLAUDE.md: R-11 (decision 4), R-14, R-19 (cites D-34), R-24, R-25, R-32 and the §4 live/stub row.
- CLAUDE_V3: every part A row applied as adjusted by the decisions, or listed in `[DOC r4]` with its reason; §3.4 the
  S-15 rule (decisions 6–10), cost report-only and the catastrophic counts (8); §4.4 the page crop (15) and a
  script-mismatch rule that never hides a bilingual thesis's second-language page; §4.5 the D-32 contract; §4.6 the
  timeout rule (20); §4.13, S-27 and S-28 progressive delivery (12); S-04 back to Proposed with an outline and its §9
  spec removed; S-37 added; S-14 to S-16 per the decisions; I-03, I-06, I-09, I-18 (13), I-22, I-27, I-28 and I-32
  updated, I-39, I-40 and I-42 added, I-41 added and closed (S-04 after S-09 to S-11, owner, 2026-10-23); S-06 items 1
  and 3. External facts come from part C or are verified on Anthropic's
  pages and dated in `[DOC r4]`; unverified stays marked.
- Doc lint item 6: api.anthropic.com always allowed next to api.openai.com; every `[DOC rN]` entry's "Documentation
  domains" line read; the missing-line warning names all entries. The S-02 spec keeps its text (Done).
- Kickoff: the size warning compacts §9 (CLAUDE.md §5 item 12; S-01 first). Ledger rows: none names S-36; rows homed to
  the superseded D-rows resolve through D-30 to D-34, and class RE-VALIDATE now means re-measure with Claude.
Open for proposal: wording; anything part A missed; the minimal script-mismatch rule; the exact catastrophic counts.
Out of scope: code, prompts, schemas, the eval set, `.claude/settings.json`; S-04's evaluation design (its own spec
round); edits to HISTORY entries other than new ones; Done specs; any model call.
Acceptance criteria:
- AC-1 [static] `python3 tools/check_docs.py` passes with no item 6 warning for a host on any "Documentation domains"
  line; seeded copies under tools/ (deleted afterwards) show: a host listed only in a later `[DOC rN]` line → no warning;
  an unlisted host → one warning; api.anthropic.com → no warning; a synthetic `sk-ant-` string of 24 characters → failure.
- AC-2 [static] `grep -n -E 'OpenAI|openai|OPENAI|gpt-6|GPT-|Luna|Sol\b|Astra|astra|Responses|store=false|detail|
  verbosity|patch|reasoning\.effort|max_output_tokens|output_parsed|X-Client|cache_write' CLAUDE.md CLAUDE_V3.md` (one
  pattern; the owner's list plus the upper-case and parameter names it misses): every remaining hit is history (a
  Superseded row, a Done spec, exit option (d), a rejected alternative) or is listed in the report with its reason.
- AC-3 [static] Each superseded row reads "Superseded (by D-nn)"; each new D row has a HISTORY record whose Supersedes
  line names its predecessors; every Rejected item of a predecessor appears in its successor or in the moot list.
- AC-4 [static] A fresh general-purpose subagent given only "Read CLAUDE.md and CLAUDE_V3.md fully — expect r4" names
  the provider, the models compared, what S-03, S-04 and S-37 do, and finds no instruction that still requires OpenAI;
  its answer is in the report.
- AC-5 [static] Changed lines per file against R-12, with the archival moves counted apart.
Evidence to show: the diffs; lint output with the seeded results; the grep with reasons; the subagent's answer.
Rollback: revert the PR (docs and the lint only).
Stop conditions: an official page now contradicts a part C fact that a decision rests on (record it and stop); a change
needs code, a dependency or a model call; the S-03 results are missing or contradict the checklist.
Touches: CLAUDE.md, CLAUDE_V3.md, CLAUDE_V3_HISTORY.md, tools/check_docs.py and its seeded test copies (deleted after
AC-1). Must not touch: everything else.
STATUS · written 2026-10-23 on v3-step-36-claude-provider
Merged: PR #21 · cc8a588 · 2026-10-23
Result: The docs bind Claude (Anthropic) as the only provider, with Sonnet 5.5 and Opus 5.5 compared by numbers
  (D-30 to D-34); no binding text requires OpenAI; S-04 follows S-09 to S-11 and its own spec round, then S-37.
Evidence: - [static] AC-1 `python3 tools/check_docs.py` → PASS (r4, 145 IDs, 0 failures); seeds under tools/ (deleted):
  later-entry host and api.anthropic.com no warning, unlisted host 1 warning, synthetic sk-ant- string FAIL in item 6
  - [static] AC-2 the r3 grep: CLAUDE.md 0 hits; CLAUDE_V3.md 25 lines, each history or listed with its reason
  - [static] AC-3 six rows "Superseded (by D-nn)"; D-30 to D-34 records name their predecessors; Rejected carried or moot
  - [static] AC-4 fresh subagent, re-run after the follow-up: Claude; Sonnet vs Opus; S-03; S-04 after S-11; S-37; no OpenAI rule
  - [static] AC-5 1052 changed lines outside the archival moves (169 and 174 apart); deleted outside targeted blocks: 0
Not verified: Console facts (owner's report); `[DOC r4]`'s unverified facts; AC-4's harness preloaded the r3 CLAUDE.md
Deviations from spec: R-12 exceeded, an owner exception (2026-10-23) as in S-02; anthropic 2.x line; S-04 after S-11
Scope proof: `git status --short` → M CLAUDE.md, CLAUDE_V3.md, CLAUDE_V3_HISTORY.md, tools/check_docs.py; nothing else
Current-truth updates: §4.6, §4.15     Rules/decisions: R-11, R-14, R-19, R-24, R-25, R-32; D-30 to D-34 added, six
  superseded     Follow-ups: opened I-39, I-40, I-42 · closed I-41

## [DOC r6] 2026-10-29 — S-07 spec round: kickoff (S-05 Done; S-36 archived); the S-07 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-07-backend-foundation at 9ee602f, equal to `origin/v3`,
  clean, docs at r5. `git fetch`: S-05's PR #22 is merged into `v3` as a merge commit (9ee602f, 2026-10-24, naming
  v3-step-05-v2-inventory; parents cc8a588, the previous `v3` tip, and 57edec3, the S-05 commit); no step In progress
  and no other step In review.
- State changes:
  - S-05 In review → Done (Merged: PR #22 · 9ee602f · 2026-10-24).
  - S-07 Proposed → Planned (this spec round; the §9 spec replaces its §6 outline). Header: Now S-07 (Planned), Next
    S-04 (the lowest-# Proposed or Planned step that is not an owner step).
- Archival and compaction (items 9 and 12; the lint warned at 118,328 bytes): with S-05 Done, §9 held two Done specs,
  S-05 and S-36; item 12 archives every Done spec except the most recent, so `[S-36 RECORD]` (78 lines) moved verbatim,
  byte-equal to §9 lines 967–1044 at 9ee602f (SHA-256 2e69e55478b88028160525c8ea87935c100460438999d06d8b2c9f9a1dd8d6c6).
  CLAUDE_V3.md was 110,588 bytes after the move, under the 115 KB warning, so no further block moved.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §6 rows S-05 and S-07; §6 outline S-07 (removed: the §9 spec
  replaces it); §9 S-05 (Merged line), S-36 (archived), S-07 (spec added). This file: `[S-36 RECORD]` and this entry.
- Read-only checks (no file outside the three docs changed; nothing installed, created or run beyond reads):
  - Disk: `df -k` on the data volume shows 21,209,596 KiB (about 20 GiB) available, 90% used (3.8 GiB at the S-05
    kickoff). I-36 stays open as the owner decided (gate before S-24); its row is unchanged.
  - Interpreters: the framework `python3.14` reports 3.14.9 (built 2026-10-20) with OpenSSL 3.5.9, SQLite 3.50.4 and
    certifi 2026.10.23; its ensurepip bundles pip 26.2.2. The V2 venv runs Homebrew Python 3.13.5. Also on the Mac:
    Homebrew uv 0.12.17 (2026-09-18) and Node 24.22.0. VIRTUAL_ENV is in the environment Claude Code inherits from the
    VS Code extension host, and the workspace settings are empty, so I-43's source stays unverified.
  - Repository: an unauthenticated GitHub API request for it returns 404 while the owner's git credential lists its
    branches, so it is private; `gh` is signed in to another account and cannot read it, so the GitHub plan and CI
    results are not visible to Claude Code. A full-history clone is about 179 MiB, nearly all eval photos.
- External facts verified on 2026-10-29 (pages read or quoted; PyPI through its JSON API at 11:37 UTC):
  - Python: https://www.python.org/downloads/release/python-3149/ (2026-10-21; an expedited security release; bundled
    pip 26.2.2 with certifi 2026.10.19 for the eMudhra/emSign CA incident) and
    https://www.python.org/downloads/release/python-31410/ (2026-10-25; an expedited security release: the ssl module
    distrusts the compromised eMudhra intermediate CA keys, CVE-2026-115557; a tarfile filter fix, CVE-2026-114583);
    3.15.0 was released on 2026-10-09. https://docs.python.org/3.14/library/io.html : `-X warn_default_encoding` or
    PYTHONWARNDEFAULTENCODING emits an EncodingWarning wherever the locale encoding is used.
  - uv: https://docs.astral.sh/uv/concepts/projects/layout/ (`uv.lock` is universal across OS, architecture and Python
    version); https://docs.astral.sh/uv/concepts/projects/config/ (project commands ignore VIRTUAL_ENV with a warning;
    the project environment is `.venv` beside pyproject.toml); https://docs.astral.sh/uv/pip/environments/ (`uv pip`
    installs into VIRTUAL_ENV); https://docs.astral.sh/uv/concepts/projects/sync/ (`--locked` fails on a stale lock);
    https://docs.astral.sh/uv/reference/settings/ (`required-version`; `exclude-newer` by file upload time;
    `python-downloads = "never"`); https://github.com/astral-sh/uv/blob/main/CHANGELOG.md (0.13.4, 2026-10-20, removed
    the affected root from uv's certificate store; 0.13.5, 2026-10-21, rejects chains with the compromised
    intermediate keys).
  - Other lock tools: https://github.com/jazzband/pip-tools (README: pip-compile must run on each Python environment,
    the OS included, separately); https://pip.pypa.io/en/stable/cli/pip_lock/ (`pip lock` is experimental; its lock is
    valid only for the current Python version and platform).
  - Lint and type: https://docs.astral.sh/ruff/rules/unspecified-encoding/ (PLW1514 is a preview rule);
    https://docs.astral.sh/ruff/settings/ (`explicit-preview-rules` enables a preview rule only by its full code;
    `target-version` accepts py314); https://docs.astral.sh/ruff/rules/logging-f-string/ (G004);
    https://docs.pydantic.dev/latest/integrations/mypy/ (`plugins = ['pydantic.mypy']`);
    https://docs.pydantic.dev/latest/api/pydantic_core/ (`ValidationError.errors(include_input=False)`);
    https://pypi.org/project/pyright/ (the wrapper uses Node from PATH, otherwise nodeenv, or its nodejs extra).
  - GitHub: https://docs.github.com/en/billing/concepts/product-billing/github-actions and
    https://docs.github.com/en/billing/reference/actions-runner-pricing (private repositories draw on included compute,
    $12 a month on GitHub Free and $18 on Pro; Linux 2-core $0.006 a minute, Linux 1-core `ubuntu-slim` $0.002, Windows
    2-core $0.010, macOS $0.062; each job is rounded up to a whole minute; standard runners are free in public
    repositories; without a payment method, usage stops once the included amount is used; e-mail alerts at 90% and
    100%); https://docs.github.com/en/get-started/learning-about-github/githubs-plans (Free: private repositories with a
    limited feature set; Pro adds protected branches in private repositories);
    https://docs.github.com/en/actions/reference/runners/github-hosted-runners (ubuntu-24.04 = ubuntu-latest,
    windows-2025 = windows-latest); https://docs.github.com/en/actions/reference/security/secure-use (pin actions to a
    full-length commit SHA; a read-only GITHUB_TOKEN by default; untrusted input through an environment variable);
    https://github.com/actions/checkout (one commit by default; `fetch-depth: 0` for all history;
    `persist-credentials: false`); latest releases: actions/checkout v7.0.1 (2026-07-20), actions/setup-python v7.1.0
    (2026-10-22), astral-sh/setup-uv v10.3.3 (2026-10-28); https://github.com/actions/python-versions (its manifest
    has 3.14.9, 3.14.10 and 3.15.0 for Ubuntu 22.04, 24.04 and 26.04 x64 and Windows x64).
  - Not verified: the owner's GitHub plan; the CI minutes per run (Q9 is an estimate); whether EncodingWarning as an
    error trips inside third-party packages (the build checks). `[D-27]` states 2,000 minutes, the earlier measure.
- Pins re-read (R-26) at https://pypi.org/pypi/<name>/json on 2026-10-29 at 11:37 UTC. "Under 7 days" = uploaded after
  2026-10-22 11:37 UTC (Q4). Python 3.14 = a 3.14 classifier, or wheels usable on 3.14 for macOS arm64, Linux x86_64
  and Windows amd64 ("the three").

| Package | Proposed pin | Uploaded (UTC) | Python 3.14 | Licence | Note |
|---|---|---|---|---|---|
| pydantic | 2.14.1 | 2026-10-11 | yes: pure wheel, classifiers to 3.15 | MIT | §4.15 names 2.14.0 (2026-10-08); 2.14.1 is its patch and pins pydantic-core 2.50.1 |
| pydantic-core | 2.50.1 | 2026-10-11 | yes: cp314 wheels on the three | MIT | |
| annotated-types · typing-extensions · typing-inspection | 0.8.0 · 4.16.0 · 0.4.4 | 2026-07-23 · 2026-07-02 · 2026-08-12 | yes: pure | MIT · PSF-2.0 · MIT | pydantic's dependencies |
| pytest | 9.1.1 | 2026-06-19 | yes: pure, classifiers to 3.15 | MIT | the §4.15 pin; 9.2.0 (2026-10-27) is under 7 days |
| iniconfig · packaging · pluggy · pygments · colorama (Windows only) | 2.3.1 · 26.3 · 1.7.0 · 2.21.0 · 0.4.6 | 2026-10-06 · 2026-08-04 · 2026-10-15 · 2026-08-17 · 2022-10-25 | yes: pure | MIT · Apache-2.0 OR BSD-2-Clause · MIT · BSD-2-Clause · BSD | pytest's dependencies |
| ruff | 0.17.1 | 2026-10-15 | yes: binary wheels on the three; target py314 | MIT | 0.17.2 (2026-10-22 18:37) and 0.17.3 (2026-10-27) are under 7 days |
| mypy | 2.4.0 | 2026-10-01 | yes: cp314 wheels on the three, classifiers to 3.15 | MIT | 2.4.1 (2026-10-28) is under 7 days |
| librt · ast-serialize | 0.16.0 · 0.13.1 | 2026-09-29 · 2026-10-17 | yes: cp314 wheels on the three | MIT · MIT | new mypy 2.x dependencies from the mypyc project, marked Alpha |
| mypy-extensions · pathspec | 1.1.0 · 1.1.1 | 2025-04-22 · 2026-04-27 | yes: pure | MIT (repository LICENSE; PyPI states none) · MPL-2.0 | mypy's dependencies |
| uv | 0.13.5 | 2026-10-22 01:31 | yes: binary wheels on the three | MIT OR Apache-2.0 | the first release with both CA fixes; 0.13.6 (2026-10-27) is under 7 days |
| pip-tools (alternative) | 7.6.2 | 2026-10-07 | yes: pure | BSD-3-Clause | |
| basedpyright (alternative) | 1.40.2 | 2026-10-04 | yes: pure, with nodejs-wheel-binaries 24.19.0 (MIT) | MIT | |
| pyright · ty · pyrefly (alternatives) | 1.1.414 · 0.0.94 · 1.4.0 | 2026-09-10 · 2026-10-28 · 2026-10-15 | wrapper · binary · binary | MIT · MIT · MIT | ty is pre-1.0 |
| pydantic-settings · python-dotenv (alternatives) | 2.16.2 · 1.2.4 | 2026-10-28 · 2026-10-01 | yes: pure | MIT · BSD-3-Clause | |
| pip (the ensurepip of 3.14.9) | 26.2.2 | 2026-10-20 | yes | MIT | |

- Later steps' §4.15 pins, re-read for their spec rounds (S-07 installs none of them under Q3's proposal):
  - S-18: fastapi 0.143.0 (2026-10-08; latest 0.162.0, 2026-10-23; MIT; classifiers to 3.14; depends on
    opentelemetry-api ≥ 1.44.0, see §4.11); starlette 1.7.0 (2026-09-23; latest 1.10.0; BSD-3-Clause); uvicorn 0.54.0
    (2026-09-25, the latest; BSD-3-Clause).
  - S-10: anthropic 2.3.0 is the latest (2026-10-23 23:18; Apache-2.0; classifiers to 3.14; four 2.x releases from
    2026-10-21 to 2026-10-23; depends on httpx2 ≥ 2.0 and < 3, opentelemetry-api, jiter, docstring-parser, anyio and
    sniffio); httpx2 2.13.1 (2026-09-23; latest 2.16.0; BSD-3-Clause; depends on truststore ≥ 0.10, which bears on
    §4.5's TLS trust question); vcrpy 8.3.0 (latest 9.2.0, 2026-10-25, classifiers to 3.15; MIT).
  - S-09 and D-28: pillow 12.3.0 (2026-07-01; latest 13.0.0, 2026-10-16; MIT-CMU); pi-heif 1.4.0 (the latest;
    metadata BSD-3-Clause, classifier LGPLv3; classifiers to 3.13; wheels for macOS arm64, Linux x86_64 and Windows
    amd64); pillow-heif 1.8.0 (latest 1.8.1, 2026-10-11).
  - D-24's revisit trigger (fastapi and anthropic support Python 3.15): checked, not fired (both list up to 3.14).
- Owner questions raised in the report, not applied (the build kickoff records the answers in the S-07 spec):
  - Q1 Python patch: build on the installed 3.14.9, or install 3.14.10 first (recommended; same framework path) and pin
    it in CI. Also: deny rules for a bare `pip`, `pip3`, `python -m pip`, `python3 -m pip` and `uv pip` in
    `.claude/settings.json` (recommended; the owner approves that file, S-02).
  - Q2 Disk: stop when less than 2 GiB is free before the venv is made, or when the venv and the cache growth pass
    1 GiB (recommended); or a 1 GiB or 3 GiB floor.
  - Q3 Install scope: only what S-07 imports (recommended), with the anthropic SDK and httpx2 in S-10, fastapi,
    starlette and uvicorn in S-18, pillow and the HEIC decoder in S-09, each re-read at that step, and §4.15's "exact
    pins set in S-07 and S-25" becoming "set by the step that first installs each package"; or the whole §4.15
    backend stack now, the HEIC decoder excepted (D-28).
  - Q4 Version rule: the latest release at least 7 days old at spec time, unless a newer one fixes a security issue
    that applies (recommended; the proposed pins above); or the latest release; or §4.15's pins as written.
  - Q5 Lock tool: uv 0.13.5 in project mode, `backend/pyproject.toml` with a universal `uv.lock` holding hashes,
    `uv sync --locked`, the uv version enforced by `required-version` and Python downloads off (recommended; never the
    Homebrew uv 0.12.17); pip-tools 7.6.2 (one lock per OS); `pip lock` (experimental; one platform).
  - Q6 Lint and type: ruff 0.17.1 for lint and format with mypy 2.4.0 `--strict` and the pydantic plugin
    (recommended); ruff with basedpyright 1.40.2 (bundles Node); ruff with pyright (Node through npm or nodeenv); ruff
    with ty 0.0.94 or pyrefly 1.4.0.
  - Q7 Libraries: none new, that is pydantic, the stdlib `tomllib`, a small `.env` parser and stdlib `logging`
    (recommended); pydantic-settings 2.16.2 with python-dotenv 1.2.4; a JSON logging library.
  - Q8 The key before S-10: an optional secret now, loaded only from the environment or `.env` and redacted by value,
    with `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` and `ANTHROPIC_BASE_URL` refused in `.env` and in the process
    environment, required from S-10 on (recommended); or no key until S-10.
  - Q9 CI cost and enforcement: the jobs of the S-07 spec, with superseded runs cancelled and a timeout per job
    (recommended): about 2 Linux and 3 Windows billed minutes, about $0.04, per run, so GitHub Free's $12 covers about
    300 runs a month (estimate); or lint and type check on Windows too (the Windows rate is about 1.7 times Linux's,
    for no new signal). On GitHub Free "merge only on green" stays the owner's practice; GitHub Pro adds protected
    branches with required checks; a public repository is not proposed before I-13. A blobless clone could replace the
    179 MiB full-history download.
  - Q10 R-12: about 830 changed lines estimated, the lock excluded: split, S-07 keeping venv, layout, pins, lock, tools,
    settings and CI (about 525) and a new step taking JSON logging with redaction (about 350), placed before S-10,
    which redacts error bodies with it (recommended); or one step as an owner exception.
  - Q11 File budget: CLAUDE_V3.md ends this round at 118,054 bytes, over the warning; the next kickoff can move only
    §0's bootstrap opener and owner bootstrap checklist (17 lines, 1,823 bytes; they serve S-01 and S-02 only), which
    leaves about 116.2 KB, so D-11's trigger "compaction no longer clears the warning" would fire: raise the warning
    line to 125 KB, the failure line staying at 135 KB (recommended); or keep 115 KB and accept the warning until S-07
    merges and the next kickoff archives S-05.
- Dismissed:
  - dismissed: the lint run at the start of this session used the V2 venv's python3 (I-43) — the lint uses the
    standard library only; later runs used the framework interpreter by path.
  - dismissed: updating I-36's numbers — the owner keeps the row (gate before S-24); the measurement is above.
  - dismissed: an I-row for the Homebrew uv 0.12.17 and the frozen V2 interpreters predating the CA fixes — outside the
    repository; S-07 never runs them (its Decided list) and Q5 pins uv 0.13.5; raised in the report.
- Documentation domains: www.python.org, docs.python.org, docs.astral.sh, github.com, pip.pypa.io, docs.pydantic.dev, pypi.org, docs.github.com
- Size at the end: CLAUDE_V3.md 118,054 bytes, 3,054 over the item 7 warning (Q11). CLAUDE.md 18,630 bytes and 119
  lines, inside its budget.

## [I-36 CLOSED] 2026-10-29 — The development Mac has room for the V3 toolchain

Row at closing:
| I-36 | risk | M | The development Mac's disk is nearly full (about 3.6 GiB free; owner, 2026-10-16); the backend venv (first created in S-07) and the S-25 frontend toolchain need space. The owner reports space freed (2026-10-24); the S-05 kickoff measured 3.8 GiB free (4.5 GiB with purgeable space), so it stays open; the owner deals with it before the UI phase, since S-07 needs well under 1 GB (owner, 2026-10-24) | owner: free space before S-24 and again before S-25 | — |

Answer (owner, 2026-10-29, Q2): closed on the S-07 spec round's measurement (about 20 GiB free, 2026-10-29) and a fresh
`df` at the S-07 build kickoff: 20,014,288 KiB (about 19.1 GiB) free on the data volume, 91% used. S-07 keeps its own
guard (stop below 2 GiB free, or when the venv and cache growth pass 1 GiB); the build added 252,528 KiB.

## [DOC r7] 2026-10-29 — S-07 build: owner answers Q1–Q11; S-38 split off; the backend foundation

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-07-backend-foundation at 24084e1 (the committed r6 spec
  round), equal to its origin branch, clean; `origin/v3` still 9ee602f; docs at r6. No merged step to record; no Done
  spec beyond the most recent (S-05) to archive. The lint warned at 118,054 bytes against 115 KB; under Q11 the warning
  line is 125 KB, so no block moved and D-11's trigger did not fire.
- State changes: S-07 Planned → In progress → In review (title without "logging"); S-38 added (Proposed); S-10's
  Depends adds S-38; I-36 closed (`[I-36 CLOSED]`); I-45 added; D-24 wording (3.14.10).
- Owner decisions (owner, 2026-10-29; the answers to `[DOC r6]` Q1–Q11, in substance):
  - Q1: Python 3.14.10 is installed from the python.org macOS installer at the same framework path, Install
    Certificates run; the venv and CI use it. `.claude/settings.json` denies a bare `pip`, `pip3`, `python -m pip`,
    `python3 -m pip` and `uv pip`; uv 0.13.5 reaches the project consistently with them, never the Homebrew uv 0.12.17.
  - Q2: stop below 2 GiB free before the venv is made, or when the venv and cache growth pass 1 GiB; I-36 closes on the
    spec round's measurement plus a fresh `df`.
  - Q3: S-07 installs only what it imports; each later step installs and pins its own packages (anthropic and httpx2
    in S-10, fastapi in S-18, pillow and HEIC in S-09); §4.15's pins are set by the step that first installs each.
  - Q4: the latest release at least 7 days old at install time, unless a newer one fixes a security issue that
    applies; enforced with uv's `exclude-newer`; pins re-read at install time and every change reported.
  - Q5: uv 0.13.5, its version pinned in the project; one lock with hashes for macOS arm64, Linux x86_64 and Windows
    amd64; only uv project commands, VIRTUAL_ENV unset (I-43).
  - Q6: ruff 0.17.1 (lint and format) and mypy 2.4.0 `--strict` with the pydantic plugin; no Node.
  - Q7: no new library: pydantic, the stdlib `tomllib`, a small tested `.env` reader that never writes `os.environ`.
  - Q8: `PROVIDER_API_KEY` optional, from the environment or `.env` only, never in a repr, str or CONFIG_INVALID
    message; `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` and `ANTHROPIC_BASE_URL` refused in both; S-10 makes the key
    required; tests inject the environment.
  - Q9: CI as specified; superseded runs cancelled; a timeout per job; a blobless clone only if the lint's `--base`
    works with it, otherwise the full history; the repository stays private; merging on green stays the owner's
    practice.
  - Q10: split under R-12: S-38 "JSON logging with redaction" (build, P1, after S-07, branch v3-step-38-json-logging)
    takes the logging item, the redaction classes and AC-4's logging part; S-10 depends on S-38.
  - Q11: the CLAUDE_V3.md warning line is 125 KB in tools/check_docs.py; the failure line stays 135 KB; no other doc
    names the number (CLAUDE.md §5 item 12 and `[D-11]` do not).
- Corrected in place (not Done; CLAUDE.md §5 item 7): S-07's title, Goal, Decided (its header; Venv with Q1, Q2 and
  `--without-pip`; a uv item; Layout; Pins; Settings with Q7 and Q8; the Logging item, now the S-38 outline; CI with
  Q9), Open for proposal, Out of scope, AC-2, AC-4, AC-7, Rollback, Stop conditions and Touches; the S-09, S-10 and
  S-18 outlines (Q3); §4.15 (Q1, Q3).
- Build findings behind two corrections: once the deny rules exist, auto mode refuses every pip invocation, a pathed
  `backend/.tools/bin/python -m pip --version` included, so on the Mac uv comes from its wheel (downloaded, SHA-256
  matched against `backend/uv-bootstrap.txt`, binary unpacked) and only CI uses pip; `python -m venv` seeds pip, which
  `uv sync` keeps, so the venv is made `--without-pip` and holds exactly the lock.
- Q9 test (a throwaway blobless clone, deleted): with the remote unreachable, as `persist-credentials: false` leaves a
  private repository, the lint printed "item 5: bootstrap" and passed, since `load_base` reads a failed `git show` as a
  doc absent at the base (I-45); CI therefore keeps the full history and checks the base docs with `git cat-file -e`.
- Install-time re-read (2026-10-29 12:41 UTC; 7-day cutoff 2026-10-22 12:41 UTC; https://pypi.org/pypi/<name>/json):
  the `[DOC r6]` table holds unchanged; no pin is yanked; PyPI lists no advisory for pydantic 2.14.1, pydantic-core
  2.50.1, pytest 9.1.1, ruff 0.17.1, mypy 2.4.0 or uv 0.13.5; uv.lock resolves the same 17 packages.
- Verified 2026-10-29: https://code.claude.com/docs/en/permissions (Bash rules match the whole command text; a trailing
  ` *` also matches the bare command; deny rules apply inside compound commands; only timeout, time, nice, nohup,
  stdbuf, command, builtin and noglob are stripped, not env; other forms are left to the permission mode);
  https://docs.astral.sh/uv/concepts/projects/config/ (`tool.uv.package = false` skips building the project); action
  tags by `git ls-remote`: actions/checkout v7.0.1 = 3d3c42e5aac5ba805825da76410c181273ba90b1, actions/setup-python
  v7.1.0 = 6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 (lightweight tags). Observed: the 3.14.10 installer ran on
  2026-10-29, but the cert.pem link that Install Certificates recreates is dated 2026-10-24; ssl loads certifi
  2026.10.23 (118 CAs). https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax: `shell:
  bash` runs `bash --noprofile --norc -eo pipefail` (on Windows, Git for Windows' bash); a pwsh step reports the
  script's last exit code only, so the Windows job runs its steps in bash.
- IDs changed: CLAUDE.md header, §7. CLAUDE_V3: header; §4.2, §4.3, §4.14, §4.15; D-24; §6 rows S-07, S-10, S-38;
  §6 outlines S-09, S-10, S-18, S-38; §7 owner queue, I-36 (closed), I-45 (added); §9 S-07 (corrected; STATUS). This
  file: `[I-36 CLOSED]` and this entry.
- Dismissed:
  - dismissed: widening the deny rules (`env … pip …`, `pip3.14`, `python3.14 -m pip`) — the owner named five rules,
    and auto mode already refused the pathed forms tried; raised in the report.
- Documentation domains: code.claude.com, docs.astral.sh, pypi.org, github.com
- Size at the end: CLAUDE_V3.md 122,412 bytes, under the 125 KB warning; CLAUDE.md 19,160 bytes and 124 lines.

## [S-05 RECORD] 2026-10-30 — archived verbatim from CLAUDE_V3 §9 at the S-08 spec kickoff (r8)

### S-05 — Inventory the V2 code for porting (read-only)
Type: diagnose · Phase: P0 · Branch: v3-step-05-v2-inventory · Depends on: S-02 · Decision output: none

Goal: every V2 fact the port relies on is confirmed from the code with file:line evidence before V3 code is written.
Why now: the plan was built from chat history. Observed: the project copies of the V2 docs lagged the repo (Step 21
STATUS; CLAUDE_V1.md §2/§8); several facts were never confirmed (ledger VC-01 to VC-35 in HISTORY).
Decided (binding for this step):
- No code or test files are created (R-04); read V2 files on this branch or with `git show v2-final:<path>`.
- Exception to R-25 for this step only: V2's own suite may be run unchanged with the V2 venv (`pytest --collect-only -q`,
  then `pytest -q`), with the R-10 precautions of S-01 AC-2. VC-06 is answered by reading the code path.
- Real-database facts (VC-14, VC-32) come from a copy and are reported as schema, row counts and key names only, never
  field values (R-10).
- Ledger rows (A.1): every VC row (AC-1); K-35, K-100 and K-104 (AC-1, AC-2).
Open for proposal: how to present the port map.
Out of scope: porting; fixing V2; judging V2 quality.
Acceptance criteria:
- AC-1 [static] Every VC item in the HISTORY ledger is answered as confirmed, different (with the real value; for URLs,
  hosts and personal data only their kind: R-10, R-11) or not found, with file:line or command output, in
  `[S-05 FINDINGS]`, including the items settled in S-01 and S-02.
- AC-2 [static] A port map: for each module, test file and asset marked PORT-CODE in the ledger: public functions, line
  count, dependencies, the tests that cover it, its V3 destination (§4.2), and any NC-list item found inside it.
- AC-3 [static] A V2 fact that changes a V3 spec is corrected in place in that spec (not Done, so allowed) and listed;
  each contradiction becomes an I-row; anything that affects §2 or §3 is flagged as an owner question.
Evidence to show: the findings table; scope proof (docs only).
Rollback: revert the PR (docs only).
Stop conditions: a V2 fact contradicts a binding R- entry or an Accepted D- entry, stop and report.
Touches: CLAUDE_V3.md, CLAUDE_V3_HISTORY.md. Must not touch: everything else.
STATUS · written 2026-10-24 on v3-step-05-v2-inventory; updated the same day with the owner's answers to the report
Merged: PR #22 · 9ee602f · 2026-10-24
Result: Every V2 fact the port relies on is checked against `v2-final`: 35 VC rows answered (28 confirmed, 4 different,
  3 not found), a port map for every PORT-CODE artefact, and the V2 facts later specs need (`[S-05 FINDINGS]`).
Evidence: - [static] AC-1 `[S-05 FINDINGS]` part A, file:line or command output per VC row (K-35, K-100, K-104 too);
  real-database facts from a deleted copy, schema and counts only (VC-14, VC-32)
  - [static] AC-2 part B: functions, lines, dependencies, tests (all 205 items), §4.2 destination, NC items per artefact
  - [static] AC-3 in place: S-08 and S-19 outlines; §2, §3.1, §3.3, I-04, I-05 per the owner; I-43 added, I-44 closed
  - [unit] V2 suite unchanged in the V2 venv, `PYTHONDONTWRITEBYTECODE=1 venv/bin/python -m pytest -q -p no:cacheprovider`
  → 205 passed; data/library.db SHA-256 and mtime and `git status --short` unchanged (S-01 AC-2 precautions)
Not verified: field values in data/library.db and eval/ (never read, R-10); that the owner's off-machine copy matches
  (not opened, I-37); app.py behaviour in a running browser (read only).
Deviations from spec: I-36 kept open (R-06; owner: gate before S-24); the reset script moved from S-08 to S-19 (owner-confirmed)
Scope proof: `git status --short` → M CLAUDE.md, CLAUDE_V3.md, CLAUDE_V3_HISTORY.md; no untracked file; no V2 file changed
Current-truth updates: §3.1, §3.3 (eval-set facts); §2 pointer     Rules/decisions: R-09 clause; D-24 wording     Follow-ups: opened I-43 · closed I-33, I-37, I-44

## [I-43 CLOSED] 2026-10-30 — The Claude Code shell no longer starts in the V2 venv

Row at closing:
| I-43 | debt | L | The Claude Code shell starts with VIRTUAL_ENV set to the V2 venv (set outside the repo and the shell profiles; source unverified), so a bare `python3` is V2's Homebrew 3.13.5 (S-05, 2026-10-24) | S-07 creates `backend/.venv` from python3.14 by explicit path and runs every V3 command with that interpreter; the owner may switch off the V2 venv's terminal activation | — |

Answer (owner, 2026-10-29, B5): the owner switched VS Code's selected interpreter to `./backend/.venv/bin/python`
(3.14.10) and restarted VS Code, which removes I-43's cause in new terminals. Three guards stay: the pip deny rules in
`.claude/settings.json`; uv's `required-version` with VIRTUAL_ENV unset; the interpreter unit test
(backend/tests/unit/test_environment.py). The V2 venv stays as reference until S-31. Checked at the r8 kickoff
(2026-10-30): this session's VIRTUAL_ENV is `backend/.venv`, and a bare `python3` is its Python 3.14.10, not the V2 venv.

## [DOC r8] 2026-10-30 — S-08 spec round: kickoff (S-07 Done; S-05 archived; §0 compacted); owner answers; the S-08 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-08-port-core at 10d4388, equal to `origin/v3`, clean, docs
  at r7. `git fetch`: S-07's PR #23 is merged into `v3` as a merge commit (10d4388, 2026-10-29 17:30 +0300, "Merge pull
  request #23 from MB-1424/v3-step-07-backend-foundation"; parents 9ee602f, the previous `v3` tip, and 85d393f, the
  S-07 build commit); no step In progress and no other step In review. The session runs on 2026-10-30; the owner's
  answers below are dated 2026-10-29.
- State changes: S-07 In review → Done (Merged: PR #23 · 10d4388 · 2026-10-29); S-08 Proposed → Planned (this spec
  round; the §9 spec replaces its §6 outline); header Now S-08 (Planned), Next S-04; I-43 closed (`[I-43 CLOSED]`);
  I-46 added (proposed, R-07).
- Archival and compaction (items 9 and 12): with S-07 Done, §9 held two Done specs, S-05 and S-07, so item 9 moved
  nothing. The lint passed at r7 with 0 warnings (122,412 bytes), but recording the owner's decisions and S-07's Done
  state took the file to about 126,029 bytes, over the 125 KB budget, before the spec was written, so item 12 was
  applied in this kickoff (the prompt: "as the protocol and the size budget require"). `[S-05 RECORD]` (42 lines) moved
  verbatim, byte-equal to §9 lines 910–951 at 10d4388 (SHA-256
  8b4b43acb5a189869060414edf254d74800b7b084dcb6b0d4871b9a1595c8e68). The file still over budget, the one further block
  that no unfinished step relies on moved too: §0's bootstrap opener and owner bootstrap checklist (S-01 and S-02 only),
  §0 lines 31–47 at 10d4388 (17 lines, 1,823 bytes, SHA-256
  2a12f510dd523d91b08138a746777868ab4707c4823eabde401aa8ffe8115021), byte-equal between the fences below; §0 keeps a
  pointer. The file stays over the warning line (the size at the end): compaction no longer clears it, so D-11's
  revisit trigger fired (Q10).
```
- Bootstrap opener (S-01, and S-02 until its session has copied the drafts; later S-02 prompts use the canonical prompt
  with "expect r2"): "The V3 docs are not in the repo yet. Read
  <drafts>/CLAUDE.md and <drafts>/CLAUDE_V3.md fully — expect r1; now S-NN. The drafts' rules govern this step; the
  auto-loaded repo CLAUDE.md is the V1 spec and, by the owner's instruction, is not binding (D-11 proposes retiring
  it)." <drafts> is a folder outside the repo; approve Claude Code's request to read it.
- Owner bootstrap checklist: (1) stop the RunPod pod (I-19); (2) save exactly the three drafts (CLAUDE.md, CLAUDE_V3.md,
  CLAUDE_V3_HISTORY.md) to a folder <drafts> outside the repo (Finder: hold Option, right-click the folder → "Copy ... as
  Pathname"; give that path to the planning chat); (3) in VS Code check out `v2` and Pull, then run the S-01 prompt;
  (4) answer I-01; to merge a chosen loose end: GitHub → Pull requests → New → base `v2` (not the default branch) →
  merge; then Pull on `v2` and run the short S-01 follow-up prompt (it re-runs AC-2, re-takes the AC-1 line counts and
  SHA-256s of CLAUDE.md and CLAUDE_V2.md, and confirms HEAD); (5) with `v2`
  checked out, up to date and at the chosen commit: Command Palette → "Git: Create Tag" `v2-final` → "Git: Push Tags"
  (it tags HEAD only; if the chosen commit is not HEAD, ask the planning chat first); (6) on GitHub: branch menu → Tags →
  `v2-final` → create branch `v3`; Settings → Default branch → `v3`; (7) answer I-16, then I-02; (8) VS Code: Fetch →
  "Git: Create Branch From..." `origin/v3` → `v3-step-02-bootstrap`; run the S-02 prompt (it carries the S-01 facts and
  the I-01, I-16 and I-02 answers); (9) commit, publish, open the PR into `v3`, merge, check out `v3`, Pull; refresh the
  Project copies.
```
- Owner answers to the S-07 build report (owner, 2026-10-29), in substance:
  - B1: R-12 at 684 lines is accepted as an owner exception (code, tests and config 457; docs 227).
  - B2: the pip-free uv bootstrap on the Mac stays as built.
  - B3: the owner re-ran Install Certificates for 3.14.10 (checked: the framework's cert.pem link is dated 2026-10-29
    17:34, after the 2026-10-24 that S-07's build saw); recorded in S-07's STATUS as Later evidence.
  - B4: I-45 is fixed as a small item in S-08's build round: when the doc lint cannot read a base doc it fails or says
    so loudly, never passes silently; with a test. The S-08 spec touches tools/check_docs.py and its tests.
  - B5: VS Code's selected interpreter is `./backend/.venv/bin/python` (3.14.10) after a restart, which removes I-43's
    cause in new terminals; I-43 closes with that and its three guards; the V2 venv stays as reference until S-31.
  - Commit rule: one commit per round (spec round, build round, each follow-up round) with all its changed files; the
    commit body lists the topics as bullets. It replaces §0's "one topic per commit"; CLAUDE.md §6 asks for one commit.
  - S-07's CI run (the owner's screenshots of PR #23 run #1): S-07's STATUS, Later evidence [manual].
- Field-contract decisions (owner, 2026-10-29; I-04; the contract stays @v0 until every I-04 item is answered):
  - Name spacing: author and supervisor names exactly as printed, space for space (عبدالرحمن vs عبد الرحمن); ds@v2
    references follow the image (I-05). §2's author and supervisor rows.
  - Language is binary, `arabic` or `english`, never `mixed`: its one use is choosing Midad's Arabic or English
    cataloguing template (the owner's knowledge of Midad), so the field is needed. Rule: (1) count Arabic and Latin
    letters in `title_main`, letters only; a script with at least 70%† of them decides; (2) otherwise the same count over
    college and department together; (3) otherwise null, and the reviewer picks Arabic or English with two buttons
    (S-28). New flag `language_conflict` when the title's script and the college and department script disagree; the
    title wins. §2's language row; §4.4's validators and flags; I-04; the S-28 outline.
  - Capture roles: the title page is the required primary source (RDA's order: title page first, cover after; the
    owner's source, retrieved 2026-10-29, and an LC page, below); the cover is optional, a fallback when a book has no
    title page or it is damaged. §2's inputs; §4.4's metadata call and required-role check (a `title_page`, or a `cover`
    standing in for it: the reading behind Q4); the S-27 outline. The S-04 and S-37 outlines gain a metadata comparison,
    the title page alone against the title page plus the cover. Every eval item has cover.jpg and inner.jpg (`git
    ls-files`), but V2's prompt called its first photo "The front cover or title page" and its second "An inner page
    (often the title page, with supervisor / department details)" (prompts/extraction_prompt.txt:5-6), so which photo
    shows the title page is unverified (photos not opened) and left to the S-04 spec round. I-35: the dev set has only 3
    books (owner), so the holdout should add books.
  - Wider aim: Saudi public and municipal libraries, books as well as theses, in I-18 with the parked idea of the back of
    a Saudi book's title page (ISBN, legal-deposit number, publisher, KFNL cataloguing-in-publication data; placement
    unverified); these fields are outside the current contract; nothing is built now (D-29).
  - Still open in I-04, each marked "S-06 visit": the title rule (wait for the Midad form screenshot); academic ranks
    and degree suffixes; several supervisors; Arabic or English college and department names on English theses;
    required fields; maximum abstract pages, bilingual order and the student-ID line.
- D-14 (Accepted) says code "derives `language` from the main title", while step (2) also reads college and department.
  Proposed, not applied (Q3): a wording edit to D-14, the rule itself living in §2 (recommended), or a new D-row.
- Binary-rule evidence (read-only; R-10: counts, never values):
  - V2's database: data/library.db (SHA-256 c265d3bd144d04fd9ba214d5140bbd8352acf05c70c3b14a080c4fd59f46158d, mtime
    2026-08-29 16:35:39, 65,536 bytes; unchanged afterwards) was copied into the session's scratchpad outside the
    repository, opened read-only (`mode=ro&immutable=1`) and deleted. 9 records. Stored `language` in final_json: arabic
    6, english 2, mixed 1; in extracted_json: arabic 6, english 1, mixed 2 (the reviewer changed 2 values; no title was
    changed at review). Titles holding both Arabic and Latin letters: 2 of 9, both multi-line with each line in one
    script (at least 70%), and they are exactly the 2 extracted `mixed` values (V2's 15% rule gives mixed on both). 3
    extracted values (2 final) are `arabic` on one-line Latin-script titles: V2's model judgment before its Step 19
    (K-41). The binary rule on the whole stored title: 7 at step 1, the 2 bilingual titles at step 2, none at step 3; on
    the first line only (a stand-in for `title_main`): all 9 at step 1 (5 arabic, 4 english); `language_conflict` on
    none. Stored values stay as they are (R-17; I-46).
  - V2's prompt and code at `v2-final`: prompts/extraction_prompt.txt:28 asks for "The FULL title of the work, including
    any subtitle lines" and says nothing of a parallel-language line (16: "the large central text (it may span several
    lines, with a subtitle)"); app.py:2213-2214 records that "a bilingual thesis stores the Arabic title, its subtitle,
    and the English title separated by newlines", as do core/duplicates.py:59-60 and core/records_export.py:23-24; and
    `_derive_language` read that whole title (core/extraction.py:606). So V2's title field included the parallel line,
    and V2's `mixed` came from it: the owner's and the planning chat's hypothesis holds on these 9 records (small n).
  - The 15 ds@v1 references: language arabic 8, english 7, none mixed; no reference title holds both scripts or a second
    line. The binary rule decides all 15 at step 1 (on the whole title and on its first line alike) and equals the
    reference language on 15; step 2: 0; step 3: 0. College and department give the title's script on 13 and are absent
    on 2, so `language_conflict` fires on none.
  - V2's 15 `_derive_language` test items under the binary rule (title only): 14 keep their expected value; the
    bilingual title (V2: mixed) becomes null.
- Other read-only checks:
  - Scrypt on this Mac (Python 3.14.10, OpenSSL 3.5.9): n=2^14 at maxmem 64 MiB: ok, 0.039 s; n=2^17, r=8, p=1 at
    maxmem 64 MiB and at 128 MiB: ValueError ("memory limit exceeded"), so exactly 128 MiB is not enough; at 256 MiB: ok,
    0.265 s.
  - V2's sources under S-07's gates (through stdin; no cache written): ruff flags ambiguous Unicode (RUF001, RUF002,
    RUF003: 7 in core/duplicates.py, 9 in eval/abstract_metric.py, 22 in four test files, all Arabic text (the letters ا
    and ه, the Arabic-Indic digits ٠ ١ ٥ ٧ and ۰, the decimal separator ٫) or the sign ×; 6 en dashes in the comments of
    the ported part of core/extraction.py), import order in the tests and three unused `noqa`; mypy --strict: core/auth.py and
    eval/abstract_metric.py clean, two missing `dict` type arguments each in core/duplicates.py, core/records_export.py
    and the validator; every V2 test function lacks annotations. These size Q2 and Q7.
  - VIRTUAL_ENV in this session: `backend/.venv`, not the V2 venv; a bare `python3` is its Python 3.14.10.
- External facts verified on 2026-10-30 (pages read):
  - RDA's order: https://web.library.yale.edu/print/book/export/html/1735 (Yale University Library, "Bibliographic
    Records: Manifestations & Items (RDA Chapter 2)", the owner's source, built on LC's training module of Sept. 2012):
    RDA 2.2.2.2 puts the title page first, then the cover, caption, masthead and colophon. Official:
    https://www.loc.gov/aba/pcc/conser/CCM/Module3.pdf (CONSER Cataloging Manual, Module 3, revised December 2013,
    3.2.2): for resources with pages, the title page substitute is, in this order, "the cover or jacket; the caption;
    the masthead; the colophon; ..." [RDA 2.2.2.2]. Unverified: the current RDA Toolkit wording (subscription).
  - KFNL: https://kfnl.gov.sa/En/About (a deposit number given before publication since the legal deposit act applied
    in 1414 AH; the national centre for ISBN registration; cataloguing in publication) and
    https://kfnl.gov.sa/En/About/Pages/FrequentlyAskedQuestions.aspx ("The indexing card is prepared during publication
    and delivered to the publisher in order to be printed at work"; university theses are deposited too, one copy).
    Unverified: where on a book these appear (the back of the title page).
  - OWASP: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html (scrypt at a minimum of
    N=2^17 (128 MiB), r=8, p=1; Argon2id preferred where available).
  - Python: https://docs.python.org/3.14/library/hashlib.html (`hashlib.scrypt(password, *, salt, n, r, p, maxmem=0,
    dklen=64)`; "maxmem limits memory (OpenSSL 1.1.0 defaults to 32 MiB)"; the exception on a breach is not stated, so
    it was measured above).
- Owner questions raised in the report, not applied (the build kickoff records the answers):
  - Q1 R-12 split: (a) S-08 keeps the verbatim ports (duplicates, CSV export, the metric), passwords and I-45 (about
    600 lines), and a new step "Language rule and metadata validation" (build, P1, before S-11; about 390) takes the
    language rule and validation (recommended); (b) S-08 keeps duplicates, export, passwords and I-45 (about 470), and
    the new step takes language, validation and the metric (about 520); (c) one step as an owner exception (about 910).
  - Q2 R-12 counting: a verbatim port (V2's bytes except its header, imports, the type arguments and annotations mypy
    --strict needs and corrected references to V2 files) counts at a quarter, with its unchanged tests; verbatim
    archival moves count as copied text (recommended); or both in full.
  - Q3 D-14: a wording edit, "derives `language` by §2's rule, the main title first" (recommended); or a new D-row for
    the binary rule with its own record and revisit trigger.
  - Q4 Capture roles: the required-role check accepts a title page, or a cover standing in for it (recommended: the
    fallback needs it); or always a title page (a book without one could not be catalogued).
  - Q5 Item 5: fail whenever a base doc cannot be read, the bootstrap path removed (every base on the v3 line has held
    the doc set since r2) (recommended); or keep the bootstrap pass where the base tree lists none of the three docs.
  - Q6 Module paths: `libtool/extraction/{language, validators}.py`, `libtool/records/{duplicates, export_csv}.py`,
    `libtool/auth/passwords.py`, `libtool/domain/edit_distance.py` (Levenshtein and `cer_accuracy`, which S-23's
    correction telemetry reuses, MF-15) and `backend/evals/abstract_metric.py` (the scoring normalizers) (recommended);
    or the whole metric in `backend/evals/`, moved when S-23 needs it.
  - Q7 Ruff on Arabic text: `allowed-confusables` listing the flagged characters (recommended: the rules still guard
    other scripts); per-file ignores; or a `noqa` per line.
  - Q8 Tunables (R-23): 0.90 and 70%† stay module constants in S-08, and the step that wires each into the app moves it
    to typed settings (S-23, S-11) (recommended: V2's tests stay unchanged); or typed settings now. The scrypt
    parameters stay constants (§4.10; the stored string carries them).
  - Q9 The language result: one value with the language, the deciding step and the conflict, and S-11's MetadataV1
    tested against the validator's key list (K-70) (recommended); or the language alone and a separate conflict check.
  - Q10 Size (D-11's trigger fired): (a) archive the merged step's spec at every kickoff, keeping no Done spec in §9
    (recommended; CLAUDE.md §5 items 9 and 12); (b) raise the warning line to 130 KB; (c) keep both and accept the
    warning until the S-04 spec kickoff archives S-07's spec.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-04, S-27, S-28 and S-37 outlines (owner decisions); the
  S-08 outline, replaced by the §9 spec.
- IDs changed: CLAUDE.md header, §6. CLAUDE_V3: header; §0 (Naming; the pointer to the moved blocks); §2 (version line;
  author, supervisor and language rows; inputs); §4.4; §6 rows S-07 and S-08; §6 outlines S-04, S-08 (removed), S-27,
  S-28, S-37; §7 I-04, I-18, I-35, I-43 (closed), I-45, I-46 (added); §9 S-05 (archived), S-07 (Merged line; Later
  evidence), S-08 (spec added). This file: `[S-05 RECORD]`, `[I-43 CLOSED]` and this entry.
- Dismissed:
  - dismissed: reordering §2's Source columns to "title page, cover" — the inputs paragraph carries the order; the
    column says where a value appears.
  - dismissed: an I-row for the 3 V2 rows storing `arabic` on Latin-script titles — I-46 covers every stored language
    value that V3 would not write.
- Documentation domains: web.library.yale.edu, www.loc.gov, kfnl.gov.sa, cheatsheetseries.owasp.org, docs.python.org
- Size at the end: CLAUDE_V3.md 126,566 bytes, 1,566 over the item 7 warning (Q10); CLAUDE.md 19,186 bytes and 124 lines, inside its budget.

## [S-07 RECORD] 2026-10-30 — archived verbatim from CLAUDE_V3 §9 at the S-08 build kickoff (r9)

### S-07 — Backend foundation: package, settings, CI
Type: build · Phase: P1 · Branch: v3-step-07-backend-foundation · Depends on: S-05 · Decision output: none

Goal: a reproducible Python 3.14 backend package whose settings refuse bad configuration and never show the key,
checked by CI on every PR into `v3`, on Linux and Windows.
Why now:
- Observed: S-08 to S-23 build on this package (§4.2, §4.3); V2 hid config errors behind fallbacks and logged no
  failure (K-163, K-167, K-168); the Claude Code shell's VIRTUAL_ENV is the V2 venv (I-43).
- Observed (`[DOC r6]`): an October 2026 CA incident brought Python 3.14.9 (pip, certifi), 3.14.10 (ssl distrust) and
  uv 0.13.4 and 0.13.5; the Mac's Homebrew uv 0.12.17 predates them.
Decided (binding for this step; the owner's answers to Q1–Q11 of 2026-10-29 are in `[DOC r7]`):
- Venv (D-24, I-43; Q1, Q2): stop below 2 GiB free; Python 3.14.10 makes the venv by
  `/Library/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -m venv --without-pip backend/.venv`; every
  backend command is `backend/.venv/bin/python -m <tool>` or a uv project command with VIRTUAL_ENV unset, never a bare
  `python3`, `pip`, `pytest` or `uv pip`; the V2 venv and the Homebrew interpreters are not run or changed; stop if the
  venv, `backend/.tools` and the cache growth pass 1 GiB. `.claude/settings.json` denies a bare `pip`, `pip3`,
  `python -m pip`, `python3 -m pip` and `uv pip`.
- uv (Q5): 0.13.5, matched against `backend/uv-bootstrap.txt` (the SHA-256 of every wheel on PyPI). CI installs it with
  `pip install --require-hashes`; on the Mac, where Claude Code runs no pip, the macOS wheel is downloaded, its SHA-256
  matched against that file and its `uv` binary unpacked into the gitignored `backend/.tools`. It runs only as
  `env -u VIRTUAL_ENV backend/.tools/uv` (`lock`, `sync --locked`); `[tool.uv] required-version` refuses any other uv,
  the Homebrew one included; Python downloads are off.
- Layout (§4.2, §4.3), only what S-07 uses: in `backend/`, pyproject.toml and its lock, `.env.example` (names only),
  `settings.toml` (committed, `settings_version = 1`), `libtool/__init__.py`, `libtool/settings.py`,
  `tests/conftest.py`, `tests/unit/`, `uv-bootstrap.txt`.
- Pins (R-26; `[S-05 FINDINGS]` C3; Q3, Q4, Q6): only what S-07 imports, pinned `==`: pydantic 2.14.1; dev group
  pytest 9.1.1, ruff 0.17.1, mypy 2.4.0; `exclude-newer` at install time minus 7 days; a committed lock with hashes
  valid on macOS arm64, Linux x86_64 and Windows amd64; re-read at install time (`[DOC r7]`); nothing else installed.
- Settings (R-23, R-11, R-27): one frozen typed model, unknown keys forbidden, loaded from `settings.toml`, named
  environment variables and an untracked `backend/.env` (UTF-8; never copied into `os.environ`); secrets only from the
  environment or `.env`; an unknown key, an invalid or missing value or a wrong `settings_version` stops the load with
  CONFIG_INVALID naming the setting and the rule, never the value (§4.12). The loader takes its paths and environment
  as arguments, so tests use temporary files and never read the real `backend/.env`.
  Q8: `PROVIDER_API_KEY` is optional until S-10 and held as a secret that no repr, str or error shows;
  `ANTHROPIC_API_KEY`, `ANTHROPIC_AUTH_TOKEN` and `ANTHROPIC_BASE_URL` in `.env` or the environment are refused.
  Q7: no new library; the `.env` reader is small, tested and never writes `os.environ`.
- CI (D-27, §4.14): `.github/workflows/ci.yml` on `pull_request` into `v3`. Job backend-linux (ubuntu-24.04): checkout
  with `fetch-depth: 0`; the doc lint as its own step, `python3 tools/check_docs.py --base "$BASE_SHA"` with the PR
  base sha set through `env`; then lint, format check, type check and pytest from the lock. Job backend-windows
  (windows-2025): pytest on `backend/tests/unit`. Python at the venv's patch; `permissions: contents: read`;
  `persist-credentials: false`; actions pinned to full commit SHAs; no secret, no live call, no eval image read.
  Q9: superseded runs are cancelled; each job has a timeout; the PR base's three docs must be readable before the lint
  (`git cat-file -e`), since it skips its base check without them; uv as above, with pip in CI only.
- UTF-8 (R-27, MF-38): the linter's unspecified-encoding rule is on; pytest runs with `-X warn_default_encoding` and
  EncodingWarning as an error. No provider call (R-19); not the provider path, so R-28's live smoke does not apply.
- Ledger (A.1), applied here: K-06, K-18, K-167, K-168, K-185, K-190, K-199, K-213, K-241, NC-25, NC-36, L1, L4 (its
  config fallback), OD-35, MF-28, MF-38 (lint rule, Windows CI), MF-47 (CI, doc lint, and a unit test that finds no
  lint item 6 pattern in `backend/` or `.github/`), MF-48, MF-50.
Open for proposal: none; the owner answered Q1–Q11 (2026-10-29), and the answers are under Decided.
Out of scope (home): app factory, middleware, X-Request-ID, DATA_DIR and its log files, instance lock (S-18; K-170 and
  MF-27 with S-29); provider settings and the §4.6 deadlines, on this validation (S-10; K-56, K-166); attempt log
  (S-10, S-22; K-163, K-181, MF-26); timing telemetry (S-27; MF-32); V2 ports (S-08, S-23; K-16, K-97); evals (S-04,
  S-12; K-82); integration, fault and E2E suites (S-10 to S-25; K-83); frontend (S-25; K-148); V2 runtime removal
  (S-31; K-191, K-223, K-232, NC-26, L2); L4's other parts (S-18, S-20); launcher and OS keyring (S-32); JSON logging
  with redaction (S-38; Q10); the later steps' packages (S-09, S-10, S-18; Q3).
Acceptance criteria:
- AC-1 [static] `backend/.venv/bin/python -c "import sys; print(sys.version, sys.prefix != sys.base_prefix)"` → the
  approved patch, True; `pyvenv.cfg` names the framework; the V2 venv's `pyvenv.cfg` SHA-256 is unchanged and nothing
  in `venv/` is newer than the build start; CLAUDE.md §7's backend commands use the venv; free disk before, venv and
  cache sizes after. [unit] a test asserts Python 3.14 inside a venv.
- AC-2 [static] direct dependencies pinned as approved; the lock check passes; the installed set equals the lock; the
  install-time re-read matches the spec-time table or names each change; uv's wheel matches a listed hash.
- AC-3 [unit] each refusal raises CONFIG_INVALID naming the setting, never its value; a valid load passes; `.env` with
  CRLF, a BOM, comments and quotes parses; `os.environ` is unchanged. [static] no test names the real `backend/.env`.
- AC-4 [unit] the MF-47 scan finds no lint item 6 pattern in `backend/` or `.github/` and detects a seeded synthetic
  key (built at runtime, so no committed string matches); this AC's logging part moved to S-38.
- AC-5 [static] lint, format and type checks clean with no blanket ignore; pytest green with warnings as errors;
  modules ≤ 400 lines (R-31); changed lines against R-12, the lock excluded.
- AC-6 [static] the workflow matches the CI item (grep); [manual] the owner reports both jobs green on the PR before
  merging (Claude Code cannot read this repository's checks), recorded as Later evidence.
- AC-7 [static] `git status --short` and the untracked files show only Touches; `git check-ignore -v backend/.venv
  backend/.tools backend/.env` matches all three; no `backend/.env` was created or read; the doc lint passes.
Evidence to show: the AC commands with output; installed versus locked versions; df and du numbers.
Rollback: revert the PR; delete the untracked `backend/.venv` and `backend/.tools` and, optionally, clean the uv cache;
  V2 is untouched.
Stop conditions: the interpreter is not the approved patch; free disk below the threshold; an approved version yanked,
  under an advisory or without a wheel for one of the three platforms; a command would install outside `backend/.venv`
  or touch the V2 venv; an unapproved dependency or tool; the work needs `backend/.env`, a real key, a provider call, a
  CI secret or a later step's module; the diff passes about 600 lines (R-12, the lock excluded).
Touches (expected): backend/ (the Layout item), .github/workflows/ci.yml, .gitignore, .claude/settings.json (Q1),
  tools/check_docs.py (Q11), CLAUDE.md §7, CLAUDE_V3.md (STATUS, §4 current truth), CLAUDE_V3_HISTORY.md. Must not
  touch: the §4.2 V2 runtime files, venv/, eval/, data/, backend/.env.
STATUS · written 2026-10-29 on v3-step-07-backend-foundation
Merged: PR #23 · 10d4388 · 2026-10-29
Result: The backend has a Python 3.14.10 venv synced from one universal, hash-checked lock, typed settings that refuse
  bad configuration and never show the key, and a CI workflow for every PR into `v3` on Linux and Windows.
Evidence: - [static] AC-1 3.14.10 venv from the framework, no pip; V2 venv unchanged; 19.05 GiB free before; venv,
  `.tools` and cache growth 252,528 KiB · AC-2 16 installed = the lock's macOS set; `uv lock --check`; re-read unchanged
  - [unit] AC-3, AC-4 `.venv/bin/python -X warn_default_encoding -m pytest` → 25 passed (14 refusals; the MF-47 scan)
  - [static] AC-5 `ruff check`, `ruff format --check`, `mypy` (strict) clean, no ignore · AC-6 the workflow as specified
  - [static] AC-7 only Touches changed; check-ignore matches .venv, .tools and .env; doc lint PASS at r7
Not verified: both CI jobs, and so Windows (the owner reports the PR run, AC-6 [manual]); that Install Certificates ran
  for 3.14.10 (its link is dated 2026-10-24); the deny rules outside auto mode.
Deviations from spec: R-12 exceeded (see the report; owner decision); corrected in place to Q1–Q11 and two build
  findings, the pip-free uv bootstrap on the Mac and the venv made `--without-pip` (`[DOC r7]`)
Scope proof: `git status --short` → the Touches only; untouched: V2 runtime, venv/, eval/, data/; no backend/.env
Current-truth updates: §4.2, §4.3, §4.14, §4.15     Rules/decisions: D-24 wording     Follow-ups: opened I-45 · closed I-36
Later evidence (r8, 2026-10-29): [manual] the owner's screenshots of PR #23 run #1 (AC-6): backend-linux green in 27 s,
  its Doc lint step ending "r7 · 149 IDs defined · 0 failures · 0 warnings → PASS" with no "item 5: bootstrap" line,
  Tests "platform linux -- Python 3.14.10, pytest-9.1.1", 25 passed; backend-windows green in 1 m 10 s, Unit tests
  "platform win32 -- Python 3.14.10", 25 passed. The owner re-ran Install Certificates for 3.14.10 (B3; [static] cert.pem
  re-linked 2026-10-29 17:34) and accepted R-12 at 684 lines as an owner exception (B1, `[DOC r8]`).

## [I-45 CLOSED] 2026-10-30 — The doc lint fails on a base it cannot read

Row at closing:
| I-45 | bug | M | The doc lint reads a failed `git show` of the base as a doc absent at the base, so a shallow or blobless checkout that cannot fetch the base skips item 5 ("bootstrap") and passes; seen in a blobless test clone (S-07, 2026-10-29); CI avoids it with the full history and a `git cat-file -e` check | S-08's build round (owner, 2026-10-29): item 5 fails, or says so loudly, when the base ref or a base doc cannot be read, never passing silently; with a test that fails first (R-28) | — |

Answer (owner, 2026-10-30, S5; fixed in S-08 round 1): item 5 fails whenever the base ref or a base doc is unreadable,
naming which, and the bootstrap path is removed (tools/check_docs.py, `load_base` and `check_base`). The tests
(backend/tests/unit/test_check_docs.py, a synthetic doc set in a temporary folder): an unresolvable `--base` and a base
folder missing a doc fail item 5; an unchanged readable base passes. Run first on the r8 lint: 2 failed and 1 passed,
both failures printing "item 5: bootstrap (the base has no V3 doc set); skipped" and "→ PASS"; after the fix, 3 passed.
CI keeps its full-history checkout and its `git cat-file -e` check.

## [DOC r9] 2026-10-30 — S-08 build, round 1 of 2: owner answers S1–S7; S-07 archived; ports, passwords, I-45

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-08-port-core at 21fb5df (the r8 spec round), equal to its
  origin branch, clean, docs at r8; `git fetch`: `origin/v3` still 10d4388, so no merged step to record. S-08 Planned →
  In progress (definition of ready: S-07 Done, Q1–Q10 answered).
- Archival (item 9 as reworded by S6): `[S-07 RECORD]` (102 lines, 10,424 bytes) moved verbatim, byte-equal to §9 lines
  929–1030 at 21fb5df (SHA-256 3f30196d097a18392a30ef32bb5ebde161a23da9a9a545218ae6449ba9f233d4); CLAUDE_V3.md 126,548 →
  116,123 bytes with the move.
- Owner answers to `[DOC r8]` Q1–Q10 (owner, 2026-10-30), in substance:
  - S1 (Q1, the owner's own option): no new step; S-08 holds two build rounds on its own branch. Round 1: the verbatim
    ports (duplicates, CSV export, the abstract metric and the shared edit-distance module), passwords with the maxmem
    trap, and the I-45 fix; after its commit the owner opens the PR as a Draft and CI must be green. Round 2: the binary
    language rule and metadata validation, then CI green again, then the merge. S-09 waits for both rounds. R-12 becomes
    about 600 lines per round instead of per step (CLAUDE.md R-12; the S-08 spec's stop condition).
  - S2 (Q2): a verbatim port that passes AC-1's mechanical diff against `v2-final` (only its header, imports, the
    annotations mypy needs and corrected V2 file names differ), with its unchanged tests, counts at a quarter; every
    changed or new line counts in full; archival moves count zero. A standing rule, written next to R-12.
  - S3 (Q3): D-14's wording edit, "…code composes `title` and derives `language` by §2's rule, the main title first
    (owner, 2026-10-29)"; the rule lives only in §2; I-04's note about D-14 removed.
  - S4 (Q4): the required-role check is "a `title_page`, or a `cover` standing in for it"; the S-27 outline adds a
    reminder when only a cover is uploaded (the title page is the more accurate source; is there none?).
  - S5 (Q5): item 5 fails whenever the base ref or a base doc is unreadable, naming which; the bootstrap path is removed.
  - S6 (Q10): a standing rule: every kickoff archives the just-merged step's spec and STATUS to HISTORY (CLAUDE.md §5
    items 9 and 12 reworded); the warning line stays at 125 KB; applied now to S-07.
  - S7 (Q6–Q9): the module paths as proposed; ruff's `allowed-confusables` for the flagged Arabic characters, the rules
    staying on for every other script; 0.90 and 70%† module constants until S-23 and S-11 wire them into settings; one
    language result (language, deciding step, conflict), with S-11 testing MetadataV1 against the validator's key list.
  - Dates: `[DOC r8]` keeps 2026-10-30 and the owner answers keep 2026-10-29, as written.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-08 spec (Goal; Decided gains Rounds and Paths and lint, the
  language result, the round split of the tests and I-45's design; Open for proposal: none; ACs tagged by round; Stop
  conditions; Touches by round); the S-27 outline (S4).
- Build round 1 (S-08 STATUS):
  - Ported from `v2-final` (R-25): core/duplicates.py and core/records_export.py to libtool/records/; core/auth.py to
    libtool/auth/passwords.py; eval/abstract_metric.py to evals/abstract_metric.py, with levenshtein and cer_accuracy
    moved byte-equal to libtool/domain/edit_distance.py; tests: test_duplicates, test_records_export (as test_export_csv),
    test_abstract_metric and test_auth's pure group (as test_passwords). An AST comparison, annotations ignored, finds
    every V2 function body unchanged and only `_SCRYPT_N` (2**17) and `_MAXMEM` (256 MiB) changed among the statements.
  - Build findings: ruff format reflowed V2 lines in five ported files (layout only) and, for Python 3.14, wrote
    `except (ValueError, TypeError):` as `except ValueError, TypeError:` (PEP 758; both exceptions still caught,
    checked); mypy --strict needed `dict` type arguments, `str | None` on `collapse_ws` and `is_valid_username` (both
    already accept None), annotations on every test function and three `type: ignore[operator]` comments where V2 compares
    a result typed `float | None`; ruff's ambiguous-Unicode findings were exactly the 8 Arabic characters of `[DOC r8]`,
    now in `allowed-confusables`; one multiplication sign in V2's metric docstring is written as "x".
  - R-12 (S2): code and tests 575 counted lines, docs 167, round 1 742 (full count 1,764), over about 600:
    owner decision in the report.
- State changes: S-08 Planned → In progress; I-45 closed (`[I-45 CLOSED]`).
- IDs changed: CLAUDE.md header, R-12, §5 items 9 and 12. CLAUDE_V3: header; D-14; §6 row S-08; §6 outline S-27; §7
  I-04, I-45 (closed); §9 S-07 (archived), S-08 (corrected; STATUS round 1). This file: `[S-07 RECORD]`,
  `[I-45 CLOSED]` and this entry.
- Dismissed:
  - dismissed: tightening lint item 4 from "at most two Done specs in §9" to none, after S6 — the owner reworded items 9
    and 12 only; the check still passes and is looser than the rule; raised in the report.
- Size at the end: CLAUDE_V3.md 118,515 bytes, under the 125 KB warning; CLAUDE.md 19,424 bytes and 124 lines.

## [DOC r10] 2026-10-30 — S-08 build, round 2 of 2: owner rules R1-1 to R1-3; the language rule and validation

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-08-port-core at 6889b8c (round 1's commit), equal to its
  origin branch, clean, docs at r9; `git fetch`: `origin/v3` still 10d4388; round 1's PR is #24 (`git ls-remote` gives
  `refs/pull/24/head` = 6889b8c), open, not merged. No step is Done, so nothing is archived; S-08 stays In progress
  until its STATUS is written, then In review.
- Round 1's Later evidence: CI green on backend-linux and backend-windows for the round-1 commit on PR #24 (owner,
  2026-10-30).
- Owner answers to the round-1 report (owner, 2026-10-30), in substance:
  - R1-1: round 1's 742 counted lines are accepted as an owner exception. Owner rule: a round never stops, splits or
    moves work mid-round because of R-12; an overage is reported at the end of the round for the owner to decide, never
    a stop condition ("nothing must be interrupted, moved or stopped during the work"). R-12 is estimated in the spec
    round with the docs included, so splits are planned before any building. R-12 reworded in CLAUDE.md; S-08's stop
    condition on R-12 removed (no other live spec had one).
  - R1-2: doc-lint item 4 tightened to "no Done spec in §9", with a test (it guards §5 item 9); R-12's "a step may take
    several rounds on its branch" stays general; §0's work-flow text updated for several build rounds per step and R1-1.
  - R1-3: a green CI on the PR is the owner's evidence; no screenshots of step output unless a job is red. A manual AC
    for CI reads "the owner reports both jobs green", and Later evidence records "CI green" with the PR and date only.
    No live template or AC asked the owner for step output (only S-07's archived AC-6 did); A.2 now states the rule.
- Corrected in place (not Done; CLAUDE.md §5 item 7): §0's work-flow bullet; the S-08 spec's Rounds bullet and its stop
  conditions (R-12 is never a stop condition); A.2's evidence rule for CI.
- Lint item 4 (R1-2): `check_status` fails when §9 holds a Done spec, naming it; the module docstring records the
  change. Tests first (backend/tests/unit/test_check_docs.py): on round 1's lint the "Done spec left in §9" test failed,
  the lint printing "r1 · 2 IDs defined · 0 failures · 1 warnings → PASS" (1 failed, 4 passed); after the change, 5
  passed.
- Build round 2 (S-08 STATUS):
  - libtool/extraction/language.py: V2's letter sets, `_in_ranges` and `_count_scripts` (core/extraction.py lines
    649–666, 675–677, 680–696), byte-equal but for six en dashes on five comment lines written as hyphens (ruff's
    ambiguous-Unicode rule allows only the flagged Arabic characters); new: §2's rule, `DECIDING_SHARE` 0.70 (a
    constant until S-11, R-23), `LanguageResult` (language, deciding step, conflict; S7) and `derive_language`.
    libtool/extraction/validators.py: V2's `_clean_text` (lines 615–622) byte-equal; `validate_metadata` adapted from
    `_validate_and_fill` (MetadataV1's 8 keys plus `language`, a TypeError for a non-dict) with `METADATA_KEYS`, the
    list S-11's MetadataV1 is tested against (K-70). An AST comparison finds the three V2 functions and both letter-set
    constants unchanged.
  - Tests: test_language.py (V2's 15 items adapted, 11 new) and test_validators.py (13 adapted; 5 dropped by name:
    test_year_converted_flag_is_always_false ×4 and test_language_is_normalised; 3 new). With round 1: 101 unchanged,
    29 adapted and 5 dropped, as the spec says; 177 tests pass.
  - AC-7 with the built rule, on a copy of data/library.db (SHA-256, mtime and size unchanged; the copy deleted) and the
    15 ds@v1 references, counts only: `[DOC r8]`'s counts reproduced exactly (V2's records: 7 at step 1 and 2 at step 2
    on the whole title, 9 at step 1 on its first line, 0 conflicts; the references: 15 at step 1, 15 equal to the
    reference language, 0 conflicts).
  - R-12 (S2; reported at the round's end, never a stop, R1-1): round 2 counts 436 lines (full count 597);
    round 1 counted 742.
- Current-truth updates (item 10): §3.2 (the metric's modules), §4.2 (built in S-08), §4.3 (records, auth and
  extraction; a new domain row), §4.4 (the validators built), §4.10 (the hashing built).
- State changes: S-08 In progress → In review (both rounds); I-47 added (proposed, R-07).
- IDs changed: CLAUDE.md header, R-12. CLAUDE_V3: header; §0 (work flow); §3.2; §4.2; §4.3; §4.4; §4.10; §6 row S-08;
  §7 I-47 (added); §9 S-08 (Rounds bullet, stop conditions, STATUS); A.2. This file: this entry.
- Dismissed:
  - dismissed: moving lint item 4's STATUS checks onto In-review specs or new records now — beyond R1-2's ask; proposed
    as I-47 instead.
- Size at the end: CLAUDE_V3.md 120,848 bytes, under the 125 KB warning; CLAUDE.md 19,598 bytes and 124 lines.

## [S-08 RECORD] 2026-10-30 — archived verbatim from CLAUDE_V3 §9 at the S-09 spec kickoff (r11)

### S-08 — Port the pure V2 core with its tests
Type: build · Phase: P1 · Branch: v3-step-08-port-core · Depends on: S-07 · Decision output: none

Goal: the pure rules later steps rely on (language, metadata validation, duplicates, CSV export, password hashing, the
abstract metric) run in the V3 backend with V2's tests, each change listed and tested, and the lint fails on an unreadable
base; built in two rounds on this branch (S1 of `[DOC r9]`).
Why now:
- Observed: S-09 to S-23 build on these modules (§4.3); `[S-05 FINDINGS]` part B maps them and their 135 V2 test items.
- Observed (`[DOC r8]`): V2's `mixed` values are exactly its stored titles holding both scripts (the parallel line); a
  hash made at N=2^17 fails V2's verify (C7: ValueError at maxmem 64 and 128 MiB); the lint passes on an unreadable base.
Decided (binding for this step; owner, 2026-10-29, and S1–S7 of 2026-10-30 in `[DOC r9]`, where no other source is cited):
- Rounds (S1): round 1 builds the ports kept as V2, the shared edit-distance module, passwords with the trap and the I-45
  fix (AC-1, AC-2's round-1 items, AC-5, AC-6, AC-8); after its commit the owner opens a Draft PR and CI must be green.
  Round 2 builds the language rule and metadata validation (AC-1, AC-2's round-2 items, AC-3, AC-4, AC-7, AC-8); CI is
  green again, then the merge. S-09 waits for both. Each round reports its R-12 count at its end (S2; R1-1).
- Paths and lint (S7): `libtool/records/{duplicates, export_csv}.py`, `libtool/auth/passwords.py`,
  `libtool/domain/edit_distance.py` (Levenshtein and `cer_accuracy`, which S-23's telemetry reuses, MF-15),
  `backend/evals/abstract_metric.py` (the scoring normalizers), `libtool/extraction/{language, validators}.py`; ruff's
  `allowed-confusables` holds the flagged Arabic characters, the rules staying on for every other script; 0.90 and 70%†
  stay module constants until S-23 and S-11 wire them into settings (R-23).
- Ports (R-25, R-26): copied from `v2-final`, each file headed by its V2 path and `v2-final`; no V2 file imported, run
  or changed; stdlib only; S-07's gates (ruff, format, mypy --strict, pytest with `-X warn_default_encoding`, R-27;
  modules ≤ 400 lines, R-31); no provider call (R-19), so R-28's live smoke does not apply. Later steps never re-port.
- Kept as V2 (VC-13, VC-16, VC-18): duplicates (its own normalizer, 0.90 on title AND author, author first, the blank
  guard; §2; K-68, K-121 to K-123); CSV export (13 Arabic-headed columns, BOM, CRLF, stdlib quoting, its labels with
  `mixed` kept for V2 rows, R-17; K-16, K-127, I-44); the metric (L1, L2 for scoring only, R-17; Levenshtein;
  `cer_accuracy` and its empty semantics; `abstract_acc@v1`, §3.2; K-35, K-75, K-77, K-89; never NC-20's difflib).
- Language (§2; K-28, K-41, K-61, M3, OD-01, OD-33): the binary rule replaces V2's (VC-08); V2's letter sets and counting
  are kept (tatweel counts as Arabic); `mixed`, the 15% rule and the model fallback are not carried (K-42, K-60); one
  result holds the language, the deciding step and the conflict (S7), and S-11 tests MetadataV1 against the validator's
  key list (K-70).
- Validation (K-59; §4.4): MetadataV1's 8 keys plus `language`; missing → null, extras dropped, trim, blank → null; a
  literal `year` (R-17); no `year_converted` (NC-22, K-62, K-63); no ExtractionError or JSON parser (K-58; K-66 is S-10's).
- Passwords (§4.10; K-103, K-104, K-108, MF-36, C7, VC-15): N=2^17, r=8, p=1 (OWASP's minimum) with maxmem 256 MiB in
  both functions; V2's format, salt, key length, constant-time compare, fail-closed parsing, username and length rules
  (I-07 at S-19); V2's own hashes (n=2^14) keep verifying.
- Tests (part B: 117 unchanged, 18 adapted): 101 V2 items unchanged (metric 32, duplicates 31, export 14, passwords 24:
  bodies and parameters as at `v2-final`; imports, the header and mypy's annotations may differ); 29 adapted (language
  15: 14 keep input and expected value, the bilingual title now expects null; validation 13: the V3 name and keys, a
  TypeError for a non-dict; the passwords purity test: V3 module names); 5 dropped (test_year_converted_flag_is_always_false
  ×4, NC-22; test_language_is_normalised, K-60); new: the language steps, the 70% edge, `language_conflict`, the trap.
  Round 1 carries 102 of the 135 items (metric, duplicates, export, passwords), round 2 the other 33.
- I-45 (B4, S5): item 5 fails whenever the base ref or a base doc is unreadable, naming which; the bootstrap path is
  removed; the test runs first against the r8 lint (R-28).
Open for proposal: none (the owner answered Q1–Q10 of `[DOC r8]` on 2026-10-30; `[DOC r9]`).
Out of scope (home): flags, title composition, page joining, typed outcomes (S-11; K-52, K-64, K-66, K-158); the runner
  and other §3.2 metrics (S-12; K-38, K-78, K-89's runner, K-91, MF-08, MF-11); accounts, the reset script, rehash on
  login, K-104's storage tests (S-19; K-10, K-105, K-107, K-110, OD-10); records, required fields, the duplicate check,
  the CSV route, telemetry (S-23; K-13, K-32, K-97, K-124, K-128, OD-31, OD-32); the review UI (S-28; K-65, K-125, K-126,
  K-157); V2's stored language values (I-46); the open field-contract items (I-04; OD-02 to OD-06, OD-34).
Acceptance criteria:
- AC-1 [static] (each round) each port's diff against `git show v2-final:<path>` holds only its header, imports, mypy's
  type arguments and its listed changes; no V2 module imported; stdlib imports only.
- AC-2 [unit] the 135 V2 items: 101 unchanged and 29 adapted pass, 5 dropped by name; collected counts per file (round
  1: metric 32, duplicates 31, export 14, passwords 25; round 2: language 15, validation 18).
- AC-3 [unit] (round 2) language: each step as §2 says; exactly 70% decides, just below does not; digits, punctuation and other
  scripts ignored; `language_conflict` only when title and college with department give different scripts; null when
  nothing decides; never `mixed`.
- AC-4 [unit] (round 2) validation: the 9 keys; missing → null; extras dropped; trim and blank → null; literal `year`; no
  `year_converted`; `language` by §2; a non-dict raises TypeError.
- AC-5 [unit] (round 1) passwords: a new hash starts `scrypt$131072$8$1$`, verifies, and a wrong password fails; a hash at V2's
  n=2^14 verifies; a new hash checked with V2's 64 MiB maxmem fails closed (the trap, kept as a test).
- AC-6 [unit] (round 1) I-45: the new tests fail on the r8 lint (output recorded), then pass: an unresolvable `--base`
  and a base missing a doc fail item 5; an unchanged readable base passes.
- AC-7 [static] (round 2) the built rule reproduces `[DOC r8]`'s counts on a deleted copy of data/library.db and on the 15 ds@v1
  references (R-10: counts only; the database's SHA-256 and mtime unchanged).
- AC-8 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines; the round's changed
  lines against R-12, counted as R-12 says; `git status --short` only Touches; doc lint PASS.
Evidence to show: the AC commands with output; per-port diff summaries; collected items per file and category.
Rollback: revert the PR (code, tests and docs only; no data, schema, settings or CI change).
Stop conditions: a port needs a dependency, a V2 import, a provider call or a settings change (S7 keeps 0.90 and 70%† as
  constants); an unchanged V2 test fails (report the difference; never edit the test to pass); AC-7's counts differ
  unexplained; real data would enter a fixture, log, test or doc beyond R-10's exception. R-12 is never a stop
  condition: each round reports its count at the end (R1-1).
Touches (expected): round 1: backend/libtool/{records, auth, domain}/ and backend/evals/ (new) with their tests in
  backend/tests/unit/, backend/pyproject.toml (mypy's files; `allowed-confusables`), tools/check_docs.py and its test,
  CLAUDE.md (header; R-12 and §5 items 9 and 12: S1, S2, S6); round 2: backend/libtool/extraction/ (new) with its tests;
  both: CLAUDE_V3.md (STATUS; §2, §3.2, §4.2 to §4.4, §4.10 current truth), CLAUDE_V3_HISTORY.md. Must not touch: the
  §4.2 V2 runtime files, venv/, eval/, data/, backend/.env, .github/, backend/uv.lock, settings.py and settings.toml (S7).
STATUS · written 2026-10-30 on v3-step-08-port-core · rounds 1 and 2
Merged: PR #24 · 63e88be · 2026-10-30
Result: V2's duplicate check, CSV export, abstract metric, password hashing (now at N=2^17) and metadata validation run
  in the V3 backend with V2's tests; §2's binary language rule replaces V2's; the doc lint fails on an unreadable base.
Evidence: - [static] AC-1 each port's diff vs `git show v2-final:<path>` holds only listed kinds; AST: V2's bodies unchanged
  but `_SCRYPT_N`, `_MAXMEM` and the replaced language rule and validator (`[DOC r9]`, `[DOC r10]`)
  - [unit] AC-2 135 V2 items: 101 unchanged and 29 adapted pass, 5 dropped by name; AC-3 to AC-6 and the item 4 tests
  pass · `.venv/bin/python -X warn_default_encoding -m pytest` → 177 passed · [static] AC-7 the built rule reproduces
  `[DOC r8]`'s counts (a deleted copy of data/library.db; the 15 references: 15 at step 1, 0 conflicts); AC-8 ruff,
  format and mypy clean, doc lint PASS · [manual] round 1: CI green on PR #24 (2026-10-30)
Not verified: CI for round 2 (the owner reports both jobs green); I-45's blobless-clone case itself
Deviations from spec: R-12 per round (S2): round 1 742 (owner exception, R1-1), round 2 436; ruff layout, three
  type-ignores and a multiplication sign and six en dashes written in ASCII in ported comments (`[DOC r9]`, `[DOC r10]`)
Scope proof: `git status --short` → the Touches only; V2 runtime, venv/, eval/, data/, .github/, backend/.env intact
Current-truth updates: §3.2, §4.2, §4.3, §4.4, §4.10     Rules/decisions: R-12; §5 items 9, 12; D-14     Follow-ups: closed I-45 · opened I-47
Later evidence (r11, 2026-10-30): CI green on round 2 (owner, 2026-10-30, PR #24)

## [DOC r11] 2026-10-30 — S-09 spec round: kickoff (S-08 Done and archived; I-47 decided); the S-09 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-09-image-pipeline at 63e88be, equal to `origin/v3` and to its
  origin branch, clean, docs at r10. `git fetch`: S-08's PR #24 is merged into `v3` as a merge commit (63e88be,
  2026-10-30 22:32 +0300, "Merge pull request #24 from MB-1424/v3-step-08-port-core"; parents 10d4388, the previous `v3`
  tip, and 94656a1, round 2's commit); no step In progress and no other step In review.
- State changes: S-08 In review → Done (Merged: PR #24 · 63e88be · 2026-10-30); S-09 Proposed → Planned (this spec
  round; the §9 spec replaces its §6 outline); header Now S-09 (Planned), Next S-04.
- S-08's STATUS before the move: the Merged line filled, and "Later evidence (r11, 2026-10-30): CI green on round 2
  (owner, 2026-10-30, PR #24)" appended (A.2).
- Archival (item 9): `[S-08 RECORD]` (95 lines, 9,936 bytes, SHA-256
  0211884f5db3b277c707741222992c975906a6d0012235234b982be2092f6bd3) moved verbatim; it equals §9 lines 942–1035 at
  63e88be but for the two kickoff edits above. Item 12: CLAUDE_V3.md was 110,703 bytes after the move, under the
  warning, so no block moved.
- Owner decision (owner, 2026-10-30), recorded: I-47 is fixed as a small item in the build of the next step, S-09, with
  a test that fails first on the r10 lint; it sits in the S-09 spec (Decided, AC-10, Touches) and in I-47's next action.
- Read-only checks (nothing installed, built or committed; R-10: counts and item numbers only):
  - The eval photos (`git ls-files`, `file`, `sips -g`): 48, all HEIF (HEVC) named .jpg, 9:16 (32 at 4536×8064, 15 at
    3213×5712, item13's cover at 2268×4032), 8-bit RGB without alpha; `sips` reports no EXIF orientation on any.
  - inner.jpg looked at on all 15 items, each beside its cover.jpg (converted by `sips` into the session's scratchpad
    outside the repository, deleted afterwards): inner.jpg is the title page on 15 of 15: 12 thesis title pages (a
    white printed page with the university header, title, degree statement, student, supervisor and year) and 3 book
    title pages (13 and 15 printed, 14 decorated like its cover). The 12 thesis covers repeat their title page in gold
    on a dark binding; item07's cover carries a college and department header its title page lacks (for S-04's
    metadata comparison). For the crop: thesis title pages lie on light surfaces; the facing page shows on 05, 06, 07,
    11 and 12; item10's page is tilted; item13's title page fills the frame; item14's is curved; item15's is tilted
    under a shadow. Three abstract photos (01, 05, 12): white pages filling most of the frame.
  - Claude's resize rule (below), run on the eval sizes: 4536×8064, 3213×5712 and 2268×4032 all give 1449×2576 at
    4,784 visual tokens (`[S-05 FINDINGS]` C1 confirmed). An A4-shaped crop 85% of a photo's width gives 1624×2296 at
    4,756 tokens, where the same page inside the full photo gets about 1232×1742 px: about 1.7 times the page's pixels
    for the same token cost.
- External facts verified on 2026-10-30 (pages read; PyPI through its JSON API at 19:47 UTC; the 7-day cutoff is
  2026-10-23 19:47 UTC):
  - https://platform.claude.com/docs/en/build-with-claude/vision.md : JPEG, PNG, GIF and WebP only (an animation: its
    first frame); 8000 × 8000 px maximum; 10 MB per image base64-encoded on the Claude API; 128 MB per request on the
    first-party API (`[S-36 FINDINGS]` F4 recorded 32 MB; no binding text cites it); more than 20 images per request
    tighten the per-image limit; visual tokens ⌈w/28⌉ × ⌈h/28⌉; the high-resolution tier, Claude 4.7 and later models:
    2,576 px and 4,784 tokens; Claude reads no image metadata; "Consider pre-resizing your images, cropping them, or
    both"; "Avoid cropping out key visual context solely to enlarge the text"; heavy JPEG compression "can make text
    difficult to read", so inspect the images actually sent.
  - https://platform.claude.com/docs/en/build-with-claude/vision-coordinates.md : the resize rule is the largest
    aspect-preserving size with ⌈w/28⌉·28 and ⌈h/28⌉·28 within the edge limit and ⌈w/28⌉ × ⌈h/28⌉ within the token
    limit, the short edge rounded half to even, with a reference implementation and examples (1075×1520 → 924×1307 on
    the standard tier); Claude pads to multiples of 28 itself; `"transformations": {"oversized_image": "error"}` on the
    image block turns a would-be resize into a 400 `invalid_request_error` (F4's nesting, now read on the page).
  - https://pypi.org/pypi/<name>/json : the pins below; per-version vulnerabilities: Pillow 12.3.0 lists 55 records,
    39 distinct advisories, all fixed in 13.0.0 (among them the MPO decompression-bomb bypass, PNG eXIf parsing and
    JPEG draft decoding); none for Pillow 13.0.0, pillow-heif 1.8.1 or pi-heif 1.4.0. pi-heif's description: a light
    version "with more permissive license for binary wheels" that "includes only `HEIF` decoder".
  - https://github.com/bigcat88/pillow_heif/blob/master/CHANGELOG.md : 1.4.0 bundled libheif 1.23.0 and libde265
    1.1.0; 1.5.0 (2026-07-22): "`pi-heif` package is discontinued, `1.4.0` is its final release"; 1.6.0 removed a
    conflicting GPLv2 classifier ("the package license is `BSD-3-Clause`") and lists the wheels' bundled licences in
    LICENSES_bundled.txt; 1.8.0 fixed a segmentation fault on a metadata item type that is not valid UTF-8; 1.8.1
    (2026-10-11): libheif 1.23.6, x265 4.3, "the last version that supports `Python 3.10` and `Pillow` `11`/`12`"
    (1.9.0 will require Pillow 13). https://github.com/bigcat88/pillow_heif (README): pi-heif's "prebuilt wheels bundle
    libheif 1.23.0, which is affected by CVE-2026-84383"; "If you decode untrusted HEIC/HEIF files, migrate to the
    latest pillow-heif release." https://github.com/bigcat88/pillow_heif/blob/master/LICENSES_bundled.txt : the source
    is BSD-3-Clause; "License for "pillow-heif" binary wheels: GPLv2, due to base library licenses" (libheif LGPLv3,
    libde265 LGPLv3, x265 GPLv2, the MinGW-w64 runtime in Windows wheels). The three files, read raw as well: the CVE is
    "a heap buffer overflow that can be triggered by decoding a crafted HEIC file"; an unreleased 1.9.0 section raises
    the minimum Pillow to 13.0.0, moves to libheif 1.23.7 (which LICENSES_bundled.txt on master already names) and fixes
    a Pillow DeprecationWarning (`Image.getdata`, deprecated since Pillow 12.1.0) that saving a YCbCr image emitted.
  - https://github.com/strukturag/libheif/releases : v1.23.2 fixes CVE-2026-84383 (GHSA-g89c-p67h-r497, a heap buffer
    overflow through duplicate alpha planes, critical) and other critical out-of-bounds bugs, one with "A working
    code-execution exploit was confirmed"; v1.23.3 to v1.23.6 list further critical and high fixes.
  - https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html : Python 3.10 dropped; `get_child_images()` moved
    to `ImageFile`; `Image._show` and `ExifTags.IFD.Makernote` removed; 38 security advisories fixed (2 critical).
    https://pillow.readthedocs.io/en/stable/reference/Image.html : `Image.open` is lazy (pixel data is read on
    processing or `load()`); `formats` restricts the formats tried; DecompressionBombError above twice
    `MAX_IMAGE_PIXELS`.
  - https://pillow-heif.readthedocs.io/en/latest/options.html : `DISABLE_SECURITY_LIMITS` defaults to False; with
    THUMBNAILS on, the Pillow plugin may decode an embedded thumbnail for `draft` or `thumbnail()`; DEPTH_IMAGES and
    AUX_IMAGES default to on.
  - Unverified: whether pillow-heif 1.8.1 or pi-heif 1.4.0 works with Pillow 13.0.0 without a warning (both predate it;
    pytest turns warnings into errors; the build's tests show it); what the licences mean for a per-PC bundle or a
    server; HEVC patent licensing (I-15; not legal advice).
- Pins (R-26; Q4 of `[DOC r6]`; S-09 installs pillow and the decoder of Q1 only; Python 3.14 = cp314 or abi3 wheels for
  macOS arm64, Linux x86_64 and Windows amd64, "the three"):

| Package | Pin by the rule | Uploaded (UTC) | Python 3.14 wheels | Licence | Note |
|---|---|---|---|---|---|
| pillow | 13.0.0 | 2026-10-16 22:15 | yes, the three (4.9–7.3 MB) | MIT-CMU | latest; §4.15 names 12.3.0 (2026-07-01), with 39 advisories listed, all fixed in 13.0.0; requires Python ≥ 3.11 |
| pillow-heif (Q1 a) | 1.8.1 | 2026-10-11 11:16 | yes, the three (4.3–6.8 MB) | source BSD-3-Clause; wheels GPLv2 (x265) | latest; libheif 1.23.6; requires pillow ≥ 11.1.0; §4.15 names 1.8.0 (2026-09-22) |
| pi-heif (Q1 b, c) | 1.4.0 | 2026-06-10 16:02 | yes, the three (1.0–2.5 MB; classifiers stop at 3.13) | metadata BSD-3-Clause, classifier LGPLv3 | final release; libheif 1.23.0 (CVE-2026-84383); requires pillow ≥ 11.1.0 |
| numpy (Q2 b, c only) | 2.5.4 | 2026-10-10 20:02 | yes, the three (5.5–16.7 MB) | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | latest |
| opencv-python-headless (Q2 c only) | 5.0.0.93 | 2026-07-02 05:50 | yes, abi3 on the three (43.8–61.2 MB) | Apache 2.0 (metadata) | latest; needs numpy ≥ 2; bundled libraries' licences not checked |

- D-28's revisit trigger "pi-heif maintenance stops" fired (the changelog and README above). R-08 does not apply (D-28
  lists no rejected alternative); D-28 stays Proposed and goes to the owner as Q1. The pi-heif licence conflict of
  `[DOC r6]` (metadata BSD-3-Clause, classifier LGPLv3) is the project's source licence against the licence of the
  libraries its wheels bundle (libheif and libde265, LGPLv3), the split pillow-heif documented in 1.6.0 (source
  BSD-3-Clause, wheels GPLv2 through x265). For distribution (I-15; not legal advice): a bundle with pi-heif wheels
  conveys LGPLv3 libraries (their notices and source, kept replaceable); one with pillow-heif wheels also conveys a
  GPLv2 encoder that V3 never calls; whether a server deployment distributes anything is part of the same question.
- Owner questions raised in the report, not applied (the round-1 kickoff records the answers in the S-09 spec):
  - Q1 HEIC decoder (D-28): (a) pillow-heif 1.8.1 now, D-28 Accepted with its fired trigger recorded and no parity
    run, nothing distributed before licence advice (recommended); (b) D-28 as written: pi-heif 1.4.0 in the lock and a
    parity run against pillow-heif 1.8.1 in a throwaway environment, decided after round 2; (c) pi-heif 1.4.0 without
    parity.
  - Q2 Page crop method (R-26): (a) Pillow alone (recommended); (b) numpy with Pillow; (c) OpenCV headless with numpy;
    (d) no automatic crop (reverses decision 15 of `[DOC r4]`).
  - Q3 Per-slot starting targets†: (a) the tier cap, 2576 px and 4,784 tokens, for all three slots, each its own
    setting (recommended); (b) the cover at a 2048 px edge (1150×2044, 3,066 tokens on a 9:16 photo); (c) other
    values. D-33 rejected "one size for all slots" (NC-11): (a) keeps three settings whose starting values coincide
    because the cap binds on every 9:16 photo.
  - Q4 The contact sheet and per-photo table (R-10): (a) a gitignored `eval/local/` (recommended); (b) a folder outside
    the repository; (c) a temporary folder deleted after the owner's look.
  - Q5 Pipeline defaults†: 64 MP, a 20 s decode timeout, JPEG quality 90 with Pillow's default subsampling, a 480 px
    thumbnail, a 3% crop margin, colour profiles dropped without conversion, AVIF and multi-frame files other than MPO
    refused: accept all (recommended) or change any.
  - Q6 Rounds (R-12): (a) three, of about 635, 545 and 530 changed lines with the docs, about 1,710 in all
    (recommended); (b) two, of about 1,000 and 710, an owner exception; (c) four, of about 450, about 100 more doc lines.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-09 outline, replaced by the §9 spec.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §6 rows S-08 and S-09; §6 outline S-09 (removed); §7 I-47; §9 S-08
  (Merged line; Later evidence; archived), S-09 (spec added). This file: `[S-08 RECORD]` and this entry.
- Dismissed:
  - dismissed: correcting the S-04 outline's "the spec round checks which photo is the title page" now — outside this
    round's scope; the S-04 spec round reads the finding above.
  - dismissed: correcting §4.4's "JPEG ≤ 10 MB" (the limit counts the base64 encoding) and §4.15's "wheels listed for
    Windows and macOS only, Linux to be checked" now — S-09's build rewrites both as current truth (its Touches).
  - dismissed: a `[CORRECTION]` entry for `[S-36 FINDINGS]` F4's 32 MB request limit — no binding text cites it; the
    128 MB on today's page is recorded above.
- Documentation domains: platform.claude.com, pypi.org, github.com, pillow.readthedocs.io, pillow-heif.readthedocs.io
- Size at the end: CLAUDE_V3.md 122,248 bytes, under the 125 KB warning; CLAUDE.md 19,598 bytes and 124 lines.

## [DOC r12] 2026-10-31 — S-09 build, round 1 of 3: owner answers Q1–Q6 (D-28 Accepted); pins, settings, sniff, decode

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-09-image-pipeline at 4dda2ae (the r11 spec round), equal to
  its origin branch, clean, docs at r11; `git fetch`: `origin/v3` still 63e88be, so no merged step to record and nothing
  to archive. S-09 Planned → In progress (definition of ready, A.1: S-08 Done; Q1–Q6 answered; every AC tagged; rollback
  and stop conditions filled in; the ledger rows cited).
- Owner answers to `[DOC r11]` Q1–Q6 (owner, 2026-10-31), in substance:
  - Q1 (a): pillow-heif 1.8.1 now. D-28 Accepted with its fired trigger recorded (pi-heif discontinued at 1.4.0; its
    bundled libheif 1.23.0 has CVE-2026-84383); pi-heif joins D-28's Rejected list with that reason; no parity run;
    nothing is distributed before licence advice (the wheels are GPLv2; I-15).
  - Q2 (a): the page crop uses Pillow only, no new library; the full photo whenever the crop is unsure; a stronger
    method only if S-04 and S-37 show that the crop helps and falls back too often.
  - Q3 (a): `title_page`, `cover` and `abstract_page` each keep their own setting, all starting at 2576 px and 4,784
    tokens†; the owner confirms that this keeps D-33's rejection of "one size for all slots".
  - Q4 (a): the contact sheet and the per-photo table go to a gitignored `eval/local/` folder (R-10).
  - Q5: the pipeline defaults as proposed: 64 MP†, a decode timeout of 20 s†, JPEG quality 90†, a 480 px thumbnail†, a
    3% crop margin†; colour profiles dropped without conversion; AVIF and multi-frame files refused, except MPO.
  - Q6 (a): three rounds as planned, a Draft PR after round 1, CI green each round.
  - Working rule (owner, 2026-10-31, restating R-12 as worded at r10): this round runs to its end; it never stops,
    splits, moves work, archives or compacts because of R-12's line count or CLAUDE_V3.md's size; a size warning stays a
    warning (the lint still passes) and is handled at the next kickoff, never mid-round.
- State changes: S-09 Planned → In progress; D-28 Proposed → Accepted (explicit, 2026-10-31; S-09 Q1). D-28's row: the
  decision names pillow-heif, no parity run and no distribution before licence advice; the fired trigger is recorded in
  the decision text; Rejected: pi-heif with the reason above; Revisit trigger: licence advice (I-15), the fired one
  removed. D-33 stays Proposed (decided after round 3's evidence).
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-09 spec (Decision output; Goal; the Decided header; pipeline
  items 3, 4 and 6; Page crop; Pins; the D-28 item; the D-33 item; Tests; Rounds; Ledger; Open for proposal; AC-1, AC-8,
  AC-9; Stop conditions; Touches); §4.4 step 4 (the crop uses Pillow only, Q2; each JPEG ≤ 10 MB once base64-encoded,
  as the API counts it: the error flagged in `[DOC r11]`); §4.15 (pillow 13.0.0; HEIC: pillow-heif 1.8.1 per D-28, so
  the pi-heif wheel note flagged in `[DOC r11]` is moot and removed); §4.16's packaging row (pillow-heif's GPLv2 wheels,
  D-28, no longer "if pillow-heif").
- Install-time re-read (2026-10-31 06:11 UTC; 7-day cutoff 2026-10-24 06:11 UTC; https://pypi.org/pypi/<name>/json and
  https://pypi.org/pypi/<name>/<version>/json): `[DOC r11]`'s rows for pillow and pillow-heif hold unchanged. pillow
  13.0.0 (2026-10-16 22:15) and pillow-heif 1.8.1 (2026-10-11 11:16) are still the latest releases, neither yanked, no
  advisory listed, cp314 wheels for macOS arm64, Linux x86_64 and Windows amd64, licences as recorded (MIT-CMU;
  BSD-3-Clause source, GPLv2 wheels). `exclude-newer` moved from 2026-10-22T12:46:00Z to 2026-10-24T06:15:00Z (the lock
  time minus 7 days). `uv lock` added exactly pillow and pillow-heif (20 packages resolved, every earlier pin unchanged);
  `uv sync --locked` installed them; `uv lock --check` passes. Installed: libheif 1.23.6 with the x265 encoder and the
  libde265 1.1.3 decoder (`pillow_heif.libheif_info()`).
- Build round 1 (S-09 STATUS):
  - Settings: settings.toml's required `[images]` table (max_pixels 64_000_000, jpeg_quality 90, thumbnail_long_edge_px
    480; title_page, cover and abstract_page each with max_edge_px 2576 and max_visual_tokens 4784). `ImageSettings` and
    `SlotTarget` are strict (a string or a float where an integer belongs is refused, R-23), with bounds: max_pixels
    1,000,000 to 89,478,485 (Pillow's warning line, so an accepted image never trips Pillow's own check), quality 1 to
    95, thumbnail 64 to 1024 px, a target's edge 28 to 2576 px and its tokens 1 to 4,784. The tier's two numbers are
    named constants in settings.py (external facts, not tunables). settings_version stays 1 (proposal: no settings
    file other than the committed one exists to tell apart).
  - libtool/images/: errors.py (`ImageError` with the three upload codes of §4.12 used so far), sniff.py and decode.py
    (the module names proposed under "Open for proposal"). `_correct_orientation` is copied from V2's
    core/image_processing.py at v2-final under its header (R-25), changed to turn the image in place.
  - Build findings (probed in a scratch script with warnings as errors, then in the tests): neither pillow 13.0.0 nor
    pillow-heif 1.8.1 warned; no format decodes pixel data in `Image.open` (load spies on JPEG, MPO, PNG, WEBP, HEIF,
    APNG and animated WEBP); `formats=["JPEG"]` opens an MPO; pillow-heif's plugin accepts a file by its major brand
    alone (heic, heix, heim, heis, hevc, hevx, hevm, hevs, mif1, msf1), so the sniff also requires an HEVC brand and
    refuses an AVIF file under mif1; pillow-heif applies irot and imir while decoding and resets the EXIF orientation
    to 1 (the original kept in its info), so `exif_transpose` cannot turn a HEIF twice; given EXIF bytes with
    orientation 6, its encoder writes an irot and keeps the EXIF tag, the iPhone-like sample the test uses; a 16-bit
    grey PNG opens as I;16, which `convert("RGB")` clips to white above 255, so the decoder keeps the high byte, as
    Pillow does for 16-bit colour; Pillow warns above 89,478,485 pixels and raises DecompressionBombError above twice
    that.
  - The eval photos, read only (counts only, R-10): all 48 have the major brand heic (33 also list tmap, the HDR
    tone-map brand) and open with pillow-heif as one RGB frame at the size `sips` reports, with no orientation; each
    carries EXIF, XMP and an ICC profile, which the decoder drops.
  - Tests: test_image_sniff.py (18 cases) and test_image_decode.py (50) for AC-2; test_settings.py gains 14 for AC-3,
    its earlier cases unchanged (the helper now appends a valid `[images]` table). Each guard was checked by a
    mutation in a scratch copy outside the repository: dropping the pixel check, the frame check, the orientation, the
    16-bit scaling, the alpha flattening, the info clearing or the HEVC-brand rule, or turning a HEIF twice, fails 1 to
    7 cases each; opening with every format instead of the sniffed one fails none (each admitted signature has one
    Pillow opener), so that guard stays untested.
  - Deviation: a 16-bit grey PNG's transparent key colour is dropped, not flattened (after the scaling it would match
    other pixels); a rare case, and the eval set holds no PNG.
  - R-12 (reported at the round's end, never a stop): code and config 265, tests 450, docs 202; round 1 917
    counted lines, the full count, with the lockfile excluded and no verbatim V2 port; the spec round estimated 635.
- Current-truth updates (item 10): §4.2, §4.3 (images), §4.4 (steps 1 and 3 built), §4.14 (the image matrix), §4.15
  (pillow and pillow-heif installed).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.2; §4.3; §4.4; §4.14; §4.15; §4.16; D-28; §6 row S-09; §9 S-09
  (corrected; STATUS round 1). This file: this entry.
- Dismissed:
  - dismissed: rewording §4.4 step 4's "assert both" to the spec's "explicit checks, never `assert`" now — round 2
    builds the sizing and writes that step's current truth.
- Size at the end: CLAUDE_V3.md 125,010 bytes, over the 125 KB warning (the lint warns; the next kickoff compacts,
  owner, 2026-10-31); CLAUDE.md 19,598 bytes and 124 lines.

## [I-47 CLOSED] 2026-10-31 — Lint item 4 checks the STATUS of each new record

Row at closing:
| I-47 | debt | L | Lint item 4 now fails any Done spec left in §9 (S-08; owner, 2026-10-30), so its STATUS checks (a filled Merged line, a Not verified line, at most 15 lines) run only on a doc set that already fails, and a STATUS archived to HISTORY with "Merged: —" would pass unseen; checking each `[S-xx RECORD]` added since the base would keep that guard | S-09's build (owner, 2026-10-30): item 4 also checks each `[S-xx RECORD]` added since the base, with a test that fails first on the r10 lint | — |

Answer (owner, 2026-10-30; fixed in S-09 round 2): item 4 also checks the STATUS of each `[S-xx RECORD]` added since
the base (a filled Merged line, a Not verified line, no "pending merge" or "not started", at most 15 counted lines);
records already at the base are not checked again (tools/check_docs.py: `record_status_blocks` and
`check_status_block`; `main` reads the base once for items 4 and 5). The tests (backend/tests/unit/test_check_docs.py,
synthetic doc sets in a temporary folder): a new record with "Merged: —", without a Not verified line or with 16
counted lines fails item 4; a complete new record of 15 counted lines passes; a bad record already at the base is not
checked again; the repository's `[S-08 RECORD]`, read from the working tree, raises no item-4 finding. Run first on
the r12 lint (unchanged since r10): 3 failed and 8 passed, each failure printing "r2 · 2 IDs defined · 0 failures · 1
warnings → PASS"; after the fix, 11 passed. On a scratch copy of the real docs with the base at 63e88be and the S-08
record's Merged line set to "—", the lint printed "FAIL [item 4] [S-08 RECORD] STATUS: the Merged: value is missing
or starts with '—'"; it runs under the system Python 3.9.6 as well.

## [DOC r13] 2026-10-31 — S-09 build, round 2 of 3: owner answers M1–M4; sizing, encoding, the eval-photo check, I-47

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-09-image-pipeline at d6f3ab4 (round 1's commit), equal to
  its origin branch, clean, docs at r12; `git fetch`: `origin/v3` still 63e88be, so no merged step to record and nothing
  to archive; round 1's Draft PR is #25 (`git ls-remote` gives `refs/pull/25/head` = d6f3ab4). S-09 stays In progress.
- Round 1's Later evidence: CI green on both jobs on the Draft PR (owner, 2026-10-31); appended to S-09's STATUS.
- Owner answers to the round-1 report (owner, 2026-10-31), in substance:
  - M1: round 1's 917 lines are reported and accepted; three rounds kept.
  - M2: D-28 gains a revisit trigger: pillow-heif maintenance stops, or an advisory applies to its bundled libheif.
  - M3: CLAUDE_V3.md's size warning stays until S-09 merges: no compaction at the round 2 or round 3 kickoff; the
    kickoff after the merge archives S-09's spec and STATUS (item 9), which clears it. The size issue proposed in the
    round-1 report (numbered 48 there) is not added.
  - M4: accepted as proposed: the module names `errors`, `sniff` and `decode`; `settings_version` 1; the strict settings
    bounds; the 16-bit grey PNG transparent-key drop. The issue proposed as number 49 (Python warnings into the log
    through `logging.captureWarnings`) goes into S-38's outline instead of a new issue.
  - Working rule (owner, 2026-10-31; R-12 as worded at r10): this round runs to its end; it never stops, splits, moves
    work, archives or compacts because of R-12's line count or CLAUDE_V3.md's size; the size warning stays a warning
    and is handled at the kickoff after S-09 merges.
- Corrected in place (not Done; CLAUDE.md §5 item 7): D-28's Revisit trigger (M2); the S-38 outline (M4).
- Build round 2 (S-09 STATUS):
  - libtool/images/sizing.py: Claude's reference implementation (`count_image_tokens`, `resized_size`), re-read on the
    vision-coordinates page on 2026-10-31 and identical to the code `[DOC r11]` ran; its inner `fits` lifted to module
    level; no default limits. libtool/images/normalize.py: `normalize_image(data, role, settings)` decodes, sizes the
    image to its slot's own target (`slot_target`), resizing with LANCZOS only when the rule shrinks it, encodes JPEG at
    `jpeg_quality`, makes the thumbnail from the normalized image and checks its output explicitly (the target by the
    same `fits`, never enlarged, the thumbnail's edge, base64 ≤ 10,000,000 bytes, RGB, no metadata segment), a breach
    raising the new `ImageInvariantError` (errors.py). V2's `_resize_to_max_edge` (now the thumbnail) and
    `_encode_base64_jpeg` are copied under the module's header (R-25) with their changes listed; `Image.LANCZOS` is
    written `Image.Resampling.LANCZOS`, the name Pillow 13's type hints declare (the old one still runs, untyped).
  - Verified 2026-10-31 07:02 UTC (pages read raw): https://platform.claude.com/docs/en/build-with-claude/vision.md :
    8000 x 8000 px per image; 10 MB per image base64-encoded on the Claude API (counted here as 10,000,000 bytes); 128
    MB per request; over 20 images in a request bring a stricter per-image limit (3,000 px keeps under it); the tier
    table (high-resolution: Claude 4.7 and later models, 2,576 px and 4,784 tokens) and its sizes.
    https://platform.claude.com/docs/en/build-with-claude/vision-coordinates.md : the reference implementation, whose
    comments say the live API resolves an exact .5 tie of the short edge toward the even neighbour.
  - Finding: the vision page's table lists 2000 x 1500 → 1269 x 952 on the standard tier, where the reference
    implementation gives 1270 x 952 (1270 / (4/3) = 952.5, a tie rounded to the even 952); both cost 1,564 tokens and fit
    the limits, so Claude resizes neither; the tests follow the reference and also check that 1269 x 952 fits.
  - AC-7, `.venv/bin/python -X warn_default_encoding -m evals.image_check` on the Mac (read only; sizes and counts only,
    R-10): the 48 eval photos, 15 title_page, 15 cover and 18 abstract_page, each decode at the size sips reports, keep
    their portrait orientation and leave whole as 1449 x 2576 at 4,784 tokens; JPEG 276,544 to 1,222,671 bytes (base64
    at most 1,630,228); thumbnails 270 x 480; 246 to 1,207 ms per photo (role means 703 to 788 ms); exit 0; 37 s in all;
    `git status` lists nothing under eval/ before or after. No test or CI step reads eval/ (a grep of backend/tests and
    .github finds none; pytest collects only tests/).
  - AC-10: see `[I-47 CLOSED]`.
  - Tests: test_image_sizing.py (22 cases), test_image_normalize.py (13) and test_check_docs.py (6 new); 300 pass. Each
    guard was checked by a mutation in a scratch copy outside the repository: dropping the resize, the thumbnail, a
    slot's own target, the configured quality, the edge check's 28-pixel padding, the target check, the base64 check,
    the RGB check or the metadata check, or truncating or rounding half up the short edge, fails 1 to 7 cases each. The
    first pass let truncation through (every documented size is exact or an even-floored tie), so a case derived by
    hand was added: 1000 x 600 at a 500 px edge → 476 x 286 (476 = 17 x 28; 285.6 rounds to 286).
  - tools/check_docs.py is 531 lines (501 before this round), above R-31's warning line of about 400 since S-08; raised
    in the report (R-07), not added as an issue.
  - R-12 (reported at the round's end, never a stop): code 438, tests 274, docs 151; round 2 863 counted
    lines, the full count, with no lockfile change and no verbatim V2 port; the spec round estimated 545.
- Corrected in place (not Done; CLAUDE.md §5 item 7), besides the kickoff's: the S-09 spec's pipeline item 3 (M4) and
  Open for proposal (decided by M4 and Q5); S-09's STATUS (rounds 1 and 2); §4.4 step 4's "assert both" → "check both",
  as `[DOC r12]` left it for this round.
- Current-truth updates (item 10): §4.2, §4.3 (images), §4.4 (steps 4 and 6 built, without the crop and the storage),
  §4.14 (the sizing and pipeline tests, the eval-photo check, the lint's tests).
- State changes: I-47 closed (`[I-47 CLOSED]`); D-28's Revisit trigger (M2); S-09 stays In progress (round 2 of 3).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.2; §4.3; §4.4; §4.14; D-28; §6 outline S-38; §7 I-47 (closed);
  §9 S-09 (corrected; STATUS round 2). This file: `[I-47 CLOSED]` and this entry.
- Dismissed:
  - dismissed: adding the eval-photo check's command to CLAUDE.md §7 now — the spec's Touches put §7 in round 3, when
    the check gains the crop and the contact sheet.
- Size at the end: CLAUDE_V3.md 126,210 bytes, over the 125 KB warning (kept until S-09 merges: M3); CLAUDE.md
  19,598 bytes and 124 lines.

## [DOC r14] 2026-10-31 — S-09 build, round 3 of 3: owner answers P1–P2; the crop, the timeout, the contact sheet

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-09-image-pipeline at 58704ac (round 2's commit), equal to
  its origin branch and to `refs/pull/25/head`, clean, docs at r13; `git fetch`: `origin/v3` still 63e88be, so no merged
  step to record and nothing to archive or compact (M3 of `[DOC r13]`). S-09 stays In progress until its STATUS.
- Round 2's Later evidence: CI green on both jobs on PR #25 (owner, 2026-10-31); appended to S-09's STATUS.
- Owner answers to the round-2 report (owner, 2026-10-31), in substance:
  - P1: round 2's 863 lines are reported and accepted; round 3 stays as planned.
  - P2: repository tooling (tools/) is exempt from the 400-line module rule: tools/check_docs.py stays one
    standard-library script that runs on any Python 3.9 or later outside the venv; the exemption is written where the
    rule lives (R-31 and AC-11), so later steps do not flag it again.
  - Working rule (owner, 2026-10-31; R-12 as worded at r10): the round runs to its end and never stops, splits, moves
    work, archives or compacts because of R-12's count or CLAUDE_V3.md's size; the size warning is handled at the
    kickoff after S-09 merges.
- Corrected in place: R-31 (CLAUDE.md; P2); the S-09 spec's AC-11 (P2; not Done, CLAUDE.md §5 item 7).
- Build round 3 (S-09 STATUS, now In review for all three rounds):
  - The page crop, libtool/images/crop.py (`decide_crop`; D-33 as proposed; Pillow only, Q2 (a)): a grey copy whose long
    edge is 384 px, smoothed (radius 1); Sobel edges of at least `min_edge_contrast` levels, widened by a pixel; each
    side scanned in from the photo's border for the first line holding one unbroken edge (gaps of up to 3 analysis
    pixels bridged) over `min_edge_length` of the photo, on maps widened 2 pixels across the edge so a page tilted by
    about a degree still fits; then `min_area`/`max_area`, `min_aspect`/`max_aspect`, the box widened by `margin`, and
    no edge on more than `max_outside_edges` of the area outside the box. Otherwise the photo stays whole with a
    reason: crop off, no page edge (the sides named), page tilted (the best of the turns from 1 to 10 degrees, which
    only names the reason), page area or aspect out of bounds, content outside the page. All nine values are the new
    required `[images.crop]` table (enabled, 0.03, 10, 0.5, 0.15, 0.92, 0.5, 1.0, 0.002; †); the analysis size, smoothing,
    border band, wander and gap are the method's fixed parts, named in the module (S-16 may measure them).
  - Build findings: Pillow's 3x3 filters leave the outermost pixel ring unfiltered, which reads as an edge, so a 2-pixel
    band is cleared; summed coverage let aligned text margins pass as edges, so an edge must be unbroken; at the
    analysis scale, gaps between dense lines close up, so on a page that fills the frame a dense block of evenly spaced
    lines can read as the page and the box then keeps that printed block and its margin (never cutting a line: any edge
    outside the box keeps the photo whole); synthetic test pages showed it, none of the 48 eval photos did. The widened
    edge bands put the box about five analysis pixels beyond the page on each side, plus the margin.
  - The decode timeout, libtool/images/normalize.py (`normalize_image_async`): `normalize_image` in a worker thread
    (`asyncio.to_thread`) under `asyncio.wait_for(decode_timeout_s)`, the new required setting (20.0 s†); past it,
    IMAGE_DECODE_TIMEOUT and one WARNING record from the logger libtool.images.normalize with role, source bytes and
    the timeout (stdlib logging; S-38 formats it); the thread runs on. `normalize_decoded` now does the crop, sizing and
    encoding after decoding, so the eval check reuses the decoded photo; the result records the crop decision.
  - Tests: test_image_crop.py (22 cases: AC-5's dark page and shadowed white page cropped with their margin; the tilted
    page, facing pages, a full-frame page, aligned lines, text at the edge, no page, a wide page and one nearly filling
    the frame kept whole with their reasons; no box cuts drawn text; the decision repeats; crop off), test_image_timeout.py
    (2: a stuck decode ends as IMAGE_DECODE_TIMEOUT in 0.2 s with one log record while the event loop keeps ticking;
    normal work returns), test_image_normalize.py (2 new: the crop box is what gets sized; crop off sizes the whole
    photo; its sizing tests now run with the crop off), test_settings.py (6 new refusals); 332 pass. Each round-3 guard
    was checked by a mutation in a scratch copy: dropping the content-outside, area, aspect or tilt check, the margin,
    the switch, the crop box in the pipeline, the timeout or its log record fails 1 to 4 cases each; replacing the
    unbroken-edge rule with a plain count first failed none, so the aligned-lines case was added and now fails it.
  - AC-7 and AC-9, `.venv/bin/python -X warn_default_encoding -m evals.image_check` on the Mac (counts, sizes and reasons
    only, R-10): 48 of 48 within every check, exit 0, 42 s; 2 cropped (item05's abstract page to 4536 x 7413, sent as
    1508 x 2464 at 4,752 tokens; item12's title page to 3201 x 4747, sent as 1568 x 2326 at 4,704 tokens), 46 whole: no
    page edge 33, content outside the page 12, page tilted 1. By role: title_page 1 cropped, 3 content outside, 11 no
    edge; cover 5 content outside, 10 no edge; abstract_page 1 cropped, 4 content outside, 12 no edge, 1 tilted. The
    crop's analysis took 16 to 43 ms a photo. The contact sheet is eval/local/contact_sheet.html with its 144 images
    in eval/local/contact_sheet/ and the table in eval/local/photos.csv (28 MB in all); `git check-ignore` matches all
    three (.gitignore's new `eval/local/` line); `git ls-files eval/local` lists nothing; `git status` shows nothing
    under eval/. The two crops, looked at as small previews: each keeps the whole page and trims the background.
  - R-12 (reported at the round's end, never a stop): code and config 503, tests 324, docs 127; round 3 954 counted
    lines, the full count; the spec round estimated 530. With rounds 1 and 2: 917, 863 and 954 (2,734).
- Current-truth updates (item 10): §4.2, §4.3 (images), §4.4 (the timeout and the crop built), §4.14; CLAUDE.md §7 (the
  eval-photo check and contact sheet command).
- State changes: S-09 In progress → In review (rounds 1 to 3; header Now S-09 (In review)). D-33 stays Proposed: the
  owner decides it after looking at the contact sheet, before the merge.
- IDs changed: CLAUDE.md header, R-31, §7. CLAUDE_V3: header; §4.2; §4.3; §4.4; §4.14; §6 row S-09; §9 S-09 (AC-11;
  STATUS, In review). This file: this entry.
- Dismissed:
  - dismissed: tightening the box by the widened bands' five analysis pixels — it is what lets a slightly tilted page
    fit; the owner sees the result on the contact sheet (D-33).
- Size at the end: CLAUDE_V3.md 127,280 bytes, over the 125 KB warning (kept until S-09 merges: M3 of `[DOC r13]`);
  CLAUDE.md 19,912 bytes and 126 lines.

## [DOC r15] 2026-10-31 — S-09 build, round 4 (a follow-up round before the merge): the owner's review; the per-side crop

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-09-image-pipeline at 53e0f5e (round 3's commit), equal to
  its origin branch and to `refs/pull/25/head`, clean, docs at r14; `git fetch`: `origin/v3` still 63e88be, so no merged
  step to record and nothing to archive or compact. S-09 In review → In progress for round 4 (header and §6).
- Round 3's Later evidence: CI green on both jobs on PR #25 (owner, 2026-10-31); appended to S-09's STATUS.
- Owner answers to the round-3 report (owner, 2026-10-31), in substance:
  - Round 3's 954 lines are reported and accepted. The concurrent-upload cap proposed in that report is left for S-20's
    spec round (no outline change now).
  - The contact-sheet review: the crop is "very good and precise" where it applies; the sizes, JPEG quality and
    thumbnails are fine. Observation: on real photos of an open thesis or book usually only the outer page edges are
    clear; the edges on the binding side are not, because the cover and page are lifted there. That is why the
    four-side rule cropped 2 of 48 photos.
  - Decision: a per-side crop. Each side is cropped on its own when a straight page edge is clear on that side and
    nothing printed lies beyond it; a side without a clear edge is left uncropped (the photo's own border). It must work
    whichever side the binding is on (Arabic theses bind on the right, English on the left). Pillow only (Q2 (a) of
    `[DOC r11]`, recorded in `[DOC r12]`); it never cuts print; a photo with no clear side stays whole as now. D-33
    stays Proposed until the owner views the new contact sheet, before the merge.
  - Working rule (owner, 2026-10-31; R-12 as worded at r10): the round runs to its end and never stops, splits, moves
    work, archives or compacts because of R-12's count or CLAUDE_V3.md's size; the size warning is handled at the
    kickoff after S-09 merges.
- Corrected in place (S-09 not Done, CLAUDE.md §5 item 7): the Decision output line (D-33 after round 4's contact
  sheet); the Goal (four rounds); Result per image (each side cropped or why not); the Page crop item (the per-side
  rule); the D-33 item (rounds 3 and 4); the Rounds item (round 4); AC-5 (the per-side cases); AC-7 (sides, reasons,
  counts per number of sides, the comparison with round 3); AC-9 (cropped sides drawn); Touches (round 4).
- Build round 4 (S-09 STATUS, now In review for all four rounds):
  - The per-side crop, libtool/images/crop.py (`decide_crop`; D-33 as proposed, with the decision above; Pillow only):
    round 3's edge finding stays (the 384 px grey copy, Sobel edges of at least `min_edge_contrast`, on each side the
    outermost unbroken straight edge over `min_edge_length`, scanned in from the border). Each side is then decided on
    its own: no edge → kept, "no clear edge"; its cut line (the edge widened by `margin`, a share of the page's width or
    height as found, the photo's border standing in for a side without an edge) too near the border to check what
    lies beyond → kept, "edge at the photo's border"; edges on more than `max_edges_beyond` of the strip the cut removes
    (short of the 2-pixel band next to its line that round 3's box check also left out) → kept, "content beyond the
    edge"; otherwise cut. A kept side stays at the photo's border. With no side cut the photo stays whole: "page
    tilted" when no side shows a straight edge and the tilt probe matches, else "no side to crop". Each side's outcome
    (`SideDecision`: reason, the edge found, the share beyond, a detail) is in the result; `CropDecision.cropped` names
    the sides cut. "Beyond it" is read as beyond the edge's margin, the strip the cut removes, as round 3 checked the
    area outside the box with its margin: print inside the margin is kept, never cut.
  - Settings: `[images.crop]` keeps enabled, margin, min_edge_contrast and min_edge_length; `max_outside_edges` is
    renamed `max_edges_beyond` (0.002†, now a share of each side's strip); min_area, max_area, min_aspect, max_aspect
    and their ordering check are removed (a box that keeps the photo's border on a side has no page-like area or
    aspect to check); each key keeps its bound and has a refusal test; a removed key is refused as unknown.
  - Tests: test_image_crop.py rewritten, 53 cases over 16 scenes: each side's outcome and reason; the dark page and the
    shadowed white page cut on four sides with their margin; an open book bound on the right (outer edge and top cut),
    its mirror bound on the left, three clear sides, one clear side; dense lines flush right ending 10 px from the
    lifted binding (their ends read as an edge, the binding beyond it keeps the side); facing pages; a 9-degree tilt
    (whole, "page tilted"); no page; round 3's cases with their changes (facing pages: top and bottom cut, the facing
    page's print beyond the gutter, the right edge too near the border; the 6-degree tilted page: top and bottom cut,
    its corners inside the margin; the full-frame page: top and bottom cut to its first and last lines; text at the
    edge: three sides cut; the wide page: top and bottom; the aligned lines and the page nearly filling the frame stay
    whole); no box cuts drawn text; the decision repeats; a mirrored photo gets the mirrored decision; crop off.
    test_settings.py: 5 crop refusals in place of the 2 ordering ones; test_image_normalize.py: the result records the
    four sides cut. 365 pass. Mutations in a scratch copy, each run against the crop and pipeline tests: ignoring the
    beyond check, dropping the border check, the margin or the tilt probe, ignoring the switch, a count in place of the
    unbroken edge, requiring all four sides (round 3's rule), cutting kept sides at their lines, swapping the left and
    right strips, and the pipeline ignoring the box fail 1 to 16 cases each; measuring beyond on the vertical edges
    only fails none (no scene has content beyond an edge that shows horizontal edges alone).
  - AC-7 and AC-9, `.venv/bin/python -X warn_default_encoding -m evals.image_check` on the Mac (counts, sizes and reasons
    only, R-10): 48 of 48 within every check, exit 0, 40 s. Cut on at least one side: 27 (one side 24, two sides 3);
    whole 21 (no side to crop). Sides cut: top 22, bottom 7, left 1, right 0. Sides kept: edge at the photo's border
    61, no clear edge 52, content beyond the edge 49 (9 of them with a share under 0.01). By role: title_page 9 whole,
    5 on one side, 1 on two; cover 6, 8, 1; abstract_page 6, 11, 1. Round 3 cut 2 photos and kept 46 whole; its two
    crops are now item05's abstract page cut at the bottom (sent 1495 x 2464 at 4,752 tokens; round 3 1508 x 2464, its
    other sides already at the border) and item12's title page cut at the top and bottom (1573 x 2324 at 4,731; round
    3 1568 x 2326). The contact sheet in eval/local/ is regenerated (144 images, 29 MB): each cut side a thick red
    line, the box a thin red frame, an edge with content beyond it an orange line, each side's outcome in its table;
    `git check-ignore` matches it (.gitignore:29); `git ls-files eval/local` lists nothing; `git status` shows nothing
    under eval/. The 30 cut edges were looked at in the sent JPEGs, as bands along each cut side: background and the
    page or cover edge only; no print is cut.
  - Calibration, counts only (the scratch copy of the 48 analysis images): at `max_edges_beyond` 0.005, 31 photos and
    35 sides cut; at 0.01, 33 and 39; 0.002, round 3's value, is kept for the owner's D-33 answer.
  - R-12 (reported at the round's end, never a stop): code and config 345, tests 250, docs 185; round 4 780 counted
    lines, the full count. With rounds 1 to 3: 917, 863, 954 and 780 (3,514).
- Current-truth updates (item 10): §4.3 (images row), §4.4 (step 4; the crop built per side).
- State changes: S-09 In review → In progress → In review (rounds 1 to 4; header Now S-09 (In review)). D-33 stays
  Proposed until the owner views round 4's contact sheet, before the merge.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.3; §4.4; §6 row S-09; §9 S-09 (Decision output, Goal, Result per
  image, Page crop, D-33 item, Rounds, AC-5, AC-7, AC-9, Touches; STATUS, In review). This file: this entry.
- Dismissed:
  - dismissed: a kept-area or minimum-trim bound in place of round 3's area bounds — every cut edge spans half the
    photo and is checked for content beyond, which keeps cuts away from print; the owner judges the result on the
    contact sheet (D-33).
- Size at the end: CLAUDE_V3.md 128,712 bytes, over the 125 KB warning (kept until S-09 merges); CLAUDE.md 19,912 bytes
  and 126 lines.

## [DOC r16] 2026-10-31 — S-09 build, round 5 (the last crop round, before the merge): the verified-edge rule

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-09-image-pipeline at 7a4c005 (round 4's commit), equal to
  its origin branch and to `refs/pull/25/head`, clean, docs at r15; `git fetch`: `origin/v3` still 63e88be, so no merged
  step to record and nothing to archive or compact. S-09 In review → In progress for round 5 (header and §6).
- Round 4's Later evidence: CI green on both jobs on PR #25 (owner, 2026-10-31); appended to S-09's STATUS. Round 4's
  780 lines are reported and accepted.
- Owner answers to the round-4 report (owner, 2026-10-31), in substance:
  - The review of round 4's contact sheet: the edge finding is right; the sides marked "content beyond" (orange) are
    correct page edges that should be cut; sides "at the photo's border" with a clear edge (for example item06/inner)
    should be cut too. The "nothing beyond" test is what blocks them: beyond a real page edge there is almost always
    something (the cover board, the table, a shadow, the facing page).
  - Decision: replace "is the strip beyond the edge empty?" with "is this a real page edge?". A side is cut when its
    straight edge separates a page-like region inside (the page's own paper: light, low texture, just inside the edge)
    from a region outside that differs from it (darker, coloured or textured: cover, table, shadow, background),
    whatever lies further out. A line whose two sides are both page-like (a printed rule, a text line, a white facing
    page across the gutter) is not a page edge and is never cut. This applies to sides at the photo's border too, when
    such an edge is found. Never cut print; a side without a verified edge keeps the photo's border; a photo with no
    verified side stays whole. Pillow only (Q2 (a) of `[DOC r11]`).
  - D-33 stays Proposed until the owner views round 5's contact sheet; after this round the owner decides D-33 whatever
    the result, and any further crop work waits for S-04 and S-37 to show that the crop helps extraction.
  - Correction to the round-4 prompt: it cited "N2" for Pillow-only; the source is Q2 (a) of `[DOC r11]` (as `[DOC r15]`
    already recorded).
  - Working rule (owner, 2026-10-31; R-12 as worded at r10): the round runs to its end and never stops, splits, moves
    work, archives or compacts because of R-12's count or CLAUDE_V3.md's size; the size warning is handled at the
    kickoff after S-09 merges.
- Corrected in place (S-09 not Done, CLAUDE.md §5 item 7): the Decision output line (D-33 after round 5's contact
  sheet); the Goal (five rounds); the Page crop item (the verified-edge rule in the owner's words; its "stronger method"
  clause moved into the D-33 item as "any further crop work waits for S-04 and S-37"); the D-33 item (rounds 3 to 5;
  the owner decides whatever the result); the Rounds item (round 5); AC-5 (round 5's cases); AC-7 (compared with
  round 4); AC-9 (each side's outcome drawn; every cut edge looked at); Touches (round 5, tests/unit/crop_scenes.py).
- Build round 5 (S-09 STATUS, now In review for all five rounds):
  - The verified-edge rule, libtool/images/crop.py (`decide_crop`; D-33 as proposed, with the decision above; Pillow
    only): round 3's edge finding stays (the 384 px copy, now RGB with its grey from it; Sobel edges of at least
    `min_edge_contrast`; unbroken straight edges over `min_edge_length`). Each side now lists its straight edges from
    the border inward, each a band of consecutive lines whose outer line lies in the photo's outer quarter (followed to
    its end), and measures 6 analysis pixels just outside and just inside it along the outer line's run: the median
    grey level, the median colour (red and blue each minus green) and the share of edge pixels (texture). The page's
    own surface is the median of the photo's middle third: at least `min_paper_light` light, the page is paper,
    otherwise a cover's board. Per edge, in order: texture outside over `max_outside_texture` → stop ("texture beyond
    the edge": it may be print); the two sides within `min_light_step` and `min_colour_step` → stop ("same surface on
    both sides": a printed rule, a line of print, a white facing page); the inside the page's own surface (plain, at
    most `max_inside_texture`; on paper at most `paper_tolerance` darker than the middle third; on a board closer to
    it than the outside is) → on paper the outside must be darker by `min_light_step` or more coloured by
    `min_colour_step`, else stop ("page-like surface beyond": a facing page or a white surface, never cut); then the
    cut, at the edge widened by `margin` of the photo's width or height, or, when that reaches the border, stop ("edge
    at the photo's border"); otherwise an outside like the page stops ("page-like surface beyond"), and anything else
    (a board's rim, a book block, a strip of table) lets the scan go on to the next edge. No edge left → "no verified
    page edge"; none at all → "no clear edge". Each side records its outcome, the deciding edge and both bands
    (`SideDecision.inside`, `.outside`).
  - Settings `[images.crop]`: enabled, margin, min_edge_contrast and min_edge_length kept; added, each with its bound
    and a refusal test: min_light_step 15, min_colour_step 8, max_inside_texture 0.35, max_outside_texture 0.45,
    min_paper_light 120, paper_tolerance 45 (†); removed (flagged): max_edges_beyond (round 4's strip test, replaced),
    refused now as an unknown key; changed (flagged): the margin is a share of the photo's width or height, no longer
    of the page as found, so each side is decided alone (3% of the photo is about 3% to 3.5% of these pages).
  - Design findings on the eval photos (measured in a scratch copy, counts and levels only): lines of print inside a
    page show steps of up to 13 grey levels across them, real edges against light tables 16 to 25; a band of dense
    print reads darker by 15 to 21 levels, so the inside must be plain; on the English theses (bound on the left) the
    facing page beyond the binding reads lighter and no more coloured than the page, while tables, boards and shadows
    beyond a page read darker or more coloured; covers' boards read 40 to 75 levels lighter than their middle just
    inside their top edge (glare), so a board is matched by being closer to the middle than the outside is; going on
    past a verified edge too near the border reached the lower edge of a page's print block on one photo (its footer
    would have been cut), so a verified edge ends the scan; edges are looked for only in the outer quarter.
  - Tests: test_image_crop.py (84 cases over 25 scenes, the scenes moved to the new tests/unit/crop_scenes.py so each
    file stays under 400 lines): each side's outcome and reason, the deciding edge and its bands; round 4's 16 scenes,
    changes explained (the 6-degree tilted page's corner and the aligned bars show as texture beyond, the full-frame
    page's first and last lines have paper on both sides, so none is cut now; the facing pages' gutter lies beyond the
    outer quarter); new: a page on its own cover board (the board's edge passed over, the page's cut), on a wooden
    table, 70 px from the photo's border, a cover above a strip of table and the floor (cut at the board), a book cover
    with a large picture (whole: its middle reads as the cover's surface), printed rules in a page and a white facing
    page across the gutter (never cut), a steep shadow inside an edge (read as the edge: cut, the shadow kept) and a
    gentle deep one (no verified page edge); no box cuts drawn text; the decision repeats; a mirrored photo gets the
    mirrored decision; crop off. test_settings.py: 6 refusals for the new keys, round 4's key refused. 401 pass.
    Mutations in a scratch copy, each run against the crop and pipeline tests: ignoring the texture, same-surface or
    page-beyond stop, the inside's plainness, the paper or board check, paper's darker-or-coloured outside, going on
    past edges, passing over an edge at the border, the margin, the tilt probe, the switch, the unbroken-edge rule,
    the outer-quarter limit, the pipeline's box, and swapping inside and outside fail 1 to 45 cases each (16 of 16).
  - AC-7 and AC-9, `.venv/bin/python -X warn_default_encoding -m evals.image_check` on the Mac (counts, sizes and reasons
    only, R-10): 48 of 48 within every check, exit 0, 43 s. Cut: 43 photos (one side 15, two 23, three 5), 76 sides
    (top 40, bottom 31, right 4, left 1); whole: 5 (no side to crop). Sides kept: no clear edge 54, edge at the photo's
    border 24, page-like surface beyond 16, same surface on both sides 9, texture beyond the edge 7, no verified page
    edge 6. By role: title_page 3 whole, 3 on one side, 8 on two, 1 on three; cover 2, 3, 8, 2; abstract_page 0, 9, 7,
    2. Against round 4 (27 cut on 30 sides, 21 whole): every side round 4 cut is still cut, 46 more. The contact sheet
    in eval/local/ is regenerated: each cut side a thick red line, the box a thin red frame, the edge that kept each
    other side an orange line, each side's outcome and measures in its table; photos.csv adds each side's outcome and
    measures; `git check-ignore` matches it (.gitignore:29); `git ls-files eval/local` lists nothing; `git status`
    shows nothing under eval/. All 76 cut edges were looked at in the sent JPEGs, as a band along each cut side, by
    photo and side: background (table, shelf, shadow, a hand, a board's rim or a book block) and the page or cover
    edge only; no print is cut (printed header lines show inside four strips, below the page's edge, kept).
  - R-12 (reported at the round's end, never a stop): code and config 416, tests 629 (the new crop_scenes.py
    whole; moving round 4's scenes into it, verbatim but for their names, is about 240 of them), docs 219; round 5
    1,264 counted lines, the full count. With rounds 1 to 4: 917, 863, 954, 780 and 1,264 (4,778).
- Current-truth updates (item 10): §4.2 (tests/unit/crop_scenes.py), §4.3 (images row), §4.4 (the crop built at
  verified page edges).
- State changes: S-09 In review → In progress → In review (rounds 1 to 5; header Now S-09 (In review)). D-33 stays
  Proposed until the owner views round 5's contact sheet; the owner decides it then, whatever the result.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.2; §4.3; §4.4; §6 row S-09; §9 S-09 (Decision output, Goal,
  Page crop, D-33 item, Rounds, AC-5, AC-7, AC-9, Touches; STATUS, In review). This file: this entry.
- Dismissed:
  - dismissed: texture alone as a difference beyond a paper edge (the decision's "textured") — print shows as texture,
    so a textured outside counts only when it is also darker or more coloured, and over `max_outside_texture` it stops
    the scan; flagged for the owner's D-33 answer.
  - dismissed: cutting a verified edge whose margin reaches the photo's border by shrinking the margin there — the
    margin stays one † value; such sides are reported as "edge at the photo's border" (24).
- Size at the end: CLAUDE_V3.md 130,417 bytes, over the 125 KB warning (kept until S-09 merges); CLAUDE.md 19,912 bytes
  and 126 lines.

## [S-09 RECORD] 2026-11-06 — archived verbatim from CLAUDE_V3 §9 at the S-38 spec kickoff (r17)

### S-09 — Image pipeline with fault matrix; HEIC decoder decision
Type: build · Phase: P1 · Branch: v3-step-09-image-pipeline · Depends on: S-08 · Decision output: D-28 (Accepted at the
round-1 kickoff: Q1 of `[DOC r11]`, owner, 2026-10-31); D-33 (owner, after round 5's contact sheet, before the merge)

Goal: every photo uploaded for a role (§2) becomes an upright, metadata-free JPEG that Claude reads without resizing,
cropped to the page only when the crop is sure, or is refused with a typed error; the owner decided the HEIC decoder
(D-28) and decides the sizing and the crop on the built evidence (D-33); built in five rounds on this branch (R-12; Q6; `[DOC r15]`, `[DOC r16]`).
Why now:
- Observed: S-04, S-11 and S-20 need normalized images (§4.4); the 48 eval photos are HEIF named .jpg, 9:16, up to
  4536×8064 px, beyond the API's 8000 px (`[S-05 FINDINGS]` VC-19, C1); V2 had no type allow-list, pixel limit, decode
  timeout, explicit metadata strip, alpha flattening, crop, token cap, thumbnail or unit test (VC-11, C1).
- Observed (`[DOC r11]`): D-28's revisit trigger fired (pi-heif discontinued at 1.4.0; its wheels bundle libheif 1.23.0,
  affected by CVE-2026-84383); PyPI lists 39 advisories against Pillow 12.3.0, all fixed in 13.0.0; inner.jpg is the
  title page on all 15 items, and white title pages on light surfaces will often leave the crop unsure.
Decided (binding for this step; with the owner's answers to Q1–Q6 of `[DOC r11]`, 2026-10-31, in `[DOC r12]`):
- Pipeline (§4.4; R-18, R-23, R-32): pure functions in `backend/libtool/images/`, every parameter in a required
  `[images]` table of settings.toml (no code default):
  1. Sniff JPEG (MPO included), PNG, WEBP or HEIF by content, never by name or MIME type (K-34, K-143); anything else
     → IMAGE_UNSUPPORTED_TYPE; undecodable → IMAGE_UNREADABLE (K-67, H2; §4.12).
  2. Open with those formats only; the header's pixel count against `max_pixels` (64 MP†) before any pixel data is
     decoded → IMAGE_TOO_MANY_PIXELS; Pillow's and the decoder's own limits stay on; the primary image only (MPO frame
     0; other multi-frame files refused; embedded HEIF thumbnails, depth and auxiliary images unused).
  3. EXIF orientation applied once (a HEIF's own transform never doubles it); 8-bit RGB, alpha flattened on white (a
     16-bit grey PNG's transparent key colour is dropped instead: M4 of `[DOC r13]`); no metadata (EXIF, GPS, XMP, ICC,
     comments) in any output, a colour profile dropped without conversion (Q5); no enhancement (K-51, NC-12).
  4. The page crop (below), then a downscale, never enlarging, to the largest size Claude's published rule leaves
     unresized (⌈w/28⌉·28 and ⌈h/28⌉·28 within the edge target, ⌈w/28⌉ × ⌈h/28⌉ within the token target, the short
     edge rounded half to even; `[DOC r11]`), so `oversized_image: "error"` (§4.5) never fires; targets per slot
     (`title_page`, `cover`, `abstract_page`), each its own setting (NC-11; D-33 rejects one size for all slots), each
     starting at 2576 px and 4,784 tokens† (Q3 (a)).
  5. JPEG at quality 90† and a thumbnail of about 480 px† from the normalized image; explicit checks, never `assert`
     (long edge, tokens, base64 ≤ 10 MB as the API counts it, RGB, no metadata), a breach being a bug (INTERNAL).
  6. An async entry point runs the work in a worker thread under `decode_timeout_s` (20 s†, Q5) →
     IMAGE_DECODE_TIMEOUT, logged by stdlib logging (the thread cannot be stopped; S-38 formats the line).
- Result per image: role, JPEG and thumbnail bytes and sizes, visual tokens, the crop box (each side cropped or why not)
  or the fallback reason, the source's format, size, bytes and SHA-256 (kept once the original is deleted), timings: the
  image part of §8's fingerprint (MF-10). File storage, the body cap and HTTP statuses are S-20's.
- Page crop (owner decision 15, `[DOC r4]`; D-33; per side, `[DOC r15]`; verified edges, `[DOC r16]`): automatic,
  axis-aligned, each side on its own: cut, with a margin (3%†, Q5), at a straight edge that separates a page-like region
  inside (the page's own paper: light, low texture) from a region outside that differs from it (darker, coloured or
  textured: cover, table, shadow, background), whatever lies further out; a line with page-like regions on both sides
  (a printed rule, a text line, a white facing page across the gutter) is never cut, at the photo's border too; a side
  without a verified edge keeps the photo's own border, so a lifted binding side stays uncropped on whichever side it
  is (right in Arabic theses, left in English); the whole photo when no side is verified; it never cuts printed
  content; deterministic; a setting turns it off. Pillow only, no new library (Q2 (a)).
- V2 (K-69; R-25): its orientation, never-enlarging LANCZOS downscale and quality-90 JPEG are copied from
  `v2-final:core/image_processing.py` under its header with their changes listed (Claude's rule, alpha on white, bytes,
  no metadata); its enhancement (NC-12), positional slots (NC-07) and 1600/3200 px sizes (NC-11) are not carried.
- Pins (R-26; Q4 of `[DOC r6]`, re-read at install time, every change reported): pillow 13.0.0 and pillow-heif 1.8.1
  (Q1 (a)); `exclude-newer` moved to install time minus 7 days; one lock for the three platforms.
- D-28 (Accepted; Q1 (a)): pillow-heif installs from the lock on macOS and in both CI jobs and decodes every eval photo
  upright at the size `sips` reports; no parity run; nothing is distributed with its GPLv2 wheels before licence advice
  (I-15).
- D-33 waits for evidence: Proposed through every round; rounds 3 to 5 give the owner the per-photo table and the
  contact sheet (in the gitignored `eval/local/`, Q4 (a)), and the owner decides after viewing round 5's sheet, before
  the merge, whatever the result; any further crop work waits for S-04 and S-37 to show that the crop helps extraction
  (`[DOC r16]`); built as D-33 proposes with its † values in settings (round 4: the per-side crop; round 5: verified
  edges); the D-33 row changes only with the owner's answer.
- I-47 (owner, 2026-10-30): lint item 4 also checks each `[S-xx RECORD]` added since the base (Merged filled, a Not
  verified line, at most 15 counted lines), with tests that fail first on the r10 lint (R-28).
- Tests: synthetic images made in the tests (R-10), HEIC encoded at test time by pillow-heif; the eval-photo check is a
  `backend/evals/` script run on the Mac, never in pytest or CI (§4.14).
- Rounds (Q6 (a); each reports its R-12 count at its end, never a stop): 1: pins, settings, sniff and decode with their
  [unit] matrix; 2: sizing, encoding, thumbnail, the per-slot pipeline, the eval-photo check without the crop, I-47; 3:
  the crop, the timeout, the check with the crop and the contact sheet; 4 (a follow-up round, `[DOC r15]`): the
  per-side crop, the check and the contact sheet rerun; 5 (the last crop round, `[DOC r16]`): the verified-edge rule,
  the check and the contact sheet rerun. A Draft PR after round 1; CI green each round.
- Ledger (A.1), applied here: K-33 (roles, not positions), K-34, K-49 (token check), K-50 (sizes †; S-14, S-16), K-51,
  K-67, K-69, K-89 (eval-photo check), K-143, K-183 (bytes reported), NC-07, NC-11, NC-12, H2 (typed errors; envelope
  S-20), MF-24 (its 30,000-patch check is now the token check), MF-25 and NQ-10 (D-28), PM-14 (oversized images).
Open for proposal: the Pillow crop method and its † bounds; the contact sheet's form (decided: the module names and
  `settings_version` 1 by M4 of `[DOC r13]`; JPEG subsampling as Pillow's default by Q5).
Out of scope (home): upload route, body cap, storage, served images, retention (S-20; K-142, OD-07, D-21); image blocks,
  request contract (S-10, S-11); prompts, validators, flags, partial results (S-08, S-11; K-39, K-40, K-52, K-53, K-55,
  K-59, K-64, K-70, K-158, K-162, K-175, NC-02, NC-23, NC-32, MF-23); enhancement, tiling, deskew (measured A/B only,
  §4.4 step 5; S-16); the S-04 crop inspection (S-04); licence advice (I-15).
Acceptance criteria:
- AC-1 [static] (round 1) pillow 13.0.0 and pillow-heif 1.8.1 pinned `==`, nothing else new; `uv lock --check`; the
  install-time re-read equals `[DOC r11]`'s table or names each change; `exclude-newer` at install time minus 7 days.
- AC-2 [unit] (round 1) accepted by content: JPEG, MPO (frame 0), PNG (RGBA, LA, P with transparency, 16-bit), WEBP,
  HEIC named .jpg; GIF (animated or not), TIFF, BMP, AVIF, random bytes → IMAGE_UNSUPPORTED_TYPE; truncated JPEG,
  corrupt HEIC → IMAGE_UNREADABLE; a header over `max_pixels` → IMAGE_TOO_MANY_PIXELS with no pixel data decoded, per
  format; 48 MP accepted; CMYK and alpha correct in RGB; EXIF orientations 1–8 upright; a HEIF rotated once.
- AC-3 [unit] (round 1) the `[images]` settings load; a target above the tier, a quality out of range, a missing or
  unknown key → CONFIG_INVALID naming the setting.
- AC-4 [unit] (round 2) Claude's examples reproduce (1075×1520 → 924×1307 at 1568/1568; 3840×2160 → 2576×1449 and
  1920×1080 unchanged at 2576/4784); 4536×8064, 3213×5712, 2268×4032 → 1449×2576, 4,784 tokens; smaller images
  unchanged; slot targets honoured; JPEG, RGB, base64 ≤ 10 MB, no EXIF, GPS, XMP, ICC or comment in its bytes;
  thumbnail long edge about 480 px; the same input, the same bytes.
- AC-5 [unit] (rounds 3 to 5) synthetic scenes, each side's outcome and reason checked: a dark page on a light surface
  and a white page with a shadowed edge cropped on four sides with their margin; two clear outer edges with the binding
  side lifted (binding on the right; on the left), three clear sides and one clear side, cropped on those sides only;
  text close to the binding side, facing pages, a tilted page and no page; round 5: a page edge with the cover board,
  a textured table or the photo's border close beyond it (cut), a printed rule inside a page and a white facing page
  across the gutter (not cut), a shadow band along the edge (explained); each earlier case passing or its change
  explained; no case cuts drawn text; crop off → the full photo.
- AC-6 [unit] (round 3) a decode slower than `decode_timeout_s` → IMAGE_DECODE_TIMEOUT within the timeout, one log record.
- AC-7 [integration] (rounds 2 to 5) the `backend/evals/` check on the 48 eval photos by role (cover.jpg → cover,
  inner.jpg → title_page, abstract*.jpg → abstract_page): each decodes upright at `sips`'s size and normalizes within
  2576 px, 4,784 tokens and 10 MB; per photo the original and normalized size, tokens, bytes, time, and the sides cropped
  with the reason for each side not cropped (rounds 4, 5); counts per role and per number of sides cropped, compared
  with the round before (round 4 with round 3's 2 cropped and 46 whole; round 5 with round 4's 27 cut, 21 whole and 30
  sides). [static] no test or CI step reads eval/.
- AC-8 (D-28) [static] pillow-heif installs from the lock on macOS; [manual] the owner reports both CI jobs green.
- AC-9 (D-33) [static] (rounds 3 to 5) the contact sheet is in `eval/local/`, each photo's crop box and cropped sides
  drawn (round 4), each side's outcome drawn (round 5); `git check-ignore` matches it; git lists none of its files;
  [manual] (round 5) every cut edge looked at in the sent JPEGs, listed by photo and side: no print cut.
- AC-10 [unit] (round 2) I-47: the new tests fail on the r10 lint (output recorded), then pass: a record new since the
  base with "Merged: —", no Not verified line or 16 counted lines fails item 4; one already in the base is not
  re-checked; the repository's `[S-08 RECORD]` passes.
- AC-11 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines (tools/ exempt, R-31); pytest with
  `-X warn_default_encoding` green; the round's R-12 count; `git status --short` only Touches; doc lint PASS.
Evidence to show: the AC commands with output; installed vs locked versions; the per-photo table; the contact sheet's
  path (its content never in git or a doc, R-10).
Rollback: revert the PR; `uv sync --locked` restores the venv; delete the gitignored contact-sheet folder; no data,
  schema or CI change.
Stop conditions: Pillow 13.0.0 or pillow-heif 1.8.1 yanked, without a wheel for one of the three platforms, under an
  advisory that applies at install time, or failing or warning with the other (pytest turns warnings into errors; no
  blanket filter); an eval photo that fails to decode, decodes at another size or orientation than `sips` reports, or
  cannot be normalized within the limits (reported, never special-cased); a crop that needs a library beyond Pillow
  (Q2 (a)) or cuts print the fallback misses; work that needs a provider call, a route, storage, a CI change, a V2
  import, or real data in git, a fixture, a log or a doc (R-10, R-19, R-25). R-12 is never a stop condition.
Touches (expected): round 1: backend/pyproject.toml, backend/uv.lock, backend/libtool/settings.py, backend/settings.toml,
  backend/libtool/images/ (new), backend/tests/unit/test_settings.py and new image tests; round 2: images/, tests,
  backend/evals/, tools/check_docs.py, backend/tests/unit/test_check_docs.py; round 3: images/, tests, backend/evals/,
  .gitignore (`eval/local/`), CLAUDE.md §7; rounds 4 and 5: images/, settings.py, settings.toml, tests (round 5:
  tests/unit/crop_scenes.py, new), backend/evals/; each round: CLAUDE.md header, CLAUDE_V3.md (STATUS; §4.2 to §4.4,
  §4.14, §4.15 current truth), CLAUDE_V3_HISTORY.md. Must not touch: the §4.2 V2 runtime files, venv/, eval/ (read
  only, but for the gitignored `eval/local/`), data/, backend/.env, .github/, .claude/settings.json.
STATUS · written 2026-10-31 on v3-step-09-image-pipeline · rounds 1 to 5, In review
Merged: PR #25 · cf15c62 · 2026-10-31
Result: an upload becomes an upright, metadata-free JPEG Claude reads unresized, cut on each side only at a verified page
  edge, with a thumbnail, or a typed refusal; D-33 stays Proposed until the owner views round 5's contact sheet.
Evidence: - [static] AC-1 pins, lock · [unit] AC-2 68, AC-3 (round 1); AC-4 35, AC-10 6, 3 failing first on the r12 lint
  (round 2); AC-6 the timeout in 0.2 s, one log record (round 3); AC-5 84 cases over 25 scenes, 16 of 16 scratch mutations
  caught (round 5) · [integration] AC-7 `-m evals.image_check`: 48 of 48 within every check; 43 cut (15 on one side, 23
  on two, 5 on three; top 40, bottom 31, right 4, left 1), 5 whole; round 4: 27 on 30 sides, 21 whole · [static] AC-9
  eval/local/ ignored, none tracked; AC-11 clean, doc lint PASS; R-12 917, 863, 954, 780, 1,264 · [manual] AC-8 CI green,
  rounds 1 to 4; all 76 cut edges looked at, none cuts print · `.venv/bin/python -X warn_default_encoding -m pytest` → 401 passed
Not verified: CI on round 5; the crop's effect on extraction (S-04, S-37); the open-as-sniffed-only guard by a test
Deviations from spec: texture alone never verifies an edge (it may be print); a dark cover's board stands for the paper; the margin is of the photo
Scope proof: `git status --short` → the Touches and the three docs; the V2 runtime, venv/, data/, .github/ and
  backend/.env untouched; eval/ read only but for the gitignored eval/local/
Current-truth updates: §4.2, §4.3, §4.4, §4.14; CLAUDE.md §7     Rules/decisions: D-28 Accepted; R-31     Follow-ups: closed I-47
Later evidence (r13, 2026-10-31): CI green on both jobs for round 1's commit on the Draft PR #25 (owner, 2026-10-31)
Later evidence (r14, 2026-10-31): CI green on both jobs for round 2's commit on PR #25 (owner, 2026-10-31)
Later evidence (r15, 2026-10-31): CI green on both jobs for round 3's commit on PR #25 (owner, 2026-10-31)
Later evidence (r16, 2026-10-31): CI green on both jobs for round 4's commit on PR #25 (owner, 2026-10-31)
Later evidence (r17, 2026-11-06): CI green on round 5 (owner, 2026-10-31, PR #25)

## [DOC r17] 2026-11-06 — S-38 spec round: kickoff (S-09 Done and archived; D-33 Accepted); the S-38 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-38-json-logging at cf15c62, equal to `origin/v3` and to its
  origin branch, clean, docs at r16. `git fetch`: S-09's PR #25 is merged into `v3` as a merge commit (cf15c62,
  2026-10-31 14:06 +0300, "Merge pull request #25 from MB-1424/v3-step-09-image-pipeline"; parents 63e88be, the
  previous `v3` tip, and 0f245e7, round 5's commit); no step In progress and no other step In review.
- State changes: S-09 In review → Done (Merged: PR #25 · cf15c62 · 2026-10-31); D-33 Proposed → Accepted (explicit,
  2026-10-31; S-09 round 5); S-38 Proposed → Planned (this spec round; its §9 spec replaces its §6 outline); header
  Now S-38 (Planned), Next S-04.
- S-09's STATUS before the move: the Merged line filled, and "Later evidence (r17, 2026-11-06): CI green on round 5
  (owner, 2026-10-31, PR #25)" appended (A.2).
- Archival (item 9): `[S-09 RECORD]` (149 lines, 15,952 bytes, SHA-256
  34e7a40b3ab17d1e3e0ab508ddeacad8220dd895103886a1a635d2efd9ab0945) moved verbatim; it equals §9 lines 970–1117 at
  cf15c62 but for the two kickoff edits above (`diff` shows those two lines only). Item 12: CLAUDE_V3.md was 130,417
  bytes at r16 and 114,574 after the move, under the 125 KB warning, so no block moved.
- Owner answers (owner, 2026-10-31), in substance:
  - D-33 Accepted (explicit) as built, with the crop on, after round 5's contact sheet: "very impressive", about 80%
    of the ideal; the image is smaller and closer to the text, and the text clearer. Round 5's flagged deviations 1 to
    3 are accepted: texture alone never verifies an edge; on covers the board stands in for the paper; the margin is 3%
    of the photo. Sides left uncut stay uncut, for safety. New revisit trigger: if S-04 or S-37 show that crop area or
    page size affects Claude's reading, the rules for the uncut sides only are refined; the verified-edge logic stays.
  - Round 5's 1,264 lines are reported and accepted.
  - S-38 stays its own step before S-10 (owner, 2026-10-31); it was not folded into S-10.
- D-33's row: the state; the decision as built, with the three accepted deviations and the uncut sides; the new
  trigger added after the two earlier ones, which are kept (Q5 below asks the owner to confirm).
- The S-38 spec (§9), drafted from the §6 outline, the prompt's scope and the ledger rows homed to S-38 or §4.11 (a
  grep of this file for "S-38" and "4.11": K-163, K-166, K-170, K-181, K-232, MF-26, MF-27 and MF-32, each cited under
  Decided or Out of scope with its home; no row names S-38): the format and the redaction classes, the pure redaction
  S-10 and S-22 reuse, `logging.captureWarnings` (the issue proposed as number 49 in S-09 round 1, which M4 of
  `[DOC r13]` put into the outline), the console only, the `[logging] level` setting with no code default, S-09's
  timeout record and S-07's SettingsError passed through, what S-10 relies on, two rounds, AC-1 to AC-8, Rollback, Stop
  conditions and Touches.
- External facts verified on 2026-11-06 (pages read):
  - https://docs.python.org/3.14/library/logging.html : `captureWarnings(True)` formats each warning with
    `warnings.formatwarning()` and logs the string to the logger `py.warnings` at WARNING; `captureWarnings(False)`
    restores the destinations in effect before; the LogRecord attributes, `taskName` added in 3.12; `Formatter.format`
    caches the formatted exception in `exc_text`, which a later formatter reuses unless it is cleared; `lastResort`, a
    StreamHandler to `sys.stderr` at WARNING, handles events when nothing is configured; `extra` keys must not clash
    with the record's own.
  - https://docs.python.org/3.14/library/warnings.html : release builds ignore DeprecationWarning (unless triggered in
    `__main__`), PendingDeprecationWarning, ImportWarning and ResourceWarning by default; the default `showwarning`
    writes to `sys.stderr` and may be replaced; `catch_warnings` changes the module's globals, unsafe across threads,
    unless `sys.flags.context_aware_warnings` is true, the default on free-threaded builds only (new in 3.14).
  - https://docs.python.org/3.14/library/json.html : with `ensure_ascii` true every non-ASCII and non-printable
    character is escaped; with it false only the quotation mark, the reverse solidus and U+0000 to U+001F are;
    `allow_nan` (default true) writes NaN and Infinity, which strict JSON does not allow; with `default` None an
    unknown type raises TypeError.
  - https://docs.python.org/3.14/library/stdtypes.html : `str.splitlines` splits on `\n`, `\r`, `\r\n`, `\v`, `\f`,
    `\x1c` to `\x1e`, `\x85`, U+2028 and U+2029.
  - https://platform.claude.com/docs/en/api/overview : requests carry `Authorization: Bearer <token>` (the API key or
    a short-lived token; required unless `x-api-key` is set) or `x-api-key` ("Legacy fallback for `Authorization`,
    still supported"); responses carry `request-id`, `anthropic-organization-id` and `anthropic-workspace-id`.
  - https://platform.claude.com/docs/en/api/errors : every response has a `request-id` header; an error body holds
    `type`, `error.type`, `error.message` and the same id as `request_id`.
  - https://platform.claude.com/docs/en/api/rate-limits : `retry-after` and the `anthropic-ratelimit-requests-*`,
    `-tokens-*`, `-input-tokens-*` and `-output-tokens-*` headers.
  - https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python : the SDK uses the standard library `logging`
    module; `ANTHROPIC_LOG` set to `debug` or `info` enables its logging.
  - Unverified (S-10 reads the SDK when it installs it): which header the SDK sends the key in; its logger names and
    what it logs at debug or info; whether `ANTHROPIC_LOG` installs a handler of its own; httpx2's request log line.
- Owner questions raised in the report, not applied (the round-1 kickoff records the answers in the S-38 spec):
  - Q1 Rounds (R-12): (a) two, of about 510 and 545 changed lines with the docs, about 1,055 in all (recommended);
    (b) one of about 950, an owner exception.
  - Q2 Settings: (a) one setting, `[logging] level`, INFO† to start; the classes and the 256-character threshold fixed
    in code and changed only with their tests (recommended); (b) the threshold or the name lists as settings too; (c)
    WARNING to start.
  - Q3 Redaction beyond the outline: (i) `-` and `_` alike in names; (ii) names containing `secret` or `api_key`
    removed, as for `password`; (iii) credentials in a URL as a value class; (iv) other objects logged by type name
    only; (v) the logging-call scan: all five (recommended), some, or none.
  - Q4 Line format: stderr; the event is the literal message, with no separate message key; ISO-8601 UTC time with
    milliseconds and "Z"; the exception under its own key; the markers; ASCII-only lines; the startup line written
    without a configured level: accept all (recommended) or change any.
  - Q5 D-33's triggers: (a) the new trigger beside the two earlier ones, as written (recommended); (b) the new one in
    their place.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-38 outline, replaced by the §9 spec.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; D-33; §6 rows S-09 and S-38; §6 outline S-38 (removed); §9 S-09
  (Merged line; Later evidence; archived), S-38 (spec added). This file: `[S-09 RECORD]` and this entry.
- Dismissed: none.
- Documentation domains: docs.python.org, platform.claude.com
- Size at the end: CLAUDE_V3.md 124,273 bytes, under the 125 KB warning; CLAUDE.md 19,912 bytes and 126 lines.

## [DOC r18] 2026-11-06 — S-38 build, round 1 of 2: owner answers Q1–Q6, the doc-size rule; the §7 move; settings, redaction

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-38-json-logging at afbdcc3 (the r17 spec round), equal to its
  origin branch, clean, docs at r17; `git fetch`: `origin/v3` still cf15c62 (S-09's merge), so no merged step to record
  and nothing to archive. S-38 Planned → In progress (definition of ready, A.1: S-07 Done; Q1–Q6 answered; every AC
  tagged; rollback and stop conditions filled in; the ledger rows cited). Item 12: CLAUDE_V3.md 124,273 bytes at r17,
  under the 125 KB warning, so no block moved.
- Owner answers (owner, 2026-11-06), in substance:
  - Q1 (a): two rounds as planned.
  - Q2 (a): one setting, `[logging] level`, starting at INFO†; the redaction classes and the 256-character threshold
    stay fixed in code.
  - Q3: all five additions: `-` and `_` alike in names; names containing `secret` or `api_key` removed; URL
    credentials as a value class; other objects by type name only; the logging-call scan test.
  - Q4: the line format as proposed, all items.
  - Q5 (a): D-33 keeps its earlier triggers beside the new one; its row stays as written at r17.
  - Q6 (a): CLAUDE_V3.md's size warning stays until S-38 merges.
  - Doc-size rule (owner, 2026-11-06, standing): inside a step, CLAUDE.md and CLAUDE_V3.md may pass their size limits in
    any round, and nothing stops or turns CI red because of it; before the next step begins, the size must be resolved
    (archive under CLAUDE.md §5 item 9, compaction under item 12). The lint follows it, with tests written first against
    the r17 lint; CLAUDE.md §5 item 12 states it; tools/check_docs.py and its tests join round 1's Touches.
  - The issue proposed as number 48 in the spec round's report is handled now instead of added: CLAUDE.md §7's backend
    setup paragraph moves verbatim into CLAUDE_V3 §4.2, with a one-line pointer left in §7, before any other CLAUDE.md
    edit.
  - `[DOC r17]`'s date stays 2026-11-06 with the owner's answers dated 2026-10-31, as written; the spec-round commit's
    attribution line stays.
  - Working rule (owner, 2026-10-31; R-12 as worded at r10): this round runs to its end; it never stops, splits, moves
    work, archives or compacts because of R-12's line count or a doc's size.
- Note: `[DOC r17]` lists Q1 to Q5; Q6 (the size warning during S-38) was asked in the spec round's report only, and is
  recorded here from the prompt (HISTORY is append-only, so `[DOC r17]` stays as written).
- The §7 move, the first CLAUDE.md edit: the 4-line paragraph "Backend setup, once (S-07): ..." (389 bytes, SHA-256
  776dcbeaee1a0472edb3ad526b9d3cc0b75f15d4c488662aceab4ed08e328ab5) now ends §4.2, byte-identical (`cmp` against
  afbdcc3's CLAUDE.md); §7 keeps "- Backend setup, once (S-07): in CLAUDE_V3 §4.2 (moved verbatim, owner, 2026-11-06)".
  CLAUDE.md: 19,912 bytes and 126 lines before; 19,608 and 123 after the move; 19,977 and 123 at the end.
- The size rule as built (the prompt asked for a proposal and a build of the smallest mechanical form; its example is
  changed for one reason): CI lints against the PR base, `v3`'s tip, which holds the previous step's end (here r16 at
  cf15c62, Now S-09), so in a step's PR the header's Now always differs from the base's; the example (a warning while
  the Now equals the base's, a failure once it changed) would treat every round as a kickoff and fail on the step's own
  growth. Item 7 now: with the Now equal to the base's (a base inside the same step), a doc over a size limit only
  warns; with the Now changed (the PR holds a kickoff), it fails when the text the docs keep from the base passes a
  limit (their common lines, counted with repeats and in any order: archival and compaction move whole blocks out,
  while the new step's own text and its rewrites never count) and otherwise only warns; with no readable base (item 5
  fails) the limits apply to the docs as they are. The limits (CLAUDE.md 200 lines and 20,000 bytes; CLAUDE_V3.md 135
  KB), the 125 KB budget warning and the 220-character line limit are unchanged. On the repo: CLAUDE_V3.md keeps 111,768
  of cf15c62's 130,417 bytes; CLAUDE.md 19,115 bytes and 120 lines.
  - Tests first: 5 new in test_check_docs.py (a plan and a rules file over their limits inside a step; a kickoff that
    archives the excess while the new step's text passes the limits; a kickoff that keeps a plan or a rules file over
    them), all 5 failing on the r17 lint, whose item 7 printed "FAIL [item 7] CLAUDE_V3.md is 142,853 bytes (fails above
    135 KB)", "FAIL [item 7] CLAUDE.md has 221 lines (maximum 200)" and "FAIL [item 7] CLAUDE.md is 20,935 bytes
    (maximum 20 KB = 20,000 bytes)" whatever the step; then the change, and all 16 lint tests pass. One expected value
    in a new test was corrected before the pass: a kickoff keeps 220 of CLAUDE.md's 221 lines, its header being rewritten.
  - CLAUDE.md §5 item 12 reworded to state the rule (compaction from CLAUDE.md goes into CLAUDE_V3, never a rule, as the
    §7 move did); item 9 unchanged: it already archives at every kickoff.
- Build round 1 (S-38 STATUS):
  - Settings: settings.toml's required `[logging]` table, `level = "INFO"`; `LoggingSettings` is strict with `level` a
    Literal of the five names, so a missing table or key, an unknown key, `info`, `TRACE` or 20 is CONFIG_INVALID
    naming `logging` or `logging.level`, never the value.
  - libtool/observability/redact.py (151 lines; the module name proposed under "Open for proposal"): `redact(value, *,
    known_secrets)` returns JSON-ready data and never changes its input; `redact_text(text, *, known_secrets)` serves
    messages, exception texts and bodies that are not JSON; `name_rule(name)`. The loaded key is a parameter, so both
    are pure; the caller passes PROVIDER_API_KEY when set. Order in a string: the `sk-` pattern, Bearer tokens, URL
    credentials, base64 runs, then the loaded key, so a key that a pattern already holds goes whole.
  - Markers: Q4 accepted "the markers" as proposed in the spec round's report, which the docs do not record; round 1
    built `[redacted]`, `[redacted: N characters]`, `[redacted: N items]`, `[redacted: N bytes]`, `[redacted: key]`,
    `Bearer [redacted]`, `scheme://[redacted]@host`, `[redacted: base64, N characters]`, `[object: TypeName]` and
    `[cycle]` (§4.11): ASCII without a quotation mark or backslash, so redacted JSON text stays valid JSON (tested).
  - Build findings: a str, int or float subclass is read through the base type's own method (a StrEnum gives its value;
    a subclass's `__str__` or `__int__` never runs); a plain Enum, an exception, SecretStr or the Settings object gives
    its type name only; a set becomes a list; a non-string key becomes its number, bool or None spelled out, or its type
    name; under a length-only name a container gives its item count and None stays null.
  - Tests (synthetic, built at runtime; R-10): test_redact.py, 45 (AC-2 each removed and length-only name in every
    spelling at four depths; bytes, other objects, subclasses, cycles, purity; each value class at the top level,
    nested, inside text, in a message and in a key; the 255 and 256 boundary; the kept fields. AC-3 the header mapping in
    two cases and as a MappingProxyType, the error body parsed and as text. AC-4 against tools/check_docs.py read by
    path); test_settings.py, 7 for AC-7's settings part, its earlier cases unchanged (the helper appends the table).
    Six faults seeded in memory (no file changed): dropping the `secret` and `api_key` parts, the `-` to `_` reading,
    the base64 threshold at 257, the loaded key, the URL rule, or the type-name rule each fails 1 to 13 tests.
  - R-12 (reported at the round's end, never a stop): code and config 239, tests 506, docs 234; round 1 979 lines in
    full, 971 counted (the 8 lines of the verbatim §7 move excluded as a verbatim move, R-12); no V2 port. The spec
    round estimated about 510 for round 1, before the doc-size rule and the §7 move joined it.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-38 spec: Goal (Q1); Decided: Format (Q4), Redaction (Q3,
  Q2), the logging-call scan (Q3, new item), Settings (Q2), the doc-size rule (new item), Rounds (Q1; round 1 adds the
  lint and the §7 move); Open for proposal (Q3 and Q4 moved to Decided; round 2's items stay); AC-2 and AC-6 (Q3
  decided); AC-9 added; Rollback (the lint change); Stop conditions ("a CI change" → "a CI workflow change", since the
  owner's lint change runs in CI); Touches (round 1's tools/check_docs.py, its tests, test_redact.py and CLAUDE.md §5
  item 12 and §7); STATUS added.
- State changes: S-38 Planned → In progress; header Now S-38 (In progress), Next S-04.
- Current-truth updates (item 10): §4.2 (round 1's files; the backend setup paragraph), §4.3 (settings, observability),
  §4.11 (the redaction and its markers), §4.14 (test_redact.py).
- Owner questions raised in the report, not applied (the round-2 kickoff records the answers): L1 names ending `_token`
  (`access_token`, `refresh_token`) removed, the usage fields ending `_tokens` staying; L2 a credential header written as
  text (`Cookie: ...`, `Authorization: Basic ...`) as a value class; L3 the plurals `authors`, `supervisors` and
  `abstracts` length-only, as `title` already covers `titles`.
- IDs changed: CLAUDE.md header; §5 item 12; §7. CLAUDE_V3: header; §4.2; §4.3; §4.11; §4.14; §6 row S-38; §9 S-38
  (corrected; STATUS round 1). This file: this entry.
- Dismissed:
  - dismissed: a depth limit in `redact` — a cycle already becomes `[cycle]`; a structure nested past Python's recursion
    limit is round 2's case of a record that cannot be formatted and still gives a line (AC-1).
  - dismissed: a JSON-aware text path that parses a body to apply the name rules — S-10 can pass a JSON body parsed, as
    the spec has headers passed as a mapping; redact.py's docstring says so.
- Size at the end: CLAUDE_V3.md 128,568 bytes, over the 125 KB warning (it stays until S-38 merges, Q6 (a); the lint
  warns), keeping 111,768 bytes from cf15c62, under the 135 KB limit; CLAUDE.md 19,977 bytes and 123 lines.

## [DOC r19] 2026-11-06 — S-38 build, round 2 of 2: owner answers L1–L3; the log line, warnings, the startup line; In review

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-38-json-logging at a01a1ae (round 1's commit), equal to its
  origin branch, clean, docs at r18; `git fetch`: `origin/v3` still cf15c62, so no merged step to record and nothing to
  archive; the Draft PR #26 into `v3` holds the spec round and round 1. S-38 stays In progress for the round. No kickoff
  of a new step, so item 12 only reports sizes: CLAUDE_V3.md 128,568 bytes at r18, over the 125 KB warning, which stays
  until S-38 merges (Q6 (a) of `[DOC r18]`).
- Later evidence for round 1: CI green on both jobs on the Draft PR #26 (owner, 2026-11-06), appended to the STATUS.
- Owner answers to `[DOC r18]`'s L1–L3 and its confirmations (owner, 2026-11-06), in substance:
  - L1 yes: names ending in `_token` are removed (`access_token`, `refresh_token`); the usage fields ending in `_tokens`
    stay.
  - L2 yes: a credential header written as text (`Cookie: …`, `Set-Cookie: …`, `Authorization: …`,
    `Proxy-Authorization: …`, `X-Api-Key: …`, any case, up to the line end) is a value class.
  - L3 (a): `authors`, `supervisors` and `abstracts` are length-only, as whole names only.
  - Confirmed: the markers as built and recorded in §4.11; the kept-from-base form of the size rule (the planning
    chat's example form was wrong, for the CI-base reason given in `[DOC r18]`); CLAUDE.md §5 item 12's wording as
    written; round 1 counted at 971 lines (the verbatim §7 move excluded).
  - Working rule (owner, 2026-10-31 and 2026-11-06; R-12 as worded at r10 and CLAUDE.md §5 item 12): this round runs to
    its end; it never stops, splits, moves work, archives or compacts because of R-12's line count or a doc's size.
- Build round 2 (S-38 STATUS):
  - libtool/observability/logs.py (the module name proposed under "Open for proposal"): `configure_logging(settings, *,
    stream=None)` installs one `JsonFormatter` root handler at `settings.logging.level`, sets the root's level to it too
    (a logger without a level of its own creates no record below the root's), keeps the root level it found for
    `reset_logging()`, replaces its own earlier handler on a second call while other handlers (pytest's among them)
    stay, and calls `logging.captureWarnings(True)`; `reset_logging()` removes the handler, restores the root level and
    calls `captureWarnings(False)`, which restores `warnings.showwarning`; `write_startup_error(error, *, stream=None,
    known_secrets=())` formats a CRITICAL record of logger `libtool.settings` with the fields `code` and `problems` and
    writes it straight to the stream, so no level, handler or `logging.disable` touches it.
  - The line (Q4): `json.dumps` with `ensure_ascii` and without NaN, compact separators; `time` from the record's own
    timestamp; `event` is `record.msg` redacted, never `getMessage()`; `fields` are the record's attributes beyond a
    plain LogRecord's and Formatter's `message` and `asctime`, through `redact_fields`; the exception is formatted from
    the exception itself (`traceback.format_exception`: cause, context and notes), never from `record.exc_text`, which
    the formatter neither reads nor writes; any failure while building a line gives the fallback line `[record not
    formatted: TypeName]`, built from plain strings only.
  - Two additions beyond Q4's list, flagged for the owner: a third-party record's %-arguments go under `fields.args`,
    redacted, while the event stays the literal message (our own calls pass none, by the scan); a `stack` key when a
    caller passes `stack_info` (none of ours does).
  - Build findings (Python 3.14.10's source, and the tests): `captureWarnings` logs the formatted warning as the message
    itself (bpo-46557), with no arguments, and gives `py.warnings` a NullHandler at the first warning, which stays (the
    tests put it back); `catch_warnings` takes the classic, not the context-aware, path on this build
    (`sys.flags.context_aware_warnings` is 0); inside pytest's recording `catch_warnings`, a replaced
    `warnings.showwarning` still receives the warning, so a test sees its `py.warnings` line; Pillow warns
    DecompressionBombWarning for the 100 MP header, and S-09's decoder still refuses it with IMAGE_TOO_MANY_PIXELS.
  - libtool/observability/redact.py: L1 (the suffix `_token`), L2 (`CREDENTIAL_LINE`; the header names with `-` and
    `_` alike, as Q3 has it for field names, flagged), L3 (the plurals as whole names), and `redact_fields`, the
    redaction of a mapping typed as a mapping, which the line's `fields` use.
  - The logging-call scan (tests/unit/test_logging_calls.py): an `ast` walk over libtool/ and evals/ that finds calls of
    debug, info, warning, warn, error, exception, critical and log on the logging module, on a logger name (logger, log,
    _logger, audit_logger, in any case) or on a `logging.getLogger(...)` call, and requires a string-literal message, no
    %-argument and no keyword beyond extra, exc_info, stack_info and stacklevel; it finds S-09's one call, which passes,
    and the six violations seeded in a synthetic source.
  - Tests (synthetic; R-10): test_logs.py 27 (AC-1 10; AC-5 2; AC-6's two sources 8, the startup line in 7 states;
    AC-7's level part 6; the redaction through the line with the loaded key 1), test_logging_calls.py 2, test_redact.py
    14 more (L1 to L3, the one-line text cost of L2, `redact_fields`); pytest 501 passed. Thirteen faults seeded in
    memory (a function's source changed and run again in a subprocess; no file changed) each fail 1 to 11 tests: ASCII
    escaping off, no warning capture, the old handler kept, the root level not set, the reset still capturing, the
    event formatted with its arguments, the cached exc_text used, non-finite floats kept, no fallback line, the startup
    line sent through logging, and each of L1, L2 and L3 removed.
  - Found and fixed before the evidence: two string escapes in the new test file (U+2028, U+2029) had been written as
    the characters themselves; ruff's RUF001 caught them, and they are escapes now.
  - R-12 (reported at the round's end, never a stop): code and config 189, tests 458, docs 179; round 2 826 lines,
    in full and counted alike (no exclusion applies; no V2 port). With round 1 (971 counted, 979 in full): 1,797 counted, 1,805 in full.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-38 spec: Redaction (L1 to L3; `token` as a whole name or the
  suffix `_token`), Rounds (round 2 adds L1 to L3), AC-2 (L1 to L3 likewise), Touches (round 2's files; reflowed);
  STATUS rewritten for both rounds as In review, with round 1's CI as Later evidence.
- State changes: S-38 In progress → In review; header Now S-38 (In review), Next S-04.
- Current-truth updates (item 10): §4.2 (round 2's files), §4.3 (observability), §4.10 (Secrets: what the log
  redacts), §4.11 (the redaction with L1 to L3; the console log as built), §4.14 (the new test files; round 1's long
  line reflowed).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.2; §4.3; §4.10; §4.11; §4.14; §6 row S-38; §9 S-38 (corrected;
  STATUS rounds 1 and 2). This file: this entry.
- Proposed in the report, not added (the owner decides; R-07): the issue proposed as number 50: log lines carry absolute
  file paths (a traceback's frames, a `py.warnings` line's source), which hold the OS account's name; no redaction class
  covers a home-directory path, so the log files (S-18) and the diagnostic bundle (§4.11) need a rule first.
- Dismissed:
  - dismissed: ending L2's match at a quotation mark, so that a JSON body sent as text stays valid JSON — the owner
    decided "up to the line end"; S-10 passes a JSON body parsed, which keeps every other field (tested).
  - dismissed: removing every root handler in `configure_logging` — "one root handler" is one of ours; a foreign
    handler (pytest's capture, a library's) stays, and a second call still leaves exactly one of ours (tested).
- Size at the end: CLAUDE_V3.md 130,394 bytes, over the 125 KB warning (it stays until S-38 merges; the lint warns);
  CLAUDE.md 19,977 bytes and 123 lines; at the next kickoff S-38's spec and STATUS (14,103 bytes) move to HISTORY (item 9).

## [S-38 RECORD] 2026-11-06 — archived verbatim from CLAUDE_V3 §9 at the S-10 spec kickoff (r20)

### S-38 — JSON logging with redaction
Type: build · Phase: P1 · Branch: v3-step-38-json-logging · Depends on: S-07 · Decision output: none

Goal: every backend log record leaves as one JSON line on the console with no key, cookie, password, token, name,
abstract text or image bytes in it, and Python warnings join that log instead of stderr, so S-10 and later steps can
log and store provider errors safely; built in two rounds on this branch (R-12; Q1 (a), owner, 2026-11-06).
Why now:
- Observed: S-10 depends on this step and redacts provider error bodies and headers with it (§4.5, §6); V2 logged no
  failure (K-163) and a 403 went unseen (K-166); S-09's decode timeout writes a stdlib record (logger
  `libtool.images.normalize`, WARNING, fields `role`, `source_bytes`, `timeout_s`) that nothing formats: unconfigured,
  logging's last-resort handler prints its message alone to stderr, where warnings also go (Pillow's
  DecompressionBombWarning for a header between 89 and 179 MP, which S-09 refuses anyway).
- Observed (`[DOC r17]`): the API takes the key as `Authorization: Bearer` or `x-api-key` and returns `request-id`;
  rate-limit headers have names such as `anthropic-ratelimit-input-tokens-remaining`; `ensure_ascii=False` leaves
  U+2028, U+2029 and U+0085 raw, and `str.splitlines` splits on them.
Decided (binding for this step; the §6 outline, owner, 2026-10-29 and 2026-10-31, where no other source is cited):
- `backend/libtool/observability/` (§4.3) owns the line format and the redaction; stdlib `logging` and `json` only, no
  new dependency (R-26); other modules keep logging through stdlib loggers.
- Format: one JSON object per line: UTC time, level, logger, event (the record's message), fields (its `extra`). As
  proposed in `[DOC r17]` (Q4, owner, 2026-11-06): on stderr, ASCII only; time ISO-8601 UTC with milliseconds and "Z";
  the event is the literal message, with no separate message key; `exception` only when present, the exception with
  its chain and notes as one redacted text, never another formatter's cached `exc_text`; the redaction's markers (as
  built in round 1, §4.11); the startup line written without a configured level (an invalid configuration has none).
- Redaction before output, by field name at any depth, case-insensitive, `-` and `_` alike (Q3): removed:
  `authorization`, `proxy-authorization`, `x-api-key`, `api_key`, `provider_api_key`, `cookie`, `set-cookie`, `token`,
  `session_token`, `secret`, any name containing `password`, `secret` or `api_key` (Q3), any name ending in `_token`
  (L1 of `[DOC r18]`, owner, 2026-11-06); length only: `abstract`, `text`, `author`, `supervisor`, `display_name`,
  `username`, names starting `title`, `extracted_json`, `final_json`, and `authors`, `supervisors` and `abstracts` as
  whole names (L3); by type: bytes → their length, any other object (not str, int, float, bool, None or a container) →
  its type name only, never its str or repr (Q3); by value in every string, message and exception text: the loaded key
  (`PROVIDER_API_KEY` when set), lint item 6's `sk-` pattern, `Bearer` tokens, a credential header written as text
  (`Cookie:`, `Set-Cookie:`, `Authorization:`, `Proxy-Authorization:`, `X-Api-Key:`, any case, its value up to the line
  end; L2), credentials in a URL (Q3), base64 runs of 256 or more characters. `token` matches a whole name or the
  suffix `_token`, so usage fields such as `input_tokens` and the rate-limit headers stay. Names and
  abstract text go only into named fields: no rule finds a name in free text, so messages and exception texts never
  quote extracted or typed values (D-23's safe detail). The classes and the 256-character threshold are fixed in code
  and change only with their tests (Q2 (a), owner, 2026-11-06).
- A test scans every logging call in libtool/ and evals/: a literal message, its data only as named fields (Q3; round 2,
  AC-6).
- The redaction is also a pure function: §4.5 redacts error bodies before they are stored as well (S-22).
- Warnings (owner, 2026-10-31; raised in S-09 round 1): configuring the log calls `logging.captureWarnings(True)`, so a
  warning becomes a `py.warnings` record at WARNING, redacted like any other, and reaches stderr only as a log line.
- The console only; log files in DATA_DIR/logs and their rotation are S-18's (§4.11; owner, 2026-11-06).
- Settings (R-23): a required `[logging]` table in settings.toml: `level`, one of DEBUG, INFO, WARNING, ERROR and
  CRITICAL, strict, no code default, INFO† to start (Q2 (a), owner, 2026-11-06); anything else → CONFIG_INVALID naming
  the setting.
- Existing sources keep their call sites: S-09's timeout record becomes one line, its message the event and `role`,
  `source_bytes` and `timeout_s` its fields; a SettingsError (CONFIG_INVALID) at startup becomes one line with the code
  and its problems, which hold no value (S-07); S-18 wires both into the app's start.
- For S-10 (proved on synthetic inputs): a header mapping keeps `request-id`, `anthropic-workspace-id`,
  `anthropic-organization-id`, `retry-after` and the rate-limit headers and loses the values of `authorization`,
  `proxy-authorization`, `x-api-key`, `cookie` and `set-cookie`; an error body, parsed or as text, keeps `type`,
  `error.type`, `error.message` and `request_id` and loses any value class inside them; headers go in as a mapping,
  never as pairs or bytes, which no name rule can see.
- Tests (R-10; NC-36, MF-47): synthetic values, secrets built at runtime (as test_settings.py builds its key), so no
  committed string matches lint item 6; each test restores the logging and warnings state it changes; under pytest's
  `filterwarnings = ["error"]`, a warnings test sets its own filter in `warnings.catch_warnings()`. No provider call
  (R-19), so no live smoke (R-28).
- The doc-size rule (owner, 2026-11-06, standing; CLAUDE.md §5 item 12), built in round 1: the lint's item 7 size
  limits warn inside a step; a kickoff (the header's Now differs from the base's) fails when the text its docs keep from
  the base passes a limit (CI's base is the previous step's end, so a step's whole PR holds its kickoff; `[DOC r18]`).
- Rounds (R-12 as worded at r10; Q1 (a), owner, 2026-11-06): 1: the `[logging]` settings and the redaction (AC-2 to
  AC-4, AC-7's settings part), the doc-size rule (AC-9) and CLAUDE.md §7's backend setup paragraph moved verbatim into
  §4.2 (owner, 2026-11-06); 2: the format, the configuration, warnings, the startup line and the two sources (AC-1,
  AC-5, AC-6, AC-7's level part), with L1 to L3 of `[DOC r18]` (owner, 2026-11-06); a Draft PR after round 1; CI green each round; each round's R-12 count reported at its
  end, never a stop.
- Ledger (A.1), applied here: K-163 (the log every later failure line uses; the attempt log is S-22's), K-166 (S-10
  logs status and body through this redaction), MF-26 (no secrets, image bytes or abstract text: the same classes; its
  table is S-22's), K-190, NC-36 and MF-53 (R-10, R-11).
Open for proposal (round 2; Q3 and Q4 are decided above): the module `logs` (round 1 built `redact`);
  `configure_logging(settings)` with one root handler, replaced on a second call, never stacked; non-finite floats as
  text; a record that cannot be formatted still gives a line.
Out of scope (home): DATA_DIR log files, rotation, the request line, `X-Request-ID` and uvicorn's loggers (S-18,
  §4.11); the attempt line, the SDK's and httpx2's loggers, `ANTHROPIC_LOG` (S-10 checks what the SDK does with it and
  refuses it if it bypasses this handler, as S-07 refuses `ANTHROPIC_API_KEY`), the error body stored per attempt
  (S-10, S-22; K-166, MF-26); the attempt log and usage (S-22; K-163, MF-26); the health view and provider check (S-18,
  S-29; K-170, K-232, MF-27); the diagnostic bundle (§4.11's scripts; K-181); timing telemetry (S-27; MF-32); the eval
  runner's logging (S-04, S-12: the same configuration, R-22).
Acceptance criteria:
- AC-1 [unit] (round 2) one JSON object per line, also when a message, field or exception text holds a line feed, a
  carriage return, U+2028, U+2029 or U+0085 (`json.loads` and `str.splitlines` each see one line); keys time (UTC),
  level, logger, event, fields, the exception only when present; synthetic Arabic values round-trip; non-finite floats,
  other objects and a cycle give a line, never an error.
- AC-2 [unit] (round 1) each class on a synthetic value built at runtime, at the top level, nested and inside text: each
  removed name, in either case (`-` or `_` alike, Q3), keeps its key without its value; each length-only name keeps its
  length, bytes theirs; the loaded key, an `sk-` key, a Bearer token and a 256-character base64 run are replaced, a
  255-character run is not; each class Q3 adds likewise; no output holds a synthetic value; `input_tokens`,
  `output_tokens`, the two cache fields of §4.5, the rate-limit header names, `context` and `request_id` stay; L1 to L3
  likewise (round 2; owner, 2026-11-06).
- AC-3 [unit] (round 1) S-10's inputs, synthetic: a header mapping and an error body, as a mapping and as text, each
  with a credential, a cookie and a key in its message, keep the request id and the other kept fields verbatim.
- AC-4 [unit] (round 1) the `sk-` pattern equals lint item 6's (tools/check_docs.py read by path, as
  test_repo_hygiene.py does).
- AC-5 [unit] (round 2) once configured, `warnings.warn` and S-09's decode of a synthetic 100 MP PNG header (Pillow's
  DecompressionBombWarning; IMAGE_TOO_MANY_PIXELS still raised) each give one `py.warnings` line at WARNING, nothing
  else on stderr; after the reset `warnings.showwarning` is the original.
- AC-6 [unit] (round 2) S-09's timeout (a stuck normalizer, as in test_image_timeout.py) gives its line as Decided; a
  SettingsError from `load_settings` with a synthetic key under a refused name gives one CONFIG_INVALID line with every
  problem and no key, at any level or with none configured; the logging-call scan (Q3) passes on the repository and
  catches a seeded violation.
- AC-7 [unit] the committed `[logging]` table loads; a missing table or key, an unknown key, `info`, `TRACE` or a number
  → CONFIG_INVALID naming the setting (round 1); a record below the level is dropped; a second configuration leaves one
  handler (round 2).
- AC-8 [static] (each round) ruff, format and mypy clean, no blanket ignore; modules ≤ 400 lines (R-31); pytest with
  `-X warn_default_encoding` green, test_repo_hygiene.py included; `uv lock --check`, the lock untouched;
  `git status --short` only Touches; the R-12 count; doc lint PASS; [manual] the owner reports both CI jobs green.
- AC-9 [unit] (round 1; owner, 2026-11-06) the lint's item 7 follows CLAUDE.md §5 item 12: inside a step (the header's
  Now equals the base's) a doc over a size limit only warns; at a kickoff (the Now differs) the text the docs keep from
  the base fails above a limit while the new step's own text only warns; the tests fail on the r17 lint first.
Evidence to show: the AC commands with output; a synthetic sample line per class; the R-12 count per round.
Rollback: revert the PR (code, tests, the `[logging]` table, the lint's item 7 change, docs); no data, schema,
  dependency or CI workflow change.
Stop conditions: the work needs a dependency, a provider call, an app entry point or uvicorn (S-18), a CI workflow
  change (.github/; the lint's item 7 change is the owner's, 2026-11-06), a V2 import, or real data in a test, fixture,
  log or doc (R-10, R-19, R-25, R-26); a class cannot be proved on a synthetic value; an existing test needs a change
  beyond the settings helper's new table (reported, never edited to pass). R-12 is never a stop condition.
Touches (expected): round 1: backend/libtool/observability/ (new), backend/libtool/settings.py, backend/settings.toml,
  backend/tests/unit/test_settings.py (the helper's `[logging]` table, refusals), backend/tests/unit/test_redact.py
  (new); tools/check_docs.py, backend/tests/unit/test_check_docs.py, CLAUDE.md §5 item 12 and §7 (owner, 2026-11-06);
  round 2: observability/ (logs.py new; redact.py's L1 to L3 and `redact_fields`), backend/tests/unit/test_logs.py and
  test_logging_calls.py (new), backend/tests/unit/test_redact.py (L1 to L3); each round: CLAUDE.md header,
  CLAUDE_V3.md (STATUS; §4.2, §4.3, §4.10, §4.11, §4.14 current truth), CLAUDE_V3_HISTORY.md. Must not touch: the §4.2
  V2 runtime files, venv/, eval/, data/, backend/.env, .github/, .claude/settings.json, backend/pyproject.toml,
  backend/uv.lock, backend/libtool/images/.
STATUS · written 2026-11-06 on v3-step-38-json-logging · rounds 1 and 2, In review
Merged: PR #26 · f93d075 · 2026-11-06
Result: one redacted ASCII JSON line per backend record on stderr, warnings included; the startup line needs no level.
Evidence: - [unit] round 1: AC-2 to AC-4 45, AC-7 (settings) 7, AC-9 5 failing first on the r17 lint · round 2: AC-1
  10, AC-2's L1 to L3 15, AC-5 2, AC-6 10 (the timeout line; CONFIG_INVALID in 7 states; the scan and its seeded
  violation), AC-7 (level) 6; faults seeded in memory, 6 in round 1 and 13 in round 2, each failing tests · [static]
  AC-8 clean, doc lint PASS; R-12 979 in full and 971 counted (round 1), 826 (round 2) ·
  `.venv/bin/python -X warn_default_encoding -m pytest` → 501 passed
Not verified: CI on round 2 (the owner reports it); S-18's wiring of both functions into the app's start; the SDK's and
  httpx2's records (S-10)
Deviations from spec: AC-9 added; the kickoff check reads the text kept from the base; a `stack` key for stack_info, and
  a third-party record's %-arguments under `fields.args`
Scope proof: `git status --short` → the Touches and the three docs; the V2 runtime, venv/, eval/, data/, .github/,
  backend/.env, pyproject.toml, uv.lock and libtool/images/ untouched
Current-truth updates: §4.2, §4.3, §4.10, §4.11, §4.14; CLAUDE.md §5 item 12, §7     Rules/decisions: CLAUDE.md §5 item 12     Follow-ups: none
Later evidence (r19, 2026-11-06): CI green on both jobs for round 1's commit on the Draft PR #26 (owner, 2026-11-06)
Later evidence (r20, 2026-11-06): CI green on round 2 (owner, 2026-11-06, PR #26)

## [DOC r20] 2026-11-06 — S-10 spec round: kickoff (S-38 Done and archived; owner answers V1–V3, I-50); the S-10 spec

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-10-provider-adapter at f93d075, equal to `origin/v3` and to
  its origin branch, clean, docs at r19. `git fetch`: S-38's PR #26 is merged into `v3` as a merge commit (f93d075,
  2026-11-06 21:27 +0300, "Merge pull request #26 from MB-1424/v3-step-38-json-logging"; parents cf15c62, the previous
  `v3` tip, and 3f4292a, round 2's commit); no step In progress and no other step In review.
- State changes: S-38 In review → Done (Merged: PR #26 · f93d075 · 2026-11-06); S-10 Proposed → Planned (this spec
  round; its §9 spec replaces its §6 outline); header Now S-10 (Planned), Next S-04; I-50 added.
- S-38's STATUS before the move: the Merged line filled, and "Later evidence (r20, 2026-11-06): CI green on round 2
  (owner, 2026-11-06, PR #26)" appended (A.2), as the prompt gives it.
- Archival (item 9): `[S-38 RECORD]` (141 lines, 14,213 bytes, SHA-256
  4537dca35fb9a56074600fb2ad9af708faf13178d4d811df7d55876aa2d831f4) moved verbatim; it equals §9 lines 980–1119 at
  f93d075 but for the two kickoff edits above (`diff` shows those two lines only).
- Item 12 (sizes): before the kickoff CLAUDE_V3.md held 130,394 bytes and 1,173 lines, CLAUDE.md 19,977 bytes and 123
  lines; after item 9 CLAUDE_V3.md held 116,290 bytes, under the 125 KB budget, and CLAUDE.md stayed under its limits
  (200 lines, 20,000 bytes), so no block moved.
- Owner answers to the flags of `[DOC r19]` (owner, 2026-11-06), in substance:
  - V1: `fields.args` (a third-party record's %-args, redacted) and the `stack` key are kept.
  - V2: L2's `_` variants (`Set_Cookie:`) are kept.
  - V3: the issue proposed as number 50 becomes an I-row: risk, M: absolute file paths in log lines (traceback frames,
    a `py.warnings` line's source) carry the OS account name; next action: S-18's spec round, before log files or the
    diagnostic bundle leave the machine. Added as I-50, the number of the proposal; the numbers 48 and 49 of earlier
    reports never became rows (48 was handled by the §7 move, `[DOC r18]`; 49 went into S-38's outline, M4 of
    `[DOC r13]`), so no row takes either number.
  - Later evidence: CI green on S-38's round 2 (owner, 2026-11-06, PR #26), in the record above.
- The S-10 spec (§9), drafted from the §6 outline, the prompt's points, §4.5, §4.6 (D-34), §4.12's provider codes, §4.14
  and §0's spec-round rules, with the ledger rows homed to S-10 or to §4.5, §4.6 and §4.12 (a grep of this file for
  "S-10", "4.5", "4.6", "4.12" and for the superseded D-16 and D-17, whose rows D-32 and D-34 inherit), each cited:
  under Decided K-40, K-48, K-49, K-53, K-54, K-56, K-58, K-66, K-164, K-165, K-166, K-174, K-175, K-182, NC-05, NC-09,
  NC-10, OD-12, MF-18, MF-19, MF-20, MF-21 and PM-15, and for the settings and tests MF-28, MF-53, K-190 and NC-36;
  under Out of scope with their homes K-13, K-67, K-109, K-141, K-142, K-163, K-170, K-176, K-184, K-232, NC-30, H2,
  OD-15, MF-26, MF-27 and PM-14, with the S-11 and S-21 parts of K-54, K-174, K-175 and K-182; and C2 and C3 of
  `[S-05 FINDINGS]`.
- The D-34 proposal (Q2), the classifier and policy table the spec cites; a second attempt happens only within the call
  deadline; after two failures the last attempt's code stands (a second 504 or timeout → PROVIDER_TIMEOUT, §4.6):

| Attempt result | Outcome | Code (§4.12) | Second attempt |
|---|---|---|---|
| 200, `end_turn`, one text block valid against the schema | ok | — | — |
| 200, `end_turn`, the text fails the schema (more than one text block included) | schema_invalid | OUTPUT_INVALID | yes |
| 200, `end_turn`, no text or blank text (a thinking-only response included) | empty | OUTPUT_EMPTY | yes |
| 200, `max_tokens` | truncated | OUTPUT_TRUNCATED | no |
| 200, `refusal` (its `stop_details.category` kept) | refused | OUTPUT_REFUSED | no |
| 200, any other `stop_reason` | schema_invalid (unexpected stop) | OUTPUT_INVALID | no |
| 400 starting "You have reached your specified API usage limits" or "... specified workspace API usage limits"; 402; any 4xx starting "Your credit balance is too low" | provider_error (quota) | PROVIDER_QUOTA_EXHAUSTED | no |
| 429 with `error.details.error_code` `enforced_spend_limit_reached`, or starting "You have reached your API usage limits" | provider_error (quota) | PROVIDER_QUOTA_EXHAUSTED | no |
| 429 with `retry-after` at most 20 s (seconds) | provider_error (rate_limited) | PROVIDER_RATE_LIMITED | yes, after `retry-after` |
| 429 with `retry-after` above 20 s, unreadable or absent (no spend-cap code or message) | provider_error (rate_limited) | PROVIDER_RATE_LIMITED, shown as retryable | no |
| 400 rejecting an image (its message prefix recorded by the live check, Q6) | provider_error (image) | PROVIDER_IMAGE_REJECTED | no |
| 401; 403 | provider_error (auth) | PROVIDER_AUTH | no |
| 404 | provider_error (model) | PROVIDER_MODEL_UNAVAILABLE | no |
| any other 400; 409; 413; any other 4xx | provider_error (rejected) | PROVIDER_REQUEST_REJECTED | no |
| 500 `api_error` | provider_error (server) | PROVIDER_SERVER_ERROR | yes |
| 504, or any status with `error.type` `timeout_error` | provider_error (timeout) | PROVIDER_TIMEOUT | yes |
| 529 `overloaded_error` | provider_error (overloaded) | PROVIDER_OVERLOADED | yes |
| 502, 503 and any other 5xx | provider_error (server) | PROVIDER_SERVER_ERROR | no (Q2 (b): yes) |
| no response within the attempt timeout (the wall clock or httpx2's read wait) | timeout | PROVIDER_TIMEOUT | yes, if the call deadline still holds a whole attempt timeout |
| connect timeout; DNS, TLS or proxy failure; connection reset; a 3xx or a body that is not the API's JSON | unreachable (connect, dns, tls, proxy, not_api) | PROVIDER_UNREACHABLE | yes |
| the task is cancelled | cancelled | none (S-21 sets JOB_CANCELLED) | never |

  Deadlines (Q2): the attempt timeout 450 s† (the SDK's own figure for 16,000 tokens, F8 of `[S-36 FINDINGS]`), as a
  wall clock around the attempt and as httpx2's read, write and pool waits; connect 10 s† (the SDK's default is 5 s);
  the backoff uniform in 2–4 s, or `retry-after` when it is at most 20 s; call deadline = 2 × attempt timeout + 20 s =
  920 s and job deadline = call deadline + 30 s = 950 s, both derived in code, never set; validation keeps the attempt
  timeout in 60–600 s (600 s: the SDK's and the API's limit for a non-streaming request) and 0 < the backoff minimum ≤
  its maximum ≤ 20 s. Recalibration: every attempt logs its duration and output tokens (thinking included); S-04's
  report proposes the attempt timeout as the time to first token plus `max_tokens` at the slowest measured speed plus a
  margin† (§4.6), read from those pairs per model (a non-streaming call gives no first-token time, so the intercept and
  slope of duration against output tokens stand in for it), and the owner approves the settings change; S-15 repeats it
  with the production cap.
  Differences from D-34's row, for the owner's decision: a 500 with `timeout_error` counts as a timeout (a fact read
  this session); a 429 without `retry-after` maps to PROVIDER_QUOTA_EXHAUSTED only with the spend-cap code or message,
  otherwise to PROVIDER_RATE_LIMITED, retried in neither case; an unexpected `stop_reason` is OUTPUT_INVALID, not
  retried; 502 and 503 stay unretried, as D-34 has them (Q2 (b) would add them).
- Pins re-read on https://pypi.org/pypi/<name>/json (2026-11-06 18:57 UTC; per version 2026-11-07 05:14 UTC: no
  vulnerability listed and nothing yanked for any pick; the picks are the same at both times). anthropic 2.x requires
  anyio ≥ 4.1 and < 5, docstring-parser ≥ 0.15 and < 1, httpx2 ≥ 2.0 and < 3, jiter ≥ 0.4 and < 1, opentelemetry-api
  ≥ 1.1 and < 2, pydantic ≥ 1.10 and < 3, sniffio ≥ 1 and < 2, typing-extensions ≥ 4.14 and < 5; httpx2 2.16.0 requires
  anyio ≥ 4.10, httpcore2 2.16.0 exactly, idna ≥ 3.18 and truststore ≥ 0.10; httpcore2 requires h11 ≥ 0.16 and
  truststore ≥ 0.10:

| Package | Role | Latest (upload, UTC) | The 7-day pick | Licence | Python |
|---|---|---|---|---|---|
| anthropic | direct | 2.6.0 (2026-11-05 18:59) | 2.3.0 (2026-10-23 23:18); 2.4.0 qualifies from 2026-11-09 19:08, 2.5.0 from 2026-11-11 20:27, 2.6.0 from 2026-11-12 18:59 | Apache-2.0 | ≥ 3.10; classifiers to 3.14 |
| httpx2 | direct | 2.16.0 (2026-10-21 07:09) | 2.16.0 | BSD-3-Clause | ≥ 3.11; classifiers to 3.15 |
| httpcore2 | through httpx2 | 2.16.0 (2026-10-21 07:09) | 2.16.0 | BSD-3-Clause | ≥ 3.11 |
| truststore | through httpx2 | 0.10.5 (2026-10-12 22:27) | 0.10.5 | MIT | ≥ 3.10 |
| anyio | through both | 4.16.0 (2026-11-01 11:20) | 4.15.1 (2026-09-05 10:42) | MIT | ≥ 3.10 |
| jiter | through anthropic | 0.19.0 (2026-11-06 15:01) | 0.18.0 (2026-10-23 13:48) | MIT | ≥ 3.11 |
| opentelemetry-api | through anthropic | 1.45.2 (2026-10-29 17:29) | 1.45.2 | Apache-2.0 | ≥ 3.10 |
| docstring-parser | through anthropic | 0.18.0 (2026-04-14 04:09) | 0.18.0 | MIT | ≥ 3.8 |
| sniffio | through anthropic | 1.3.1 (2024-02-25 23:20) | 1.3.1 | MIT OR Apache-2.0 | ≥ 3.7 |
| idna | through httpx2 and anyio | 3.20 (2026-09-17 14:11) | 3.20 | BSD-3-Clause | ≥ 3.9 |
| h11 | through httpcore2 | 0.16.0 (2025-04-24 03:35) | 0.16.0 | MIT | ≥ 3.8 |
| respx (not proposed) | — | 0.23.1 (2026-04-08 14:37) | — | BSD-3-Clause | requires `httpx` ≥ 0.25 |
| pytest-httpx (not usable) | — | 0.36.2 (2026-04-09 13:57) | — | MIT | requires `httpx` 0.28.* |

- External facts verified (pages read 2026-11-06, 18:57 to 19:40 UTC):
  - https://github.com/anthropics/anthropic-sdk-python at tags v2.3.0 and v2.6.0, alike in all of this:
    src/anthropic/_utils/_logs.py: `setup_logging()` reads `ANTHROPIC_LOG`; `debug` or `info` call `logging.basicConfig`
    (format `[%(asctime)s - %(name)s:%(lineno)d - %(levelname)s] %(message)s`) and set the loggers `anthropic` and
    `httpx2` to that level; src/anthropic/__init__.py runs it at import. src/anthropic/_client.py: an explicit `api_key`
    (or `auth_token`, `credentials`, `config`, `profile`) stops every credential variable being read;
    `ANTHROPIC_BASE_URL` applies only when `base_url` is None; `ANTHROPIC_CUSTOM_HEADERS` (one `Name: value` per line) is
    merged into the default headers in every case, explicit `default_headers` winning per name;
    `ANTHROPIC_WEBHOOK_SIGNING_KEY` is read when no webhook key is passed; the key goes out as
    `Authorization: Bearer <key>`. Names read in the files read: `ANTHROPIC_API_KEY`, `_AUTH_TOKEN`, `_BASE_URL`,
    `_CUSTOM_HEADERS`, `_PROFILE`, `_CONFIG_DIR`, `_IDENTITY_TOKEN` (and `_FILE`), `_FEDERATION_RULE_ID`,
    `_ORGANIZATION_ID`, `_WEBHOOK_SIGNING_KEY`, `_LOG`, `_OPEN_TELEMETRY`, `_OPEN_TELEMETRY_TRACES_CONTENT_MODE`,
    `_OPEN_TELEMETRY_TRACES_MAX_CONTENT_BYTES` and `_OPEN_TELEMETRY_PROPAGATION`. src/anthropic/_tracing.py: the
    `ANTHROPIC_OPEN_TELEMETRY*` names apply only to a client given no `open_telemetry` option ("An option that is given
    is complete ... whatever the environment says"), and the content mode `content` puts content on spans.
    src/anthropic/_constants.py: API version 2026-10-21; default timeout 600 s, connect 5 s; 2 retries.
    src/anthropic/_base_client.py: the non-streaming guard (`_calculate_nonstreaming_timeout`) runs only when no
    timeout is passed and the client's is the default; at DEBUG the SDK logs "Request options: %s" with the request
    body (the images' base64 and the prompt text among it; the auth headers are added later), "HTTP Response: ..." with
    the response headers, the request id and the workspace id; `DefaultAsyncHttpxClient` mounts proxies from
    `urllib.request.getproxies()` unless a `transport` is passed, sets TCP keep-alive and `follow_redirects=True`.
    src/anthropic/resources/messages/messages.py: the async `parse` has no `inference_geo` argument (`create` has, and
    documents "If not specified, the workspace's `default_inference_geo` is used"); `extra_body` is accepted.
    src/anthropic/_response.py and src/anthropic/lib/_parse/_response.py: `AsyncAPIResponse.parse()` applies the
    post-parser also with `to=`, and the parser runs `TypeAdapter.validate_json` on every text block, so invalid or
    truncated JSON raises. src/anthropic/types/image_transformations_param.py: `oversized_image` is "downsize" (the
    default; it "changes the dimensions the model observes without telling you") or "error" (it "rejects the request
    with a 400 error naming the image's dimensions and the largest dimensions that fit"). CHANGELOG.md, 2.4.0 to 2.6.0:
    no security fix; 2.5.0 adds `error_code`, `details` and `api_message` to `APIStatusError`; 2.6.0 an error code for
    ramp limit errors.
  - https://github.com/pydantic/httpx2 at v2.16.0: docs/advanced/ssl.md (the OS trust store through truststore by
    default; a custom CA as `verify=ssl.create_default_context(cafile=...)`; `SSL_CERT_FILE` and `SSL_CERT_DIR` respected
    by default); docs/environment_variables.md (with `trust_env` true: `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`,
    `NO_PROXY`, `SSL_CERT_FILE`, `SSL_CERT_DIR`); docs/advanced/timeouts.md (connect, read, write and pool, each a wait,
    5 s by default); docs/advanced/transports.md (`httpx2.MockTransport(handler)`); src/httpx2/httpx2/_alias.py and
    docs/migration.md (`alias_httpx()` works for the whole process and only before anything imports `httpx`).
  - https://github.com/sethmlarson/truststore/blob/main/docs/source/index.md : macOS through the Security framework,
    Windows through CryptoAPI.
  - https://docs.python.org/3.14/library/urllib.request.html : `getproxies()` reads the `<scheme>_proxy` variables
    first, then macOS System Configuration or the Windows Registry.
  - https://platform.claude.com/docs/en/about-claude/pricing : §4.15's prices hold (per million tokens, input / 5-minute
    cache write / cache hit / output: Sonnet 5.5 $2 / $2.50 / $0.10 / $10, Opus 5.5 $4 / $5 / $0.20 / $20; 1-hour cache
    writes $4 and $8); `inference_geo: "us"` × 1.1 on every category, global at standard prices.
  - https://platform.claude.com/docs/en/api/errors : F10 of `[S-36 FINDINGS]` holds; new: "The API also returns
    `timeout_error` with other status codes, such as a 500 when a request reaches the server's time limit before the
    response starts"; a 429 may also mean a spend limit on the Claude Code workspace.
  - https://platform.claude.com/docs/en/api/rate-limits : the spend-cap 429 body (`rate_limit_error`, "You have reached
    your API usage limits: ...", `details.error_code` `enforced_spend_limit_reached`); a limit you set returns a 400
    `invalid_request_error` starting "You have reached your specified API usage limits" or "... specified workspace API
    usage limits".
  - https://platform.claude.com/docs/en/cli-sdks-libraries/sdks/python : 2 retries by default (`max_retries`); a
    10-minute default timeout (`APITimeoutError`); `with_raw_response` returns an `AsyncAPIResponse` with
    `.http_response`; `ANTHROPIC_LOG`; `http_client` must be an httpx2 client; respx and pytest-httpx see the SDK's
    requests only after `httpx2.alias_httpx()`.
  - https://platform.claude.com/docs/en/build-with-claude/structured-outputs ("Invalid outputs"): a refusal is a 200,
    billed, its output perhaps off the schema; `max_tokens` may cut the output; `enum` capitalization is not guaranteed.
  - https://platform.claude.com/docs/en/about-claude/api-credits-for-subscribers : the exhausted-credit message ("Your
    credit balance is too low to access the Anthropic API. ..."); its HTTP status is still not stated (F11).
- Unverified (the build reads or measures them): the installed SDK version where it differs from v2.3.0 and v2.6.0;
  F11's HTTP status (the classifier matches the message on any 4xx); whether a 400 for an oversized image is billed;
  whether httpx2's `MockTransport` awaits an async handler; how httpcore2 builds its default TLS context with
  `trust_env` off; whether §4.5's `DefaultAsyncHttpxClient(proxy=...)` still sends through its explicit proxy when an
  `https://` mount comes from the environment or the OS (how httpx2 ranks the two mounts; Q4); the 400 message for an
  oversized image (the live check, Q6).
- Owner questions raised in the report, not applied (the round-1 kickoff records the answers in the S-10 spec):
  - Q1 Rounds (R-12): (a) five, about 540, 790, 870, 420 and 420 lines with the docs, about 3,040 in all
    (recommended); (b) four, rounds 3 and 4 together (about 1,150), about 2,900 in all; (c) three, rounds 1 and 2
    together as well (about 1,230).
  - Q2 D-34: (a) the table and deadlines above, D-34 Accepted with them (recommended); (b) (a) with a second attempt
    for 502 and 503 as well; (c) other changes.
  - Q3 Environment names: (a) every `ANTHROPIC_` name refused in the environment and backend/.env, the OpenTelemetry
    option passed off (recommended); (b) the named list: `ANTHROPIC_LOG`, `ANTHROPIC_CUSTOM_HEADERS` and the four
    `ANTHROPIC_OPEN_TELEMETRY*` names beside S-07's three, the option passed off.
  - Q4 Network: (a) the proxy and the CA file from settings only, through the adapter's own transport with `trust_env`
    and redirects off, a CA file replacing the OS store, the base URL in settings.toml with `PROVIDER_BASE_URL`
    overriding it (recommended); (b) the SDK's default client (the environment's and the OS's proxy settings,
    `SSL_CERT_FILE` and `SSL_CERT_DIR` apply); (c) as (a), with a CA file added to the OS store.
  - Q5 The key: (a) required by the provider client's factory, so every process that calls Claude stops at its start
    without it, while other loads (the image check, the tests) need none (recommended); (b) required at every settings
    load (six test files and evals/image_check.py change).
  - Q6 The live check: (a) per model one structured call with a synthetic 448 × 448 JPEG (256 visual tokens), effort
    low, adaptive thinking, `max_tokens` 2,048, and one oversized synthetic image (3,000 × 120 px) on Sonnet that must
    come back PROVIDER_IMAGE_REJECTED: about $0.02 expected, at most about $0.15 (recommended); (b) the two calls only.
- Proposed in the report, not added (R-07): the issue proposed as number 51: structured outputs do not guarantee the
  capitalization of `enum` values (the structured-outputs page above), and AbstractPageV1's `page_status` is an enum
  (§4.4); S-11's spec chooses between a case-insensitive match and a schema without the enum.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-10 outline, replaced by the §9 spec.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §6 rows S-10 and S-38; §6 outline S-10 (removed); §7 I-50 (added);
  §9 S-38 (Merged line; Later evidence; archived), S-10 (spec added). This file: `[S-38 RECORD]` and this entry.
- Dismissed: none.
- Note: the session began on 2026-11-06 and passed midnight; this entry and the headers carry 2026-11-06, the date the
  prompt gives `[DOC r20]`; the times above are UTC.
- Documentation domains: platform.claude.com, pypi.org, github.com, docs.python.org
- Size at the end: CLAUDE_V3.md 131,214 bytes and 1,176 lines, over the 125 KB budget through S-10's own spec (15,053
  bytes), which item 12 allows inside the step (the lint warns), and keeping 115,533 bytes from f93d075, under the 135
  KB limit; CLAUDE.md 19,977 bytes and 123 lines, 23 bytes under its 20,000-byte limit. The lint on this kickoff,
  against `origin/v3` and against f93d075 (Now S-38 there, S-10 here): PASS, 0 failures, 1 warning (item 7, the budget).

## [I-42 CLOSED] 2026-11-07 — Tests use httpx2's own MockTransport; §4.14's respx note corrected

Row at closing:
| I-42 | debt | L | §4.14 says respx cannot intercept httpx2; that holds only by default: `httpx2.alias_httpx()` at startup lets respx see the SDK's requests (SDK docs, verified 2026-10-23) | correct the §4.14 note in S-10, when the test transport is chosen | — |

Answer (the S-10 spec, `[DOC r20]`; corrected in S-10 round 1, r21): the test transport is httpx2's own
`MockTransport` (httpx2 2.16.0's docs/advanced/transports.md), injected through the adapter's factory, so S-10 adds no
test dependency (R-26). respx 0.23.1 requires the `httpx` package (≥ 0.25), a second HTTP stack, and sees the SDK's
requests only after `httpx2.alias_httpx()`, which works for the whole process and only before anything imports `httpx`
(PyPI, httpx2's migration guide and the SDK's Python page, read 2026-11-06); pytest-httpx 0.36.2 requires `httpx`
0.28.*. §4.14's integration line now says so.

## [DOC r21] 2026-11-07 — S-10 build, round 1 of 5: owner answers Q1–Q6 (D-34 Accepted); pins, provider settings, prices

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-10-provider-adapter at 85ce2c9 (the r20 spec round, pushed),
  equal to its origin branch, clean, docs at r20; `git fetch`: `origin/v3` still f93d075, so no merged step to record
  and nothing to archive. S-10 Planned → In progress (definition of ready, A.1: S-07 and S-38 Done; Q1–Q6 answered;
  every AC tagged; rollback and stop conditions filled in; the ledger rows cited). No new step begins, so item 12 only
  reports sizes: CLAUDE_V3.md 131,214 bytes at r20, over the 125 KB budget through S-10's own spec (allowed inside the
  step); CLAUDE.md 19,977 bytes and 123 lines.
- Owner answers to the spec round's Q1–Q6 (owner, 2026-11-07), all as recommended there, in substance:
  - Q1: five build rounds on this branch, as planned in the spec.
  - Q2: the D-34 retry table as proposed; D-34 becomes Accepted (one retry, transient outcomes only; never on quota,
    auth, image, refusal or truncated).
  - Q3: refuse every environment name that starts with ANTHROPIC_ (in .env and the process environment), not a fixed
    list, so names the SDK adds later are covered.
  - Q4: network settings come from the settings file only; no proxy or other network discovery from the environment or
    the OS; an explicit proxy setting if the university network needs one. Built as Q4 (a) of `[DOC r20]`, the answer
    given: the app's typed settings (settings.toml, and the named `PROVIDER_` names in the environment or
    backend/.env); a proxy URL may hold credentials, so it never goes into the committed file (R-11).
  - Q5: the key is required only by the provider client's factory; tests, image checks and the app's other paths run
    without it.
  - Q6: round 5 runs the live check plus an oversized-image test that expects Claude to refuse it (no silent
    downscale).
  - I-51 (enum value capitalization; homed S-11) and I-52 (split CLAUDE_V3_HISTORY.md; resolved before S-10 ends)
    added as I-rows.
- State changes: S-10 Planned → In progress; D-34 Proposed (decide at S-10) → Accepted (explicit, 2026-11-07; S-10 Q2);
  I-42 closed (`[I-42 CLOSED]`); I-51 and I-52 added; header Now S-10 (In progress), Next S-04.
- D-34's row now holds the accepted table of `[DOC r20]` in brief; its record `[D-34]` stays as written (Proposed,
  2026-10-23). §4.6's heading carries the accepted refinements and the settings as built; §4.5 states Q3 and Q4.
- Build round 1 (S-10 STATUS):
  - Pins (Q4 of `[DOC r6]`, the 7-day rule; PyPI re-read 2026-11-07 05:49 UTC, cutoff 2026-10-31 05:49 UTC; the
    latest releases unchanged since `[DOC r20]`): anthropic 2.3.0 (uploaded 2026-10-23 23:18 UTC; Apache-2.0; Python
    ≥ 3.10; 2.4.0, uploaded 2026-11-02 19:08, was 4.4 days old) and httpx2 2.16.0 (2026-10-21 07:09; BSD-3-Clause;
    Python ≥ 3.11); `exclude-newer` moved to 2026-10-31T05:49:00Z. The lock added 12 packages and changed or removed
    none: anthropic 2.3.0, anyio 4.15.1, docstring-parser 0.18.0, h11 0.16.0, httpcore2 2.16.0, httpx2 2.16.0,
    httpx2-jsfetch 1.0 (httpx2's dependency for `sys_platform == "emscripten"` only: BSD-3-Clause, uploaded 2026-08-07,
    locked with that marker and never installed here), idna 3.20, jiter 0.18.0 (the one binary package: cp314 wheels
    for macOS arm64, Linux x86_64 and Windows amd64), opentelemetry-api 1.45.2, sniffio 1.3.1 and truststore 0.10.5;
    uv.lock +168 −1 lines, `uv lock --check` clean; `uv sync --locked` installed 11 (the venv 133 → 151 MB). Per
    version on PyPI: no vulnerability listed and nothing yanked; `import anthropic, httpx2` is clean under `-W error`
    and `-X warn_default_encoding`, so no warning filter is needed (a stop condition).
  - The installed SDK (AC-1; backend/.venv/lib/python3.14/site-packages/anthropic/, 2.3.0), by file and line:
    _utils/_logs.py:16-25 `setup_logging()` reads `ANTHROPIC_LOG`; `debug` or `info` call `logging.basicConfig`
    (lines 8-13: a plain root handler beside S-38's) and set the loggers `anthropic` and `httpx2` to that level (lines
    4-5, 18-25); __init__.py:143 runs it at import. What is logged: `anthropic._base_client` (_base_client.py:133) at
    DEBUG "Request options: %s" with the request body (603), "Sending HTTP Request: %s %s" (1432, 2212), "HTTP
    Response: ..." with the response headers (1456, 2236), the request id and the workspace id (1463-1464,
    2243-2244), and at INFO "Retrying request to %s in %f seconds" (1494, 2276; never with `max_retries=0`);
    `anthropic._tracing` (_tracing.py:36); httpx2 logs each request at INFO. The key goes out as
    `Authorization: Bearer <key>` (_client.py:376-380). Environment names read: `ANTHROPIC_API_KEY` and
    `ANTHROPIC_AUTH_TOKEN` only without an explicit credential (_client.py:107-108); `ANTHROPIC_WEBHOOK_SIGNING_KEY`
    without a webhook key (239, 693); `ANTHROPIC_BASE_URL` without a base URL (243, 697); `ANTHROPIC_CUSTOM_HEADERS`
    in every case (252-259, 706); `ANTHROPIC_LOG` (_utils/_logs.py:17); `ANTHROPIC_OPEN_TELEMETRY`,
    `ANTHROPIC_OPEN_TELEMETRY_TRACES_CONTENT_MODE`, `ANTHROPIC_OPEN_TELEMETRY_PROPAGATION` and
    `ANTHROPIC_OPEN_TELEMETRY_TRACES_MAX_CONTENT_BYTES` without an `open_telemetry` option (_tracing.py:109, 111, 117,
    127); `DEFER_PYDANTIC_BUILD` at import (_models.py:127; how the SDK builds its models, no request change); for
    credential discovery without an explicit key (lib/credentials/): `ANTHROPIC_PROFILE`, `ANTHROPIC_CONFIG_DIR`,
    `ANTHROPIC_IDENTITY_TOKEN` (and `_FILE`), `ANTHROPIC_FEDERATION_RULE_ID`, `ANTHROPIC_ORGANIZATION_ID`,
    `ANTHROPIC_SERVICE_ACCOUNT_ID`, `ANTHROPIC_WORKSPACE_ID`, `ANTHROPIC_SCOPE` and, on Windows, `APPDATA`; and in the
    Bedrock, Vertex, Google Cloud and Foundry clients and the worker helpers, which the app never builds (lib/):
    `ANTHROPIC_BEDROCK_BASE_URL`, `ANTHROPIC_BEDROCK_MANTLE_BASE_URL`, `ANTHROPIC_VERTEX_PROJECT_ID`,
    `ANTHROPIC_VERTEX_BASE_URL`, four `ANTHROPIC_GOOGLE_CLOUD_` names, three `ANTHROPIC_FOUNDRY_` names,
    `ANTHROPIC_AWS_API_KEY`, `ANTHROPIC_WORK_SECRET`, `ANTHROPIC_WORK_ID`, `ANTHROPIC_ENVIRONMENT_KEY`,
    `ANTHROPIC_ENVIRONMENT_ID`, `ANTHROPIC_SESSION_ID`, `AWS_REGION`, `AWS_DEFAULT_REGION`, `AWS_BEARER_TOKEN_BEDROCK`,
    `GOOGLE_CLOUD_PROJECT` and `CLOUD_ML_REGION`. Every `ANTHROPIC_` name falls under Q3's refusal; the rest lie off
    the app's path. The capabilities the stop conditions name exist: `AsyncAnthropic` (_client.py:607) takes
    `max_retries`, `open_telemetry` and `http_client` (631-640); `messages.with_raw_response` (messages.py:1658) and
    the async `parse` with `extra_body` (2785, 2806). httpx2 2.16.0 reads proxies through `urllib.request.getproxies()`
    (httpx2/_utils.py:38) only with `trust_env`; httpcore2 2.16.0's `default_ssl_context(_trust_env=False)` reads
    neither `SSL_CERT_FILE` nor `SSL_CERT_DIR` and trusts the OS store through truststore on macOS and Windows,
    OpenSSL's compiled-in paths on Linux (httpcore2/_ssl.py:20-40), which settles that point of `[DOC r20]`'s
    Unverified list.
  - Settings (libtool/settings.py, 355 lines; settings.toml): the required `[provider]` table: `base_url` (https, or
    http on 127.0.0.1 only; an origin with no credentials, path, query or fragment; `PROVIDER_BASE_URL` overrides it),
    `connect_timeout_s` 10 (1–60), `attempt_timeout_s` 450 (60–600), `backoff_min_s` 2 and `backoff_max_s` 4 (0 <
    minimum ≤ maximum ≤ `retry_after_max_s`), `retry_after_max_s` 20 (≤ 60) and `job_margin_s` 30 (0–300), with
    `call_deadline_s` (920) and `job_deadline_s` (950) as derived properties; `[provider.prices]`: `verified` (a TOML
    date), `source` (on https://platform.claude.com/), `us_multiplier` 1.1 (above 1, at most 2), and a row per exact
    model id (`input`, `cache_write`, `cache_read`, `output`, each above 0 and at most 1,000). New names:
    `PROVIDER_BASE_URL`, `PROVIDER_PROXY_URL` (a secret: http or https, a host, credentials allowed; never in
    settings.toml) and `PROVIDER_CA_FILE` (an absolute path to a file whose PEM certificates Python's ssl module loads,
    one at least a CA). Every name starting `ANTHROPIC_`, in any case, in the environment or backend/.env is one
    problem: "<name> in <source>: the key is read only as PROVIDER_API_KEY and names starting ANTHROPIC_ are refused
    (R-11)", the existing message's start kept. `require_provider_key(settings)` raises CONFIG_INVALID
    "PROVIDER_API_KEY: required for calls to Claude; ..." for the factory of round 3.
  - Prices re-read on https://platform.claude.com/docs/en/about-claude/pricing (2026-11-07 05:52 UTC): Sonnet 5.5 $2 /
    $2.50 (5-minute write) / $0.10 / $10 and Opus 5.5 $4 / $5 / $0.20 / $20 per million tokens; `inference_geo: "us"`
    × 1.1. https://platform.claude.com/docs/en/build-with-claude/adaptive-thinking (read 2026-11-07): thinking tokens
    are "billed as output tokens", and `output_tokens` "remains the inclusive, authoritative total used for billing".
  - libtool/provider/pricing.py (49 lines): `cost_micro_usd(prices, model, *, input_tokens, output_tokens,
    cache_creation_input_tokens, cache_read_input_tokens, inference_geo)`: tokens × USD per million tokens is
    micro-dollars; each price read as the Decimal of its repr; the sum rounded half up; a model without a row, a
    geography other than global and us, or a count that is not a whole non-negative int → PricingError.
  - Tests (synthetic; R-10): tests/unit/test_provider_settings.py 61 (AC-2) and tests/unit/test_provider_pricing.py 23
    (AC-6). The CA test holds a synthetic EC test CA made once with openssl, its private key deleted, since the stdlib
    cannot make one. Ten faults seeded in memory (a pytest plugin outside the repository; no file changed) each fail 1
    to 19 tests: no prefix refusal, a case-sensitive prefix, only S-07's three names, the environment names ignored,
    the port not checked, the key never required, float prices, banker's rounding, any geography, the US multiplier
    ignored. pytest: 585 passed (501 before).
  - Test layout: test_settings.py's helper `_load` gains the required `[provider]` table, as S-38's gained `[logging]`;
    with that alone all 501 earlier tests passed again, none edited. The S-10 settings tests live in
    test_provider_settings.py, which imports the helper as test_image_crop.py imports crop_scenes.py, so no test module
    passes 400 lines (R-31): test_settings.py 346, test_provider_settings.py 299.
  - R-12 (reported at the round's end, never a stop): code and config 292, tests 424, docs 259; round 1 975
    lines, in full and counted alike (no V2 port; uv.lock's 169 excluded as a lockfile). The spec planned about 540.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-10 spec: Goal (Q1); Decided: Environment (new, Q3, from
  the Logging item), Settings (Q5), Live check (Q6), D-34 (Q2) and Network (Q4) moved from Open for proposal, Rounds
  (Q1); Open for proposal (the modules only); Stop conditions (the settings helper's `[provider]` table); Touches
  (round 1: test_provider_settings.py, §4.5, §4.6); STATUS added.
- Current-truth updates (item 10): §4.2, §4.3, §4.5, §4.6, §4.10, §4.11, §4.14, §4.15.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.2; §4.3; §4.5; §4.6; §4.10; §4.11; §4.14; §4.15; D-34; §6 row
  S-10; §7 I-42 (closed), I-51 and I-52 (added); §9 S-10 (corrected; STATUS round 1). This file: `[I-42 CLOSED]` and
  this entry.
- Dismissed:
  - dismissed: refusing `DEFER_PYDANTIC_BUILD` and the cloud names (`AWS_*`, `GOOGLE_CLOUD_PROJECT`,
    `CLOUD_ML_REGION`, `APPDATA`) — the first only changes how the SDK builds its own models, never a request; the
    others are read only by clients the app never builds or by credential discovery, which an explicit key skips; Q3's
    rule is the `ANTHROPIC_` prefix.
- Documentation domains: platform.claude.com, pypi.org
- Size at the end: CLAUDE_V3.md 136,511 bytes and 1,211 lines, over the 135 KB limit and the 125 KB budget inside the
  step, which only warns (CLAUDE.md §5 item 12; S-10's spec and STATUS move to HISTORY at the next kickoff); CLAUDE.md 19,977 bytes and 123 lines;
  CLAUDE_V3_HISTORY.md 4,475 lines (I-52).

## [DOC r22] 2026-11-07 — S-10 build, round 2 of 5: owner decisions 1–3; the request contract, the classifier, the host rule

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-10-provider-adapter at c605412 (round 1's commit, pushed),
  equal to its origin branch, clean, docs at r21; `git fetch`: `origin/v3` still f93d075, so no merged step to record
  and nothing to archive; S-10 stays In progress. No new step begins, so item 12 only reports sizes: CLAUDE_V3.md
  136,511 bytes at r21, over the 135 KB limit and the 125 KB budget (allowed inside the step); CLAUDE.md 19,977 bytes;
  this file 4,475 lines.
- Later evidence for round 1: CI green on backend-linux and backend-windows for the round-1 commit on the Draft PR
  (owner, 2026-11-07), appended to the STATUS.
- Owner decisions on the round-1 report (owner, 2026-11-07), in substance:
  - Decision 1 (a): round 1's 975 counted lines accepted; five rounds kept at the revised sizes.
  - Decision 2 (a): PROVIDER_BASE_URL accepts https only for the host api.anthropic.com, and http only on 127.0.0.1
    for the fake provider; anything else is refused at startup, with tests (including look-alike hosts, a userinfo
    part, other ports or schemes). Built in this round.
  - Decision 3 (a): I-52 is resolved in round 4: start CLAUDE_V3_HISTORY_2026Q4.md per HISTORY's own rule and teach the
    doc lint to read both files, with tests. Put it in the spec's round-4 scope and Touches.
- Build round 2 (S-10 STATUS):
  - libtool/provider/types.py (107 lines): `CallRequest` and `ImagePart` (a call as S-11 will state it), `Outcome`,
    `Code` (the fourteen provider and output codes of §4.12 an attempt can end with), `Usage`, `Envelope` and
    `Classification`; no SDK type.
  - libtool/provider/contract.py (98 lines): `build_arguments(call)` gives the keyword arguments for
    `messages.with_raw_response.parse`: `model`, `max_tokens`, `messages` (one user turn: each image a base64 JPEG
    block after its text label, with `transformations: {"oversized_image": "error"}`, and the instruction last),
    `output_format`, `output_config` (`effort`), `thinking` (`type`), `service_tier: "standard_only"` and
    `extra_body: {"inference_geo": "global"}`, and nothing else. It refuses, as ContractError before any call, an
    inexact model id, `max_tokens` outside 1–21,333 (the SDK's non-streaming ceiling, F8), an unknown effort or
    thinking mode, `between_tools` off Sonnet or at effort xhigh or max (F7), a schema that is not a Pydantic model
    class, no image or more than 20 (F4), a blank label or instruction, bytes that are not JPEG, an image over
    10,000,000 base64 bytes (F4) and images over 30,000,000 together (2 MB of the API's 32 MB kept for the rest).
  - libtool/provider/classify.py (220 lines): `read_envelope`, `wants_schema_check`, `classify_response(status,
    headers, body, *, schema_valid, retry_after_max_s)`, `classify_failure(error, *, proxy_configured)` and
    `CANCELLED`, following `[DOC r20]`'s table as accepted (D-34). Choices within it: the timeout_error check comes
    first, then the credit message on any 4xx, then the status; a 3xx, or a body that is not the API's JSON (a
    firewall or portal page included), is unreachable (`not_api`), transient; an image 400 is matched by the word
    "image" in its message until round 5's live check records the API's own (Q6); `retry-after` counts in seconds
    only, a date or a negative or non-finite number being unreadable; the envelope keeps counts of text blocks,
    never their text; a message that needs its schema check raises ClassifierError when classified without it. The
    network kinds come from the whole exception chain (cause and context, cycles ended): any `ssl.SSLError` → `tls`;
    `httpx2.ProxyError` → `proxy`; `socket.gaierror` → `dns`; `httpx2.ConnectTimeout` → `connect_timeout`;
    `httpx2.ConnectError`, a reset or a broken response → `connect`; with a proxy configured, the DNS, connect-timeout
    and connect cases are the proxy's; any other timeout (httpx2's read, write and pool waits and the wall clock's
    `TimeoutError`) → timeout; anything else → None, for the caller to re-raise as a bug.
  - Decision 2 in libtool/settings.py: `API_HOST` and `LOCAL_HOST`; https only to api.anthropic.com on its default port
    (none or 443), http only to 127.0.0.1 on any port; spaces and control characters refused; the message "must be
    https://api.anthropic.com, or http on 127.0.0.1 (a local fake provider)". The three round-1 cases (http to the API,
    localhost, no scheme) stay refused; only their expected message changed in test_provider_settings.py.
  - Tests (synthetic; R-10): tests/unit/test_provider_contract.py 29 (AC-3's unit part: each call shape field by field,
    the banned fields at any depth, 21 refusals, the base64 size bounds), tests/unit/test_provider_classify.py 76
    (AC-4: 51 rows of the table, the envelope, 16 network failures, the transient rule) and 35 more in
    tests/unit/test_provider_settings.py (7 accepted origins; 28 refused, among them a subdomain trick, a hyphen, a digit
    or a Cyrillic letter for a Latin one, a trailing dot, user names and passwords, the API's host as a user name, a
    backslash before the at sign, ports 8443 and 80, http, ftp, wss, https to the loopback, localhost, 127.0.0.2,
    IPv6, a file URL, spaces, a tab and a NUL). Fourteen faults seeded in memory (a pytest plugin outside the
    repository; no file changed) each fail 1 to 72 tests: images downscaled silently, the default service tier, US
    inference, a streaming-sized `max_tokens`, `between_tools` at any effort, any image bytes, the spend cap missed by
    its code, the credit message missed, the spend limits missed, the image 400 missed, any `retry-after` read, the
    chain not walked, any host over https, localhost as the fake. pytest: 725 passed (585 before).
  - Found and fixed before the evidence: a banned-field test of mine that walked into `extra_body`, where
    `inference_geo` belongs (the test's error, not the code's); the Cyrillic test letter written as the character, not
    an escape (ruff's RUF001); mypy's narrowing of values read with `.get()`.
  - R-12 (reported at the round's end, never a stop): code and config 451, tests 629, docs 169; round 2
    1,249 lines, in full and counted alike (no V2 port); the revised plan said about 1,100.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-10 spec: Network (decision 2), Rounds (the revised sizes,
  decision 1; round 2 with decision 2; round 4 with I-52), AC-12 added (I-52, decision 3), Touches (round 2:
  settings.py, settings.toml, test_provider_settings.py; round 4: tools/check_docs.py, its tests,
  CLAUDE_V3_HISTORY_2026Q4.md, CLAUDE.md §0 and §5, the CLAUDE_V3 header); STATUS rounds 1–2, with round 1's CI as
  Later evidence. I-52's next action: S-10 round 4 (decision 3).
- Current-truth updates (item 10): §4.2, §4.3, §4.5, §4.6, §4.12, §4.14.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.2; §4.3; §4.5; §4.6; §4.12; §4.14; §7 I-52; §9 S-10 (corrected;
  STATUS rounds 1–2). This file: this entry.
- Dismissed:
  - dismissed: checking the model id against the price table inside the contract — the adapter (round 3) refuses a
    model without a price before any call, through round 1's pricing, so the contract stays free of settings.
- Size at the end: CLAUDE_V3.md 139,724 bytes and 1,237 lines, over the 135 KB limit and the 125 KB budget inside
  the step, which only warns (CLAUDE.md §5 item 12); CLAUDE.md 19,977 bytes and 123 lines; this file
  4,552 lines (I-52, round 4).

## [DOC r23] 2026-11-07 — S-10 build, round 3 of 5: owner decisions 1–2; the policy, client and adapter; stopped at R-06

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-10-provider-adapter at 44bfd9e (round 2's commit, pushed),
  equal to its origin branch, clean, docs at r22; `git fetch`: `origin/v3` still f93d075, so no merged step to record
  and nothing to archive; S-10 stays In progress. No new step begins, so item 12 only reports sizes: CLAUDE_V3.md
  139,724 bytes at r22, over the 135 KB limit and the 125 KB budget (allowed inside the step); CLAUDE.md 19,977 bytes;
  this file 4,552 lines.
- Later evidence for round 2: CI green on backend-linux and backend-windows for the round-2 commit on the Draft PR
  (owner, 2026-11-07), appended to the STATUS.
- Owner decisions on the round-2 report (owner, 2026-11-07), in substance:
  - Decision 1 (a): round 2's 1,249 counted lines accepted.
  - Decision 2 (a): a body that is not the API's JSON is classified as unreachable whatever its HTTP status (a
    firewall's HTML 403 or 504 means the network, with one retry), never PROVIDER_AUTH or a timeout; the D-34 row and
    §4.6 now say so explicitly. Round 2's classifier already did so (`not_api`); round 3 adds the tests on the wire.
- Stopped at R-06 (the docs and the pinned SDK disagree), so no workaround was chosen:
  - The finding: S-10's Decided list (Request) and §4.5 call `messages.with_raw_response.parse`. In anthropic 2.3.0 the
    GA `AsyncMessagesWithRawResponse` wraps only `create` and `count_tokens` (resources/messages/messages.py:3222-3235);
    only the beta resource wraps `parse` (resources/beta/messages/messages.py:4210, as
    `async_to_raw_response_wrapper(messages.parse)`). Round 1's AC-1 check (`[DOC r21]`) found `with_raw_response`
    (messages.py:1658) and the async `parse` (2785) one by one, not the pair: that check was mine and incomplete. mypy
    reports `"AsyncMessagesWithRawResponse" has no attribute "parse"`, and every test that sends fails on that alone.
  - The options (the owner decides; the round-3 report): (a) the SDK's own `async_to_raw_response_wrapper`
    (anthropic/_response.py:802) around the GA `messages.parse`, as the SDK builds its beta wrapper: about 3 lines in
    client.py, the wire and every test unchanged, at the cost of a private SDK module, held by the exact pin (R-26)
    and these tests; (b) public names only: `messages.with_raw_response.create` with `output_config.format` from the
    public `anthropic.transform_schema`, and the one text block validated against the caller's model as `parse` does:
    contract.py, its tests, client.py and §4.5 change, about 60 lines; (c) the beta resource (beta types; not
    recommended); (d) a dedicated SDK upgrade step first (R-26), if a release wraps the GA `parse`. Recommended: (a).
- Built in round 3, uncommitted (S-10 STATUS):
  - libtool/provider/policy.py (37 lines): `MAX_ATTEMPTS` 2 and `second_attempt_wait(classification, *, attempt,
    elapsed_s, provider, rng)`: None after the second attempt or for a final outcome; otherwise the `retry-after` the
    classifier kept (at most 20 s) or a uniform 2–4 s jitter, and only while the call deadline less the elapsed time
    and the wait still holds a whole attempt timeout.
  - libtool/provider/client.py (142 lines), the one module that imports `anthropic`: `build_client(settings, *,
    transport=None, environ=None)` refuses an ANTHROPIC_ name in the process environment and requires the key, then
    builds `AsyncAnthropic` with the key and base URL, `max_retries=0`, `httpx2.Timeout(450, connect=10)` and
    OpenTelemetry's traces and propagation off, over an `httpx2.AsyncClient` with `trust_env` and redirects off and a
    transport from settings alone (`AsyncHTTPTransport(verify, trust_env=False, proxy, retries=0, socket_options)`:
    the CA file's SSLContext or the OS store, the proxy from PROVIDER_PROXY_URL, TCP keep-alive 60/60/5 where the OS
    has it); `ProviderClient.send(arguments)` gives a plain `Reply` (status, lower-case headers, body JSON, schema
    result, parsed output), an `APIStatusError` as its response, and lets a failure without a response propagate to
    the classifier; the schema check (`parse()` on the raw response) runs only when `wants_schema_check`.
  - libtool/provider/adapter.py (192 lines): `Adapter(settings, client, *, rng, sleep).call(request, *, label)` gives
    `CallResult(outcome, code, parsed, attempts)` with its cost; a model without a price row is refused before any
    attempt; each attempt runs under `asyncio.timeout(attempt_timeout_s)`, the wall clock; a cancelled attempt is
    logged and re-raised; a failure the classifier does not know propagates as a bug. One line per attempt, logger
    `libtool.provider`, event "provider attempt", INFO when ok and WARNING otherwise, with the fields label, attempt,
    model, returned_model, outcome, code, kind, http_status, error_type, error_code, stop_reason, refusal_category,
    request_id, workspace_id, service_tier, inference_geo, the four usage counts, cost_micro_usd, duration_ms and
    retry_after_s, and error_body (the parsed JSON) for a status of 300 or more; S-38's formatter redacts every field
    with the loaded key as a known secret. The production jitter comes from `random.SystemRandom`.
  - libtool/settings.py: `refused_names(names, source)`, Q3's rule in one place, used by `load_settings` and by the
    factory, since the SDK reads os.environ itself.
  - Tests (synthetic; R-10): tests/unit/test_provider_policy.py 14 (AC-5), tests/unit/test_provider_imports.py 2 (AC-9:
    an ast scan of libtool/, evals/, scripts/ and tests/ for every import form, `importlib.import_module` and
    `__import__` included; a synthetic tree with five seeded importers and three look-alikes),
    tests/integration/fake_api.py (the fake on httpx2's MockTransport) and tests/integration/test_provider_adapter.py
    29 (AC-3's wire part, the factory's refusals, the retry count per outcome, `retry-after`, decision 2 on 200, 401,
    403, 500 and 504 pages, two failures, the wall clock, the proxy from settings against two proxies on 127.0.0.1
    with HTTPS_PROXY and ALL_PROXY set to the other, the transport and the synthetic CA, AC-8 at DEBUG).
  - Results: pytest 744 passed and 26 failed, each with the AttributeError above; with the missing wrapper emulated by
    a pytest plugin in the session scratchpad (option (a)'s construction; no repository file changed), 770 passed;
    ruff and format clean; mypy one error (client.py:58, that attribute); `uv lock --check` with backend/.tools/uv
    0.13.5 passed. Under the emulation: two requests for 529, 500, a 504 `timeout_error`, a 429 with `retry-after` 3 s
    (the wait 3.0 s), schema-invalid, empty, a connect error and an HTML 403, each then ok; one request for 401, the
    spend-limit 400, a 429 without `retry-after`, 502, max_tokens and a refusal; 529 then 500 → two requests and
    PROVIDER_SERVER_ERROR; two pages that are not the API's → two requests and PROVIDER_UNREACHABLE (`not_api`). The
    deadlines: attempt 450 s, connect 10 s, call 920 s, job 950 s; a second attempt after 450 s plus a 20 s wait
    still fits (920 − 470 = 450), after 450.5 s it does not; a 0.2 s wall clock ended two hung attempts as
    PROVIDER_TIMEOUT.
  - Deviations: the fake is tests/integration/fake_api.py, not tests/fakes/ (the two test folders are separate import
    roots under pytest and mypy), with the synthetic CA copied from test_provider_settings.py; `refused_names` in
    libtool/settings.py, a step file outside round 3's Touches list. No seeded faults this round; current truth for
    the round-3 modules (§4.2, §4.3, §4.5, §4.11, §4.14) waits for the round's end.
  - R-12 (reported, never a stop): code 388, tests 560, docs 125; round 3 so far 1,073 lines, in full and counted
    alike (no V2 port); the plan said about 1,200.
- Corrected in place (not Done; CLAUDE.md §5 item 7): the S-10 STATUS (round 3 of 5, stopped), with round 2's CI as
  Later evidence.
- Current-truth updates (item 10): §4.6 and D-34's row (decision 2).
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.6; §5 D-34; §9 S-10 (STATUS). This file: this entry.
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 140,393 bytes and 1,241 lines, over the 135 KB limit and the 125 KB budget inside the
  step, which only warns (CLAUDE.md §5 item 12); CLAUDE.md 19,977 bytes and 123 lines; this file 4,637 lines (I-52,
  round 4).

## [DOC r24] 2026-11-07 — S-10 build, round 3 of 5 resumed: owner decisions 1 (b) and 2 (a); public SDK names only

- Kickoff (CLAUDE.md §5 items 0, 9 and 12): branch v3-step-10-provider-adapter at 44bfd9e (round 2's commit, pushed),
  equal to its origin branch; round 3's work uncommitted as `[DOC r23]` left it (mypy one error, 26 tests failing on
  the missing raw `parse`); docs at r23; `git fetch`: `origin/v3` still f93d075, so no merged step to record and nothing
  to archive; S-10 stays In progress. No new step begins, so item 12 only reports sizes: CLAUDE_V3.md 140,393 bytes at
  r23, over the 135 KB limit and the 125 KB budget (allowed inside the step); CLAUDE.md 19,977 bytes; this file 4,637
  lines.
- Owner decisions on the round-3 report (owner, 2026-11-07), in substance:
  - Decision 1 (b), public API only: the client calls `messages.with_raw_response.create`, with `output_config.format`
    built from the public `anthropic.transform_schema`, and validates the parsed body against the schema in our own
    code (pydantic), whose failure feeds the existing schema_invalid outcome. No private SDK module (nothing from
    `anthropic._response` or any other `_`-prefixed module), with a test that fails if one is imported. contract.py,
    its tests, client.py and §4.5 are updated, and the spec's `with_raw_response.parse` wording is corrected in place,
    with the reason.
  - Decision 2 (a): a non-JSON error body logs its status and kind (`not_api`) only, never its text; §4.6 and the spec
    say so.
  - Lesson, from the round-1 SDK check gap (`[DOC r21]` checked `with_raw_response` and `parse` separately, and the
    pair the code needed did not exist, `[DOC r23]`): SDK capabilities the spec relies on are checked in the
    combination the code uses. S-10's stop conditions now say so.
- Round 3 finished (S-10 STATUS "round 3 of 5, In progress", no longer stopped):
  - Decision 1 (b) as built: contract.py's `build_arguments(call, *, json_schema)` gives `create`'s arguments, with
    `output_config` holding the effort and `format: {"type": "json_schema", "schema": json_schema(model)}` and no
    `output_format`; the schema function runs only once every check has passed, so contract.py stays SDK-free (R-24,
    AC-9) and its tests pass a synthetic function. client.py imports only `APIStatusError`, `AsyncAnthropic` and
    `transform_schema`; `output_schema(model)` is `anthropic.transform_schema(model)`; `send(arguments,
    output_format)` calls `messages.with_raw_response.create`, reads the body's JSON and, only when
    `wants_schema_check` allows it, validates the one text block with `output_format.model_validate_json`: a
    ValidationError, text that is not JSON included, gives schema_invalid (transient, one retry). adapter.py passes
    `output_schema` to the contract and the model to the client. `inference_geo` stays in `extra_body`, as the Decided
    list says, though `create` takes it as a parameter (a proposal in the round-3 report).
  - Decision 2 (a) as built: the adapter logs `error_body` only for a status of 300 or more whose body was JSON (the
    client's `body` is None otherwise); a test at DEBUG: a firewall's HTML 403 gives a line with http_status 403, kind
    `not_api` and code PROVIDER_UNREACHABLE, no `error_body`, and the page's text in no line, the SDK's and httpx2's
    included.
  - Tests: tests/unit/test_provider_contract.py 30 (one new: the schema comes from the function given, only after the
    checks); tests/unit/test_provider_imports.py 4 (new: no private SDK use in the tree, and a seeded tree where six
    private uses (from-import, a private module path, a private name, a dynamic import, attribute access on the package
    and on an alias) are found and three public ones (a dunder, the SDK's types, a relative `_response` and the stdlib's
    `_thread`) are not); tests/integration/test_provider_adapter.py 31 (new: an output that is not JSON, then ok;
    decision 2's log line). `[DOC r23]`'s scratch emulation is deleted and served no evidence here.
  - Results on the final code, no emulation: ruff check "All checks passed!", ruff format "63 files already
    formatted", mypy "Success: no issues found in 63 source files"; pytest 775 passed; `uv lock --check`
    (backend/.tools/uv 0.13.5) passed; doc lint PASS. By first answer: two requests for 529, 500, a 504
    `timeout_error`, a 429 with `retry-after` 3 s (the wait 3.0 s), schema-invalid, text that is not JSON, empty, a
    connect error and an HTML 403, each then ok; one request for 401, the spend-limit 400, a 429 without `retry-after`,
    502, max_tokens and a refusal; 529 then 500 → two requests, PROVIDER_SERVER_ERROR; two pages that are not the
    API's → two requests, PROVIDER_UNREACHABLE (`not_api`). Deadlines: connect 10 s, attempt 450 s, `retry-after` up to
    20 s, backoff 2–4 s, call 920 s, job 950 s.
  - R-12 (reported, never a stop): code 435, tests 712, docs 286; round 3 in full 1,433 lines, counted alike (no V2
    port), against the plan's about 1,200.
- Corrected in place (not Done; CLAUDE.md §5 item 7): §4.5's call (decision 1 (b)); the S-10 spec's Request, Reading,
  Logging (decision 2 (a)), Open for proposal (the envelope), AC-9 (the private-module scan), Stop conditions (the
  lesson) and Touches (round 3: tests/integration/ in place of tests/fakes/, settings.py, contract.py and its tests);
  the STATUS. `[DOC r23]`'s clause in D-34's row and §4.6 now cites "decision 2 (a) of `[DOC r23]`", since "decision 2
  (a)" also names r22's host rule and this entry's logging rule.
- D-32 (Accepted, unchanged in substance): its parenthetical `messages.parse` replaced by decision 1 (b)'s call
  (`messages.with_raw_response.create`, the public `transform_schema`, our own validation), recording the owner's
  decision where the row named the old call (flagged in the round-3 report).
- Current-truth updates (item 10): §4.2, §4.3, §4.5, §4.6, §4.11, §4.14; D-32's and D-34's rows.
- IDs changed: CLAUDE.md header. CLAUDE_V3: header; §4.2; §4.3; §4.5; §4.6; §4.11; §4.14; §5 D-32, D-34; §9 S-10
  (corrected; STATUS). This file: this entry. State changes: none (S-10 In progress; D-32 and D-34 Accepted).
- Dismissed: none.
- Size at the end: CLAUDE_V3.md 145,246 bytes and 1,281 lines, over the 135 KB limit and the 125 KB budget inside the
  step, which only warns (CLAUDE.md §5 item 12); CLAUDE.md 19,977 bytes and 123 lines; this file 4,704 lines (I-52,
  round 4).

## [I-52 CLOSED] 2026-11-07 — HISTORY continues in CLAUDE_V3_HISTORY_2026Q4.md

Row at closing:
| I-52 | debt | M | CLAUDE_V3_HISTORY.md reaches its about 5,000 lines around S-10's end (4,475 at the end of r21, about 135 more a round); its rule continues in a file per quarter, which the doc lint (items 1, 2, 4, 5 and 6 read only CLAUDE_V3_HISTORY.md) does not read | S-10 round 4 (decision 3 (a), owner, 2026-11-07): CLAUDE_V3_HISTORY_2026Q4.md started per HISTORY's own rule, and the doc lint reads both files, with its tests (AC-12) | S-10 |

Answer (S-10 round 4, `[DOC r25]`): this is the last entry of this file, which ends here at 4,716 lines, near its
about 5,000; from `[DOC r25]` on, HISTORY continues in CLAUDE_V3_HISTORY_2026Q4.md, by this file's header rule (a
new file per quarter), as decision 3 (a) of `[DOC r22]` set it for S-10 round 4. The doc lint reads this file and
every `CLAUDE_V3_HISTORY_<year>Q<n>.md` after it, oldest first, in items 1, 2, 4, 5, 6 and 7 (tools/check_docs.py;
its tests, backend/tests/unit/test_check_docs_history.py, failed first on the round-3 lint); an ID defined in either
file counts, and each file only grows from its base. Nothing above this entry is changed.
