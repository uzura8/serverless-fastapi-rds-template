from typing import Optional, TYPE_CHECKING
from sqlalchemy import (
    String,
    Text,
    Integer,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, validates, relationship
from app.utils.string import to_singlebyte
from app.db.base import Base

if TYPE_CHECKING:
    from . import PlanningCatalogItemDetailModel


class PlanningCatalogItemModel(Base):
    __tablename__ = 'planning_catalog_item'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'catalog_item_code',
            name='planning_catalog_item_planning_catalog_id_catalog_item_code_uq'
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    planning_catalog_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog.id', ondelete='CASCADE'),
        nullable=False)
    catalog_item_code: Mapped[str] = mapped_column(
        String(6), nullable=False, comment="注文番号")
    item_code: Mapped[str] = mapped_column(
        ForeignKey('item.code'), nullable=False)
    label: Mapped[str] = mapped_column(
        String(255), nullable=False)
    label_for_printing: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="商品名(オリジナル)")
    lead: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="商品案内文")
    notice_text: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="注意表示")
    spec_text: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="商品スペック")
    image_code: Mapped[Optional[str]] = mapped_column(
        String(36), nullable=True, comment="画像名")
    price_inc_tax: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="組合員供給価格")
    price_ex_tax: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="本体価格")
    tasteable_days: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="賞味期間")
    consumable_days: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="消費期限")
    consumable_after_deliv: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="お届け後消費期間")

    detail: Mapped["PlanningCatalogItemDetailModel"] = relationship(
        "PlanningCatalogItemDetailModel",
        back_populates="planning_catalog_item",
        uselist=False,                  # 1対1なのでリストではなく単一インスタンス
        cascade="all, delete-orphan",   # 親削除時に子も削除
        single_parent=True,             # delete-orphan を on-many 側で使う場合に必須
    )

    @validates('label_for_printing')
    def _normalize_label(self, key: str, value: str) -> str:
        normalized = to_singlebyte(value or '')
        self.label = normalized
        return value
