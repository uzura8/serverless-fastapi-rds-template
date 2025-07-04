# from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
# if TYPE_CHECKING:
#     from . import CatalogContentModel, PlanningCatalogPageModel


class CatalogContentPlanningCatalogPageModel(Base):
    __tablename__ = 'catalog_content_planning_catalog_page'

    # composite primary key
    catalog_content_id: Mapped[int] = mapped_column(
        ForeignKey('catalog_content.id'),
        primary_key=True,
        nullable=False,
        comment="catalog_content.id への外部キー"
    )
    planning_catalog_page_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog_page.id'),
        primary_key=True,
        nullable=False,
        comment="planning_catalog_page.id への外部キー"
    )

    # # （必要に応じてリレーションを貼る）
    # catalog_content = relationship(
    #     "CatalogContentModel",
    #     back_populates="planning_pages"
    # )
    # planning_catalog_page = relationship(
    #     "PlanningCatalogPageModel",
    #     back_populates="catalog_contents"
    # )

    # planning_catalog: Mapped["CatalogContentModel"] = relationship(
    #     "PlanningCatalogPageModel",
    #     back_populates="planning_pages"
    # )
    # item: Mapped["PlanningCatalogPageModel"] = relationship(
    #     "PlanningCatalogPageModel",
    #     back_populates="catalog_contents"
    # )
