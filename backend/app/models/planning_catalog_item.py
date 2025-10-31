from typing import Optional, TYPE_CHECKING
from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from .mixins.item_info import ItemInfoMixin

if TYPE_CHECKING:
    from . import PlanningCatalogItemDetailModel


class PlanningCatalogItemModel(ItemInfoMixin, Base):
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
    price_inc_tax: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="組合員供給価格")
    price_ex_tax: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="本体価格")

    detail: Mapped["PlanningCatalogItemDetailModel"] = relationship(
        "PlanningCatalogItemDetailModel",
        back_populates="planning_catalog_item",
        uselist=False,                  # 1対1なのでリストではなく単一インスタンス
        cascade="all, delete-orphan",   # 親削除時に子も削除
        single_parent=True,             # delete-orphan を on-many 側で使う場合に必須
    )
