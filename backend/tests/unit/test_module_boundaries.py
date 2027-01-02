"""The module boundaries that an import can break (S-18 AC-4, I-82; R-25, CLAUDE_V3 §4.3), read from the source of
libtool/, evals/, scripts/ and tests/, never by importing it. Every forbidden import is planted in a synthetic tree, in
each form Python has, and found; an import that a boundary forbids at any distance is found through other modules too.

What no import shows stays with review and each step's own tests: that a route holds no business logic, that images
trust no file name, that a log line holds no abstract text, and a module name built at run time.
R-24's boundary, one importer of the SDK, has its own scan (test_provider_imports.py)."""

import ast
from collections.abc import Iterator
from dataclasses import dataclass
from importlib.util import resolve_name
from pathlib import Path

import pytest

BACKEND = Path(__file__).resolve().parents[2]
SCANNED = ("libtool", "evals", "scripts", "tests")
SERVER = ("fastapi", "starlette", "uvicorn")
V2 = ("app", "config", "core", "eval", "_step20_connectivity", "_step20_spotcheck")  # its modules at the repo's root


@dataclass(frozen=True)
class Boundary:
    modules: tuple[str, ...]  # the packages it binds
    banned: tuple[str, ...]
    free: tuple[str, ...] = ()  # the parts of `modules` it does not bind
    allowed: tuple[str, ...] = ()  # the parts of `banned` it lets through
    at_any_distance: bool = False  # through other libtool modules too


BOUNDARIES = {
    "the extraction service knows neither HTTP nor the database (R-25)": Boundary(
        ("libtool.extraction",),
        (
            *(*SERVER, "sqlite3", "libtool.main", "libtool.api", "libtool.db", "libtool.records", "libtool.jobs"),
            *("libtool.items", "libtool.readings"),
        ),
        at_any_distance=True,
    ),
    "the domain is pure logic (§4.3)": Boundary(
        ("libtool.domain",), ("libtool", "evals", "scripts", "tests"), allowed=("libtool.domain",)
    ),
    "a route never calls the provider (§4.3)": Boundary(("libtool.api",), ("libtool.provider",)),
    # A reading is a job that a user started (R-19); the evals have their own way in, outside libtool.
    "only a reading reaches Claude (§4.3)": Boundary(
        ("libtool",),
        ("libtool.provider.adapter", "libtool.provider.client"),
        free=("libtool.provider", "libtool.extraction", "libtool.readings"),
    ),
    "the provider interprets no domain meaning (§4.3)": Boundary(
        ("libtool.provider",), ("libtool.extraction", "libtool.records", "libtool.domain", "libtool.db", "libtool.api")
    ),
    "only the start and the routes speak HTTP to a browser (R-25)": Boundary(
        ("libtool",), SERVER, free=("libtool.main", "libtool.api")
    ),
    # So that nothing can open a second connection that writes (decision 1 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r66]).
    "only the database package opens SQLite (§4.3, §4.8)": Boundary(("libtool",), ("sqlite3",), free=("libtool.db",)),
    "the app never imports its tooling (R-22)": Boundary(("libtool",), ("evals", "scripts", "tests")),
    "V2 is reference only (R-25)": Boundary(SCANNED, V2),
}


def broken(root: Path) -> set[tuple[str, str, str]]:
    """Each broken boundary under `root`: its name, the module that breaks it, and the forbidden import."""
    imports = dict(_modules(root))
    found = set()
    for name, boundary in BOUNDARIES.items():
        for module in imports:
            if _within(module, boundary.modules) and not _within(module, boundary.free):
                reached = _reached(module, imports) if boundary.at_any_distance else imports[module]
                banned = {taken for taken in reached if _within(taken, boundary.banned)}
                found |= {(name, module, taken) for taken in banned if not _within(taken, boundary.allowed)}
    return found


def _within(module: str, packages: tuple[str, ...]) -> bool:
    return any(module == package or module.startswith(package + ".") for package in packages)


def _modules(root: Path) -> Iterator[tuple[str, set[str]]]:
    for folder in SCANNED:
        for path in sorted((root / folder).rglob("*.py")):
            parts = path.relative_to(root).with_suffix("").parts
            module = ".".join(parts[:-1] if parts[-1] == "__init__" else parts)
            package = module if parts[-1] == "__init__" else module.rpartition(".")[0]
            yield module, set(_imports(ast.parse(path.read_text(encoding="utf-8"), filename=str(path)), package))


def _imports(tree: ast.Module, package: str) -> Iterator[str]:
    """Every name an import may load, relative ones resolved: `from a import b` gives a and a.b, since b may be a
    module; a module named by a text in `import_module` or `__import__` counts like any other."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            source = resolve_name("." * node.level + (node.module or ""), package)
            yield source
            yield from (f"{source}.{alias.name}" for alias in node.names)
        elif isinstance(node, ast.Call) and _is_dynamic(node.func):
            texts = [arg.value for arg in node.args if isinstance(arg, ast.Constant) and isinstance(arg.value, str)]
            if texts:
                yield resolve_name(texts[0], texts[1] if len(texts) > 1 else package)


def _is_dynamic(func: ast.expr) -> bool:
    name = func.attr if isinstance(func, ast.Attribute) else func.id if isinstance(func, ast.Name) else ""
    return name in ("import_module", "__import__")


def _reached(module: str, imports: dict[str, set[str]]) -> set[str]:
    """What importing `module` loads, by the source: its imports, theirs, and the packages around each of them."""
    reached: set[str] = set()
    waiting = [module]
    while waiting:
        parts = waiting.pop().split(".")
        for name in (".".join(parts[: count + 1]) for count in range(len(parts))):
            if name not in reached:
                reached.add(name)
                waiting += imports.get(name, set())
    return reached


def _plant(root: Path, files: dict[str, str]) -> None:
    for name, source in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")


def test_no_module_breaks_a_boundary() -> None:
    assert broken(BACKEND) == set()
    # Not for want of modules: the scan sees the ones the boundaries bind, and what the service reaches through others.
    imports = dict(_modules(BACKEND))
    assert {"libtool.extraction.service", "libtool.domain.edit_distance", "libtool.provider.client"} <= imports.keys()
    assert {"libtool.settings", "libtool.server_settings", "httpx2"} <= _reached("libtool.extraction.service", imports)


FORBIDDEN = [
    (name, module, banned) for name, rule in BOUNDARIES.items() for module in rule.modules for banned in rule.banned
]


@pytest.mark.parametrize(("name", "module", "banned"), FORBIDDEN)
def test_each_forbidden_import_is_found_where_it_is_planted(
    tmp_path: Path, name: str, module: str, banned: str
) -> None:
    _plant(tmp_path, {f"{module.replace('.', '/')}/planted.py": f"import json\nimport {banned}\n"})
    assert (name, f"{module}.planted", banned) in broken(tmp_path)


SERVICE = "the extraction service knows neither HTTP nor the database (R-25)"
FORMS = {
    "a module inside it": ("import starlette.requests as web\n", "starlette.requests"),
    "from it": ("from sqlite3 import Connection\n", "sqlite3"),
    "a module as a name": ("from libtool import db\n", "libtool.db"),
    "relative": ("from ..db.connection import writer\n", "libtool.db.connection"),
    "relative, a module as a name": ("from .. import api\n", "libtool.api"),
    "inside a function": ("def load():\n    import uvicorn\n", "uvicorn"),
    "only for type hints": ("import typing\nif typing.TYPE_CHECKING:\n    from fastapi import Request\n", "fastapi"),
    "by its name": ("import importlib\nimportlib.import_module('sqlite3')\n", "sqlite3"),
    "by its relative name": ("from importlib import import_module\nimport_module('.db', 'libtool')\n", "libtool.db"),
    "by __import__": ("__import__('fastapi')\n", "fastapi"),
}


@pytest.mark.parametrize("form", FORMS)
def test_every_form_of_import_is_found(tmp_path: Path, form: str) -> None:
    source, banned = FORMS[form]
    _plant(tmp_path, {"libtool/extraction/planted.py": source})
    assert (SERVICE, "libtool.extraction.planted", banned) in broken(tmp_path)


def test_a_forbidden_import_behind_other_modules_is_found(tmp_path: Path) -> None:
    chain = {
        "libtool/extraction/service.py": "from libtool.images import normalize\n",
        "libtool/images/__init__.py": "",
        "libtool/images/normalize.py": "from .store import save\n",
        "libtool/images/store.py": "import sqlite3\n",
    }
    _plant(tmp_path, chain)
    found = {(name, module, taken) for name, module, taken in broken(tmp_path) if name == SERVICE}
    assert found == {(SERVICE, "libtool.extraction.service", "sqlite3")}
    # And one that only a package's own file brings, which Python runs before the module inside it.
    chain |= {"libtool/images/__init__.py": "import fastapi\n", "libtool/images/store.py": ""}
    _plant(tmp_path, chain | {"libtool/extraction/service.py": "from libtool.images.normalize import save\n"})
    assert (SERVICE, "libtool.extraction.service", "fastapi") in broken(tmp_path)


def test_what_is_allowed_is_not_reported(tmp_path: Path) -> None:
    innocent = {
        "libtool/main.py": "import uvicorn\nfrom libtool.api.app import build\nfrom libtool.db import open_database\n",
        "libtool/api/app.py": "from fastapi import FastAPI\nfrom libtool.extraction.service import ItemResult\n",
        "libtool/api/__init__.py": "",
        "libtool/db/__init__.py": "import sqlite3\n",
        "libtool/domain/edit.py": "import math\nfrom .words import split\nfrom libtool.domain import words\n",
        "libtool/domain/words.py": "NAME = 'import libtool.db'\n",
        "libtool/provider/client.py": "from libtool.settings import Settings\nfrom . import app, types\n",
        "libtool/extraction/service.py": "from libtool.provider.client import send\nimport fastapi_tools, configs\n",
        "evals/run.py": "from libtool.extraction.service import ExtractionService\nfrom evals.app import x\n",
        "outside_the_scan/v2.py": "import core.extractor\n",
    }
    _plant(tmp_path, innocent)
    assert broken(tmp_path) == set()
