#!/usr/bin/env python3
"""Doc lint for the V3 doc set: CLAUDE.md, CLAUDE_V3.md, CLAUDE_V3_BUILT.md and CLAUDE_V3_HISTORY.md.

The seven checks are specified in the S-02 spec ("Doc lint"; archived in CLAUDE_V3_HISTORY.md as [S-02 RECORD]), with
item 6 as amended in S-36, item 7's warning line raised to 125 KB in S-07 (owner, 2026-10-29), in S-08 item 5's
bootstrap skip removed (an unreadable base fails, I-45) and item 4 tightened to no Done spec in §9 (owner, 2026-10-30),
in S-09 item 4 extended to the STATUS of each [S-xx RECORD] added since the base (I-47), in S-38 item 7's size
limits made warnings inside a step and failures at a kickoff, on the text it keeps from the base (owner, 2026-11-06;
CLAUDE.md §5 item 12), and in S-10 HISTORY read as CLAUDE_V3_HISTORY.md and its continuations, a file per quarter, by
items 1, 2, 4, 5, 6 and 7 (I-52), an older file frozen once a newer one is at the base (decision 3 (a) of [DOC r26]);
and in S-04 item 7's CLAUDE_V3.md budget and limit raised from 125 KB and 135 KB to 145 KB and 160 KB for a time (Q11
of [DOC r33]); in S-39 (D-35) CLAUDE_V3_BUILT.md, the plan's current truth, read when present by items 1, 2, 5, 6 and
7 (its header and END line, its citations, no definition or record in it, every "CLAUDE_V3_BUILT §N" pointer naming
one of its labels, never gone once at the base, its 40 KB budget and 50 KB limit), item 4 counting every §9 STATUS's
lines whatever its step's state (I-55), and CLAUDE_V3.md's 125 KB and 135 KB restored; the item numbers in the output
match that list.
Standard library only, any python3 >= 3.9. The docs are read from the current directory.

Usage:
  python3 tools/check_docs.py                   base for item 5 = git merge-base HEAD origin/v3
  python3 tools/check_docs.py --base <ref>      base = the docs at a git ref (CI passes the PR base sha)
  python3 tools/check_docs.py --base-dir <dir>  base = the docs in a folder (lint self-tests)

Exit code: 0 = pass (warnings allowed), 1 = at least one failure, 2 = usage error.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

RULES, PLAN, HISTORY = DOCS = ("CLAUDE.md", "CLAUDE_V3.md", "CLAUDE_V3_HISTORY.md")
# The plan's current truth (S-39; D-35), read when present like HISTORY's continuations: S-39's own base predates it,
# and once a base holds it, it never goes (item 5) and the pointers to it need it (item 2).
BUILT = "CLAUDE_V3_BUILT.md"
KB = 1000  # the spec defines KB as 1,000 bytes
# Item 7's budgets (a warning) and limits (a failure on the text a kickoff keeps), in KB: CLAUDE_V3.md's 125 and 135
# restored by S-39 (Q11 of [DOC r33] had raised them for a time), CLAUDE_V3_BUILT.md's 40 and 50 (Q3 (a) of [DOC r40]).
BUDGET_KB = {PLAN: 125, BUILT: 40}
LIMIT_KB = {PLAN: 135, BUILT: 50}
END_LINES = {PLAN: "END OF CLAUDE_V3.md", BUILT: "END OF CLAUDE_V3_BUILT.md"}
# A pointer from a living doc to the built file names one of its labels: a `## §N` heading or an `N.M` opening a line.
POINTER_RE = re.compile(r"CLAUDE_V3_BUILT §([0-9]+(?:\.[0-9]+)?)(?![0-9])")
RECORD_HEADING_RE = re.compile(r"^## \[(DOC r[0-9]+|[RDSI]-[0-9]+(?: RECORD| CLOSED| FINDINGS)?)\]")
# CLAUDE_V3_HISTORY.md's header rule continues HISTORY in a file per quarter once it passes about 5,000 lines (I-52):
# CLAUDE_V3_HISTORY_2026Q4.md, then CLAUDE_V3_HISTORY_2027Q1.md and on. Every such file is HISTORY, read oldest first
# after CLAUDE_V3_HISTORY.md; any other file is not.
CONTINUATION_RE = re.compile(r"^CLAUDE_V3_HISTORY_[0-9]{4}Q[1-4]\.md$")

# An ID is [RDSI]- plus digits, not glued to a preceding letter, digit or hyphen (so OD-20 or VC-01 are not D-20 or
# C-01) and not followed by a digit.
ID_RE = re.compile(r"(?<![A-Za-z0-9-])[RDSI]-[0-9]+(?![0-9])")
REVISION_RE = re.compile(r"^Doc set revision: r([0-9]+)\b")
DOC_ENTRY_RE = re.compile(r"^## \[DOC r([0-9]+)\]")
CLOSED_RE = re.compile(r"^## \[(I-[0-9]+) CLOSED\]")
D_RECORD_RE = re.compile(r"^## \[(D-[0-9]+)\]")
S_RECORD_RE = re.compile(r"^## \[(S-[0-9]+) RECORD\]")
TOMBSTONE = "RETIRED →"

DATE = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
DECISION_STATES = [
    re.compile(rf"^Accepted \((explicit|non-objection|measured), {DATE}(; [^()]+)?\)$"),
    re.compile(r"^Proposed \(decide at S-[0-9]+\)$"),
    re.compile(r"^Superseded \(by D-[0-9]+\)$"),
]
STEP_STATES = [
    re.compile(r"^(Proposed|Planned|In progress|In review|Done)$"),
    re.compile(r"^Blocked \(I-[0-9]+\)$"),
    re.compile(rf"^Dropped \(.+, {DATE}\)$"),
    re.compile(r"^Superseded \(S-[0-9]+\)$"),
]
STEP_TYPES = {"build", "fix", "diagnose", "measure", "docs", "chore", "owner"}
ISSUE_TYPES = {"question", "risk", "bug", "debt"}
ISSUE_SEVERITIES = {"H", "M", "L"}
NEEDS_SPEC = {"Planned", "In progress", "In review", "Done"}

# Item 6 patterns. The bare suffixes pass because a match needs at least one label in front of the suffix.
FORBIDDEN = [
    ("possible API key", re.compile(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}")),
    ("pod or tunnel host", re.compile(
        r"(?i)(?<![A-Za-z0-9.-])(?:[A-Za-z0-9-]+\.)+"
        r"(?:proxy\.runpod\.net|trycloudflare\.com|ngrok\.io|ngrok\.app|ngrok-free\.app|loca\.lt)(?![A-Za-z0-9-])")),
]
API_KEY_RE = re.compile(r"(?i)api_key\s*[=:]\s*([\"'])(.*?)\1")
IP_PORT_RE = re.compile(r"(?<![0-9.])((?:[0-9]{1,3}\.){3}[0-9]{1,3}):[0-9]{1,5}(?![0-9])")
URL_HOST_RE = re.compile(r"https?://([A-Za-z0-9.-]+)")
# The provider API hosts appear in plan text by design (S-36: Anthropic now, OpenAI in the history and frozen specs).
ALWAYS_ALLOWED_HOSTS = {"api.openai.com", "api.anthropic.com"}


class Report:
    """Collects failures and warnings per spec item, so the output names the item that failed."""

    def __init__(self) -> None:
        self.failures: List[Tuple[int, str]] = []
        self.warnings: List[Tuple[int, str]] = []

    def fail(self, item: int, message: str) -> None:
        self.failures.append((item, message))

    def warn(self, item: int, message: str) -> None:
        self.warnings.append((item, message))


# ---------------------------------------------------------------------------------------------------------------------
# Parsing helpers (pure functions over the doc texts; also applied to the base docs for item 5)
# ---------------------------------------------------------------------------------------------------------------------

def outside_code(lines: List[str]) -> List[Tuple[int, str]]:
    """(line number, line) for lines outside ``` fences: templates inside code blocks are not definitions."""
    result, in_code = [], False
    for number, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if not in_code:
            result.append((number, line))
    return result


def sections(plan_lines: List[str]) -> Dict[str, List[Tuple[int, str]]]:
    """Split CLAUDE_V3.md into its `## §N` sections (keys "§5", "§6", ...), outside code blocks."""
    result: Dict[str, List[Tuple[int, str]]] = {}
    current = "preamble"
    for number, line in outside_code(plan_lines):
        if line.startswith("## "):
            match = re.match(r"^## (§[0-9]+)\b", line)
            current = match.group(1) if match else line[3:].strip()
        result.setdefault(current, []).append((number, line))
    return result


def cells(line: str) -> List[str]:
    """Cells of a Markdown table line; an escaped pipe (\\|) stays inside its cell."""
    parts = re.split(r"(?<!\\)\|", line.strip())
    return [part.strip() for part in parts[1:-1]]


def continuations(names: Iterable[str]) -> List[str]:
    """The continuation files among `names`, oldest first (the names sort by year, then quarter)."""
    return sorted(name for name in names if CONTINUATION_RE.match(name))


def history_docs(texts: Dict[str, str]) -> List[str]:
    """HISTORY's files in `texts`: CLAUDE_V3_HISTORY.md, then its continuations, oldest first."""
    return [HISTORY] + continuations(texts)


def all_docs(texts: Dict[str, str]) -> List[str]:
    """The three docs, the built file when present, then HISTORY's continuations."""
    return list(DOCS) + optional_docs(texts)


def optional_docs(names: Iterable[str]) -> List[str]:
    """The docs a set may lack: the built file (S-39 began it), then HISTORY's continuations, oldest first."""
    listed = list(names)
    return ([BUILT] if BUILT in listed else []) + continuations(listed)


def built_labels(text: str) -> Set[str]:
    """What a "CLAUDE_V3_BUILT §N" pointer may name: the built file's `## §N` headings and the `N.M` opening a line."""
    labels: Set[str] = set()
    for _, line in outside_code(text.splitlines()):
        match = re.match(r"^## §([0-9]+)\b", line) or re.match(r"^([0-9]+\.[0-9]+)\b", line)
        if match:
            labels.add(match.group(1))
    return labels


def built_definitions(text: str) -> List[Tuple[int, str]]:
    """(line, what) for each rule line, register row or HISTORY heading in the built file, which may hold none."""
    found: List[Tuple[int, str]] = []
    for number, line in outside_code(text.splitlines()):
        rule = re.match(r"^- (R-[0-9]+) ", line)
        heading = RECORD_HEADING_RE.match(line)
        row_ids = [cell for cell in cells(line)[:2] if re.fullmatch(r"[DSI]-[0-9]+", cell)] if line.startswith("|") else []
        if rule:
            found.append((number, rule.group(1)))
        elif heading:
            found.append((number, f"[{heading.group(1)}]"))
        elif row_ids:
            found.append((number, row_ids[0]))
    return found


class Definitions:
    """Where each ID is defined, which definitions are tombstones, and the register rows themselves."""

    def __init__(self) -> None:
        self.places: Dict[str, List[str]] = {}
        self.tombstones: Set[str] = set()
        self.closed: Set[str] = set()
        self.open_issues: Set[str] = set()
        self.decisions: Dict[str, Tuple[int, List[str]]] = {}
        self.steps: Dict[str, Tuple[int, List[str]]] = {}
        self.issues: Dict[str, Tuple[int, List[str]]] = {}

    def add(self, doc_id: str, place: str, rest: str) -> None:
        self.places.setdefault(doc_id, []).append(place)
        if rest.startswith(TOMBSTONE):
            self.tombstones.add(doc_id)


def parse_definitions(texts: Dict[str, str]) -> Definitions:
    """Apply the definition rules of item 2 to the three docs and HISTORY's continuations."""
    defs = Definitions()
    for number, line in outside_code(texts[RULES].splitlines()):
        match = re.match(r"^- (R-[0-9]+) (.*)$", line)
        if match:
            defs.add(match.group(1), f"{RULES}:{number}", match.group(2))
    plan = sections(texts[PLAN].splitlines())
    for key, kind, column, registry in (("§5", "D", 0, defs.decisions), ("§6", "S", 1, defs.steps),
                                        ("§7", "I", 0, defs.issues)):
        for number, line in plan.get(key, []):
            if not line.startswith("|"):
                continue
            row = cells(line)
            if len(row) > column and re.fullmatch(rf"{kind}-[0-9]+", row[column]):
                doc_id = row[column]
                defs.add(doc_id, f"{PLAN}:{number} ({key})", row[column + 1] if len(row) > column + 1 else "")
                registry[doc_id] = (number, row)
                if kind == "I":
                    defs.open_issues.add(doc_id)
    for doc in history_docs(texts):
        for number, line in outside_code(texts[doc].splitlines()):
            match = CLOSED_RE.match(line)
            if match:
                defs.add(match.group(1), f"{doc}:{number} (closed)", "")
                defs.closed.add(match.group(1))
    return defs


def revision(text: str) -> Optional[int]:
    """N from the first line starting `Doc set revision: rN`, or None."""
    for line in text.splitlines():
        match = REVISION_RE.match(line)
        if match:
            return int(match.group(1))
    return None


def now_step(plan_text: str) -> Optional[str]:
    """The S-nn named as Now on the CLAUDE_V3.md header line, or None."""
    header = next((line for line in plan_text.splitlines() if REVISION_RE.match(line)), "")
    match = re.search(r"Now: (S-[0-9]+)\b", header)
    return match.group(1) if match else None


def kept_size(base: str, text: str) -> Tuple[int, int]:
    """Bytes and lines of `text` that are lines of `base` too, counted with repeats and in any order. A kickoff
    archives and compacts by moving whole blocks out, so what it keeps is what it has not resolved; text that the new
    step adds or rewrites never counts."""
    kept = Counter(base.splitlines(keepends=True)) & Counter(text.splitlines(keepends=True))
    return sum(len(line.encode("utf-8")) * count for line, count in kept.items()), sum(kept.values())


# ---------------------------------------------------------------------------------------------------------------------
# Items 1 to 7
# ---------------------------------------------------------------------------------------------------------------------

def check_revision(texts: Dict[str, str], report: Report) -> None:
    """Item 1: the headers carry the same revision, equal to the newest [DOC rN] entry; each plan file's END line is
    last (the built file's too, when present)."""
    rules_rev, plan_rev = revision(texts[RULES]), revision(texts[PLAN])
    if BUILT in texts:
        built_rev = revision(texts[BUILT])
        if built_rev is None:
            report.fail(1, f"{BUILT} has no line starting 'Doc set revision: rN'")
        elif plan_rev is not None and built_rev != plan_rev:
            report.fail(1, f"header revisions differ: {PLAN} r{plan_rev}, {BUILT} r{built_rev}")
    entries = [int(m.group(1)) for doc in history_docs(texts) for line in texts[doc].splitlines()
               for m in [DOC_ENTRY_RE.match(line)] if m]
    if rules_rev is None or plan_rev is None:
        report.fail(1, "a header has no line starting 'Doc set revision: rN'")
    elif rules_rev != plan_rev:
        report.fail(1, f"header revisions differ: {RULES} r{rules_rev}, {PLAN} r{plan_rev}")
    elif not entries or plan_rev != max(entries):
        report.fail(1, f"header revision r{plan_rev} is not the newest [DOC rN] entry "
                       f"({'r' + str(max(entries)) if entries else 'none'}) in {', '.join(history_docs(texts))}")
    for doc in [PLAN] + ([BUILT] if BUILT in texts else []):
        non_empty = [line for line in texts[doc].splitlines() if line.strip()]
        if not non_empty or non_empty[-1] != END_LINES[doc]:
            report.fail(1, f"the last non-empty line of {doc} is not exactly '{END_LINES[doc]}'")


def check_ids(texts: Dict[str, str], defs: Definitions, report: Report) -> None:
    """Item 2: one definition per ID, no dangling citation, and the records and outlines each register row needs."""
    for doc_id, places in sorted(defs.places.items()):
        if doc_id in defs.closed and doc_id in defs.open_issues:
            report.fail(2, f"{doc_id} is both a §7 row and closed in HISTORY: {', '.join(places)}")
        elif len(places) > 1:
            report.fail(2, f"{doc_id} is defined {len(places)} times: {', '.join(places)}")
    for doc in all_docs(texts):
        seen: Set[str] = set()
        for number, line in enumerate(texts[doc].splitlines(), 1):
            for doc_id in ID_RE.findall(line):
                if doc_id not in defs.places and doc_id not in seen:
                    seen.add(doc_id)
                    report.fail(2, f"{doc_id} is cited but not defined (first at {doc}:{number})")
    if BUILT in texts:
        for number, what in built_definitions(texts[BUILT]):
            report.fail(2, f"{BUILT}:{number} defines or records {what}: definitions and records live only in "
                           f"{RULES}, {PLAN} §5 to §7 and HISTORY")
    labels = built_labels(texts[BUILT]) if BUILT in texts else set()
    for doc in [RULES, PLAN] + ([BUILT] if BUILT in texts else []):  # HISTORY's pointers are history, never re-checked
        named: Set[str] = set()
        for number, line in enumerate(texts[doc].splitlines(), 1):
            for label in POINTER_RE.findall(line):
                if label not in labels and label not in named:
                    named.add(label)
                    report.fail(2, f"CLAUDE_V3_BUILT §{label} names no label of {BUILT} (first at {doc}:{number})")
    history_lines = [line for doc in history_docs(texts) for _, line in outside_code(texts[doc].splitlines())]
    d_records = {m.group(1) for line in history_lines for m in [D_RECORD_RE.match(line)] if m}
    s_records = {m.group(1) for line in history_lines for m in [S_RECORD_RE.match(line)] if m}
    plan = sections(texts[PLAN].splitlines())
    s_specs = {m.group(1) for _, line in plan.get("§9", []) for m in [re.match(r"^### (S-[0-9]+)\b", line)] if m}
    outlines = {m.group(1) for _, line in plan.get("§6", []) for m in [re.match(r"^- (S-[0-9]+):", line)] if m}
    for doc_id in defs.decisions:
        if doc_id not in defs.tombstones and doc_id not in d_records:
            report.fail(2, f"{doc_id} has no '## [{doc_id}]' record in HISTORY")
    for doc_id, (number, row) in defs.steps.items():
        if doc_id in defs.tombstones or len(row) < 6:
            continue
        step_type, state = row[3], row[5]
        has_spec = doc_id in s_specs or doc_id in s_records or (step_type == "owner" and doc_id in outlines)
        if state in NEEDS_SPEC and not has_spec:
            report.fail(2, f"{doc_id} is {state} but has no '### {doc_id}' spec in §9 or '[{doc_id} RECORD]'")
        if state == "Proposed" and doc_id not in outlines:
            report.fail(2, f"{doc_id} is Proposed but has no '- {doc_id}:' outline in §6")


def check_states(texts: Dict[str, str], defs: Definitions, report: Report) -> None:
    """Item 3: register vocabularies, and the header's Now and Next agree with §6."""
    for doc_id, (number, row) in defs.decisions.items():
        if doc_id not in defs.tombstones and not any(p.match(row[1] if len(row) > 1 else "") for p in DECISION_STATES):
            report.fail(3, f"{doc_id} ({PLAN}:{number}) has an unknown decision state: {row[1] if len(row) > 1 else ''!r}")
    for doc_id, (number, row) in defs.steps.items():
        if doc_id in defs.tombstones:
            continue
        if len(row) < 6 or not any(p.match(row[5]) for p in STEP_STATES):
            report.fail(3, f"{doc_id} ({PLAN}:{number}) has an unknown step state: {row[5] if len(row) > 5 else ''!r}")
        elif row[3] not in STEP_TYPES:
            report.fail(3, f"{doc_id} ({PLAN}:{number}) has an unknown step type: {row[3]!r}")
    for doc_id, (number, row) in defs.issues.items():
        if doc_id not in defs.tombstones and (len(row) < 3 or row[1] not in ISSUE_TYPES or row[2] not in ISSUE_SEVERITIES):
            report.fail(3, f"{doc_id} ({PLAN}:{number}) has an unknown issue type or severity")
    header = next((line for line in texts[PLAN].splitlines() if REVISION_RE.match(line)), "")
    now = re.search(r"Now: (S-[0-9]+) \(([^)]*)\)", header)
    nxt = re.search(r"Next: (S-[0-9]+|—)", header)
    if not now or not nxt:
        report.fail(3, f"the {PLAN} header does not name 'Now: S-nn (state)' and 'Next: S-nn'")
        return
    now_id, now_state = now.group(1), now.group(2)
    if now_id not in defs.steps:
        report.fail(3, f"the header's Now {now_id} has no §6 row")
        return
    row = defs.steps[now_id][1]
    if row[5] != now_state:
        report.fail(3, f"the header says {now_id} is {now_state!r}, §6 says {row[5]!r}")
    if row[3] == "owner":
        report.fail(3, f"the header's Now {now_id} is an owner step")
    candidates = sorted((int(r[0]), doc_id) for doc_id, (_, r) in defs.steps.items()
                        if doc_id != now_id and r[0].isdigit() and r[5] in ("Proposed", "Planned") and r[3] != "owner")
    expected = candidates[0][1] if candidates else "—"
    if nxt.group(1) != expected:
        report.fail(3, f"the header's Next is {nxt.group(1)}, §6 gives {expected}")


def status_block(spec_lines: List[str]) -> Optional[List[str]]:
    """Lines from 'STATUS ·' to the next heading, or None when the spec has no STATUS."""
    for index, line in enumerate(spec_lines):
        if line.startswith("STATUS ·"):
            block = []
            for following in spec_lines[index:]:
                if following.startswith("#"):
                    break
                block.append(following)
            return block
    return None


def counted_lines(block: List[str]) -> int:
    """Non-blank STATUS lines, not counting 'Later evidence'/'Correction' lines and their indented continuations."""
    count, skipping = 0, False
    for line in block:
        if not line.strip():
            continue
        if line.startswith(("Later evidence", "Correction")):
            skipping = True
        elif skipping and line[:1].isspace():
            pass
        else:
            skipping = False
            count += 1
    return count


def field_text(block: List[str], label: str) -> Optional[str]:
    """The text of a 'Label:' line plus its indented continuation lines."""
    for index, line in enumerate(block):
        if line.startswith(label):
            parts = [line[len(label):].strip()]
            for following in block[index + 1:]:
                if not following[:1].isspace():
                    break
                parts.append(following.strip())
            return " ".join(parts)
    return None


def record_status_blocks(history: str) -> Dict[str, Optional[List[str]]]:
    """Each `[S-xx RECORD]` in HISTORY with its STATUS block, or None when the record holds no STATUS."""
    records: Dict[str, List[str]] = {}
    current: Optional[str] = None
    for _, line in outside_code(history.splitlines()):
        if line.startswith("## "):
            match = S_RECORD_RE.match(line)
            current = match.group(1) if match else None
            if current:
                records[current] = []
        elif current:
            records[current].append(line)
    return {doc_id: status_block(lines) for doc_id, lines in records.items()}


def history_records(texts: Dict[str, str]) -> Dict[str, Optional[List[str]]]:
    """`record_status_blocks` over each of HISTORY's files: a record never runs on into the next file."""
    records: Dict[str, Optional[List[str]]] = {}
    for doc in history_docs(texts):
        records.update(record_status_blocks(texts[doc]))
    return records


def check_status_block(label: str, block: Optional[List[str]], report: Report) -> None:
    """A STATUS of a Done step: a filled Merged line, a Not verified line and at most 15 counted lines."""
    if block is None:
        report.fail(4, f"{label} is Done but has no STATUS")
        return
    merged, result = field_text(block, "Merged:"), field_text(block, "Result:")
    if merged is None or not merged or merged.startswith("—"):
        report.fail(4, f"{label} STATUS: the Merged: value is missing or starts with '—'")
    if field_text(block, "Not verified:") is None:
        report.fail(4, f"{label} STATUS has no 'Not verified:' line")
    for field, value in (("Merged:", merged), ("Result:", result)):
        if value and re.search(r"(?i)pending merge|not started", value):
            report.fail(4, f"{label} STATUS: its {field} line says 'pending merge' or 'not started'")
    if counted_lines(block) > 15:
        report.fail(4, f"{label} STATUS has {counted_lines(block)} counted lines (maximum 15)")


def check_status(texts: Dict[str, str], defs: Definitions, report: Report,
                 base_texts: Optional[Dict[str, str]]) -> None:
    """Item 4: §9 holds no Done spec, since CLAUDE.md §5 item 9 archives it at the kickoff that sets the step Done
    (owner, 2026-10-30); a Done spec found there, and the STATUS of each `[S-xx RECORD]` added since the base (I-47),
    is checked for a complete, short STATUS, and every other §9 STATUS for its 15 counted lines (I-55). Records already
    at the base are not checked again; without a readable base (item 5 fails) no record counts as new."""
    plan_lines = texts[PLAN].splitlines()
    plan = sections(plan_lines)
    numbers = [number for number, _ in plan.get("§9", [])]
    specs: Dict[str, List[str]] = {}
    current = None
    for number in numbers:
        line = plan_lines[number - 1]
        match = re.match(r"^### (S-[0-9]+)\b", line)
        if match:
            current = match.group(1)
            specs[current] = []
        elif current:
            specs[current].append(line)
    done = [doc_id for doc_id in specs if doc_id in defs.steps and defs.steps[doc_id][1][5] == "Done"]
    if done:
        report.fail(4, f"§9 holds the Done spec of {', '.join(done)}; archive it at the kickoff (CLAUDE.md §5 item 9)")
    for doc_id in done:
        check_status_block(doc_id, status_block(specs[doc_id]), report)
    for doc_id, lines in specs.items():
        # I-55 (S-39): a STATUS is counted in the round that writes it, not first at the kickoff that archives it.
        block = status_block(lines)
        if doc_id not in done and block is not None and counted_lines(block) > 15:
            report.fail(4, f"{doc_id} STATUS has {counted_lines(block)} counted lines (maximum 15)")
    if base_texts is not None:
        at_base = history_records(base_texts)
        for doc_id, block in history_records(texts).items():
            if doc_id not in at_base:
                check_status_block(f"[{doc_id} RECORD]", block, report)


def load_base(args: argparse.Namespace, report: Report) -> Optional[Dict[str, str]]:
    """The base docs for item 5 (the three, the built file and HISTORY's continuations there), or None after failing
    item 5 when the base ref or any base doc is unreadable. The built file or a continuation missing at the base is new
    since then, never unreadable; one the base lists must read.

    Every base on the v3 line holds the doc set (S-02 on), so a doc that cannot be read means a wrong base or a broken
    checkout, such as a blobless clone that cannot fetch the blob (I-45); it fails, never counts as absent (S-08).
    """
    hint = "pass --base <ref> or --base-dir <folder>"
    if args.base_dir:
        folder = Path(args.base_dir)
        missing = [doc for doc in DOCS if not (folder / doc).is_file()]
        if missing:
            report.fail(5, f"cannot read the base: {', '.join(missing)} missing in {folder}; {hint}")
            return None
        names = list(DOCS) + optional_docs(path.name for path in folder.iterdir())
        return {doc: (folder / doc).read_text(encoding="utf-8") for doc in names}
    ref = args.base
    try:
        if ref is None:
            ref = subprocess.run(["git", "merge-base", "HEAD", "origin/v3"], check=True, capture_output=True,
                                 encoding="utf-8").stdout.strip()
        if subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
                          capture_output=True).returncode != 0:
            report.fail(5, f"cannot read the base ref {ref}: it does not resolve to a commit; {hint}")
            return None
        listed = subprocess.run(["git", "ls-tree", "--name-only", ref, "."], capture_output=True)
        if listed.returncode != 0:
            report.fail(5, f"cannot list the base at {ref}; {hint}")
            return None
        base: Dict[str, str] = {}
        unreadable: List[str] = []
        for doc in list(DOCS) + optional_docs(listed.stdout.decode("utf-8").splitlines()):
            shown = subprocess.run(["git", "show", f"{ref}:./{doc}"], capture_output=True)
            if shown.returncode == 0:
                base[doc] = shown.stdout.decode("utf-8")
            else:
                reason = shown.stderr.decode("utf-8", "replace").strip().splitlines()
                unreadable.append(f"{doc} ({reason[0] if reason else 'git show failed'})")
        if unreadable:
            report.fail(5, f"cannot read the base at {ref}: {'; '.join(unreadable)}; {hint}")
            return None
        return base
    except (OSError, subprocess.CalledProcessError) as error:
        report.fail(5, f"cannot read the base ({error}); {hint}")
        return None


def check_base(texts: Dict[str, str], defs: Definitions, base_texts: Optional[Dict[str, str]],
               report: Report) -> None:
    """Item 5: each of HISTORY's files only grows from its base (a continuation new since the base grows from nothing,
    one at the base never goes) and one with a newer file at the base never changes, no defined ID disappears, and any
    doc change raises the revision."""
    if base_texts is None:
        return
    if revision(base_texts[RULES]) is None:
        report.fail(5, f"the base {RULES} has no line starting 'Doc set revision: rN'")
        return
    at_base = history_docs(base_texts)
    for older, newer in zip(at_base, at_base[1:]):
        # Decision 3 (a) of [DOC r26]: new entries go to the newest file, so an older one is finished. The base's newest
        # file may still take a last entry in the change that starts the next one, which is not at the base yet.
        if older in texts and texts[older] != base_texts[older]:
            report.fail(5, f"{older} is frozen: {newer}, a newer HISTORY file, is at the base, so it never changes")
    if BUILT in base_texts and BUILT not in texts:
        report.fail(5, f"{BUILT} is at the base but missing: once there, it never goes")
    for doc in at_base:
        if doc not in texts:
            report.fail(5, f"{doc} is at the base but missing: HISTORY's files only grow")
            continue
        old, new = base_texts[doc].encode("utf-8"), texts[doc].encode("utf-8")
        if not new.startswith(old):
            first = next((n for n, (a, b) in enumerate(zip(base_texts[doc].splitlines(), texts[doc].splitlines()), 1)
                          if a != b), min(len(base_texts[doc].splitlines()), len(texts[doc].splitlines())) + 1)
            report.fail(5, f"{doc} is not append-only: the base is not a prefix (first difference at line {first})")
    for doc_id in sorted(set(parse_definitions(base_texts).places) - set(defs.places)):
        report.fail(5, f"{doc_id} is defined at the base but no longer defined")
    if any(base_texts.get(doc) != texts.get(doc) for doc in set(all_docs(base_texts)) | set(all_docs(texts))):
        old_rev, new_rev = revision(base_texts[PLAN]) or 0, revision(texts[PLAN]) or 0
        if new_rev <= old_rev:
            report.fail(5, f"the docs changed but the revision did not go up (base r{old_rev}, now r{new_rev})")


def documentation_domains(history: str) -> Tuple[Set[str], List[str], List[str]]:
    """Hosts on the 'Documentation domains' lines of every [DOC rN] entry (S-36: a later session adds hosts in its own
    entry, since HISTORY is append-only), the entries searched and the entries that carry such a line."""
    hosts: Set[str] = set()
    searched: List[str] = []
    with_line: List[str] = []
    current: Optional[str] = None
    for line in history.splitlines():
        if line.startswith("## "):
            match = DOC_ENTRY_RE.match(line)
            current = f"r{match.group(1)}" if match else None
            if current:
                searched.append(current)
        elif current and line.startswith("- Documentation domains:"):
            hosts |= {host.strip().lower() for host in line.split(":", 1)[1].split(",") if host.strip()}
            with_line.append(current)
    return hosts, searched, with_line


def check_patterns(texts: Dict[str, str], report: Report) -> None:
    """Item 6: secrets, pod or tunnel hosts and non-loopback IP:port fail; unknown URL hosts warn."""
    listed: Set[str] = set()
    searched: List[str] = []
    with_line: List[str] = []
    for doc in history_docs(texts):
        hosts, entries, lined = documentation_domains(texts[doc])
        listed, searched, with_line = listed | hosts, searched + entries, with_line + lined
    allowed = listed | ALWAYS_ALLOWED_HOSTS
    if not with_line:
        report.warn(6, f"no 'Documentation domains' line found in any [DOC rN] entry of "
                       f"{', '.join(history_docs(texts))} (searched: {', '.join(searched) or 'none'})")
    for doc in all_docs(texts):
        for number, line in enumerate(texts[doc].splitlines(), 1):
            where = f"{doc}:{number}"
            for label, pattern in FORBIDDEN:
                if pattern.search(line):
                    report.fail(6, f"{label} at {where}")
            for match in API_KEY_RE.finditer(line):
                if not match.group(2).startswith("<"):
                    report.fail(6, f"api_key set to a quoted value at {where}")
            for match in IP_PORT_RE.finditer(line):
                if match.group(1) != "127.0.0.1":
                    report.fail(6, f"IP address with a port at {where}")
            for host in URL_HOST_RE.findall(line):
                if host.lower().rstrip(".") not in allowed:
                    report.warn(6, f"URL host outside the documentation domains: {host} at {where}")


def over_limits(doc: str, size: Tuple[int, int]) -> List[str]:
    """Item 7's size limits that a doc of `size` (bytes, lines) passes, each as '<size> (limit <limit>)'."""
    size_bytes, lines = size
    over = []
    if doc == RULES and lines > 200:
        over.append(f"{lines} lines (limit 200)")
    if doc == RULES and size_bytes > 20 * KB:
        over.append(f"{size_bytes:,} bytes (limit 20 KB = 20,000 bytes)")
    if doc in LIMIT_KB and size_bytes > LIMIT_KB[doc] * KB:
        over.append(f"{size_bytes:,} bytes (limit {LIMIT_KB[doc]} KB)")
    return over


def check_budgets(texts: Dict[str, str], report: Report, base_texts: Optional[Dict[str, str]]) -> None:
    """Item 7: size limits, the plan files' budgets and the 220-character limit outside tables and code.

    The owner's size rule (2026-11-06; CLAUDE.md §5 item 12): inside a step a doc may pass its limits in any round and
    the lint only warns; before the next step begins its kickoff resolves the size. A kickoff shows as a header Now step
    that differs from the base's (CI's base is the previous step's end, so a step's PR always holds its kickoff); it
    fails when the text the docs keep from the base still passes a limit, while the new step's own text only warns.
    Without a readable base (item 5 fails) a step cannot be told from a kickoff, and the limits apply to the docs."""
    now = now_step(texts[PLAN])
    kickoff = base_texts is not None and now != now_step(base_texts[PLAN])
    for doc in [RULES, PLAN] + ([BUILT] if BUILT in texts else []):
        size = (len(texts[doc].encode("utf-8")), len(texts[doc].splitlines()))
        if base_texts is None:
            for limit in over_limits(doc, size):
                report.fail(7, f"{doc} is {limit}, with no base to tell a step from a kickoff")
            continue
        kept = over_limits(doc, kept_size(base_texts.get(doc, ""), texts[doc])) if kickoff else []
        for limit in kept:
            report.fail(7, f"{doc} keeps {limit} from the base: the kickoff of {now or 'the new step'} must resolve "
                           f"it (archive, CLAUDE.md §5 item 9; compact, item 12)")
        if not kept:
            for limit in over_limits(doc, size):
                report.warn(7, f"{doc} is {limit}: allowed inside a step; the next kickoff resolves it "
                               f"(CLAUDE.md §5 item 12)")
    for doc, budget in BUDGET_KB.items():
        doc_bytes = len(texts[doc].encode("utf-8")) if doc in texts else 0
        if budget * KB < doc_bytes <= LIMIT_KB[doc] * KB:
            report.warn(7, f"{doc} is {doc_bytes:,} bytes (over the {budget} KB budget: compact at the next kickoff, "
                           f"CLAUDE.md §5 item 12)")
    for doc in [PLAN] + ([BUILT] if BUILT in texts else []) + history_docs(texts):
        for number, line in outside_code(texts[doc].splitlines()):
            if not line.lstrip().startswith("|") and len(line) > 220:
                report.fail(7, f"{doc}:{number} has {len(line)} characters (maximum 220 outside tables and code)")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Lint the V3 doc set in the current directory.")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--base", help="git ref whose docs are the base for item 5 (default: merge-base with origin/v3)")
    group.add_argument("--base-dir", help="folder whose docs are the base for item 5")
    args = parser.parse_args(argv)
    report = Report()

    # Item 1 first: without the three files nothing else can be checked.
    missing = [doc for doc in DOCS if not Path(doc).is_file()]
    if missing:
        print(f"FAIL [item 1] missing in {Path.cwd()}: {', '.join(missing)}")
        return 1
    names = list(DOCS) + optional_docs(path.name for path in Path().iterdir())
    texts = {doc: Path(doc).read_text(encoding="utf-8") for doc in names}
    defs = parse_definitions(texts)
    # Read once: item 4 compares the records with the base's, and item 5 compares the whole docs.
    base_texts = load_base(args, report)
    check_revision(texts, report)
    check_ids(texts, defs, report)
    check_states(texts, defs, report)
    check_status(texts, defs, report, base_texts)
    check_base(texts, defs, base_texts, report)
    check_patterns(texts, report)
    check_budgets(texts, report, base_texts)

    for item, message in report.warnings:
        print(f"WARN [item {item}] {message}")
    for item, message in report.failures:
        print(f"FAIL [item {item}] {message}")
    failed_items = sorted({item for item, _ in report.failures})
    print(f"r{revision(texts[PLAN])} · {len(defs.places)} IDs defined · {len(report.failures)} failures"
          f"{' in items ' + ', '.join(map(str, failed_items)) if failed_items else ''} · {len(report.warnings)} warnings"
          f" → {'FAIL' if report.failures else 'PASS'}")
    return 1 if report.failures else 0


if __name__ == "__main__":
    sys.exit(main())
