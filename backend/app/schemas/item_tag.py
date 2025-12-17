# app/schemas/item_tag.py
from app.schemas.base import BaseSchema
from app.schemas.mixins import item_code_field, seq_id_field


class ItemTagBaseSchema(BaseSchema):
    """item_tag テーブル1行分の共通形"""
    item_code: str = item_code_field()

    tag_id: int = seq_id_field(
        alias="tagId",
        description="タグID",
    )


class ItemTagSchema(ItemTagBaseSchema):
    """レスポンス共通形（必要なら created_at などを足す）"""
    pass


class AttachItemToTagRequest(BaseSchema):
    """
    POST /tags/{tag_id}/items の body
    """
    item_code: str = item_code_field()


class AttachTagToItemRequest(BaseSchema):
    """
    POST /items/{item_code}/tags の body
    """
    tag_id: int = seq_id_field(
        alias="tagId",
        description="タグID",
    )
