"""
evals/costs.py — the money side of a paid run (CLAUDE_V3 §3.4; the S-04 spec's cap; S-14's round 2: AC-9): what a call
is expected to cost and costs at most, what an item-run's attempts can have cost once they are made, and the caps of a
run and of a step's runs together (decision 5 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r52]).

A cap holds only if nothing is counted below what it can have cost. An attempt that timed out or lost its connection
reports no usage, and Anthropic's pages do not say whether it is billed (read 2026-12-23, [DOC r53]), so it counts at
its ceiling. Pure: numbers from settings.toml's price table, no call and no value (R-10).
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from libtool.extraction.prompts import Prompt, load_prompt
from libtool.extraction.service import CallRecord, Component
from libtool.provider.pricing import cost_micro_usd
from libtool.settings import PriceTable

RUN_CAP_MICRO_USD = 10_000_000  # $10 (Q10 (a) of [DOC r33]; decision 5 (a) of [DOC r52])
FULL_RUN_CAP_MICRO_USD = 40_000_000  # $40 (Q5 (a) of [DOC r37]; S-15's by decision 5 (a) of [DOC r52])
# What a step's paid runs may cost together, a stopped run and the run that continues it included.
STEP_CAPS_MICRO_USD: dict[str, int] = {"S-14": 20_000_000, "S-15": 40_000_000}
# The input beside a call's images on the v0 prompts, the most that any of S-04's and S-37's 763 calls reported.
TEXT_TOKENS: Mapping[Component, int] = {"metadata": 2_775, "abstract": 1_447}
# For the estimate only, never a result: the output per call, thinking included, as the S-04 smoke measured it at every
# effort ([DOC r35], [DOC r36]: 149 to 298 tokens a metadata call, 481 to 1,243 a page), rounded up from its highest.
EXPECTED_OUTPUT_TOKENS: Mapping[Component, int] = {"metadata": 300, "abstract": 1_250}
# The outcomes (classify.py's kinds) of an attempt that cannot have been billed: it never reached the API, or the API
# refused the request itself, before any model read it.
UNBILLED = frozenset(
    {"dns", "proxy", "connect_timeout", "auth", "image", "model", "quota", "rate_limited", "rejected"},
)


@dataclass(frozen=True)
class Costs:
    """In micro-USD: the expected cost, and the ceiling with every call at its `max_tokens`, one attempt each."""

    expected: int
    ceiling: int


def total(costs: Sequence[Costs]) -> Costs:
    return Costs(sum(cost.expected for cost in costs), sum(cost.ceiling for cost in costs))


def call_costs(
    prices: PriceTable, component: Component, model: str, prompt: Prompt, visual_tokens: int, max_tokens: int
) -> Costs:
    """One call's, one attempt."""

    def cost(output_tokens: int) -> int:
        return cost_micro_usd(
            prices,
            model,
            input_tokens=visual_tokens + text_tokens(component, prompt),
            output_tokens=output_tokens,
            cache_creation_input_tokens=0,
            cache_read_input_tokens=0,
            inference_geo="global",
        )

    return Costs(cost(EXPECTED_OUTPUT_TOKENS[component]), cost(max_tokens))


def text_tokens(component: Component, prompt: Prompt) -> int:
    """At most this many beside the images: v0's as measured, and for a longer prompt one more for every byte it has
    more, which no text can pass, so a ceiling stays one without a call to count its tokens."""
    more = len(prompt.text.encode("utf-8")) - len(load_prompt(prompt.name, "v0").text.encode("utf-8"))
    return TEXT_TOKENS[component] + max(0, more)


def charged(calls: Sequence[CallRecord], ceilings: Sequence[int]) -> int:
    """The most an item-run can have cost, given each call's ceiling: every attempt at the cost the API reported, or at
    the call's ceiling when it reported none, unless it cannot have been billed."""
    most = 0
    for call, ceiling in zip(calls, ceilings, strict=True):
        for attempt in call.attempts:
            if attempt.cost_micro_usd is not None:
                most += attempt.cost_micro_usd
            elif attempt.classification.kind not in UNBILLED:
                most += ceiling
    return most
