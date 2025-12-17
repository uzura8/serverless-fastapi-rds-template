from app.routes import LoggingRoute
from typing import Annotated
from fastapi import APIRouter, Depends, status
from .schemas import PostItemTagRequest, PostItemTagResponse
from .use_case import (
    CreateItemTag,
)
from .providers import (
    get_create_item_tag_use_case,
)

router = APIRouter(
    prefix='/items', route_class=LoggingRoute
)


@router.post(
    '',
    response_model=PostItemTagResponse,
    status_code=status.HTTP_201_CREATED,
    summary="タグ・商品紐付け作成",
)
async def create_item_tag(
    tag_id: int,
    data: PostItemTagRequest,
    use_case: Annotated[CreateItemTag, Depends(get_create_item_tag_use_case)],
) -> PostItemTagResponse:
    """
    POST /tags/{tag_id}/items
    """
    item = await use_case.execute(tag_id=tag_id, data=data)
    return item
