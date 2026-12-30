"""MF-47: no file under backend/ or .github/ carries a doc lint item 6 pattern (a key, a quoted api_key value, a pod or
tunnel host, an IP address with a port). The patterns come from tools/check_docs.py, so they have one definition.
And the guards of tests/conftest.py: on the tests' names, on the places in the log, and on threads beside a clock that a
test sets."""

import importlib.util
import os
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import cast

import pytest
from conftest import pytest_runtest_setup

from libtool.observability.faults import fault

REPO = Path(__file__).resolve().parents[3]
SKIPPED_DIRS = {".venv", ".tools", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}


def _lint() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_docs", REPO / "tools" / "check_docs.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _findings(text: str, lint: ModuleType) -> list[str]:
    found = [label for label, pattern in lint.FORBIDDEN if pattern.search(text)]
    found += ["quoted api_key value" for match in lint.API_KEY_RE.finditer(text) if not match.group(2).startswith("<")]
    found += ["IP address with a port" for match in lint.IP_PORT_RE.finditer(text) if match.group(1) != "127.0.0.1"]
    return found


def _scanned_files() -> list[Path]:
    # A .env file may hold the real key, so it is skipped by name and never read (R-11).
    files: list[Path] = []
    for root in (REPO / "backend", REPO / ".github"):
        for folder, dirs, names in root.walk():
            dirs[:] = [name for name in dirs if name not in SKIPPED_DIRS]
            files += [folder / name for name in names if name == ".env.example" or not name.startswith(".env")]
    return files


def test_no_item_6_pattern_in_backend_or_github() -> None:
    lint = _lint()
    hits: dict[str, list[str]] = {}
    for path in _scanned_files():
        found = _findings(path.read_text(encoding="utf-8", errors="replace"), lint)
        if found:
            hits[str(path.relative_to(REPO))] = found
    assert hits == {}


def test_scan_detects_a_seeded_key() -> None:
    assert _findings("key " + "-".join(["sk", "ant", "x" * 24]), _lint()) == ["possible API key"]


def test_a_name_that_windows_refuses_fails_its_test_on_every_system() -> None:
    longest = 32_767 - len("PYTEST_CURRENT_TEST= (teardown)")
    pytest_runtest_setup(cast(pytest.Item, SimpleNamespace(nodeid="x" * longest)))
    with pytest.raises(pytest.fail.Exception, match="give the case an id"):
        pytest_runtest_setup(cast(pytest.Item, SimpleNamespace(nodeid="x" * (longest + 1))))


def test_every_test_sees_a_place_in_the_log_as_windows_writes_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def place() -> str:
        with pytest.raises(KeyError) as caught:
            raise KeyError
        return cast(list[str], fault(caught.value)[0]["at"])[0]

    assert place().startswith("tests\\unit\\test_repo_hygiene.py:")
    monkeypatch.undo()  # without the guard, as this system writes it
    assert place().startswith(f"tests{os.sep}unit{os.sep}test_repo_hygiene.py:")


def test_whoever_sets_the_clock_of_an_event_loop_runs_with_threads_that_pause() -> None:
    sets_it, guard = 'loop, "' + 'time"', 'usefixtures("threads_that_pause")'
    texts = {path.name: path.read_text(encoding="utf-8") for path in (REPO / "backend/tests").rglob("*.py")}
    setting = {name for name, text in texts.items() if sets_it in text}
    assert setting >= {"test_image_timeout.py", "test_image_turns.py"}  # or `sets_it` finds nothing any more
    assert {name for name in setting if guard not in texts[name]} == set()
