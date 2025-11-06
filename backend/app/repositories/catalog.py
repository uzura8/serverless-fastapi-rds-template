from typing import Any
from app.models import CatalogModel
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class CatalogRepository(BaseRepository[CatalogModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(CatalogModel, session)

    async def get_or_create(self, code: str) -> CatalogModel:
        code = str(code).strip()
        catalog = await self.session.get(CatalogModel, code)
        if catalog is not None:
            return catalog

        payload: dict[str, Any] = {
            "code": code,
            "label": f"未登録カタログ_{code}",
        }
        catalog = await self._safe_insert_new(payload)
        if catalog is not None:
            return catalog

        # 競合後は再取得
        catalog = await self.session.get(CatalogModel, code)
        if catalog is None:
            raise RuntimeError("race insert failed unexpectedly")
        return catalog
