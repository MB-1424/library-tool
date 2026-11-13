# Ported in part from V2 core/extraction.py at v2-final (4b243bb) in S-08 (R-25): the letter sets, _in_ranges and
# _count_scripts (V2 lines 649-666, 675-677 and 680-696) unchanged but for the en dashes of their comments, written as
# hyphens (ruff's ambiguous-Unicode rule allows only the flagged Arabic characters). The rule itself is new: §2's
# binary language rule (owner, 2026-10-29) replaces V2's _derive_language, its 15% "mixed" and the model fallback.
"""
libtool/extraction/language.py — a record's language, derived in code from its fields (CLAUDE_V3 §2; R-18).

Its one use is choosing Midad's Arabic or English cataloguing template, so the language is binary: (1) the main title
decides when one script holds at least the deciding share (settings' [extraction], 0.70†) of its Arabic and Latin
letters; (2) otherwise college and department, counted together, decide the same way; (3) otherwise it stays None and
the reviewer picks. The title wins over college and department; when both decide and disagree, the result carries a
conflict for the language_conflict flag. V2's "mixed" is never returned: it came from the parallel-language line inside
V2's titles. S-11 adds `deciding_script` for the compositions, `has_foreign_letters` for the foreign_script flag and
`minority_share` for the two_languages_on_page flag.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Language = Literal["arabic", "english"]

# Unicode blocks that hold Arabic-SCRIPT letters. Combined with str.isalpha()
# below, this counts only real letters — Arabic-Indic DIGITS (U+0660-U+0669,
# U+06F0-U+06F9) and Arabic punctuation are excluded from the language decision.
_ARABIC_LETTER_RANGES = (
    (0x0600, 0x06FF),  # Arabic
    (0x0750, 0x077F),  # Arabic Supplement
    (0x08A0, 0x08FF),  # Arabic Extended-A
    (0xFB50, 0xFDFF),  # Arabic Presentation Forms-A
    (0xFE70, 0xFEFF),  # Arabic Presentation Forms-B
)

# Latin letter blocks: basic ASCII A-Z/a-z plus the Latin-1/Extended ranges that
# cover accented European letters. The same isalpha() gate excludes digits/symbols.
_LATIN_LETTER_RANGES = (
    (0x0041, 0x005A),  # A-Z
    (0x0061, 0x007A),  # a-z
    (0x00C0, 0x024F),  # Latin-1 Supplement + Latin Extended-A/B
)

# Letters that are no other script (S-11, the foreign_script flag only; the counting above is V2's, unchanged): the
# spacing modifier letters and Latin Extended Additional of a romanized Arabic name, such as its ayn or its dotted h.
_TRANSLITERATION_RANGES = (
    (0x02B0, 0x02FF),  # Spacing Modifier Letters
    (0x1E00, 0x1EFF),  # Latin Extended Additional
)


def _in_ranges(code: int, ranges: tuple[tuple[int, int], ...]) -> bool:
    """True if a codepoint falls inside any (low, high) range in `ranges`."""
    return any(low <= code <= high for low, high in ranges)


def _count_scripts(text: str) -> tuple[int, int]:
    """Count Arabic-script and Latin-script LETTERS in `text` → (arabic, latin).

    Only characters that are alphabetic AND fall in the Arabic/Latin blocks are
    counted; digits (including Arabic-Indic), spaces, and punctuation are ignored,
    so the language decision rests on letters alone.
    """
    arabic = latin = 0
    for ch in text:
        if not ch.isalpha():
            continue
        code = ord(ch)
        if _in_ranges(code, _ARABIC_LETTER_RANGES):
            arabic += 1
        elif _in_ranges(code, _LATIN_LETTER_RANGES):
            latin += 1
    return arabic, latin


@dataclass(frozen=True)
class LanguageResult:
    """The derived language, the step of §2's rule that decided it (3: nothing did) and whether college and department
    decided the other script (the language_conflict flag)."""

    language: Language | None
    step: Literal[1, 2, 3]
    conflict: bool


def deciding_script(text: str, *, deciding_share: float) -> Language | None:
    """The script holding at least `deciding_share` of the text's Arabic and Latin letters, or None (no letters, or
    neither script reaches the share). Division, not multiplication: an exact 70% compares equal to the share."""
    arabic, latin = _count_scripts(text)
    letters = arabic + latin
    if not letters:
        return None
    if arabic / letters >= deciding_share:
        return "arabic"
    if latin / letters >= deciding_share:
        return "english"
    return None


def minority_share(text: str) -> float:
    """The smaller of the text's Arabic and Latin letter counts as a share of both: 0 for a text in one script (or
    none), about one half for a text that holds both about equally (the two_languages_on_page flag, 4.4)."""
    arabic, latin = _count_scripts(text)
    letters = arabic + latin
    return min(arabic, latin) / letters if letters else 0.0


def has_foreign_letters(text: str) -> bool:
    """True when a letter belongs to neither Arabic nor Latin script, such as Hebrew or Greek (foreign_script, 4.4)."""
    ranges = _ARABIC_LETTER_RANGES + _LATIN_LETTER_RANGES + _TRANSLITERATION_RANGES
    return any(ch.isalpha() and not _in_ranges(ord(ch), ranges) for ch in text)


def derive_language(
    title_main: str | None, college: str | None = None, department: str | None = None, *, deciding_share: float
) -> LanguageResult:
    """§2's three steps: the main title, then college and department together, then None for the reviewer."""
    by_title = deciding_script(title_main or "", deciding_share=deciding_share)
    by_affiliation = deciding_script(
        " ".join(part for part in (college, department) if part), deciding_share=deciding_share
    )
    if by_title is not None:
        return LanguageResult(by_title, 1, by_affiliation is not None and by_affiliation != by_title)
    if by_affiliation is not None:
        return LanguageResult(by_affiliation, 2, False)
    return LanguageResult(None, 3, False)
