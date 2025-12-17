# app/schemas/mixins.py
from pydantic import Field


def seq_id_field(**extra):
    """
    連番 ID 用 Field 共通定義
    """
    description = extra.pop("description", "ID")
    json_schema_extra = extra.pop("json_schema_extra", {"example": 1})

    return Field(
        ge=1,
        description=description,
        json_schema_extra=json_schema_extra,
        **extra,
    )


def item_code_field(**extra):
    """商品コード(8桁数字)用の Field 定義を共通化"""

    # 呼び出し側が alias / description を指定していたらそれを使う
    alias = extra.pop("alias", "itemCode")
    description = extra.pop("description", "商品コード")
    json_schema_extra = extra.pop(
        "json_schema_extra",
        {"example": "01234567"},
    )

    return Field(
        alias=alias,
        description=description,
        min_length=8,
        max_length=8,
        pattern=r"^\d{8}$",
        json_schema_extra=json_schema_extra,
        **extra,
    )
