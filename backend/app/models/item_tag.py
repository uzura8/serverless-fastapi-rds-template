from __future__ import annotations

from typing import TYPE_CHECKING
from sqlalchemy import (
    ForeignKey,
    UniqueConstraint,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.db.types import CHAR_BIN, BIGINT_UNSIGNED
from app.models.mixins.timestamps import CreatedAtMixin

if TYPE_CHECKING:
    from . import TagModel, ItemModel


class ItemTagModel(CreatedAtMixin, Base):
    """
    商品タグ中間テーブル
    """
    __tablename__ = "item_tag"
    __table_args__ = (
        UniqueConstraint(
            "tag_id",
            "item_code",
            name="item_tag_tag_id_item_code_uk",
        ),
        Index("item_tag_tag_id_id_idx", "tag_id", "id"),
        Index("item_tag_item_code_id_idx", "item_code", "id"),
    )

    id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),
        primary_key=True,
        autoincrement=True,
        comment="サロゲートID（ページング用）",
    )

    tag_id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),
        ForeignKey("tag.id", ondelete="CASCADE"),
        nullable=False,
        comment="タグID",
    )

    item_code: Mapped[str] = mapped_column(
        CHAR_BIN(8),
        ForeignKey("item.code", ondelete="CASCADE"),
        nullable=False,
        comment="商品コード",
    )

    # --- relationships ---
    tag: Mapped["TagModel"] = relationship(
        "TagModel",
        back_populates="item_tags",
    )

    item: Mapped["ItemModel"] = relationship(
        "ItemModel",
        back_populates="item_tags",
    )
