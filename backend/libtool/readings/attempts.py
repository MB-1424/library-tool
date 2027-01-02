"""The attempt log (S-22; MF-26; CLAUDE_V3.md 4.8, 4.11; db/sql/0006_readings.sql): a row in `provider_calls` for each
attempt of a call, a cancelled one too, with its price or with the word that nobody knows it. Never a photo, a text, a
name or a key.

A row may come after its job has ended, since a cancelled attempt says so only when it stops. So the log stores its rows
by itself, and goes on trying while the database cannot take them (R-15)."""

import asyncio
import logging
from collections.abc import Sequence
from contextlib import suppress
from dataclasses import asdict, fields
from datetime import datetime

from libtool.db.database import Database
from libtool.db.errors import error_name
from libtool.extraction.service import CallRecord
from libtool.items.retention import text
from libtool.jobs.states import Part
from libtool.provider.types import Usage

logger = logging.getLogger(__name__)
Row = dict[str, str | int | None]  # a value for each column, by this file's own names


def row_of(record: CallRecord, job_id: int, account_id: int, part: Part, now: datetime) -> Row:
    """`record`: a call's, with one attempt alone, as the extraction tells it."""
    [attempt] = record.attempts
    how = attempt.classification
    usage = asdict(attempt.usage) if attempt.usage else dict.fromkeys(field.name for field in fields(Usage))
    return {
        "user_id": account_id,
        "job_id": job_id,
        "component": part.component,
        "page": part.page,
        "attempt": attempt.number,
        "model": record.model,
        "returned_model": attempt.returned_model,
        "effort": record.effort,
        "thinking": record.thinking,
        "max_tokens": record.max_tokens,
        "prompt": record.prompt,
        "prompt_sha256": record.prompt_sha256,
        "output_schema": record.schema,
        "output_schema_sha256": record.schema_sha256,
        "ended_at": text(now),
        "duration_ms": round(attempt.duration_s * 1000),
        "outcome": how.outcome,
        "code": how.code,
        "failure": how.kind,
        "http_status": how.http_status,
        "error_type": how.error_type,
        "error_code": how.error_code,
        "stop_reason": how.stop_reason,
        "refusal_category": how.refusal_category,
        "request_id": attempt.request_id,
        "workspace_id": attempt.workspace_id,
        **usage,  # the tokens, the service tier and the geography, each in a column of its name
        "cost_micro_usd": attempt.cost_micro_usd,
        "unpriced": int(attempt.unpriced),
    }


def store(database: Database, rows: Sequence[Row]) -> None:
    columns = list(rows[0])
    insert = f"INSERT INTO provider_calls ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})"  # noqa: S608 - fixed names
    with database.writing() as connection:
        connection.executemany(insert, [tuple(row.values()) for row in rows])


class AttemptLog:
    """One for each event loop, where all of it but the storing itself happens."""

    def __init__(self, database: Database, again_s: float) -> None:
        self._database, self._again_s = database, again_s
        self._unstored: list[Row] = []
        self._storing: asyncio.Task[None] | None = None
        self._closing = asyncio.Event()

    def add(self, row: Row) -> None:
        self._unstored.append(row)
        if self._storing is None or self._storing.done():
            self._storing = asyncio.create_task(self._store())

    async def close(self) -> None:
        """The program ends: one more try for what is not stored yet."""
        self._closing.set()
        if self._storing is not None:
            await self._storing

    async def _store(self) -> None:
        told = False
        while rows := self._unstored[:]:
            try:
                await asyncio.to_thread(store, self._database, rows)
            except Exception as error:  # whatever it is, what an attempt cost is only here
                if not told:
                    extra = {"attempts": len(rows), "error": error_name(error)}
                    logger.warning("the attempt log waits for the database", extra=extra)
                told = True
                if self._closing.is_set():
                    logger.error("attempts are missing in the attempt log", extra={"attempts": len(self._unstored)})
                    return
                with suppress(TimeoutError):
                    await asyncio.wait_for(self._closing.wait(), self._again_s)
            else:
                del self._unstored[: len(rows)]
