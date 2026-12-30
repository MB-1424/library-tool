"""The settings only the server needs (S-18 to S-21; CLAUDE_V3.md 4.1, 4.4, 4.7, 4.8, 4.10): the [server], [database],
[login], [items] and [jobs] tables and the rule for DATA_DIR. A file of its own, so that settings.py stays small (R-31)
and nothing that loads the settings imports the server or the database (R-25)."""

import ipaddress
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field, field_validator

# V2's folder in this repository, which holds its real database: never the server's own (R-10).
V2_DATA = Path(__file__).resolve().parents[2] / "data"


class ServerSettings(BaseModel):
    """The [server] table: where the app listens and what it does on its own while it runs. No code default (R-23)."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    host: str
    port: int = Field(ge=1024, le=65535)  # a port below 1024 can need administrator rights
    # How often the running app looks whether today's backup is there (4.8).
    backup_check_minutes: int = Field(ge=1, le=1440)

    @field_validator("host")
    @classmethod
    def _host_is_this_machine(cls, value: str) -> str:
        # Loopback only until S-24 and S-32 decide how other machines may reach the app (R-30). An address, not a name:
        # what a name such as localhost means is the system's choice.
        try:
            local = ipaddress.ip_address(value).is_loopback
        except ValueError:
            local = False
        if not local:
            raise ValueError("must be a loopback address such as 127.0.0.1")
        return value

    @property
    def address(self) -> str:
        """The app's own address as a browser names it in a request: an IPv6 one in brackets, and always the port,
        which only 80 would leave out."""
        host = ipaddress.ip_address(self.host).compressed
        return f"{f'[{host}]' if ':' in host else host}:{self.port}"


class DatabaseSettings(BaseModel):
    """The [database] table (4.8). No code default (R-23)."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    # How long a write waits for its turn, or for another program that holds the file, before DB_BUSY.
    busy_timeout_ms: int = Field(ge=1, le=60_000)
    # How many backups stay in DATA_DIR/backups, and as many in BACKUP_DIR; the new one counts.
    daily_backups_kept: int = Field(ge=1, le=1_000)
    upgrade_backups_kept: int = Field(ge=1, le=1_000)


class LoginSettings(BaseModel):
    """The [login] table (S-19; 4.10): when a login ends by itself, when a name has to wait. No code default (R-23)."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    idle_hours: int = Field(ge=1, le=168)  # without use
    longest_days: int = Field(ge=1, le=90)  # however much it is used
    wrong_tries: int = Field(ge=1, le=100)  # within the next line's time; then no further one is checked
    wrong_tries_minutes: int = Field(ge=1, le=1440)


class ItemSettings(BaseModel):
    """The [items] table (S-20; 4.4): how much one request may bring, how long photos stay. No code default (R-23)."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    # The lower bounds refuse typos such as 25 for 25 MB. A body is held in memory as a whole (D-21).
    max_photo_bytes: int = Field(ge=1_000_000, le=100_000_000)
    max_body_bytes: int = Field(ge=10_000, le=10_000_000)  # of any other request
    photos_kept_days: int = Field(ge=1, le=3650)  # after the save or, without one, after the last change (D-21)


class JobSettings(BaseModel):
    """The [jobs] table (S-21; 4.7). A job's limit is not here: it follows from [provider]. No code default (R-23)."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    at_once: int = Field(ge=1, le=10)  # how many items are read at the same time, in the whole program
    store_again_s: float = Field(gt=0, le=60)  # until the next try, when the database could not take what was read


def checked_data_dir(value: str) -> str:
    """DATA_DIR as given, or a ValueError with the rule it breaks, never the path."""
    # Two slashes of either kind name another machine (\\server\share), where SQLite's WAL can damage the file (§4.8).
    # First, since even asking whether such a folder exists can hang. A mapped drive looks local: S-32 (I-93).
    if value[:2].replace("\\", "/") == "//":
        raise ValueError("must be on a disk of this machine, not a network path")
    path = Path(value)
    if value != value.strip() or not path.is_absolute():
        raise ValueError("must be an absolute path")
    if path.exists() and not path.is_dir():
        raise ValueError("must be a folder")
    if _is_inside(path, V2_DATA):
        raise ValueError("must not be the repository's data folder, which holds V2's real database (R-10)")
    return value


def checked_backup_dir(value: str, data_dir: str | None) -> str:
    """BACKUP_DIR as given, or a ValueError. It may be a network path, since only whole files are copied there, and it
    may be missing, as a disk that is not connected: that fails the copy, not the start."""
    path = Path(value)
    if value != value.strip() or not path.is_absolute():
        raise ValueError("must be an absolute path")
    if path.drive.startswith(r"\\") and not path.drive.startswith(r"\\?"):
        return (
            value  # \\server\share, on Windows: not looked at, since a server that does not answer can hang every load
        )
    if _is_inside(path, V2_DATA):
        raise ValueError("must not be the repository's data folder, which holds V2's real database (R-10)")
    if data_dir is not None and _is_inside(path, Path(data_dir)):
        raise ValueError("must lie outside DATA_DIR: a second copy in the same folder is lost with it")
    return value


def _is_inside(path: Path, folder: Path) -> bool:
    # Links are followed; `samefile` also sees through another spelling (macOS and Windows ignore case).
    resolved, target = path.resolve(), folder.resolve()
    places = (resolved, *resolved.parents)
    return target in places or (target.exists() and any(place.exists() and place.samefile(target) for place in places))
