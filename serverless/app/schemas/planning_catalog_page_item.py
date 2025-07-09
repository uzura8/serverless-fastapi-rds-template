from pydantic import Field
from .base import BaseSchema


class PlanningCatalogPageItemBaseSchema(BaseSchema):
    slot_size: str | None = Field(
        default=None,
        description="使用コマ数（形式：'<幅>@<高さ>'、整数または小数）",
        pattern=r'^\d+(\.\d+)?@\d+(\.\d+)?$',
        json_schema_extra={
            'examples': [
                "0.25@1", "1@2", "1.75@2.5",
                "1.25@1.75", "2@1", "3@1.25"
            ]
        }
    )
    slot_area: float | None = Field(
        default=None,
        description="使用面積（平方メートル）",
        ge=0,
        json_schema_extra={'example': 0.5}
    )
    pos_x: float | None = Field(
        default=None,
        description="掲載位置 X軸（コマ数）",
        ge=0,
        json_schema_extra={'example': 1.5}
    )
    pos_y: float | None = Field(
        default=None,
        description="掲載位置 Y軸（コマ数）",
        ge=0,
        json_schema_extra={'example': 2.0}
    )


class PlanningCatalogPageItemSchema(PlanningCatalogPageItemBaseSchema):
    planning_catalog_page_id: int = Field(
        description="企画カタログページID",
        ge=1,
        json_schema_extra={'example': 1}
    )
    planning_catalog_item_id: int = Field(
        description="企画カタログ商品ID",
        ge=1,
        json_schema_extra={'example': 1}
    )
