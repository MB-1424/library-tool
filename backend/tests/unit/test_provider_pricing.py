"""The cost of a call (S-10 AC-6): micro-dollars from the four usage counts and the dated price table."""

from datetime import date
from pathlib import Path
from typing import Any

import pytest

from libtool.provider.pricing import PricingError, cost_micro_usd
from libtool.settings import PriceTable, load_settings

BACKEND = Path(__file__).resolve().parents[2]
PRICES = load_settings(BACKEND / "settings.toml", None, {}).provider.prices
SONNET, OPUS = "claude-sonnet-5-5", "claude-opus-5-5"
NONE = {"input_tokens": 0, "output_tokens": 0, "cache_creation_input_tokens": 0, "cache_read_input_tokens": 0}


def _cost(model: str, *, geo: str = "global", prices: PriceTable = PRICES, **counts: Any) -> int:
    return cost_micro_usd(prices, model, inference_geo=geo, **(NONE | counts))


def test_the_committed_table_is_dated_sourced_and_as_the_pricing_page_reads() -> None:
    # Read on https://platform.claude.com/docs/en/about-claude/pricing at 2026-11-07 05:52 UTC (CLAUDE_V3_HISTORY.md
    # [DOC r21]): input, 5-minute cache write, cache hit and output, in USD per million tokens.
    assert PRICES.verified == date(2026, 11, 7)
    assert PRICES.source == "https://platform.claude.com/docs/en/about-claude/pricing"
    assert PRICES.us_multiplier == 1.1
    rows = {model: (row.input, row.cache_write, row.cache_read, row.output) for model, row in PRICES.models.items()}
    assert rows == {SONNET: (2.0, 2.5, 0.1, 10.0), OPUS: (4.0, 5.0, 0.2, 20.0)}


@pytest.mark.parametrize(
    ("model", "count", "micro_usd"),
    [
        (SONNET, "input_tokens", 2_000_000),
        (SONNET, "output_tokens", 10_000_000),
        (SONNET, "cache_creation_input_tokens", 2_500_000),
        (SONNET, "cache_read_input_tokens", 100_000),
        (OPUS, "input_tokens", 4_000_000),
        (OPUS, "output_tokens", 20_000_000),
        (OPUS, "cache_creation_input_tokens", 5_000_000),
        (OPUS, "cache_read_input_tokens", 200_000),
    ],
)
def test_a_million_tokens_of_each_count_cost_its_own_price(model: str, count: str, micro_usd: int) -> None:
    counts: dict[str, Any] = {count: 1_000_000}
    assert _cost(model, **counts) == micro_usd


def test_a_call_adds_its_counts() -> None:
    # §3.4's metadata estimate on Sonnet, about 11k in and 1.5k out (thinking included): 22,000 + 15,000.
    assert _cost(SONNET, input_tokens=11_000, output_tokens=1_500) == 37_000
    assert _cost(OPUS, input_tokens=1_000, output_tokens=500, cache_read_input_tokens=1_000) == 14_200


def test_us_inference_costs_the_multiplier() -> None:
    assert _cost(SONNET, geo="us", input_tokens=1_000, output_tokens=500) == 7_700


@pytest.mark.parametrize(
    ("counts", "micro_usd"),
    [
        ({"cache_creation_input_tokens": 1}, 3),  # 2.5 rounds half up
        ({"cache_read_input_tokens": 1}, 0),  # 0.1 rounds down
        ({"cache_read_input_tokens": 5}, 1),  # 0.5 rounds half up
        ({"cache_read_input_tokens": 4}, 0),  # 0.4 rounds down
    ],
)
def test_rounding_is_half_up_to_a_micro_dollar(counts: dict[str, Any], micro_usd: int) -> None:
    assert _cost(SONNET, **counts) == micro_usd


def test_prices_are_exact_decimals_never_float_sums() -> None:
    # 1.115 is 1.11499999999999999... as a float, so 100 tokens would round to 111 in float arithmetic; read as the
    # decimal it was written as, the cost is 111.5, which rounds half up to 112.
    table = PriceTable.model_validate(
        {
            "verified": date(2026, 11, 7),
            "source": "https://platform.claude.com/docs/en/about-claude/pricing",
            "us_multiplier": 1.1,
            "models": {"claude-synthetic": {"input": 1.115, "cache_write": 0.125, "cache_read": 0.01, "output": 1.0}},
        }
    )
    assert _cost("claude-synthetic", prices=table, input_tokens=100) == 112
    assert _cost("claude-synthetic", prices=table, cache_creation_input_tokens=8) == 1


def test_a_model_without_a_row_is_refused_never_costed_at_zero() -> None:
    with pytest.raises(PricingError, match="the price table has no row for claude-haiku-5-5"):
        _cost("claude-haiku-5-5", input_tokens=1)


def test_an_unpriced_geography_is_refused() -> None:
    with pytest.raises(PricingError, match="no price for this inference geography"):
        _cost(SONNET, geo="eu", input_tokens=1)


@pytest.mark.parametrize("bad", [-1, True, 1.0, "1", None], ids=["negative", "a bool", "a float", "text", "None"])
def test_a_count_that_is_not_a_whole_number_of_tokens_is_refused(bad: Any) -> None:
    with pytest.raises(PricingError, match="not a whole, non-negative number of tokens"):
        _cost(SONNET, output_tokens=bad)
