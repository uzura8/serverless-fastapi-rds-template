from fastapi import Depends
from app.db.session import get_session
from app.models import PlanningModel
from app.schemas.planning import PlanningSchema
from sqlalchemy.ext.asyncio import AsyncSession
from app.utils.service import format_planning_label
from .base import BaseRepository


class PlanningRepository(BaseRepository[PlanningModel, PlanningSchema]):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(PlanningModel, session)

    async def get_or_create(self, code: str) -> PlanningModel:
        planning = await self.session.get(PlanningModel, code)
        if not planning:
            planning = PlanningModel(
                code=code,
                label=format_planning_label(code, is_short=False),
                label_short=format_planning_label(code, is_short=True),
            )
            self.session.add(planning)
        return planning
