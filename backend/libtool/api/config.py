"""GET /api/config/public (S-20; CLAUDE_V3.md 4.9): what the upload page tells before anything is sent. It is open
without a login (R-30). The kinds, the limits and the places are the ones that the refusals go by, so the two cannot
differ (K-143)."""

from fastapi import APIRouter
from pydantic import BaseModel

from libtool import VERSION
from libtool.images.normalize import ImageRole
from libtool.images.sniff import SourceFormat
from libtool.items.items import PAGES
from libtool.settings import Settings

PROVIDER = "Anthropic"  # whom the photos are sent to for reading (R-14); the only one (D-30)


class PhotoLimits(BaseModel):
    kinds: list[SourceFormat]  # told by the content, never by a file's name; HEIF: an iPhone's HEIC
    max_bytes: int
    max_pixels: int
    kept_days: int  # after the item was saved or, without a save, after its last change (D-21)


class RolePages(BaseModel):
    role: ImageRole
    pages: list[int]  # empty: the role has one place, without a number


class PublicConfig(BaseModel):
    version: str
    provider: str
    photo: PhotoLimits
    places: list[RolePages]


def config_routes(settings: Settings) -> APIRouter:
    router = APIRouter()

    @router.get("/api/config/public", operation_id="get_public_config")
    async def public_config() -> PublicConfig:
        return PublicConfig(
            version=VERSION,
            provider=PROVIDER,
            photo=PhotoLimits(
                kinds=list(SourceFormat),
                max_bytes=settings.items.max_photo_bytes,
                max_pixels=settings.images.max_pixels,
                kept_days=settings.items.photos_kept_days,
            ),
            places=[
                RolePages(role=role, pages=[page for page in pages if page is not None])
                for role, pages in PAGES.items()
            ],
        )

    return router
