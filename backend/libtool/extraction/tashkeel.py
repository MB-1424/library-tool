"""
libtool/extraction/tashkeel.py — Arabic diacritics (tashkeel) and the catalogued metadata fields (CLAUDE_V3 §2; the
tashkeel rule of CLAUDE_V3_HISTORY_2026Q4.md [DOC r31], owner, 2026-11-14). Midad's catalogued fields carry none, so
compose.py removes them from title, author, supervisors, year, college and department as it composes them (R-18), and a
model that copies the print faithfully gives the same values as one that leaves them out. The model's parts keep what
it returned; the abstract and the keywords keep theirs. Tashkeel is never an accuracy criterion either (§3.2), so the
scorers will ignore this same set on both sides.

The set: fathatan, dammatan, kasratan, fatha, damma, kasra, shadda and sukun (U+064B-U+0652), and the superscript
("dagger") alef (U+0670), a vowel sign of Unicode category Mn despite its name, which unvocalized print never shows.
Outside it, never touched: every letter; the hamza forms, including maddah above and hamza above and below
(U+0653-U+0655), which decomposed text uses for the alef, waw and yeh hamza forms, and the wavy hamza below (U+065F);
the vowel signs of other orthographies (U+0656-U+065E); the Quranic annotation signs (U+0610-U+061A, U+06D6-U+06ED).
Tatweel (U+0640) is no tashkeel and stays here too: tatweel.py takes it out of every one of these fields but the year.
"""

# The code points removed, in code-point order.
TASHKEEL: tuple[int, ...] = (*range(0x064B, 0x0653), 0x0670)
_REMOVED: dict[int, None] = dict.fromkeys(TASHKEEL)


def strip_tashkeel(text: str) -> str:
    """`text` without the code points of TASHKEEL; every other character stays as it was, in its place."""
    return text.translate(_REMOVED)
