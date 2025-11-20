from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, PrimaryKeyConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.db.types import BIGINT_UNSIGNED
from app.models.mixins.timestamps import CreatedAtMixin

if TYPE_CHECKING:
    from . import CatalogContentModel, PlanningCatalogPageModel


class CatalogContentPlanningCatalogPageModel(CreatedAtMixin, Base):
    __tablename__ = 'catalog_content_planning_catalog_page'
    __table_args__ = (
        PrimaryKeyConstraint(
            "catalog_content_id",
            "planning_catalog_page_id",
            name="ccpc_pk"
        ),
        # 片側検索を速くするため、非先頭列に索引
        Index("ix_ccpc_page", "planning_catalog_page_id"),
    )

    # composite primary key
    catalog_content_id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        ForeignKey('catalog_content.id', ondelete='CASCADE'),
        primary_key=True,
        nullable=False,
        comment="catalog_content.id への外部キー"
    )
    planning_catalog_page_id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        ForeignKey('planning_catalog_page.id', ondelete='CASCADE'),
        primary_key=True,
        nullable=False,
        comment="planning_catalog_page.id への外部キー"
    )

    # --- relationships (双方へ張る) ---
    catalog_content: Mapped["CatalogContentModel"] = relationship(
        "CatalogContentModel",
        back_populates="planning_catalog_page_links",
        passive_deletes=True,   # 親DELETEはDBのON DELETEに任せる
    )
    catalog_pages: Mapped["PlanningCatalogPageModel"] = relationship(
        "PlanningCatalogPageModel",
        back_populates="catalog_content_links",
        passive_deletes=True,
    )
