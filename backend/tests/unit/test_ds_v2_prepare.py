"""INSTRUCTION.md v1 and `prepare` (S-12 AC-1 and AC-2; Q3 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r42]): the drafting
sessions' instruction holds every rule of the S-12 spec's list and no value, and `prepare` writes each session's folder
from the photos: the same JPEG copies for both, every photo whole and every abstract page also in two overlapping
halves, upright, uncropped and within Claude's high-resolution cap, the instruction byte-equal, the guard's settings,
the canary and an index of SHA-256s, the photos left as they were. Every photo is synthetic, in a temporary dataset
(R-10); HEIF through pillow-heif's plugin, which libtool.images.decode registers on import."""

import hashlib
import io
import json
import re
import shlex
from pathlib import Path, PurePath, PurePosixPath, PureWindowsPath

import pytest
from PIL import Image, ImageDraw

import evals.ds_v2.prepare as prepare_module
from evals.ds_v2 import (
    HALF_SHARE,
    INSTRUCTION,
    INSTRUCTION_NAME,
    SESSIONS,
    canary_path,
    index_path,
    log_path,
    posix_key,
    settings_path,
)
from evals.ds_v2.prepare import GUARD_SCRIPT, PrepareError, prepare
from libtool.images.decode import decode_image
from libtool.images.sizing import fits
from libtool.images.sniff import SourceFormat, sniff_format
from libtool.settings import load_settings

BACKEND = Path(__file__).resolve().parents[2]
PROMPTS = BACKEND / "libtool" / "extraction" / "prompts"
SETTINGS = load_settings(BACKEND / "settings.toml", None, {}).images  # the committed [images] table, never backend/.env
FRAME, TOP_BAR, BOTTOM_BAR = (200, 30, 30), (20, 20, 200), (20, 150, 20)
ARABIC_WORD = re.compile(r"[؀-ۿ]+")


def _page(width: int, height: int) -> Image.Image:
    """A synthetic page: white, a red frame at the photo's edge, a blue bar near the top and a green one near the
    bottom, so the halves and an uncropped copy can be told apart."""
    page = Image.new("RGB", (width, height), FRAME)
    band = max(8, width // 50)
    draw = ImageDraw.Draw(page)
    draw.rectangle((band, band, width - band - 1, height - band - 1), fill=(255, 255, 255))
    draw.rectangle((band, height // 20, width - band - 1, height // 10 - 1), fill=TOP_BAR)
    draw.rectangle((band, height - height // 10, width - band - 1, height - height // 20 - 1), fill=BOTTOM_BAR)
    return page


def _encode(image: Image.Image, fmt: str, **params: object) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, fmt, **params)
    return buffer.getvalue()


def _exif(orientation: int) -> bytes:
    exif = Image.Exif()
    exif[0x0112] = orientation
    return exif.tobytes()


@pytest.fixture(scope="module")
def dataset(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Three synthetic items: a thesis with an Arabic page and an English one (01), one whose title page is stored
    turned with EXIF orientation 6 and whose abstract runs over two pages (02), and a book with no abstract (03); some
    photos are HEIF named .jpg, as the real ones are, and one is larger than Claude's cap."""
    root = tmp_path_factory.mktemp("dataset")
    small = _page(180, 320)
    photos = {
        "item01/inner.jpg": _encode(small, "JPEG", quality=95),
        "item01/cover.jpg": _encode(small, "HEIF", quality=90),
        "item01/abstract1.jpg": _encode(small, "HEIF", quality=90),
        "item01/abstractEN.jpg": _encode(_page(1800, 3200), "JPEG", quality=90),
        "item02/inner.jpg": _encode(small.transpose(Image.Transpose.ROTATE_90), "JPEG", quality=95, exif=_exif(6)),
        "item02/cover.jpg": _encode(small, "JPEG", quality=95),
        "item02/abstract1.jpg": _encode(small, "JPEG", quality=95),
        "item02/abstract2.jpg": _encode(small, "JPEG", quality=95),
        "item03/inner.jpg": _encode(small, "JPEG", quality=95),
        "item03/cover.jpg": _encode(small, "JPEG", quality=95),
    }
    for name, data in photos.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_bytes(data)
    (root / "item01" / "expected.json").write_text("{}\n", encoding="utf-8")  # read by nothing here
    return root


def _tree(root: Path) -> dict[str, str]:
    files = (p for p in root.rglob("*") if p.is_file())
    return {posix_key(p, root): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}


@pytest.fixture(scope="module")
def prepared(dataset: Path, tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path, dict[str, str]]:
    repo = tmp_path_factory.mktemp("repo")
    local = repo / "eval" / "local" / "ds-v2"
    before = _tree(dataset)
    prepare(dataset, local, repo=repo, python=Path("/usr/bin/python3"), settings=SETTINGS)
    return repo, local, before


def test_the_instruction_holds_every_rule_of_the_spec() -> None:
    text = " ".join(INSTRUCTION.read_text(encoding="utf-8").split())  # the phrases, wherever a line wraps
    for phrase in (
        "../guard/canary.txt",
        "must be refused",
        "title page first",
        "sources",
        "title_main",
        "title_separator",
        "title_subtitle",
        "title_parallel",
        "one space",
        "space for space",
        "printed order",
        "labels",
        "academic titles",
        "ranks",
        "degree suffixes",
        "position",
        "date_printed",
        "exactly as printed",
        "tatweel",
        "publication, edition or defence year",
        "never a date or a range printed inside the title",
        "college_forms",
        "department_forms",
        "never translate",
        "page_status",
        "header",
        "keywords",
        "the student's name and number",
        "page number",
        "stamp",
        "seal",
        "handwriting",
        "library label",
        "transliterate",
        "summarise",
        "correct",
        "null",
        "tashkeel",
        "U+064B",
        "U+0652",
        "U+0670",
        "hamza",
        "drafts/itemNN.json",
        "already exists",
        "before you read the next item",
        "report",
    ):
        assert phrase in text, phrase


def test_the_instruction_quotes_no_word_the_apps_prompts_do_not() -> None:
    # "No value" (R-10): every Arabic word it quotes is a label or marker the app's committed v0 prompts quote too.
    allowed: set[str] = set()
    for prompt in PROMPTS.glob("*.v0.md"):
        allowed |= set(ARABIC_WORD.findall(prompt.read_text(encoding="utf-8")))
    text = INSTRUCTION.read_text(encoding="utf-8")
    assert set(ARABIC_WORD.findall(text)) <= allowed
    assert not re.search(r"[0-9]{5,}", text)  # no number that could be an ID or a value


def test_prepare_copies_the_instruction_byte_equal_with_its_sha256(prepared: tuple[Path, Path, dict[str, str]]) -> None:
    _, local, _ = prepared
    data = INSTRUCTION.read_bytes()
    index = json.loads(index_path(local).read_text(encoding="utf-8"))
    assert index["instruction"] == {"file": INSTRUCTION_NAME, "sha256": hashlib.sha256(data).hexdigest()}
    for session in SESSIONS:
        assert (local / session / INSTRUCTION_NAME).read_bytes() == data
        assert (local / session / "drafts").is_dir() and not any((local / session / "drafts").iterdir())


def test_every_photo_whole_and_every_abstract_page_in_halves(prepared: tuple[Path, Path, dict[str, str]]) -> None:
    _, local, _ = prepared
    expected = {
        "item01": [
            "abstract1-bottom.jpg",
            "abstract1-top.jpg",
            "abstract1.jpg",
            "abstractEN-bottom.jpg",
            "abstractEN-top.jpg",
            "abstractEN.jpg",
            "cover.jpg",
            "inner.jpg",
        ],
        "item02": [
            "abstract1-bottom.jpg",
            "abstract1-top.jpg",
            "abstract1.jpg",
            "abstract2-bottom.jpg",
            "abstract2-top.jpg",
            "abstract2.jpg",
            "cover.jpg",
            "inner.jpg",
        ],
        "item03": ["cover.jpg", "inner.jpg"],
    }
    for session in SESSIONS:
        images = local / session / "images"
        assert {item: sorted(p.name for p in (images / item).iterdir()) for item in expected} == expected


def test_the_copies_are_upright_uncropped_jpegs_within_the_cap(
    prepared: tuple[Path, Path, dict[str, str]], dataset: Path
) -> None:
    _, local, _ = prepared
    images = local / SESSIONS[0] / "images"
    for copy in images.rglob("*.jpg"):
        data = copy.read_bytes()
        assert sniff_format(data) is SourceFormat.JPEG
        with Image.open(io.BytesIO(data)) as opened:
            width, height = opened.size
        assert fits(width, height, 2576, 4784), copy
    with Image.open(images / "item01" / "abstractEN.jpg") as big:
        assert max(big.size) <= 2576 and big.size[0] < 1800  # sized down to the cap, never enlarged
    for name in ("item01/inner.jpg", "item01/abstractEN.jpg", "item02/inner.jpg"):
        source = decode_image((dataset / name).read_bytes(), SETTINGS.max_pixels).image
        with Image.open(images / name) as whole:
            # Uncropped: the whole page keeps the photo's proportions and its frame at the very corner.
            assert abs(whole.width / whole.height - source.width / source.height) < 0.01, name
            assert _near(_rgb(whole, 1, 1), FRAME), name
    with Image.open(images / "item02" / "inner.jpg") as turned:
        assert turned.height > turned.width  # EXIF orientation 6 applied: upright again


def test_the_halves_overlap_and_keep_their_ends(prepared: tuple[Path, Path, dict[str, str]]) -> None:
    _, local, _ = prepared
    item = local / SESSIONS[0] / "images" / "item01"
    with (
        Image.open(item / "abstractEN.jpg") as whole,
        Image.open(item / "abstractEN-top.jpg") as top,
        Image.open(item / "abstractEN-bottom.jpg") as bottom,
    ):
        for half in (top, bottom):
            # Each half is the page's full width over HALF_SHARE of its height: 10% overlap in the middle.
            assert abs(half.width / half.height - whole.width / (whole.height * HALF_SHARE)) < 0.02
            assert half.width >= whole.width  # more pixels for the print than the whole page has
        assert _near(_rgb(top, top.width // 2, int(top.height * 0.14)), TOP_BAR)
        assert _near(_rgb(bottom, bottom.width // 2, int(bottom.height * 0.86)), BOTTOM_BAR)


def test_both_sessions_get_the_same_bytes_and_the_index_holds_every_sha256(
    prepared: tuple[Path, Path, dict[str, str]], dataset: Path
) -> None:
    _, local, _ = prepared
    first, second = (_tree(local / session / "images") for session in SESSIONS)
    assert first == second and len(first) == 18
    index = json.loads(index_path(local).read_text(encoding="utf-8"))
    for item, entry in index["items"].items():
        for photo in entry["photos"]:
            assert photo["sha256"] == hashlib.sha256((dataset / item / photo["name"]).read_bytes()).hexdigest()
            assert photo["role"] in {"title_page", "cover", "abstract_page"}
            for copy in photo["copies"]:
                assert copy["sha256"] == first[f"{item}/{copy['name']}"]
    names = [photo["name"] for entry in index["items"].values() for photo in entry["photos"]]
    names += [
        copy["name"] for entry in index["items"].values() for photo in entry["photos"] for copy in photo["copies"]
    ]
    assert all("/" not in name and chr(92) not in name for name in names)  # plain file names, on every OS
    assert chr(92) not in index_path(local).read_text(encoding="utf-8")
    assert all(chr(92) not in key for key in first)
    assert [p["name"] for p in index["items"]["item01"]["photos"]] == [
        "inner.jpg",
        "cover.jpg",
        "abstract1.jpg",
        "abstractEN.jpg",
    ]


def test_relative_keys_are_posix_on_every_os(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    # CI's backend-windows failure on PR #32: str() of a relative path holds backslashes there, while every key the kit
    # builds or looks up uses "/". posix_key is the one place a relative path becomes a key, so a Windows path is tested
    # here on any OS, and prepare's trees are shown to go through it.
    windows, posix = PureWindowsPath("C:/repo/images"), PurePosixPath("/repo/images")
    assert chr(92) in str(windows / "item01" / "inner.jpg")  # what str() gives on Windows
    assert posix_key(windows / "item01" / "inner.jpg", windows) == "item01/inner.jpg"
    assert posix_key(posix / "item01" / "abstract1-top.jpg", posix) == "item01/abstract1-top.jpg"
    (tmp_path / "item01").mkdir()
    (tmp_path / "item01" / "inner.jpg").write_bytes(b"synthetic")
    keyed: list[PurePath] = []

    def spy(path: PurePath, root: PurePath) -> str:
        keyed.append(path)
        return posix_key(path, root)

    monkeypatch.setattr(prepare_module, "posix_key", spy)
    assert list(prepare_module._tree(tmp_path)) == ["item01/inner.jpg"]
    assert keyed == [tmp_path / "item01" / "inner.jpg"]


def test_the_photos_are_left_as_they_were(prepared: tuple[Path, Path, dict[str, str]], dataset: Path) -> None:
    _, _, before = prepared
    assert _tree(dataset) == before


def test_the_guard_settings_and_the_canary(prepared: tuple[Path, Path, dict[str, str]]) -> None:
    repo, local, _ = prepared
    canary = canary_path(local)
    assert canary.is_file() and all(session not in canary.parts for session in SESSIONS)
    for session in SESSIONS:
        settings = json.loads(settings_path(local, session).read_text(encoding="utf-8"))
        assert settings["autoMemoryEnabled"] is False
        (group,) = settings["hooks"]["PreToolUse"]
        assert group["matcher"] == "*"
        (hook,) = group["hooks"]
        assert hook["type"] == "command" and hook["onFailure"] == "block" and hook["timeout"] == 30
        words = shlex.split(hook["command"])
        assert words[:3] == [str(Path("/usr/bin/python3")), "-I", str(GUARD_SCRIPT)]  # any OS's separators
        options = dict(zip(words[3::2], words[4::2], strict=True))
        assert options == {"--root": str(local / session), "--repo": str(repo), "--log": str(log_path(local, session))}


# code.claude.com's hooks page, read 2026-11-21 (`[DOC r45]`): "Hook handler fields" lists the common fields and the
# command hook's own; a matcher group holds `matcher` (a string: an array is invalid and skips the file's PreToolUse
# hooks) and `hooks`; "*" matches every tool, MCP tools included. The settings reference names `autoMemoryEnabled`.
COMMAND_HOOK_FIELDS = frozenset(
    {"type", "if", "timeout", "statusMessage", "once", "command", "args", "async", "asyncRewake", "shell", "onFailure"}
)
SCHEMA_CHANGES = [
    ('"matcher": "*"', '"matcher": ["*"]'),  # an array: invalid, so Claude Code would load none of these hooks
    ('"matcher": "*"', '"matcher": "Read|Write"'),  # narrower: MCP and other tools would go unguarded
    ('"type": "command"', '"type": "http"'),
    ('"onFailure": "block"', '"onFailure": "continue"'),  # a guard that fails would let the call through
    ('"onFailure": "block"', '"onFailure": "block", "failClosed": true'),  # a field the hooks page does not list
    ('"onFailure": "block"', '"onFailure": "block", "async": true'),  # in the background it blocks nothing
    ('"onFailure": "block"', '"onFailure": "block", "if": "Read(*)"'),  # it would run on some calls only
    ('"PreToolUse"', '"PreToolUSe"'),  # an unknown event, skipped
    ('"hooks": {', '"hook": {'),
]


def _hook_schema_problems(settings: object) -> list[str]:
    """Where a guard settings file leaves the documented hook schema, or would leave a call unguarded."""
    if not isinstance(settings, dict) or set(settings) - {"hooks", "autoMemoryEnabled"}:
        return ["settings: a key the settings reference does not list"]
    hooks = settings.get("hooks")
    groups = hooks.get("PreToolUse") if isinstance(hooks, dict) and set(hooks) == {"PreToolUse"} else None
    if not isinstance(groups, list) or not groups:
        return ["hooks: PreToolUse only, with a matcher group"]
    problems: list[str] = []
    for group in groups:
        handlers = group.get("hooks") if isinstance(group, dict) and set(group) <= {"matcher", "hooks"} else None
        if not isinstance(handlers, list) or not handlers or group.get("matcher") != "*":
            problems.append("matcher group: the string matcher '*' and its handlers")
            continue
        for hook in handlers:
            timeout = hook.get("timeout") if isinstance(hook, dict) else None
            if not isinstance(hook, dict) or set(hook) - COMMAND_HOOK_FIELDS:
                problems.append("handler: a field the hooks page does not list")
            elif hook.get("type") != "command" or not isinstance(hook.get("command"), str) or not hook["command"]:
                problems.append("handler: a command hook with its command")
            elif hook.get("onFailure") != "block" or {"async", "asyncRewake", "if"} & set(hook):
                problems.append("handler: the guard runs on every call, is waited for and blocks when it fails")
            elif isinstance(timeout, bool) or not isinstance(timeout, int) or timeout <= 0:
                problems.append("handler: a timeout in whole seconds")
    return problems


def test_the_guard_settings_follow_the_documented_hook_schema(prepared: tuple[Path, Path, dict[str, str]]) -> None:
    _, local, _ = prepared
    for session in SESSIONS:
        assert _hook_schema_problems(json.loads(settings_path(local, session).read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize(("old", "new"), SCHEMA_CHANGES)
def test_the_schema_check_catches_settings_claude_code_would_skip_or_that_guard_less(
    prepared: tuple[Path, Path, dict[str, str]], old: str, new: str
) -> None:
    _, local, _ = prepared
    text = settings_path(local, SESSIONS[0]).read_text(encoding="utf-8")
    assert text.count(old) == 1
    assert _hook_schema_problems(json.loads(text.replace(old, new))) != []


def test_prepare_refuses_a_folder_that_exists(dataset: Path, tmp_path: Path) -> None:
    local = tmp_path / "ds-v2"
    local.mkdir()
    with pytest.raises(PrepareError):
        prepare(dataset, local, repo=tmp_path, python=Path("/usr/bin/python3"), settings=SETTINGS)


def _rgb(image: Image.Image, x: int, y: int) -> tuple[int, int, int]:
    value = image.convert("RGB").getpixel((x, y))
    assert isinstance(value, tuple)
    return value[0], value[1], value[2]


def _near(actual: tuple[int, int, int], expected: tuple[int, int, int], tolerance: int = 40) -> bool:
    return all(abs(a - e) <= tolerance for a, e in zip(actual, expected, strict=True))
