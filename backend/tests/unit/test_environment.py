"""The backend runs on Python 3.14 inside a virtual environment (D-24), never the V2 venv's 3.13 (I-43)."""

import sys


def test_runs_on_python_314_inside_a_venv() -> None:
    assert sys.version_info[:2] == (3, 14)
    assert sys.prefix != sys.base_prefix
