from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import PlanningRepository
from app.models import PlanningModel


class ListPlannings:
    def __init__(
        self,
        session: AsyncSession,
        repo: PlanningRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, order: str, count: int) -> list[PlanningModel]:
        return await self.repo.get_all(order_by=[("code", order)], limit=count)
