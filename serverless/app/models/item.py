from typing import Optional, TYPE_CHECKING
from sqlalchemy import (
    String,
    Text,
    Integer,
    Enum,
    # ForeignKey,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column, validates
from app.utils.string import to_singlebyte
from app.db.base import Base
from .enums import DelivTempType

if TYPE_CHECKING:
    from . import PlanningCatalogItemModel


class ItemModel(Base):
    __tablename__ = 'item'

    code: Mapped[str] = mapped_column(String(8), primary_key=True)
    label: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="商品名")
    label_for_printing: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="カタログ用商品名")
    lead: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="商品案内文")
    notice_text: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="注意表示")
    spec_text: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="商品スペック")
    image_code: Mapped[Optional[str]] = mapped_column(
        String(36), nullable=True, comment="画像名")
    deliv_temp_type: Mapped[DelivTempType] = mapped_column(
        Enum(DelivTempType),
        nullable=False,
        default=DelivTempType.NORMAL,
        comment="お届け状態"
    )
    tasteable_days: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="賞味期間")
    consumable_days: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="消費期限")
    consumable_after_deliv: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="お届け後消費期間")
    last_price_inc_tax: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="最終企画価格")
    last_planning_code: Mapped[Optional[str]] = mapped_column(
        String(8), nullable=True, comment="最後に出品された企画回")
    last_planning_catalog_code: Mapped[Optional[str]] = mapped_column(
        String(3), nullable=True, comment="最後に出品された企画回のカタログコード")

    # PlanningCatalogItemModel との 1:N
    # planning_catalog_items: Mapped[list['PlanningCatalogItemModel']] = relationship(
    #     back_populates='item',
    #     cascade='all, delete-orphan'
    # )
    planning_catalog_items: Mapped[list["PlanningCatalogItemModel"]] = relationship(
        "PlanningCatalogItemModel",
        back_populates="item",
        cascade="all, delete-orphan"
    )

    @validates('label_for_printing')
    def _normalize_label(self, key: str, value: str) -> str:
        normalized = to_singlebyte(value or '')
        self.label = normalized
        return value
