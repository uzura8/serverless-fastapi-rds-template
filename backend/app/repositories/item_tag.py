from sqlalchemy.ext.asyncio import AsyncSession
from app.core.errors import AlreadyExists
from app.models import ItemTagModel
from .base import BaseRepository


class ItemTagRepository(BaseRepository[ItemTagModel]):
    def __init__(self, session: AsyncSession):
        super().__init__(ItemTagModel, session)

    async def create_one(self, item_code: str, tag_id: int) -> ItemTagModel:
        """
        Create a ItemTag record by tag_id.
        """
        pk = {
            "item_code": item_code,
            "tag_id": tag_id,
        }
        if await self.get_by_pk(pk):
            raise AlreadyExists("item_tag", details=pk)

        obj = await self.create(pk)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj
