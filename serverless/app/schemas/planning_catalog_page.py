from pydantic import Field
from .base import BaseSchema


class PlanningCatalogPageBaseSchema(BaseSchema):
    planning_catalog_id: int = Field(
        description="企画カタログID",
        ge=1,
        json_schema_extra={'example': 1}
    )
    planning_code: str = Field(
        description="企画回コード",
        length=3,
        json_schema_extra={'example': '20250450'}
    )
    page_number: int = Field(
        description="ページ番号",
        ge=1,
        json_schema_extra={'example': 1}
    )


class PlanningCatalogPageSchema(PlanningCatalogPageBaseSchema):
    id: int
