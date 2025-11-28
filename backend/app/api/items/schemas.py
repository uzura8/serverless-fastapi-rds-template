from app.schemas.base import BaseSchema
from app.schemas.item import ItemSchema


class GetItemsResponse(BaseSchema):
    items: list[ItemSchema]
    total: int
    page: int
    size: int
    total_pages: int
