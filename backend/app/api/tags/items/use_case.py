# app/api/tags/items/use_case.py
from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.core.errors import NotFound
from app.models import ItemModel, ItemTagModel, TagModel
from app.schemas.common.pagination import Order
from app.schemas.common.planning import PlanningCode
from app.schemas.item_tag import (
    CreateItemTagByTagSchema,
    BatchCreateItemTagsByTagSchema,
    BatchDeleteItemTagsByTagSchema,
)
from app.repositories import ItemTagRepository, ItemRepository, TagRepository
from .._helpers import get_tag_or_404
from .._validators import assert_tag_planning_code_in_range


class ListTagItems:
    """
    GET /tags/{tagId}/items
    """

    def __init__(
        self,
        session: AsyncSession,
        repo: ItemTagRepository,
        tag_repo: TagRepository,
    ) -> None:
        self.session = session
        self.repo = repo
        self.tag_repo = tag_repo

    async def execute(
        self,
        tag_id: int,
        *,
        count: int = 20,
        order: Order = "asc",
        cursor_id: int | None,
        planning_code: PlanningCode | None = None,
    ) -> tuple[TagModel, list[ItemModel], str | None]:
        tag = await get_tag_or_404(self.tag_repo, tag_id)

        if planning_code:
            assert_tag_planning_code_in_range(
                tag,
                planning_code,
                message="planningCode is out of tag planning code range",
            )

        items, next_id = await self.repo.list_items_by_tag_cursor(
            tag_id=tag_id,
            limit=count,
            order=order,
            cursor_id=cursor_id,
            planning_code=planning_code,
        )
        return tag, items, next_id


class CreateItemTag:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: ItemTagRepository = Depends(ItemTagRepository),
        tag_repo: TagRepository = Depends(TagRepository),
    ) -> None:
        self.session = session
        self.repo = repo
        self.tag_repo = tag_repo

    async def execute(self, tag_id: int, data: CreateItemTagByTagSchema) -> ItemTagModel:
        await get_tag_or_404(self.tag_repo, tag_id)
        return await self.repo.create_one(item_code=data.item_code, tag_id=tag_id)


class DeleteItemTag:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: ItemTagRepository = Depends(ItemTagRepository),
        tag_repo: TagRepository = Depends(TagRepository),
    ) -> None:
        self.session = session
        self.repo = repo
        self.tag_repo = tag_repo

    async def execute(self, tag_id: int, item_code: str) -> None:
        await get_tag_or_404(self.tag_repo, tag_id)
        deleted = await self.repo.delete_by_unique(item_code=item_code, tag_id=tag_id)
        if not deleted:
            raise NotFound("Tag not found")
        await self.session.commit()


class CreateItemTagsBatch:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: ItemTagRepository = Depends(ItemTagRepository),
        tag_repo: TagRepository = Depends(TagRepository),
        item_repo: ItemRepository = Depends(ItemRepository),
    ) -> None:
        self.session = session
        self.repo = repo
        self.tag_repo = tag_repo
        self.item_repo = item_repo

    async def execute(
        self,
        tag_id: int,
        data: BatchCreateItemTagsByTagSchema,
    ) -> tuple[list[ItemTagModel], list[str]]:
        await get_tag_or_404(self.tag_repo, tag_id)

        codes = data.to_item_codes(unique=True)
        # Check items exist
        existing_item_codes = await self.item_repo.get_existing_values("code", codes)
        missing = [c for c in codes if c not in existing_item_codes]
        if missing:
            raise NotFound(
                "item",
                details={"tag_id": tag_id, "missingItemCodes": missing},
            )

        created, skipped = await self.repo.create_many(
            item_codes=codes,
            tag_id=tag_id,
            on_exists="ignore",  # Skip if already exists
        )
        return created, skipped


class DeleteItemTagsBatch:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: ItemTagRepository = Depends(ItemTagRepository),
        tag_repo: TagRepository = Depends(TagRepository),
    ) -> None:
        self.session = session
        self.repo = repo
        self.tag_repo = tag_repo

    async def execute(
        self,
        tag_id: int,
        data: BatchDeleteItemTagsByTagSchema,
    ) -> tuple[list[ItemTagModel], list[str]]:
        await get_tag_or_404(self.tag_repo, tag_id)

        codes = data.to_item_codes(unique=True)
        deleted, skipped = await self.repo.delete_many(
            item_codes=codes,
            tag_id=tag_id,
            on_not_found="ignore",  # Skip if already deleted
        )
        return deleted, skipped
