"""Reads the two files settings come from (S-07; a file of its own since S-18, R-31): the committed settings.toml and
the untracked backend/.env. Every problem names the file and the line or the setting, never a value, since a line may
hold a secret (R-11)."""

import re
import tomllib
from pathlib import Path

# What Windows' Notepad can save instead: UTF-16 or its ANSI (I-76).
NOT_UTF_8 = "not UTF-8 text; save the file as UTF-8"
_ENV_LINE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)")
# A value in matching quotes, which may hold anything but that quote; and, in any other value, a `#` that starts a
# comment: at the value's start, after a space, or right after a closing quote. The `#` in `one#two` starts none.
_QUOTED = re.compile(r"""(["'])(?:(?!\1).)*\1""")
_COMMENT = re.compile(r"""(?:^|\s|^"[^"]*"|^'[^']*')#""")


class SettingsError(Exception):
    """The configuration problems of one load; the message never contains a value."""

    code = "CONFIG_INVALID"

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__(f"{self.code}: " + "; ".join(problems))


def parse_env_file(text: str) -> dict[str, str]:
    """Read NAME=value lines; blank lines, full-line comments, CRLF, a BOM and matching quotes are allowed. A comment
    behind a value is refused, since it would become part of the value (I-76).

    Problems name the line number, never its content, since a line may hold a secret. os.environ is never touched.
    """
    values: dict[str, str] = {}
    problems: list[str] = []
    for number, raw in enumerate(text.removeprefix("﻿").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        match = _ENV_LINE.fullmatch(line)
        if line.startswith("export "):
            problems.append(f"backend/.env line {number}: 'export' is not allowed (R-11)")
        elif match is None:
            problems.append(f"backend/.env line {number}: expected NAME=value")
        elif match.group(1) in values:
            problems.append(f"backend/.env line {number}: {match.group(1)} is set twice")
        else:
            value = match.group(2).strip()
            if _COMMENT.search(value) and not _QUOTED.fullmatch(value):
                name, rule = match.group(1), "give the comment a line of its own"
                problems.append(f"backend/.env line {number}: a comment behind the value of {name}; {rule}")
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            values[match.group(1)] = value
    if problems:
        raise SettingsError(problems)
    return values


def read_settings_file(path: Path, problems: list[str]) -> dict[str, object]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        problems.append(f"{path.name}: file not found")
    except OSError as error:  # its own text holds the path
        problems.append(f"{path.name}: cannot be read ({type(error).__name__})")
    except UnicodeDecodeError:
        problems.append(f"{path.name}: {NOT_UTF_8}")
    except tomllib.TOMLDecodeError as error:
        problems.append(f"{path.name}: invalid TOML at line {error.lineno}")
    return {}
