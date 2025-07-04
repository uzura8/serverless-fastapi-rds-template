from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

# if TYPE_CHECKING:
#     from . import PlanningCatalogModel


class CatalogContentModel(Base):
    __tablename__ = 'catalog_content'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'name',
            name='uq_catalog_content_planning_catalog_id_name'
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    name: Mapped[Optional[str]] = mapped_column(
        String(128), nullable=False, comment="カタログ見出し")
    planning_catalog_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog.id'), nullable=False)

    # planning_catalog: Mapped["PlanningCatalogModel"] = relationship(
    #     "PlanningCatalogModel",
    #     back_populates="contents"
    # )
