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
        "price_inc_tax": int(base.get("price_inc_tax", 0) or 0),
    }
    if base.get("price_ex_tax") is not None:
        payload["price_ex_tax"] = int(base.get("price_ex_tax", 0) or 0)
    if base.get("lead") is not None:
        payload["lead"] = base.get("lead")
    if base.get("image_code") is not None:
        payload["image_code"] = base.get("image_code")
    if base.get("deliv_temp_type") is not None:
        payload["deliv_temp_type"] = str(base.get("deliv_temp_type"))

    # if require_codes and (payload["last_planning_code"] is None or payload["last_catalog_code"] is None):
    #     raise ValueError("planning_code / catalog_code が不足")

    return payload
