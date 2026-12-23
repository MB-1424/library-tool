"""What a paid run can have cost (evals/costs.py; S-14's AC-9): an attempt that reported no cost at its call's ceiling,
unless it cannot have been billed; a longer prompt's ceiling still a ceiling, without a call to count its tokens; and
the caps the owner approved (decision 5 (a) of [DOC r52]). Synthetic numbers only."""

from pathlib import Path

import pytest

from evals.costs import (
    FULL_RUN_CAP_MICRO_USD,
    RUN_CAP_MICRO_USD,
    STEP_CAPS_MICRO_USD,
    UNBILLED,
    call_costs,
    charged,
    text_tokens,
)
from libtool.extraction.prompts import load_prompt
from libtool.extraction.service import CallRecord
from libtool.provider.adapter import Attempt
from libtool.provider.types import Classification, Code, Outcome
from libtool.settings import load_settings

BACKEND = Path(__file__).resolve().parents[2]
PRICES = load_settings(BACKEND / "settings.toml", None, {}).provider.prices
SONNET, OPUS = "claude-sonnet-5-5", "claude-opus-5-5"
CEILING = 180_000


def _call(*attempts: tuple[str | None, int | None]) -> CallRecord:
    """A call whose attempts ended in that kind (None: ok) and reported that cost (None: none)."""
    made = tuple(
        Attempt(
            number,
            Classification(Outcome.OK, None, False)
            if kind is None
            else Classification(Outcome.PROVIDER_ERROR, Code.PROVIDER_SERVER_ERROR, True, kind),
            1.0,
            cost_micro_usd=cost,
        )
        for number, (kind, cost) in enumerate(attempts, start=1)
    )
    prompt = load_prompt("metadata", "v0")
    return CallRecord(
        "metadata", SONNET, None, "medium", "adaptive", 16_000, "metadata.v0", prompt.sha256, "", "", (), made, 0
    )


@pytest.mark.parametrize("kind", ["timeout", "server", "overloaded", "connect", "tls", "not_api"])
def test_an_attempt_that_reported_no_cost_counts_at_its_ceiling(kind: str) -> None:
    assert charged([_call((kind, None), (None, 20_000))], [CEILING]) == CEILING + 20_000
    assert charged([_call((kind, None), (kind, None)), _call((None, 5))], [CEILING, 7]) == 2 * CEILING + 5


@pytest.mark.parametrize("kind", sorted(UNBILLED))
def test_a_request_that_no_model_read_counts_as_nothing(kind: str) -> None:
    assert charged([_call((kind, None), (None, 20_000))], [CEILING]) == 20_000


def test_every_unbilled_kind_is_one_the_classifier_gives() -> None:
    """A kind renamed in classify.py must not go on counting as free under its old name."""
    source = (BACKEND / "libtool" / "provider" / "classify.py").read_text(encoding="utf-8")
    assert [kind for kind in sorted(UNBILLED) if f'"{kind}"' not in source] == []


def test_a_longer_prompt_raises_the_ceiling_by_at_least_its_tokens() -> None:
    old, new = load_prompt("metadata", "v0"), load_prompt("metadata", "v0-year")
    more_bytes = len(new.text.encode("utf-8")) - len(old.text.encode("utf-8"))
    assert more_bytes > 0
    assert (text_tokens("metadata", old), text_tokens("metadata", new)) == (2_775, 2_775 + more_bytes)
    assert text_tokens("abstract", load_prompt("abstract_page", "v0")) == 1_447


@pytest.mark.parametrize(("model", "ceiling", "expected"), [(SONNET, 184_680, 27_680), (OPUS, 369_360, 55_360)])
def test_a_metadata_calls_costs_by_hand(model: str, ceiling: int, expected: int) -> None:
    """9,565 visual tokens and v0's 2,775 in, 16,000 or the estimate's 300 out, at $2 and $10, or $4 and $20, a
    million."""
    costs = call_costs(PRICES, "metadata", model, load_prompt("metadata", "v0"), 9_565, 16_000)
    assert (costs.ceiling, costs.expected) == (ceiling, expected)


def test_the_caps_are_the_ones_the_owner_approved() -> None:
    assert (RUN_CAP_MICRO_USD, FULL_RUN_CAP_MICRO_USD) == (10_000_000, 40_000_000)
    assert STEP_CAPS_MICRO_USD == {"S-14": 20_000_000, "S-15": 40_000_000}
