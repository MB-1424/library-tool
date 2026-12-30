"""Typed settings that refuse bad configuration (R-23) and keep the provider key secret (R-11).

Sources, highest precedence first: named process environment variables, the untracked backend/.env, then the committed
backend/settings.toml. Secrets come only from the first two. A load raises CONFIG_INVALID (CLAUDE_V3.md 4.12) listing
every source problem together, or, once the sources are clean, every value problem; each names the setting and the
rule, never the value.
"""

import re
import ssl
from collections.abc import Iterable, Mapping
from datetime import date
from pathlib import Path
from typing import Literal, Self
from urllib.parse import SplitResult, urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    ValidationError,
    ValidationInfo,
    field_validator,
    model_validator,
)

from libtool.extraction.settings import ExtractionSettings
from libtool.server_settings import (
    DatabaseSettings,
    ItemSettings,
    JobSettings,
    LoginSettings,
    ServerSettings,
    checked_backup_dir,
    checked_data_dir,
)
from libtool.settings_files import NOT_UTF_8, read_settings_file
from libtool.settings_files import SettingsError as SettingsError  # the rest of the app takes both from here
from libtool.settings_files import parse_env_file as parse_env_file

# Environment variable -> setting; a dotted setting is a key inside a table. Only these names are read;
# backend/.env.example lists the same names (tested).
ENV_NAMES: Mapping[str, str] = {
    "PROVIDER_API_KEY": "provider_api_key",
    "PROVIDER_BASE_URL": "provider.base_url",
    "PROVIDER_PROXY_URL": "provider_proxy_url",
    "PROVIDER_CA_FILE": "provider_ca_file",
    "DATA_DIR": "data_dir",
    "BACKUP_DIR": "backup_dir",
}
# Settings that never come from the committed file, each with its reason: the key, and a proxy URL, which may hold
# credentials (R-11); paths that belong to one machine (I-77).
NOT_COMMITTED: Mapping[str, str] = {
    "provider_api_key": "secrets come",
    "provider_proxy_url": "secrets come",
    "provider_ca_file": "a path of this machine comes",
    "data_dir": "a path of this machine comes",
    "backup_dir": "a path of this machine comes",
}
# Claude Code and the Anthropic SDK read names starting ANTHROPIC_, some of which change requests even when the app
# passes the key and base URL itself (CLAUDE_V3_HISTORY.md [DOC r21]). Every such name is refused, in any case, so a
# name the SDK adds later is refused too (Q3, owner, 2026-11-07); the key is only ever PROVIDER_API_KEY (R-11).
REFUSED_PREFIX = "ANTHROPIC_"

# The only hosts the provider's base URL may name (decision 2 (a), owner, 2026-11-07): Anthropic's API over https, and
# the loopback address for a local fake provider over http (CLAUDE_V3.md 4.14).
API_HOST = "api.anthropic.com"
LOCAL_HOST = "127.0.0.1"

# Claude's high-resolution image tier (Claude 4.7 and later models): the API leaves an image within both limits
# unresized. External facts, not tunables (Claude's vision documentation, read 2026-10-30: CLAUDE_V3_HISTORY.md
# [DOC r11]); every slot target must stay at or below them.
CLAUDE_MAX_EDGE_PX = 2576
CLAUDE_MAX_VISUAL_TOKENS = 4784
# Pillow warns above its default MAX_IMAGE_PIXELS and refuses above twice that; a max_pixels at or below it means an
# accepted image never trips Pillow's own check (tests compare it with PIL.Image.MAX_IMAGE_PIXELS).
PILLOW_WARNING_PIXELS = 89_478_485


class SlotTarget(BaseModel):
    """One slot's size target (D-33): the edge and visual-token limits, within Claude's tier."""

    # Strict: a TOML string or float where an integer belongs is refused, never converted (R-23).
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    max_edge_px: int = Field(ge=28, le=CLAUDE_MAX_EDGE_PX)
    max_visual_tokens: int = Field(ge=1, le=CLAUDE_MAX_VISUAL_TOKENS)


class CropSettings(BaseModel):
    """The page crop (D-33, per side, verified edges): its switch, margin, and what makes a straight edge a page
    edge."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    enabled: bool
    margin: float = Field(ge=0, le=0.2)
    min_edge_contrast: int = Field(ge=1, le=255)
    min_edge_length: float = Field(gt=0, le=1)
    min_light_step: int = Field(ge=1, le=255)
    min_colour_step: int = Field(ge=1, le=255)
    max_inside_texture: float = Field(ge=0, le=1)
    max_outside_texture: float = Field(ge=0, le=1)
    min_paper_light: int = Field(ge=0, le=255)
    paper_tolerance: int = Field(ge=0, le=255)


class ImageSettings(BaseModel):
    """The [images] table (S-09; CLAUDE_V3.md 4.4): every image parameter is required; none has a code default."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    # The lower bounds refuse typos such as 64 for 64 MP; JPEG quality above 95 only grows the file (Pillow's docs).
    max_pixels: int = Field(ge=1_000_000, le=PILLOW_WARNING_PIXELS)
    jpeg_quality: int = Field(ge=1, le=95)
    thumbnail_long_edge_px: int = Field(ge=64, le=1024)
    decode_timeout_s: float = Field(gt=0, le=120)
    title_page: SlotTarget
    cover: SlotTarget
    abstract_page: SlotTarget
    crop: CropSettings


class LoggingSettings(BaseModel):
    """The [logging] table (S-38, S-18; CLAUDE_V3.md 4.11): the log's level and its files, required, no code default."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    # Exactly as the logging module spells them: `info`, TRACE or a number is refused, never converted (R-23).
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    # The lower bounds refuse typos such as 5 for 5 MB, and one file alone, which would have nothing to turn over to.
    file_max_bytes: int = Field(ge=100_000, le=100_000_000)
    files_kept: int = Field(ge=2, le=100)


class ModelPrices(BaseModel):
    """One model's prices in USD per million tokens, as Anthropic's pricing page lists them (CLAUDE_V3.md 4.11)."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    # The upper bound refuses a slip such as 2000 for 2.00; the dearest model listed costs $50 per million tokens.
    input: float = Field(gt=0, le=1000)
    cache_write: float = Field(gt=0, le=1000)
    cache_read: float = Field(gt=0, le=1000)
    output: float = Field(gt=0, le=1000)


class PriceTable(BaseModel):
    """The dated price table (S-10): a model without a row is refused, never costed at zero."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    verified: date
    source: str
    us_multiplier: float = Field(gt=1, le=2)
    models: dict[str, ModelPrices] = Field(min_length=1)

    @field_validator("source")
    @classmethod
    def _source_is_anthropics_pricing_page(cls, value: str) -> str:
        if not value.startswith("https://platform.claude.com/"):
            raise ValueError("must be Anthropic's pricing page on https://platform.claude.com/")
        return value

    @field_validator("models")
    @classmethod
    def _models_are_exact_ids(cls, value: dict[str, ModelPrices]) -> dict[str, ModelPrices]:
        if not all(re.fullmatch(r"claude-[a-z0-9]+(-[a-z0-9]+)*", model) for model in value):
            raise ValueError("each key must be an exact model id such as claude-sonnet-5-5")
        return value


class ProviderSettings(BaseModel):
    """The [provider] table (S-10; CLAUDE_V3.md 4.5, 4.6): the API's origin, the deadlines and the prices."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    base_url: str
    # Seconds (D-34). A request that is not streamed has 10 minutes at most (the SDK's and the API's limit).
    connect_timeout_s: float = Field(ge=1, le=60)
    attempt_timeout_s: float = Field(ge=60, le=600)
    backoff_min_s: float = Field(gt=0)
    backoff_max_s: float = Field(gt=0)
    retry_after_max_s: float = Field(gt=0, le=60)
    job_margin_s: float = Field(ge=0, le=300)
    prices: PriceTable

    @field_validator("base_url")
    @classmethod
    def _base_url_is_the_api_or_a_local_fake(cls, value: str) -> str:
        # The key goes only to Anthropic's API or to a fake provider on this machine (decision 2 (a) of
        # CLAUDE_V3_HISTORY.md [DOC r22], owner, 2026-11-07): any other host, look-alikes included, scheme or port is
        # refused at startup.
        if any(char.isspace() or not char.isprintable() for char in value):
            raise ValueError("must be a URL")
        parts = _url_parts(value, "must be a URL")
        api = parts.scheme == "https" and parts.hostname == API_HOST and parts.port in (None, 443)
        local = parts.scheme == "http" and parts.hostname == LOCAL_HOST
        if not api and not local:
            raise ValueError(f"must be https://{API_HOST}, or http on {LOCAL_HOST} (a local fake provider)")
        if parts.username is not None or parts.query or parts.fragment or parts.path not in ("", "/"):
            raise ValueError("must be an origin only: no credentials, path, query or fragment")
        return value

    @model_validator(mode="after")
    def _backoff_within_the_longest_wait(self) -> Self:
        if not self.backoff_min_s <= self.backoff_max_s <= self.retry_after_max_s:
            raise ValueError("needs backoff_min_s <= backoff_max_s <= retry_after_max_s")
        return self

    @property
    def call_deadline_s(self) -> float:
        """Two attempts and the longest wait between them (CLAUDE_V3.md 4.6), derived, never set."""
        return 2 * self.attempt_timeout_s + self.retry_after_max_s

    @property
    def job_deadline_s(self) -> float:
        """The call deadline and a margin; a job's calls run concurrently (CLAUDE_V3.md 4.6), derived, never set."""
        return self.call_deadline_s + self.job_margin_s


class Settings(BaseModel):
    """Every tunable of the backend; later steps add their fields here, never as constants elsewhere (4.3)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    settings_version: Literal[1]
    server: ServerSettings
    database: DatabaseSettings
    login: LoginSettings
    items: ItemSettings
    jobs: JobSettings
    images: ImageSettings
    logging: LoggingSettings
    provider: ProviderSettings
    extraction: ExtractionSettings
    # Optional at load; the provider client's factory requires it (`require_provider_key`; Q5, owner, 2026-11-07).
    provider_api_key: SecretStr | None = None
    # The network as configured, never discovered from the environment or the OS (Q4, owner, 2026-11-07): a proxy only
    # when the network needs one, and a CA file, which replaces the OS trust store, only behind TLS inspection.
    provider_proxy_url: SecretStr | None = None
    provider_ca_file: str | None = None
    # Optional at load; only the server requires it (`require_data_dir`).
    data_dir: str | None = None
    # Optional: where a second copy of each backup goes (4.8).
    backup_dir: str | None = None

    @field_validator("extraction")
    @classmethod
    def _models_have_prices(cls, value: ExtractionSettings, info: ValidationInfo) -> ExtractionSettings:
        # A model without a price row is refused before any call (4.11); `provider` is validated first, and when it
        # failed its own problem is reported instead.
        provider = info.data.get("provider")
        if isinstance(provider, ProviderSettings):
            calls = (("metadata", value.metadata), ("abstract", value.abstract))
            missing = [f"{name}.model" for name, call in calls if call.model not in provider.prices.models]
            if missing:
                raise ValueError(f"{', '.join(missing)}: needs a row in [provider.prices]")
        return value

    @field_validator("provider_api_key")
    @classmethod
    def _key_is_trimmed(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None:
            text = value.get_secret_value()
            if not text.strip():
                raise ValueError("must not be blank")
            if text != text.strip():
                raise ValueError("must not start or end with whitespace")
            # Anything else breaks the HTTP header the key travels in, in each call and without a code (I-71).
            if not (text.isascii() and text.isprintable()):
                raise ValueError("must hold printable ASCII characters only")
        return value

    @field_validator("provider_proxy_url")
    @classmethod
    def _proxy_is_an_http_proxy(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None:
            rule = "must be http://host:port or https://host:port, credentials allowed"
            parts = _url_parts(value.get_secret_value(), rule)
            if parts.scheme not in ("http", "https") or not parts.hostname:
                raise ValueError(rule)
            if parts.query or parts.fragment or parts.path not in ("", "/"):
                raise ValueError(rule)
        return value

    @field_validator("provider_ca_file")
    @classmethod
    def _ca_file_loads(cls, value: str | None) -> str | None:
        if value is None:
            return None
        path = Path(value)
        if not path.is_absolute() or not path.is_file():
            raise ValueError("must be the absolute path of an existing file")
        try:
            context = ssl.create_default_context(cafile=value)
        except OSError, ValueError:  # ssl.SSLError is an OSError
            raise ValueError("must hold PEM certificates that Python's ssl module loads") from None
        if not context.get_ca_certs():
            raise ValueError("must hold at least one CA certificate")
        return value

    @field_validator("data_dir")
    @classmethod
    def _data_dir_is_a_folder_of_its_own(cls, value: str | None) -> str | None:
        return None if value is None else checked_data_dir(value)

    @field_validator("backup_dir")
    @classmethod
    def _backup_dir_is_another_folder(cls, value: str | None, info: ValidationInfo) -> str | None:
        return None if value is None else checked_backup_dir(value, info.data.get("data_dir"))


def refused_names(names: Iterable[str], source: str) -> list[str]:
    """One problem per name starting ANTHROPIC_, in any case (Q3, owner, 2026-11-07). The provider client's factory
    applies it to the process environment as well, since the SDK reads os.environ itself."""
    message = "the key is read only as PROVIDER_API_KEY and names starting ANTHROPIC_ are refused (R-11)"
    return [f"{name} in {source}: {message}" for name in sorted(names) if _refused(name)]


def require_provider_key(settings: Settings) -> SecretStr:
    """The key, for the provider client's factory (Q5, owner, 2026-11-07): a process that calls Claude stops at its
    start without one, while every other load (the image check, the tests) needs none."""
    if settings.provider_api_key is None:
        raise SettingsError(
            [
                "PROVIDER_API_KEY: required for calls to Claude; it comes only from backend/.env or the "
                "environment (R-11)"
            ]
        )
    return settings.provider_api_key


def require_data_dir(settings: Settings) -> Path:
    """The server's data folder. It must exist: a folder made here would turn a mistyped path, or a disk that is not
    connected, into a new and empty database without a word (R-15)."""
    if settings.data_dir is None:
        raise SettingsError(["DATA_DIR: required by the server; it comes only from backend/.env or the environment"])
    if not Path(settings.data_dir).is_dir():
        raise SettingsError(["DATA_DIR: must be an existing folder; create it first"])
    return Path(settings.data_dir)


def load_settings(settings_file: Path, env_file: Path | None, environ: Mapping[str, str]) -> Settings:
    """Load and validate every setting, or raise SettingsError: source problems first, then value problems.

    The caller passes the paths and the environment (S-18 passes os.environ at startup), so tests never depend on the
    real environment and never read the real backend/.env (R-11).
    """
    problems: list[str] = []
    data = read_settings_file(settings_file, problems)
    dotenv: dict[str, str] = {}
    if env_file is not None and env_file.exists():
        try:
            dotenv = parse_env_file(env_file.read_text(encoding="utf-8"))
        except SettingsError as error:
            problems.extend(error.problems)
        except UnicodeDecodeError:  # it holds the file's bytes, the key among them: named, never quoted or chained
            problems.append(f"backend/.env: {NOT_UTF_8}")
        except OSError as error:
            problems.append(f"backend/.env: cannot be read ({type(error).__name__})")
    problems += refused_names(dotenv, "backend/.env") + refused_names(environ, "the environment")
    unknown = [name for name in dotenv if name not in ENV_NAMES and not _refused(name)]
    problems += [f"{name} in backend/.env: unknown setting" for name in unknown]
    for key in sorted(NOT_COMMITTED.keys() & data.keys()):
        problems.append(
            f"{key} in {settings_file.name}: {NOT_COMMITTED[key]} only from the environment or backend/.env"
        )
    for name, key in ENV_NAMES.items():
        if name in environ:
            _set(data, key, environ[name])
        elif name in dotenv:
            _set(data, key, dotenv[name])
    if problems:
        raise SettingsError(problems)
    try:
        return Settings.model_validate(data)
    except ValidationError as error:
        # "from None": a chained ValidationError would print the input values, the key among them.
        details = error.errors(include_url=False, include_context=False, include_input=False)
        raise SettingsError([f"{'.'.join(map(str, item['loc']))}: {item['msg']}" for item in details]) from None


def _refused(name: str) -> bool:
    return name.upper().startswith(REFUSED_PREFIX)


def _set(data: dict[str, object], key: str, value: str) -> None:
    # A dotted setting is a key inside its table; a table the file got wrong stays as it is, for validation to report.
    table, _, field = key.rpartition(".")
    if not table:
        data[key] = value
        return
    section = data.setdefault(table, {})
    if isinstance(section, dict):
        section[field] = value


def _url_parts(value: str, rule: str) -> SplitResult:
    """The URL's parts with its port checked; a malformed URL raises `rule` alone, never the value."""
    try:
        parts = urlsplit(value)
        _ = parts.port  # reading the port is what checks it
    except ValueError:
        raise ValueError(rule) from None
    return parts
