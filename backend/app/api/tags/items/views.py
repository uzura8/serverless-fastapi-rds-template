# app/api/tags/items/views.py
from typing import Annotated
from fastapi import APIRouter, Depends, Path, status
from app.api.deps.auth import get_current_user
from app.core.auth.models import AuthUser
from app.core.pagination.page_token import encode_page_token, decode_page_token
from app.routes import LoggingRoute
from app.schemas.common.item import ItemCode
from app.schemas.common.query import with_detail_flag_dep
from app.schemas.item import ItemSchema
from app.schemas.tag import TagSchema
from .schemas import (
    ItemTagSchema,
    GetTagItemsQuery,
    GetTagItemsResponse,
    PostItemTagRequest,
    PostItemTagResponse,
    PostItemTagsBatchRequest,
    PostItemTagsBatchResponse,
    PostItemTagsBatchDeleteRequest,
    PostItemTagsBatchDeleteResponse,
    GetTagItemsMeta,
)
from .use_case import (
    ListTagItems,
    CreateItemTag,
    DeleteItemTag,
    CreateItemTagsBatch,
    DeleteItemTagsBatch,
)
from .providers import (
    get_list_tag_items_use_case,
    get_create_item_tag_use_case,
    get_delete_item_tag_use_case,
    get_create_item_tags_batch_use_case,
    get_delete_item_tags_batch_use_case,
)

router = APIRouter(
    prefix='/items', route_class=LoggingRoute
)

ITEM_CODE_PATTERN = r"^\d{8}$"


@router.get(
    "",
    response_model=GetTagItemsResponse,
    status_code=status.HTTP_200_OK,
    response_model_exclude_none=True,  # None の項目は返さない
    summary="タグごと商品一覧",
)
async def list_tag_items(
    use_case: Annotated[ListTagItems, Depends(
        get_list_tag_items_use_case)] = None,
    tag_id: int = Path(..., description="タグID"),
    query: Annotated[GetTagItemsQuery, Depends()] = None,
    with_detail: bool = with_detail_flag_dep(
        description="1 のとき親情報を meta に含める",
    ),
) -> GetTagItemsResponse:
    cursor_id = decode_page_token(
        query.page_token) if query.page_token else None
    tag, models, next_id = await use_case.execute(
        tag_id=tag_id,
        count=query.count,
        order=query.order,
        cursor_id=cursor_id,
        planning_code=query.planning_code,
    )

    return GetTagItemsResponse(
        items=[ItemSchema.model_validate(m) for m in models],
        pageToken=(encode_page_token(next_id) if next_id else None),
        meta=GetTagItemsMeta(
            tag=(TagSchema.model_validate(tag) if with_detail else None)
        ),
    )


@router.post(
    "",
    response_model=PostItemTagResponse,
    status_code=status.HTTP_201_CREATED,
    summary="タグ・商品紐付け作成（1件）",
)
async def create_item_tag(
    user: Annotated[AuthUser, Depends(get_current_user)],
    tag_id: int,
    data: PostItemTagRequest,
    use_case: Annotated[CreateItemTag, Depends(get_create_item_tag_use_case)],
) -> PostItemTagResponse:
    """
    POST /tags/{tag_id}/items
    """
    obj = await use_case.execute(tag_id=tag_id, data=data)
    return PostItemTagResponse.model_validate(obj)


@router.delete(
    "/{itemCode}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="タグ・商品紐付け削除（1件）",
)
async def delete_item_tag(
    user: Annotated[AuthUser, Depends(get_current_user)],
    use_case: Annotated[DeleteItemTag, Depends(get_delete_item_tag_use_case)],
    tag_id: int,
    itemCode: ItemCode = Path(..., description="商品コード（8桁数字）",
                              pattern=ITEM_CODE_PATTERN),
) -> None:
    """
    DELETE /tags/{tag_id}/items/{itemCode}
    """
    await use_case.execute(tag_id=tag_id, item_code=itemCode)
    # 204 No Content なので何も返さない
    return None


@router.post(
    "/batch",
    response_model=PostItemTagsBatchResponse,
    status_code=status.HTTP_201_CREATED,
    summary="タグ・商品紐付け作成（複数）",
)
async def create_item_tags_batch(
    user: Annotated[AuthUser, Depends(get_current_user)],
    use_case: Annotated[CreateItemTagsBatch, Depends(get_create_item_tags_batch_use_case)],
    tag_id: int,
    data: PostItemTagsBatchRequest,
) -> PostItemTagsBatchResponse:
    """
    POST /tags/{tag_id}/items/batch
    """
    created, skipped = await use_case.execute(tag_id=tag_id, data=data)
    return PostItemTagsBatchResponse(
        items=[ItemTagSchema.model_validate(x) for x in created],
        skipped_item_codes=skipped,
    )


@router.post(
    "/batch-delete",
    response_model=PostItemTagsBatchDeleteResponse,
    status_code=status.HTTP_200_OK,
    summary="タグ・商品紐付け削除（複数）",
)
async def delete_item_tags_batch(
    user: Annotated[AuthUser, Depends(get_current_user)],
    tag_id: int,
    data: PostItemTagsBatchDeleteRequest,
    use_case: Annotated[DeleteItemTagsBatch, Depends(get_delete_item_tags_batch_use_case)],
) -> PostItemTagsBatchDeleteResponse:
    """
    POST /tags/{tag_id}/items/batch-delete
    """
    deleted, skipped = await use_case.execute(tag_id=tag_id, data=data)
    return PostItemTagsBatchDeleteResponse(
        deleted_item_codes=deleted,
        skipped_item_codes=skipped,
    )
