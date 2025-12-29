# app/api/tags/items/use_case.py
from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.core.errors import NotFound
from app.models import ItemModel, ItemTagModel
from app.schemas.common.pagination import Order
from app.schemas.common.planning import PlanningCode
from app.schemas.item_tag import (
    CreateItemTagByTagSchema,
    BatchCreateItemTagsByTagSchema,
    BatchDeleteItemTagsByTagSchema,
)
from app.repositories import ItemTagRepository, ItemRepository


class ListTagItems:
    """
    GET /tags/{tagId}/items
    """

    def __init__(self, session: AsyncSession, repo: ItemTagRepository) -> None:
        self.session = session
        self.repo = repo

    async def execute(
        self,
        tag_id: int,
        *,
        count: int = 20,
        order: Order = "asc",
        cursor_id: int | None,
        planning_code: PlanningCode | None = None,
    ) -> tuple[list[ItemModel], str | None]:
        return await self.repo.list_items_by_tag_cursor(
            tag_id=tag_id,
            limit=count,
            order=order,
            cursor_id=cursor_id,
            planning_code=planning_code,
        )


class CreateItemTag:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: ItemTagRepository = Depends(ItemTagRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, tag_id: int, data: CreateItemTagByTagSchema) -> ItemTagModel:
        return await self.repo.create_one(item_code=data.item_code, tag_id=tag_id)


class DeleteItemTag:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: ItemTagRepository = Depends(ItemTagRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, tag_id: int, item_code: str) -> None:
        deleted = await self.repo.delete_by_unique(item_code=item_code, tag_id=tag_id)
        if not deleted:
            raise NotFound("Tag not found")
        await self.session.commit()


class CreateItemTagsBatch:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: ItemTagRepository = Depends(ItemTagRepository),
        item_repo: ItemRepository = Depends(ItemRepository),
    ) -> None:
        self.session = session
        self.repo = repo
        self.item_repo = item_repo

    async def execute(
        self,
        tag_id: int,
        data: BatchCreateItemTagsByTagSchema,
    ) -> tuple[list[ItemTagModel], list[str]]:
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
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(
        self,
        tag_id: int,
        data: BatchDeleteItemTagsByTagSchema,
    ) -> tuple[list[ItemTagModel], list[str]]:
        codes = data.to_item_codes(unique=True)

        deleted, skipped = await self.repo.delete_many(
            item_codes=codes,
            tag_id=tag_id,
            on_not_found="ignore",  # Skip if already deleted
        )
        return deleted, skipped
