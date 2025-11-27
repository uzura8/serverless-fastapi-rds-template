from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import PlanningCatalogItemModel
from .base import BaseRepository


class PlanningCatalogItemRepository(BaseRepository[
    PlanningCatalogItemModel
]):
    _UNIQUE = ("planning_catalog_id", "catalog_item_code")

    def __init__(self, session: AsyncSession):
        super().__init__(PlanningCatalogItemModel, session)

    async def upsert(
        self,
        data: dict[str, Any],
        *,
        flush_on_create: bool = False
    ) -> PlanningCatalogItemModel:
        missing = [k for k in self._UNIQUE if data.get(k) is None]
        if missing:
            raise ValueError(
                f"required unique key(s) missing: {', '.join(missing)}")

        payload = self._filter_payload(data)
        res = await self.save(
            payload,
            identify=self._UNIQUE,   # 複合ユニークで探索
            if_exists="update_all",
            null_policy="ignore",   # None は上書きしない
            flush_on_create=flush_on_create,
        )
        return res.obj
