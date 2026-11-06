"""Every logging call in libtool/ and evals/ passes a literal message and its data only as named fields (S-38 AC-6; Q3
of CLAUDE_V3_HISTORY.md [DOC r17]): no f-string, %-argument, concatenated or formatted message, and no other keyword,
so a message never carries a value and every value meets the redaction under its field name."""

import ast
import re
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[2]
METHODS = frozenset({"debug", "info", "warning", "warn", "error", "exception", "critical", "log"})
KEYWORDS = frozenset({"extra", "exc_info", "stack_info", "stacklevel"})
# A logger: the logging module; a name or attribute such as logger, log, _logger or audit_logger, in any case; or a
# logging.getLogger(...) call. `warnings.warn` is no logger.
LOGGER_NAME = re.compile(r"(?i)logging|_?(\w+_)?log(ger)?")


def _is_logger(node: ast.expr) -> bool:
    if isinstance(node, ast.Name):
        return LOGGER_NAME.fullmatch(node.id) is not None
    if isinstance(node, ast.Attribute):
        return LOGGER_NAME.fullmatch(node.attr) is not None
    if isinstance(node, ast.Call):
        return isinstance(node.func, ast.Attribute) and node.func.attr == "getLogger"
    return False


def scan(source: str, path: str) -> tuple[int, list[str]]:
    """How many logging calls `source` holds, and each break of the rule as 'path:line: reason'."""
    calls, found = 0, []
    for node in ast.walk(ast.parse(source)):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)):
            continue
        if node.func.attr not in METHODS or not _is_logger(node.func.value):
            continue
        calls += 1
        where = f"{path}:{node.lineno}"
        positional = node.args[1:] if node.func.attr == "log" else node.args
        message = positional[0] if positional else None
        if not (isinstance(message, ast.Constant) and isinstance(message.value, str)):
            found.append(f"{where}: the message is not a string literal")
        if len(positional) > 1:
            found.append(f"{where}: %-arguments; pass the data as extra fields")
        found += [
            f"{where}: the keyword {keyword.arg or '**'} is not one of {sorted(KEYWORDS)}"
            for keyword in node.keywords
            if keyword.arg not in KEYWORDS
        ]
    return calls, found


def test_every_logging_call_in_libtool_and_evals_passes_a_literal_message_and_named_fields() -> None:
    calls, found = 0, list[str]()
    for folder in ("libtool", "evals"):
        for path in sorted((BACKEND / folder).rglob("*.py")):
            counted, broken = scan(path.read_text(encoding="utf-8"), path.relative_to(BACKEND).as_posix())
            calls, found = calls + counted, found + broken
    assert found == []
    assert calls >= 1  # the scan sees the calls: S-09's timeout record at least


SEEDED = """
import logging
logger = logging.getLogger(__name__)
title = "synthetic"
logger.info(f"title {title}")
logger.warning("title %s", title)
logger.error("title " + title)
logging.info("{}".format(title))
logger.log(20, title)
logger.info("named fields only", extra={"title": title}, exc_info=True)
logger.debug("another keyword", details=title)
"""


def test_the_scan_catches_a_seeded_violation() -> None:
    calls, found = scan(SEEDED, "seeded.py")
    assert calls == 7
    assert [problem.split(": ", 1)[0] for problem in found] == [f"seeded.py:{line}" for line in (5, 6, 7, 8, 9, 11)]
