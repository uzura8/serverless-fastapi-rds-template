from .base import BaseSchema


class PlanningCatalogPageBaseSchema(BaseSchema):
    planning_code: str
    page_number: int


class PlanningCatalogPageSchema(PlanningCatalogPageBaseSchema):
    id: int
    planning_catalog_id: int
