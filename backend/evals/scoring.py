"""
evals/scoring.py — the §3.2 scorers every eval shares (CLAUDE_V3 §3.2 and §3.4; the S-04 and S-12 specs): field_strict
and field_lenient per field with its edits and null-truth cases, the critical errors, per abstract page abstract_acc,
longest_deletion_run, word_recall and §3.4's catastrophic page-run checks, with the pooled accuracy, and edit_burden
over ds@v2's eight fields.

Pure: no I/O, no model call, no settings read here (the caller passes §2's language share). The normalization is for
scoring only (R-17), never for a stored value: L1 (evals/abstract_metric.py) drops every combining mark, shadda
included, so tashkeel never counts on either side (the tashkeel rule (c) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r31]),
while the alef-seated hamza and madda fold to a bare alef and the hamza on waw and yeh stays (decision 3 (a) of
[DOC r32], confirmed as decision 2 of [DOC r49]). A space beside a punctuation mark never counts either (decision 1 of
[DOC r49]), nor which decimal mark, a comma, an Arabic comma or U+066B, stands between two digits (decision 3 of
[DOC r51]; both the owner's, 2026-12-22): they made every metric but field_lenient @v2, then @v3. That one reads each
mark as a space, so none of its values changed and it stays @v1. The stored reports of S-04 and S-37 are @v1, S-12's
@v2, and none is ever compared with these (§3.2). Nothing here prints or logs a value (R-10).
"""

import functools
import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass

from evals.abstract_metric import (
    PUNCTUATION_MARKS,
    collapse_ws,
    drop_punctuation_spacing,
    fold_decimal_marks,
    normalize_basic,
    normalize_for_scoring,
)
from libtool.domain.edit_distance import levenshtein
from libtool.extraction.flags import Flag, FlagName
from libtool.extraction.language import deciding_script
from libtool.extraction.tashkeel import strip_tashkeel
from libtool.extraction.year import printed_years

# §3.4's catastrophic page-run checks (owner, 2026-10-23): below this accuracy, or a deletion run of this many reference
# words or more (about one line); an output shorter than this share of its reference, yet not empty, reads as
# summarised. Part of the metric definitions, versioned with them, never runtime tunables.
BELOW_ACCURACY = 0.5
DELETION_RUN_WORDS = 8
SUMMARY_SHARE = 0.5

# Each metric's name with its version, as reports and run records give it (§3.2): numbers of two versions are never
# compared.
METRICS = {
    "field_strict": "field_strict@v3",
    "field_lenient": "field_lenient@v1",
    "abstract_acc": "abstract_acc@v3",
    "longest_deletion_run": "longest_deletion_run@v3",
    "word_recall": "word_recall@v3",
    "edit_burden": "edit_burden@v3",
}
# edit_burden's eight fields (§3.2; the field contract's): the metadata call's, then the abstract calls'.
METADATA_BURDEN = ("title", "author", "supervisors", "year", "college", "department")
ABSTRACT_BURDEN = ("abstract", "keywords")

Value = str | Sequence[str] | None

# Every dash form read as a hyphen-minus by field_lenient@v1 (the minus sign is a symbol, not punctuation).
_DASHES = str.maketrans(dict.fromkeys("\u2010\u2011\u2012\u2013\u2014\u2015\u2212\ufe58\ufe63\uff0d", "-"))
_TATWEEL = "\u0640"
_MARKS = re.escape(PUNCTUATION_MARKS)
_WORD = re.compile(rf"[^\s{_MARKS}]*[{_MARKS}]+|[^\s{_MARKS}]+")
# The flags' fields that carry a record field's value, for the label-or-rank critical error.
_LABEL_FIELDS = {
    "author": "author",
    "supervisors": "supervisors",
    "title_main": "title",
    "title_subtitle": "title",
    "college_forms": "college",
    "department_forms": "department",
}


def _alike(a: str, b: str) -> int:
    """How many characters two texts begin with alike."""
    return next((at for at, (one, other) in enumerate(zip(a, b, strict=False)) if one != other), min(len(a), len(b)))


@functools.lru_cache(maxsize=16_384)
def distance(a: str, b: str) -> int:
    """libtool's Levenshtein distance, sooner: what both texts begin and end with never changes it, and a run's repeats
    often read a page alike, so a pair is aligned once and only between its first and last difference."""
    start = _alike(a, b)
    a, b = a[start:], b[start:]
    end = _alike(a[::-1], b[::-1])
    return levenshtein(a[: len(a) - end], b[: len(b) - end])


def _joined(value: Value) -> str:
    """A list's entries joined by a newline in printed order (§3.2); None or an empty list is ""."""
    if value is None:
        return ""
    return value if isinstance(value, str) else "\n".join(value)


def strict_operand(value: Value) -> str:
    """field_strict's operand: L1 (NFD, every combining mark dropped but the hamza on waw and yeh, NFC) with whitespace
    collapsed, punctuation spacing dropped and the decimal marks folded."""
    return fold_decimal_marks(drop_punctuation_spacing(collapse_ws(normalize_basic(_joined(value)))))


def plain_operand(value: Value) -> str:
    """edit_burden's operand without L1 (§3.2's diagnostic): every letter as printed, the alef's hamza included; what is
    never scored is still ignored: §2's tashkeel set, the encoding (NFC), whitespace runs, punctuation spacing and
    which decimal mark stands between two digits."""
    text = strip_tashkeel(unicodedata.normalize("NFC", _joined(value)))
    return fold_decimal_marks(drop_punctuation_spacing(collapse_ws(unicodedata.normalize("NFC", text))))


def lenient_operand(value: Value) -> str:
    """field_lenient@v1's operand: the strict operand with §3.2's field folds (K-78): tatweel dropped, every dash form a
    hyphen, every decimal digit its ASCII digit, punctuation (a dash, a slash, a colon, brackets, quotes, the Arabic
    comma) read as a space, letter case folded, whitespace collapsed again. Reading every mark as a space already
    ignored the spaces beside it and told no decimal mark from another, so the two rules change no value here."""
    text = strict_operand(value).replace(_TATWEEL, "").translate(_DASHES)
    chars = []
    for char in text:
        if char.isdecimal():
            chars.append(str(unicodedata.decimal(char)))
        elif unicodedata.category(char).startswith("P"):
            chars.append(" ")
        else:
            chars.append(char)
    return collapse_ws("".join(chars).casefold())


@dataclass(frozen=True)
class FieldScore:
    """One field of one item-run (§3.2): pooled (`scored`) or reported only (Q8 (a) of [DOC r33]), the strict and
    lenient matches, the edits between the strict operands and the reference's length there, and the null truths:
    `invented`, a value where the truth is null (a critical error), and `missed`, no value where the truth has one."""

    field: str
    scored: bool
    strict: bool
    lenient: bool
    edits: int
    reference_chars: int
    invented: bool
    missed: bool


def score_field(field: str, reference: Value, actual: Value, *, scored: bool) -> FieldScore:
    """`actual` against `reference` on both rulers; None and an empty list are the same null truth."""
    expected, output = strict_operand(reference), strict_operand(actual)
    return FieldScore(
        field=field,
        scored=scored,
        strict=expected == output,
        lenient=lenient_operand(reference) == lenient_operand(actual),
        edits=distance(expected, output),
        reference_chars=len(expected),
        invented=not expected and bool(output),
        missed=bool(expected) and not output,
    )


def wrong_year_digits(reference: str | None, actual: str | None) -> bool:
    """A critical error (§3.2): both name 4-digit years and the years differ, read as numbers in any digit script and in
    any order (the composition keeps the printed order and digits, R-17); a missing or invented year is no such
    error."""
    expected = sorted(year.value for year in printed_years(reference))
    output = sorted(year.value for year in printed_years(actual))
    return bool(expected) and bool(output) and expected != output


def label_errors(flags: Iterable[Flag]) -> frozenset[str]:
    """The record fields whose value holds a label word, an academic title or a rank: a critical error (§3.2), read from
    the label_leak flags that flags.py sets on the extraction's parts."""
    return frozenset(
        _LABEL_FIELDS[flag.field] for flag in flags if flag.name is FlagName.LABEL_LEAK and flag.field in _LABEL_FIELDS
    )


def page_operand(header: str | None, text: str | None, keywords: str | None) -> str:
    """A page as ds@v1's references hold it, the whole page (§3.1): its header, text and keywords, top to bottom, joined
    with a newline (the S-04 spec); "" when the call returned none of them."""
    return "\n".join(part for part in (header, text, keywords) if part)


@dataclass(frozen=True)
class PageScore:
    """One abstract page-run (or the two pages of 05 or 12 joined, which ds@v1 cannot split): abstract_acc (None when
    both sides are empty), the edits and reference characters behind the pooled accuracy, longest_deletion_run in
    words, word_recall (None without reference words), and §3.4's catastrophic checks that fired."""

    accuracy: float | None
    edits: int
    reference_chars: int
    deletion_run: int
    word_recall: float | None
    catastrophic: tuple[str, ...]


def score_page(reference: str | None, output: str | None, *, looped: bool, deciding_share: float) -> PageScore:
    """`output` against `reference` on L1 and L2 (abstract_metric's operands). `looped` is the page's
    abstract_repetition flag; `deciding_share` is §2's language share, by which a page in the other script reads as
    translated. The checks: empty, below_half and deletion_run (counted per run, §3.4), translated, summarised and
    looped (zero tolerance)."""
    expected, actual = normalize_for_scoring(reference), normalize_for_scoring(output)
    expected_words, actual_words = word_tokens(expected), word_tokens(actual)
    edits = distance(expected, actual)
    # abstract_metric.abstract_cer_accuracy on the same operands, from the edits already counted (tested equal to it).
    accuracy = max(0.0, 1.0 - edits / len(expected)) if expected else 0.0 if actual else None
    run = longest_deletion_run(expected_words, actual_words)
    checks = []
    if expected and not actual:
        checks.append("empty")
    if expected and accuracy is not None and accuracy < BELOW_ACCURACY:
        checks.append("below_half")
    if run >= DELETION_RUN_WORDS:
        checks.append("deletion_run")
    scripts = {deciding_script(text, deciding_share=deciding_share) for text in (expected, actual)}
    if None not in scripts and len(scripts) == 2:
        checks.append("translated")
    if expected and actual and len(actual) < SUMMARY_SHARE * len(expected):
        checks.append("summarised")
    if looped:
        checks.append("looped")
    return PageScore(
        accuracy=accuracy,
        edits=edits,
        reference_chars=len(expected),
        deletion_run=run,
        word_recall=word_recall(expected_words, actual_words),
        catastrophic=tuple(checks),
    )


def word_tokens(operand: str) -> list[str]:
    """An operand's words for the word metrics: one ends at whitespace or after a run of punctuation marks, whose own
    spaces the operand dropped, so "alpha, beta" and "alpha ,beta" are the same two words and dropping joins none."""
    return _WORD.findall(operand)


def longest_deletion_run(reference: Sequence[str], output: Sequence[str]) -> int:
    """longest_deletion_run: the longest run of consecutive reference words that a word-level Levenshtein alignment
    deletes (a substitution is no deletion); it finds a dropped line. The alignment is traced back preferring a match
    or substitution, then a deletion, then an insertion, so equal-cost alignments resolve the same way every time."""
    rows, columns = len(reference), len(output)
    distance = [[0] * (columns + 1) for _ in range(rows + 1)]
    for row in range(rows + 1):
        distance[row][0] = row
    for column in range(columns + 1):
        distance[0][column] = column
    for row in range(1, rows + 1):
        for column in range(1, columns + 1):
            cost = 0 if reference[row - 1] == output[column - 1] else 1
            distance[row][column] = min(
                distance[row - 1][column - 1] + cost, distance[row - 1][column] + 1, distance[row][column - 1] + 1
            )
    deleted = [False] * rows
    row, column = rows, columns
    while row > 0 or column > 0:
        if row and column:
            cost = 0 if reference[row - 1] == output[column - 1] else 1
            if distance[row][column] == distance[row - 1][column - 1] + cost:
                row, column = row - 1, column - 1
                continue
        if row and distance[row][column] == distance[row - 1][column] + 1:
            deleted[row - 1] = True
            row -= 1
        else:
            column -= 1
    longest = current = 0
    for gone in deleted:
        current = current + 1 if gone else 0
        longest = max(longest, current)
    return longest


def word_recall(reference: Sequence[str], output: Sequence[str]) -> float | None:
    """word_recall (diagnostic): the share of the reference's word tokens found in the output, as multisets; one
    wrong character makes a word missing, so it is never gated on an absolute number (§3.2)."""
    if not reference:
        return None
    found = Counter(reference) & Counter(output)
    return sum(found.values()) / len(reference)


def pooled_accuracy(pages: Iterable[PageScore]) -> float | None:
    """ "Pooled" (§3.2): 1 - total edits over total reference characters, at least 0; None without reference text."""
    scores = list(pages)
    characters = sum(page.reference_chars for page in scores)
    if not characters:
        return None
    return max(0.0, 1.0 - sum(page.edits for page in scores) / characters)


@dataclass(frozen=True)
class EditBurden:
    """edit_burden of one item (§3.2, the primary metric): the characters a librarian must change in the metadata
    fields and in the abstract with its keywords, and both again without L1 (`plain`, a diagnostic)."""

    metadata: int
    abstract: int
    metadata_plain: int
    abstract_plain: int

    @property
    def total(self) -> int:
        return self.metadata + self.abstract

    @property
    def total_plain(self) -> int:
        return self.metadata_plain + self.abstract_plain


def edit_burden(reference: Mapping[str, Value], output: Mapping[str, Value]) -> EditBurden:
    """edit_burden of `output` against `reference` over the eight fields, each field its own Levenshtein distance; a
    field the output lacks is typed in full. An item-run of one component passes that component's fields alone, on both
    sides, so the other part is 0 and S-15 adds the parts of a configuration."""

    def edits(names: Sequence[str], operand: Callable[[Value], str]) -> int:
        return sum(distance(operand(reference.get(name)), operand(output.get(name))) for name in names)

    return EditBurden(
        metadata=edits(METADATA_BURDEN, strict_operand),
        abstract=edits(ABSTRACT_BURDEN, strict_operand),
        metadata_plain=edits(METADATA_BURDEN, plain_operand),
        abstract_plain=edits(ABSTRACT_BURDEN, plain_operand),
    )
