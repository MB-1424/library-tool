"""What a log line says about an error that nobody expected (S-18; R-16): the type of each error and the places it came
through, never its text, which may hold a path, a key or a record."""

import os
import traceback
from collections.abc import Iterator
from itertools import islice
from pathlib import Path

_BACKEND = f"{Path(__file__).parents[2]}{os.sep}"


def fault(error: BaseException) -> list[dict[str, object]]:
    """The error first, then what caused it; for each the places in our own files, in the order of the calls, and the
    last place wherever it is."""
    return [{"error": type(one).__name__, "at": _places(one)} for one in islice(_chain(error), 10)]


def _chain(error: BaseException | None) -> Iterator[BaseException]:
    while error is not None:
        yield error
        if isinstance(error, BaseExceptionGroup):
            for inner in error.exceptions:
                yield from _chain(inner)
        error = error.__cause__ or (None if error.__suppress_context__ else error.__context__)


def _places(error: BaseException) -> list[str]:
    frames = traceback.extract_tb(error.__traceback__)
    ours = [one for one in frames[:-1] if one.filename.startswith(_BACKEND) and "site-packages" not in one.filename]
    return [f"{one.filename.removeprefix(_BACKEND)}:{one.lineno} {one.name}" for one in [*ours, *frames[-1:]]]
