from typing import Any, Sequence
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import PlanningCatalogItemModel
from .base import BaseRepository


class PlanningCatalogItemRepository(BaseRepository[
    PlanningCatalogItemModel
]):
    def __init__(self, session: AsyncSession):
        super().__init__(PlanningCatalogItemModel, session)

    async def upsert(
        self,
        data: dict[str, Any],
        *,
        lock_existing: bool = True,
        skip_update_cols: Sequence[str] | None = None,
    ) -> PlanningCatalogItemModel:
        """
        一意キー: (planning_catalog_id, catalog_item_code)
        """
        payload = self._filter_payload(data)
        pc_id = payload.get("planning_catalog_id")
        ci_code = payload.get("catalog_item_code")
        if pc_id is None or ci_code is None:
            raise ValueError(
                "planning_catalog_id and catalog_item_code are required")

        stmt = select(PlanningCatalogItemModel).where(
            and_(
                PlanningCatalogItemModel.planning_catalog_id == pc_id,
                PlanningCatalogItemModel.catalog_item_code == ci_code,
            )
        )
        if lock_existing:
            stmt = stmt.with_for_update()

        res = await self.session.execute(stmt)
        obj = res.scalars().one_or_none()

        # create new item
        if obj is None:
            obj = await self._safe_insert_new(payload)
            if obj is not None:
                return obj

            # レース負け → 取り直し
            res = await self.session.execute(stmt)
            obj = res.scalars().one_or_none()
            if obj is None:
                raise RuntimeError("race insert failed unexpectedly")
            return obj

        # update
        skip = set(skip_update_cols or ())
        for col in PlanningCatalogItemModel.__mapper__.columns:
            key = col.key
            if key in ("planning_catalog_id", "catalog_item_code"):
                # 複合一意キーは更新しない
                continue
            if key in skip or key not in payload:
                continue
            new_val = payload[key]
            if new_val is None:
                continue
            if getattr(obj, key) != new_val:
                setattr(obj, key, new_val)

        return obj
