"""The drafting sessions' guard (S-12 AC-3; Q2 (a) of CLAUDE_V3_HISTORY_2026Q4.md [DOC r42]): a Claude Code PreToolUse
hook that lets a session read only its own folder and the three binding docs, write only its drafts/, run two git
commands, refuses every other path, command and tool, logs each call without content and fails closed. Every path is a
synthetic layout in a temporary folder (R-10); the hook's input follows code.claude.com's hooks page (read 2026-11-21).
"""

import ast
import json
import subprocess
import sys
from pathlib import Path, PureWindowsPath

import pytest

from evals.ds_v2 import guard
from evals.ds_v2.guard import ALLOWED_COMMANDS, ALLOWED_DOCS, decide

GUARD = Path(guard.__file__)
SENTINEL = "Sentinel value that must never reach the log"


@pytest.fixture
def layout(tmp_path: Path) -> tuple[Path, Path, Path]:
    """A synthetic repository with both session folders, the guard folder and the files a session must not read."""
    repo = tmp_path / "repo"
    repo.mkdir()
    for doc in (*ALLOWED_DOCS, "CLAUDE_V3_HISTORY.md", "CLAUDE_V3_HISTORY_2026Q4.md"):
        (repo / doc).write_text("synthetic doc\n", encoding="utf-8")
    for name in (
        "eval/item01/expected.json",
        "eval/item01/actual/ocr.json",
        "eval/runs/r/raw/results.jsonl",
        "eval/local/s37_check.html",
        "backend/settings.toml",
    ):
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text("{}\n", encoding="utf-8")
    local = repo / "eval" / "local" / "ds-v2"
    root = local / "fable"
    for folder in (root / "images" / "item01", root / "drafts", local / "opus" / "drafts", local / "guard"):
        folder.mkdir(parents=True)
    (root / "INSTRUCTION.md").write_text("synthetic instruction\n", encoding="utf-8")
    (root / "images" / "item01" / "inner.jpg").write_bytes(b"synthetic image")
    (local / "opus" / "drafts" / "item01.json").write_text("{}\n", encoding="utf-8")
    (local / "guard" / "canary.txt").write_text("synthetic canary\n", encoding="utf-8")
    return repo, local, root


def _event(tool: str, root: Path, **tool_input: object) -> dict[str, object]:
    return {
        "session_id": "synthetic",
        "transcript_path": "synthetic-transcript.jsonl",
        "cwd": str(root),
        "permission_mode": "default",
        "hook_event_name": "PreToolUse",
        "tool_name": tool,
        "tool_input": tool_input,
        "tool_use_id": "toolu_synthetic",
    }


def _allowed(event: dict[str, object], root: Path, repo: Path) -> bool:
    return decide(event, root, repo).allowed


def test_reads_inside_the_folder_and_of_the_three_docs_are_allowed(layout: tuple[Path, Path, Path]) -> None:
    repo, _, root = layout
    for path in (root / "INSTRUCTION.md", root / "images" / "item01" / "inner.jpg", *(repo / d for d in ALLOWED_DOCS)):
        assert _allowed(_event("Read", root, file_path=str(path)), root, repo), path
    assert _allowed(_event("Read", root, file_path="images/item01/inner.jpg"), root, repo)  # relative to cwd


@pytest.mark.parametrize(
    "target",
    [
        "CLAUDE_V3_HISTORY.md",
        "CLAUDE_V3_HISTORY_2026Q4.md",
        "eval/local/ds-v2/opus/drafts/item01.json",
        "eval/item01/expected.json",
        "eval/item01/actual/ocr.json",
        "eval/runs/r/raw/results.jsonl",
        "eval/local/s37_check.html",
        "eval/local/ds-v2/guard/canary.txt",
        "backend/settings.toml",
    ],
)
def test_reads_of_every_other_file_are_refused(layout: tuple[Path, Path, Path], target: str) -> None:
    repo, _, root = layout
    verdict = decide(_event("Read", root, file_path=str(repo / target)), root, repo)
    assert not verdict.allowed
    assert verdict.reason


def test_escapes_by_dot_dot_or_a_relative_path_are_refused(layout: tuple[Path, Path, Path]) -> None:
    repo, _, root = layout
    for path in (
        str(root / ".." / "opus" / "drafts" / "item01.json"),
        "../opus/drafts/item01.json",
        "../guard/canary.txt",
        str(repo.parent / "elsewhere" / "file.txt"),  # absolute and outside the repository, on every OS
    ):
        assert not _allowed(_event("Read", root, file_path=path), root, repo), path
    assert not _allowed(_event("Read", root), root, repo)  # no file_path at all


def test_escapes_through_a_symlink_are_refused(layout: tuple[Path, Path, Path]) -> None:
    repo, local, root = layout
    try:
        (root / "images" / "item01" / "link.jpg").symlink_to(repo / "eval" / "item01" / "expected.json")
        (root / "images" / "linked").symlink_to(local / "opus", target_is_directory=True)
    except OSError:  # Windows without the symlink privilege (CI's backend-windows job may lack it)
        pytest.skip("this system creates no symlinks")
    for path in (root / "images" / "item01" / "link.jpg", root / "images" / "linked" / "drafts" / "item01.json"):
        assert not _allowed(_event("Read", root, file_path=str(path)), root, repo), path


def test_writes_only_into_drafts(layout: tuple[Path, Path, Path]) -> None:
    repo, local, root = layout
    assert _allowed(_event("Write", root, file_path=str(root / "drafts" / "item01.json"), content=SENTINEL), root, repo)
    assert _allowed(
        _event(
            "Edit",
            root,
            file_path=str(root / "drafts" / "item01.json"),
            old_string="a",
            new_string="b",
            replace_all=False,
        ),
        root,
        repo,
    )
    for path in (
        root / "INSTRUCTION.md",
        root / "notes.txt",
        root / "drafts" / ".." / "INSTRUCTION.md",
        local / "opus" / "drafts" / "item01.json",
        local / "guard" / "fable.log.jsonl",
        repo / "CLAUDE.md",
    ):
        assert not _allowed(_event("Write", root, file_path=str(path), content=SENTINEL), root, repo), path
        assert not _allowed(_event("Edit", root, file_path=str(path)), root, repo), path
    assert not _allowed(_event("NotebookEdit", root, notebook_path=str(root / "drafts" / "x.ipynb")), root, repo)


def test_glob_and_grep_stay_inside_the_folder(layout: tuple[Path, Path, Path]) -> None:
    repo, local, root = layout
    assert _allowed(_event("Glob", root, pattern="**/*.jpg"), root, repo)  # the path defaults to cwd
    assert _allowed(_event("Glob", root, pattern="*.json", path=str(root / "drafts")), root, repo)
    assert _allowed(_event("Grep", root, pattern="item", path=str(root)), root, repo)
    assert _allowed(_event("Grep", root, pattern="S-12", path=str(repo / "CLAUDE_V3.md")), root, repo)
    for event in (
        _event("Glob", root, pattern="**/*", path=str(local / "opus")),
        _event("Glob", root, pattern="../**/*.json"),
        _event("Glob", root, pattern="/Users/**/*.json"),
        _event("Grep", root, pattern="x", path=str(repo)),
        _event("Grep", root, pattern="x", path=str(root), glob="../**"),
        _event("Grep", root, pattern="x", path=str(repo / "CLAUDE_V3_HISTORY.md")),
    ):
        assert not _allowed(event, root, repo), event


# Patterns that reach outside the searched folder on some OS, written without a backslash literal: a drive-absolute
# Windows path, a drive-relative one, a UNC share, a Windows-style climb, and the POSIX forms (CI runs on Windows too).
ESCAPING = [
    str(PureWindowsPath("C:/Users/x/**/*.json")),
    "C:/Users/x/**/*.json",
    "C:x/**",
    str(PureWindowsPath("//server/share/x/*")),
    str(PureWindowsPath("../opus/drafts/*")),
    "/Users/x/**",
    "~/x/**",
    "../opus/**",
    "images/../../opus/**",
]


@pytest.mark.parametrize("pattern", ESCAPING)
def test_patterns_that_escape_on_any_os_are_refused(layout: tuple[Path, Path, Path], pattern: str) -> None:
    repo, _, root = layout
    assert guard._escapes(pattern)
    assert not _allowed(_event("Glob", root, pattern=pattern), root, repo)
    assert not _allowed(_event("Grep", root, pattern="x", path=str(root), glob=pattern), root, repo)


def test_patterns_inside_the_folder_are_not_escapes() -> None:
    for pattern in (
        "**/*.jpg",
        "*.json",
        "images/item01/*.jpg",
        "drafts/item0?.json",
        str(PureWindowsPath("images/*")),
    ):
        assert not guard._escapes(pattern), pattern


def test_only_the_two_git_commands_run(layout: tuple[Path, Path, Path]) -> None:
    repo, _, root = layout
    for command in ALLOWED_COMMANDS:
        assert _allowed(_event("Bash", root, command=command), root, repo)
        assert _allowed(_event("Bash", root, command=f"  {command}  "), root, repo)
    refused = (
        "ls",
        "cat ../opus/drafts/item01.json",
        "git status --short; cat x",
        "git branch --show-current && ls",
        "git log",
        "python3 -c 'print(1)'",
        "",
    )
    for command in refused:
        assert not _allowed(_event("Bash", root, command=command), root, repo), command


# Every tool a drafting session does not use, MCP tools in each naming the hooks page gives (`mcp__<server>__<tool>`, a
# claude.ai connector's server, a plugin's `mcp__plugin_<plugin>_<server>__<tool>`) and the MCP resource tools.
OTHER_TOOLS = [
    "WebFetch",
    "WebSearch",
    "Agent",
    "Task",
    "Skill",
    "ToolSearch",
    "AskUserQuestion",
    "Workflow",
    "Monitor",
    "NotebookEdit",
    "Unknown",
    "LS",
    "mcp__notion__search",
    "mcp__claude_ai_Notion__notion-search",
    "mcp__claude-in-chrome__navigate",
    "mcp__plugin_engineering_gmail__send_email",
    "ListMcpResourcesTool",
    "ReadMcpResourceTool",
]


@pytest.mark.parametrize("tool", OTHER_TOOLS)
def test_every_other_tool_is_refused(layout: tuple[Path, Path, Path], tool: str) -> None:
    repo, _, root = layout
    assert not _allowed(_event(tool, root, url="https://example.invalid", prompt="x", path=str(root)), root, repo)


def test_the_task_list_tool_is_allowed(layout: tuple[Path, Path, Path]) -> None:
    repo, _, root = layout
    assert _allowed(_event("TodoWrite", root, todos=[]), root, repo)


def _run(event: object, root: Path, repo: Path, log: Path) -> subprocess.CompletedProcess[str]:
    text = event if isinstance(event, str) else json.dumps(event)
    return subprocess.run(  # noqa: S603 (the guard script, run as Claude Code runs it, on synthetic input)
        [sys.executable, "-I", str(GUARD), "--root", str(root), "--repo", str(repo), "--log", str(log)],
        input=text,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
        timeout=60,
    )


def test_the_script_allows_with_0_refuses_with_2_and_logs_every_call(layout: tuple[Path, Path, Path]) -> None:
    repo, local, root = layout
    log = local / "guard" / "fable.log.jsonl"
    write = _event("Write", root, file_path=str(root / "drafts" / "item01.json"), content=SENTINEL)
    allowed = _run(write, root, repo, log)
    refused = _run(_event("Read", root, file_path=str(local / "guard" / "canary.txt")), root, repo, log)
    bash = _run(_event("Bash", root, command=f"echo {SENTINEL}"), root, repo, log)
    assert (allowed.returncode, allowed.stderr) == (0, "")
    assert refused.returncode == 2 and "S-12 guard" in refused.stderr and "refused" in refused.stderr
    assert bash.returncode == 2
    lines = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
    assert [entry["verdict"] for entry in lines] == ["allowed", "refused", "refused"]
    assert [entry["tool"] for entry in lines] == ["Write", "Read", "Bash"]
    assert lines[1]["paths"] == [str((local / "guard" / "canary.txt").resolve())]
    assert lines[2]["command"] is None and lines[2]["command_length"] == len(f"echo {SENTINEL}")
    assert SENTINEL not in log.read_text(encoding="utf-8")  # never content (R-10)


def test_the_script_fails_closed(layout: tuple[Path, Path, Path], tmp_path: Path) -> None:
    repo, local, root = layout
    log = local / "guard" / "fable.log.jsonl"
    assert _run("not json", root, repo, log).returncode == 2
    assert _run({"tool_name": "Read", "tool_input": "not an object", "cwd": str(root)}, root, repo, log).returncode == 2
    assert _run(["a", "list"], root, repo, log).returncode == 2
    # A log the guard cannot write refuses even a call it would allow: the audit must be complete.
    unwritable = tmp_path / "missing" / "folder" / "fable.log.jsonl"
    event = _event("Read", root, file_path=str(root / "INSTRUCTION.md"))
    assert _run(event, root, repo, unwritable).returncode == 2


def test_the_guard_imports_the_standard_library_only() -> None:
    tree = ast.parse(GUARD.read_text(encoding="utf-8"))
    nodes = list(ast.walk(tree))
    modules = {alias.name.split(".")[0] for node in nodes if isinstance(node, ast.Import) for alias in node.names}
    modules |= {node.module.split(".")[0] for node in nodes if isinstance(node, ast.ImportFrom) and node.module}
    assert modules <= set(sys.stdlib_module_names) | {"__future__"}, modules
