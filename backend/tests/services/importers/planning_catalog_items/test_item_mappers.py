# import pytest
from app.services.importers.planning_catalog_items.item_mapper import to_item_upsert_payload_from_record


class DummySchema:
    """
    model_dump(exclude_none=True) だけを提供するスタブ。
    dict に None 値があれば除外します。
    """

    def __init__(self, data: dict):
        self._data = data

    def model_dump(self, exclude_none: bool = True) -> dict:
        if exclude_none:
            return {k: v for k, v in self._data.items() if v is not None}
        return dict(self._data)


def test_basic_mapping():
    src = {
        "item_code": "00001234",          # 8桁ゼロ埋め数値
        "planning_code": "20250110",
        "catalog_code": "2",
        "price_inc_tax": 500,
        "extra_field": "XYZ",
        "nullable_field": None
    }
    payload = to_item_upsert_payload_from_record(DummySchema(src))

    # キー名の置き換えが正しいこと
    assert payload["code"] == "00001234"
    assert payload["last_planning_code"] == "20250110"
    assert payload["last_catalog_code"] == "2"
    assert payload["last_price_inc_tax"] == 500

    # None のフィールドは exclude_none=True により除外される
    assert "nullable_field" not in payload

    # 元のキーは消えている
    for removed in ("item_code", "planning_code", "catalog_code", "price_inc_tax"):
        assert removed not in payload


def test_default_price_when_missing():
    # price_inc_tax が無い場合は pop(..., 0) でデフォルト 0
    src = {
        "item_code": "00005678",
        "planning_code": "20251230",
        "catalog_code": "5",
        # price_inc_tax をあえて指定しない
    }
    payload = to_item_upsert_payload_from_record(DummySchema(src))
    assert payload["last_price_inc_tax"] == 0


def test_price_none_also_defaults_to_zero():
    # price_inc_tax=None でも同様に 0
    src = {
        "item_code": "00009999",
        "planning_code": "20251230",
        "catalog_code": "5",
        "price_inc_tax": None
    }
    payload = to_item_upsert_payload_from_record(DummySchema(src))
    assert payload["last_price_inc_tax"] == 0

    # None は除外
    assert "nullable_field" not in payload
    # 元のキーは消えている
    for removed in ("item_code", "planning_code", "catalog_code", "price_inc_tax"):
        assert removed not in payload
