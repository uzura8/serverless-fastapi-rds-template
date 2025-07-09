# from typing import Annotated
from fastapi import APIRouter, Depends, Query
from fastapi_pagination import Page, Params
from fastapi_pagination.ext.sqlalchemy import paginate
from app.api.dependencies import pagination_params


from app.routes import LoggingRoute
from app.schemas.planning_catalog_page_item_join import PCPageItemJoinPCItemSchema

# from .schemas import (
#     GetPCPageItemsResponse,
# )
from .use_case import (
    ListPlanningCatalogPageItems,
)

router = APIRouter(prefix='/catalog-items', route_class=LoggingRoute)


@router.get('', response_model=Page[PCPageItemJoinPCItemSchema])
async def get_planning_catalog_page_items(
    params: Params = Depends(pagination_params),
    # params: Params = Depends(),  # ?page=&size= を自動パース
    slot_area: float = Query(
        0.0, ge=0.0, alias="slotArea", description="slotArea の下限フィルタ（0 で無効）"),
    use_case: ListPlanningCatalogPageItems = Depends(
        ListPlanningCatalogPageItems),
) -> Page[PCPageItemJoinPCItemSchema]:
    query = use_case.execute(min_slot_area=slot_area)
    return await paginate(use_case.session, query, params)


# @router.get('', response_model=GetPCPageItemsResponse)
# async def get_planning_catalog_page_items(
#     page: int = Query(1, ge=1, description="ページ番号（1から始まる）"),
#     size: int = Query(20, ge=1, le=100, description="1ページあたりの件数"),
#     slot_area: float = Query(
#         0.0, ge=0.0, alias="slotArea", description="slotArea の下限フィルタ（0 で無効）"),
#     use_case: ListPlanningCatalogPageItems = Depends(
#         ListPlanningCatalogPageItems),
# ) -> GetPCPageItemsResponse:
#     offset = (page - 1) * size
#     items = await use_case.execute(
#         offset=offset,
#         limit=size,
#         min_slot_area=slot_area,
#     )
#     return GetPCPageItemsResponse(
#         items=[PCPageItemJoinPCItemSchema.model_validate(i) for i in items]
#     )
