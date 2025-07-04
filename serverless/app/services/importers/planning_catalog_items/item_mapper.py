from app.schemas.planning_catalog_item import PlanningCatalogItemSchema


def map_from_planning_catalog_item(
    rec: PlanningCatalogItemSchema
) -> dict[str, any]:
    """
    PlanningCatalogItemSchema → Item 用の payload dict に変換
    """
    payload = rec.model_dump(exclude_none=True)
    payload["code"] = payload.pop("item_code")
    payload["last_planning_code"] = payload.pop("planning_code")
    payload["last_planning_catalog_code"] = payload.pop("catalog_code")
    payload["last_price_inc_tax"] = payload.pop("price_inc_tax", 0)
    return payload
