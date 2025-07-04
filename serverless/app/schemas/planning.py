from .base import BaseSchema


class PlanningSchema(BaseSchema):
    code: str
    label: str
    label_short: str
