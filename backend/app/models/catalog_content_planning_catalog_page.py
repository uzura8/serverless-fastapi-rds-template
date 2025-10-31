from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class CatalogContentPlanningCatalogPageModel(Base):
    __tablename__ = 'catalog_content_planning_catalog_page'

    # composite primary key
    catalog_content_id: Mapped[int] = mapped_column(
        ForeignKey('catalog_content.id', ondelete='CASCADE'),
        primary_key=True,
        nullable=False,
        comment="catalog_content.id への外部キー"
    )
    planning_catalog_page_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog_page.id', ondelete='CASCADE'),
        primary_key=True,
        nullable=False,
        comment="planning_catalog_page.id への外部キー"
    )
