"""The plan of named items and setups and its arms (evals/named.py, evals/runner.py; S-14's AC-9): a prompt version
after a setup's name makes it an arm that is named, sent and identified by that version; a name without one means what
it did, its plan id too; S-15's cap is $40 and every other step's $10; the plan's command names its dataset. Synthetic
references without photos: no image and no call."""

import hashlib
import json
from pathlib import Path

import pytest

from evals import runner
from evals.named import PlanError, named_plan, setup_named
from evals.references import DS_V1, DS_V2, DS_V2_1, Reference
from evals.runner import ALL_ITEMS, ARM, WITH_COVER, PreparedItem, Setup, ordered, plan_id
from libtool.extraction.prompts import Prompt, load_prompt
from libtool.settings import load_settings

PRICES = load_settings(Path(__file__).resolve().parents[2] / "settings.toml", None, {}).provider.prices
SEED = 20261222
MODELS = ("sonnet", "opus")
ARMS = tuple(f"metadata {model} medium {version}" for model in MODELS for version in ("v0", "v0-year"))
PREPARED = {
    item: PreparedItem(Reference(item, f"sha of {item}", "english", {}, None, {}), None, None, ()) for item in ALL_ITEMS
}


def test_the_year_rules_plan_is_180_item_runs_of_four_arms() -> None:
    plan = named_plan("S-14", ALL_ITEMS, ARMS, 3)
    order = plan.build(PREPARED)
    assert (len(order), len(set(order)), {run.variant for run in order}) == (180, 180, {WITH_COVER})
    sent = {(run.setup.model, run.setup.effort, run.setup.thinking, run.setup.prompt.version) for run in order}
    models = ("claude-sonnet-5-5", "claude-opus-5-5")
    assert sent == {(model, "medium", "adaptive", version) for model in models for version in ("v0", "v0-year")}
    assert {run.setup.name for run in order} == set(ARMS)
    assert (
        plan.arguments
        == f' --plan named --step S-14 --items {",".join(ALL_ITEMS)} --setups "{",".join(ARMS)}" --runs 3'
    )


def test_a_name_reads_back_as_its_setup_with_or_without_a_version() -> None:
    arm = setup_named("metadata sonnet medium v0-year")
    assert arm == Setup("metadata", "claude-sonnet-5-5", "medium", version="v0-year")
    assert arm.name == "metadata sonnet medium v0-year" and arm.prompt == load_prompt("metadata", "v0-year")
    plain = setup_named("abstract opus high")
    assert plain == Setup("abstract", "claude-opus-5-5", "high") and plain.prompt == load_prompt("abstract_page")
    assert setup_named(ARM.name) == ARM  # S-04's stored run names it
    assert setup_named("abstract opus high v0") != plain


@pytest.mark.parametrize(
    "name",
    ["metadata sonnet medium v9", "metadata sonnet medium V0", "abstract sonnet low v0-year", "metadata", "v0", ""],
)
def test_a_version_without_a_prompt_file_is_no_setup(name: str) -> None:
    assert setup_named(name) is None
    with pytest.raises(PlanError, match="no setup"):
        named_plan("S-14", ("item01",), (name,), 1)


def test_the_arm_outside_the_grids_joins_no_named_plan() -> None:
    for name in (ARM.name, f"{ARM.name} v0"):
        with pytest.raises(PlanError, match="no setup"):
            named_plan("S-14", ("item01",), (name,), 1)


@pytest.mark.parametrize(("step", "cap"), [("S-14", 10_000_000), ("S-15", 40_000_000), ("S-16", 10_000_000)])
def test_the_run_cap_is_s15s_or_ten_dollars(step: str, cap: int) -> None:
    assert named_plan(step, ("item01",), ("metadata opus low",), 1).cap_micro_usd == cap


def test_the_plan_and_its_command_name_a_corrected_dataset() -> None:
    kinds = {name: named_plan("S-14", ("item01",), ("metadata opus low",), 1, name) for name in (DS_V2, DS_V2_1)}
    assert {name: kind.dataset for name, kind in kinds.items()} == {DS_V2: DS_V2, DS_V2_1: DS_V2_1}
    assert "--dataset" not in kinds[DS_V2].arguments and kinds[DS_V2_1].arguments.endswith(" --dataset ds@v2.1")
    with pytest.raises(PlanError, match="'ds@v1' is no dataset"):
        named_plan("S-14", ("item01",), ("metadata opus low",), 1, DS_V1)


def test_a_plan_that_names_no_version_keeps_its_id_and_an_arms_id_holds_the_text_it_sends(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    prepared = {"item01": PREPARED["item01"]}

    def identity(*names: str) -> str:
        order = ordered(named_plan("S-14", ("item01",), names, 1).build(prepared), SEED)
        return plan_id(order, SEED, prepared, PRICES)

    canonical = {
        "seed": SEED,
        "max_tokens": 16_000,
        "prices": PRICES.verified.isoformat(),
        "order": [["item01", "metadata opus low", WITH_COVER]],
        "references": {"item01": "sha of item01"},
        "images": {"item01": []},
    }  # as S-12 built it
    before = hashlib.sha256(json.dumps(canonical, sort_keys=True).encode("utf-8")).hexdigest()[:12]
    assert identity("metadata opus low") == before
    arms = identity(*ARMS)
    assert len({before, arms, identity(*ARMS[:2]), identity("metadata opus low v0")}) == 4

    def reworded(name: str, version: str | None = None) -> Prompt:
        prompt = load_prompt("metadata", version)
        return Prompt(prompt.name, prompt.version, prompt.text, "another text") if version == "v0-year" else prompt

    monkeypatch.setattr(runner, "load_prompt", reworded)
    assert identity(*ARMS) != arms and identity("metadata opus low") == before
