"""The cost of one call (S-10; CLAUDE_V3.md 4.11): its four usage counts times the dated price table of settings.toml.

A price is in USD per million tokens, so tokens times price is micro-dollars, exactly. Thinking tokens are part of
`output_tokens` and billed as output (Anthropic's adaptive-thinking page, read 2026-11-07). A model without a row and
an inference geography without a price are refused, never costed at zero.
"""

from decimal import ROUND_HALF_UP, Decimal

from libtool.settings import PriceTable

# The geographies the pricing page prices: "global" (the one the app sends, CLAUDE_V3.md 4.5) at the table's prices,
# and "us" at the table's multiplier.
GEOGRAPHIES = ("global", "us")


class PricingError(Exception):
    """A cost the table cannot give; a bug or a gap in the table, never a reason to cost a call at zero."""


def cost_micro_usd(
    prices: PriceTable,
    model: str,
    *,
    input_tokens: int,
    output_tokens: int,
    cache_creation_input_tokens: int,
    cache_read_input_tokens: int,
    inference_geo: str,
) -> int:
    """The call's cost in micro-dollars, rounded half up to a whole micro-dollar."""
    row = prices.models.get(model)
    if row is None:
        raise PricingError(f"the price table has no row for {model}")
    if inference_geo not in GEOGRAPHIES:
        raise PricingError("the price table has no price for this inference geography")
    counts = (input_tokens, output_tokens, cache_creation_input_tokens, cache_read_input_tokens)
    if any(type(count) is not int or count < 0 for count in counts):
        raise PricingError("a usage count is not a whole, non-negative number of tokens")
    columns = (row.input, row.output, row.cache_write, row.cache_read)
    total = sum((Decimal(count) * _decimal(price) for count, price in zip(counts, columns, strict=True)), Decimal(0))
    if inference_geo == "us":
        total *= _decimal(prices.us_multiplier)
    return int(total.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def _decimal(value: float) -> Decimal:
    # repr is the shortest text that reads back as the same float: 2.5 becomes exactly 2.5, never 2.4999...
    return Decimal(repr(value))
