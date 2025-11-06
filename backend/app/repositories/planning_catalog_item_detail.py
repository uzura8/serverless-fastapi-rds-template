from typing import Any, Sequence
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import PlanningCatalogItemDetailModel
from .base import BaseRepository


class PlanningCatalogItemDetailRepository(BaseRepository[
    PlanningCatalogItemDetailModel
]):
    def __init__(self, session: AsyncSession):
        super().__init__(PlanningCatalogItemDetailModel, session)

    async def upsert(
        self,
        data: dict[str, Any],
        *,
        skip_update_cols: Sequence[str] | None = None,
        lock_existing: bool = True,
    ) -> PlanningCatalogItemDetailModel:
        payload = self._filter_payload(data)
        pci_id = payload.get("planning_catalog_item_id")
        if pci_id is None:
            raise ValueError("planning_catalog_item_id is required")

        stmt = select(PlanningCatalogItemDetailModel).where(
            PlanningCatalogItemDetailModel.planning_catalog_item_id == pci_id
        )
        if lock_existing:
            stmt = stmt.with_for_update()

        res = await self.session.execute(stmt)
        obj = res.scalars().one_or_none()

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

        skip = set(skip_update_cols or ())
        for col in PlanningCatalogItemDetailModel.__mapper__.columns:
            key = col.key
            if key in skip or key not in payload:
                continue
            new_val = payload[key]
            if new_val is None:
                continue
            if getattr(obj, key) != new_val:
                setattr(obj, key, new_val)

        return obj
