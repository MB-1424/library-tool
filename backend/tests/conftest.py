"""Session guard: an implicit text encoding must fail the run (R-27), so pytest refuses to start without the flag."""

import sys

import pytest


def pytest_configure(config: pytest.Config) -> None:
    if not sys.flags.warn_default_encoding:
        raise pytest.UsageError("run the tests as `python -X warn_default_encoding -m pytest` (R-27)")
