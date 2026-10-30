# Ported from V2 core/duplicates.py at v2-final (4b243bb) in S-08 (R-25). Unchanged except this header, the `typing`
# import, the `dict` type arguments mypy --strict needs, ruff format's layout of _LETTER_MAP and V3 file names. The
# docstring keeps V2's other names: V3's records storage (V2's core/database.py) and duplicate check are S-23's, and
# the warning banner (V2's app.py, its Stage 4 review screen) is S-28's review screen.
"""
libtool/records/duplicates.py — V2 Step 11: "have we catalogued this item before?"

PURE FUNCTIONS ONLY — no database, no Streamlit, no I/O. Storage lives in
core/database.py and the warning banner lives in app.py; this module just answers
"do these two title+author pairs describe the same physical item?" so the rule can
be unit-tested on its own. (Same split as libtool/auth/passwords.py: pure logic here, I/O there.)

WHY NOT A PLAIN EQUALITY CHECK
------------------------------
CLAUDE_V2.md Step 11 words the rule as "the same title+author already exists", but
a literal string match is the wrong tool for THIS input, because the strings being
compared are not typed twice by a human — they are two independent AI
transcriptions of the same printed page, and the model does not produce the same
characters twice. Measured on the project's own database, where records 7 and 8
are the same two theses as records 5 and 6, re-photographed and re-extracted:

    pair    title similarity   author similarity   literal match?
    5 <-> 7      1.0000             1.0000           yes
    6 <-> 8      0.9962             1.0000           NO  <- "Saudi Arabia"/"Saudi Arbia"
    closest
    non-dup      0.3442             0.7297           no

A literal check therefore misses half the real duplicates in the real data. The
gap between a true duplicate (>=0.996) and the nearest unrelated pair (0.344) is
enormous, so the threshold below is not a delicate tuning decision — anything from
roughly 0.4 to 0.99 gives the same answer on this data. 0.90 is chosen as a round
number in the middle of that gap, far from both sides.

Note the closest non-duplicate pair scores 0.73 on AUTHOR alone (two long Arabic
names that share several components). That is exactly why BOTH fields must clear
the bar: an author-only or title-only rule would produce false alarms that a
combined rule does not.

This is a CAUTION, never a block. It runs on the Stage 4 review screen and only
tells the operator to look; the human gate still decides.
"""

from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher
from typing import Any

# Both title AND author must reach this similarity for a pair to be flagged.
# See the module docstring for the measurement this number sits in the middle of.
DUPLICATE_THRESHOLD = 0.90

# Arabic combining marks (harakat) and the tatweel elongation character. These
# carry no identity — the same title may be typeset with or without them, and OCR
# adds and drops them freely — so they are removed before comparing.
_DIACRITICS_RE = re.compile(r"[ؐ-ًؚ-ٰٟۖ-ۭـ]")

# Anything that is not a letter, digit or whitespace: Arabic and Latin punctuation,
# brackets, quotes, dashes. Replaced with a space (not deleted) so "أ.ب" does not
# collapse into a single token that "أ ب" would fail to match.
_PUNCTUATION_RE = re.compile(r"[^\w\s]", re.UNICODE)

# Any whitespace run — including the newlines the model puts between the Arabic
# and English halves of a bilingual title — becomes one plain space.
_WHITESPACE_RE = re.compile(r"\s+")

# Arabic-Indic (٠-٩) and Extended/Persian Arabic-Indic (۰-۹) digits -> ASCII, so a
# year or edition number written in either script compares equal.
_DIGIT_MAP = {
    **{ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")},
    **{ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")},
}

# Letter forms that OCR and typists use interchangeably in Arabic. Folding them is
# standard practice for Arabic text matching (it is what library catalogues and
# search engines do) and it never merges two genuinely different theses — it only
# removes spelling variation of the same word.
_LETTER_MAP = str.maketrans(
    {
        "أ": "ا",
        "إ": "ا",
        "آ": "ا",
        "ٱ": "ا",  # hamza-carrying alef -> bare alef
        "ة": "ه",  # teh marbuta -> heh
        "ى": "ي",  # alef maksura -> yeh
        "ؤ": "و",
        "ئ": "ي",  # hamza on waw/yeh -> the carrier
    }
)


def normalize(text: str | None) -> str:
    """Reduce a title or author to the form used for comparison.

    Strips everything that varies between two transcriptions of the same page
    without changing which item it is: Unicode form, digit script, Arabic
    diacritics and tatweel, letter-shape variants, punctuation, line breaks,
    repeated spaces, and Latin letter case.

    Returns an empty string for None/blank input, which callers treat as
    "not enough information to compare" rather than "matches everything".
    """
    if not text:
        return ""
    # NFKC first: folds presentation forms and compatibility ligatures so the
    # later per-character maps see ordinary code points.
    result = unicodedata.normalize("NFKC", str(text)).translate(_DIGIT_MAP)
    result = _DIACRITICS_RE.sub("", result)
    result = result.translate(_LETTER_MAP)
    result = _PUNCTUATION_RE.sub(" ", result)
    result = _WHITESPACE_RE.sub(" ", result).strip()
    # casefold (not lower) so the English halves of bilingual titles compare
    # correctly; it is a no-op on Arabic, which is caseless.
    return result.casefold()


def similarity(left: str | None, right: str | None) -> float:
    """Similarity of two strings after normalization, from 0.0 to 1.0.

    Exposed (and unit-tested) on its own so the threshold decision above can be
    re-measured against real records at any time.
    """
    left_norm, right_norm = normalize(left), normalize(right)
    if not left_norm or not right_norm:
        return 0.0
    return SequenceMatcher(None, left_norm, right_norm).ratio()


def _similar_enough(left_norm: str, right_norm: str, threshold: float) -> bool:
    """Fast 'do these two ALREADY-NORMALIZED strings clear `threshold`?'.

    SequenceMatcher.ratio() is O(n*m), which is fine for one pair and wasteful
    across a whole summer's worth of records on every keystroke of the review
    screen. difflib provides two cheap upper bounds on the real ratio —
    real_quick_ratio() (lengths only) and quick_ratio() (character multiset) — so
    a pair that cannot possibly clear the threshold is rejected without ever
    running the expensive comparison. The answer is identical either way; only the
    cost changes.
    """
    if not left_norm or not right_norm:
        return False
    matcher = SequenceMatcher(None, left_norm, right_norm)
    if matcher.real_quick_ratio() < threshold:
        return False
    if matcher.quick_ratio() < threshold:
        return False
    return matcher.ratio() >= threshold


def find_duplicates(
    title: str | None,
    author: str | None,
    records: list[dict[str, Any]],
    *,
    threshold: float = DUPLICATE_THRESHOLD,
    exclude_id: int | None = None,
) -> list[dict[str, Any]]:
    """Return the already-stored records that look like the same item.

    Args:
        title: The title currently in the review screen.
        author: The author currently in the review screen.
        records: Previously saved records; each needs at least "title", "author"
            and "id". They are returned untouched, so the caller keeps whatever
            display fields it put on them.
        threshold: Similarity both fields must reach. Defaults to
            DUPLICATE_THRESHOLD; a parameter so tests can probe the boundary.
        exclude_id: A record id to skip — so a record being re-checked never
            reports itself as its own duplicate.

    Returns:
        The matching records in the order given (the caller sorts newest-first),
        or an empty list. An empty title OR an empty author returns nothing at
        all: with one field blank the rule would degrade to a single-field match,
        which the module docstring shows produces false alarms.
    """
    title_norm, author_norm = normalize(title), normalize(author)
    if not title_norm or not author_norm:
        return []

    matches = []
    for record in records:
        if exclude_id is not None and record.get("id") == exclude_id:
            continue
        # Author is compared FIRST because it is much the shorter string, and in
        # practice almost no two records share an author — so this one cheap test
        # rejects nearly every row before the long title comparison is reached.
        if not _similar_enough(author_norm, normalize(record.get("author")), threshold):
            continue
        if not _similar_enough(title_norm, normalize(record.get("title")), threshold):
            continue
        matches.append(record)
    return matches
