"""The redaction on synthetic values only (S-38 AC-2 to AC-4): every class at the top level, nested and inside text;
what S-10 passes in, a header mapping and an error body parsed and as text; the `sk-` pattern equals lint item 6's.
Every secret-shaped value is built at runtime, as test_settings.py builds its key, so no committed string matches lint
item 6 (MF-47; R-10, R-11)."""

import copy
import importlib.util
import json
import string
from collections.abc import Callable
from enum import Enum, StrEnum
from pathlib import Path
from types import MappingProxyType, ModuleType

import pytest

from libtool.observability.redact import CYCLE, KEY, REMOVED, SK_KEY, Redacted, redact, redact_text
from libtool.settings import load_settings

BACKEND = Path(__file__).resolve().parents[2]

# Synthetic secrets, each unique, so a test can show that it never reaches the output.
SK = "-".join(["sk", "ant", "api03", "Q" * 40])
LOADED = "".join(["loaded", "K" * 12, "7" * 12])  # in no known format: only the loaded-key rule finds it
BEARER_TOKEN = "".join(["bt", "4" * 30, "_.~+/-="])
URL_USER, URL_WORD = "".join(["user", "u" * 8]), "".join(["word", "w" * 12])
ALPHABET = string.ascii_letters + string.digits + "+/"
RUN_256, RUN_255 = (ALPHABET * 5)[:256], (ALPHABET * 5)[:255]
PLAIN = "".join(["plain", "V" * 12])  # matches no value class, so only a name rule can remove it
ARABIC = "نص تجريبي"  # synthetic: "test text"
REQUEST_ID = "req_" + "0" * 24

# Where a field sits: each position holds it exactly once.
POSITIONS: dict[str, Callable[[dict[str, object]], object]] = {
    "top level": lambda field: field,
    "nested": lambda field: {"outer": {"inner": field}},
    "in a list": lambda field: {"items": [{"n": 1}, field]},
    "in a tuple": lambda field: {"pair": ("x", field)},
}


def _json(value: Redacted) -> str:
    return json.dumps(value, ensure_ascii=False)


def _dict(value: Redacted) -> dict[str, Redacted]:
    assert isinstance(value, dict)
    return value


def _spellings(name: str) -> list[str]:
    """The name as written, in capitals, and with `-` and `_` swapped (Q3 of [DOC r17])."""
    swapped = name.translate(str.maketrans("-_", "_-"))
    return sorted({name, name.upper(), swapped, swapped.title()})


@pytest.fixture
def loaded_key(tmp_path: Path) -> str:
    """The key as the app loads it: PROVIDER_API_KEY from a synthetic backend/.env."""
    (tmp_path / ".env").write_text(f"PROVIDER_API_KEY={LOADED}\n", encoding="utf-8")
    key = load_settings(BACKEND / "settings.toml", tmp_path / ".env", {}).provider_api_key
    assert key is not None
    return key.get_secret_value()


# --- AC-2: by name -------------------------------------------------------------------------------------------------

REMOVED_NAMES = [
    # The outline, as written there; any name containing password among them.
    "authorization",
    "proxy-authorization",
    "x-api-key",
    "api_key",
    "provider_api_key",
    "cookie",
    "set-cookie",
    "token",
    "session_token",
    "secret",
    "password",
    "new_password",
    # Q3: any name containing secret or api_key.
    "client_secret",
    "secret-value",
    "anthropic_api_key",
    "Legacy-Api-Key",
]
LENGTH_NAMES = [
    "abstract",
    "text",
    "author",
    "supervisor",
    "display_name",
    "username",
    "title",
    "title_main",
    "title-parallel",
    "extracted_json",
    "final_json",
]


@pytest.mark.parametrize("name", REMOVED_NAMES)
def test_a_removed_name_keeps_its_key_without_its_value(name: str) -> None:
    for spelling in _spellings(name):
        for where, wrap in POSITIONS.items():
            text = _json(redact(wrap({spelling: PLAIN, "context": "kept"})))
            assert f'"{spelling}": "{REMOVED}"' in text, (spelling, where)
            assert PLAIN not in text, (spelling, where)
            assert '"context": "kept"' in text


@pytest.mark.parametrize("name", LENGTH_NAMES)
def test_a_length_only_name_keeps_only_its_length(name: str) -> None:
    for spelling in _spellings(name):
        for where, wrap in POSITIONS.items():
            text = _json(redact(wrap({spelling: ARABIC})))
            assert f'"{spelling}": "[redacted: {len(ARABIC)} characters]"' in text, (spelling, where)
            assert ARABIC not in text, (spelling, where)


def test_a_length_only_name_on_other_values() -> None:
    fields = {"author": None, "extracted_json": {"title_main": ARABIC, "author": ARABIC}, "supervisor": 42}
    assert redact(fields) == {"author": None, "extracted_json": "[redacted: 2 items]", "supervisor": "[object: int]"}


def test_whole_names_only_for_token_and_the_usage_rate_limit_and_context_fields_stay() -> None:
    fields: dict[str, object] = {
        "input_tokens": 1200,
        "output_tokens": 340,
        "cache_creation_input_tokens": 0,
        "cache_read_input_tokens": 0,
        "anthropic-ratelimit-requests-remaining": "49",
        "anthropic-ratelimit-tokens-remaining": "79000",
        "anthropic-ratelimit-input-tokens-remaining": "39000",
        "anthropic-ratelimit-output-tokens-reset": "2026-11-06T10:00:00Z",
        "context": "metadata call",
        "request_id": REQUEST_ID,
    }
    assert redact(fields) == fields
    assert redact({"usage": fields}) == {"usage": fields}


# --- AC-2: by type -------------------------------------------------------------------------------------------------


def test_bytes_keep_only_their_length_under_any_name() -> None:
    data = bytes(range(256)) * 4
    for value in (data, bytearray(data), memoryview(data)):
        for where, wrap in POSITIONS.items():
            text = _json(redact(wrap({"image": value, "abstract": value})))
            assert text.count('"[redacted: 1024 bytes]"') == 2, (type(value), where)


class _Leaky:
    """An object whose str or repr would show a secret: the redaction must never call either."""

    def __str__(self) -> str:
        raise AssertionError("str was called")

    def __repr__(self) -> str:
        raise AssertionError("repr was called")


class _Kind(Enum):
    METADATA = "metadata"


class _Outcome(StrEnum):
    TIMEOUT = "timeout"


class _Text(str):
    __slots__ = ()

    def __str__(self) -> str:
        raise AssertionError("a subclass's __str__ was called")


class _Count(int):
    def __int__(self) -> int:
        raise AssertionError("a subclass's __int__ was called")


def test_other_objects_keep_only_their_type_name() -> None:
    # Q3: by type name only, never by str or repr; a SettingsError or any exception included.
    fields = {"a": _Leaky(), "b": ValueError(SK), "c": _Kind.METADATA, "d": object(), "e": {"nested": _Leaky()}}
    assert redact(fields) == {
        "a": "[object: _Leaky]",
        "b": "[object: ValueError]",
        "c": "[object: _Kind]",
        "d": "[object: object]",
        "e": {"nested": "[object: _Leaky]"},
    }
    assert redact({1: "a", None: "b", (1, 2): "c", 2.5: "d"}) == {
        "1": "a",
        "None": "b",
        "[object: tuple]": "c",
        "2.5": "d",
    }


def test_str_int_and_float_subclasses_count_as_their_base_type() -> None:
    fields = {"outcome": _Outcome.TIMEOUT, "count": _Count(3), "label": _Text("plain"), "share": 0.5}
    assert redact(fields) == {"outcome": "timeout", "count": 3, "label": "plain", "share": 0.5}
    assert redact({"tags": frozenset({"one"}), "ids": {2}}) == {"tags": ["one"], "ids": [2]}


def test_a_cycle_becomes_a_marker_and_a_shared_value_does_not() -> None:
    loop: dict[str, object] = {"n": 1}
    loop["self"] = loop
    items: list[object] = [1]
    items.append(items)
    assert redact({"loop": loop, "items": items}) == {"loop": {"n": 1, "self": CYCLE}, "items": [1, CYCLE]}
    shared = {"k": "v"}
    assert redact({"a": shared, "b": [shared]}) == {"a": {"k": "v"}, "b": [{"k": "v"}]}


def test_the_input_is_never_changed() -> None:
    fields = {"cookie": PLAIN, "detail": f"key {SK}", "nested": [{"author": ARABIC}], "data": b"\x00\x01"}
    before = copy.deepcopy(fields)
    redact(fields)
    assert fields == before


# --- AC-2: by value ------------------------------------------------------------------------------------------------

URL = f"https://{URL_USER}:{URL_WORD}@proxy.example:3128/v1"
# Class: (the value, the parts that must vanish, what takes its place).
VALUE_CLASSES: dict[str, tuple[str, tuple[str, ...], str]] = {
    "loaded key": (LOADED, (LOADED,), KEY),
    "sk- key": (SK, (SK,), KEY),
    "Bearer token": (f"Bearer {BEARER_TOKEN}", (BEARER_TOKEN,), f"Bearer {REMOVED}"),
    "URL credentials": (URL, (URL_USER, URL_WORD), f"https://{REMOVED}@proxy.example:3128/v1"),
    "base64 run of 256": (RUN_256, (RUN_256,), "[redacted: base64, 256 characters]"),
}


@pytest.mark.parametrize("name", list(VALUE_CLASSES))
def test_a_value_class_is_replaced_at_the_top_level_nested_inside_text_and_in_keys(name: str, loaded_key: str) -> None:
    value, parts, marker = VALUE_CLASSES[name]
    known = [loaded_key]
    outputs = {
        "top level": (redact({"detail": value}, known_secrets=known), {"detail": marker}),
        "nested": (redact({"a": [{"b": value}]}, known_secrets=known), {"a": [{"b": marker}]}),
        "inside text": (
            redact({"detail": f"before {value} after"}, known_secrets=known),
            {"detail": f"before {marker} after"},
        ),
        "message": (
            redact_text(f"call failed: {value} (retry)", known_secrets=known),
            f"call failed: {marker} (retry)",
        ),
        "a key": (redact({value: 1}, known_secrets=known), {marker: 1}),
    }
    for where, (out, expected) in outputs.items():
        assert out == expected, where
        assert not any(part in _json(out) for part in parts), where


def test_the_loaded_key_is_found_only_because_it_is_loaded(loaded_key: str) -> None:
    text = f"provider said {loaded_key}"
    assert redact_text(text) == text  # no pattern finds a key in no known format
    assert redact_text(text, known_secrets=[loaded_key]) == f"provider said {KEY}"
    assert redact_text(text, known_secrets=["", loaded_key]) == f"provider said {KEY}"  # an empty secret is ignored


def test_a_base64_run_is_replaced_from_256_characters() -> None:
    assert redact_text(f"a {RUN_255} b") == f"a {RUN_255} b"
    assert redact_text(f"a {RUN_256} b") == "a [redacted: base64, 256 characters] b"
    assert redact_text(RUN_256 + "==") == "[redacted: base64, 258 characters]"
    assert redact_text(f"ordinary text, {ARABIC}") == f"ordinary text, {ARABIC}"


# --- AC-3: what S-10 passes in -------------------------------------------------------------------------------------

COOKIE, SET_COOKIE = "session=" + "c" * 24, "sid=" + "s" * 24 + "; Path=/; HttpOnly"
BASIC = "".join(["Basic ", "b" * 20])
SYNTHETIC_SECRETS = (SK, LOADED, BEARER_TOKEN, "b" * 20, "c" * 24, "s" * 24)
KEPT_HEADERS = {
    "request-id": REQUEST_ID,
    "anthropic-workspace-id": "wrkspc_" + "1" * 24,
    "anthropic-organization-id": "00000000-0000-0000-0000-000000000000",
    "retry-after": "12",
    "anthropic-ratelimit-requests-remaining": "49",
    "anthropic-ratelimit-input-tokens-remaining": "39000",
    "anthropic-ratelimit-output-tokens-reset": "2026-11-06T10:00:00Z",
    "content-type": "application/json",
}
CREDENTIAL_HEADERS = {
    "authorization": f"Bearer {BEARER_TOKEN}",
    "proxy-authorization": BASIC,
    "x-api-key": SK,
    "cookie": COOKIE,
    "set-cookie": SET_COOKIE,
}


@pytest.mark.parametrize("case", [str.lower, str.title], ids=["lower case", "title case"])
def test_a_header_mapping_keeps_its_ids_and_loses_its_credentials(case: Callable[[str], str], loaded_key: str) -> None:
    headers = {case(name): value for name, value in {**KEPT_HEADERS, **CREDENTIAL_HEADERS}.items()}
    for mapping in (headers, MappingProxyType(headers)):
        out = _dict(redact(mapping, known_secrets=[loaded_key]))
        assert {case(name): out[case(name)] for name in KEPT_HEADERS} == {case(n): v for n, v in KEPT_HEADERS.items()}
        assert {out[case(name)] for name in CREDENTIAL_HEADERS} == {REMOVED}
        assert not any(secret in _json(out) for secret in SYNTHETIC_SECRETS)


def test_an_error_body_parsed_or_as_text_keeps_its_fields_and_loses_the_value_classes(loaded_key: str) -> None:
    message = f"invalid x-api-key {SK}; the request also sent Bearer {BEARER_TOKEN} and {loaded_key}"
    body = {"type": "error", "error": {"type": "authentication_error", "message": message}, "request_id": REQUEST_ID}
    parsed = redact(body, known_secrets=[loaded_key])
    as_text = redact_text(json.dumps(body), known_secrets=[loaded_key])
    expected = {
        "type": "error",
        "error": {
            "type": "authentication_error",
            "message": f"invalid x-api-key {KEY}; the request also sent Bearer {REMOVED} and {KEY}",
        },
        "request_id": REQUEST_ID,
    }
    assert parsed == expected
    assert json.loads(as_text) == expected  # the markers keep the text valid JSON
    assert not any(secret in _json(parsed) + as_text for secret in SYNTHETIC_SECRETS)


# --- AC-4: one sk- pattern -----------------------------------------------------------------------------------------


def _lint() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_docs", BACKEND.parent / "tools" / "check_docs.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_sk_pattern_is_lint_item_6s() -> None:
    item_6 = dict(_lint().FORBIDDEN)["possible API key"]
    assert (SK_KEY.pattern, SK_KEY.flags) == (item_6.pattern, item_6.flags)
    assert SK_KEY.search(SK) is not None
    assert item_6.search(SK) is not None
