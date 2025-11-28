from typing import Optional, TYPE_CHECKING
from sqlalchemy import CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from .mixins.item_info import ItemInfoMixin
from app.models.mixins.timestamps import TimestampMixin
from app.db.types import CHAR_BIN

if TYPE_CHECKING:
    from . import PlanningModel, CatalogModel, ItemTagModel


class ItemModel(TimestampMixin, ItemInfoMixin, Base):
    __tablename__ = 'item'
    __table_args__ = (
        CheckConstraint("code REGEXP '^[0-9]{8}$'", name="item_code_ck"),
        CheckConstraint(
            "last_planning_code REGEXP '^[0-9]{8}$' OR last_planning_code IS NULL",
            name="item_last_planning_code_ck"
        ),
        CheckConstraint(
            "last_catalog_code REGEXP '^[0-9]{3}$' OR last_catalog_code IS NULL",
            name="item_last_catalog_code_ck"
        ),
        CheckConstraint(
            "last_catalog_item_code REGEXP '^[0-9]{6}$' OR last_catalog_item_code IS NULL",
            name="item_last_catalog_item_code_ck"
        ),
    )

    code: Mapped[str] = mapped_column(
        CHAR_BIN(8), primary_key=True, comment="商品コード")
    last_planning_code: Mapped[Optional[str]] = mapped_column(
        CHAR_BIN(8), nullable=True, comment="最後に出品された企画回")
    last_catalog_code: Mapped[Optional[str]] = mapped_column(
        CHAR_BIN(3), nullable=True, comment="最後に出品された企画回のカタログコード")
    last_catalog_item_code: Mapped[Optional[str]] = mapped_column(
        CHAR_BIN(6), nullable=True, comment="最後に出品された企画回の注文番号")

    # --- relationships (片方向・参照専用) ---
    # last_planning_code → planning.code
    planning: Mapped[Optional["PlanningModel"]] = relationship(
        "PlanningModel",
        primaryjoin="ItemModel.last_planning_code == PlanningModel.code",
        foreign_keys="[ItemModel.last_planning_code]",
        uselist=False,
        viewonly=True,  # 論理参照用。書き込み・同期はしない
    )

    # last_catalog_code → catalog.code
    catalog: Mapped[Optional["CatalogModel"]] = relationship(
        "CatalogModel",
        primaryjoin="ItemModel.last_catalog_code == CatalogModel.code",
        foreign_keys="[ItemModel.last_catalog_code]",
        uselist=False,
        viewonly=True,
    )

    item_tags: Mapped[list["ItemTagModel"]] = relationship(
        "ItemTagModel",
        back_populates="item",
        cascade="all, delete-orphan",
    )
