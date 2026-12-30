"""How a job ends (S-21 AC-2; CLAUDE_V3 §4.4, §4.7), for every way its parts can come out."""

from itertools import product

import pytest

from libtool.jobs.states import JobCode, JobState, Outcome, Part, end_of

METADATA, FIRST, SECOND = Part("metadata"), Part("abstract", 1), Part("abstract", 2)
OUTCOMES: tuple[Outcome, ...] = ("ok", "failed", "suspect")
STOPPED = (None, *JobCode)
# By the parts of a component that are not ok, for a job that nobody cancelled: (metadata, abstract).
ENDS = {
    (False, False): JobState.SUCCEEDED,
    (False, True): JobState.PARTIAL,
    (True, False): JobState.PARTIAL,
    (True, True): JobState.FAILED,
}


@pytest.mark.parametrize("pages", [(FIRST,), (FIRST, SECOND)], ids=["one page", "two pages"])
def test_a_job_with_both_components(pages: tuple[Part, ...]) -> None:
    for metadata, *abstract in product(OUTCOMES, repeat=1 + len(pages)):
        outcomes = {METADATA: metadata} | dict(zip(pages, abstract, strict=True))
        expected = ENDS[metadata != "ok", bool({"failed", "suspect"} & set(abstract))]
        for stopped in STOPPED:
            end = JobState.CANCELLED if stopped is JobCode.CANCELLED else expected
            assert end_of(outcomes, stopped) is end, (outcomes, stopped)


@pytest.mark.parametrize("parts", [(METADATA,), (FIRST,), (FIRST, SECOND)], ids=["metadata", "a page", "two pages"])
def test_a_job_with_one_component_is_never_partial(parts: tuple[Part, ...]) -> None:
    for came_out in product(OUTCOMES, repeat=len(parts)):
        end = JobState.SUCCEEDED if set(came_out) == {"ok"} else JobState.FAILED
        assert end_of(dict(zip(parts, came_out, strict=True)), None) is end, came_out
