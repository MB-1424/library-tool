"""
evals/decision/report.py — S-15's report as Markdown lines (the S-15 spec, AC-11 and "Reported, deciding nothing"): per
dataset the pick with the steps that led to it, what r55's order and r19's rule would have picked, the pairings, the
finalists, and the report-only lines; then the limits of the evidence. Numbers, setup names, item numbers, field, page
and photo names only, never an extracted or reference value (R-10).
"""

from collections.abc import Iterable, Mapping, Sequence
from fractions import Fraction

from evals.decision.choice import RULE, Choice, Entry, margin
from evals.decision.extras import page_edits, title_parts, wrong_twice
from evals.decision.parts import Gate, Key, Pairing
from evals.decision.readings import TITLE_PARTS
from evals.decision.verdict import Verdict

LIMITS = (
    "15 items, and 14 abstract pages; every number is of these theses alone.",
    "The references were drafted by two Claude models, one of them Opus 5.5, a candidate here (I-58); the owner read 5 "
    "of the 18 pages in full, 4 of the 14 scored, and decided the places where most runs of a model read otherwise.",
    "The pick is the best of many configurations on the same items, so its own numbers flatter it.",
    "An item's time is composed of its two parts' times, without the upload; the times are of one day's serving.",
    "Provisional until the holdout is scored (S-30, I-35).",
)


def decision_report(
    verdicts: Sequence[Verdict],
    truths: Mapping[str, Iterable[str]],
    run_ids: Sequence[str],
    sitting: Sequence[str] = (),
) -> list[str]:
    """`verdicts` begins with the dataset that decides; `truths` holds each dataset's items with a printed subtitle;
    `sitting` is what the owner's answers were (evals/sitting/settle.py)."""
    lines = ["# S-15 decision", "", f"Stored runs: {', '.join(run_ids)}. No call was made."]
    lines += ["", "## The owner's blind sitting", "", *(f"- {line}" for line in sitting)] if sitting else []
    for place, verdict in enumerate(verdicts):
        role = "decides" if place == 0 else "reported beside it"
        lines += ["", f"## On {verdict.dataset} ({role})", "", *_picks(verdict), "", *_table(verdict), ""]
        lines += [*_finalists(verdict), "", *_title_parts(verdict, truths[verdict.dataset]), "", *_named(verdict)]
    return [*lines, "", "## The limits of the evidence", "", *(f"- {limit}" for limit in LIMITS)]


def name_of(pairing: Pairing) -> str:
    return f"{pairing.metadata.name} + {pairing.abstract.name}"


def _outcome(choice: Choice) -> str:
    if choice.pick is not None:
        return name_of(choice.pick.pairing)
    if not choice.left:
        return "none: no pairing passes the gates"
    return f"none: no step separates {'; '.join(name_of(entry.pairing) for entry in choice.left)}"


def _picks(verdict: Verdict) -> list[str]:
    passing = [entry for entry in verdict.entries if entry.passed]
    steps = "; ".join(f"{step} {count}" for step, count in verdict.choice.trail) or "none"
    same = [out for out, choice in verdict.left_out.items() if _outcome(choice) == _outcome(verdict.choice)]
    others = [f"without {o}: {_outcome(c)}" for o, c in verdict.left_out.items() if o not in same]
    return [
        f"- The pick: **{_outcome(verdict.choice)}**",
        f"- {len(passing)} of {len(verdict.entries)} pairings pass, "
        f"{sum(entry.pairing.one_model for entry in passing)} of one model. Left after each step: {steps}.",
        f"- r55's order of the tie-break would pick: {_outcome(verdict.r55)}",
        f"- r19's rule, unamended, would pick: {_outcome(verdict.r19)}",
        f"- With either draft's reading accepted where the two differed: {_outcome(verdict.either)}",
        f"- With each item left out in turn, the gates as they stand: the same pick {len(same)} times of "
        f"{len(verdict.left_out)}{''.join(f'; {other}' for other in others)}",
    ]


def _table(verdict: Verdict) -> list[str]:
    bars, old = verdict.bars, verdict.bars_r19
    lines = [
        f"Bars: G-R at most 1 item-run failed; G-A {_percent(bars.accuracy)}, Arabic {_percent(bars.arabic)} (r19's "
        f"{_percent(old.accuracy)} and {_percent(old.arabic)}) and at most 3 broken page-runs; G-M "
        f"{_percent(bars.fields)} of the fields; G-L p95 120 s. Burden in characters an item, beside it with either "
        "draft's reading; p50 of an item's time.",
        "",
        "| Metadata | Abstract | Passes | G-R | G-A | G-M | G-L | Burden | Either | Critical | Stable | p50 s | $ |",
        "|" + "---|" * 13,
    ]
    for entry in sorted(verdict.entries, key=lambda entry: (not entry.pairing.one_model, entry.burden)):
        gates: tuple[Gate, ...] = verdict.gates[entry.pairing]
        cells = [entry.pairing.metadata.name, entry.pairing.abstract.name, "yes" if entry.passed else "no"]
        cells += [gate.numbers if gate.passed else f"**{gate.numbers}**" for gate in gates]
        cells += [f"{float(entry.burden):.3f}", f"{float(entry.with_either_reading().burden):.3f}"]
        cells += [str(entry.critical), f"{entry.stable} of {len(entry.rows)}", f"{entry.p50:.1f}"]
        lines.append(f"| {' | '.join([*cells, f'{float(entry.cost) / 1e6:.4f}'])} |")
    return lines


def _percent(share: Fraction) -> str:
    return f"{100 * float(share):.4f}%"


def _finalists(verdict: Verdict) -> list[str]:
    """What each finalist gets wrong in 2 or more of its 3 runs, its pages' edits, and how far it is from the pick."""
    lines = [
        "Finalists (the fields wrong strictly in 2 or more of their 3 runs; `lenient` where that ruler accepts them):",
        "",
    ]
    pick = verdict.choice.pick
    for entry in verdict.finalists:
        lines.append(f"- {name_of(entry.pairing)}{_beside(entry, pick)}")
        for side in entry.pairing.sides:
            wrong = [
                f"{item} {field} {strict}{' (lenient)' if not lenient else ''}"
                for item, field, strict, lenient in wrong_twice(side, verdict.read)
            ]
            lines.append(f"  - {side.name}: wrong {', '.join(wrong) or 'nothing twice'}")
            edits = [f"{page} {'/'.join(map(str, runs))}" for page, runs in page_edits(side, verdict.read).items()]
            lines += [f"  - its pages' edits, run by run: {', '.join(edits)}"] if edits else []
    return lines


def _beside(entry: Entry, pick: Entry | None) -> str:
    if pick is None or entry.pairing == pick.pairing:
        return ""
    gap = float(entry.burden - pick.burden)
    return f": {gap:+.3f} characters an item against the pick, margin {margin(pick, entry, RULE.floor):.3f}"


def _title_parts(verdict: Verdict, printed: Iterable[str]) -> list[str]:
    sides = sorted({entry.pairing.metadata for entry in verdict.entries})
    counts = [(side.name, *title_parts(side, verdict.read, printed)) for side in sides]
    shown = ", ".join(f"{name} {kept} of {runs}" for name, kept, runs in counts)
    return [f"{TITLE_PARTS}, the subtitle left inside the main title (reported only): {shown}"]


def _named(verdict: Verdict) -> list[str]:
    """Every item-run that failed or was lost, and each that derived another language, by name (§3.5; definition 1)."""

    def named(keys: Iterable[Key]) -> str:
        return ", ".join(f"{item} run {run} of {setup}" for setup, item, run in sorted(keys)) or "none"

    failed, lost = ([key for key, p in verdict.found.first.items() if p.state == state] for state in ("failed", "lost"))
    answered = {key: found.fields for key, found in verdict.read.items() if found.values is not None}
    language = [key for key, fields in answered.items() if not fields.get("language", (True, True))[0]]
    again = sorted({name for name, _, _ in verdict.found.second})
    return [
        f"Failed through the model: {named(failed)}. Lost: {named(lost)}. Run again whole: "
        f"{', '.join(sorted(verdict.found.replaced)) or 'none'}. Measured a second time: {', '.join(again) or 'none'}. "
        f"Another language derived: {named(language)}."
    ]
