# app/schemas/common/planning.py
from typing import Annotated
from pydantic import StringConstraints, Field


PlanningCode = Annotated[
    str,
    StringConstraints(
        pattern=r"^20\d{2}(0[1-9]|1[0-2])(10|20|30|40|50)$",
    ),
    Field(
        alias="planningCode",
        description="企画回（YYYYMMNN、NNは10〜50）",
        examples=["20250910"],
    ),
]
