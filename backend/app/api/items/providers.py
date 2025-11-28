# app/api/items/providers.py

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories.item import ItemRepository
from .use_case import ListItems


def get_item_repository(
    session: AsyncSession = Depends(get_session),
) -> ItemRepository:
    return ItemRepository(session)


def get_list_item_use_case(
    session: AsyncSession = Depends(get_session),
    repo: ItemRepository = Depends(
        get_item_repository),
) -> ListItems:
    return ListItems(session, repo)
