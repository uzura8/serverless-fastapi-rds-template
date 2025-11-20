from typing import TYPE_CHECKING
from sqlalchemy import (
    ForeignKey,
    CheckConstraint,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, validates, relationship
from app.db.base import Base
from app.models.mixins.timestamps import TimestampMixin
from app.db.types import BIGINT_UNSIGNED, CHAR_BIN, DECIMAL

if TYPE_CHECKING:
    from . import PlanningCatalogPageModel, PlanningCatalogItemModel


class PlanningCatalogPageItemModel(TimestampMixin, Base):
    __tablename__ = 'planning_catalog_page_item'
    __table_args__ = (
        # 複合PK（ページ×企画商品で一意）
        # In SQLAlchemy 2.x は primary_key=True を各列に付ければOK。明示で書くなら PrimaryKeyConstraint でも可
        CheckConstraint("pos_x IS NULL OR pos_x >= 0", name="pcpi_pos_x_ck"),
        CheckConstraint("pos_y IS NULL OR pos_y >= 0", name="pcpi_pos_y_ck"),
        Index("ix_pcpi_slot_area", "slot_area"),  # slot_area 検索用インデックス
    )

    planning_catalog_page_id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        ForeignKey('planning_catalog_page.id', ondelete='CASCADE'),
        primary_key=True,
        nullable=False,
        comment="planning_catalog_page.id への FK"
    )
    planning_catalog_item_id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        ForeignKey('planning_catalog_item.id', ondelete='CASCADE'),
        primary_key=True,
        nullable=False,
        comment="planning_catalog_item.id への FK"
    )

    slot_size: Mapped[str | None] = mapped_column(
        CHAR_BIN(9),
        nullable=True,
        comment="使用コマ数: '横@縦' 形式 (例: '2@3')"
    )
    slot_area: Mapped[int | None] = mapped_column(
        DECIMAL(10, 3),
        nullable=True,
        comment="コマ面積: slot_size より計算"
    )
    pos_x: Mapped[float | None] = mapped_column(
        DECIMAL(10, 3),
        nullable=True,
        comment="掲載位置 X軸（コマ数）"
    )
    pos_y: Mapped[float | None] = mapped_column(
        DECIMAL(10, 3),
        nullable=True,
        comment="掲載位置 Y軸（コマ数）"
    )

    # --- relationships ---
    page: Mapped["PlanningCatalogPageModel"] = relationship(
        "PlanningCatalogPageModel",
        back_populates="page_items",
        passive_deletes=True,  # 親DELETEはDBのON DELETEに任せる
    )
    planning_catalog_item: Mapped["PlanningCatalogItemModel"] = relationship(
        "PlanningCatalogItemModel",
        back_populates="page_items",
        passive_deletes=True,
    )

    @validates('slot_size')
    def _compute_slot_area(self, key: str, value: str | None) -> str | None:
        # slot_area をクリアしておく
        self.slot_area = None
        if value:
            try:
                left, right = value.split('@')
                area = float(left) * float(right)
                self.slot_area = area
            except (ValueError, TypeError):
                # 解析できなければ無視
                pass
        return value
