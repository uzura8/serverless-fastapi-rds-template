# app/schemas/common/item.py
from typing import Annotated
from pydantic import StringConstraints, Field

ItemCode = Annotated[
    str,
    StringConstraints(
        min_length=8,
        max_length=8,
        pattern=r"^\d{8}$"
    ),
    Field(
        alias="itemCode",
        description="商品コード",
        examples=["12345678"],  # ← 8桁に合わせる（元の '123456' は制約と矛盾してる）
    ),
]
