from __future__ import annotations

from typing import TYPE_CHECKING
from sqlalchemy import (
    String,
    Boolean,
    UniqueConstraint,
    CheckConstraint,
    text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship, query_expression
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
        CheckConstraint(
            "(planning_code_from IS NULL OR planning_code_to IS NULL OR planning_code_from <= planning_code_to)",
            name="tag_planning_code_range_ck",
        ),
    )

    id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),
        primary_key=True,
        autoincrement=True,
        comment="タグID",
    )

    name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="タグ名",
    )

    planning_code_from: Mapped[str | None] = mapped_column(
        String(8),
        nullable=True,
        comment="開始企画回",
    )
    planning_code_to: Mapped[str | None] = mapped_column(
        String(8),
        nullable=True,
        comment="終了企画回",
    )

    show_in_category_menu: Mapped[bool] = mapped_column(
        Boolean(),
        nullable=False,
        server_default=text("0"),  # 既存行を壊さない用（migrationで後で外してもOK）
        comment="カテゴリメニュー表示対象",
    )

    item_count: Mapped[int] = query_expression()  # クエリで埋める用（カラムではない）

    # --- relationships ---
    item_tags: Mapped[list["ItemTagModel"]] = relationship(
        "ItemTagModel",
        back_populates="tag",
        cascade="all, delete-orphan",
    )
