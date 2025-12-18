# app/schemas/common/item.py
from typing import Annotated
from pydantic import StringConstraints

ItemCode = Annotated[
    str,
    StringConstraints(
        min_length=8,
        max_length=8,
        pattern=r"^\d{8}$"
    ),
]
