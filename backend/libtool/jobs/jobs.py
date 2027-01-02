"""The jobs that this program runs (S-21; D-18; CLAUDE_V3.md 4.7): each is a reading that goes on when the page that
asked for it is gone, whose parts are stored one by one, and which always ends with a true word.

A job is handed its work: code that gets the job's number, reads, and tells each part the moment it is final. Two tasks
run for it. One does the work; the other alone writes the job's rows, and goes on trying while the database cannot take
them (R-15)."""

import asyncio
import logging
from collections.abc import Awaitable, Callable, Iterable, Sequence
from datetime import datetime

from libtool.db.connection import Connection
from libtool.db.database import Database
from libtool.db.errors import DatabaseError, DatabaseErrorCode, error_name
from libtool.jobs import rows
from libtool.jobs.rows import Begun, End, Job, Row, Start
from libtool.jobs.states import JobCode, Outcome, Part, PartResult, end_of
from libtool.observability.faults import fault
from libtool.settings import Settings

logger = logging.getLogger(__name__)
Work = Callable[[int, Callable[[PartResult], None]], Awaitable[None]]


class _Running:
    """One job in memory. All of it happens on the event loop, one thing after the other: so the first end counts, and
    no part is final twice."""

    reading: asyncio.Task[None]
    keeping: asyncio.Task[None]

    def __init__(self, job_id: int, item_id: int, parts: Iterable[Part]) -> None:
        self.job_id, self.item_id = job_id, item_id
        self.open = list(parts)
        self.outcomes: dict[Part, Outcome] = {}
        self.unstored: list[Row] = []
        self.end: End | None = None
        self.news = asyncio.Event()

    def final(self, result: PartResult) -> None:
        """What the work calls. A ValueError or a TypeError is a fault of the work: a part that the job does not have or
        that is final already, or a result that JSON cannot hold."""
        if self.end is not None:
            return  # too late, and its part says so already
        row = rows.row_of(result)
        self.open.remove(result.part)
        self.outcomes[result.part] = result.outcome
        self.unstored.append(row)
        self.news.set()

    def stop(self, why: JobCode | None, now: datetime) -> None:
        """The job ends here, unless it has ended: a part that is not final by now never will be."""
        if self.end is not None:
            return
        code = why if self.open else None  # with every part final, nothing was cut off
        for part in tuple(self.open):
            self.final(PartResult(part, "failed", code))
        self.end = End(end_of(self.outcomes, code), code, now)
        self.news.set()


class Jobs:
    """One for each event loop. `clock` tells the time that the rows hold; the limit goes by the loop's own clock."""

    def __init__(self, database: Database, settings: Settings, clock: Callable[[], datetime]) -> None:
        self._database, self._clock = database, clock
        self._at_once, self._again_s = settings.jobs.at_once, settings.jobs.store_again_s
        self._limit_s = settings.provider.job_deadline_s
        self._patience_s = settings.database.busy_timeout_ms / 1000
        self._beginning: set[asyncio.Task[Begun]] = set()
        self._running: dict[int, _Running] = {}

    async def start(self, start: Start, work: Work, also: Callable[[Connection], None]) -> Begun:
        """A job that has begun, or the one that the same click began before; then `work` is not done. It goes on when
        the caller goes away, even while this waits. A JobError, a DatabaseError or what `also` raises (`rows.begin`)
        says that nothing has begun."""
        if not start.parts:
            raise ValueError("a job reads one part at least")
        beginning = asyncio.create_task(self._begin(start, work, also))
        self._beginning.add(beginning)
        beginning.add_done_callback(self._begun)
        return await asyncio.shield(beginning)

    async def cancel(self, job_id: int) -> Job:
        """Stop a job; the job as it ended, which is not cancelled when its end came first. DB_BUSY: it has stopped, but
        the database has not taken its end yet."""
        if job_id not in self._running and self._beginning:
            await asyncio.wait(self._beginning)  # a new job is in the database a moment before it is here
        if (running := self._running.get(job_id)) and not await self._cancelled(running):
            raise DatabaseError(DatabaseErrorCode.BUSY, "the job has stopped, and its end is not stored yet")
        return await asyncio.to_thread(self.job, job_id)

    async def cancel_of(self, item_id: int) -> None:
        """The item was given up, so nobody wants what is still read of it. An end that the database has not taken yet
        is no failure here: the job has stopped, and its end is stored later."""
        if self._beginning:
            await asyncio.wait(self._beginning)
        for running in [one for one in self._running.values() if one.item_id == item_id]:
            await self._cancelled(running)

    def job(self, job_id: int) -> Job:
        """What the database has of it, or a JobError. It blocks, and so do the next two (R-32)."""
        return rows.job(self._database, job_id)

    def begun_by(self, account_id: int, key: str, item_id: int) -> int | None:
        """The number of the job that this click began, if it began one."""
        return rows.begun_by(self._database, account_id, key, item_id)

    def newest(self, item_id: int) -> int | None:
        """The number of the item's newest job, if it has one."""
        return rows.newest(self._database, item_id)

    async def close(self) -> None:
        """The program ends, and waits for no reading: the next start ends the jobs that are cut off here, as it does
        after a kill (`interrupt_left_over`)."""
        running = self._running.values()
        tasks = [*self._beginning, *(one.keeping for one in running), *(one.reading for one in running)]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    async def _cancelled(self, running: _Running) -> bool:
        """Stop it; whether its end is stored within the time that a write may wait."""
        self._cut(running, JobCode.CANCELLED)
        _, late = await asyncio.wait({running.keeping}, timeout=self._patience_s)
        return not late

    def _begun(self, beginning: asyncio.Task[Begun]) -> None:
        self._beginning.discard(beginning)
        if not beginning.cancelled():
            beginning.exception()  # looked at: when the caller has gone, asyncio would log it with its whole text

    async def _begin(self, start: Start, work: Work, also: Callable[[Connection], None]) -> Begun:
        now, since = self._clock(), asyncio.get_running_loop().time()
        begun = await asyncio.to_thread(rows.begin, self._database, start, self._at_once, now, also)
        if begun.new:
            running = _Running(begun.job_id, start.item_id, start.parts)
            self._running[running.job_id] = running
            running.reading = asyncio.create_task(self._read(running, work))
            running.keeping = asyncio.create_task(self._keep(running, since))
            told = {"job": running.job_id, "item": start.item_id, "parts": len(start.parts)}
            logger.info("a job began", extra=told)
        return begun

    async def _read(self, running: _Running, work: Work) -> None:
        try:
            await work(running.job_id, running.final)
            if running.open and not running.reading.cancelling():
                raise RuntimeError("the work ended before all its parts were final")
        except (Exception, asyncio.CancelledError) as error:
            if isinstance(error, asyncio.CancelledError) and running.reading.cancelling():
                raise  # `_cut` or `close` did it; else the work gave up by itself, a fault like any other
            told = {"job": running.job_id, "code": JobCode.INTERNAL, "fault": fault(error)}
            logger.error("a job failed by a fault of this program", extra=told)
            running.stop(JobCode.INTERNAL, self._clock())
        else:
            running.stop(None, self._clock())

    def _cut(self, running: _Running, why: JobCode) -> None:
        running.stop(why, self._clock())
        running.reading.cancel()

    async def _keep(self, running: _Running, begun: float) -> None:
        """Store each part as soon as it is final, and the end last."""
        loop, end = asyncio.get_running_loop(), None
        limit = loop.call_at(begun + self._limit_s, self._cut, running, JobCode.DEADLINE)
        try:
            while end is None:
                await running.news.wait()
                running.news.clear()
                finals, running.unstored, end = running.unstored, [], running.end
                await self._until_stored(running.job_id, finals, end)
        finally:
            limit.cancel()
            del self._running[running.job_id]
        ok = sum(outcome == "ok" for outcome in running.outcomes.values())
        told = {"state": end.state, "code": end.code, "parts": len(running.outcomes), "parts_ok": ok}
        logger.info("a job ended", extra={"job": running.job_id, **told, "ms": round((loop.time() - begun) * 1000)})

    async def _until_stored(self, job_id: int, finals: Sequence[Row], end: End | None) -> None:
        told = False
        while True:
            try:
                return await asyncio.to_thread(rows.store, self._database, job_id, finals, end)
            except Exception as error:  # whatever it is, what was read is only here
                if not told:
                    logger.warning("a job waits for the database", extra={"job": job_id, "error": error_name(error)})
                told = True
            await asyncio.sleep(self._again_s)
