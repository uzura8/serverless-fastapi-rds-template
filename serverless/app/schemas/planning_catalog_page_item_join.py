from .planning_catalog import PlanningCatalogBaseSchema
from .planning_catalog_page import PlanningCatalogPageBaseSchema
from .planning_catalog_item import PlanningCatalogItemBaseSchema
from .planning_catalog_page_item import PlanningCatalogPageItemBaseSchema


class PCPageItemJoinPCItemSchema(
    PlanningCatalogPageItemBaseSchema,
    PlanningCatalogItemBaseSchema,
    PlanningCatalogPageBaseSchema,
    PlanningCatalogBaseSchema,
):
    pass
