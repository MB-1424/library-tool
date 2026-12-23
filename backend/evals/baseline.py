"""
evals/baseline.py — V2 on ds@v2's ruler (CLAUDE_V3 §3.3; the S-12 spec's Harness item and pre-registration: AC-13), in
backend/ (with `--dataset ds@v2.1` on that version's):

  .venv/bin/python -X warn_default_encoding -m evals.baseline --step S-14

V2's committed outputs, eval/itemNN/actual/ocr.json (July 2026, one run: qwen3-vl:32b for the metadata, PP-OCRv5 for
the abstracts), are read, never written and never run again. V2 joined an item's abstract pages with one blank line in
its own order, abstract1, abstract2, abstractEN (`[S-05 FINDINGS]` VC-35), so an output splits back into its pages; an
item that splits into another number of parts is refused by name. Each page is scored whole against its own photo's
reference (Q7 (a) of [DOC r42]) and each value as V2 stored it, the reference side never applied to an output (Q8 (a)):

- B_abs, pooled over every page with a V2 output, and B_abs_ar over the Arabic ones of them;
- B_meta, field_lenient over the items whose V2 metadata is not all null, on the six fields a librarian types; the
  language, which V3 derives, is reported apart, and V2 has no keywords.

What has no output is named. Numbers, item numbers and photo names only, in a new folder, <step>-v2-baseline-<UTC
time> (R-10): run.json, scores.json, report.md. No gate and no comparison is made here (S-15).
"""

import argparse
import dataclasses
import hashlib
import json
import re
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from evals.dataset import DatasetError, load_dataset
from evals.records import Guard
from evals.references import DS_V2, DS_V2_1, METADATA_FIELDS, Reference
from evals.render import percent, share
from evals.run import BACKEND, REPO
from evals.runner import ALL_ITEMS
from evals.scoring import (
    METADATA_BURDEN,
    METRICS,
    FieldScore,
    PageScore,
    page_operand,
    pooled_accuracy,
    score_field,
    score_page,
)
from libtool.extraction.settings import ExtractionSettings
from libtool.settings import load_settings

V2_NAMES = {"supervisors": "supervisor"}  # V2's one text; every other field has V3's name


class SplitError(ValueError):
    """An output that does not split into as many parts as the item has abstract photos."""


@dataclass(frozen=True)
class V2Page:
    item: str
    photo: str
    lang: str | None
    score: PageScore


@dataclass(frozen=True)
class V2Field:
    item: str
    score: FieldScore


@dataclass(frozen=True)
class Baseline:
    """V2's scored pages and fields, and what is not among them, each with its reason."""

    pages: tuple[V2Page, ...]
    fields: tuple[V2Field, ...]
    left_out: tuple[str, ...]

    def abstract(self, lang: str | None = None) -> list[PageScore]:
        return [page.score for page in self.pages if lang is None or page.lang == lang]

    def metadata(self, field: str | None = None) -> list[FieldScore]:
        """The pooled fields, or one field's scores (the language's too)."""
        return [f.score for f in self.fields if (f.score.scored if field is None else f.score.field == field)]


def split_pages(abstract: str, photos: Sequence[str]) -> list[str]:
    parts = abstract.split("\n\n")
    if len(parts) != len(photos):
        raise SplitError(f"{len(parts)} parts for {len(photos)} abstract photos")
    return parts


def score_v2(outputs: Mapping[str, Any], references: Mapping[str, Reference], *, deciding_share: float) -> Baseline:
    """Each item's stored output (`actual/ocr.json` as read) against its reference."""
    pages: list[V2Page] = []
    fields: list[V2Field] = []
    left_out: list[str] = []
    for item, reference in references.items():
        result = outputs[item]["result"]
        if result is None:
            left_out.append(f"{item}: no V2 output, neither metadata nor {len(reference.pages)} abstract page(s)")
            continue
        values = {name: result[V2_NAMES.get(name, name)] for name in METADATA_FIELDS}
        if any(values[name] for name in METADATA_BURDEN):  # the language alone is no metadata: V2 guessed it
            fields += [
                V2Field(item, score_field(name, reference.fields[name], value, scored=reference.scores(name)))
                for name, value in values.items()
            ]
        else:
            left_out.append(f"{item}: V2's metadata is all null")
        if not reference.pages:
            continue
        try:
            parts = split_pages(result["abstract"] or "", [page.photo for page in reference.pages])
        except SplitError as error:
            left_out.append(f"{item}: refused, {error}")
            continue
        for page, part in zip(reference.pages, parts, strict=True):
            whole = page_operand(page.header, page.text, page.keywords)
            score = score_page(whole, part, looped=False, deciding_share=deciding_share)
            pages.append(V2Page(item, page.photo, page.lang, score))
    return Baseline(tuple(pages), tuple(fields), tuple(left_out))


def report(found: Baseline, run_id: str, step: str, dataset: str = DS_V2) -> list[str]:
    everything, arabic = found.abstract(), found.abstract("arabic")
    pooled = found.metadata()
    items = len({field.item for field in found.fields})
    lines = [
        f"# {step} V2 baseline: {run_id}",
        "",
        f"V2's committed outputs (July 2026, one run) on {dataset}, no call made; {METRICS['abstract_acc']} on whole "
        f"pages, {METRICS['field_lenient']} and {METRICS['field_strict']} on the values as stored. S-15 sets the bars.",
        "",
        f"- B_abs: {percent(pooled_accuracy(everything))} pooled over {len(everything)} pages",
        f"- B_abs_ar: {percent(pooled_accuracy(arabic))} pooled over {len(arabic)} Arabic pages",
        f"- B_meta: {share(sum(f.lenient for f in pooled), len(pooled))} lenient over {items} items; strict "
        f"{share(sum(f.strict for f in pooled), len(pooled))}",
        "",
        "| Field | Lenient | Strict |",
        "|---|---|---|",
    ]
    for name in METADATA_FIELDS:
        scores = found.metadata(name)
        apart = " (apart)" if scores and not scores[0].scored else ""
        lenient, strict = sum(score.lenient for score in scores), sum(score.strict for score in scores)
        lines.append(f"| {name}{apart} | {share(lenient, len(scores))} | {share(strict, len(scores))} |")
    lines += [
        "",
        "| Item | Photo | Language | Accuracy | Edits | Characters | Longest deletion | Word recall | Checks |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for page in found.pages:
        s = page.score
        lines.append(
            f"| {page.item} | {page.photo} | {page.lang or '—'} | {percent(s.accuracy)} | {s.edits} | "
            f"{s.reference_chars} | {s.deletion_run} | {percent(s.word_recall)} | "
            f"{', '.join(s.catastrophic) or 'none'} |"
        )
    return [*lines, "", "Left out:", "", *([f"- {reason}" for reason in found.left_out] or ["- none"])]


def baseline(
    root: Path,
    runs: Path,
    extraction: ExtractionSettings,
    *,
    step: str = "S-12",
    dataset: str = DS_V2,
    items: Sequence[str] = ALL_ITEMS,
    emit: Callable[[str], None] = print,
) -> Path:
    """The new folder; raises DatasetError before it exists."""
    loaded = load_dataset(root, dataset, items)
    stored = {item: (root / item / "actual" / "ocr.json").read_bytes() for item in items}
    outputs = {item: json.loads(data.decode("utf-8")) for item, data in stored.items()}
    found = score_v2(outputs, loaded.references, deciding_share=extraction.language_deciding_share)
    started = datetime.now(UTC)
    run_id = f"{step.lower().replace('-', '')}-v2-baseline-{started:%Y%m%dT%H%M%SZ}"
    facts = {
        "run_id": run_id,
        "step": step,
        "plan_kind": "v2-baseline",
        "dataset": dataset,
        "metrics": {name: METRICS[name] for name in METRICS if name != "edit_burden"},
        "started_utc": started.isoformat(),
        "outputs_sha256": {item: hashlib.sha256(data).hexdigest() for item, data in stored.items()},
        "v2": sorted({f"{output['model_name']}, {output['saved_at'][:10]}" for output in outputs.values()}),
        "references": {item: reference.sha256 for item, reference in loaded.references.items()},
        "left_out": found.left_out,
    }
    guard = Guard("", emit)  # no key is loaded here; the search for anything shaped like one stays (R-11)
    folder = runs / run_id
    folder.mkdir()
    lines = report(found, run_id, step, dataset)
    guard.write(folder / "run.json", json.dumps(facts, ensure_ascii=False, indent=1) + "\n")
    guard.write(folder / "scores.json", json.dumps(dataclasses.asdict(found), indent=1) + "\n")
    guard.write(folder / "report.md", "\n".join(lines) + "\n")
    for line in lines:
        guard.line(line)
    return folder


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m evals.baseline", description="Score V2's outputs on ds@v2.")
    parser.add_argument("--step", default="S-12", help="the step the new run's id names")
    parser.add_argument("--dataset", choices=(DS_V2, DS_V2_1), default=DS_V2)
    args = parser.parse_args(argv)
    if not re.fullmatch(r"S-\d{2}", args.step):
        parser.error("--step is a step such as S-14")
    extraction = load_settings(BACKEND / "settings.toml", None, {}).extraction  # the committed file alone (R-11)
    try:
        baseline(REPO / "eval", REPO / "eval" / "runs", extraction, step=args.step, dataset=args.dataset)
    except DatasetError as error:
        print(f"baseline: refused: {error}; nothing written")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
