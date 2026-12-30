"""Settings refuse bad configuration and never reveal the key (R-11, R-23; S-07 AC-3)."""

import codecs
import os
import re
import sys
from collections.abc import Mapping
from pathlib import Path

import pytest
from PIL import Image

from libtool import server_settings
from libtool.settings import (
    ENV_NAMES,
    PILLOW_WARNING_PIXELS,
    Settings,
    SettingsError,
    SlotTarget,
    load_settings,
    parse_env_file,
    require_data_dir,
)

BACKEND = Path(__file__).resolve().parents[2]
# A synthetic key, built at runtime so that no committed string matches the doc lint's item 6 pattern (MF-47).
FAKE_KEY = "-".join(["sk", "ant", "test", "x" * 24])
V1 = "settings_version = 1\n"
# A valid [images] table (S-09). _load appends it after the top-level keys: a key below a table header joins that table.
IMAGES = """
[images]
max_pixels = 64_000_000
jpeg_quality = 90
thumbnail_long_edge_px = 480
decode_timeout_s = 20.0
[images.title_page]
max_edge_px = 2576
max_visual_tokens = 4784
[images.cover]
max_edge_px = 2576
max_visual_tokens = 4784
[images.abstract_page]
max_edge_px = 2576
max_visual_tokens = 4784
[images.crop]
enabled = true
margin = 0.03
min_edge_contrast = 10
min_edge_length = 0.5
min_light_step = 15
min_colour_step = 8
max_inside_texture = 0.35
max_outside_texture = 0.45
min_paper_light = 120
paper_tolerance = 45
"""
# A valid [logging] table (S-38), appended after the [images] tables.
LOGGING = """
[logging]
level = "INFO"
file_max_bytes = 5_000_000
files_kept = 10
"""
# A valid [server] table (S-18), appended after the [extraction] tables.
SERVER = """
[server]
host = "127.0.0.1"
port = 8000
backup_check_minutes = 60
"""
# A valid [database] table (S-18 round 2), appended after it.
DATABASE = """
[database]
busy_timeout_ms = 5_000
daily_backups_kept = 30
upgrade_backups_kept = 10
"""
# A valid [login] table (S-19), appended after it.
LOGIN = """
[login]
idle_hours = 8
longest_days = 7
wrong_tries = 5
wrong_tries_minutes = 15
"""
# A valid [items] table (S-20), appended after it.
ITEMS = """
[items]
max_photo_bytes = 25_000_000
max_body_bytes = 1_000_000
photos_kept_days = 30
"""
# A valid [jobs] table (S-21), appended after it.
JOBS = """
[jobs]
at_once = 2
store_again_s = 1.0
"""
# A valid [provider] table (S-10), appended last; one model row is enough here (test_provider_pricing.py reads the
# committed table).
PROVIDER = """
[provider]
base_url = "https://api.anthropic.com"
connect_timeout_s = 10.0
attempt_timeout_s = 450.0
backoff_min_s = 2.0
backoff_max_s = 4.0
retry_after_max_s = 20.0
job_margin_s = 30.0
[provider.prices]
verified = 2026-11-07
source = "https://platform.claude.com/docs/en/about-claude/pricing"
us_multiplier = 1.1
[provider.prices.models.claude-sonnet-5-5]
input = 2.00
cache_write = 2.50
cache_read = 0.10
output = 10.00
"""
# A valid [extraction] table (S-11), appended after the [provider] table: both calls use the helper's one priced model.
EXTRACTION = """
[extraction]
language_deciding_share = 0.70
[extraction.metadata]
model = "claude-sonnet-5-5"
effort = "medium"
thinking = "adaptive"
max_tokens = 16_000
[extraction.abstract]
model = "claude-sonnet-5-5"
effort = "medium"
thinking = "adaptive"
max_tokens = 16_000
[extraction.flags]
page_min_chars = 100
page_max_chars = 6_000
repeat_words = 8
repeat_times = 3
hijri_years = [1300, 1500]
gregorian_years = [1900, 2100]
two_languages_min_share = 0.10
"""


def _load(
    tmp_path: Path,
    toml: str = V1,
    env: str | None = None,
    environ: Mapping[str, str] | None = None,
    images: str = IMAGES,
    logging_table: str = LOGGING,
    provider: str = PROVIDER,
    extraction: str = EXTRACTION,
    server: str = SERVER,
    database: str = DATABASE,
    login: str = LOGIN,
    items: str = ITEMS,
    jobs: str = JOBS,
) -> Settings:
    text = toml + images + logging_table + provider + extraction + server + database + login + items + jobs
    (tmp_path / "settings.toml").write_text(text, encoding="utf-8")
    if env is not None:
        (tmp_path / ".env").write_text(env, encoding="utf-8")
    return load_settings(tmp_path / "settings.toml", tmp_path / ".env", environ or {})


def test_committed_settings_file_loads() -> None:
    settings = load_settings(BACKEND / "settings.toml", None, {})
    assert settings.settings_version == 1
    assert settings.provider_api_key is None
    database = settings.database  # §4.8; the owner's rule for the backups
    assert (database.busy_timeout_ms, database.daily_backups_kept, database.upgrade_backups_kept) == (5_000, 30, 10)
    assert (settings.login.idle_hours, settings.login.longest_days) == (8, 7)  # §4.10; the owner's numbers
    assert (settings.login.wrong_tries, settings.login.wrong_tries_minutes) == (5, 15)  # §4.10
    assert (settings.items.max_photo_bytes, settings.items.max_body_bytes) == (25_000_000, 1_000_000)  # §4.4
    assert settings.items.photos_kept_days == 30  # D-21; the owner's number
    assert (settings.jobs.at_once, settings.jobs.store_again_s, settings.provider.job_deadline_s) == (
        2,
        1.0,
        310,
    )  # §4.7
    images = settings.images
    assert (images.max_pixels, images.jpeg_quality, images.thumbnail_long_edge_px) == (64_000_000, 90, 480)
    # One setting per slot (D-33), all three starting at Claude's tier (Q3 of [DOC r11]).
    for slot in (images.title_page, images.cover, images.abstract_page):
        assert slot == SlotTarget(max_edge_px=2576, max_visual_tokens=4784)
    assert images.decode_timeout_s == 20.0
    crop = images.crop
    assert (crop.enabled, crop.margin, crop.min_edge_contrast, crop.min_edge_length) == (True, 0.03, 10, 0.5)
    assert (crop.min_light_step, crop.min_colour_step, crop.min_paper_light, crop.paper_tolerance) == (15, 8, 120, 45)
    assert (crop.max_inside_texture, crop.max_outside_texture) == (0.35, 0.45)


def test_max_pixels_bound_is_pillows_warning_line() -> None:
    assert Image.MAX_IMAGE_PIXELS == PILLOW_WARNING_PIXELS


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        (
            "[images.title_page]\nmax_edge_px = 2576",
            "[images.title_page]\nmax_edge_px = 2577",
            "images.title_page.max_edge_px: Input should be less than or equal to 2576",
        ),
        (
            "[images.cover]\nmax_edge_px = 2576\nmax_visual_tokens = 4784",
            "[images.cover]\nmax_edge_px = 2576\nmax_visual_tokens = 4785",
            "images.cover.max_visual_tokens: Input should be less than or equal to 4784",
        ),
        ("jpeg_quality = 90", "jpeg_quality = 0", "images.jpeg_quality: Input should be greater than or equal to 1"),
        ("jpeg_quality = 90", "jpeg_quality = 96", "images.jpeg_quality: Input should be less than or equal to 95"),
        ("jpeg_quality = 90", "jpeg_quality = '90'", "images.jpeg_quality: Input should be a valid integer"),
        ("max_pixels = 64_000_000", "max_pixels = 64", "images.max_pixels: Input should be greater than or equal to"),
        (
            "max_pixels = 64_000_000",
            "max_pixels = 89_478_486",
            "images.max_pixels: Input should be less than or equal to 89478485",
        ),
        (
            "thumbnail_long_edge_px = 480",
            "thumbnail_long_edge_px = 4800",
            "images.thumbnail_long_edge_px: Input should be less than or equal to 1024",
        ),
        (
            "[images.abstract_page]\nmax_edge_px = 2576",
            "[images.abstract_page]\nmax_edge_px = 2576.0",
            "images.abstract_page.max_edge_px: Input should be a valid integer",
        ),
        ("jpeg_quality = 90\n", "", "images.jpeg_quality: Field required"),
        ("[images]\n", "[images]\ncolour = 1\n", "images.colour: Extra inputs are not permitted"),
        ("[images.cover]\nmax_edge_px = 2576\nmax_visual_tokens = 4784\n", "", "images.cover: Field required"),
        (IMAGES, "", "images: Field required"),
        (
            "decode_timeout_s = 20.0",
            "decode_timeout_s = 0.0",
            "images.decode_timeout_s: Input should be greater than 0",
        ),
        ("margin = 0.03", "margin = 0.5", "images.crop.margin: Input should be less than or equal to 0.2"),
        ("enabled = true", "enabled = 'yes'", "images.crop.enabled: Input should be a valid boolean"),
        (
            "min_edge_contrast = 10",
            "min_edge_contrast = 0",
            "images.crop.min_edge_contrast: Input should be greater than or equal to 1",
        ),
        (
            "min_edge_length = 0.5",
            "min_edge_length = 0.0",
            "images.crop.min_edge_length: Input should be greater than 0",
        ),
        (
            "min_light_step = 15",
            "min_light_step = 0",
            "images.crop.min_light_step: Input should be greater than or equal to 1",
        ),
        (
            "min_colour_step = 8",
            "min_colour_step = 300",
            "images.crop.min_colour_step: Input should be less than or equal to 255",
        ),
        (
            "max_inside_texture = 0.35",
            "max_inside_texture = 1.5",
            "images.crop.max_inside_texture: Input should be less than or equal to 1",
        ),
        (
            "max_outside_texture = 0.45",
            "max_outside_texture = -0.1",
            "images.crop.max_outside_texture: Input should be greater than or equal to 0",
        ),
        (
            "min_paper_light = 120",
            "min_paper_light = 256",
            "images.crop.min_paper_light: Input should be less than or equal to 255",
        ),
        (
            "paper_tolerance = 45",
            "paper_tolerance = 45.5",
            "images.crop.paper_tolerance: Input should be a valid integer",
        ),
        ("[images.crop]\n", "[images.crop]\nborder = 2\n", "images.crop.border: Extra inputs are not permitted"),
        (
            "[images.crop]\n",
            "[images.crop]\nmax_edges_beyond = 0.002\n",
            "images.crop.max_edges_beyond: Extra inputs are not permitted",
        ),
    ],
    ids=[
        "edge above the tier",
        "tokens above the tier",
        "quality 0",
        "quality 96",
        "quality as text",
        "max_pixels typo",
        "max_pixels above Pillow's line",
        "thumbnail too large",
        "edge as a float",
        "missing key",
        "unknown key",
        "missing slot",
        "missing table",
        "timeout of zero",
        "margin too wide",
        "switch as text",
        "contrast of zero",
        "edge length of zero",
        "light step of zero",
        "colour step above 255",
        "inside texture above 1",
        "outside texture below 0",
        "paper light above 255",
        "paper tolerance as a float",
        "unknown crop key",
        "round 4's removed crop key",
    ],
)
def test_image_settings_refusals_name_the_setting(tmp_path: Path, old: str, new: str, expected: str) -> None:
    assert old in IMAGES
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, images=IMAGES.replace(old, new, 1))
    assert caught.value.code == "CONFIG_INVALID"
    assert expected in str(caught.value)


def test_committed_logging_table_loads() -> None:
    # S-38 AC-7: the level's starting value (Q2 of [DOC r17], owner, 2026-11-06); the files' size and number (S-18).
    logging = load_settings(BACKEND / "settings.toml", None, {}).logging
    assert (logging.level, logging.file_max_bytes, logging.files_kept) == ("INFO", 5_000_000, 10)


AT_LEAST, AT_MOST = "Input should be greater than or equal to", "Input should be less than or equal to"
NOT_A_LEVEL = "logging.level: Input should be 'DEBUG', 'INFO', 'WARNING', 'ERROR' or 'CRITICAL'"


@pytest.mark.parametrize(
    ("new", "expected"),
    [
        ("", "logging: Field required"),
        (LOGGING.replace('level = "INFO"\n', ""), "logging.level: Field required"),
        (LOGGING.replace("files_kept = 10\n", ""), "logging.files_kept: Field required"),
        (LOGGING + "format = 'json'\n", "logging.format: Extra inputs are not permitted"),
        (LOGGING.replace('"INFO"', '"info"'), NOT_A_LEVEL),
        (LOGGING.replace('"INFO"', '"TRACE"'), NOT_A_LEVEL),
        (LOGGING.replace('"INFO"', "20"), NOT_A_LEVEL),
        (LOGGING.replace("5_000_000", "99_999"), f"logging.file_max_bytes: {AT_LEAST} 100000"),
        (LOGGING.replace("5_000_000", "100_000_001"), f"logging.file_max_bytes: {AT_MOST} 100000000"),
        (LOGGING.replace("= 10", "= 1"), f"logging.files_kept: {AT_LEAST} 2"),
        (LOGGING.replace("= 10", "= 101"), f"logging.files_kept: {AT_MOST} 100"),
        (LOGGING.replace("= 10", "= 10.0"), "logging.files_kept: Input should be a valid integer"),
    ],
)
def test_logging_settings_refusals_name_the_setting(tmp_path: Path, new: str, expected: str) -> None:
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, logging_table=new)
    assert caught.value.code == "CONFIG_INVALID"
    assert caught.value.problems == [expected]


def test_the_committed_server_table_listens_on_this_machine_only() -> None:
    server = load_settings(BACKEND / "settings.toml", None, {}).server
    assert (server.host, server.port, server.backup_check_minutes) == ("127.0.0.1", 8000, 60)


@pytest.mark.parametrize(("host", "port"), [("127.0.0.1", 1024), ("127.0.0.2", 65535), ("::1", 8000)])
def test_a_loopback_address_and_a_port_without_rights_are_taken(tmp_path: Path, host: str, port: int) -> None:
    server = _load(tmp_path, server=SERVER.replace("127.0.0.1", host).replace("8000", str(port))).server
    assert (server.host, server.port) == (host, port)


NOT_LOOPBACK = "server.host: Value error, must be a loopback address such as 127.0.0.1"
NOT_A_PORT = "server.port: Input should be a valid integer"


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        (SERVER, "", "server: Field required"),
        ('host = "127.0.0.1"\n', "", "server.host: Field required"),
        ("port = 8000\n", "", "server.port: Field required"),
        ("port = 8000\n", "port = 8000\nworkers = 2\n", "server.workers: Extra inputs are not permitted"),
        *(("127.0.0.1", host, NOT_LOOPBACK) for host in ("0.0.0.0", "::", "192.0.2.1", "localhost", "", " 127.0.0.1")),  # noqa: S104 - refused
        ("127.0.0.1", "127.0.0.1:8000", NOT_LOOPBACK),
        ('"127.0.0.1"', "2130706433", "server.host: Input should be a valid string"),  # 127.0.0.1 as one number
        ("8000", "0", f"server.port: {AT_LEAST} 1024"),
        ("8000", "80", f"server.port: {AT_LEAST} 1024"),
        ("8000", "65536", f"server.port: {AT_MOST} 65535"),
        *(("8000", port, NOT_A_PORT) for port in ("'8000'", "8000.0", "true")),
        ("backup_check_minutes = 60\n", "", "server.backup_check_minutes: Field required"),
        ("60", "0", f"server.backup_check_minutes: {AT_LEAST} 1"),
        ("60", "1_441", f"server.backup_check_minutes: {AT_MOST} 1440"),
    ],
)
def test_server_settings_refusals_name_the_setting(tmp_path: Path, old: str, new: str, expected: str) -> None:
    assert SERVER.count(old) == 1
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, server=SERVER.replace(old, new))
    assert caught.value.problems == [expected]


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("busy_timeout_ms = 5_000\n", "", "database.busy_timeout_ms: Field required"),
        ("5_000", "0", f"database.busy_timeout_ms: {AT_LEAST} 1"),
        ("5_000", "60_001", f"database.busy_timeout_ms: {AT_MOST} 60000"),
        ("5_000", "5.0", "database.busy_timeout_ms: Input should be a valid integer"),
        ("daily_backups_kept = 30\n", "", "database.daily_backups_kept: Field required"),
        ("30", "0", f"database.daily_backups_kept: {AT_LEAST} 1"),
        ("30", "1_001", f"database.daily_backups_kept: {AT_MOST} 1000"),
        ("upgrade_backups_kept = 10\n", "", "database.upgrade_backups_kept: Field required"),
        ("10", "0", f"database.upgrade_backups_kept: {AT_LEAST} 1"),
        ("10", "1_001", f"database.upgrade_backups_kept: {AT_MOST} 1000"),
        ("[database]", "[database]\npath = 'x'", "database.path: Extra inputs are not permitted"),
        (DATABASE, "", "database: Field required"),
    ],
)
def test_database_settings_refusals_name_the_setting(tmp_path: Path, old: str, new: str, expected: str) -> None:
    assert DATABASE.count(old) == 1
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, database=DATABASE.replace(old, new))
    assert caught.value.problems == [expected]


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("idle_hours = 8\n", "", "login.idle_hours: Field required"),
        ("8", "0", f"login.idle_hours: {AT_LEAST} 1"),
        ("8", "169", f"login.idle_hours: {AT_MOST} 168"),
        ("8", "0.5", "login.idle_hours: Input should be a valid integer"),
        ("longest_days = 7\n", "", "login.longest_days: Field required"),
        ("7", "0", f"login.longest_days: {AT_LEAST} 1"),
        ("7", "91", f"login.longest_days: {AT_MOST} 90"),
        ("wrong_tries = 5\n", "", "login.wrong_tries: Field required"),
        ("= 5", "= 0", f"login.wrong_tries: {AT_LEAST} 1"),
        ("= 5", "= 101", f"login.wrong_tries: {AT_MOST} 100"),
        ("wrong_tries_minutes = 15\n", "", "login.wrong_tries_minutes: Field required"),
        ("15", "0", f"login.wrong_tries_minutes: {AT_LEAST} 1"),
        ("15", "1441", f"login.wrong_tries_minutes: {AT_MOST} 1440"),
        (LOGIN, "", "login: Field required"),
    ],
)
def test_login_settings_refusals_name_the_setting(tmp_path: Path, old: str, new: str, expected: str) -> None:
    assert LOGIN.count(old) == 1
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, login=LOGIN.replace(old, new))
    assert caught.value.problems == [expected]


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("max_photo_bytes = 25_000_000\n", "", "items.max_photo_bytes: Field required"),
        ("25_000_000", "25", f"items.max_photo_bytes: {AT_LEAST} 1000000"),  # as if it were megabytes
        ("25_000_000", "100_000_001", f"items.max_photo_bytes: {AT_MOST} 100000000"),
        ("25_000_000", '"25 MB"', "items.max_photo_bytes: Input should be a valid integer"),
        ("max_body_bytes = 1_000_000\n", "", "items.max_body_bytes: Field required"),
        ("= 1_000_000", "= 9_999", f"items.max_body_bytes: {AT_LEAST} 10000"),
        ("= 1_000_000", "= 10_000_001", f"items.max_body_bytes: {AT_MOST} 10000000"),
        ("photos_kept_days = 30\n", "", "items.photos_kept_days: Field required"),
        ("= 30", "= 0", f"items.photos_kept_days: {AT_LEAST} 1"),
        ("= 30", "= 3_651", f"items.photos_kept_days: {AT_MOST} 3650"),
        ("= 30", "= 30.5", "items.photos_kept_days: Input should be a valid integer"),
        ("[items]\n", "[items]\ndays = 30\n", "items.days: Extra inputs are not permitted"),
        (ITEMS, "", "items: Field required"),
    ],
)
def test_item_settings_refusals_name_the_setting(tmp_path: Path, old: str, new: str, expected: str) -> None:
    assert ITEMS.count(old) == 1
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, items=ITEMS.replace(old, new))
    assert caught.value.problems == [expected]


@pytest.mark.parametrize(
    ("old", "new", "expected"),
    [
        ("at_once = 2\n", "", "jobs.at_once: Field required"),
        ("= 2", "= 0", f"jobs.at_once: {AT_LEAST} 1"),
        ("= 2", "= 11", f"jobs.at_once: {AT_MOST} 10"),
        ("store_again_s = 1.0\n", "", "jobs.store_again_s: Field required"),
        ("= 1.0", "= 0.0", "jobs.store_again_s: Input should be greater than 0"),
        ("= 1.0", "= 60.5", f"jobs.store_again_s: {AT_MOST} 60"),
        ("[jobs]\n", "[jobs]\nlimit_s = 310\n", "jobs.limit_s: Extra inputs are not permitted"),
        (JOBS, "", "jobs: Field required"),
    ],
)
def test_job_settings_refusals_name_the_setting(tmp_path: Path, old: str, new: str, expected: str) -> None:
    assert JOBS.count(old) == 1
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, jobs=JOBS.replace(old, new))
    assert caught.value.problems == [expected]


@pytest.mark.parametrize(
    ("host", "address"),
    [("127.0.0.1", "127.0.0.1:8000"), ("::1", "[::1]:8000"), ("0:0:0:0:0:0:0:1", "[::1]:8000")],
)
def test_the_apps_own_address_is_written_as_a_browser_writes_it(tmp_path: Path, host: str, address: str) -> None:
    assert SERVER.count("127.0.0.1") == 1
    assert _load(tmp_path, server=SERVER.replace("127.0.0.1", host)).server.address == address


# --- S-18: DATA_DIR -------------------------------------------------------------------------------------------------


def test_the_data_folder_comes_from_the_environment_or_the_env_file(tmp_path: Path) -> None:
    folder = tmp_path / "بيانات تجريبية"  # synthetic: a name with a space, in Arabic
    folder.mkdir()
    for settings in (
        _load(tmp_path, environ={"DATA_DIR": str(folder)}),
        _load(tmp_path, env=f"DATA_DIR='{folder}'\n"),
    ):
        assert require_data_dir(settings) == folder


def test_only_the_server_needs_a_data_folder_and_it_must_be_there(tmp_path: Path) -> None:
    # Both load: the evaluation and the checks need no folder. The server refuses, and makes none (R-15).
    missing = tmp_path / "missing"
    for environ, expected in (
        ({}, "DATA_DIR: required by the server"),
        ({"DATA_DIR": str(missing)}, "DATA_DIR: must be an existing folder"),
    ):
        settings = _load(tmp_path, environ=environ)
        with pytest.raises(SettingsError, match=expected) as caught:
            require_data_dir(settings)
        assert str(tmp_path) not in str(caught.value)
    assert not missing.exists()


NETWORK_REFUSED = "must be on a disk of this machine, not a network path"
INSIDE_REFUSED = "must lie outside DATA_DIR: a second copy in the same folder is lost with it"
V2_DATA_REFUSED = "must not be the repository's data folder, which holds V2's real database (R-10)"


@pytest.mark.parametrize(
    ("value", "rule"),
    [
        ("", "must be an absolute path"),
        ("data", "must be an absolute path"),
        ("~/libtool", "must be an absolute path"),
        ("<tmp> ", "must be an absolute path"),
        ("<tmp>/a-file", "must be a folder"),
        (r"\\server\share\library", NETWORK_REFUSED),
        (r"\\server\share", NETWORK_REFUSED),
        ("//server/share/library", NETWORK_REFUSED),
        (r"\/server/share", NETWORK_REFUSED),
        (r"\\?\UNC\server\share\library", NETWORK_REFUSED),
        ("<v2>", V2_DATA_REFUSED),
        ("<v2>/photos", V2_DATA_REFUSED),
        ("<v2>/../data", V2_DATA_REFUSED),
        ("<tmp>/link", V2_DATA_REFUSED),
        ("<tmp>/link/photos", V2_DATA_REFUSED),
        ("<tmp>/link-inside", V2_DATA_REFUSED),
        ("<tmp>/v2/DATA", V2_DATA_REFUSED),
    ],
)
def test_a_data_folder_that_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str, rule: str) -> None:
    v2_data = tmp_path / "v2" / "data"  # a synthetic stand-in: the real one is never touched, and CI has none
    (v2_data / "photos").mkdir(parents=True)
    monkeypatch.setattr(server_settings, "V2_DATA", v2_data)
    (tmp_path / "a-file").touch()
    if "link" in value:
        try:
            (tmp_path / "link").symlink_to(v2_data, target_is_directory=True)
            (tmp_path / "link-inside").symlink_to(v2_data / "photos", target_is_directory=True)
        except OSError:
            pytest.skip("this Windows account may not make links")
    if "DATA" in value and not (tmp_path / "v2" / "DATA").exists():
        pytest.skip("this disk tells upper and lower case apart: another folder")
    given = value.replace("<tmp>", str(tmp_path)).replace("<v2>", str(v2_data))
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, environ={"DATA_DIR": given})
    assert caught.value.problems == [f"data_dir: Value error, {rule}"]


def test_the_refused_data_folder_is_the_repositorys_own_there_or_not(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert server_settings.V2_DATA == BACKEND.parent / "data"
    monkeypatch.setattr(server_settings, "V2_DATA", tmp_path / "data")  # a fresh clone has none
    with pytest.raises(SettingsError, match="V2's real database"):
        _load(tmp_path, environ={"DATA_DIR": str(tmp_path / "data")})


# --- S-18: BACKUP_DIR -----------------------------------------------------------------------------------------------


@pytest.mark.parametrize("value", ["<tmp>/second", "<tmp>/نسخ احتياطية", "//server/share/library"])
def test_a_second_backup_folder_may_be_missing_or_on_the_network(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    given = value.replace("<tmp>", str(tmp_path))
    assert _load(tmp_path).backup_dir is None
    for data_dir in ({}, {"DATA_DIR": str(tmp_path / "data-dir")}):
        assert _load(tmp_path, environ={"BACKUP_DIR": given, **data_dir}).backup_dir == given
    assert _load(tmp_path, env=f"BACKUP_DIR='{given}'\n").backup_dir == given
    assert not (tmp_path / "second").exists()
    looked_at: list[Path] = []

    def look(path: Path, folder: Path) -> bool:
        looked_at.append(path)
        return False

    monkeypatch.setattr(server_settings, "_is_inside", look)
    _load(tmp_path, environ={"BACKUP_DIR": given})
    # Only Windows knows a network path by its two slashes: there no load of the settings waits for the network.
    assert bool(looked_at) == (sys.platform != "win32" or not value.startswith("//"))


@pytest.mark.parametrize(
    ("value", "rule"),
    [
        ("", "must be an absolute path"),
        ("backups", "must be an absolute path"),
        ("<tmp>/second ", "must be an absolute path"),
        ("<v2>/second", V2_DATA_REFUSED),
        ("<data>", INSIDE_REFUSED),
        ("<data>/backups", INSIDE_REFUSED),
        ("<data>/../data-dir/x", INSIDE_REFUSED),
    ],
)
def test_a_second_backup_folder_that_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, value: str, rule: str
) -> None:
    v2_data, data_dir = tmp_path / "v2" / "data", tmp_path / "data-dir"
    v2_data.mkdir(parents=True)
    data_dir.mkdir()
    monkeypatch.setattr(server_settings, "V2_DATA", v2_data)
    given = value.replace("<tmp>", str(tmp_path)).replace("<v2>", str(v2_data)).replace("<data>", str(data_dir))
    with pytest.raises(SettingsError) as caught:
        _load(tmp_path, environ={"DATA_DIR": str(data_dir), "BACKUP_DIR": given})
    assert caught.value.problems == [f"backup_dir: Value error, {rule}"]
    assert str(tmp_path) not in str(caught.value)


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
        # I-71: a line break inside the key, a zero-width space and a letter outside ASCII, which no HTTP header takes.
        (V1, None, {"PROVIDER_API_KEY": "<k>\n<k>"}, "provider_api_key: Value error, must hold printable ASCII"),
        (V1, "PROVIDER_API_KEY=<k>\u200b\n", {}, "provider_api_key: Value error, must hold printable ASCII"),
        (V1, "PROVIDER_API_KEY=<k>\u0639\n", {}, "provider_api_key: Value error, must hold printable ASCII"),
        # I-76: a comment behind a value would become part of it.
        (V1, "PROVIDER_API_KEY=<k> # <k>\n", {}, "line 1: a comment behind the value of PROVIDER_API_KEY"),
        (V1, "\nPROVIDER_API_KEY='<k>' # it's <k>'\n", {}, "line 2: a comment behind the value of PROVIDER_API_KEY"),
        (V1, "PROVIDER_API_KEY='<k>'#<k>\n", {}, "line 1: a comment behind the value of PROVIDER_API_KEY"),
        (V1, "PROVIDER_API_KEY=# <k>\n", {}, "line 1: a comment behind the value of PROVIDER_API_KEY"),
        # I-77: a path of one machine never goes into the committed file.
        (V1 + "provider_ca_file = '/<k>'\n", None, {}, "provider_ca_file in settings.toml: a path of this machine"),
        (V1 + "data_dir = '/<k>'\n", None, {}, "data_dir in settings.toml: a path of this machine"),
        (V1 + "backup_dir = '/<k>'\n", None, {}, "backup_dir in settings.toml: a path of this machine"),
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


# I-76: Notepad's two UTF-16 choices, each with its mark, and its ANSI on an Arabic Windows.
NOT_UTF_8 = {"UTF-16 LE": (codecs.BOM_UTF16_LE, "utf-16-le"), "UTF-16 BE": (codecs.BOM_UTF16_BE, "utf-16-be")}
NOT_UTF_8["ANSI"] = (b"", "cp1256")


@pytest.mark.parametrize("choice", NOT_UTF_8)
@pytest.mark.parametrize("name", ["settings.toml", "backend/.env"])
def test_a_file_that_is_not_utf_8_is_refused_by_name(tmp_path: Path, name: str, choice: str) -> None:
    mark, encoding = NOT_UTF_8[choice]
    settings_file, env_file = tmp_path / "settings.toml", tmp_path / ".env"
    settings_file.write_text(V1, encoding="utf-8")
    chosen = env_file if name == "backend/.env" else settings_file
    chosen.write_bytes(mark + f"# مفتاح\nPROVIDER_API_KEY={FAKE_KEY}\n".encode(encoding))
    with pytest.raises(SettingsError) as caught:
        load_settings(settings_file, env_file, {})
    assert caught.value.problems == [f"{name}: not UTF-8 text; save the file as UTF-8"]
    # Python's own error carries the file's bytes, the key among them: it is neither quoted nor chained.
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None


def test_a_hash_that_starts_no_comment_stays_in_the_value() -> None:
    assert parse_env_file("A=one#two\nB='three # four'\nC=\"#5\"\n") == {"A": "one#two", "B": "three # four", "C": "#5"}


@pytest.mark.parametrize("name", ["settings.toml", "backend/.env"])
def test_a_file_that_is_there_and_cannot_be_read_is_named_without_its_path(tmp_path: Path, name: str) -> None:
    files = {"settings.toml": BACKEND / "settings.toml", "backend/.env": tmp_path / "none"}
    files[name] = tmp_path / "settings.toml"
    files[name].mkdir()  # a folder in its place cannot be read, whatever rights the account has
    with pytest.raises(SettingsError) as caught:
        load_settings(files["settings.toml"], files["backend/.env"], {})
    [problem] = caught.value.problems
    assert re.fullmatch(re.escape(name) + r": cannot be read \((IsADirectory|Permission)Error\)", problem)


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
