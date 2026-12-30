"""The routes of an item and its photos (S-20; CLAUDE_V3.md 4.9). What they do is in libtool/items/; here it gets its
addresses. An upload is the plain file as the body of its request: the place stands in the address, the kind comes from
the content, and nobody asks for a file's name (K-34, K-142)."""

import asyncio
from dataclasses import asdict
from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Path, Request, Response
from pydantic import BaseModel

from libtool.api.bodies import photo_in
from libtool.api.errors import ErrorCode, Refusal
from libtool.api.guards import Asking, Clock
from libtool.images.normalize import ImageRole
from libtool.items.items import Items, Place
from libtool.jobs.jobs import Jobs
from libtool.settings import Settings

Number = Annotated[int, Path(ge=1, le=2**63 - 1)]  # what SQLite can look for
# Without `no-store` the browser's own cache could keep a photo that is deleted here (D-21).
PICTURE_HEADERS = {"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"}
_PHOTO_BODY = {
    "requestBody": {
        "required": True,
        "content": {"application/octet-stream": {"schema": {"type": "string", "format": "binary"}}},
    }
}


class PhotoShown(BaseModel):
    """`width` and `height` are the stored picture's, upright, as Claude reads it."""

    id: int
    role: ImageRole
    page: int | None
    width: int
    height: int
    stored_at: str


class ItemShown(BaseModel):
    id: int
    state: Literal["draft", "extracted", "saved", "discarded"]
    created_at: str
    changed_at: str
    photos: list[PhotoShown]
    photos_kept_until: str | None  # D-21; null when it has none
    photos_deleted_at: str | None  # when their days were over
    newest_job_id: int | None  # so that a page that is loaded anew finds its reading (GET /api/jobs/{id})


def _place(role: ImageRole, page: int | None = None) -> Place:
    try:
        return Place(role, page)
    except ValueError:
        raise Refusal(ErrorCode.REQUEST_INVALID, "query.page: not_allowed") from None


class _Picture(Response):
    media_type = "image/jpeg"


def item_routes(settings: Settings, items: Items, jobs: Jobs, clock: Clock) -> APIRouter:
    router = APIRouter(prefix="/api/items")

    def shown(item_id: int) -> ItemShown:
        return ItemShown.model_validate(asdict(items.item(item_id)) | {"newest_job_id": jobs.newest(item_id)})

    @router.post("", status_code=201, operation_id="begin_item")
    def begin(asking: Asking) -> ItemShown:
        return shown(items.begin(asking.id, clock()))

    @router.get("/{item_id}", operation_id="get_item")
    def look(item_id: Number) -> ItemShown:
        return shown(item_id)

    @router.post("/{item_id}/discard", operation_id="discard_item")
    async def discard(item_id: Number) -> ItemShown:
        await asyncio.to_thread(items.discard, item_id, clock())
        await jobs.cancel_of(item_id)  # only now: an item that cannot be discarded keeps its reading
        return await asyncio.to_thread(shown, item_id)

    @router.post("/{item_id}/images", status_code=201, operation_id="add_photo", openapi_extra=_PHOTO_BODY)
    async def add_photo(item_id: Number, place: Annotated[Place, Depends(_place)], request: Request) -> PhotoShown:
        data = await photo_in(request, settings.items.max_photo_bytes)
        stored = await items.add_photo(item_id, place, data, clock())
        return PhotoShown.model_validate(stored, from_attributes=True)

    @router.delete("/{item_id}/images/{image_id}", operation_id="remove_photo")
    def remove_photo(item_id: Number, image_id: Number) -> ItemShown:
        items.remove_photo(item_id, image_id, clock())
        return shown(item_id)

    @router.get("/{item_id}/images/{image_id}/thumb", operation_id="get_thumbnail", response_class=_Picture)
    def thumbnail(item_id: Number, image_id: Number) -> Response:
        return _Picture(items.picture(item_id, image_id, small=True), headers=PICTURE_HEADERS)

    @router.get("/{item_id}/images/{image_id}/full", operation_id="get_photo", response_class=_Picture)
    def photo(item_id: Number, image_id: Number) -> Response:
        return _Picture(items.picture(item_id, image_id, small=False), headers=PICTURE_HEADERS)

    return router
