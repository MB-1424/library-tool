# Ported in part from V2 core/extraction.py at v2-final (4b243bb) in S-08 (R-25): the letter sets, _in_ranges and
# _count_scripts (V2 lines 649-666, 675-677 and 680-696) unchanged but for the en dashes of their comments, written as
# hyphens (ruff's ambiguous-Unicode rule allows only the flagged Arabic characters). The rule itself is new: §2's
# binary language rule (owner, 2026-10-29) replaces V2's _derive_language, its 15% "mixed" and the model fallback.
"""
libtool/extraction/language.py — a record's language, derived in code from its fields (CLAUDE_V3 §2; R-18).

Its one use is choosing Midad's Arabic or English cataloguing template, so the language is binary: (1) the main title
decides when one script holds at least DECIDING_SHARE of its Arabic and Latin letters; (2) otherwise college and
department, counted together, decide the same way; (3) otherwise it stays None and the reviewer picks. The title wins
over college and department; when both decide and disagree, the result carries a conflict for the language_conflict
flag (S-11). V2's "mixed" is never returned: it came from the parallel-language line inside V2's titles.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Language = Literal["arabic", "english"]

# A script decides when it holds at least this share of the Arabic and Latin letters (§2: a starting value, to be
# re-measured; a module constant until S-11 wires it into settings, R-23).
DECIDING_SHARE = 0.70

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


def _deciding_script(text: str) -> Language | None:
    """The script holding at least DECIDING_SHARE of the text's Arabic and Latin letters, or None (no letters, or
    neither script reaches the share). Division, not multiplication: an exact 70% compares equal to the constant."""
    arabic, latin = _count_scripts(text)
    letters = arabic + latin
    if not letters:
        return None
    if arabic / letters >= DECIDING_SHARE:
        return "arabic"
    if latin / letters >= DECIDING_SHARE:
        return "english"
    return None


def derive_language(
    title_main: str | None, college: str | None = None, department: str | None = None
) -> LanguageResult:
    """§2's three steps: the main title, then college and department together, then None for the reviewer."""
    by_title = _deciding_script(title_main or "")
    by_affiliation = _deciding_script(" ".join(part for part in (college, department) if part))
    if by_title is not None:
        return LanguageResult(by_title, 1, by_affiliation is not None and by_affiliation != by_title)
    if by_affiliation is not None:
        return LanguageResult(by_affiliation, 2, False)
    return LanguageResult(None, 3, False)
