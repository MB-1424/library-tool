"""
evals/ds_v2/write.py — `write` (CLAUDE_V3 §9 S-12 round 3: AC-10; the ds@v2 method's point 5 of
CLAUDE_V3_HISTORY_2026Q4.md [DOC r41]; Q6 (a) and Q13 (a) of [DOC r42]): ds@v2 from the decided comparison, once:
eval/ds-v2/itemNN/expected.json, each item's reference under field-contract@v2, and eval/manifest.json, through which
alone the eval reads them (evals/dataset.py).

Every composed field is S-11's own composition of the decided units (compose_metadata, compose_abstract; R-18), and
every text is stored as the agreement rule writes it (compare.agreement_form). So field-contract@v2's tatweel rule
([DOC r50]) leaves the references what it leaves the tool's output: none in title, author, supervisors, college and
department but a Hijri marker's in a title, whichever value the owner chose, the units it touched listed by id; the
title's parts, the year, the pages and the keywords as printed. `compose` builds and checks all of it before a file is
opened; `write` opens each file new, the manifest last, so a failure on the way leaves no dataset. ds@v2.1 is composed
the same way from the same file's later decisions, into eval/ds-v2.1/ and only if a value changed (correction.py;
S-14's AC-8).

`compose` refuses, naming units and files only (R-10): an unreadable decision, one that names no unit, a unit whose last
decision is on another comparison, a unit still open; a sample page with an error both drafts share, since the owner
chooses what follows (Q5 (a)); a page corrected before one of its units changed; a photo, draft or ds@v1 reference that
is not the one compared; a dataset already there (a correction is ds@v2.1, never an overwrite); and a value that breaks
field-contract@v2 (`_metadata`, `_pages`).
"""

import hashlib
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from evals.dataset import FIELD_CONTRACT, MANIFEST_KIND, MANIFESTS, REFERENCES, reference_path, sha256_of
from evals.ds_v2 import DRAFTS, SESSIONS, drafts_sha256, index_path, session_dir
from evals.ds_v2.compare import DS_V1, JSON, TITLE_PARTS, agreement_form, load_comparison
from evals.ds_v2.correction import corrects
from evals.ds_v2.decisions import DECISIONS_NAME, Decision, State, drafts_value, read_decisions
from evals.ds_v2.sample import SAMPLE_NAME, Sample, bad_pages_at_most, load_sample, rate_at_most
from evals.references import DS_V2, DS_V2_1
from evals.scoring import page_operand
from libtool.extraction.compose import compose_abstract, compose_metadata, compose_title
from libtool.extraction.flags import Flag, FlagName, holds_two_languages, page_flags
from libtool.extraction.language import deciding_script
from libtool.extraction.settings import ExtractionSettings
from libtool.extraction.tatweel import TATWEEL, strip_tatweel
from libtool.extraction.validators import CleanPage, validate_metadata, validate_page

# The flags that name a break of field-contract@v2 (a label, title or rank in a value; nothing at all); any other is a
# signal for a reviewer and only counted.
BREAKS = frozenset({FlagName.LABEL_LEAK, FlagName.ALL_NULL_METADATA})
CHOICES = ("fable", "opus", "drafts", DS_V1, "typed", "null", "agreed", "confirmed", "corrected")


@dataclass(frozen=True)
class Composed:
    """The dataset as it would be written: each file's bytes by its path below eval/, the manifest last (none with a
    problem, nor for a ds@v2.1 that would change nothing), the problems, and the counts."""

    files: Mapping[str, bytes]
    problems: tuple[str, ...]
    lines: tuple[str, ...]


def compose(local: Path, dataset: Path, extraction: ExtractionSettings, version: str = DS_V2) -> Composed:
    comparison, sha256 = load_comparison(local)
    decisions, unreadable = read_decisions(local / DECISIONS_NAME)
    sample, index = load_sample(local), json.loads(index_path(local).read_text(encoding="utf-8"))
    state = State(comparison, sha256, decisions, sample.pages)
    problems = [f"{DECISIONS_NAME}: {unreadable} lines cannot be read"] if unreadable else []
    problems += _changed_inputs(local, dataset, comparison, sample, index, version)
    problems += _undecided(state, decisions)
    corrected = _corrected(state)
    shared = [unit for unit in corrected if state.units[unit].get("page") in sample.pages]
    problems += [
        f"{unit}: corrected on a sample page, an error both drafts share: the owner's choice" for unit in shared
    ]
    references: dict[str, JSON] = {}
    flags: list[str] = []
    stretched: list[str] = []
    for item in sorted(comparison["photos"]):
        if state.open_units(item):
            continue  # named above; nothing to compose yet
        fields, found, left_out = _metadata(state, item, extraction)
        stretched += left_out
        pages, more = _pages(state, item, fields["language"], extraction)
        references[item] = {"dataset": version, "field_contract": FIELD_CONTRACT, "item": item} | fields | pages
        references[item]["provenance"] = _provenance(state, item)
        problems += [text for text, breaks in (*found, *more) if breaks]
        flags += [text for text, breaks in (*found, *more) if not breaks]
    counts = _counts(state, decisions, corrected=len(corrected) - len(shared))
    result = _sample_result(state, sample, references, len(shared))
    lines = _lines(counts, result, references, flags, stretched)
    corrected_from: JSON = {}
    if version == DS_V2_1 and not problems:
        corrected_from, problems = corrects(local, dataset, state, decisions, references)
        units, items = (corrected_from.get(key, []) for key in ("units", "items"))
        lines += (
            f"against {DS_V2}: units decided otherwise {len(units)}{f' ({", ".join(units)})' if units else ''}; items "
            f"whose reference changes {len(items)}{f' ({", ".join(items)})' if items else ''}",
        )
    if problems or (version == DS_V2_1 and not corrected_from["items"]):
        return Composed({}, tuple(problems), lines)
    files = {reference_path(item, version): _bytes(reference) for item, reference in references.items()}
    photos = {f"{i}/{p['name']}": p["sha256"] for i, entry in sorted(index["items"].items()) for p in entry["photos"]}
    manifest = {
        "kind": MANIFEST_KIND,
        "dataset": version,
        "field_contract": FIELD_CONTRACT,
        **({"corrects": corrected_from} if corrected_from else {}),
        "photos": photos,
        "references": {path: hashlib.sha256(data).hexdigest() for path, data in files.items()},
        "made_from": {
            "instruction_sha256": index["instruction"]["sha256"],
            "drafts": {session: _drafts(local, session, comparison) for session in SESSIONS},
            "ds_v1_references": comparison["ds_v1"],
            "comparison_sha256": sha256,
            "decisions_sha256": sha256_of(local / DECISIONS_NAME),
        },
        "decisions": counts,
        "tatweel_left_out": stretched,
        "sample": result,
    }
    return Composed(files | {MANIFESTS[version]: _bytes(manifest)}, (), lines)


def write(composed: Composed, dataset: Path) -> None:
    """Every file new, in order, the manifest last."""
    for name, data in composed.files.items():
        path = dataset / name
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(data)


def _changed_inputs(
    local: Path, dataset: Path, comparison: JSON, sample: Sample, index: JSON, version: str
) -> list[str]:
    drafts = {session: drafts_sha256(local, session) for session in SESSIONS}
    problems = [
        f"{session}/{DRAFTS}: not the drafts compared: run compare again"
        for session in SESSIONS
        if drafts[session] != comparison["drafts"][session]["sha256"]
    ]
    if sample.drafts != drafts:
        problems.append(f"{SAMPLE_NAME}: drawn for other drafts")
    compared = {f"{item}/expected.json": sha for item, sha in comparison["ds_v1"].items()}
    read = {f"{i}/{photo['name']}": photo["sha256"] for i, entry in index["items"].items() for photo in entry["photos"]}
    for name, sha256 in sorted((compared | read).items()):
        if not (dataset / name).is_file():
            problems.append(f"{name}: missing")
        elif sha256_of(dataset / name) != sha256:
            problems.append(f"{name}: not the file the drafts were compared on")
    there = [name for name in (REFERENCES[version], MANIFESTS[version]) if (dataset / name).exists()]
    return problems + [f"{name}: already there: a correction is ds@v2.1, never an overwrite" for name in there]


def _undecided(state: State, decisions: Sequence[Decision]) -> list[str]:
    """Every reason a unit has no value the owner stands behind; a unit's last decision in the file is the one meant."""
    last = {decision.unit: decision for decision in decisions}
    problems = [f"{unit}: decided, but no unit of this comparison" for unit in sorted(set(last) - set(state.units))]
    for unit in sorted(set(last) & set(state.units)):
        if last[unit].comparison != state.sha256:
            problems.append(f"{unit}: its last decision is on another comparison")
    for found in state.open_units():
        problems.append(f"{found['id']}: {'not read in full' if found['kind'] == 'page' else 'not decided'}")
    for unit, decision in sorted(state.current.items()):
        if decision.choice == "corrected" and (page := state.units[unit]["page"]) not in state.sample:
            if decision.value["basis"] != state.basis(page):  # a sample page is open again instead
                problems.append(f"{unit}: corrected before one of the page's units changed: read it again")
    return problems


def _corrected(state: State) -> list[str]:
    """The units every source agreed on whose value the owner changed, and the pages corrected in a full read."""
    return [
        unit
        for unit, decision in sorted(state.current.items())
        if decision.choice == "corrected"
        or (
            state.units[unit]["agree"]
            and state.units[unit]["kind"] != "page"
            and decision.value != state.units[unit]["value"]
        )
    ]


Finding = tuple[str, bool]  # a unit or page with what was found on it, and whether it breaks the contract


def _metadata(state: State, item: str, extraction: ExtractionSettings) -> tuple[JSON, list[Finding], list[str]]:
    """The item's metadata fields, S-11's compositions of the decided units; what field-contract@v2 (§2) says of them: a
    value §2 would compose differently, another language than §2 derives, two languages in one value, a label, title or
    rank, and a Hijri marker's tatweel both drafts read that the decided value leaves out; and the units where §2's rule
    leaves a tatweel out of the decided value or of what a draft read."""
    units = {u["field"]: u for u in state.comparison["units"] if u["item"] == item and u["kind"] == "metadata"}
    decided = {field: state.value(unit)[1] for field, unit in units.items()}
    title = {part: agreement_form(decided["title"][part], keep_ends=part == "title_separator") for part in TITLE_PARTS}
    plain: JSON = {field: agreement_form(decided[field]) for field in ("author", "year", "college", "department")}
    plain["supervisors"] = [name for name in map(agreement_form, decided["supervisors"]) if name is not None]
    forms = {f"{field}_forms": [plain[field]] if plain[field] else [] for field in ("college", "department")}
    clean = validate_metadata(title | forms | plain | {"date_printed": plain["year"]})
    found = compose_metadata(clean, extraction=extraction)
    fields: JSON = title | {
        "title": found.title,
        "author": found.author,
        "supervisors": list(found.supervisors),
        "year": found.year,
        "college": found.college,
        "department": found.department,
        "language": decided["language"],
    }
    findings = [
        (f"{item}/{name}: §2 composes another value", True)
        for name, value in plain.items()
        if fields[name] != _ruled(name, value)
    ]
    if found.language not in (None, decided["language"]):
        findings.append((f"{item}/language: not the language §2 derives", True))
    for name in ("author", "supervisors", "college", "department"):
        values = fields[name] if name == "supervisors" else [fields[name] or ""]
        if any(holds_two_languages(value, rules=extraction.flags) for value in values):
            findings.append((f"{item}/{name}: two languages in one value", True))
    stretched = []
    for name, unit in units.items():
        value, drafts = _read(name, decided[name]), _read(name, drafts_value(unit)[1])  # None where the drafts differ
        if _drops_tatweel(_ruled(name, value), _ruled(name, drafts)):
            findings.append((f"{item}/{name}: without a Hijri marker's tatweel both drafts read, which §2 keeps", True))
        sources = [value, *(_read(name, option["value"]) for option in unit["options"] if option["id"] in SESSIONS)]
        if any(_tatweels(_ruled(name, source)) < _tatweels(source) for source in sources):
            stretched.append(unit["id"])
    return fields, findings + [_flagged(f"{item}/{flag.field}", flag) for flag in found.flags], stretched


def _pages(state: State, item: str, language: Any, extraction: ExtractionSettings) -> tuple[JSON, list[Finding]]:
    """Every photographed page's reference in name order, and the abstract and keywords S-11 composes from those in the
    template's language."""
    pages: list[JSON] = []
    clean: dict[int, CleanPage] = {}
    findings: list[Finding] = []
    for index, page in enumerate(found for found in state.comparison["pages"] if found["item"] == item):
        read = state.current.get(f"{page['id']}/page")
        source = read.value if read is not None and read.choice == "corrected" else state.page_parts(page["id"])[0]
        parts = {part: agreement_form(source[part]) for part in ("header", "text", "keywords")}
        clean[index] = validate_page(parts | {"page_status": "transcribed" if parts["text"] else "no_text"})
        script = deciding_script(
            parts["text"] or parts["header"] or "", deciding_share=extraction.language_deciding_share
        )
        pages.append({"photo": page["photo"], "index": index, "lang": script} | parts)
        findings += [_flagged(page["id"], flag) for flag in page_flags(index, clean[index], rules=extraction.flags)]
    composed = compose_abstract(clean, language, extraction=extraction)
    abstract = composed.abstract if composed is not None else None
    if pages and abstract is None:
        findings.append((f"{item}/abstract: no page in the template's language", True))
    keywords = composed.keywords if composed is not None else None
    return {"abstract": abstract, "keywords": keywords, "abstract_pages": pages}, findings


def _flagged(where: str, flag: Flag) -> Finding:
    return f"{where}: {flag.name.value}", flag.name in BREAKS


def _read(field: str, value: Any) -> Any:
    """What a source gives the field, its tatweel included: a title composed from its parts, any other value as is."""
    if field != "title" or value is None:
        return value
    return compose_title(value["title_main"], value["title_separator"], value["title_subtitle"])


def _ruled(field: str, value: Any) -> Any:
    """A value as §2's tatweel rule leaves it, its ends trimmed again; the year and the language keep theirs."""
    if isinstance(value, list):
        return [name for name in (_ruled(field, name) for name in value) if name is not None]
    if value is None or field in ("year", "language"):
        return value
    return agreement_form(strip_tatweel(value, keep_hijri_marker=field == "title"))


def _tatweels(value: object) -> int:
    return json.dumps(value, ensure_ascii=False).count(TATWEEL)


def _drops_tatweel(value: object, drafts: object) -> bool:
    """`value` is the drafts' value but for tatweel, and holds less of it; more of it is the owner's own reading."""
    mine, theirs = (json.dumps(found, ensure_ascii=False).replace(TATWEEL, "") for found in (value, drafts))
    return mine == theirs and _tatweels(value) < _tatweels(drafts)


def _provenance(state: State, item: str) -> JSON:
    """Per unit, "agreed", or the owner's choice with its time and, for a bulk acceptance, its rule; a page's own entry
    is there only when the owner read it in full."""
    found: JSON = {}
    for unit in (unit for unit in state.comparison["units"] if unit["item"] == item):
        decision = state.current.get(unit["id"])
        if decision is not None:
            bulk = {"bulk": decision.bulk} if decision.bulk else {}
            found[unit["id"].removeprefix(f"{item}/")] = {"choice": decision.choice, "time": decision.time} | bulk
        elif unit["kind"] != "page":
            found[unit["id"].removeprefix(f"{item}/")] = "agreed"
    return found


def _drafts(local: Path, session: str, comparison: JSON) -> JSON:
    """A session's drafts by SHA-256 and the model or models it names itself as."""
    folder = session_dir(local, session) / DRAFTS
    names = sorted(comparison["drafts"][session]["files"])
    models = sorted({json.loads((folder / name).read_text(encoding="utf-8"))["model"] for name in names})
    return {"models": models, **comparison["drafts"][session]}


def _counts(state: State, decisions: Sequence[Decision], *, corrected: int) -> JSON:
    """The owner's decisions by source; "null" is "not printed", chosen as such."""
    current = list(state.current.values())
    choices = Counter(decision.choice.split(":")[0] for decision in current)
    times = sorted(decision.time for decision in current)
    return {
        "decided_by": "the owner",
        "first": times[0] if times else None,
        "last": times[-1] if times else None,
        "lines": len(decisions),
        "current": len(current),
        "by_choice": {choice: choices[choice] for choice in (*CHOICES, *sorted(set(choices) - set(CHOICES)))},
        "in_bulk": dict(sorted(Counter(decision.bulk for decision in current if decision.bulk).items())),
        "corrected_outside_the_sample": corrected,
    }


def _sample_result(state: State, sample: Sample, references: Mapping[str, JSON], shared: int) -> JSON:
    """The full reads: how much text they cover, the errors both drafts share, and what a clean sample bounds at 95%."""
    pages = {f"{item}/{page['photo']}": page for item, found in references.items() for page in found["abstract_pages"]}
    read = [page for page in sample.pages if page in pages and f"{page}/page" in state.current]
    texts = [page_operand(*(pages[page][part] for part in ("header", "text", "keywords"))) for page in read]
    characters, words = sum(map(len, texts)), sum(len(text.split()) for text in texts)
    result: JSON = {
        "seed": sample.seed,
        "pages": list(sample.pages),
        "read_in_full": len(read),
        "shared_errors": shared,
    }
    result |= {"characters": characters, "words": words}
    if not shared and len(read) == len(sample.pages):
        result["at_most_at_95"] = {
            "pages": bad_pages_at_most(len(state.pages), len(read)),
            "of_pages": len(state.pages),
            "character_rate": round(rate_at_most(characters), 6),
            "word_rate": round(rate_at_most(words), 6),
        }
    return result


def _lines(
    counts: JSON, sample: JSON, references: Mapping[str, JSON], flags: Sequence[str], stretched: Sequence[str]
) -> tuple[str, ...]:
    """The counts as printed: ids and numbers only (R-10)."""
    pages = [page for reference in references.values() for page in reference["abstract_pages"]]
    langs = Counter(str(page["lang"]) for page in pages)
    choices = ", ".join(f"{'not printed' if c == 'null' else c} {n}" for c, n in counts["by_choice"].items())
    rules = ", ".join(f"{rule} {n}" for rule, n in counts["in_bulk"].items()) or "none"
    bound = sample.get("at_most_at_95")
    lines = [
        f"decisions: {counts['lines']} lines, {counts['current']} current: {choices}",
        f"of them in bulk {sum(counts['in_bulk'].values())} ({rules}); agreed values corrected outside the sample "
        f"{counts['corrected_outside_the_sample']}",
        f"sample: {sample['read_in_full']} of {len(sample['pages'])} pages read in full, {sample['characters']:,} "
        f"characters, {sample['words']:,} words, shared errors {sample['shared_errors']}",
        f"references: {len(references)} items composed, {len(pages)} abstract pages (arabic {langs['arabic']}, english "
        f"{langs['english']}), keywords on {sum(1 for r in references.values() if r['keywords'])}",
        f"tatweel left out by {FIELD_CONTRACT}: {len(stretched)}" + (f" ({', '.join(stretched)})" if stretched else ""),
        f"flags that break nothing: {'; '.join(flags) or 'none'}",
    ]
    if bound is not None:
        lines.insert(
            3,
            f"clean, it bounds at 95%: at most {bound['pages']} of {bound['of_pages']} pages with a shared error; were "
            f"errors independent, {100 * bound['character_rate']:.3f}% of characters, "
            f"{100 * bound['word_rate']:.2f}% of words",
        )
    return tuple(lines)


def _bytes(value: JSON) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
