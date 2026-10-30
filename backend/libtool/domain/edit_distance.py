# Ported from V2 eval/abstract_metric.py at v2-final (4b243bb) in S-08 (R-25): its levenshtein and cer_accuracy,
# unchanged, moved here so that S-23's correction telemetry can use them without eval tooling (MF-15); the scoring
# normalizers stay in evals/abstract_metric.py (R-17). The docstring is new except V2's source note (its lines 23-29,
# with V3 file names and one multiplication sign written as "x").
"""
libtool/domain/edit_distance.py — Levenshtein edit distance and 1 - CER accuracy, shared by the eval and the app.

LEVENSHTEIN SOURCE (asked for explicitly)
    A pure-Python two-row DP that we OWN and unit-test — not a C library. Reasoning:
    scoring is OFFLINE eval tooling over 15 items x ~2.6k chars (a few seconds, run
    once per eval and dwarfed by model-call time), so raw speed does not bind; owning
    it means zero new pinned dependency (CLAUDE_V1.md §9) and transparent, tested
    correctness. If it ever becomes a real bottleneck, swap rapidfuzz in behind
    `cer_accuracy` without changing any caller.
"""

from __future__ import annotations


def levenshtein(a: str, b: str) -> int:
    """Levenshtein edit distance (insert/delete/substitute each cost 1).

    Pure two-row dynamic program (see the module docstring for the source rationale).
    The shorter string drives the inner row to keep memory at O(min(len a, len b));
    edit distance is symmetric, so swapping the operands does not change the result.
    """
    if a == b:
        return 0
    # Keep `b` the shorter string → smaller inner rows.
    if len(a) < len(b):
        a, b = b, a
    lb = len(b)
    if lb == 0:
        return len(a)

    # previous[j] = edit distance between a[:i-1] and b[:j]; rebuilt row by row.
    previous = list(range(lb + 1))
    for i in range(1, len(a) + 1):
        current = [i] + [0] * lb
        ai = a[i - 1]
        for j in range(1, lb + 1):
            cost = 0 if ai == b[j - 1] else 1
            current[j] = min(previous[j] + 1, current[j - 1] + 1, previous[j - 1] + cost)
        previous = current
    return previous[lb]


def cer_accuracy(expected: str, actual: str) -> float:
    """1 - CER on ALREADY-NORMALISED operands, clamped to [0, 1].

    CER = Levenshtein(expected, actual) / len(expected); reported as 1 - CER so 1.0
    reads as "perfect", like every other accuracy number. Clamped because a much-
    longer garbage `actual` can drive raw CER above 1.
    """
    expected = expected or ""
    actual = actual or ""
    if not expected:
        # No reference text: a perfect score only if the actual is also empty.
        return 1.0 if not actual else 0.0
    return max(0.0, min(1.0, 1.0 - levenshtein(expected, actual) / len(expected)))
