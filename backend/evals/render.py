"""
evals/render.py — S-04's report as Markdown lines (the S-04 spec's Report, Timeout and Crops items), from the
summaries, marks, timeout proposals and scores of evals/report.py and from the photos' facts: numbers, setup names, item
numbers and codes, never an extracted or reference value (R-10). Indicative only: no gate and no model choice (D-31).
"""

from collections.abc import Mapping, Sequence

from evals.report import TIMEOUT_MARGIN_S, ExecutionScore, Summary, TimeoutProposal
from evals.scoring import pooled_accuracy


def render(
    run: Mapping[str, object],
    summaries: Sequence[Summary],
    marks: Mapping[str, Sequence[str]],
    proposals: Sequence[TimeoutProposal],
    photos: Sequence[Mapping[str, object]],
    scores: Sequence[ExecutionScore],
) -> list[str]:
    """The report as Markdown lines: numbers, setup names, item numbers and codes only."""
    spent = _number(run.get("spent_micro_usd")) / 1e6
    lines = [
        f"# S-04 smoke report: {run.get('run_id')}",
        "",
        f"Indicative only (ds@v1 with its defects flagged; D-31: no gate, no model choice). Seed {run.get('seed')}; "
        f"spent ${spent:.4f}; stopped: {run.get('stopped') or 'no'}.",
        "",
        "## Metadata (field_strict@v1, field_lenient@v1 on the scored fields; lenient per field)",
        "",
        "| Setup | Variant | Runs | Field-runs | Strict | Lenient | Critical | Edits | "
        + " | ".join(name for name, _, _ in _first_fields(summaries))
        + " |",
    ]
    lines.append("|" + "---|" * (8 + len(_first_fields(summaries))))
    for s in (s for s in summaries if s.component == "metadata"):
        per_field = " | ".join(f"{lenient}/{runs}" for _, lenient, runs in s.per_field)
        lines.append(
            f"| {s.setup} | {s.variant} | {s.runs} | {s.field_runs} | {_share(s.strict, s.field_runs)} | "
            f"{_share(s.lenient, s.field_runs)} | {s.critical} | {s.edits} | {per_field} |"
        )
    lines += [
        "",
        "## Abstract (abstract_acc@v1 pooled, longest_deletion_run@v1, word_recall@v1; §3.4's catastrophic page-runs)",
        "",
        "| Setup | Runs | Page-runs | Pooled | Lowest | Longest deletion | Word recall | Catastrophic | Edits per "
        "Arabic page | Keywords invented |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s in (s for s in summaries if s.component == "abstract"):
        tags = ", ".join(f"{tag} {count}" for tag, count in s.catastrophic) or "none"
        page_runs = sum(1 for score in scores if score.setup == s.setup and score.pages)
        lines.append(
            f"| {s.setup} | {s.runs} | {page_runs} | {_percent(s.pooled)} | {_percent(s.lowest)} | {s.deletion_run} | "
            f"{_percent(s.recall)} | {s.catastrophic_runs} ({tags}) | {_fixed(s.arabic_edits, 0)} | "
            f"{s.keywords_invented} |"
        )
    lines += _outcomes(summaries, scores)
    lines += ["", "## Marked (beaten on every measure by another setup of its component; the owner decides)", ""]
    lines += [f"- {setup}: beaten by {', '.join(winners)}" for setup, winners in sorted(marks.items())] or ["- none"]
    lines += [
        "",
        f"## Timeout (§4.6: intercept + max_tokens at the slowest speed + {TIMEOUT_MARGIN_S} s†; S-37's spec, Q14 (a))",
        "",
        "| Model | Call | Attempts | Intercept s | Slowest s per token | Proposed s |",
        "|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {p.model} | {p.kind} | {p.attempts} | {p.intercept_s:.1f} | {p.slowest_s_per_token:.5f} | {p.proposed_s} |"
        for p in proposals
    ] or ["| — | — | — | — | — | too few ok attempts |"]
    return lines + _crops(photos, scores)


def _outcomes(summaries: Sequence[Summary], scores: Sequence[ExecutionScore]) -> list[str]:
    lines = [
        "",
        "## Outcomes, latency, speed and cost",
        "",
        "| Setup | Variant | Runs | Repeats | Retried calls | Failures | p50 s | p95 s | Output tokens/s | "
        "Cost per item-run | Tokens in, out, cache write, cache read |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s in summaries:
        failures = ", ".join(f"{code} {count}" for code, count in s.failures) or "none"
        cost = "—" if s.cost_per_run is None else f"${s.cost_per_run / 1e6:.4f}"
        lines.append(
            f"| {s.setup} | {s.variant} | {s.runs} | {s.repeats} | {s.retried_calls} | {failures} | "
            f"{_fixed(s.p50, 1)} | {_fixed(s.p95, 1)} | {_fixed(s.speed, 0)} | {cost} | "
            f"{', '.join(f'{count:,}' for count in s.tokens)} |"
        )
    failed = [s for s in scores if s.outcome != "ok" or s.verdict != "scored"]
    lines += ["", "Failed or not scored item-runs:", ""]
    lines += [
        f"- {s.item} {s.setup} ({s.variant}){' (repeat)' if s.repeated else ''}: {s.code or s.verdict}" for s in failed
    ] or ["- none"]
    return lines


def _crops(photos: Sequence[Mapping[str, object]], scores: Sequence[ExecutionScore]) -> list[str]:
    lines = [
        "",
        "## Crops (the photos as sent, beside each item's scores over every setup; the owner judges)",
        "",
        "| Item | Role | Sides cut | Kept | Sent px | Visual tokens | Item lenient | Item pooled pages |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for photo in photos:
        item = str(photo.get("item"))
        fields = [field for s in scores if s.item == item for field in s.fields if field.scored]
        pages = [page for s in scores if s.item == item for page in s.pages]
        sides = ", ".join(str(side) for side in _list(photo.get("sides_cut"))) or "none"
        size = "x".join(str(edge) for edge in _list(photo.get("sent_px")))
        lines.append(
            f"| {item} | {photo.get('role')} | {sides} | {photo.get('kept_share')} | {size} | "
            f"{photo.get('visual_tokens')} | {_share(sum(f.lenient for f in fields), len(fields))} | "
            f"{_percent(pooled_accuracy(pages))} |"
        )
    return lines


def _first_fields(summaries: Sequence[Summary]) -> tuple[tuple[str, int, int], ...]:
    return next((s.per_field for s in summaries if s.component == "metadata" and s.per_field), ())


def _share(count: int, total: int) -> str:
    return f"{count}/{total} ({100 * count / total:.0f}%)" if total else "—"


def _percent(value: float | None) -> str:
    return "—" if value is None else f"{100 * value:.1f}%"


def _fixed(value: float | None, digits: int) -> str:
    return "—" if value is None else f"{value:.{digits}f}"


def _number(value: object) -> float:
    return float(value) if isinstance(value, int | float) else 0.0


def _list(value: object) -> list[object]:
    return list(value) if isinstance(value, list | tuple) else []
