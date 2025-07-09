from app.schemas.base import BaseSchema
from app.schemas.planning_catalog_page_item_join import PCPageItemJoinPCItemSchema


class GetPCPageItemsResponse(BaseSchema):
    items: list[PCPageItemJoinPCItemSchema]
    total: int
    page: int
    size: int
    total_pages: int
