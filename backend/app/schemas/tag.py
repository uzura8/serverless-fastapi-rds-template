from typing import Literal, Optional
from pydantic import Field, model_validator
from .base import BaseSchema

SortKey = Literal["name", "id", "planningCodeFrom"]

PLANNING_CODE_PATTERN = r"^20\d{2}(0[1-9]|1[0-2])[1-5]0$"  # 例: 20250940


class TagBaseSchema(BaseSchema):
    name: str = Field(
        description="タグ名",
        max_length=50,
        json_schema_extra={'example': 'おすすめ'}
    )
    planning_code_from: Optional[str] = Field(
        default=None,
        alias="planningCodeFrom",
        description="開始企画回（例: 20250940 = 2025年9月4週目）",
        min_length=8,
        max_length=8,
        pattern=PLANNING_CODE_PATTERN,
        json_schema_extra={'example': '20250940'}
    )
    planning_code_to: Optional[str] = Field(
        default=None,
        alias="planningCodeTo",
        description="終了企画回（例: 20250950 = 2025年9月5週目）",
        min_length=8,
        max_length=8,
        pattern=PLANNING_CODE_PATTERN,
        json_schema_extra={'example': '20250950'}
    )
    show_in_category_menu: bool = Field(
        default=False,
        alias="showInCategoryMenu",
        description="カテゴリメニューに表示するか",
        json_schema_extra={"example": True},
    )
    item_count: int | None = Field(
        default=None,
        alias="itemCount",
        description="このタグに紐づく item_tag の件数",
        examples=[12],
    )

    @model_validator(mode="after")
    def validate_planning_code_range(self):
        # どちらか片方の登録を許容
        if self.planning_code_from and self.planning_code_to:
            # 固定8桁の数字文字列なので、文字列比較で大小が保証される
            if self.planning_code_from > self.planning_code_to:
                raise ValueError("planningCodeFrom must be <= planningCodeTo")
        return self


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
