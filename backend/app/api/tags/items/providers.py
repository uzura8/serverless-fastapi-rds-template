# app/api/tags/providers.py
from __future__ import annotations

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories import ItemTagRepository, ItemRepository, TagRepository
from .use_case import CreateItemTag
from .use_case import (
    ListTagItems,
    DeleteItemTag,
    CreateItemTagsBatch,
    DeleteItemTagsBatch,
)
from ..providers import get_tag_repository


def get_item_tag_repository(
    session: AsyncSession = Depends(get_session),
) -> ItemTagRepository:
    return ItemTagRepository(session)


def get_item_repository(
    session: AsyncSession = Depends(get_session),
) -> ItemRepository:
    return ItemRepository(session)


def get_list_tag_items_use_case(
    session: AsyncSession = Depends(get_session),
    repo: ItemTagRepository = Depends(get_item_tag_repository),
    tag_repo: TagRepository = Depends(get_tag_repository),
) -> ListTagItems:
    """GET /tags/{tagId}/items 用"""
    return ListTagItems(session=session, repo=repo, tag_repo=tag_repo)


def get_create_item_tag_use_case(
    session: AsyncSession = Depends(get_session),
    repo: ItemTagRepository = Depends(get_item_tag_repository),
    tag_repo: TagRepository = Depends(get_tag_repository),
) -> CreateItemTag:
    """POST /tags/{tag_id}/items 用"""
    return CreateItemTag(session=session, repo=repo, tag_repo=tag_repo)


def get_delete_item_tag_use_case(
    session: AsyncSession = Depends(get_session),
    repo: ItemTagRepository = Depends(get_item_tag_repository),
    tag_repo: TagRepository = Depends(get_tag_repository),
) -> DeleteItemTag:
    """DELETE /tags/{tag_id}/items/{itemCode} 用"""
    return DeleteItemTag(session=session, repo=repo, tag_repo=tag_repo)


def get_create_item_tags_batch_use_case(
    session: AsyncSession = Depends(get_session),
    repo: ItemTagRepository = Depends(get_item_tag_repository),
    tag_repo: TagRepository = Depends(get_tag_repository),
    item_repo: ItemRepository = Depends(get_item_repository),
) -> CreateItemTagsBatch:
    """POST /tags/{tag_id}/items/batch 用"""
    return CreateItemTagsBatch(
        session=session,
        repo=repo,
        tag_repo=tag_repo,
        item_repo=item_repo,
    )


def get_delete_item_tags_batch_use_case(
    session: AsyncSession = Depends(get_session),
    repo: ItemTagRepository = Depends(get_item_tag_repository),
    tag_repo: TagRepository = Depends(get_tag_repository),
) -> DeleteItemTagsBatch:
    """POST /tags/{tag_id}/items/batch-delete 用"""
    return DeleteItemTagsBatch(session=session, repo=repo, tag_repo=tag_repo)
