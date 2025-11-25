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
        # Ensure all unique keys are present
        uniq = getattr(self, "_UNIQUE")
        if not uniq:
            raise ValueError("Unique keys are not defined.")
        missing = [k for k in uniq if data.get(k) is None]
        if missing:
            raise ValueError(
                f"required unique key(s) missing: {', '.join(missing)}")

        payload = self._filter_payload(data)

        prev = await self.get_by_unique(
            planning_code=payload["planning_code"],
            item_code=payload["item_code"],
        )

        # 1) 未登録 → 必ず作成
        if prev is None:
            return await self.upsert_by_unique_serial(
                payload,
                unique_keys=uniq,
                flush_on_create=flush_on_create,
            )

        # 2) 既存あり → 優先度判定
        allow_update = should_update_item(
            incoming_planning_code=payload.get("planning_code"),
            incoming_catalog_code=payload.get("source_catalog_code"),
            prev_planning_code=prev.planning_code if prev else None,
            prev_catalog_code=prev.source_catalog_code if prev else None,
        )

        if not allow_update:
            return prev  # 一切更新しない

        # 3) 高優先のときだけ、2列の差分があるものだけ更新
        candidate_cols = {"source_catalog_code", "source_catalog_item_code"}
        updates = {
            k: payload[k]
            for k in candidate_cols
            if k in payload and getattr(prev, k) != payload[k]
        }
        if not updates:
            return prev  # 値が同じなら無更新

        # ユニークキー + 更新対象だけを渡す（不要列は渡さない）
        slim_payload = {k: payload[k] for k in uniq}
        slim_payload.update(updates)

        return await self.upsert_by_unique_serial(
            slim_payload,
            unique_keys=uniq,
            allow_conditional_update=True,
            conditional_update_cols=set(updates.keys()),
            flush_on_create=flush_on_create,
        )
