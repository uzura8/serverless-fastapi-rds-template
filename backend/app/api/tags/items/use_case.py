from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_session
# from app.core.errors import NotFound
from app.schemas.item_tag import ItemTagSchema, AttachItemToTagRequest
from app.repositories import ItemTagRepository


class CreateItemTag:
    def __init__(
        self,
        session: AsyncSession = Depends(get_session),
        repo: ItemTagRepository = Depends(ItemTagRepository)
    ) -> None:
        self.session = session
        self.repo = repo

    async def execute(self, tag_id: int, data: AttachItemToTagRequest) -> ItemTagSchema:
        item_code = data.item_code
        return await self.repo.create_one(item_code, tag_id)
