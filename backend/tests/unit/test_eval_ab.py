"""The verdict of S-14's year-rule test (evals/ab.py; AC-10) on synthetic scores, shaped as the run will be: two models,
15 items, 3 runs, both versions. One count lower with the rule, on either model and either ruler, drops it; a tie and a
gain keep it; the year's strict count alone never decides; an item-run the model failed has seven wrong fields; one lost
to infrastructure leaves both versions, by name, and more than two of one version's leave no verdict."""

import dataclasses
from collections.abc import Iterable

import pytest

from evals.ab import MOST_LOST, Trial, compare_versions
from evals.references import METADATA_FIELDS
from evals.render import render
from evals.report import ExecutionScore, summarize
from evals.runner import ALL_ITEMS, PAGES, WITH_COVER
from evals.scoring import FieldScore

SONNET, OPUS = "metadata sonnet medium", "metadata opus medium"
Key = tuple[str, str, str, int]  # the setup, the version, the item, the run
PLAN: tuple[Key, ...] = tuple(
    (setup, version, item, repeat)
    for repeat in (1, 2, 3)
    for item in ALL_ITEMS
    for setup in (SONNET, OPUS)
    for version in ("v0", "v0-year")
)


def _score(key: Key, *, strict: Iterable[str] = (), lenient: Iterable[str] = ()) -> ExecutionScore:
    """An item-run whose fields are right but for those named: wrong strictly, or on both rulers."""
    setup, version, item, repeat = key
    both = set(lenient)
    fields = tuple(
        FieldScore(name, name != "language", name not in both | set(strict), name not in both, 0, 10, False, False)
        for name in METADATA_FIELDS
    )
    model = f"claude-{setup.split()[1]}-5-5"
    name = f"{setup} {version}"
    return ExecutionScore(
        item, name, "metadata", WITH_COVER, model, False, "scored", "ok", None, True, fields, False, (), (), False, (),
        5.0, 20_000, repeat, 0, 0,
    )  # fmt: skip


def _scores(changed: dict[Key, ExecutionScore] | None = None) -> list[ExecutionScore]:
    """All 180 right, as S-37's were, but for item10's year on the strict ruler, and but for `changed`."""
    right = {key: _score(key, strict=["year"] if key[2] == "item10" else []) for key in PLAN}
    return list((right | (changed or {})).values())


def _trial(scores: list[ExecutionScore]) -> Trial:
    found = compare_versions(scores)
    assert found is not None and (found.without, found.with_rule) == ("v0", "v0-year")
    return found


def test_a_tie_keeps_the_rule_with_every_count_of_45() -> None:
    trial = _trial(_scores())
    assert trial.kept is True and trial.lost == ()
    assert [(count.setup, count.field) for count in trial.counts] == [
        (setup, field) for setup in (OPUS, SONNET) for field in METADATA_FIELDS
    ]
    for count in trial.counts:
        assert (count.runs, count.lenient) == (45, (45, 45))
        assert count.strict == ((42, 42) if count.field == "year" else (45, 45))
    assert [(miss.item, miss.field, miss.strict, miss.lenient) for miss in trial.missed] == [
        ("item10", "year", 3, 0)
    ] * 4


@pytest.mark.parametrize("setup", [SONNET, OPUS])
@pytest.mark.parametrize("ruler", ["strict", "lenient"])
@pytest.mark.parametrize("field", [name for name in METADATA_FIELDS if name != "year"])
def test_one_count_lower_on_either_model_drops_the_rule(setup: str, ruler: str, field: str) -> None:
    key = (setup, "v0-year", "item03", 2)
    wrong = _score(key, strict=[field]) if ruler == "strict" else _score(key, lenient=[field])
    trial = _trial(_scores({key: wrong}))
    assert trial.kept is False
    lower = {(count.setup, count.field): count.lower for count in trial.counts if count.lower}
    assert lower == {(setup, field): ("strict",) if ruler == "strict" else ("strict", "lenient")}


def test_the_year_counts_on_the_lenient_ruler_alone() -> None:
    keys = [(SONNET, "v0-year", "item04", repeat) for repeat in (1, 2, 3)]
    assert _trial(_scores({key: _score(key, strict=["year"]) for key in keys})).kept is True
    trial = _trial(_scores({keys[0]: _score(keys[0], lenient=["year"])}))
    assert trial.kept is False
    assert [(count.field, count.lower) for count in trial.counts if count.lower] == [("year", ("lenient",))]


def test_a_gain_keeps_the_rule_and_makes_up_for_no_loss() -> None:
    gain, loss = (OPUS, "v0", "item13", 1), (SONNET, "v0-year", "item01", 1)
    assert _trial(_scores({gain: _score(gain, lenient=["year", "title"])})).kept is True
    both = {gain: _score(gain, lenient=["year", "title"]), loss: _score(loss, strict=["author"])}
    assert _trial(_scores(both)).kept is False


def test_the_same_count_missed_on_another_item_is_a_tie() -> None:
    """Counts are compared, not items: a field wrong once in each version is no fall."""
    first, second = (SONNET, "v0", "item02", 1), (SONNET, "v0-year", "item08", 3)
    changed = {key: _score(key, strict=["title"]) for key in (first, second)}
    trial = _trial(_scores(changed))
    assert trial.kept is True
    assert {(miss.version, miss.item) for miss in trial.missed if miss.field == "title"} == {
        ("v0", "item02"),
        ("v0-year", "item08"),
    }


def test_an_item_run_the_model_failed_has_seven_wrong_fields() -> None:
    key = (OPUS, "v0-year", "item06", 1)
    failed = dataclasses.replace(_score(key), fields=(), outcome="failed", code="OUTPUT_REFUSED")
    trial = _trial(_scores({key: failed}))
    assert trial.kept is False
    assert {count.field for count in trial.counts if count.lower} == set(METADATA_FIELDS)
    assert all(count.runs == 45 for count in trial.counts)


def _lost(key: Key) -> list[ExecutionScore]:
    """Both executions of an item-run that infrastructure took: nothing to score in either."""
    first = dataclasses.replace(
        _score(key), fields=(), verdict="infrastructure", outcome="failed", code="PROVIDER_TIMEOUT"
    )
    return [first, dataclasses.replace(first, repeated=True)]


@pytest.mark.parametrize("version", ["v0", "v0-year"])
def test_an_item_run_lost_to_infrastructure_leaves_both_versions_by_name(version: str) -> None:
    lost, twin = (SONNET, version, "item07", 2), (SONNET, "v0" if version == "v0-year" else "v0-year", "item07", 2)
    others = [score for score in _scores({twin: _score(twin, lenient=["title"])}) if not _is(score, lost)]
    trial = _trial([*others, *_lost(lost)])
    assert trial.lost == (f"item07 {SONNET} {version} run 2",)
    assert {(count.setup, count.runs) for count in trial.counts} == {(SONNET, 44), (OPUS, 45)}
    assert trial.kept is True and all(miss.field == "year" for miss in trial.missed)  # the twin's miss left too


def _is(score: ExecutionScore, key: Key) -> bool:
    return (score.setup, score.item, score.repeat) == (f"{key[0]} {key[1]}", key[2], key[3])


def test_an_item_run_scored_on_its_repeat_counts() -> None:
    key = (OPUS, "v0-year", "item09", 3)
    first, _ = _lost(key)
    again = dataclasses.replace(_score(key, strict=["college"]), repeated=True)
    trial = _trial([*(score for score in _scores() if not _is(score, key)), first, again])
    assert (trial.lost, trial.kept) == ((), False)


def test_more_than_two_lost_of_one_version_leave_no_verdict() -> None:
    assert MOST_LOST == 2
    lost = [(OPUS, "v0", item, 1) for item in ("item02", "item05", "item11")]
    others = [score for score in _scores() if not any(_is(score, key) for key in lost)]
    three = [execution for key in lost for execution in _lost(key)]
    assert _trial([*others, *three]).kept is None
    spread = _scores()
    keys = [
        (OPUS, "v0", "item02", 1),
        (OPUS, "v0", "item05", 1),
        (OPUS, "v0-year", "item02", 1),
        (SONNET, "v0", "item02", 1),
    ]
    kept = [score for score in spread if not any(_is(score, key) for key in keys)]
    trial = _trial([*kept, *(execution for key in keys for execution in _lost(key))])
    assert trial.kept is True and len(trial.lost) == 4  # at most two of any one version's on one setup


@pytest.mark.parametrize(
    "keep",
    [
        lambda key: key[1] == "v0",
        lambda key: (key[0], key[1]) != (SONNET, "v0-year"),
        lambda key: key != (OPUS, "v0-year", "item15", 3),
    ],
    ids=["one version", "a setup without the rule's version", "an item-run missing"],
)
def test_scores_that_are_no_trial_get_no_verdict(keep: object) -> None:
    assert callable(keep)
    kept = {f"{key[0]} {key[1]} {key[2]} {key[3]}" for key in PLAN if keep(key)}
    assert compare_versions([s for s in _scores() if f"{s.setup} {s.item} {s.repeat}" in kept]) is None


def test_two_frozen_versions_and_an_abstract_setups_are_no_trial_of_a_rule() -> None:
    renamed = [dataclasses.replace(s, setup=s.setup.replace("v0-year", "v1")) for s in _scores()]
    assert compare_versions(renamed) is None  # and no prompt of that version exists to name
    pages = [
        dataclasses.replace(s, component="abstract", variant=PAGES, setup=s.setup.replace("metadata", "abstract"))
        for s in _scores()
    ]
    assert compare_versions(pages) is None and compare_versions([]) is None


def _report(scores: list[ExecutionScore]) -> str:
    return "\n".join(
        render({"dataset": "ds@v2"}, summarize(scores), {}, (), (), scores, None, compare_versions(scores))
    )


def test_the_report_says_the_verdict_and_the_counts_it_rests_on() -> None:
    kept = _report(_scores())
    assert (
        "Verdict, by the rule fixed before the run: the rule is kept: no count is lower with metadata.v0-year." in kept
    )
    assert f"| {SONNET} | title | 45 | 45 | 45 | 45 | 45 |" in kept
    assert f"| {OPUS} | year (strict reported, not counted) | 45 | 42 | 42 | 45 | 45 |" in kept
    assert f"- {OPUS} v0-year: item10 year 3 and 0" in kept and "out of both versions: none." in kept
    key = (SONNET, "v0-year", "item03", 2)
    dropped = _report(_scores({key: _score(key, lenient=["supervisors"])}))
    assert f"the rule is dropped: lower with metadata.v0-year: supervisors of {SONNET} (strict, lenient)." in dropped
    assert f"| {SONNET} | supervisors | 45 | 45 | 44 | 45 | 44 |" in dropped
    lost = [execution for item in ALL_ITEMS[:3] for execution in _lost((OPUS, "v0", item, 1))]
    others = [s for s in _scores() if not (s.setup == f"{OPUS} v0" and s.repeat == 1 and s.item in ALL_ITEMS[:3])]
    none = _report([*others, *lost])
    assert "Verdict, by the rule fixed before the run: none: infrastructure took more than 2" in none
    assert f"out of both versions: item01 {OPUS} v0 run 1, item02 {OPUS} v0 run 1, item03 {OPUS} v0 run 1." in none


def test_a_report_without_a_trial_names_no_rule() -> None:
    plain = [dataclasses.replace(score, setup=score.setup.rsplit(" ", 1)[0]) for score in _scores()]
    assert "Verdict" not in _report(plain)
