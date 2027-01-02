"""The address that starts a reading (S-22; CLAUDE_V3.md 4.7, 4.9). It has no body: what is read are the item's photos.
What it does is in libtool/readings/."""

import asyncio
from typing import Annotated

from fastapi import APIRouter, Header, Response

from libtool.api.errors import ErrorCode, Refusal, address_of
from libtool.api.guards import Asking
from libtool.api.items import Number
from libtool.api.jobs import JobShown, shown
from libtool.items.items import ItemError, ItemErrorCode
from libtool.jobs.jobs import Jobs
from libtool.readings.readings import Readings

# One for each click, made by the page; so long that two clicks never have the same by chance.
Key = Annotated[str, Header(alias="Idempotency-Key", pattern="^[A-Za-z0-9_-]{16,64}$")]


def reading_routes(readings: Readings, jobs: Jobs) -> APIRouter:
    router = APIRouter()

    @router.post(
        "/api/items/{item_id}/extractions",
        status_code=202,
        operation_id="start_extraction",
        response_model=JobShown,
        responses={200: {"model": JobShown, "description": "The same click began this job before."}},
    )
    async def start(item_id: Number, key: Key, asking: Asking) -> Response:
        try:
            begun = await readings.start(item_id, asking.id, key)
        except ItemError as error:
            if error.code is ItemErrorCode.NOT_FOUND:
                raise
            # Its own stage is the upload or the view, and here it is the reading that did not begin (D-23).
            raise Refusal(ErrorCode(error.code), error.detail, stage="extract") from error
        job = await asyncio.to_thread(jobs.job, begun.job_id)
        return shown(job, 202 if begun.new else 200, {"Location": address_of(begun.job_id)})

    return router
