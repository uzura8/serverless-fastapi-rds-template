# app/api/tags/views.py
from typing import Annotated, Optional
from fastapi import APIRouter, Depends, Query, Path, status
from app.core.auth.models import AuthUser
from app.core.errors import UnprocessableEntity
from app.routes import LoggingRoute
from app.api.dependencies.pagination import CustomParams, CustomPage, CustomPageT
from app.api.deps.auth import get_current_user
from app.schemas.tag import TagSchema, SortKey
from app.schemas.common.pagination import Order
from app.schemas.common.planning import PlanningCode
from app.schemas.common.item import ItemCode
from app.schemas.common.query import with_detail_flag_dep


from .schemas import (
    # GetTagsResponse,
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


@router.get(
    '',
    response_model=CustomPage[TagSchema],
    response_model_exclude_none=True,  # None の項目は返さない
    summary="タグ一覧取得",
)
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
    item_code: ItemCode | None = Query(
        None,
        alias="itemCode",
        description="商品コード",
        examples=["03220517"],
    ),
    planning_code: PlanningCode | None = Query(
        None,
        alias="planningCode",
        description="企画回（YYYYMMNN, NN=10〜50）",
        examples=["20250910"],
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
    with_detail: bool = with_detail_flag_dep(
        description="1 の時は紐づく item_tag 件数を含める。planningCode 指定時のみ有効。",
    ),
) -> CustomPageT[TagSchema]:
    # # withDetail 指定時は planningCode 必須
    # if with_detail and not planning_code:
    #     raise UnprocessableEntity(
    #         "withDetail=1 requires planningCode",
    #         details={"withDetail": 1, "planningCode": None},
    #     )

    # 併用不可（負荷対策）：planningCode と planningMonthFrom/To は同時に使わせない
    if planning_code and (planning_month_from or planning_month_to):
        raise UnprocessableEntity(
            "planningCode cannot be used with planningMonthFrom/planningMonthTo",
            details={
                "planningCode": planning_code,
                "planningMonthFrom": planning_month_from,
                "planningMonthTo": planning_month_to,
            },
        )

    # 月レンジの整合性チェック（planningCode が無いときだけ）
    if planning_month_from and planning_month_to and planning_month_from > planning_month_to:
        raise UnprocessableEntity(
            "planningMonthFrom must be <= planningMonthTo",
            details={
                "planningMonthFrom": planning_month_from,
                "planningMonthTo": planning_month_to,
            },
        )

    return await use_case.execute(
        params=params,
        # planning_code=planning_code,
        sort=sort,
        order=order,
        name=name,
        item_code=item_code,
        planning_code=planning_code,
        planning_month_from=(None if planning_code else planning_month_from),
        planning_month_to=(None if planning_code else planning_month_to),
        with_detail=with_detail,
    )


@router.get(
    '/{tag_id}',
    response_model=GetTagResponse,
    summary="タグ詳細取得",
)
async def get_tag(
    use_case: Annotated[GetTag, Depends(get_get_tag_use_case)],
    tag_id: int = Path(..., description="タグID"),
    planning_code: PlanningCode | None = Query(
        None,
        alias="planningCode",
        description="企画回（YYYYMMNN）",
        examples=["20250910"],
    ),
) -> GetTagResponse:
    tag = await use_case.execute(tag_id=tag_id, planning_code=planning_code)
    return GetTagResponse.model_validate(tag)


@router.post(
    '',
    response_model=PostTagResponse,
    status_code=status.HTTP_201_CREATED,
    summary="タグ作成",
)
async def create_tag(
    user: Annotated[AuthUser, Depends(get_current_user)],
    use_case: Annotated[CreateTag, Depends(get_create_tag_use_case)],
    data: PostTagRequest,
) -> PostTagResponse:
    tag = await use_case.execute(data)
    # return tag
    return PostTagResponse.model_validate(tag)


@router.put('/{tag_id}', response_model=PutTagResponse)
async def update_tag(
    user: Annotated[AuthUser, Depends(get_current_user)],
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
    user: Annotated[AuthUser, Depends(get_current_user)],
    use_case: Annotated[DeleteTag, Depends(get_delete_tag_use_case)],
    tag_id: int = Path(..., description="タグID"),
) -> None:
    await use_case.execute(tag_id=tag_id)
    # 204 No Content なので何も返さない
    return None

router.include_router(
    items_router, prefix='/{tag_id}'
)
