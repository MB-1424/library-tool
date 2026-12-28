"""Session guards. An implicit text encoding must fail the run (R-27), so pytest refuses to start without the flag. And
a test whose name Windows cannot take fails on every system, not in the Windows job alone."""

import sys

import pytest

# Before each test pytest writes the test's name into this environment variable, and Python on Windows refuses to set
# more than 32,767 characters, the variable's own name and "=" included. A long value in `parametrize` becomes a part of
# the test's name, unless the case has an `id`.
_WINDOWS_LIMIT = 32_767
_LONGEST_FORM = "PYTEST_CURRENT_TEST={} (teardown)"


def pytest_configure(config: pytest.Config) -> None:
    if not sys.flags.warn_default_encoding:
        raise pytest.UsageError("run the tests as `python -X warn_default_encoding -m pytest` (R-27)")


@pytest.hookimpl(tryfirst=True)
def pytest_runtest_setup(item: pytest.Item) -> None:
    length = len(_LONGEST_FORM.format(item.nodeid))
    if length > _WINDOWS_LIMIT:
        pytest.fail(f"Windows cannot take this test's name ({length:,} characters): give the case an id", pytrace=False)
