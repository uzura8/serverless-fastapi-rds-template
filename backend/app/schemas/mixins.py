# app/schemas/mixins.py
from pydantic import BaseModel, Field
from app.schemas.common.item import ItemCode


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


class HasItemCodes(BaseModel):
    """
    itemCodes を持つリクエスト/DTO向けの共通Mixin。

    - item_codes: ItemCode の配列（ItemCode 型で 8桁数字などの検証は済んでいる前提）
    - to_item_codes(): 追加/削除などの処理対象コード配列へ正規化する
    """
    item_codes: list[ItemCode]

    def to_item_codes(self, *, unique: bool = True) -> list[ItemCode]:
        """
        item_codes を処理用の配列に正規化して返す。

        Args:
            unique: True の場合、重複する itemCode を除去する（順序は維持）。
                    False の場合、入力順のまま返す。

        Returns:
            正規化済みの itemCode 配列（ItemCode 型）。
        """
        codes = self.item_codes  # ItemCode制約があるなら空排除は基本不要

        if not unique:
            return codes

        # 順序維持で重複排除
        seen: set[str] = set()
        uniq: list[ItemCode] = []
        for c in codes:
            if c in seen:
                continue
            seen.add(c)
            uniq.append(c)
        return uniq
