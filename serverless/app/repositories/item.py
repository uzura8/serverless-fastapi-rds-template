from typing import Any
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.item import ItemCreateSchema
from app.db.session import get_session
from app.models import ItemModel
from app.utils.service import should_update_item
from .base import BaseRepository


class ItemRepository(BaseRepository[ItemModel, ItemCreateSchema]):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(ItemModel, session)

    async def upsert_by_planning_catalog_item(
        self,
        data: dict[str, Any],
        is_flush: bool = False,
        skip_update_cols: list[str] = None,
    ) -> ItemModel:
        """
        planning_catalog_item のレコードデータから Item を upsert します。
        - 存在しなければ新規作成
        - 既存の場合、
          ① 新しい企画回 == data['planning_code'] が last_planning_code を超える → 更新
          ② 同一企画回かつ catalog プライオリティが高い → 更新
          上記以外は更新せず（既存保持）
        """
        payload = self._filter_payload(data)  # model にあるフィールドのみを抽出

        code = payload["code"]
        item = await self.session.get(ItemModel, code)
        if item is None:
            item = ItemModel(**payload)
            self.session.add(item)
            if is_flush:
                await self.session.flush([item])
            return item

        needs_priority_update = should_update_item(
            incoming_planning_code=payload.get("last_planning_code", 0),
            incoming_catalog_code=payload.get("last_planning_catalog_code", 0),
            prev_planning_code=item.last_planning_code,
            prev_catalog_code=item.last_planning_catalog_code
        )

        updated = False
        for k, v in payload.items():
            # 企画回・カタログ回フィールドは needs_priority_update のみで更新
            if k in ("last_planning_code", "last_planning_catalog_code"):
                if needs_priority_update and getattr(item, k) != v:
                    setattr(item, k, v)
                    updated = True
            elif skip_update_cols and k in skip_update_cols:
                # skip_update_cols に含まれるフィールドは更新しない
                continue
            # それ以外は常に差分があれば更新
            else:
                if getattr(item, k) != v:
                    setattr(item, k, v)
                    updated = True

        # 4) 必要なら flush
        if is_flush and updated:
            await self.session.flush([item])

        return item
