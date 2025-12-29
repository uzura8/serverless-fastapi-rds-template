# app/repositories/item_tag.py
from __future__ import annotations

from typing import Literal
from sqlalchemy import select, delete, asc, desc, exists, literal
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.errors import AlreadyExists, NotFound
from app.models import ItemTagModel, ItemModel, PlanningItemModel
from app.schemas.common.item import ItemCode
from app.schemas.common.pagination import Order
from app.schemas.common.planning import PlanningCode
from .base import BaseRepository


OnExists = Literal["error", "ignore"]
OnNotFound = Literal["error", "ignore"]


class ItemTagRepository(BaseRepository[ItemTagModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(ItemTagModel, session)

    async def list_items_by_tag_cursor(
        self,
        *,
        tag_id: int,
        limit: int,
        order: Order = "asc",
        cursor_id: int | None = None,
        planning_code: PlanningCode | None = None,
    ) -> tuple[list[ItemModel], str | None]:
        """
        tag_id に紐づく Item 一覧を item_tag.id でカーソル取得する。

        - order="asc": id ASC, cursorは id > cursor_id
        - order="desc": id DESC, cursorは id < cursor_id
        - 次ページ判定のため limit+1 件取得し、次カーソルは「このページの最後の item_tag.id」
        - planning_code が指定されたら planning_item(planning_code=...) に存在する item のみに絞る
        """
        it = ItemTagModel

        # 1) exists を使って絞る方式
        # stmt = (
        #     select(ItemModel, it.id)
        #     .join(it, it.item_code == ItemModel.code)
        #     .where(it.tag_id == tag_id)
        # )

        # if planning_code:
        #     pi = PlanningItemModel
        #     stmt = stmt.where(
        #         exists(
        #             select(literal(1))
        #             .where(
        #                 pi.planning_code == planning_code,
        #                 pi.item_code == it.item_code,
        #             )
        #         )
        #     )

        # 2) FROM を PlanningItemModel に変更して絞る方式
        if planning_code:
            pi = PlanningItemModel
            stmt = (
                select(ItemModel, it.id)
                .select_from(pi)
                .join(it, it.item_code == pi.item_code)
                .join(ItemModel, ItemModel.code == it.item_code)
                .where(
                    pi.planning_code == planning_code,
                    it.tag_id == tag_id,
                )
            )
        else:
            stmt = (
                select(ItemModel, it.id)
                .join(it, it.item_code == ItemModel.code)
                .where(it.tag_id == tag_id)
            )

        if cursor_id is not None:
            stmt = stmt.where(it.id > cursor_id) if order == "asc" else stmt.where(
                it.id < cursor_id)

        stmt = stmt.order_by(asc(it.id) if order == "asc" else desc(it.id))
        stmt = stmt.limit(limit + 1)

        res = await self.session.execute(stmt)
        rows = res.all()

        has_more = len(rows) > limit
        page_rows = rows[:limit]

        items = [r[0] for r in page_rows]

        next_id: int | None = None
        if has_more and page_rows:
            next_id = page_rows[-1][1]

        return items, next_id

    async def create_one(self, item_code: str, tag_id: int) -> ItemTagModel:
        """
        Create a ItemTag record by tag_id.
        """
        keys = {"tag_id": tag_id, "item_code": item_code}
        if await self.get_one_by_unique(**keys):
            raise AlreadyExists("item_tag", details=keys)

        try:
            obj = await self.create(keys)
            await self.session.commit()
        except IntegrityError as e:
            await self.session.rollback()
            raise AlreadyExists("item_tag", details=keys) from e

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

        existing = await self.get_existing_values('item_code', item_codes)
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

            keys = {"item_code": code, "tag_id": tag_id}
            # BaseRepository.create が commit しない想定
            obj = await self.create(keys)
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
