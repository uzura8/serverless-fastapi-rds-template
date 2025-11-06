# app/api/catalog_items/providers.py
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.repositories.planning_catalog_page_item import (
    PlanningCatalogPageItemRepository,
)
from .use_case import ListPlanningCatalogPageItems


def get_pc_page_item_repository(
    session: AsyncSession = Depends(get_session),
) -> PlanningCatalogPageItemRepository:
    return PlanningCatalogPageItemRepository(session)


def get_list_pcpi_use_case(
    session: AsyncSession = Depends(get_session),
    repo: PlanningCatalogPageItemRepository = Depends(
        get_pc_page_item_repository),
) -> ListPlanningCatalogPageItems:
    return ListPlanningCatalogPageItems(session, repo)
