"""
libtool/extraction/tatweel.py — tatweel (U+0640), the stroke that only stretches a printed word, and the catalogued text
fields (field-contract@v2, CLAUDE_V3 §2; owner, 2026-12-22, CLAUDE_V3_HISTORY_2026Q4.md [DOC r50]). A cataloguer never
types it, so compose.py removes it from title, author, supervisors, college and department where it removes tashkeel
(R-18): a model that copies the print and one that leaves it out give the same values, and ds@v2's references are
composed the same way. The model's parts, the abstract and the keywords keep theirs.

In a title the tatweel after a Hijri marker stays: there it is how the marker is written, not a stretched letter. The
marker is the heh year.py reads as one, standing as a word of its own or right after a number (a year of any length); a
heh that belongs to a word is none. The year field never comes here: year.py keeps each marker as printed.

A tatweel alone between spaces, which is how a dash is sometimes printed or read, goes with the space after it, so one
space is left and not two.
"""

import re

TATWEEL = "\u0640"
_LETTER = r"[^\W\d_]"  # tatweel is one to Unicode (category Lm)
_HIJRI_MARKER = f"(?<!{_LETTER})[\u0647\u06be]{TATWEEL}+(?!{_LETTER})"
_ALONE = rf"(?<!\S){TATWEEL}+\s+"
_EVERY = re.compile(f"{_ALONE}|{TATWEEL}+")
_BUT_A_MARKERS = re.compile(f"({_HIJRI_MARKER})|{_ALONE}|{TATWEEL}+")


def strip_tatweel(text: str, *, keep_hijri_marker: bool) -> str:
    """`text`, already without tashkeel, without its tatweel; a title keeps a Hijri marker's. Every other character
    stays as it was, in its place."""
    if keep_hijri_marker:
        return _BUT_A_MARKERS.sub(lambda found: found.group(1) or "", text)
    return _EVERY.sub("", text)
