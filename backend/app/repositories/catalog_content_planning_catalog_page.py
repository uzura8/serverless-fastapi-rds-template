from typing import Any
from app.models import CatalogContentPlanningCatalogPageModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class CatalogContentPlanningCatalogPageRepository(
    BaseRepository[CatalogContentPlanningCatalogPageModel]
):
    def __init__(self, session: AsyncSession):
        super().__init__(CatalogContentPlanningCatalogPageModel, session)

    async def get_or_create(
        self, catalog_content_id: int, planning_catalog_page_id: int
    ) -> CatalogContentPlanningCatalogPageModel:
        """
        catalog_content_id と planning_catalog_page_id に対応する CatalogContentPlanningCatalogPageModel を取得し、
        存在しなければ自動登録する
        """
        stmt = select(CatalogContentPlanningCatalogPageModel).where(
            CatalogContentPlanningCatalogPageModel.catalog_content_id == catalog_content_id,
            CatalogContentPlanningCatalogPageModel.planning_catalog_page_id == planning_catalog_page_id,
        )
        res = await self.session.execute(stmt)
        rel = res.scalars().first()
        if rel is not None:
            return rel

        payload: dict[str, Any] = {
            "catalog_content_id": catalog_content_id,
            "planning_catalog_page_id": planning_catalog_page_id,
        }

        # 同時挿入レースは SAVEPOINT で吸収
        rel = await self._safe_insert_new(payload)
        if rel is not None:
            return rel

        # 先着が挿入済み。取り直して返す
        res = await self.session.execute(stmt)
        rel = res.scalars().first()
        if rel is None:
            raise RuntimeError("race insert failed unexpectedly")
        return rel
