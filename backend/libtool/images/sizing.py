"""Claude's image sizing rule (CLAUDE_V3.md 4.4; S-09): pure arithmetic, no Pillow.

`count_image_tokens` and `resized_size` are Claude's published reference implementation (section "Resize your image
before uploading" of Claude's vision-coordinates documentation, read 2026-10-30 and 2026-10-31: CLAUDE_V3_HISTORY.md
[DOC r11] and [DOC r13]). Changed: the inner `fits` is lifted to module level, so the pipeline checks its own output
with the same predicate, and the parameters have no defaults (the caller passes the slot's target, R-23).
An image that fits reaches Claude unresized, so `oversized_image: "error"` never fires (4.5).
"""

import math


def count_image_tokens(width: int, height: int) -> int:
    """Visual tokens consumed by an image: one token for each 28x28 pixel patch."""
    return math.ceil(width / 28) * math.ceil(height / 28)


def fits(w: int, h: int, max_edge: int, max_tokens: int) -> bool:
    """True when Claude leaves the image unresized: both edges, padded to 28, and its token cost within the limits."""
    return (
        math.ceil(w / 28) * 28 <= max_edge
        and math.ceil(h / 28) * 28 <= max_edge
        and count_image_tokens(w, h) <= max_tokens
    )


def resized_size(width: int, height: int, max_edge: int, max_tokens: int) -> tuple[int, int]:
    """The size Claude resizes an image to before padding.

    Images that already fit within the limits are returned unchanged. Returns (width, height).
    """
    if fits(width, height, max_edge, max_tokens):
        return (width, height)
    if height > width:
        resized_h, resized_w = resized_size(height, width, max_edge, max_tokens)
        return (resized_w, resized_h)

    # Binary search along the long edge for the largest aspect-preserving
    # size that fits.
    aspect_ratio = width / height
    lo, hi = 1, width  # lo always fits; hi never fits
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if fits(mid, max(round(mid / aspect_ratio), 1), max_edge, max_tokens):
            lo = mid
        else:
            hi = mid
    return (lo, max(round(lo / aspect_ratio), 1))
