from fastapi import Depends
from app.db.session import get_session
from app.models import PlanningCatalogModel
from app.schemas.planning_catalog import PlanningCatalogBaseSchema
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class PlanningCatalogRepository(BaseRepository[PlanningCatalogModel, PlanningCatalogBaseSchema]):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(PlanningCatalogModel, session)

    async def get_or_create(self, planning_code: str, catalog_code: str) -> PlanningCatalogModel:
        stmt = select(PlanningCatalogModel).where(
            PlanningCatalogModel.planning_code == planning_code,
            PlanningCatalogModel.catalog_code == catalog_code,
        )
        res = await self.session.execute(stmt)
        pc = res.scalars().first()
        if pc is None:
            pc = PlanningCatalogModel(
                planning_code=planning_code, catalog_code=catalog_code)
            self.session.add(pc)
            await self.session.flush()
        return pc
