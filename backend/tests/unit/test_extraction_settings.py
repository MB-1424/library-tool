"""The [extraction] settings (S-11 AC-1): the committed table loads, and each missing or invalid value is refused
with CONFIG_INVALID naming the setting, never the value (R-23). The helper and the valid tables come from
test_settings.py."""

from pathlib import Path

import pytest
from test_settings import BACKEND, EXTRACTION, _load

from libtool.settings import SettingsError, load_settings

METADATA = '[extraction.metadata]\nmodel = "claude-sonnet-5-5"\neffort = "medium"\nthinking = "adaptive"\n'
ABSTRACT = '[extraction.abstract]\nmodel = "claude-sonnet-5-5"\n'


def test_committed_extraction_table_loads() -> None:
    extraction = load_settings(BACKEND / "settings.toml", None, {}).extraction
    # §2's share, until S-11 a module constant (S7 of [DOC r9]); both calls as the owner chose them in S-15 (D-36).
    assert extraction.language_deciding_share == 0.70
    for component in (extraction.metadata, extraction.abstract):
        assert (component.model, component.effort, component.thinking) == ("claude-opus-5-5", "low", "adaptive")
        assert component.max_tokens == 4_000  # over twice S-15's longest output (decision 2 (a) of [DOC r60])
    flags = extraction.flags
    assert (flags.page_min_chars, flags.page_max_chars, flags.repeat_words, flags.repeat_times) == (100, 6_000, 8, 3)
    assert (flags.hijri_years, flags.gregorian_years) == ([1300, 1500], [1900, 2100])
    assert flags.two_languages_min_share == 0.10  # decision 1 of [DOC r30]


def test_the_table_is_required(tmp_path: Path) -> None:
    with pytest.raises(SettingsError, match="extraction: Field required"):
        _load(tmp_path, extraction="")


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        # A model without a row in the price table, or not a model id at all: refused before any call (4.5, 4.11).
        (METADATA, METADATA.replace("sonnet", "opus"), "extraction: Value error, metadata.model: needs a row"),
        (ABSTRACT, ABSTRACT.replace("claude-sonnet-5-5", "Sonnet Five"), "abstract.model: needs a row"),
        ('effort = "medium"', 'effort = "extreme"', "extraction.metadata.effort: Input should be 'low', 'medium'"),
        ('thinking = "adaptive"', 'thinking = "off"', "extraction.metadata.thinking: Input should be 'adaptive' or"),
        # The contract refuses between_tools off Sonnet or at effort xhigh or max (F7 of [S-36 FINDINGS]).
        (
            'effort = "medium"\nthinking = "adaptive"',
            'effort = "xhigh"\nthinking = "between_tools"',
            "extraction.metadata: Value error, between_tools thinking is for a Sonnet model at effort low, medium",
        ),
        ("max_tokens = 16_000", "max_tokens = 0", "extraction.metadata.max_tokens: Input should be greater than or"),
        (
            "max_tokens = 16_000",
            "max_tokens = 21_334",
            "metadata.max_tokens: Input should be less than or equal to 21333",
        ),
        (
            "max_tokens = 16_000",
            "max_tokens = '16000'",
            "extraction.metadata.max_tokens: Input should be a valid integer",
        ),
        # temperature, top_p and top_k are never sent (4.5): an unknown key is refused, never ignored.
        ("max_tokens = 16_000", "max_tokens = 16_000\ntemperature = 0", "metadata.temperature: Extra inputs are not"),
        ("share = 0.70", "share = 0.5", "extraction.language_deciding_share: Input should be greater than 0.5"),
        ("share = 0.70", "share = 1.5", "extraction.language_deciding_share: Input should be less than or equal to 1"),
        ("page_max_chars = 6_000", "page_max_chars = 50", "extraction.flags: Value error, needs page_min_chars <"),
        ("repeat_times = 3", "repeat_times = 1", "extraction.flags.repeat_times: Input should be greater than or"),
        ("hijri_years = [1300, 1500]", "hijri_years = [1500, 1300]", "extraction.flags: Value error, needs 4-digit"),
        ("gregorian_years = [1900, 2100]", "gregorian_years = [1400, 2100]", "extraction.flags: Value error, needs"),
        ("hijri_years = [1300, 1500]", "hijri_years = [1300]", "extraction.flags.hijri_years: List should have at"),
        # The smaller script's share of a page's letters: above 0, and never above one half (decision 1 of [DOC r30]).
        ("min_share = 0.10", "min_share = 0", "extraction.flags.two_languages_min_share: Input should be greater than"),
        ("min_share = 0.10", "min_share = 0.6", "flags.two_languages_min_share: Input should be less than or equal"),
        ("min_share = 0.10", "min_share = '0.1'", "flags.two_languages_min_share: Input should be a valid number"),
    ],
)
def test_invalid_values_are_refused_by_name(tmp_path: Path, old: str, new: str, expected: str) -> None:
    assert old in EXTRACTION
    with pytest.raises(SettingsError) as raised:
        _load(tmp_path, extraction=EXTRACTION.replace(old, new, 1))
    assert raised.value.code == "CONFIG_INVALID"
    assert expected in str(raised.value)
    assert "Sonnet Five" not in str(raised.value)  # the setting is named, never the value (R-23)
