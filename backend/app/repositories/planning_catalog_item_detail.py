from typing import Any, Sequence
# from sqlalchemy import select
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
        skip_update_cols: Sequence[str] | None = None,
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

        return await self.upsert_by_unique_serial(
            data,
            unique_keys=self._UNIQUE,
            skip_update_cols=skip_update_cols,
            flush_on_create=flush_on_create
        )
