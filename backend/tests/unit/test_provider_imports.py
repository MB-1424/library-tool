"""The import scans (S-10 round 3, AC-9; R-24): exactly one module imports the `anthropic` SDK, by any import form, in
libtool/, evals/, scripts/ (from round 5) and tests/, and no code there reaches a private part of the SDK, a name
starting `_` (decision 1 (b) of CLAUDE_V3_HISTORY.md [DOC r24]); each scan finds what is seeded into a synthetic
tree."""

import ast
from collections.abc import Iterator
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
SCANNED = ("libtool", "evals", "scripts", "tests")
THE_IMPORTER = "libtool/provider/client.py"


def importers(root: Path) -> set[str]:
    """The Python files under `root`'s scanned folders that import `anthropic` or a module inside it."""
    return {name for name, tree in _modules(root) if any(_is_sdk(module) for module, _ in _imports(tree))}


def private_users(root: Path) -> set[str]:
    """The files that import a private part of the SDK, or reach one as an attribute of the imported package."""
    return {name for name, tree in _modules(root) if _uses_a_private_part(tree)}


def _modules(root: Path) -> Iterator[tuple[str, ast.Module]]:
    for folder in SCANNED:
        for path in sorted((root / folder).rglob("*.py")):
            yield path.relative_to(root).as_posix(), ast.parse(path.read_text(encoding="utf-8"), filename=str(path))


def _imports(tree: ast.Module) -> Iterator[tuple[str, list[str]]]:
    """Each imported module with the names taken from it: `import a.b` gives ("a.b", []), `from a import b` gives
    ("a", ["b"]), and `__import__("a")` or `importlib.import_module("a")` gives ("a", []). Relative imports are the
    app's own modules."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from ((alias.name, []) for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module is not None:
            yield node.module, [alias.name for alias in node.names]
        elif isinstance(node, ast.Call) and _is_dynamic_import(node.func) and node.args:
            first = node.args[0]
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                yield first.value, []


def _uses_a_private_part(tree: ast.Module) -> bool:
    for module, names in _imports(tree):
        if _is_sdk(module) and any(_private(part) for part in [*module.split("."), *names]):
            return True
    packages = {
        alias.asname or alias.name
        for node in ast.walk(tree)
        if isinstance(node, ast.Import)
        for alias in node.names
        if alias.name == "anthropic"
    }
    return any(
        isinstance(node, ast.Attribute)
        and isinstance(node.value, ast.Name)
        and node.value.id in packages
        and _private(node.attr)
        for node in ast.walk(tree)
    )


def _is_sdk(module: str) -> bool:
    return module == "anthropic" or module.startswith("anthropic.")


def _private(name: str) -> bool:
    # `_response` and `_parse` are private; a dunder such as `__version__` is the package's public metadata.
    return name.startswith("_") and not (name.startswith("__") and name.endswith("__"))


def _is_dynamic_import(func: ast.expr) -> bool:
    # __import__("anthropic") and importlib.import_module("anthropic"), however importlib was imported.
    return (isinstance(func, ast.Name) and func.id in ("__import__", "import_module")) or (
        isinstance(func, ast.Attribute) and func.attr == "import_module"
    )


def _tree(root: Path, files: dict[str, str]) -> None:
    for name, source in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source, encoding="utf-8")


def test_only_the_client_imports_the_sdk() -> None:
    assert importers(BACKEND) == {THE_IMPORTER}


def test_no_code_reaches_a_private_part_of_the_sdk() -> None:
    assert private_users(BACKEND) == set()


SEEDED = {
    THE_IMPORTER: "from anthropic import AsyncAnthropic\n",
    "libtool/extraction/second.py": "import json, anthropic.types as sdk_types\n",
    "evals/third.py": "def load():\n    from anthropic.lib.streaming import MessageStream\n    return MessageStream\n",
    "scripts/fourth.py": "import importlib\nsdk = importlib.import_module('anthropic')\n",
    "tests/fifth.py": "sdk = __import__('anthropic')\n",
}
NOT_THE_SDK = {
    "libtool/provider/sixth.py": "from . import anthropic\nfrom .anthropic import client\n",  # relative: a local module
    "libtool/seventh.py": "import anthropic_tools\nfrom anthropics import x\nNAME = 'import anthropic'\n",
    "venv_outside_the_scan/eighth.py": "import anthropic\n",
}


def test_the_scan_finds_every_seeded_importer_and_nothing_else(tmp_path: Path) -> None:
    _tree(tmp_path, {**SEEDED, **NOT_THE_SDK})
    assert importers(tmp_path) == set(SEEDED)


PRIVATE = {
    "libtool/provider/first.py": "from anthropic._response import async_to_raw_response_wrapper\n",
    "libtool/second.py": "import anthropic.lib._parse._transform as transform\n",
    "evals/third.py": "from anthropic import AsyncAnthropic, _exceptions\n",
    "scripts/fourth.py": "import importlib\nraw = importlib.import_module('anthropic._legacy_response')\n",
    "tests/fifth.py": "import anthropic as sdk\nwrap = sdk._response.async_to_raw_response_wrapper\n",
    "tests/sixth.py": "import json\nimport anthropic\nhelpers = anthropic._utils\n",
}
PUBLIC = {
    THE_IMPORTER: "from anthropic import APIStatusError, AsyncAnthropic, transform_schema\n",
    "libtool/seventh.py": "import anthropic\nVERSION = anthropic.__version__\n",
    "libtool/eighth.py": "from anthropic.types import Message\nfrom ._response import local\nimport _thread\n",
}


def test_the_private_scan_finds_every_seeded_use_and_nothing_else(tmp_path: Path) -> None:
    _tree(tmp_path, {**PRIVATE, **PUBLIC})
    assert private_users(tmp_path) == set(PRIVATE)
