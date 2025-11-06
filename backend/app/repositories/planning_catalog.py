from app.models import PlanningCatalogModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class PlanningCatalogRepository(BaseRepository[PlanningCatalogModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(PlanningCatalogModel, session)

    async def get_or_create(self, planning_code: str, catalog_code: str) -> PlanningCatalogModel:
        planning_code = str(planning_code).strip()
        catalog_code = str(catalog_code).strip()

        stmt = select(PlanningCatalogModel).where(
            PlanningCatalogModel.planning_code == planning_code,
            PlanningCatalogModel.catalog_code == catalog_code,
        )
        res = await self.session.execute(stmt)
        pc = res.scalars().first()
        if pc is not None:
            return pc

        payload = {
            "planning_code": planning_code,
            "catalog_code": catalog_code,
        }
        pc = await self._safe_insert_new(payload)
        if pc is not None:
            return pc

        res = await self.session.execute(stmt)
        pc = res.scalars().first()
        if pc is None:
            raise RuntimeError("race insert failed unexpectedly")
        return pc
