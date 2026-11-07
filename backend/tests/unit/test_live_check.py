"""The live check's offline parts (S-10 round 5): the synthetic cards, the planned requests and the no-key search. The
calls themselves run only by hand (scripts/live_check.py), never in pytest or CI (R-19); synthetic keys built at
runtime (R-11)."""

import io

from PIL import Image

from libtool.provider.client import output_schema
from libtool.provider.contract import build_arguments
from scripts.live_check import OVERSIZED, PLAN, SMALL, holds_no_key, masked, request, synthetic_card


def _visual_tokens(width: int, height: int) -> int:
    return -(-width // 28) * -(-height // 28)


def test_the_cards_are_jpegs_of_the_planned_sizes() -> None:
    for size in (SMALL, OVERSIZED):
        with Image.open(io.BytesIO(synthetic_card(*size))) as image:
            assert (image.format, image.size) == ("JPEG", size)


def test_only_the_oversized_card_passes_claudes_edge_and_token_caps() -> None:
    assert max(OVERSIZED) > 2576 and _visual_tokens(*OVERSIZED) > 4784
    assert max(SMALL) <= 2576 and _visual_tokens(*SMALL) <= 4784
    assert [planned.rejected for planned in PLAN] == [False, False, True]


def test_every_planned_request_passes_the_contract_as_decided() -> None:
    # Decision 4 (a) of [DOC r26]: max_tokens 4,000, effort low, adaptive thinking.
    for planned in PLAN:
        arguments = build_arguments(request(planned), json_schema=output_schema)
        effort = arguments["output_config"]["effort"]  # type: ignore[index]
        assert (arguments["model"], arguments["max_tokens"], effort) == (planned.model, 4_000, "low")
        assert arguments["thinking"] == {"type": "adaptive"}


def test_the_no_key_search_finds_the_loaded_key_and_any_sk_key() -> None:
    key = "-".join(["sk", "ant", "test", "z" * 24])
    other = "-".join(["sk", "x" * 24])
    assert holds_no_key("a clean line", key)
    assert not holds_no_key(f"a line with {key} in it", key)
    assert not holds_no_key(f"a line with {other} in it", key)
    assert holds_no_key("no key loaded", "")


def test_ids_show_their_prefix_and_length_only() -> None:
    assert masked("req_" + "a" * 24) == "req_… (28 characters)"
    assert masked("wrkspc_" + "b" * 20) == "wrkspc_… (27 characters)"
    assert masked(None) == "missing"
