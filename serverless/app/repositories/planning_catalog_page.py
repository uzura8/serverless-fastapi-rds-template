from fastapi import Depends
from app.db.session import get_session
from app.models import PlanningCatalogPageModel
from app.schemas.planning_catalog_page import PlanningCatalogPageSchema
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


# planning_catalog_page
class PlanningCatalogPageRepository(BaseRepository[PlanningCatalogPageModel, PlanningCatalogPageSchema]):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(PlanningCatalogPageModel, session)

    async def get_or_create(self, planning_catalog_id: int, page_number: int, is_flush: bool = False) -> PlanningCatalogPageModel:
        """
        planning_catalog_id と page_number に対応する PlanningCatalogPageModel を取得し、
        存在しなければ自動登録します。
        """
        stmt = select(PlanningCatalogPageModel).where(
            PlanningCatalogPageModel.planning_catalog_id == planning_catalog_id,
            PlanningCatalogPageModel.page_number == page_number
        )
        res = await self.session.execute(stmt)
        page = res.scalars().first()
        if page is None:
            page = PlanningCatalogPageModel(
                planning_catalog_id=planning_catalog_id, page_number=page_number)
            self.session.add(page)
            if is_flush:
                await self.session.flush()
        return page
