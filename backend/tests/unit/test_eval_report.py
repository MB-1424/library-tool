"""S-04's report (evals/report.py; the S-04 spec's AC-6) from synthetic executions: each Report item (the §3.2 metrics
with n, critical errors, catastrophic page-runs, edits per Arabic page, outcomes and retries, latency, output speed,
cost and tokens, failed items named), the timeout proposal from (duration, output tokens) pairs, the marking of setups
another setup of their component beats on every measure, and no extracted or reference value in what it prints."""

import dataclasses
from pathlib import Path
from typing import Any

from evals.references import DS_V1, DS_V2, Reference
from evals.render import render
from evals.report import CallStat, ExecutionScore, beaten, score_execution, summarize, timeout_proposals
from evals.runner import METADATA_SETUPS, PAGES, WITH_COVER, Execution, ItemRun
from evals.scoring import FieldScore, PageScore
from evals.stats import build
from libtool.extraction.compose import MetadataResult
from libtool.extraction.service import CallRecord, ItemResult, MetadataOutcome
from libtool.extraction.validators import validate_metadata
from libtool.provider.adapter import Attempt
from libtool.provider.types import Classification, Code, Outcome, Usage
from libtool.settings import load_settings

EXTRACTION = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).extraction
SONNET, OPUS = "claude-sonnet-5-5", "claude-opus-5-5"
SENTINELS = ("Sentinel Title", "Sentinel Author", "Reference Title", "Reference Author", "req_sentinel")
NAMES = ("title", "author", "supervisors", "year", "college", "department", "language")


def _call(kind: str, model: str, seconds: float, tokens: int, cost: int, code: str | None = None) -> CallStat:
    pairs = () if code else ((seconds, tokens),)
    return CallStat(kind, model, code, 1, seconds, pairs, 12_000, tokens, 0, 0, cost)


def _fields(lenient: int, strict: int, invented: int) -> tuple[FieldScore, ...]:
    return tuple(
        FieldScore(name, True, n < strict, n < lenient, 0 if n < lenient else 4, 10, n >= len(NAMES) - invented, False)
        for n, name in enumerate(NAMES)
    )


def _score(
    item: str, setup: str, model: str, seconds: float, cost: int, *, code: str | None = None, **parts: Any
) -> ExecutionScore:
    component = "metadata" if setup.startswith("metadata") else "abstract"
    call = _call("metadata" if component == "metadata" else "page", model, seconds, 300, cost, code)
    variant = WITH_COVER if component == "metadata" else PAGES
    outcome = "failed" if code else "ok"
    base = ExecutionScore(
        item,
        setup,
        component,
        variant,
        model,
        False,
        "scored",
        outcome,
        code,
        True,
        (),
        False,
        (),
        (),
        False,
        (call,),
        seconds,
        cost,
    )
    return dataclasses.replace(base, **parts)


def _page(accuracy: float, tags: tuple[str, ...] = ()) -> PageScore:
    return PageScore(accuracy, round((1 - accuracy) * 1000), 1000, 9 if tags else 1, accuracy, tags)


BAD = ("below_half", "deletion_run")
SCORES = [
    _score("item04", "metadata sonnet low", SONNET, 5.0, 20_000, fields=_fields(7, 6, 0)),
    _score("item06", "metadata sonnet low", SONNET, 6.0, 20_000, fields=_fields(6, 5, 0)),
    _score("item04", "metadata opus medium", OPUS, 9.0, 60_000, fields=_fields(5, 4, 1)),
    _score("item06", "metadata opus medium", OPUS, 10.0, 60_000, fields=_fields(4, 3, 1)),
    _score("item11", "metadata opus medium", OPUS, 12.0, 60_000, code="OUTPUT_REFUSED"),
    _score("item04", "abstract sonnet medium", SONNET, 20.0, 40_000, pages=(_page(0.97),)),
    _score("item04", "abstract opus high", OPUS, 40.0, 80_000, pages=(_page(0.40, BAD),)),
    _score("item06", "abstract opus high", OPUS, 41.0, 80_000, code="OUTPUT_TRUNCATED", pages=(_page(0.0, BAD),)),
]


def test_summaries_count_each_report_item_with_its_denominators() -> None:
    summary = {entry.setup: entry for entry in summarize(SCORES)}
    sonnet = summary["metadata sonnet low"]
    assert (sonnet.runs, sonnet.field_runs, sonnet.lenient, sonnet.strict, sonnet.critical) == (2, 14, 13, 11, 0)
    assert (sonnet.cost_per_run, sonnet.p50) == (20_000, 5.5)
    opus = summary["metadata opus medium"]
    assert (opus.runs, dict(opus.failures), opus.field_runs, opus.critical) == (3, {"OUTPUT_REFUSED": 1}, 14, 2)
    pages = summary["abstract opus high"]
    assert dict(pages.failures) == {"OUTPUT_TRUNCATED": 1}
    assert dict(pages.catastrophic) == {"below_half": 2, "deletion_run": 2}
    assert (pages.catastrophic_runs, pages.arabic_edits, pages.deletion_run) == (2, 800.0, 9)
    assert pages.pooled is not None and abs(pages.pooled - 0.2) < 1e-9
    assert pages.speed is not None and abs(pages.speed - 300 / 40.0) < 1e-9  # the failed call has no ok attempt


def test_a_setup_beaten_on_every_measure_is_marked_and_a_tie_is_not() -> None:
    assert beaten(summarize(SCORES)) == {
        "metadata opus medium": ["metadata sonnet low"],
        "abstract opus high": ["abstract sonnet medium"],
    }
    tied = [*SCORES[:2], _score("item04", "metadata sonnet high", SONNET, 5.0, 20_000, fields=_fields(7, 6, 0))]
    assert beaten(summarize(tied)) == {}  # equal cost: neither beats the other on every measure


def test_the_timeout_proposal_is_the_intercept_plus_the_cap_at_the_slowest_speed_plus_the_margin() -> None:
    attempts = ((4.0, 100), (8.0, 500), (13.0, 1000))  # 3 s plus 0.01 s per output token
    calls = tuple(_call("page", SONNET, seconds, tokens, 0) for seconds, tokens in attempts)
    scores = [dataclasses.replace(SCORES[5], calls=calls)]
    (proposal,) = timeout_proposals(scores, max_tokens=16_000)
    assert (proposal.model, proposal.kind, proposal.attempts) == (SONNET, "page", 3)
    assert abs(proposal.intercept_s - 3.0) < 1e-9 and abs(proposal.slowest_s_per_token - 0.01) < 1e-9
    assert proposal.proposed_s == 200  # 3 + 16,000 x 0.01 + 30 = 193 s, up to a whole 10 s
    assert timeout_proposals([dataclasses.replace(SCORES[5], calls=calls[:1])], max_tokens=16_000) == []


def _execution() -> tuple[Execution, Reference]:
    usage = Usage(12_000, 300, 0, 0, "standard", "global")
    ok = Classification(Outcome.OK, None, False, http_status=200, stop_reason="end_turn")
    attempt = Attempt(1, ok, 6.0, "req_sentinel_123", "wrkspc_sentinel", SONNET, usage, 27_000)
    call = CallRecord(
        "metadata",
        SONNET,
        SONNET,
        "low",
        "adaptive",
        16_000,
        "metadata.v0",
        "0" * 64,
        "MetadataV1",
        "1" * 64,
        (),
        (attempt,),
        27_000,
    )
    parts = validate_metadata({"title_main": "Sentinel Title", "author": "Sentinel Author", "date_printed": "2024"})
    result = MetadataResult("Sentinel Title", "Sentinel Author", (), "2024", None, None, "english", 1, ())
    outcome = ItemResult(MetadataOutcome("ok", None, parts, result, call), None)
    execution = Execution(ItemRun("item04", METADATA_SETUPS[0], WITH_COVER), outcome, "scored", False, 6.5)
    fields = dict.fromkeys(NAMES) | {
        "title": "Reference Title",
        "author": "Reference Author",
        "year": "2024",
        "language": "english",
    }
    return execution, Reference("item04", "f" * 64, "english", fields, None, {})


def test_an_execution_is_scored_on_its_reference() -> None:
    execution, reference = _execution()
    score = score_execution(execution, reference, extraction=EXTRACTION)
    by_name = {field.field: field for field in score.fields}
    assert not by_name["title"].strict and by_name["year"].strict and by_name["language"].lenient
    assert by_name["college"].strict  # both null
    assert (score.cost_micro_usd, score.calls[0].pairs, score.arabic) == (27_000, ((6.0, 300),), False)


def test_the_report_names_failed_items_and_prints_no_value() -> None:
    execution, reference = _execution()
    scores = [*SCORES, score_execution(execution, reference, extraction=EXTRACTION)]
    summaries = summarize(scores)
    run = {"run_id": "s04-smoke-synthetic", "seed": 1, "stopped": None, "spent_micro_usd": 300_000}
    text = "\n".join(
        render(run, summaries, beaten(summaries), timeout_proposals(scores, max_tokens=16_000), [], scores)
    )
    for heading in ("## Metadata", "## Abstract", "## Outcomes", "## Timeout", "## Crops", "## Marked"):
        assert heading in text
    assert "item06 abstract opus high (abstract pages): OUTPUT_TRUNCATED" in text
    assert "item11 metadata opus medium (title page and cover): OUTPUT_REFUSED" in text
    assert all(sentinel not in text for sentinel in SENTINELS)


def _scored(item: str, outcome: MetadataOutcome, verdict: str = "scored", dataset: str = DS_V1) -> ExecutionScore:
    execution, reference = _execution()
    run = dataclasses.replace(execution.item_run, item=item, repeat=2)
    moved = dataclasses.replace(execution, item_run=run, result=ItemResult(outcome, None), verdict=verdict)
    return score_execution(moved, dataclasses.replace(reference, item=item, dataset=dataset), extraction=EXTRACTION)


def test_an_executions_burden_and_repeat_and_a_failed_call_typed_by_hand() -> None:
    # The S-37 spec's Statistics: each item-run's ds@v1 edit burden (the scored fields' edits; the pages' edits), a
    # metadata call the model failed counted as every scored field typed by hand, as a failed page scores empty.
    execution, _ = _execution()
    assert execution.result.metadata is not None
    ok = _scored("item02", execution.result.metadata)
    assert ok.repeat == 2 and ok.burden == sum(field.edits for field in ok.fields if field.scored) > 0
    refused = dataclasses.replace(execution.result.metadata, outcome="failed", code=Code.OUTPUT_REFUSED, result=None)
    typed = _scored("item02", refused)
    assert typed.fields == () and typed.burden == len("Reference Title") + len("Reference Author") + 4 + len("english")
    assert _scored("item02", refused, verdict="infrastructure").burden is None
    unscored = _scored("item02", refused, verdict="infrastructure", dataset=DS_V2)
    assert (unscored.burden, unscored.burden_plain) == (None, None)
    defect = _scored("item04", execution.result.metadata)  # AC-9: item04's author, title and year reported only
    assert defect.burden == sum(field.edits for field in defect.fields if field.scored) < ok.burden


def test_a_calls_numbers_carry_its_effort_and_thinking_counts() -> None:
    execution, reference = _execution()
    (call,) = score_execution(execution, reference, extraction=EXTRACTION).calls
    assert (call.effort, call.thinking_tokens, call.thinking_blocks) == ("low", None, None)  # nothing reported
    assert execution.result.metadata is not None
    record = execution.result.metadata.call
    (attempt,) = record.attempts
    assert attempt.usage is not None
    thought = dataclasses.replace(
        attempt, usage=dataclasses.replace(attempt.usage, thinking_tokens=150), thinking_blocks=1
    )
    counted = _stat_of(dataclasses.replace(record, attempts=(thought, thought)))
    assert (counted.thinking_tokens, counted.thinking_blocks) == (300, 2)


def _stat_of(record: CallRecord) -> CallStat:
    execution, reference = _execution()
    assert execution.result.metadata is not None
    metadata = dataclasses.replace(execution.result.metadata, call=record)
    scored = dataclasses.replace(execution, result=ItemResult(metadata, None))
    (call,) = score_execution(scored, reference, extraction=EXTRACTION).calls
    return call


def test_the_full_runs_report_adds_its_statistics_and_prints_no_value() -> None:
    execution, reference = _execution()
    scores = [*SCORES, score_execution(execution, reference, extraction=EXTRACTION)]
    summaries = summarize(scores)
    stats = build(scores, [execution], summaries)
    run = {"run_id": "s37-full-synthetic", "step": "S-37", "plan_kind": "full", "seed": 1, "spent_micro_usd": 300_000}
    proposals = timeout_proposals(scores, max_tokens=16_000)
    text = "\n".join(render(run, summaries, stats.marks, proposals, [], scores, stats))
    assert text.startswith("# S-37 full report: s37-full-synthetic")
    for heading in (
        "## Runs",
        "## Stability",
        "## Noise margins and ties",
        "## Cover comparison",
        "## Thinking by effort",
        "## Reference defects",
        "## Marked",
    ):
        assert heading in text
    assert "## Edit burden" not in text  # edit_burden needs ds@v2's fields: a ds@v1 report never shows it
    assert all(sentinel not in text for sentinel in SENTINELS)
