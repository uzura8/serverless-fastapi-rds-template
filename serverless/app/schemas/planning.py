from pydantic import Field
from .base import BaseSchema


class PlanningSchema(BaseSchema):
    code: str = Field(
        description="企画回コード",
        length=8,
        json_schema_extra={'example': '20250540'}
    )
    label: str = Field(
        description="企画回名",
        length=9,
        json_schema_extra={'example': '2025年5月4回'}
    )
    label_short: str = Field(
        description="企画回名（短縮）",
        length=4,
        json_schema_extra={'example': '5月4回'}
    )
