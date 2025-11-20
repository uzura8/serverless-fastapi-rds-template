from typing import Optional
from sqlalchemy import String, Text, Integer, Enum
from sqlalchemy.orm import Mapped, mapped_column, validates
from app.utils.string import to_singlebyte
from app.models.enums import DelivTempType


class ItemInfoMixin:
    label: Mapped[str] = mapped_column(
        String(255), nullable=False)
    label_for_printing: Mapped[str] = mapped_column(
        String(255), nullable=False, comment="商品名(オリジナル)")
    lead: Mapped[Optional[str]] = mapped_column(
        Text, nullable=True, comment="商品案内文")
    image_code: Mapped[Optional[str]] = mapped_column(
        String(36), nullable=True, comment="画像名")
    price_inc_tax: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="組合員供給価格")
    price_ex_tax: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=True, comment="本体価格")
    deliv_temp_type: Mapped[DelivTempType] = mapped_column(
        Enum(DelivTempType),
        nullable=False,
        default=DelivTempType.NORMAL,
        comment="お届け状態"
    )

    @validates('label_for_printing')
    def _normalize_label(self, key: str, value: str) -> str:
        normalized = to_singlebyte(value or '')
        self.label = normalized
        return value
