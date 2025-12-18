from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import PlanningItemModel
from app.utils.service import should_update_item
from .base import BaseRepository


class PlanningItemRepository(BaseRepository[
    PlanningItemModel
]):
    _UNIQUE = ("planning_code", "item_code")

    def __init__(self, session: AsyncSession):
        super().__init__(PlanningItemModel, session)

    async def upsert_from_payload(
        self,
        data: dict[str, Any],
        *,
        flush_on_create: bool = False
    ) -> PlanningItemModel:
        # unique 必須チェック
        missing = [k for k in self._UNIQUE if data.get(k) is None]
        if missing:
            raise ValueError(
                f"required unique key(s) missing: {', '.join(missing)}")

        payload = self._filter_payload(data)

        # 既存取得（あれば優先度判定に使う）
        prev = await self.get_one_by_unique(
            planning_code=payload["planning_code"],
            item_code=payload["item_code"],
        )

        if prev is None:
            res = await self.save(
                payload,
                identify=self._UNIQUE,
                lock_existing=True,
                flush_on_create=flush_on_create,
            )
            return res.obj

        # 既存がある場合のみ、優先度で上書き可否を判定
        allow_update = should_update_item(
            incoming_planning_code=payload.get("planning_code"),
            incoming_catalog_code=payload.get("source_catalog_code"),
            prev_planning_code=prev.planning_code,
            prev_catalog_code=prev.source_catalog_code,
        )
        if not allow_update:
            return prev

        # 差分があるものだけ更新対象にする
        candidate = {"source_catalog_code", "source_catalog_item_code"}
        update_cols = {k for k in candidate
                       if k in payload and getattr(prev, k) != payload[k]}
        if not update_cols:
            return prev

        res = await self.save(
            payload,
            identify=self._UNIQUE,
            if_exists="update_only",
            update_cols=update_cols,
            null_policy="ignore",
            lock_existing=True,
            flush_on_create=flush_on_create,
        )
        return res.obj
