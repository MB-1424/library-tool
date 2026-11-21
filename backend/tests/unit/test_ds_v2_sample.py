"""`sample` (S-12 AC-7; the ds@v2 method's point 3 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r41]; Q5 (a) of [DOC r42]): 3
distinct pages of 18 from the seed of the two drafts' SHA-256, the same for the same drafts, drawn once and never
redrawn. Every draft here is synthetic, in a temporary folder (R-10)."""

import json
from pathlib import Path

import pytest
from ds_v2_synthetic import build, draft, edited

from evals.ds_v2 import SESSIONS, drafts_sha256
from evals.ds_v2.sample import SAMPLE_NAME, SampleError, draw, load_sample, page_ids, seed_of, take_sample

PAGES = [f"item{n:02d}/abstract{k}.jpg" for n in range(1, 13) for k in (1, 2) if k == 1 or n in (1, 5, 6, 8, 9, 12)]
EIGHTEEN = {item: ["inner.jpg", "cover.jpg"] for item in (f"item{n:02d}" for n in range(1, 16))}
for name in PAGES:
    EIGHTEEN[name.split("/")[0]].append(name.split("/")[1])


def test_three_distinct_pages_of_eighteen_the_same_for_the_same_seed() -> None:
    assert len(PAGES) == 18
    seed = seed_of({"fable": "a" * 64, "opus": "b" * 64})
    drawn = draw(seed, PAGES)
    assert len(drawn) == len(set(drawn)) == 3 and set(drawn) <= set(PAGES)
    assert draw(seed, list(reversed(PAGES))) == drawn  # the order the pages come in does not matter
    others = {draw(seed_of({"fable": f"{n:064x}", "opus": "b" * 64}), PAGES) for n in range(12)}
    assert len(others) > 1  # another seed, another sample


def test_the_seed_is_the_two_drafts_sha256_in_the_sessions_order() -> None:
    assert seed_of({"fable": "a" * 64, "opus": "b" * 64}) != seed_of({"fable": "b" * 64, "opus": "a" * 64})
    with pytest.raises(SampleError):
        draw("seed", PAGES[:2])


def test_the_sample_is_drawn_once_from_the_drafts_on_disk(tmp_path: Path) -> None:
    layout = build(tmp_path, EIGHTEEN)
    assert page_ids(layout.local) == sorted(PAGES)
    sample = take_sample(layout.local)
    assert sample.drafts == {session: drafts_sha256(layout.local, session) for session in SESSIONS}
    assert sample.seed == seed_of(sample.drafts) and sample.pages == draw(sample.seed, PAGES)
    assert take_sample(layout.local) == sample == load_sample(layout.local)
    record = json.loads((layout.local / SAMPLE_NAME).read_text(encoding="utf-8"))
    assert record["pages"] == list(sample.pages) and "Sentinel" not in json.dumps(record)


def test_drafts_that_changed_after_the_draw_are_refused(tmp_path: Path) -> None:
    layout = build(tmp_path, EIGHTEEN)
    take_sample(layout.local)
    changed = edited(draft("opus", "item03", EIGHTEEN["item03"]), model="Claude Opus 5.5 (again)")
    (layout.local / "opus" / "drafts" / "item03.json").write_text(json.dumps(changed), encoding="utf-8")
    with pytest.raises(SampleError, match="never redrawn"):
        take_sample(layout.local)
