"""The two addresses of a job (S-21; CLAUDE_V3.md 4.7, 4.9): what it has read so far, and its cancel. What a job does is
in libtool/jobs/; what starts one, in readings.py."""

import json
from collections.abc import Mapping
from typing import Any

from fastapi import APIRouter, Response
from pydantic import BaseModel

from libtool.api.items import Number
from libtool.jobs.jobs import Jobs
from libtool.jobs.rows import Job
from libtool.jobs.states import Component, JobCode, JobState, Outcome


class PartShown(BaseModel):
    component: Component
    page: int | None  # of an abstract page, 1 or 2
    outcome: Outcome | None  # null: not final yet
    code: str | None
    result: dict[str, Any] | None


class JobShown(BaseModel):
    """`code` says why it stopped before all its parts were final; null: it runs, or they were."""

    id: int
    item_id: int
    state: JobState
    code: JobCode | None
    begun_at: str
    ended_at: str | None
    parts: list[PartShown]


def shown(job: Job, status: int = 200, headers: Mapping[str, str] | None = None) -> Response:
    # Escaped, as the row has it: half of a character pair can be read and stored, but no UTF-8 text holds it (R-17).
    told = JobShown.model_validate(job, from_attributes=True).model_dump()
    return Response(json.dumps(told), status, headers, "application/json")


def job_routes(jobs: Jobs) -> APIRouter:
    router = APIRouter(prefix="/api/jobs")

    @router.get("/{job_id}", operation_id="get_job", response_model=JobShown)
    def look(job_id: Number) -> Response:
        return shown(jobs.job(job_id))

    @router.post("/{job_id}/cancel", operation_id="cancel_job", response_model=JobShown)
    async def cancel(job_id: Number) -> Response:
        return shown(await jobs.cancel(job_id))

    return router
