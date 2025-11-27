from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import PlanningCatalogItemDetailModel
from .base import BaseRepository


class PlanningCatalogItemDetailRepository(BaseRepository[
    PlanningCatalogItemDetailModel
]):
    _UNIQUE = ("planning_catalog_item_id",)

    def __init__(self, session: AsyncSession):
        super().__init__(PlanningCatalogItemDetailModel, session)

    async def upsert(
        self,
        data: dict[str, Any],
        *,
        flush_on_create: bool = False
    ) -> PlanningCatalogItemDetailModel:
        # Ensure all unique keys are present
        uniq = getattr(self, "_UNIQUE")
        if not uniq:
            raise ValueError("Unique keys are not defined.")
        missing = [k for k in uniq if data.get(k) is None]
        if missing:
            raise ValueError(
                f"required unique key(s) missing: {', '.join(missing)}")

        payload = self._filter_payload(data)
        res = await self.save(
            payload,
            identify=self._UNIQUE[0],
            if_exists="update_all",
            null_policy="ignore",   # None は上書きしない
            flush_on_create=flush_on_create,
        )
        return res.obj
