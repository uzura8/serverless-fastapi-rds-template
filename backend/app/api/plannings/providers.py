# app/api/plannings/providers.py
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories import PlanningRepository
from .use_case import ListPlannings


def get_planning_repository(
    session: AsyncSession = Depends(get_session),
) -> PlanningRepository:
    return PlanningRepository(session)


def get_list_planning_use_case(
    session: AsyncSession = Depends(get_session),
    repo: PlanningRepository = Depends(
        get_planning_repository),
) -> ListPlannings:
    return ListPlannings(session, repo)
