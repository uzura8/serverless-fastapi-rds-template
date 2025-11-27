from typing import Literal
from pydantic import Field
from .planning_catalog import PlanningCatalogBaseSchema
from .planning_catalog_page import PlanningCatalogPageBaseSchema
from .planning_catalog_item import PlanningCatalogItemBaseSchema
from .planning_catalog_page_item import PlanningCatalogPageItemBaseSchema

SortKey = Literal["planning_code", "catalog_code", "item_code", "slot_area"]


class CatalogPageItemSchema(
    PlanningCatalogPageItemBaseSchema,
    PlanningCatalogItemBaseSchema,
    PlanningCatalogPageBaseSchema,
    PlanningCatalogBaseSchema,
):
    catalog_label: str = Field(
        description="カタログ名",
        length=128,
        json_schema_extra={'example': 'コトコト'}
    )
    planning_catalog_page_id: int = Field(
        description="企画カタログページID",
        ge=1,
        json_schema_extra={'example': 1}
    )
