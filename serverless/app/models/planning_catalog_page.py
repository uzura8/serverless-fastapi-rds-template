from typing import Optional
from sqlalchemy import (
    Integer,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base

# if TYPE_CHECKING:
#     from . import PlanningCatalogModel


class PlanningCatalogPageModel(Base):
    __tablename__ = 'planning_catalog_page'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'page_number',
            name='uq_planning_catalog_page_planning_catalog_id_page_number'
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    planning_catalog_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog.id'), nullable=False)
    page_number: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=False, comment="ページ番号")

    # # 双方向リレーション
    # planning_catalog: Mapped["PlanningCatalogModel"] = relationship(
    #     "PlanningCatalogModel",
    #     back_populates="pages"
    # )
