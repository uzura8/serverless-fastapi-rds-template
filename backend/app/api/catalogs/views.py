from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Query
from app.routes import LoggingRoute
from app.schemas.catalog import CatalogSchema
from .use_case import (
    ListCatalogs,
)
from .providers import get_list_catalog_use_case

router = APIRouter(prefix='/catalogs', route_class=LoggingRoute)


@router.get('', response_model=list[CatalogSchema], summary='カタログ一覧取得')
async def get_catalogs(
    use_case: Annotated[
        ListCatalogs, Depends(get_list_catalog_use_case)
    ],
    order: Literal['asc', 'desc'] = Query(
        'asc',
        description='ソート順 (asc or desc)'
    ),
) -> list[CatalogSchema]:
    items = await use_case.execute(order=order)
    return [CatalogSchema.model_validate(t) for t in items]
