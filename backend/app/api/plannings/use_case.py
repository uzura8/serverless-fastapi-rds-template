from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
from app.schemas.planning import PlanningSchema
from app.repositories import PlanningRepository


class ListPlannings:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: PlanningRepository = Depends(PlanningRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, order: str) -> list[PlanningSchema]:
        return await self.repo.get_all(order_by=[("code", order)])
