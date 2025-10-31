from fastapi import Depends
from app.db.session import get_session
from app.models import CatalogContentModel
from app.schemas.catalog_content import CatalogContentSchema
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class CatalogContentRepository(BaseRepository[CatalogContentModel, CatalogContentSchema]):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(CatalogContentModel, session)

    def get_one_by_name(
        self, planning_catalog_id: int, name: str
    ) -> CatalogContentModel | None:
        """
        planning_catalog_id と name に対応する CatalogContentModel を取得する。
        存在しなければ None を返す。
        """
        return self.session.scalar(
            select(CatalogContentModel).where(
                CatalogContentModel.planning_catalog_id == planning_catalog_id,
                CatalogContentModel.name == name
            )
        )
