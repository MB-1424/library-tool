"""The [provider] settings (S-10 AC-2): the table and its refusals, the PROVIDER_ names from the environment or
backend/.env, every name starting ANTHROPIC_ refused (Q3), and the key required only by the provider client's factory
(Q5); never a value in a message (R-11, R-23). The helper and the valid tables come from test_settings.py."""

import re
from pathlib import Path

import pytest
from test_settings import BACKEND, FAKE_KEY, PROVIDER, V1, _load

from libtool.settings import SettingsError, load_settings, require_provider_key

# Synthetic: the refused message, and a proxy whose credentials are built at runtime and must never show.
REFUSED = "the key is read only as PROVIDER_API_KEY and names starting ANTHROPIC_ are refused (R-11)"
PROXY_SECRET = "x" * 12
PROXY = f"http://operator:{PROXY_SECRET}@proxy.campus.test:3128"
# A synthetic CA certificate (CN "Library Tool synthetic test CA", EC P-256, CA:TRUE, valid until 2126), made once with
# openssl for this test, its private key discarded: the public certificate alone, since the stdlib cannot make one.
SYNTHETIC_CA = """-----BEGIN CERTIFICATE-----
MIIBmDCCAT6gAwIBAgIUQ342Re31u0RGlqmVXDEhtackvbAwCgYIKoZIzj0EAwIw
KTEnMCUGA1UEAwweTGlicmFyeSBUb29sIHN5bnRoZXRpYyB0ZXN0IENBMCAXDTI2
MTEwNzA1NTQyMFoYDzIxMjYxMDE0MDU1NDIwWjApMScwJQYDVQQDDB5MaWJyYXJ5
IFRvb2wgc3ludGhldGljIHRlc3QgQ0EwWTATBgcqhkjOPQIBBggqhkjOPQMBBwNC
AAR01khKWZ6HCA2972g/CWsb+cXpDh+6+UJ1HxeJZtJJJy8vaMuGSlnDfPRP/80k
LanyLBgZ6SSVHGmRZerMyynro0IwQDAdBgNVHQ4EFgQUBRBrfPScrWviTIYrlRu4
+3HI3K0wDwYDVR0TAQH/BAUwAwEB/zAOBgNVHQ8BAf8EBAMCAQYwCgYIKoZIzj0E
AwIDSAAwRQIhAOocNXLRK/xfq79BS/hAVDAwUxamxg/y8bO9Z4gX3dfMAiB5LKQO
lZMbmWjXsSXwpRu4cuqQkObEEUju0luEPFA/VA==
-----END CERTIFICATE-----
"""


def test_committed_provider_table_loads() -> None:
    provider = load_settings(BACKEND / "settings.toml", None, {}).provider
    assert provider.base_url == "https://api.anthropic.com"
    # Decision 2 (a) of [DOC r60] (owner, 2026-12-26): 130 s for every call, at the output cap of 4,000 tokens.
    assert (provider.connect_timeout_s, provider.attempt_timeout_s, provider.job_margin_s) == (10.0, 130.0, 30.0)
    assert (provider.backoff_min_s, provider.backoff_max_s, provider.retry_after_max_s) == (2.0, 4.0, 20.0)
    # D-34 (owner, 2026-11-07): two attempts and the longest wait, then the margin; derived, never set.
    assert (provider.call_deadline_s, provider.job_deadline_s) == (280.0, 310.0)


BASE_URL = 'base_url = "https://api.anthropic.com"'
NOT_THE_API = (
    "provider.base_url: Value error, must be https://api.anthropic.com, or http on 127.0.0.1 (a local fake provider)"
)
NOT_AN_ORIGIN = "provider.base_url: Value error, must be an origin only: no credentials, path, query or fragment"
NOT_A_URL = "provider.base_url: Value error, must be a URL"
BACKOFF = "provider: Value error, needs backoff_min_s <= backoff_max_s <= retry_after_max_s"


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        (PROVIDER, "", "provider: Field required"),
        ("connect_timeout_s = 10.0\n", "", "provider.connect_timeout_s: Field required"),
        (
            "job_margin_s = 30.0\n",
            "job_margin_s = 30.0\nretries = 2\n",
            "provider.retries: Extra inputs are not permitted",
        ),
        (BASE_URL, 'base_url = "http://api.anthropic.com"', NOT_THE_API),
        (BASE_URL, 'base_url = "http://localhost:8123"', NOT_THE_API),
        (BASE_URL, 'base_url = "api.anthropic.com"', NOT_THE_API),
        (BASE_URL, 'base_url = "https://api.anthropic.com/v1"', NOT_AN_ORIGIN),
        (BASE_URL, 'base_url = "https://someone@api.anthropic.com"', NOT_AN_ORIGIN),
        (BASE_URL, 'base_url = "https://api.anthropic.com/?region=1"', NOT_AN_ORIGIN),
        (BASE_URL, 'base_url = "https://api.anthropic.com:99999"', "provider.base_url: Value error, must be a URL"),
        (
            "attempt_timeout_s = 450.0",
            "attempt_timeout_s = 59.0",
            "provider.attempt_timeout_s: Input should be greater than or equal to 60",
        ),
        (
            "attempt_timeout_s = 450.0",
            "attempt_timeout_s = 601.0",
            "provider.attempt_timeout_s: Input should be less than or equal to 600",
        ),
        (
            "attempt_timeout_s = 450.0",
            'attempt_timeout_s = "450"',
            "provider.attempt_timeout_s: Input should be a valid",
        ),
        (
            "connect_timeout_s = 10.0",
            "connect_timeout_s = 0.5",
            "provider.connect_timeout_s: Input should be greater than or equal to 1",
        ),
        ("backoff_min_s = 2.0", "backoff_min_s = 0.0", "provider.backoff_min_s: Input should be greater than 0"),
        ("backoff_min_s = 2.0", "backoff_min_s = 5.0", BACKOFF),
        ("backoff_max_s = 4.0", "backoff_max_s = 25.0", BACKOFF),
        (
            "retry_after_max_s = 20.0",
            "retry_after_max_s = 61.0",
            "provider.retry_after_max_s: Input should be less than or equal to 60",
        ),
        (
            "job_margin_s = 30.0",
            "job_margin_s = 301.0",
            "provider.job_margin_s: Input should be less than or equal to 300",
        ),
        ("verified = 2026-11-07", 'verified = "2026-11-07"', "provider.prices.verified: Input should be a valid date"),
        (
            "verified = 2026-11-07",
            "verified = 2026-11-07T00:00:00",
            "provider.prices.verified: Input should be a valid",
        ),
        (
            'source = "https://platform.claude.com/docs/en/about-claude/pricing"',
            'source = "https://example.test/pricing"',
            "provider.prices.source: Value error, must be Anthropic's pricing page",
        ),
        (
            "us_multiplier = 1.1",
            "us_multiplier = 1.0",
            "provider.prices.us_multiplier: Input should be greater than 1",
        ),
        (
            "[provider.prices.models.claude-sonnet-5-5]",
            "[provider.prices.models.Claude-Sonnet-5-5]",
            "provider.prices.models: Value error, each key must be an exact model id",
        ),
        (
            "[provider.prices.models.claude-sonnet-5-5]\ninput = 2.00\ncache_write = 2.50\ncache_read = 0.10\n"
            "output = 10.00\n",
            "models = {}\n",
            "provider.prices.models: Dictionary should have at least 1 item",
        ),
        ("output = 10.00\n", "", "provider.prices.models.claude-sonnet-5-5.output: Field required"),
        ("input = 2.00", "input = 0", "provider.prices.models.claude-sonnet-5-5.input: Input should be greater than 0"),
        (
            "input = 2.00",
            "input = 2000",
            "provider.prices.models.claude-sonnet-5-5.input: Input should be less than or equal to 1000",
        ),
        ("input = 2.00", 'input = "2.00"', "provider.prices.models.claude-sonnet-5-5.input: Input should be a valid"),
        ("output = 10.00", "output = 10.00\nbatch = 5.00", "claude-sonnet-5-5.batch: Extra inputs are not permitted"),
    ],
    ids=[
        "missing table",
        "missing key",
        "unknown key",
        "base URL over http",
        "base URL on localhost",
        "base URL without a scheme",
        "base URL with a path",
        "base URL with credentials",
        "base URL with a query",
        "base URL with a bad port",
        "attempt timeout below 60 s",
        "attempt timeout above 600 s",
        "attempt timeout as text",
        "connect timeout below 1 s",
        "backoff of zero",
        "backoff minimum above its maximum",
        "backoff maximum above the longest retry-after",
        "retry-after above 60 s",
        "margin above 300 s",
        "price date as text",
        "price date with a time",
        "price source elsewhere",
        "US multiplier of 1",
        "model id not exact",
        "no model",
        "a missing price",
        "a price of zero",
        "a price slip",
        "a price as text",
        "an unknown price",
    ],
)
def test_provider_settings_refusals_name_the_setting(tmp_path: Path, old: str, new: str, expected: str) -> None:
    assert old in PROVIDER
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, provider=PROVIDER.replace(old, new, 1))
    assert caught.value.code == "CONFIG_INVALID"
    assert len(caught.value.problems) == 1
    assert expected in caught.value.problems[0]


def test_base_url_override_comes_from_the_environment_or_env_file(tmp_path: Path) -> None:
    from_file = _load(tmp_path, env="PROVIDER_BASE_URL=http://127.0.0.1:8123\n")
    assert from_file.provider.base_url == "http://127.0.0.1:8123"
    environ = {"PROVIDER_BASE_URL": "http://127.0.0.1:9000/"}
    assert _load(tmp_path, env="PROVIDER_BASE_URL=https://api.anthropic.com\n", environ=environ).provider.base_url == (
        "http://127.0.0.1:9000/"
    )
    with pytest.raises(SettingsError, match=re.escape("provider.base_url: Value error, must be https")):
        _load(tmp_path, environ={"PROVIDER_BASE_URL": "http://localhost:8123"})


# Decision 2 (a) (owner, 2026-11-07): the key goes only to https://api.anthropic.com or to a fake provider over http on
# 127.0.0.1; every other host, look-alikes included, every userinfo part and every other port or scheme is refused.
@pytest.mark.parametrize(
    "url",
    [
        "https://api.anthropic.com",
        "https://api.anthropic.com/",
        "https://API.Anthropic.COM",
        "https://api.anthropic.com:443",
        "http://127.0.0.1",
        "http://127.0.0.1:8123",
        "http://127.0.0.1:8123/",
    ],
)
def test_base_url_accepts_the_api_and_a_local_fake_provider(tmp_path: Path, url: str) -> None:
    assert _load(tmp_path, environ={"PROVIDER_BASE_URL": url}).provider.base_url == url


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        ("https://api.anthropic.com.example.test", NOT_THE_API),
        ("https://api-anthropic.com", NOT_THE_API),
        ("https://api.anthropic.co", NOT_THE_API),
        ("https://apianthropic.com", NOT_THE_API),
        ("https://api.anthrop1c.com", NOT_THE_API),
        ("https://\u0430pi.anthropic.com", NOT_THE_API),
        ("https://anthropic.com", NOT_THE_API),
        ("https://console.anthropic.com", NOT_THE_API),
        ("https://api.anthropic.com.", NOT_THE_API),
        ("https://someone@api.anthropic.com", NOT_AN_ORIGIN),
        ("https://:secret@api.anthropic.com", NOT_AN_ORIGIN),
        ("http://someone@127.0.0.1:8123", NOT_AN_ORIGIN),
        ("https://api.anthropic.com@example.test", NOT_THE_API),
        ("https://api.anthropic.com\\@example.test", NOT_THE_API),
        ("https://api.anthropic.com:8443", NOT_THE_API),
        ("https://api.anthropic.com:80", NOT_THE_API),
        ("https://api.anthropic.com:99999", NOT_A_URL),
        ("http://api.anthropic.com", NOT_THE_API),
        ("ftp://api.anthropic.com", NOT_THE_API),
        ("wss://api.anthropic.com", NOT_THE_API),
        ("https://127.0.0.1:8123", NOT_THE_API),
        ("http://localhost:8123", NOT_THE_API),
        ("http://127.0.0.2", NOT_THE_API),
        ("http://[::1]:8123", NOT_THE_API),
        ("file:///etc/hosts", NOT_THE_API),
        (" https://api.anthropic.com", NOT_A_URL),
        ("https://api.anthropic.com\t", NOT_A_URL),
        ("https://api.anthropic.com\u0000", NOT_A_URL),
    ],
    ids=[
        "the API host as a subdomain",
        "a hyphen for the dot",
        "another top-level domain",
        "no dot",
        "a digit for a letter",
        "a Cyrillic letter",
        "the parent domain",
        "another Anthropic host",
        "a trailing dot",
        "a user name",
        "a password",
        "a user name on the fake provider",
        "the API host as the user name",
        "a backslash before the at sign",
        "another https port",
        "port 80",
        "a port out of range",
        "http to the API",
        "ftp",
        "a web socket",
        "https to the loopback",
        "localhost",
        "another loopback address",
        "IPv6 loopback",
        "a file",
        "a leading space",
        "a trailing tab",
        "a NUL character",
    ],
)
def test_base_url_refuses_every_other_origin(tmp_path: Path, url: str, expected: str) -> None:
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, environ={"PROVIDER_BASE_URL": url})
    assert caught.value.problems == [expected]


def test_proxy_url_comes_from_the_environment_and_never_shows(tmp_path: Path) -> None:
    for settings in (
        _load(tmp_path, env=f"PROVIDER_PROXY_URL={PROXY}\n"),
        _load(tmp_path, environ={"PROVIDER_PROXY_URL": PROXY}),
    ):
        assert settings.provider_proxy_url is not None
        assert settings.provider_proxy_url.get_secret_value() == PROXY
        for text in (repr(settings), str(settings), settings.model_dump_json()):
            assert PROXY_SECRET not in text
    plain = _load(tmp_path, environ={"PROVIDER_PROXY_URL": "https://proxy.campus.test"})
    assert plain.provider_proxy_url is not None


@pytest.mark.parametrize(
    "proxy",
    [
        f"socks5://operator:{PROXY_SECRET}@proxy.campus.test:1080",
        f"http://operator:{PROXY_SECRET}@proxy.campus.test:3128/path",
        f"http://operator:{PROXY_SECRET}@proxy.campus.test:99999",
        f"http://operator:{PROXY_SECRET}@proxy.campus.test:3128?x=1",
        f"proxy.campus.test:3128#{PROXY_SECRET}",
        "http://",
        "",
    ],
    ids=["socks", "a path", "a bad port", "a query", "no scheme", "no host", "blank"],
)
def test_proxy_url_refusals_never_show_the_value(tmp_path: Path, proxy: str) -> None:
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, env=f"PROVIDER_PROXY_URL={proxy}\n")
    assert caught.value.problems == [
        "provider_proxy_url: Value error, must be http://host:port or https://host:port, credentials allowed"
    ]
    assert PROXY_SECRET not in str(caught.value)


def test_proxy_url_in_the_committed_file_is_refused(tmp_path: Path) -> None:
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, V1 + f"provider_proxy_url = '{PROXY}'\n")
    assert caught.value.problems == [
        "provider_proxy_url in settings.toml: secrets come only from the environment or backend/.env"
    ]
    assert PROXY_SECRET not in str(caught.value)


def test_ca_file_with_a_ca_certificate_loads(tmp_path: Path) -> None:
    ca = tmp_path / "synthetic-ca.pem"
    ca.write_text(SYNTHETIC_CA, encoding="utf-8")
    assert _load(tmp_path, env=f"PROVIDER_CA_FILE={ca}\n").provider_ca_file == str(ca)
    assert _load(tmp_path, environ={"PROVIDER_CA_FILE": str(ca)}).provider_ca_file == str(ca)


@pytest.mark.parametrize(
    ("content", "path", "expected"),
    [
        (None, "synthetic-ca.pem", "must be the absolute path of an existing file"),
        (None, "<tmp>/missing.pem", "must be the absolute path of an existing file"),
        (None, "<tmp>", "must be the absolute path of an existing file"),
        ("not a certificate\n", "<tmp>/synthetic-ca.pem", "must hold PEM certificates that Python's ssl module loads"),
        ("", "<tmp>/synthetic-ca.pem", "must hold PEM certificates that Python's ssl module loads"),
    ],
    ids=["a relative path", "a missing file", "a folder", "not PEM", "an empty file"],
)
def test_ca_file_refusals(tmp_path: Path, content: str | None, path: str, expected: str) -> None:
    if content is not None:
        (tmp_path / "synthetic-ca.pem").write_text(content, encoding="utf-8")
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, environ={"PROVIDER_CA_FILE": path.replace("<tmp>", str(tmp_path))})
    assert caught.value.problems == [f"provider_ca_file: Value error, {expected}"]


@pytest.mark.parametrize(
    "name",
    [
        "ANTHROPIC_LOG",
        "ANTHROPIC_CUSTOM_HEADERS",
        "ANTHROPIC_OPEN_TELEMETRY_TRACES_CONTENT_MODE",
        "ANTHROPIC_PROFILE",
        "ANTHROPIC_SYNTHETIC_NAME_NO_SDK_READS",
        "anthropic_log",
    ],
    ids=["log", "custom headers", "trace content", "profile", "a name the SDK does not use today", "lower case"],
)
@pytest.mark.parametrize("where", ["backend/.env", "the environment"])
def test_every_name_starting_anthropic_is_refused(tmp_path: Path, name: str, where: str) -> None:
    # Q3 (owner, 2026-11-07): the prefix, not a list, so a name the SDK adds later is refused too; one problem each,
    # never also an unknown setting, and never the value.
    with pytest.raises(SettingsError) as caught:
        if where == "backend/.env":
            _load(tmp_path, env=f"{name}={FAKE_KEY}\n")
        else:
            _load(tmp_path, environ={name: FAKE_KEY})
    assert caught.value.problems == [f"{name} in {where}: {REFUSED}"]
    assert FAKE_KEY not in str(caught.value)


def test_a_name_that_only_contains_anthropic_is_not_refused(tmp_path: Path) -> None:
    assert _load(tmp_path, environ={"MY_ANTHROPIC_NOTE": "1", "ANTHROPIC": "1"}).settings_version == 1
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, env="ANTHROPICLOG=1\n")
    assert caught.value.problems == ["ANTHROPICLOG in backend/.env: unknown setting"]


def test_the_key_is_required_only_by_the_provider_factory(tmp_path: Path) -> None:
    # Q5 (owner, 2026-11-07): a load without the key succeeds; the provider client's factory refuses it.
    without = _load(tmp_path)
    with pytest.raises(SettingsError) as caught:
        require_provider_key(without)
    assert caught.value.code == "CONFIG_INVALID"
    assert caught.value.problems == [
        "PROVIDER_API_KEY: required for calls to Claude; it comes only from backend/.env or the environment (R-11)"
    ]
    assert require_provider_key(_load(tmp_path, env=f"PROVIDER_API_KEY={FAKE_KEY}\n")).get_secret_value() == FAKE_KEY
