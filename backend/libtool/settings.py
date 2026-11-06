"""Typed settings that refuse bad configuration (R-23) and keep the provider key secret (R-11).

Sources, highest precedence first: named process environment variables, the untracked backend/.env, then the committed
backend/settings.toml. Secrets come only from the first two. A load raises CONFIG_INVALID (CLAUDE_V3.md 4.12) listing
every source problem together, or, once the sources are clean, every value problem; each names the setting and the
rule, never the value.
"""

import re
import tomllib
from collections.abc import Mapping
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationError, field_validator

# Environment variable -> setting. Only these names are read; backend/.env.example lists the same names (tested).
ENV_NAMES: Mapping[str, str] = {"PROVIDER_API_KEY": "provider_api_key"}
# Settings that never come from the committed file.
SECRET_SETTINGS = frozenset({"provider_api_key"})
# Claude Code and the Anthropic SDK read these names; the key is only ever PROVIDER_API_KEY (R-11).
REFUSED_NAMES = ("ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL")

# Claude's high-resolution image tier (Claude 4.7 and later models): the API leaves an image within both limits
# unresized. External facts, not tunables (Claude's vision documentation, read 2026-10-30: CLAUDE_V3_HISTORY.md
# [DOC r11]); every slot target must stay at or below them.
CLAUDE_MAX_EDGE_PX = 2576
CLAUDE_MAX_VISUAL_TOKENS = 4784
# Pillow warns above its default MAX_IMAGE_PIXELS and refuses above twice that; a max_pixels at or below it means an
# accepted image never trips Pillow's own check (tests compare it with PIL.Image.MAX_IMAGE_PIXELS).
PILLOW_WARNING_PIXELS = 89_478_485

_ENV_LINE = re.compile(r"([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)")


class SettingsError(Exception):
    """The configuration problems of one load; the message never contains a value."""

    code = "CONFIG_INVALID"

    def __init__(self, problems: list[str]) -> None:
        self.problems = problems
        super().__init__(f"{self.code}: " + "; ".join(problems))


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
    """The [logging] table (S-38; CLAUDE_V3.md 4.11): the console log's level, required, with no code default."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    # Exactly as the logging module spells them: `info`, TRACE or a number is refused, never converted (R-23).
    level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class Settings(BaseModel):
    """Every tunable of the backend; later steps add their fields here, never as constants elsewhere (4.3)."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    settings_version: Literal[1]
    images: ImageSettings
    logging: LoggingSettings
    # Optional until S-10 makes it required where provider calls happen (owner, 2026-10-29).
    provider_api_key: SecretStr | None = None

    @field_validator("provider_api_key")
    @classmethod
    def _key_is_trimmed(cls, value: SecretStr | None) -> SecretStr | None:
        if value is not None:
            text = value.get_secret_value()
            if not text.strip():
                raise ValueError("must not be blank")
            if text != text.strip():
                raise ValueError("must not start or end with whitespace")
        return value


def parse_env_file(text: str) -> dict[str, str]:
    """Read NAME=value lines; blank lines, full-line comments, CRLF, a BOM and matching quotes are allowed.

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
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            values[match.group(1)] = value
    if problems:
        raise SettingsError(problems)
    return values


def load_settings(settings_file: Path, env_file: Path | None, environ: Mapping[str, str]) -> Settings:
    """Load and validate every setting, or raise SettingsError: source problems first, then value problems.

    The caller passes the paths and the environment (S-18 passes os.environ at startup), so tests never depend on the
    real environment and never read the real backend/.env (R-11).
    """
    problems: list[str] = []
    data = _read_settings_file(settings_file, problems)
    dotenv: dict[str, str] = {}
    if env_file is not None and env_file.exists():
        try:
            dotenv = parse_env_file(env_file.read_text(encoding="utf-8"))
        except SettingsError as error:
            problems.extend(error.problems)
    refused = "the key is read only as PROVIDER_API_KEY (R-11)"
    for source, names in (("backend/.env", dotenv), ("the environment", environ)):
        problems += [f"{name} in {source}: {refused}" for name in REFUSED_NAMES if name in names]
    unknown = [name for name in dotenv if name not in ENV_NAMES and name not in REFUSED_NAMES]
    problems += [f"{name} in backend/.env: unknown setting" for name in unknown]
    for key in sorted(SECRET_SETTINGS & data.keys()):
        problems.append(f"{key} in {settings_file.name}: secrets come only from the environment or backend/.env")
    for name, key in ENV_NAMES.items():
        if name in environ:
            data[key] = environ[name]
        elif name in dotenv:
            data[key] = dotenv[name]
    if problems:
        raise SettingsError(problems)
    try:
        return Settings.model_validate(data)
    except ValidationError as error:
        # "from None": a chained ValidationError would print the input values, the key among them.
        details = error.errors(include_url=False, include_context=False, include_input=False)
        raise SettingsError([f"{'.'.join(map(str, item['loc']))}: {item['msg']}" for item in details]) from None


def _read_settings_file(path: Path, problems: list[str]) -> dict[str, object]:
    try:
        return tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        problems.append(f"{path.name}: file not found")
    except tomllib.TOMLDecodeError as error:
        problems.append(f"{path.name}: invalid TOML at line {error.lineno}")
    return {}
