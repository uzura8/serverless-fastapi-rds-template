# app/api/tags/views.py
from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Query, Path, status
from fastapi_pagination.ext.sqlalchemy import paginate
from app.core.errors import UnprocessableEntity
from app.routes import LoggingRoute
from app.api.dependencies.pagination import CustomParams, CustomPageT
from app.schemas.tag import TagSchema, SortKey
from app.schemas.common.pagination import Order
from .schemas import (
    GetTagsResponse,
    GetTagResponse,
    PostTagRequest,
    PostTagResponse,
    PutTagRequest,
    PutTagResponse
)
from .use_case import ListTags, GetTag, CreateTag, UpdateTag, DeleteTag
from .providers import (
    get_list_tags_use_case,
    get_get_tag_use_case,
    get_create_tag_use_case,
    get_update_tag_use_case,
    get_delete_tag_use_case,
)

from .items.views import (
    router as items_router,
)


router = APIRouter(prefix='/tags', route_class=LoggingRoute)

PLANNING_MONTH_PATTERN = r"^20\d{2}(0[1-9]|1[0-2])$"  # YYYYmm


@router.get('', response_model=GetTagsResponse, summary="タグ一覧取得")
async def get_tags(
    use_case: Annotated[
        ListTags, Depends(get_list_tags_use_case)
    ],
    params: CustomParams = Depends(CustomParams),
    sort: SortKey = Query(
        "name", alias="sort",
        description="ソート対象カラム"
    ),
    order: Order = Query(
        "asc", alias="order",
        description="ソート順"
    ),
    name: Optional[str] = Query(
        None,
        alias="name",
        description="タグ名の部分一致",
        max_length=50,
    ),
    planning_month_from: str | None = Query(
        None,
        alias="planningMonthFrom",
        min_length=6,
        max_length=6,
        pattern=PLANNING_MONTH_PATTERN,
        description="企画月From（YYYYmm）",
        examples=["202509"],
    ),
    planning_month_to: str | None = Query(
        None,
        alias="planningMonthTo",
        min_length=6,
        max_length=6,
        pattern=PLANNING_MONTH_PATTERN,
        description="企画月To（YYYYmm）",
        examples=["202511"],
    ),
) -> CustomPageT[TagSchema]:
    if planning_month_from and planning_month_to and planning_month_from > planning_month_to:
        raise UnprocessableEntity(
            "planningMonthFrom must be <= planningMonthTo",
            details={
                "planningMonthFrom": planning_month_from,
                "planningMonthTo": planning_month_to,
            },
        )

    query = use_case.execute(
        # planning_code=planning_code,
        sort=sort,
        order=order,
        name=name,
        planning_month_from=planning_month_from,
        planning_month_to=planning_month_to,
    )
    return await paginate(use_case.session, query, params)


@router.get(
    '/{tag_id}',
    response_model=GetTagResponse,
    summary="タグ詳細取得",
)
async def get_tag(
    use_case: Annotated[GetTag, Depends(get_get_tag_use_case)],
    tag_id: int = Path(..., description="タグID"),
) -> GetTagResponse:
    tag = await use_case.execute(tag_id=tag_id)
    return GetTagResponse.model_validate(tag)


@router.post(
    '',
    response_model=PostTagResponse,
    status_code=status.HTTP_201_CREATED,
    summary="タグ作成",
)
async def create_tag(
    use_case: Annotated[CreateTag, Depends(get_create_tag_use_case)],
    data: PostTagRequest,
) -> PostTagResponse:
    tag = await use_case.execute(data)
    # return tag
    return PostTagResponse.model_validate(tag)


@router.put('/{tag_id}', response_model=PutTagResponse)
async def update_tag(
    tag_id: int,
    data: PutTagRequest,
    use_case: Annotated[
        UpdateTag, Depends(get_update_tag_use_case)
    ],
) -> PutTagResponse:
    tag = await use_case.execute(tag_id, data)
    return PutTagResponse.model_validate(tag)


@router.delete(
    '/{tag_id}',
    status_code=status.HTTP_204_NO_CONTENT,
    summary="タグ削除",
)
async def delete_tag(
    use_case: Annotated[DeleteTag, Depends(get_delete_tag_use_case)],
    tag_id: int = Path(..., description="タグID"),
) -> None:
    await use_case.execute(tag_id=tag_id)
    # 204 No Content なので何も返さない
    return None

router.include_router(
    items_router, prefix='/{tag_id}'
)
