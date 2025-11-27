from typing import Optional, Annotated
from fastapi import APIRouter, Depends, Query
from fastapi_pagination.ext.sqlalchemy import paginate
from app.routes import LoggingRoute
from app.schemas.catalog_page_item import CatalogPageItemSchema
from app.schemas.catalog_page_item import SortKey
from app.schemas.common.pagination import Order
from app.api.dependencies.pagination import CustomParams, CustomPage, CustomPageT
from .schemas import SlotAreaParams
from .use_case import (
    ListPlanningCatalogPageItems,
)
from .providers import get_list_pcpi_use_case


router = APIRouter(prefix='/catalog-items', route_class=LoggingRoute)


@router.get('', response_model=CustomPage[CatalogPageItemSchema], summary="カタログ商品一覧取得")
async def get_planning_catalog_page_items(
    use_case: Annotated[
        ListPlanningCatalogPageItems, Depends(get_list_pcpi_use_case)
    ],
    params: CustomParams = Depends(CustomParams),
    slot: SlotAreaParams = Depends(),  # slotAreaMin／Max 用
    planning_code: Optional[str] = Query(
        None, alias="planningCode",
        description="企画回",
        examples=["20250450"],
        min_length=8,
        max_length=8,
        pattern=r"^20\d{2}(0[1-9]|1[0-2])[1-5]0$",
    ),
    catalog_code: Optional[str] = Query(
        None, alias="catalogCode",
        description="カタログコード",
        examples=["002"],
        min_length=3,
        max_length=3,
        pattern=r"^[0-9]{3}$",
    ),
    item_code: Optional[str] = Query(
        None, alias="itemCode",
        description="商品コード",
        examples=["03220517"],
        min_length=8,
        max_length=8,
        pattern=r"^[0-9]{8}$",
    ),
    sort: Optional[SortKey] = Query(
        None, alias="sort",
        description="ソート対象カラム"
    ),
    order: Order = Query(
        "asc", alias="order",
        description="ソート順"
    ),
) -> CustomPageT[CatalogPageItemSchema]:
    query = use_case.execute(
        planning_code=planning_code,
        catalog_code=catalog_code,
        item_code=item_code,
        slot_area_min=slot.slot_area_min,
        slot_area_max=slot.slot_area_max,
        sort=sort,
        order=order,
    )
    return await paginate(use_case.session, query, params)
