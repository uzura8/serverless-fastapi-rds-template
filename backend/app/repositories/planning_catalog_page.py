from app.models import PlanningCatalogPageModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class PlanningCatalogPageRepository(BaseRepository[PlanningCatalogPageModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(PlanningCatalogPageModel, session)

    async def get_or_create(
        self,
        planning_catalog_id: int,
        page_number: int,
        *,
        flush_on_create: bool = False
    ) -> PlanningCatalogPageModel:
        stmt = select(PlanningCatalogPageModel).where(
            PlanningCatalogPageModel.planning_catalog_id == planning_catalog_id,
            PlanningCatalogPageModel.page_number == page_number,
        )
        res = await self.session.execute(stmt)
        page = res.scalars().first()
        if page is not None:
            return page

        page = PlanningCatalogPageModel(
            planning_catalog_id=planning_catalog_id,
            page_number=page_number,
        )
        self.session.add(page)
        if flush_on_create:
            await self.session.flush([page])  # PK確定

        return page
