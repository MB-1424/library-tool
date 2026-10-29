"""Settings refuse bad configuration and never reveal the key (R-11, R-23; S-07 AC-3)."""

import os
import re
from collections.abc import Mapping
from pathlib import Path

import pytest

from libtool.settings import ENV_NAMES, Settings, SettingsError, load_settings, parse_env_file

BACKEND = Path(__file__).resolve().parents[2]
# A synthetic key, built at runtime so that no committed string matches the doc lint's item 6 pattern (MF-47).
FAKE_KEY = "-".join(["sk", "ant", "test", "x" * 24])
V1 = "settings_version = 1\n"


def _load(tmp_path: Path, toml: str = V1, env: str | None = None, environ: Mapping[str, str] | None = None) -> Settings:
    (tmp_path / "settings.toml").write_text(toml, encoding="utf-8")
    if env is not None:
        (tmp_path / ".env").write_text(env, encoding="utf-8")
    return load_settings(tmp_path / "settings.toml", tmp_path / ".env", environ or {})


def test_committed_settings_file_loads() -> None:
    settings = load_settings(BACKEND / "settings.toml", None, {})
    assert settings.settings_version == 1
    assert settings.provider_api_key is None


def test_environment_wins_over_env_file(tmp_path: Path) -> None:
    from_file = _load(tmp_path, env=f"PROVIDER_API_KEY={FAKE_KEY}\n")
    from_environ = _load(tmp_path, env="PROVIDER_API_KEY=other\n", environ={"PROVIDER_API_KEY": FAKE_KEY})
    for settings in (from_file, from_environ):
        assert settings.provider_api_key is not None
        assert settings.provider_api_key.get_secret_value() == FAKE_KEY


def test_key_never_shows(tmp_path: Path) -> None:
    settings = _load(tmp_path, env=f"PROVIDER_API_KEY={FAKE_KEY}\n")
    for text in (repr(settings), str(settings), settings.model_dump_json()):
        assert FAKE_KEY not in text


@pytest.mark.parametrize(
    ("toml", "env", "environ", "expected"),
    [
        ("colour = 1\n" + V1, None, {}, "colour: Extra inputs are not permitted"),
        ("settings_version = 2\n", None, {}, "settings_version: Input should be 1"),
        ("", None, {}, "settings_version: Field required"),
        ("settings_version 1\n", None, {}, "settings.toml: invalid TOML at line 1"),
        (V1 + "provider_api_key = '<k>'\n", None, {}, "provider_api_key in settings.toml: secrets come only from"),
        (V1, "PROVIDER_APIKEY=<k>\n", {}, "PROVIDER_APIKEY in backend/.env: unknown setting"),
        (V1, "PROVIDER_API_KEY=\n", {}, "provider_api_key: Value error, must not be blank"),
        (V1, None, {"PROVIDER_API_KEY": " <k>"}, "provider_api_key: Value error, must not start or end with"),
        (V1, "ANTHROPIC_API_KEY=<k>\n", {}, "ANTHROPIC_API_KEY in backend/.env: the key is read only as"),
        (V1, None, {"ANTHROPIC_AUTH_TOKEN": "<k>"}, "ANTHROPIC_AUTH_TOKEN in the environment"),
        (V1, None, {"ANTHROPIC_BASE_URL": "<k>"}, "ANTHROPIC_BASE_URL in the environment"),
        (V1, "export PROVIDER_API_KEY=<k>\n", {}, "line 1: 'export' is not allowed"),
        (V1, "# comment\n<k>\n", {}, "line 2: expected NAME=value"),
        (V1, "PROVIDER_API_KEY=<k>\nPROVIDER_API_KEY=<k>\n", {}, "line 2: PROVIDER_API_KEY is set twice"),
    ],
)
def test_refusals_name_the_setting_never_the_value(
    tmp_path: Path, toml: str, env: str | None, environ: dict[str, str], expected: str
) -> None:
    with pytest.raises(SettingsError) as caught:
        _load(
            tmp_path,
            toml.replace("<k>", FAKE_KEY),
            env.replace("<k>", FAKE_KEY) if env is not None else None,
            {name: value.replace("<k>", FAKE_KEY) for name, value in environ.items()},
        )
    error = caught.value
    assert error.code == "CONFIG_INVALID"
    assert expected in str(error)
    assert FAKE_KEY not in str(error)
    assert FAKE_KEY not in repr(error)
    assert error.__cause__ is None


def test_every_problem_is_reported_at_once(tmp_path: Path) -> None:
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, V1 + "provider_api_key = '<k>'\n", "COLOUR=1\n", {"ANTHROPIC_API_KEY": "<k>"})
    assert len(caught.value.problems) == 3


def test_missing_settings_file_is_refused(tmp_path: Path) -> None:
    with pytest.raises(SettingsError, match=r"missing\.toml: file not found"):
        load_settings(tmp_path / "missing.toml", None, {})


def test_env_reader_accepts_crlf_bom_comments_and_quotes() -> None:
    text = "﻿# comment\r\n\r\nA=1\r\nB = 'two words'\r\n  # indented comment\r\nC=\"3\"\r\n"
    assert parse_env_file(text) == {"A": "1", "B": "two words", "C": "3"}


def test_loading_never_writes_os_environ(tmp_path: Path) -> None:
    before = dict(os.environ)
    _load(tmp_path, env=f"PROVIDER_API_KEY={FAKE_KEY}\n")
    assert dict(os.environ) == before


def test_env_example_lists_exactly_the_names_read() -> None:
    text = (BACKEND / ".env.example").read_text(encoding="utf-8")
    assert set(re.findall(r"^# ([A-Z][A-Z0-9_]*)=", text, flags=re.MULTILINE)) == set(ENV_NAMES)
