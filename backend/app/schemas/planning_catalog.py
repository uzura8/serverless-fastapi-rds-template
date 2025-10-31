from pydantic import Field
from .base import BaseSchema


class PlanningCatalogBaseSchema(BaseSchema):
    planning_code: str = Field(
        description="企画回コード",
        length=8,
        json_schema_extra={'example': '20250450'}
    )
    catalog_code: str = Field(
        description="カタログコード",
        length=3,
        json_schema_extra={'example': '003'}
    )


class PlanningCatalogSchema(PlanningCatalogBaseSchema):
    id: int
