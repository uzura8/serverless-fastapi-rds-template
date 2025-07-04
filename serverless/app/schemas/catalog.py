from .base import BaseSchema


class CatalogSchema(BaseSchema):
    code: str
    label: str
