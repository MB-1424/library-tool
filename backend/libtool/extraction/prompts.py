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
before it is current (R-21); a test pins both. Since S-18 the loader itself knows every file's SHA-256 and refuses any
other bytes (I-62): a Windows checkout can turn the line ends into CRLF, which .gitattributes prevents.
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
# Every version's SHA-256, of the exact bytes that are sent. A new version adds its own row; a row never changes.
KNOWN_SHA256: dict[tuple[PromptName, str], str] = {
    ("metadata", "v0"): "930425155f8b0b336d8cb54aec7316e4d135126904e6e49ddf80fde76c3d82b2",
    ("metadata", "v0-year"): "b5fabedaa5ee5854736b32fdaf2ad15b6f1d040fe062e73f2a55023a806bf5ef",
    ("metadata", "v1"): "b5fabedaa5ee5854736b32fdaf2ad15b6f1d040fe062e73f2a55023a806bf5ef",
    ("abstract_page", "v0"): "cd96ebcf54d8ce66b08b23e2f36e19abe314068b77848e58648a63c6cb841cf9",
    ("abstract_page", "v1"): "cd96ebcf54d8ce66b08b23e2f36e19abe314068b77848e58648a63c6cb841cf9",
}
_VERSION = re.compile(r"v[0-9]+(-[a-z]+)?")


@dataclass(frozen=True)
class Prompt:
    """One prompt file: its name, version, text as sent, and the SHA-256 of that text's UTF-8 bytes."""

    name: PromptName
    version: str
    text: str
    sha256: str


def load_prompt(name: PromptName, version: str | None = None) -> Prompt:
    """The prompt `name` at `version` (the current one by default); a malformed or missing version raises, and so does
    a file whose bytes are not the ones KNOWN_SHA256 holds for it."""
    chosen = CURRENT[name] if version is None else version
    if not _VERSION.fullmatch(chosen):
        raise ValueError("a prompt version is v and digits, such as v0, with a trial's name after it, such as v0-year")
    file = PROMPTS_DIR / f"{name}.{chosen}.md"
    raw = file.read_bytes()
    found = sha256(raw).hexdigest()
    if found != KNOWN_SHA256.get((name, chosen)):
        raise ValueError(f"{file.name} does not hold the text known for this version; CRLF line ends are one cause")
    return Prompt(name, chosen, raw.decode("utf-8"), found)
