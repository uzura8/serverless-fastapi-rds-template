from typing import Optional, TYPE_CHECKING
from sqlalchemy import String, ForeignKey, UniqueConstraint, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.mixins.timestamps import TimestampMixin
from app.db.types import BIGINT_UNSIGNED

if TYPE_CHECKING:
    from . import PlanningCatalogModel, CatalogContentPlanningCatalogPageModel


class CatalogContentModel(TimestampMixin, Base):
    __tablename__ = 'catalog_content'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'name',
            name='catalog_content_planning_catalog_id_name_uq'
        ),
        CheckConstraint(
            "name <> ''", name="catalog_content_name_not_empty_ck"
        ),
        {"sqlite_autoincrement": True},  # test 向けの指定(ID 再利用防止)
    )

    id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        primary_key=True,
        autoincrement=True,
    )
    planning_catalog_id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        ForeignKey('planning_catalog.id', ondelete='CASCADE'),
        nullable=False,
        comment="企画カタログID"
    )

    name: Mapped[Optional[str]] = mapped_column(
        String(128), nullable=False, comment="カタログ見出し")

    # --- relationships ---
    planning_catalog: Mapped["PlanningCatalogModel"] = relationship(
        "PlanningCatalogModel",
        back_populates="catalog_contents",
    )

    planning_catalog_page_links: Mapped[list["CatalogContentPlanningCatalogPageModel"]] = relationship(
        "CatalogContentPlanningCatalogPageModel",
        back_populates="catalog_content",
        cascade="all, delete-orphan",
        passive_deletes=True,  # 子FKに ondelete='CASCADE' を付けている前提
    )
