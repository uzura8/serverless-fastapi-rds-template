from typing import Optional, TYPE_CHECKING
from sqlalchemy import (
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.mixins.timestamps import CreatedAtMixin
from app.db.types import CHAR_BIN, BIGINT_UNSIGNED

if TYPE_CHECKING:
    from . import (
        PlanningModel,
        CatalogModel,
        PlanningCatalogItemModel,
        PlanningCatalogPageModel,
        CatalogContentModel,
    )


class PlanningCatalogModel(CreatedAtMixin, Base):
    __tablename__ = 'planning_catalog'
    __table_args__ = (
        UniqueConstraint(
            'planning_code',
            'catalog_code',
            name='uq_planning_catalog_pair'
        ),
        CheckConstraint(
            "planning_code REGEXP '^[0-9]{8}$'", name="planning_catalog_planning_code_ck"),
        CheckConstraint(
            "catalog_code REGEXP '^[0-9]{3}$'", name="planning_catalog_catalog_code_ck"),
        {"sqlite_autoincrement": True},  # test 向けの指定(ID 再利用防止)
    )

    id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(), primary_key=True, autoincrement=True)

    planning_code: Mapped[Optional[str]] = mapped_column(
        CHAR_BIN(8),
        ForeignKey('planning.code', ondelete="CASCADE"),
        nullable=False
    )
    catalog_code: Mapped[Optional[str]] = mapped_column(
        CHAR_BIN(3),
        ForeignKey('catalog.code', ondelete="CASCADE"),
        nullable=False
    )

    # --- relationships ---
    planning: Mapped["PlanningModel"] = relationship(
        back_populates="planning_catalogs"
    )
    catalog: Mapped["CatalogModel"] = relationship(
        back_populates="planning_catalogs"
    )

    planning_catalog_items: Mapped[list["PlanningCatalogItemModel"]] = relationship(
        back_populates="planning_catalog",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    pages: Mapped[list["PlanningCatalogPageModel"]] = relationship(
        back_populates="planning_catalog",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    catalog_contents: Mapped[list["CatalogContentModel"]] = relationship(
        back_populates="planning_catalog",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
