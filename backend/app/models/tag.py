from __future__ import annotations

from typing import TYPE_CHECKING
from sqlalchemy import (
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.db.types import BIGINT_UNSIGNED
from app.models.mixins.timestamps import TimestampMixin

if TYPE_CHECKING:
    from .item_tag import ItemTagModel


class TagModel(TimestampMixin, Base):
    __tablename__ = "tag"
    __table_args__ = (
        # 同じタグ名は1回だけ
        UniqueConstraint("name", name="tag_name_uk"),
    )

    id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),
        primary_key=True,
        autoincrement=True,
        comment="タグID",
    )

    name: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        comment="タグ名",
    )

    # --- relationships ---
    item_tags: Mapped[list["ItemTagModel"]] = relationship(
        "ItemTagModel",
        back_populates="tag",
        cascade="all, delete-orphan",
    )
