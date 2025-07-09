from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
# from app.exceptions import NotFound
# from app.schemas.planning_catalog_page_item_join import PCPageItemJoinPCItemSchema
from app.repositories import PlanningCatalogPageItemRepository as PCPageItemRepository


class ListPlanningCatalogPageItems:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: PCPageItemRepository = Depends(PCPageItemRepository),
    ) -> None:
        self.session = session
        self.repo = repo

    def execute(self, min_slot_area: float = 0.0):
        """
        min_slot_area が 0.0 より大きい場合は WHERE 節を追加した select 文を返す
        """
        return self.repo.build_list_query(min_slot_area=min_slot_area)

    # async def execute(
    #     self,
    #     offset: int,
    #     limit: int,
    #     min_slot_area: float = 0.0,
    # ) -> list[PCPageItemJoinPCItemSchema]:
    #     return await self.repo.list_items(offset=offset, limit=limit, min_slot_area=min_slot_area)
