from typing import Any
from app.models import CatalogModel
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class CatalogRepository(BaseRepository[CatalogModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(CatalogModel, session)

    async def get_or_create(
        self, code: str, *, flush_on_create: bool = False
    ) -> CatalogModel:
        code = str(code).strip()
        catalog = await self.session.get(CatalogModel, code)
        if catalog is not None:
            return catalog

        catalog = CatalogModel(
            code=code,
            label=f"未登録カタログ_{code}",
        )
        self.session.add(catalog)
        if flush_on_create:
            await self.session.flush([catalog])  # PK確定

        return catalog
