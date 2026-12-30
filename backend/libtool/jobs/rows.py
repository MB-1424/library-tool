"""The rows of a job and of its parts (S-21; CLAUDE_V3.md 4.7, 4.8; db/sql/0005_jobs.sql). A row that is final is never
changed: each change asks for that itself. All of it blocks, so async code calls it in a worker thread (R-32)."""

import json
import logging
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from typing import Any

from libtool.db.database import Database
from libtool.items.retention import text
from libtool.jobs.states import JobCode, JobState, Part, PartResult

logger = logging.getLogger(__name__)


class JobErrorCode(StrEnum):
    NOT_FOUND = "NOT_FOUND"
    IN_PROGRESS = "EXTRACTION_IN_PROGRESS"
    LIMIT = "JOBS_LIMIT_REACHED"


class JobError(Exception):
    """A stable code (CLAUDE_V3.md 4.12) and a safe English detail; `job_id`: the job that reads the item already."""

    def __init__(self, code: JobErrorCode, detail: str, job_id: int | None = None) -> None:
        self.code, self.detail, self.job_id = code, detail, job_id
        super().__init__(f"{code}: {detail}")


@dataclass(frozen=True)
class End:
    state: JobState
    code: JobCode | None  # why it stopped before all its parts were final; None: they were
    at: datetime


@dataclass(frozen=True)
class JobPart:
    component: str
    page: int | None
    outcome: str | None  # None: not final yet
    code: str | None
    result: Any


@dataclass(frozen=True)
class Job:
    id: int
    item_id: int
    state: str
    code: str | None
    begun_at: str
    ended_at: str | None
    parts: list[JobPart]


Row = tuple[str, str | None, str | None, str, int | None]  # a final part's outcome, code and result, and which it is


def row_of(final: PartResult) -> Row:
    # Escaped as JSON does by default: so every text can be stored, and it comes back as it was (R-17).
    result = None if final.result is None else json.dumps(final.result)
    return final.outcome, final.code, result, final.part.component, final.part.page


def begin(database: Database, item_id: int, account_id: int, parts: Sequence[Part], at_once: int, now: datetime) -> int:
    """A new job's number, or a JobError: the item is being read, or so many others are. The look and the new row are
    one write, so of two at the same instant the second sees the first."""
    with database.writing() as connection:
        running = dict(connection.execute("SELECT item_id, id FROM jobs WHERE state = 'running'").fetchall())
        if item_id in running:
            raise JobError(JobErrorCode.IN_PROGRESS, "the item is being read already", running[item_id])
        if len(running) >= at_once:
            raise JobError(JobErrorCode.LIMIT, f"{at_once} items are being read; begin when one of them is done")
        insert = "INSERT INTO jobs (item_id, user_id, state, begun_at) VALUES (?, ?, 'running', ?) RETURNING id"
        [(job_id,)] = connection.execute(insert, (item_id, account_id, text(now))).fetchall()
        connection.executemany(
            "INSERT INTO job_parts (job_id, component, page) VALUES (?, ?, ?)",
            [(job_id, part.component, part.page) for part in parts],
        )
    return int(job_id)


def store(database: Database, job_id: int, finals: Iterable[Row], end: End | None) -> None:
    """The parts that are final and, when it has come, the job's end: together, or nothing of them."""
    with database.writing() as connection:
        connection.executemany(
            "UPDATE job_parts SET outcome = ?, code = ?, result = ?"
            " WHERE job_id = ? AND component = ? AND page IS ? AND outcome IS NULL",
            [(outcome, code, result, job_id, *part) for outcome, code, result, *part in finals],
        )
        if end is not None:
            connection.execute(
                "UPDATE jobs SET state = ?, code = ?, ended_at = ? WHERE id = ? AND state = 'running'",
                (end.state, end.code, text(end.at), job_id),
            )


def job(database: Database, job_id: int) -> Job:
    with database.reading() as connection:
        query = "SELECT id, item_id, state, code, begun_at, ended_at FROM jobs WHERE id = ?"
        found = connection.execute(query, (job_id,)).fetchone()
        if found is None:
            raise JobError(JobErrorCode.NOT_FOUND, "there is no such job")
        number, item_id, state, code, begun_at, ended_at = found
        query = "SELECT component, page, outcome, code, result FROM job_parts WHERE job_id = ? ORDER BY id"
        parts = [
            JobPart(component, page, outcome, why, result and json.loads(result))
            for component, page, outcome, why, result in connection.execute(query, (job_id,))
        ]
    return Job(number, item_id, state, code, begun_at, ended_at, parts)


def newest(database: Database, item_id: int) -> int | None:
    """The number of the item's newest job, whatever became of it."""
    with database.reading() as connection:
        query = "SELECT id FROM jobs WHERE item_id = ? ORDER BY id DESC LIMIT 1"
        found = connection.execute(query, (item_id,)).fetchone()
    return found and int(found[0])


def interrupt_left_over(database: Database, now: datetime) -> None:
    """At the start, before the program answers: every job that the database calls running was left by a program that
    has ended, since the lock lets only one run (§4.1). It is never read again by itself (R-19)."""
    code = JobCode.INTERRUPTED
    with database.writing() as connection:
        connection.execute(
            "UPDATE job_parts SET outcome = 'failed', code = ? WHERE outcome IS NULL"
            " AND job_id IN (SELECT id FROM jobs WHERE state = 'running')",
            (code,),
        )
        ended = connection.execute(
            "UPDATE jobs SET state = 'interrupted', code = ?, ended_at = ? WHERE state = 'running'", (code, text(now))
        ).rowcount
    if ended:
        logger.info("jobs that an earlier run left were interrupted", extra={"jobs": ended})
