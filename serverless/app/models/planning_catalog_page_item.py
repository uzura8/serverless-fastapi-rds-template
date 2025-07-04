# from typing import TYPE_CHECKING
from sqlalchemy import (
    String,
    Integer,
    Float,
    ForeignKey,
    # UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, validates
from app.db.base import Base

# if TYPE_CHECKING:
#     from . import PlanningCatalogPageModel, PlanningCatalogItemModel


class PlanningCatalogPageItemModel(Base):
    __tablename__ = 'planning_catalog_page_item'

    planning_catalog_page_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('planning_catalog_page.id'),
        primary_key=True,
        nullable=False,
        comment="planning_catalog_page.id への FK"
    )
    planning_catalog_item_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('planning_catalog_item.id'),
        primary_key=True,
        nullable=False,
        comment="planning_catalog_item.id への FK"
    )

    slot_size: Mapped[str | None] = mapped_column(
        String(9),
        nullable=True,
        comment="使用コマ数"
    )
    slot_area: Mapped[int | None] = mapped_column(
        Float,
        nullable=True,
        comment="コマ面積: slot_size より計算"
    )
    pos_x: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        comment="掲載位置 X軸（コマ数）"
    )
    pos_y: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
        comment="掲載位置 Y軸（コマ数）"
    )

    # # 双方向リレーション（必要に応じて）
    # page: Mapped["PlanningCatalogPageModel"] = relationship(
    #     "PlanningCatalogPageModel",
    #     back_populates="items"
    # )
    # item: Mapped["PlanningCatalogItemModel"] = relationship(
    #     "PlanningCatalogItemModel",
    #     back_populates="pages"
    # )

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
