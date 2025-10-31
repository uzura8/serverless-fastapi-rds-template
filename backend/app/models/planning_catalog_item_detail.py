from typing import TYPE_CHECKING, Optional
from sqlalchemy import (
    String,
    Integer,
    Boolean,
    Enum,
    ForeignKey,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.db.base import Base
from .enums import (
    DiscType,
    PlanningPhaseType,
    VolumeBonusType,
    NextPlanningType,
    DelivPlanningType,
)

if TYPE_CHECKING:
    from . import PlanningCatalogItemModel


class PlanningCatalogItemDetailModel(Base):
    __tablename__ = 'planning_catalog_item_detail'

    # PK 兼 FK として planning_catalog_item.id を参照
    planning_catalog_item_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey('planning_catalog_item.id', ondelete='CASCADE'),
        primary_key=True,
        nullable=False,
        comment="planning_catalog_item.id への外部キー・主キー"
    )

    catalog_item_code: Mapped[str] = mapped_column(
        String(6), nullable=False, comment="注文番号"
    )
    planning_catalog_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog.id'), nullable=False)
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

    # リレーション（双方向）
    planning_catalog_item: Mapped["PlanningCatalogItemModel"] = relationship(
        "PlanningCatalogItemModel",
        back_populates="detail",
        uselist=False,
    )
