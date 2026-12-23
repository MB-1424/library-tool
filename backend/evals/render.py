"""
evals/render.py — the report as Markdown lines (the S-04 spec's Report, Timeout and Crops items; the S-37 spec's Report
item), from the summaries, marks, timeout proposals and scores of evals/report.py, S-37's statistics (evals/stats.py),
the verdict on a prompt's rule (evals/ab.py) and the photos' facts: numbers, setup names, item numbers, kinds and codes,
never an extracted or reference value (R-10). Indicative only: no gate and no model choice (D-31).
"""

from collections.abc import Mapping, Sequence

from evals.ab import LENIENT_ONLY, MOST_LOST, Trial
from evals.references import DS_V1
from evals.report import TIMEOUT_MARGIN_S, ExecutionScore, Summary, TimeoutProposal
from evals.scoring import METRICS, pooled_accuracy
from evals.stats import Margin, Stats, setup_burdens


def render(
    run: Mapping[str, object],
    summaries: Sequence[Summary],
    marks: Mapping[str, Sequence[str]],
    proposals: Sequence[TimeoutProposal],
    photos: Sequence[Mapping[str, object]],
    scores: Sequence[ExecutionScore],
    stats: Stats | None = None,
    trial: Trial | None = None,
) -> list[str]:
    """The report as Markdown lines: numbers, setup names, item numbers, kinds and codes only; with `stats` (a plan of
    several runs) the runs, stability, margins, ties, cover comparison, thinking and reference defects too, and with a
    `trial` its verdict first."""
    spent = _number(run.get("spent_micro_usd")) / 1e6
    dataset = str(run.get("dataset") or DS_V1)
    burden = "ds@v1 edit burden" if dataset == DS_V1 else METRICS["edit_burden"]
    lines = [
        f"# {run.get('step') or 'S-04'} {run.get('plan_kind') or 'smoke'} report: {run.get('run_id')}",
        "",
        f"Indicative only ({dataset}{' with its defects flagged' if dataset == DS_V1 else ''}; D-31: no gate, no model "
        f"choice). Seed {run.get('seed')}; spent ${spent:.4f}; stopped: {run.get('stopped') or 'no'}.",
        *([f"Rescored without a call from the stored run {run['source_run']}."] if run.get("source_run") else []),
        *_parts(run),
        *(_trial(trial) if trial is not None else []),
        "",
        f"## Metadata ({METRICS['field_strict']}, {METRICS['field_lenient']} on the scored fields; lenient per field)",
        "",
        "| Setup | Variant | Runs | Field-runs | Strict | Lenient | Critical | Edits | "
        + " | ".join(name for name, _, _ in _first_fields(summaries))
        + " |",
    ]
    lines.append("|" + "---|" * (8 + len(_first_fields(summaries))))
    for s in (s for s in summaries if s.component == "metadata"):
        per_field = " | ".join(f"{lenient}/{runs}" for _, lenient, runs in s.per_field)
        lines.append(
            f"| {s.setup} | {s.variant} | {s.runs} | {s.field_runs} | {share(s.strict, s.field_runs)} | "
            f"{share(s.lenient, s.field_runs)} | {s.critical} | {s.edits} | {per_field} |"
        )
    lines += [
        "",
        f"## Abstract ({METRICS['abstract_acc']} pooled, {METRICS['longest_deletion_run']}, {METRICS['word_recall']}; "
        "§3.4's catastrophic page-runs)",
        "",
        "| Setup | Runs | Page-runs | Pooled | Lowest | Longest deletion | Word recall | Catastrophic | Edits per "
        "Arabic page | Keywords invented |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for s in (s for s in summaries if s.component == "abstract"):
        tags = ", ".join(f"{tag} {count}" for tag, count in s.catastrophic) or "none"
        page_runs = sum(len(score.pages) for score in scores if score.setup == s.setup)
        lines.append(
            f"| {s.setup} | {s.runs} | {page_runs} | {percent(s.pooled)} | {percent(s.lowest)} | {s.deletion_run} | "
            f"{percent(s.recall)} | {s.catastrophic_runs} ({tags}) | {_fixed(s.arabic_edits, 0)} | "
            f"{s.keywords_invented} |"
        )
    lines += _burdens(scores, burden) if dataset != DS_V1 else []
    lines += _outcomes(summaries, scores)
    if stats is not None:
        lines += _statistics(stats, summaries, burden)
        lines += _defects(stats) if dataset == DS_V1 else []
    rule = (
        "beaten strictly on every S-04 measure and beyond the noise margin by another setup of its component, for "
        "metadata within its variant (Q4 (a) of [DOC r37])"
        if stats is not None
        else "beaten on every measure by another setup of its component"
    )
    lines += ["", f"## Marked ({rule}; the owner decides)", ""]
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


def _parts(run: Mapping[str, object]) -> list[str]:
    """What a run that went on from a stopped one, or stopped itself, says of the rest of its plan."""
    lines = []
    if run.get("continues"):
        lines.append(
            f"Goes on from {run['continues']}, which had stopped: {run.get('carried')} of the executions are earlier "
            f"runs', ${_number(run.get('carried_micro_usd')) / 1e6:.4f} in all, and none was called again."
        )
    if run.get("stopped"):
        lines.append("Nothing is scored: the plan is not finished, and the run that finishes it is scored whole.")
    return lines


def _trial(trial: Trial) -> list[str]:
    """The verdict on a prompt's rule, the counts it rests on, and what each version misses."""
    without, with_rule = trial.without, trial.with_rule
    lower = [f"{count.field} of {count.setup} ({', '.join(count.lower)})" for count in trial.counts if count.lower]
    verdict = {
        True: f"the rule is kept: no count is lower with metadata.{with_rule}",
        False: f"the rule is dropped: lower with metadata.{with_rule}: {'; '.join(lower)}",
        None: f"none: infrastructure took more than {MOST_LOST} item-runs of a version on one setup; the owner decides",
    }[trial.kept]
    lines = [
        "",
        f"## The rule that metadata.{with_rule} adds to metadata.{without} (S-14; decision 1 (a) of [DOC r52])",
        "",
        f"Verdict, by the rule fixed before the run: {verdict}.",
        "",
        f"| Setup | Field | Item-runs | Strict {without} | {with_rule} | Lenient {without} | {with_rule} |",
        "|---|---|---|---|---|---|---|",
    ]
    for count in trial.counts:
        aside = " (strict reported, not counted)" if count.field in LENIENT_ONLY else ""
        lines.append(
            f"| {count.setup} | {count.field}{aside} | {count.runs} | {count.strict[0]} | {count.strict[1]} | "
            f"{count.lenient[0]} | {count.lenient[1]} |"
        )
    lines += ["", "Not right (item-runs, strict and lenient):", ""]
    lines += [
        f"- {miss.setup} {miss.version}: {miss.item} {miss.field} {miss.strict} and {miss.lenient}"
        for miss in trial.missed
    ] or ["- none"]
    lost = ", ".join(trial.lost) or "none"
    return [*lines, "", f"Lost to infrastructure, so out of both versions: {lost}."]


def _burdens(scores: Sequence[ExecutionScore], burden: str) -> list[str]:
    """edit_burden per setup on ds@v2 (§3.2, the primary metric); a configuration's is its two setups' sum (S-15)."""
    return [
        "",
        f"## Edit burden ({burden}, characters per item: the mean of its runs, then over the items; a metadata setup's "
        "six fields, an abstract setup's abstract and keywords; the derived language apart)",
        "",
        "| Setup | Variant | Items | Burden | Without L1 | Language |",
        "|---|---|---|---|---|---|",
        *(
            f"| {s.setup} | {s.variant} | {s.items} | {s.burden:.1f} | {s.plain:.1f} | {share(*s.language)} |"
            for s in setup_burdens(scores)
        ),
    ]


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


def _statistics(stats: Stats, summaries: Sequence[Summary], burden: str) -> list[str]:
    """S-37's sections (the S-37 spec's Statistics, Marking, Thinking and Report items)."""
    repeats = [repeat for repeat, _ in stats.per_run]
    by_run = {(repeat, s.setup, s.variant): s for repeat, found in stats.per_run for s in found}
    lines = [
        "",
        "## Runs (each run on its own: metadata lenient on the scored fields, abstract pooled)",
        "",
        "| Setup | Variant | " + " | ".join(f"Run {repeat}" for repeat in repeats) + " |",
        "|---|---|" + "---|" * len(repeats),
    ]
    for s in summaries:
        cells = [by_run.get((repeat, s.setup, s.variant)) for repeat in repeats]
        shown = [
            "—" if c is None else share(c.lenient, c.field_runs) if c.component == "metadata" else percent(c.pooled)
            for c in cells
        ]
        lines.append(f"| {s.setup} | {s.variant} | " + " | ".join(shown) + " |")
    lines += ["", "## Stability (items whose repeats all agree, field by field; the abstract's spread)", ""]
    agreement: dict[tuple[str, str], list[str]] = {}
    for found in stats.stability:
        agreement.setdefault((found.setup, found.variant), []).append(f"{found.field} {found.agreeing}/{found.items}")
    lines += [f"- {setup} ({variant}): {', '.join(cells)}" for (setup, variant), cells in agreement.items()]
    lines += [
        f"- {spread.setup}: {spread.items} items, {METRICS['abstract_acc']} range widest {percent(spread.widest)}, "
        f"mean {percent(spread.mean)}"
        for spread in stats.spread
    ]
    lines += [
        "",
        "## Noise margins and ties (§3.4: max(2 x SE of the paired per-item differences, 5% of the lower burden); the "
        f"{burden} per item, the mean of its runs)",
        "",
        *_margin_table(stats.margins, "Group"),
        "",
        "Ties (setups within every margin of each other):",
        "",
    ]
    lines += [f"- {group}: {', '.join(setups)}" for group, setups in stats.ties] or ["- none"]
    costs = {(s.setup, s.variant): s for s in summaries}
    lines += ["", "## Cover comparison (each metadata setup with the cover against the title page alone)", ""]
    lines += _margin_table(stats.cover, "Setup")
    lines += [""] + [
        f"- {m.group.split(' · ', 1)[1]}: cost per item-run {_cost(costs, m, m.first)} with the cover, "
        f"{_cost(costs, m, m.second)} alone; p50 {_p50(costs, m, m.first)} and {_p50(costs, m, m.second)} s"
        for m in stats.cover
    ]
    lines += [
        "",
        "## Thinking by effort (output tokens, thinking included; the API's thinking tokens and the thinking blocks "
        "counted, Q2 (a) of [DOC r37])",
        "",
        "| Setup | Call | Effort | Calls | Output tokens mean (min to max) | Calls reporting thinking tokens | "
        "Thinking tokens | Calls with a thinking block (of those counted) |",
        "|---|---|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {t.setup} | {t.kind} | {t.effort} | {t.calls} | {t.output_mean:.0f} ({t.output_min} to {t.output_max}) | "
        f"{t.reported} | {t.thinking_tokens:,} | {t.with_blocks} ({t.blocks_known}) |"
        for t in stats.thinking
    ]
    return lines


def _defects(stats: Stats) -> list[str]:
    """ds@v1's reference defects (the S-37 spec's References item); ds@v2 has none."""
    lines = [
        "",
        "## Reference defects (reported only, never pooled; each field-run counted; AC-9 of [DOC r36], I-05)",
        "",
        "| Item | Field | Kind | Field-runs | Equal to ds@v1, strict | Equal to ds@v1, lenient |",
        "|---|---|---|---|---|---|",
    ]
    lines += [
        f"| {d.item} | {d.field} | {d.reason} | {d.field_runs} | {d.strict} | {d.lenient} |" for d in stats.defects
    ] or ["| — | — | none | — | — | — |"]
    return lines


def _margin_table(margins: Sequence[Margin], first_column: str) -> list[str]:
    lines = [
        f"| {first_column} | First | Second | Items | First burden | Second burden | Difference | SE | Margin | Lower "
        "beyond the margin |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for m in margins:
        label = m.group.split(" · ", 1)[1] if first_column == "Setup" else m.group
        lines.append(
            f"| {label} | {m.first} | {m.second} | {m.items} | {m.first_burden:.1f} | {m.second_burden:.1f} | "
            f"{m.difference:+.1f} | {m.standard_error:.1f} | {m.margin:.1f} | {m.lower or 'tie'} |"
        )
    return lines if margins else [*lines, "| — | — | — | — | — | — | — | — | — | none |"]


def _cost(summaries: Mapping[tuple[str, str], Summary], margin: Margin, variant: str) -> str:
    found = summaries.get((margin.group.split(" · ", 1)[1], variant))
    return "—" if found is None or found.cost_per_run is None else f"${found.cost_per_run / 1e6:.4f}"


def _p50(summaries: Mapping[tuple[str, str], Summary], margin: Margin, variant: str) -> str:
    found = summaries.get((margin.group.split(" · ", 1)[1], variant))
    return "—" if found is None else _fixed(found.p50, 1)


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
            f"{photo.get('visual_tokens')} | {share(sum(f.lenient for f in fields), len(fields))} | "
            f"{percent(pooled_accuracy(pages))} |"
        )
    return lines


def _first_fields(summaries: Sequence[Summary]) -> tuple[tuple[str, int, int], ...]:
    return next((s.per_field for s in summaries if s.component == "metadata" and s.per_field), ())


def share(count: int, total: int) -> str:
    return f"{count}/{total} ({100 * count / total:.0f}%)" if total else "—"


def percent(value: float | None) -> str:
    return "—" if value is None else f"{100 * value:.1f}%"


def _fixed(value: float | None, digits: int) -> str:
    return "—" if value is None else f"{value:.{digits}f}"


def _number(value: object) -> float:
    return float(value) if isinstance(value, int | float) else 0.0


def _list(value: object) -> list[object]:
    return list(value) if isinstance(value, list | tuple) else []
