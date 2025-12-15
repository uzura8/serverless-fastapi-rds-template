from typing import Literal
from pydantic import Field
from .base import BaseSchema

SortKey = Literal["name", "id"]


class TagBaseSchema(BaseSchema):
    name: str = Field(
        description="タグ名",
        max_length=50,
        json_schema_extra={'example': 'おすすめ'}
    )


class TagSchema(TagBaseSchema):
    id: int = Field(
        description="タグID",
        ge=1,
        json_schema_extra={'example': 1}
    )


class TagCreateSchema(TagBaseSchema):
    pass


class TagUpdateSchema(TagBaseSchema):
    pass
