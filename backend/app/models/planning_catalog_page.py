from typing import Optional, TYPE_CHECKING
from sqlalchemy import (
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.mixins.timestamps import TimestampMixin
from app.db.types import BIGINT_UNSIGNED, SMALLINT_UNSIGNED

if TYPE_CHECKING:
    from . import (
        PlanningCatalogPageItemModel,
        PlanningCatalogModel,
        CatalogContentPlanningCatalogPageModel
    )


class PlanningCatalogPageModel(TimestampMixin, Base):
    __tablename__ = 'planning_catalog_page'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'page_number',
            name='pl_cata_page_planning_catalog_id_page_number_uq'
        ),
        {"sqlite_autoincrement": True},  # test 向けの指定(ID 再利用防止)
    )

    id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        primary_key=True,
        autoincrement=True
    )

    planning_catalog_id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),
        ForeignKey('planning_catalog.id', ondelete='CASCADE'),
        nullable=False,
        comment="企画カタログID"
    )
    page_number: Mapped[Optional[int]] = mapped_column(
        SMALLINT_UNSIGNED(), nullable=False, comment="ページ番号")

    # --- relationships ---
    planning_catalog: Mapped["PlanningCatalogModel"] = relationship(
        "PlanningCatalogModel",
        back_populates="pages",
    )

    page_items: Mapped[list["PlanningCatalogPageItemModel"]] = relationship(
        "PlanningCatalogPageItemModel",
        back_populates="page",
        cascade="all, delete-orphan",
        passive_deletes=True,  # 子FKに ondelete='CASCADE' を付けている前提
    )

    catalog_content_links: Mapped[list["CatalogContentPlanningCatalogPageModel"]] = relationship(
        "CatalogContentPlanningCatalogPageModel",
        back_populates="catalog_pages",
        cascade="all, delete-orphan",
        passive_deletes=True,  # 子FKに ondelete='CASCADE' を付けている前提
    )
