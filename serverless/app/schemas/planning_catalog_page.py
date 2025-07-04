from .base import BaseSchema


class PlanningCatalogPageBaseSchema(BaseSchema):
    planning_code: str
    planning_catalog_id: int
    page_number: int


class PlanningCatalogPageSchema(PlanningCatalogPageBaseSchema):
    id: int
