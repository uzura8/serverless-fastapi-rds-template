from .base import BaseSchema


class CatalogContentBaseSchema(BaseSchema):
    name: str
    planning_catalog_id: int


class CatalogContentSchema(CatalogContentBaseSchema):
    id: int
