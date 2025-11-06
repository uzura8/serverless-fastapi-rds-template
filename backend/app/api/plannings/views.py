from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Query
from app.routes import LoggingRoute
from app.schemas.planning import PlanningSchema
from .use_case import (
    ListPlannings,
)
from .providers import get_list_planning_use_case

router = APIRouter(prefix='/plannings', route_class=LoggingRoute)


@router.get('', response_model=list[PlanningSchema], summary='企画回一覧取得')
async def get_plannings(
    use_case: Annotated[
        ListPlannings, Depends(get_list_planning_use_case)
    ],
    order: Literal['asc', 'desc'] = Query(
        'desc',
        description='ソート順 (asc or desc)'
    ),
) -> list[PlanningSchema]:
    items = await use_case.execute(order=order)
    return [PlanningSchema.model_validate(t) for t in items]
