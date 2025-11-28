from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.planning import PlanningSchema
from app.repositories import PlanningRepository


class ListPlannings:
    def __init__(
        self,
        session: AsyncSession,
        repo: PlanningRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, order: str, count: int) -> list[PlanningSchema]:
        return await self.repo.get_all(order_by=[("code", order)], limit=count)
