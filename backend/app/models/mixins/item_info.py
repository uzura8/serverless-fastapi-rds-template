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

    @validates('label_for_printing')
    def _normalize_label(self, key: str, value: str) -> str:
        normalized = to_singlebyte(value or '')
        self.label = normalized
        return value
