from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.catalog import CatalogSchema
from app.repositories import CatalogRepository


class ListCatalogs:
    def __init__(
        self,
        session: AsyncSession,
        repo: CatalogRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, order: str) -> list[CatalogSchema]:
        return await self.repo.get_all(order_by=[("code", order)])
