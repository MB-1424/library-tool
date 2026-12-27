"""Redaction for every log line and every stored error body (S-38; CLAUDE_V3.md 4.3, 4.5, 4.11): pure functions of
the value and of the loaded key, which the caller passes in.

The rules apply at any depth of mappings, lists, tuples and sets:
- by field name, case-insensitive and with `-` and `_` alike: a removed name keeps its key and loses its value; a
  length-only name keeps only the length of its value;
- by type: bytes keep only their length; an object other than str, int, float, bool, None or such a container keeps
  only its type name, never its str or repr (a subclass of str, int or float, such as a StrEnum, counts as its base);
- by value, in every string (values, keys, messages and exception texts): an `sk-` key, a Bearer token, a credential
  header written as text (its value up to the line end), a URL's credentials, a base64 run of 256 or more characters
  and the loaded key become markers, and a home folder's path becomes `~` (S-18, I-50): it names the account.
No rule finds a name or an abstract in free text, so messages and exception texts never quote extracted or typed
values (D-23's safe detail). Headers go in as a mapping, never as pairs or bytes, and a JSON body parsed, so that the
name rules see their fields; text (a body that is not JSON, a message) gets the value classes only. The classes and the
256-character threshold are fixed here, not settings, and change only with their tests (owner, 2026-11-06).
"""

import re
from collections.abc import Iterable, Mapping
from typing import Literal

type Redacted = str | int | float | bool | list[Redacted] | dict[str, Redacted] | None

# The markers are ASCII without a quotation mark or a backslash, so a marker inside JSON text leaves it valid JSON.
REMOVED = "[redacted]"
KEY = "[redacted: key]"
CYCLE = "[cycle]"

# Names are compared lower-cased with `-` read as `_`. Removed: the outline's authorization, proxy-authorization,
# cookie, set-cookie, token and session_token by whole name, every name containing password, secret or api_key
# (x-api-key, api_key, provider_api_key and secret among them; Q3 of CLAUDE_V3_HISTORY.md [DOC r17]) and every name
# ending in _token (L1 of [DOC r18]). `token` is never a part, so usage fields such as `input_tokens` and the
# rate-limit headers stay. Length only: the outline's names, the plurals of L3 as whole names, an abstract page's header
# and keywords as whole names (S-11; Q12 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r28]), and names starting title.
REMOVED_NAMES = frozenset({"authorization", "proxy_authorization", "cookie", "set_cookie", "token", "session_token"})
REMOVED_PARTS = ("password", "secret", "api_key")
REMOVED_SUFFIX = "_token"
LENGTH_NAMES = frozenset(
    {"abstract", "text", "author", "supervisor", "display_name", "username", "extracted_json", "final_json"}
    | {"authors", "supervisors", "abstracts"}
    | {"header", "keywords"}
)
LENGTH_PREFIX = "title"

# Lint item 6's "possible API key" pattern (tools/check_docs.py); a test keeps the two equal (S-38 AC-4).
SK_KEY = re.compile(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_-]{20,}")
# A token in RFC 6750's alphabet after the scheme word, which stays.
BEARER = re.compile(r"(?i)\b(bearer)\s+[A-Za-z0-9_.~+/=-]+")
# A credential header written as text, any case, `-` and `_` alike: the name stays, its value goes up to the line end
# (L2 of [DOC r18]); in one-line text, such as a JSON body as text, that is the rest of the text.
CREDENTIAL_LINE = re.compile(
    r"(?i)\b(set[-_]cookie|cookie|proxy[-_]authorization|authorization|x[-_]api[-_]key)\s*:[^\r\n]*"
)
# A URL's user information, up to the last `@` before its path, query or fragment; the scheme and host stay.
URL_CREDENTIALS = re.compile(r"(?i)\b([a-z][a-z0-9+.-]*://)[^\s/?#]*@")
# Base64 in either alphabet, standard or URL-safe, with its padding.
BASE64_MIN_RUN = 256
BASE64_RUN = re.compile(rf"[A-Za-z0-9+/_-]{{{BASE64_MIN_RUN},}}={{0,2}}")
# A home folder on Windows, macOS and Linux, with either slash, each written once or more (a repr doubles a backslash).
# The account's name ends at the next slash, at a quote, or else at a space or a mark. Only a Windows name may hold a
# space, so only there may a slash or a quote further on end it; what stays is the second word of such a name when it
# ends an unquoted text.
_NAME = r"""[^\\/\s:*?"'<>|,;()\[\]{}]+"""
_WINDOWS_NAME = r"""(?:[^\\/\r\n:*?"<>|]+(?=[\\/])|[^\\/\r\n:*?"'<>|]+(?=["'])|""" + _NAME + ")"
HOME_FOLDER = re.compile(
    r"(?:(?<![A-Za-z])[A-Za-z]:[\\/]+|\\)(?i:users)[\\/]+" + _WINDOWS_NAME + r"|(?:/Users|/home)[\\/]+" + _NAME
)

_CONTAINERS = (Mapping, list, tuple, set, frozenset)


def redact(value: object, *, known_secrets: Iterable[str] = ()) -> Redacted:
    """`value` as JSON-ready data with every rule applied; the input is never changed. `known_secrets` holds the
    loaded key (PROVIDER_API_KEY, when set). A container met again inside itself becomes CYCLE."""
    return _redact(value, _known(known_secrets), set())


def redact_fields(fields: Mapping[str, object], *, known_secrets: Iterable[str] = ()) -> dict[str, Redacted]:
    """A mapping of named fields (a log record's `extra`, a header mapping, a parsed body) redacted as `redact` does,
    typed as the mapping it stays."""
    known, active = _known(known_secrets), {id(fields)}
    return {_key(name, known): _field(name, value, known, active) for name, value in fields.items()}


def redact_text(text: str, *, known_secrets: Iterable[str] = ()) -> str:
    """`text` with the value classes replaced: for a message, an exception text or a body that is not JSON."""
    return _scrub(str.__str__(text), _known(known_secrets))


def name_rule(name: str) -> Literal["removed", "length"] | None:
    """The rule a field name selects: removed, length-only or none."""
    normal = name.lower().replace("-", "_")
    if normal in REMOVED_NAMES or normal.endswith(REMOVED_SUFFIX) or any(part in normal for part in REMOVED_PARTS):
        return "removed"
    if normal in LENGTH_NAMES or normal.startswith(LENGTH_PREFIX):
        return "length"
    return None


def _known(secrets: Iterable[str]) -> tuple[str, ...]:
    # Longest first, so a secret that holds a shorter one goes whole; an empty string would match everywhere.
    return tuple(sorted({secret for secret in secrets if secret}, key=len, reverse=True))


def _scrub(text: str, known: tuple[str, ...]) -> str:
    text = SK_KEY.sub(KEY, text)
    text = BEARER.sub(lambda match: f"{match.group(1)} {REMOVED}", text)
    text = CREDENTIAL_LINE.sub(lambda match: f"{match.group(1)}: {REMOVED}", text)
    text = URL_CREDENTIALS.sub(lambda match: f"{match.group(1)}{REMOVED}@", text)
    text = BASE64_RUN.sub(lambda match: f"[redacted: base64, {len(match.group())} characters]", text)
    text = HOME_FOLDER.sub("~", text)
    # The loaded key last: a pattern above that already holds it goes whole, not split around a marker.
    for secret in known:
        text = text.replace(secret, KEY)
    return text


def _redact(value: object, known: tuple[str, ...], active: set[int]) -> Redacted:
    # The base type's own methods, so a subclass's __str__, __int__ or __float__ never runs.
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, int):
        return int.__int__(value)
    if isinstance(value, float):
        return float.__float__(value)
    if isinstance(value, str):
        return _scrub(str.__str__(value), known)
    if isinstance(value, (bytes, bytearray, memoryview)):
        return _bytes(value)
    if not isinstance(value, _CONTAINERS):
        return _type_name(value)
    if id(value) in active:
        return CYCLE
    active.add(id(value))
    try:
        if isinstance(value, Mapping):
            return {_key(name, known): _field(name, item, known, active) for name, item in value.items()}
        return [_redact(item, known, active) for item in value]
    finally:
        active.discard(id(value))


def _field(name: object, value: object, known: tuple[str, ...], active: set[int]) -> Redacted:
    rule = name_rule(name) if isinstance(name, str) else None
    if rule == "removed":
        return REMOVED
    if rule == "length":
        return _length(value)
    return _redact(value, known, active)


def _key(name: object, known: tuple[str, ...]) -> str:
    """A key as text: a string scrubbed like any string, a number, bool or None spelled out, anything else its type
    name (keys that become the same text keep the last value)."""
    if isinstance(name, str):
        return _scrub(str.__str__(name), known)
    if name is None or isinstance(name, (int, float)):
        return repr(_redact(name, known, set()))
    return _type_name(name)


def _length(value: object) -> Redacted:
    """A length-only field: its value's length, never its content; None stays None (nothing was there)."""
    if value is None:
        return None
    if isinstance(value, str):
        return f"[redacted: {len(value)} characters]"
    if isinstance(value, (bytes, bytearray, memoryview)):
        return _bytes(value)
    if isinstance(value, _CONTAINERS):
        return f"[redacted: {len(value)} items]"
    return _type_name(value)


def _bytes(value: bytes | bytearray | memoryview) -> str:
    return f"[redacted: {value.nbytes if isinstance(value, memoryview) else len(value)} bytes]"


def _type_name(value: object) -> str:
    return f"[object: {type(value).__name__}]"
