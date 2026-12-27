"""What the log says about an error that nobody expected (S-18 AC-10; R-16): types and places, never a text."""

import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from pydantic import TypeAdapter

from libtool.observability import faults
from libtool.observability.faults import fault

HIDDEN = "/Users/synthetic/a path, a key and a record"


def _fails() -> None:
    raise KeyError(HIDDEN)


def _fails_by_another() -> None:
    try:
        _fails()
    except KeyError as error:
        raise ValueError(HIDDEN) from error


def _seen(call: Callable[[], None]) -> list[tuple[object, list[str]]]:
    """Each error's type and the names of the functions it came through."""
    with pytest.raises(Exception) as caught:
        call()
    told = fault(caught.value)
    assert HIDDEN not in repr(told)
    return [(one["error"], re.findall(r":\d+ (\w+)", str(one["at"]))) for one in told]


def test_an_error_and_its_cause_are_told_by_type_and_place() -> None:
    assert _seen(_fails_by_another) == [
        ("ValueError", ["_seen", "_fails_by_another"]),
        ("KeyError", ["_fails_by_another", "_fails"]),
    ]


def test_only_our_own_files_are_places_and_the_last_one_wherever_it_is() -> None:
    with pytest.raises(Exception) as caught:
        TypeAdapter(dict[str, int], config={"arbitrary_types_allowed": True}).validate_json(HIDDEN)
    [told] = fault(caught.value)
    places = str(told["at"]).split(", ")
    assert places[0].startswith("['tests/unit/test_faults.py:") or places[0].startswith("['tests\\\\unit")
    assert len(places) == 2
    assert "site-packages" in places[1]


def test_a_package_is_no_file_of_ours_though_the_environment_lies_in_our_folder() -> None:
    package = Path(faults.__file__).parents[2] / ".venv" / "site-packages" / "synthetic.py"
    space: dict[str, Any] = {"fails": _fails}
    exec(compile("def calls():\n    fails()\n", str(package), "exec"), space)  # noqa: S102 - this test's own text
    assert _seen(space["calls"]) == [("KeyError", ["_seen", "_fails"])]


def test_a_group_tells_each_of_its_errors() -> None:
    def fails() -> None:
        raise ExceptionGroup(HIDDEN, [ValueError(HIDDEN), KeyError(HIDDEN)])

    assert _seen(fails) == [("ExceptionGroup", ["_seen", "fails"]), ("ValueError", []), ("KeyError", [])]


def test_errors_that_name_each_other_as_their_cause_come_to_an_end() -> None:
    first, second = ValueError(HIDDEN), KeyError(HIDDEN)
    first.__cause__, second.__cause__ = second, first
    assert len(fault(first)) == 10
