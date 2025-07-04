from .base import BaseSchema


class PlanningCatalogBaseSchema(BaseSchema):
    planning_code: str
    catalog_code: str


class PlanningCatalogSchema(PlanningCatalogBaseSchema):
    id: int
    planning_code: str
    catalog_code: str
