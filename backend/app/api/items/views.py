from typing import Annotated
from fastapi import APIRouter, Depends, Query
from fastapi_pagination.ext.sqlalchemy import paginate
from app.routes import LoggingRoute
from app.schemas.item import ItemSchema, SortKey
from app.schemas.common.pagination import Order
from app.api.dependencies.pagination import CustomParams, CustomPage, CustomPageT
from .use_case import ListItems
from .providers import get_list_item_use_case


router = APIRouter(prefix='/items', route_class=LoggingRoute)


@router.get('', response_model=CustomPage[ItemSchema], summary="商品一覧取得")
async def get_items(
    use_case: Annotated[
        ListItems, Depends(get_list_item_use_case)
    ],
    params: CustomParams = Depends(CustomParams),
    sort: SortKey = Query(
        "code", alias="sort",
        description="ソート対象カラム"
    ),
    order: Order = Query(
        "asc", alias="order",
        description="ソート順"
    ),
) -> CustomPageT[ItemSchema]:
    query = use_case.execute(
        # planning_code=planning_code,
        sort=sort,
        order=order,
    )
    return await paginate(use_case.session, query, params)
