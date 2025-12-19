from sqlalchemy.ext.asyncio import AsyncSession
from app.repositories import CatalogRepository
from app.models import CatalogModel


class ListCatalogs:
    def __init__(
        self,
        session: AsyncSession,
        repo: CatalogRepository,
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, order: str) -> list[CatalogModel]:
        return await self.repo.get_all(order_by=[("code", order)])
