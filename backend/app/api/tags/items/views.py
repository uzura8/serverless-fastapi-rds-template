# app/api/tags/items/views.py
from typing import Annotated
from fastapi import APIRouter, Depends, Path, status
from app.routes import LoggingRoute
from .schemas import (
    ItemTagSchema,
    PostItemTagRequest,
    PostItemTagResponse,
    PostItemTagsBatchRequest,
    PostItemTagsBatchResponse,
    PostItemTagsBatchDeleteRequest,
    PostItemTagsBatchDeleteResponse,
)
from .use_case import (
    CreateItemTag,
    DeleteItemTag,
    CreateItemTagsBatch,
    DeleteItemTagsBatch,
)
from .providers import (
    get_create_item_tag_use_case,
    get_delete_item_tag_use_case,
    get_create_item_tags_batch_use_case,
    get_delete_item_tags_batch_use_case,
)

router = APIRouter(
    prefix='/items', route_class=LoggingRoute
)

ITEM_CODE_PATTERN = r"^\d{8}$"


@router.post(
    "",
    response_model=PostItemTagResponse,
    status_code=status.HTTP_201_CREATED,
    summary="タグ・商品紐付け作成（1件）",
)
async def create_item_tag(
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
    use_case: Annotated[DeleteItemTag, Depends(get_delete_item_tag_use_case)],
    tag_id: int,
    itemCode: str = Path(..., description="商品コード（8桁数字）",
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
