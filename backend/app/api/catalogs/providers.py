# app/api/caatalogs/providers.py
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories import CatalogRepository
from .use_case import ListCatalogs


def get_catalog_repository(
    session: AsyncSession = Depends(get_session),
) -> CatalogRepository:
    return CatalogRepository(session)


def get_list_catalog_use_case(
    session: AsyncSession = Depends(get_session),
    repo: CatalogRepository = Depends(
        get_catalog_repository),
) -> ListCatalogs:
    return ListCatalogs(session, repo)
