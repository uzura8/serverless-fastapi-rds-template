from typing import TYPE_CHECKING
from sqlalchemy import (
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from .mixins.item_info import ItemInfoMixin
from app.models.mixins.timestamps import TimestampMixin
from app.db.types import CHAR_BIN, BIGINT_UNSIGNED

if TYPE_CHECKING:
    from . import (
        PlanningCatalogItemDetailModel,
        ItemModel,
        PlanningCatalogModel,
        PlanningCatalogPageItemModel,
    )


class PlanningCatalogItemModel(TimestampMixin, ItemInfoMixin, Base):
    __tablename__ = 'planning_catalog_item'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'catalog_item_code',
            name='planning_catalog_item_planning_catalog_id_catalog_item_code_uq'
        ),
        CheckConstraint(
            "catalog_item_code REGEXP '^[0-9]{6}$'",
            name="planning_catalog_item_catalog_item_code_ck",
        ),
        CheckConstraint(
            "item_code REGEXP '^[0-9]{8}$'",
            name="planning_catalog_item_item_code_ck"
        ),
        {"sqlite_autoincrement": True},  # test 向けの指定(ID 再利用防止)
    )

    id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        primary_key=True,
        autoincrement=True
    )

    planning_catalog_id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        ForeignKey('planning_catalog.id', ondelete='CASCADE'),
        nullable=False)

    catalog_item_code: Mapped[str] = mapped_column(
        CHAR_BIN(6),  # ascii_bin: ASCIIのみ, 大文字小文字区別
        nullable=False,
        comment="カタログ注文番号"
    )

    item_code: Mapped[str] = mapped_column(
        CHAR_BIN(8),
        ForeignKey(
            "item.code",
            name="fk_pci__item_code__item_code",   # ★名前を付ける
            ondelete="RESTRICT",                    # 推奨: 参照中は item を消させない
            use_alter=True,                         # ★作成順の循環回避（CREATE時にALTERで付与）
        ),  # 参照中の item は消させない
        nullable=False,
        comment="商品コード"
    )

    # --- relationships (親) ---
    planning_catalog: Mapped["PlanningCatalogModel"] = relationship(
        "PlanningCatalogModel",
        back_populates="planning_catalog_items",
    )
    item: Mapped["ItemModel"] = relationship(
        "ItemModel",
        # back_populates="planning_catalog_items",
        foreign_keys=lambda: [PlanningCatalogItemModel.item_code],
        # primaryjoin=lambda: PlanningCatalogItemModel.item_code == ItemModel.code,
    )

    # --- relationship (子: 1:1) ---
    detail: Mapped["PlanningCatalogItemDetailModel"] = relationship(
        "PlanningCatalogItemDetailModel",
        back_populates="planning_catalog_item",
        uselist=False,                 # 1:1 を明示
        cascade="all, delete-orphan",  # 親からの削除/切り離しで子も消す
        single_parent=True,            # 子は常に単一の親に所属(delete-orphan を指定する場合必須)
        passive_deletes=True,          # ←DBの ON DELETE に任せるなら付ける（任意）
    )

    # --- relationship (子: 1:他) ---
    page_items: Mapped[list["PlanningCatalogPageItemModel"]] = relationship(
        "PlanningCatalogPageItemModel",
        back_populates="planning_catalog_item",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
