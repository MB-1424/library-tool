"""S-37's statistics (evals/stats.py; the S-37 spec's Statistics, Marking, Thinking and References items, AC-1) on
synthetic scores and executions: each item's burden as the mean of its counted repeats, §3.4's noise margin with each of
its two terms binding, Q4 (a) of [DOC r37]'s marking and the ties, the cover comparison, the per-run summaries, the
per-field agreement across repeats, the abstract's spread, output and thinking tokens by effort, and the
reference-defect counts. Synthetic values only (R-10)."""

import dataclasses
from typing import Any

from evals.report import CallStat, ExecutionScore, summarize
from evals.runner import PAGES, TITLE_PAGE_ALONE, WITH_COVER, Execution, ItemRun, Setup
from evals.scoring import FieldScore, PageScore
from evals.stats import (
    abstract_spread,
    build,
    cover_margins,
    defects,
    item_burdens,
    marks,
    paired,
    per_run,
    setup_burdens,
    setup_margins,
    stability,
    thinking,
    tie_groups,
)
from libtool.extraction.compose import MetadataResult
from libtool.extraction.service import CallRecord, ItemResult, MetadataOutcome
from libtool.extraction.validators import validate_metadata

SONNET, OPUS = "claude-sonnet-5-5", "claude-opus-5-5"
NAMES = ("title", "author", "supervisors", "year", "college", "department", "language")
A, B = "metadata sonnet low", "metadata opus low"
C, D, E, F, G = (
    "abstract sonnet low",
    "abstract opus low",
    "abstract sonnet medium",
    "abstract opus medium",
    "abstract sonnet high",
)
ITEMS = ("item01", "item02", "item03")


def _call(
    model: str,
    *,
    effort: str = "low",
    seconds: float = 5.0,
    tokens: int = 300,
    code: str | None = None,
    kind: str = "metadata",
    thinking_tokens: int | None = None,
    blocks: int | None = 0,
) -> CallStat:
    pairs = () if code else ((seconds, tokens),)
    return CallStat(kind, model, code, 1, seconds, pairs, 9_000, tokens, 0, 0, 20_000, effort, thinking_tokens, blocks)


def _fields(right: int, *, invented: bool = False, edits: int = 4) -> tuple[FieldScore, ...]:
    return tuple(
        FieldScore(name, True, n < right, n < right, 0 if n < right else edits, 10, invented and n == 6, False)
        for n, name in enumerate(NAMES)
    )


def _score(setup: str, variant: str, item: str, repeat: int, burden: int | None, **parts: Any) -> ExecutionScore:
    component = "metadata" if setup.startswith("metadata") else "abstract"
    model = SONNET if "sonnet" in setup else OPUS
    base = ExecutionScore(
        item=item,
        setup=setup,
        component=component,
        variant=variant,
        model=model,
        repeated=False,
        verdict="scored",
        outcome="ok",
        code=None,
        arabic=False,
        fields=(),
        wrong_year=False,
        labels=(),
        pages=(),
        keywords_invented=False,
        calls=(_call(model, kind="metadata" if component == "metadata" else "page"),),
        seconds=5.0,
        cost_micro_usd=20_000,
        repeat=repeat,
        burden=burden,
    )
    return dataclasses.replace(base, **parts)


def _better_metadata() -> list[ExecutionScore]:
    """A beats B on every S-04 measure with the cover (fewer failures and critical errors, more right fields, faster,
    cheaper) and has a lower burden beyond the margin; with the title page alone the two tie on everything."""
    scores = []
    for repeat in (1, 2, 3):
        for n, item in enumerate(ITEMS):
            slow = _call(OPUS, seconds=9.0)
            scores.append(_score(A, WITH_COVER, item, repeat, 2, fields=_fields(6, edits=2)))
            failed = repeat == 3 and n == 0
            b_parts: dict[str, object] = {"fields": _fields(4, invented=n == 1), "calls": (slow,), "seconds": 9.0}
            b_parts["cost_micro_usd"] = 40_000
            if failed:
                b_parts.update(outcome="failed", code="OUTPUT_REFUSED", fields=())
            scores.append(_score(B, WITH_COVER, item, repeat, 12 + 2 * n, **b_parts))
            for setup in (A, B):
                scores.append(_score(setup, TITLE_PAGE_ALONE, item, repeat, 5, fields=_fields(6)))
    return scores


def test_the_noise_margin_is_twice_the_standard_error_or_five_percent_of_the_lower_burden() -> None:
    se = paired("g", "a", "b", {"i1": 10, "i2": 20, "i3": 30}, {"i1": 14, "i2": 30, "i3": 34})
    assert (se.items, se.first_burden, se.second_burden, se.difference) == (3, 20.0, 26.0, -6.0)
    assert abs(se.standard_error - 2.0) < 1e-9 and abs(se.margin - 4.0) < 1e-9  # 2 x SE binds; the floor is 1.0
    assert se.lower == "a"
    floor = paired("g", "a", "b", {"i1": 100, "i2": 100, "i3": 100}, {"i1": 103, "i2": 103, "i3": 103})
    assert (floor.standard_error, floor.margin, floor.lower) == (0.0, 5.0, None)  # 5% of 100 binds: a tie
    common = paired("g", "a", "b", {"i1": 1, "i2": 2}, {"i2": 2, "i3": 9})
    assert (common.items, common.difference, common.lower) == (1, 0.0, None)  # only the items both have


def test_each_items_burden_is_the_mean_of_its_counted_repeats() -> None:
    scores = [_score(A, WITH_COVER, "item01", r, b) for r, b in ((1, 10), (2, 20), (3, 30))] + [
        _score(A, WITH_COVER, "item02", 1, None, verdict="infrastructure"),
        _score(A, WITH_COVER, "item02", 1, 7, repeated=True),
        _score(A, WITH_COVER, "item03", 2, None, verdict="abort"),
    ]
    assert item_burdens(scores) == {(A, WITH_COVER): {"item01": 20.0, "item02": 7.0}}


def test_a_setups_burden_on_ds_v2_is_the_mean_over_its_items_with_and_without_l1() -> None:
    scores = [
        _score(A, WITH_COVER, item, r, b, burden_plain=p, fields=_fields(right))
        for item, r, b, p, right in (("item01", 1, 10, 12, 7), ("item01", 2, 20, 24, 6), ("item02", 1, 5, 6, 7))
    ]
    (found,) = setup_burdens([*scores, _score(B, WITH_COVER, "item01", 1, 9)])  # ds@v1's has no burden without L1
    assert (found.setup, found.items, found.burden, found.plain, found.language) == (A, 2, 10.0, 12.0, (2, 3))


def test_a_setup_is_marked_only_when_beaten_on_every_measure_and_beyond_the_margin() -> None:
    scores = _better_metadata()
    margins = setup_margins(scores)
    by_group = {(m.group, m.first, m.second): m for m in margins}
    cover = by_group[(f"metadata · {WITH_COVER}", B, A)]  # names sorted within a group
    assert (cover.items, cover.lower) == (3, A)
    alone = by_group[(f"metadata · {TITLE_PAGE_ALONE}", B, A)]
    assert (alone.difference, alone.lower) == (0.0, None)
    assert marks(summarize(scores), margins) == {f"{B} ({WITH_COVER})": [A]}


def test_beaten_on_every_measure_but_within_the_margin_is_a_tie_and_no_mark() -> None:
    good, bad = (0.99, 1), (0.95, 9)
    scores = []
    for repeat in (1, 2, 3):
        for item in ITEMS:
            page = PageScore(good[0], 10, 1000, good[1], 0.99, ())
            scores.append(_score(C, PAGES, item, repeat, 100, pages=(page,)))
            worse = PageScore(bad[0], 50, 1000, bad[1], 0.95, ("deletion_run",) if item == "item01" else ())
            parts: dict[str, object] = {"pages": (worse,), "seconds": 9.0, "cost_micro_usd": 40_000}
            parts["calls"] = (_call(OPUS, seconds=9.0, kind="page"),)
            if repeat == 1 and item == "item02":
                parts.update(outcome="failed", code="OUTPUT_TRUNCATED")
            scores.append(_score(D, PAGES, item, repeat, 103, **parts))
    margins = setup_margins(scores)
    assert [(m.first, m.second, m.lower) for m in margins] == [(D, C, None)]  # names sorted within a group
    assert marks(summarize(scores), margins) == {}
    assert tie_groups(margins) == [("abstract", (D, C))]


def test_ties_are_the_setups_within_every_margin_of_each_other() -> None:
    burdens = {E: 100, F: 103, G: 97}  # E ties with F and with G; F and G differ by more than 5% of 97
    scores = [_score(s, PAGES, item, r, b) for s, b in burdens.items() for item in ITEMS for r in (1, 2, 3)]
    assert tie_groups(setup_margins(scores)) == [("abstract", (F, E)), ("abstract", (G, E))]


def test_the_cover_comparison_pairs_each_setups_two_variants() -> None:
    scores = [_score(A, WITH_COVER, item, r, 2) for item in ITEMS for r in (1, 2, 3)]
    scores += [_score(A, TITLE_PAGE_ALONE, item, r, 5) for item in ITEMS for r in (1, 2, 3)]
    (cover,) = cover_margins(scores)
    assert (cover.group, cover.first, cover.second) == (f"cover · {A}", WITH_COVER, TITLE_PAGE_ALONE)
    assert (cover.difference, cover.margin, cover.lower) == (-3.0, 0.1, WITH_COVER)


def test_each_run_is_summarized_on_its_own() -> None:
    runs = per_run(_better_metadata())
    assert [repeat for repeat, _ in runs] == [1, 2, 3]
    first = {(s.setup, s.variant): s for s in runs[0][1]}
    assert (first[(A, WITH_COVER)].runs, first[(A, WITH_COVER)].field_runs) == (3, 21)
    third = {(s.setup, s.variant): s for s in runs[2][1]}
    assert dict(third[(B, WITH_COVER)].failures) == {"OUTPUT_REFUSED": 1}


def _execution(item: str, repeat: int, title: str, *, verdict: str = "scored") -> Execution:
    call = CallRecord("metadata", SONNET, SONNET, "low", "adaptive", 16_000, "m", "0" * 64, "M", "1" * 64, (), (), 0)
    parts = validate_metadata({"title_main": title})
    result = MetadataResult(title, "Synthetic Author", ("Synthetic Supervisor",), "2024", None, None, "english", 1, ())
    outcome = ItemResult(MetadataOutcome("ok", None, parts, result, call), None)
    run = ItemRun(item, Setup("metadata", SONNET, "low"), WITH_COVER, repeat)
    return Execution(run, outcome, verdict, False, 5.0)


def test_stability_counts_the_items_whose_repeats_agree_field_by_field() -> None:
    executions = [_execution("item01", r, "Synthetic Title") for r in (1, 2, 3)]
    executions += [_execution("item02", r, "Synthetic Title" if r < 3 else "Other Title") for r in (1, 2, 3)]
    executions += [_execution("item03", 1, "Synthetic Title"), _execution("item03", 2, "x", verdict="infrastructure")]
    found = {(s.setup, s.variant, s.field): (s.agreeing, s.items) for s in stability(executions)}
    assert found[(A, WITH_COVER, "title")] == (1, 2)  # item03 has one counted repeat only
    assert found[(A, WITH_COVER, "author")] == (2, 2)


def test_the_abstracts_spread_is_each_items_range_of_accuracy_over_its_repeats() -> None:
    accuracy = {("item01", 1): 0.99, ("item01", 2): 0.97, ("item01", 3): 0.98}
    accuracy |= {("item02", r): 0.95 for r in (1, 2, 3)}
    scores = [
        _score(C, PAGES, item, r, 10, pages=(PageScore(value, 10, 1000, 1, 0.9, ()),))
        for (item, r), value in accuracy.items()
    ]
    (spread,) = abstract_spread(scores)
    assert (spread.setup, spread.items) == (C, 2)
    assert abs(spread.widest - 0.02) < 1e-9 and abs(spread.mean - 0.01) < 1e-9


def test_thinking_by_effort_reads_the_counts_and_says_when_none_was_reported() -> None:
    low = _call(SONNET, effort="low", tokens=300)
    high = _call(SONNET, effort="high", tokens=900, thinking_tokens=600, blocks=1)
    unknown = _call(SONNET, effort="high", tokens=310, blocks=None)
    scores = [
        _score(A, WITH_COVER, "item01", 1, 2, calls=(low,)),
        _score("metadata sonnet high", WITH_COVER, "item01", 1, 2, calls=(high,)),
        _score("metadata sonnet high", WITH_COVER, "item02", 1, 2, calls=(unknown,)),
    ]
    lines = {(t.setup, t.kind, t.effort): t for t in thinking(scores)}
    first = lines[(A, "metadata", "low")]
    assert (first.calls, first.output_mean, first.reported, first.thinking_tokens, first.with_blocks) == (
        1,
        300,
        0,
        0,
        0,
    )
    second = lines[("metadata sonnet high", "metadata", "high")]
    assert (second.calls, second.output_min, second.output_max, second.reported) == (2, 310, 900, 1)
    assert (second.thinking_tokens, second.with_blocks, second.blocks_known) == (600, 1, 1)


def test_each_reference_defect_is_counted_and_never_pooled() -> None:
    def field(name: str, strict: bool, *, scored: bool = False) -> FieldScore:
        return FieldScore(name, scored, strict, strict, 0 if strict else 1, 10, False, False)

    scores = [
        _score(A, WITH_COVER, "item04", r, 2, fields=(field("author", False), field("title", r == 1)))
        for r in (1, 2, 3)
    ]
    scores.append(_score(A, WITH_COVER, "item02", 1, 2, fields=(field("author", True, scored=True),)))
    found = {(d.item, d.field): (d.field_runs, d.strict, d.lenient) for d in defects(scores)}
    assert found == {("item04", "author"): (3, 0, 0), ("item04", "title"): (3, 1, 1)}
    assert all(d.reason for d in defects(scores))


def test_build_gathers_every_statistic_for_the_report() -> None:
    scores = _better_metadata()
    stats = build(scores, [], summarize(scores))
    assert stats.marks == {f"{B} ({WITH_COVER})": [A]}
    assert [m.group for m in stats.cover] == [f"cover · {B}", f"cover · {A}"] and stats.stability == []
    assert [repeat for repeat, _ in stats.per_run] == [1, 2, 3]
