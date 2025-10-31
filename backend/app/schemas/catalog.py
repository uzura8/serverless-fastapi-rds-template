from pydantic import Field
from .base import BaseSchema


class CatalogSchema(BaseSchema):
    code: str = Field(
        description="カタログコード",
        length=3,
        json_schema_extra={'example': '003'}
    )
    label: str = Field(
        description="カタログ名",
        length=128,
        json_schema_extra={'example': 'コトコト'}
    )
