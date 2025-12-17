# app/api/tags/providers.py

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories.item_tag import ItemTagRepository
from .use_case import CreateItemTag


def get_item_tag_repository(
    session: AsyncSession = Depends(get_session),
) -> ItemTagRepository:
    return ItemTagRepository(session)


def get_create_item_tag_use_case(
    session: AsyncSession = Depends(get_session),
    repo: ItemTagRepository = Depends(get_item_tag_repository),
) -> CreateItemTag:
    """POST /items 用 use case provider"""
    return CreateItemTag(session, repo)
