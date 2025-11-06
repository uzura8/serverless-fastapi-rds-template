from app.models import PlanningCatalogPageModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class PlanningCatalogPageRepository(BaseRepository[PlanningCatalogPageModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(PlanningCatalogPageModel, session)

    async def get_or_create(
        self, planning_catalog_id: int, page_number: int
    ) -> PlanningCatalogPageModel:
        stmt = select(PlanningCatalogPageModel).where(
            PlanningCatalogPageModel.planning_catalog_id == planning_catalog_id,
            PlanningCatalogPageModel.page_number == page_number,
        )
        res = await self.session.execute(stmt)
        page = res.scalars().first()
        if page is not None:
            return page

        payload = {
            "planning_catalog_id": planning_catalog_id,
            "page_number": page_number,
        }
        page = await self._safe_insert_new(payload)
        if page is not None:
            return page

        res = await self.session.execute(stmt)
        page = res.scalars().first()
        if page is None:
            raise RuntimeError("race insert failed unexpectedly")
        return page
