from typing import Optional
from sqlalchemy import (
    String,
    Integer,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base
from .mixins.item_info import ItemInfoMixin


class ItemModel(ItemInfoMixin, Base):
    __tablename__ = 'item'

    code: Mapped[str] = mapped_column(String(8), primary_key=True)
    last_price_inc_tax: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="最終企画価格")
    last_planning_code: Mapped[Optional[str]] = mapped_column(
        String(8), nullable=True, comment="最後に出品された企画回")
    last_catalog_code: Mapped[Optional[str]] = mapped_column(
        String(3), nullable=True, comment="最後に出品された企画回のカタログコード")
    last_catalog_item_code: Mapped[Optional[str]] = mapped_column(
        String(6), nullable=True, comment="最後に出品された企画回の注文番号")
