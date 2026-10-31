"""Claude's sizing rule (S-09 AC-4): the documented examples reproduce, the eval photos' three sizes land on the cap,
and a resized size always fits and never grows. Sizes from Claude's vision and vision-coordinates pages ([DOC r13])."""

import pytest

from libtool.images.sizing import count_image_tokens, fits, resized_size

STANDARD = (1568, 1568)  # max edge, max visual tokens: the standard tier
HIGH = (2576, 4784)  # the high-resolution tier (Claude 4.7 and later): the committed slot targets


@pytest.mark.parametrize(
    ("size", "limits", "expected"),
    [
        ((1075, 1520), STANDARD, (924, 1307)),  # the vision-coordinates page's A4 scan
        ((1920, 1080), STANDARD, (1456, 819)),  # its screenshot, and the vision page's table
        ((2000, 1500), STANDARD, (1270, 952)),  # an exact .5 tie: see the next test
        ((3840, 2160), STANDARD, (1456, 819)),
        ((1075, 1520), HIGH, (1075, 1520)),  # the same scan is not resized on the high-resolution tier
        ((1920, 1080), HIGH, (1920, 1080)),
        ((2000, 1500), HIGH, (2000, 1500)),
        ((3840, 2160), HIGH, (2576, 1449)),
        ((4536, 8064), HIGH, (1449, 2576)),  # the eval photos' three sizes (§3.1)
        ((3213, 5712), HIGH, (1449, 2576)),
        ((2268, 4032), HIGH, (1449, 2576)),
    ],
)
def test_claudes_documented_sizes_reproduce(
    size: tuple[int, int], limits: tuple[int, int], expected: tuple[int, int]
) -> None:
    assert resized_size(*size, *limits) == expected


def test_the_short_edge_rounds_to_the_nearest_pixel() -> None:
    # By hand: the long edge is 476 = 17 x 28, the largest multiple of 28 within the 500 px edge limit, and the short
    # edge is 476 x 600 / 1000 = 285.6, which rounds to 286 (truncating would give 285).
    assert resized_size(1000, 600, 500, 10_000) == (476, 286)


def test_an_exact_half_rounds_to_even_as_the_live_api_does() -> None:
    # 1270 / (2000 / 1500) = 952.5 rounds to 952, as the reference implementation says the live API resolves ties; the
    # vision page's table lists 1269x952 instead. Both cost 1,564 tokens and fit, so Claude resizes neither.
    assert resized_size(2000, 1500, *STANDARD) == (1270, 952)
    assert fits(1269, 952, *STANDARD)
    assert count_image_tokens(1270, 952) == count_image_tokens(1269, 952) == 1564


@pytest.mark.parametrize(
    ("size", "tokens"),
    [((200, 200), 64), ((1000, 1000), 1296), ((1075, 1520), 2145), ((1920, 1080), 2691), ((1449, 2576), 4784)],
)
def test_visual_tokens_match_the_documentation(size: tuple[int, int], tokens: int) -> None:
    assert count_image_tokens(*size) == tokens


SIDES = (1, 27, 28, 29, 500, 1449, 2576, 2577, 4000, 8064, 10_000)


@pytest.mark.parametrize("limits", [STANDARD, HIGH, (2000, 3000), (28, 1)])
def test_a_resized_size_always_fits_and_never_grows(limits: tuple[int, int]) -> None:
    for width in SIDES:
        for height in SIDES:
            new_width, new_height = resized_size(width, height, *limits)
            assert fits(new_width, new_height, *limits), (width, height)
            assert new_width <= width and new_height <= height, (width, height)
            if fits(width, height, *limits):
                assert (new_width, new_height) == (width, height)
