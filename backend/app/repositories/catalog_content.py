from app.models import CatalogContentModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .base import BaseRepository


class CatalogContentRepository(BaseRepository[CatalogContentModel]):
    def __init__(self, session: AsyncSession):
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

    async def get_or_create(
        self,
        planning_catalog_id: int,
        name: str,
        *,
        flush_on_create: bool = False
    ) -> CatalogContentModel:
        """
        planning_catalog_id と name に対応する CatalogContentModel を取得し、
        存在しなければ自動登録する
        """
        stmt = select(CatalogContentModel).where(
            CatalogContentModel.planning_catalog_id == planning_catalog_id,
            CatalogContentModel.name == name,
        )
        res = await self.session.execute(stmt)
        cc = res.scalars().first()
        if cc is not None:
            return cc

        cc = CatalogContentModel(
            planning_catalog_id=planning_catalog_id,
            name=name,
        )
        self.session.add(cc)
        if flush_on_create:
            await self.session.flush([cc])  # PK確定

        return cc
