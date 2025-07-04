from fastapi import Depends
from app.db.session import get_session
from app.models import CatalogModel
from app.schemas.catalog import CatalogSchema
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class CatalogRepository(BaseRepository[CatalogModel, CatalogSchema]):
    def __init__(self, session: AsyncSession = Depends(get_session)):
        super().__init__(CatalogModel, session)

    async def get_or_create(self, code: str) -> CatalogModel:
        """
        code に対応する CatalogModel を取得し、
        存在しなければ自動登録します。
        """
        catalog = await self.session.get(CatalogModel, code)
        if catalog is None:
            catalog = CatalogModel(code=code, label=f"未登録カタログ_{code}")
            self.session.add(catalog)
        return catalog
