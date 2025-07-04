from typing import TYPE_CHECKING, Optional
from sqlalchemy import (
    String,
    Text,
    Integer,
    Boolean,
    Enum,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import relationship, Mapped, mapped_column, validates
from app.utils.string import to_singlebyte
from app.db.base import Base
from .enums import (
    DiscType,
    PlanningPhaseType,
    VolumeBonusType,
    NextPlanningType,
    DelivPlanningType,
    # DiscType,
)

if TYPE_CHECKING:
    from . import ItemModel, PlanningCatalogModel


class PlanningCatalogItemModel(Base):
    __tablename__ = 'planning_catalog_item'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'item_code',
            name='uq_planning_catalog_item_planning_code_item_code'
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    catalog_item_code: Mapped[str] = mapped_column(
        String(6), nullable=False, comment="注文番号"
    )
    planning_catalog_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog.id'), nullable=False)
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
    is_pair_disc: Mapped[bool] = mapped_column(
        Integer, nullable=False, default=False, comment="販促・２個得設定有無")
    is_effective_disc: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, comment="販促・得々設定有無")
    is_point_disc: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, comment="販促・ポイント設定有無")
    is_selectable_disc: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, comment="販促・よりどり設定有無")

    disc_type: Mapped[Optional[DiscType]] = mapped_column(
        Enum(DiscType, native_enum=True),
        nullable=True,
        default=None,
        comment="セールマーク"
    )
    planning_phase_type: Mapped[Optional[PlanningPhaseType]] = mapped_column(
        Enum(PlanningPhaseType, native_enum=True),
        nullable=True,
        default=None,
        comment="新・終"
    )
    is_next_price_increase: Mapped[bool] = mapped_column(
        'is_next_price_increase', Boolean, nullable=False, default=False, comment="次回値上げ"
    )
    volume_bonus_type: Mapped[Optional[VolumeBonusType]] = mapped_column(
        Enum(VolumeBonusType, native_enum=True),
        nullable=True,
        default=None,
        comment="増量セール"
    )
    next_planning_type: Mapped[Optional[NextPlanningType]] = mapped_column(
        Enum(NextPlanningType, native_enum=True),
        nullable=True,
        default=None,
        comment="次回予定サイクル"
    )
    next_planning_code: Mapped[Optional[str]] = mapped_column(
        'next_planning_code', String(8), nullable=True, comment="次回予定回"
    )
    deliv_planning_type: Mapped[Optional[DelivPlanningType]] = mapped_column(
        Enum(DelivPlanningType, native_enum=True),
        nullable=True,
        default=None,
        comment="配達企画"
    )
    limited_quantity: Mapped[Optional[int]] = mapped_column(
        'limited_quantity', Integer, nullable=True, comment="限定数量"
    )

    # 双方向リレーション
    # planning_catalog: Mapped["PlanningCatalogModel"] = relationship(
    #     # "PlanningCatalogModel",
    #     back_populates="item"
    # )
    # item: Mapped['ItemModel'] = relationship(
    #     back_populates='planning_catalog_items'
   # )

    planning_catalog: Mapped["PlanningCatalogModel"] = relationship(
        "PlanningCatalogModel",
        back_populates="items"
    )
    item: Mapped["ItemModel"] = relationship(
        "ItemModel",
        back_populates="planning_catalog_items"
    )

    @validates('label_for_printing')
    def _normalize_label(self, key: str, value: str) -> str:
        normalized = to_singlebyte(value or '')
        self.label = normalized
        return value
