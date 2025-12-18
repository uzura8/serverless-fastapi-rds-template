# app/repositories/item_tag.py
from __future__ import annotations

from typing import Literal
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.errors import AlreadyExists, NotFound
from app.models import ItemTagModel
from app.schemas.common.item import ItemCode
from .base import BaseRepository

OnExists = Literal["error", "ignore"]
OnNotFound = Literal["error", "ignore"]


class ItemTagRepository(BaseRepository[ItemTagModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(ItemTagModel, session)

    async def create_one(self, item_code: str, tag_id: int) -> ItemTagModel:
        """
        Create a ItemTag record by tag_id.
        """
        pk = {
            "item_code": item_code,
            "tag_id": tag_id,
        }
        if await self.get_by_pk(pk):
            raise AlreadyExists("item_tag", details=pk)

        obj = await self.create(pk)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj

    async def create_many(
        self,
        item_codes: list[ItemCode],
        tag_id: int,
        *,
        on_exists: OnExists = "error",
    ) -> tuple[list[ItemTagModel], list[str]]:
        """
        同一 tag_id に item_code を複数紐付け
        Returns:
          created: 作成できたレコード
          skipped: 既存のためスキップした item_code（on_exists="ignore" の時）
        """
        if not item_codes:
            return [], []

        stmt = (
            select(ItemTagModel.item_code)
            .where(ItemTagModel.tag_id == tag_id)
            .where(ItemTagModel.item_code.in_(item_codes))
        )
        rows = await self.session.execute(stmt)
        existing = set(rows.scalars().all())

        if existing and on_exists == "error":
            # どれが既存か返せるよう details を厚めにするのが実用的
            raise AlreadyExists(
                "item_tag",
                details={"tag_id": tag_id,
                         "existingItemCodes": sorted(existing)},
            )

        created: list[ItemTagModel] = []
        skipped: list[str] = []

        for code in item_codes:
            if code in existing:
                skipped.append(code)
                continue

            pk = {"item_code": code, "tag_id": tag_id}
            obj = await self.create(pk)  # BaseRepository.create が commit しない想定
            created.append(obj)

        await self.session.commit()
        for obj in created:
            await self.session.refresh(obj)

        return created, skipped

    async def delete_many(
        self,
        item_codes: list[ItemCode],
        tag_id: int,
        *,
        on_not_found: OnNotFound = "ignore",
    ) -> tuple[list[ItemCode], list[ItemCode]]:
        if not item_codes:
            return [], []

        stmt = (
            select(ItemTagModel.item_code)
            .where(ItemTagModel.tag_id == tag_id)
            .where(ItemTagModel.item_code.in_(item_codes))
        )
        rows = await self.session.execute(stmt)
        existing_codes = set(rows.scalars().all())

        not_found = [c for c in item_codes if c not in existing_codes]
        if not_found and on_not_found == "error":
            raise NotFound(
                "item_tag",
                details={"tag_id": tag_id, "notFoundItemCodes": not_found},
            )

        to_delete = [c for c in item_codes if c in existing_codes]
        if not to_delete:
            return [], not_found

        await self.session.execute(
            delete(ItemTagModel)
            .where(ItemTagModel.tag_id == tag_id)
            .where(ItemTagModel.item_code.in_(to_delete))
        )
        await self.session.commit()

        return to_delete, not_found
