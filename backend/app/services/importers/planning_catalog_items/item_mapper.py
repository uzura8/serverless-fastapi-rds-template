from app.schemas.payloads.item import ItemUpsertPayload
from .schema import PlanningCatalogItemRecordSchema


def to_item_upsert_payload_from_record(
    rec: PlanningCatalogItemRecordSchema,
) -> dict[str, any]:
    """
    PlanningCatalogItemSchema → Item 用の payload dict に変換
    """
    base = rec.model_dump(exclude_none=True)
    payload: ItemUpsertPayload = {
        "code": base["item_code"],
        "label_for_printing": base.get("label_for_printing"),
        "last_planning_code": base.get("planning_code"),
        "last_catalog_code": base.get("catalog_code"),
        "last_catalog_item_code": base.get("catalog_item_code"),
        "last_price_inc_tax": int(base.get("price_inc_tax", 0) or 0),
    }

    # if require_codes and (payload["last_planning_code"] is None or payload["last_catalog_code"] is None):
    #     raise ValueError("planning_code / catalog_code が不足")

    return payload
