from pydantic import Field
# from .base import BaseSchema
from .item import ItemBaseSchema


class PlanningCatalogItemBaseSchema(ItemBaseSchema):
    planning_catalog_item_id: int = Field(
        description="企画カタログ商品ID",
        ge=1,
        json_schema_extra={'example': 1}
    )
    planning_catalog_id: int = Field(
        description="企画カタログID",
        ge=1,
        json_schema_extra={'example': 1}
    )
    catalog_item_code: str = Field(
        description="注文番号",
        length=6,
        json_schema_extra={'example': '123456'}
    )
    item_code: str = Field(
        description="商品コード",
        length=8,
        json_schema_extra={'example': '12345678'}
    )
    price_inc_tax: int | None = Field(
        default=None,
        description="組合員供給価格",
        ge=0,
        json_schema_extra={'example': 2000}
    )
    price_ex_tax: int | None = Field(
        default=None,
        description="本体価格",
        ge=0,
        json_schema_extra={'example': 1852}
    )


class PlanningCatalogItemSchema(PlanningCatalogItemBaseSchema):
    id: int


class PlanningCatalogItemCreateSchema(PlanningCatalogItemSchema):
    pass
