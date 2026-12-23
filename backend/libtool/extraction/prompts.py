"""
libtool/extraction/prompts.py — the prompt files of S-11's two calls (CLAUDE_V3 §4.4): `prompts/<name>.v<N>.md`, read
as UTF-8 (R-27), each sent unchanged as its call's instruction, after the images, and fingerprinted by its SHA-256
(MF-10).

The drafts v0 start from V2's prompts/extraction_prompt.txt (SHA-256 0600e2f015f9be98...) and
prompts/abstract_prompt.txt (c8b65913c380aeec...) at v2-final, as `[S-05 FINDINGS]` part B lists what carries,
reconciled with field-contract@v1 and Q1 to Q14 of CLAUDE_V3_HISTORY_2026Q4.md [DOC r28], never appended (K-39). A new
version is a new file beside the old one, so a run record's version and SHA-256 always name the text that was sent. A
trial of one rule carries its name after the version it changes: v0-year is v0 with S-14's year rule (decision 1 of
[DOC r51]).

v1 was frozen in S-14 ([DOC r54]), each file a byte copy of the text that was measured: metadata.v1 of v0-year, whose
rule S-14's A/B kept, and abstract_page.v1 of v0, as S-37's run sent it. A change to either is a new version, measured
before it is current (R-21); a test pins both.
"""

import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Literal

PROMPTS_DIR = Path(__file__).with_name("prompts")
PromptName = Literal["metadata", "abstract_page"]
# The versions the service sends, frozen in S-14.
CURRENT: dict[PromptName, str] = {"metadata": "v1", "abstract_page": "v1"}
_VERSION = re.compile(r"v[0-9]+(-[a-z]+)?")


@dataclass(frozen=True)
class Prompt:
    """One prompt file: its name, version, text as sent, and the SHA-256 of that text's UTF-8 bytes."""

    name: PromptName
    version: str
    text: str
    sha256: str


def load_prompt(name: PromptName, version: str | None = None) -> Prompt:
    """The prompt `name` at `version` (the current one by default); a malformed or missing version raises."""
    chosen = CURRENT[name] if version is None else version
    if not _VERSION.fullmatch(chosen):
        raise ValueError("a prompt version is v and digits, such as v0, with a trial's name after it, such as v0-year")
    raw = (PROMPTS_DIR / f"{name}.{chosen}.md").read_bytes()
    return Prompt(name, chosen, raw.decode("utf-8"), sha256(raw).hexdigest())
