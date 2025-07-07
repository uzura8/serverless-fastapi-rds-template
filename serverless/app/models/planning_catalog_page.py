from typing import Optional
from sqlalchemy import (
    Integer,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class PlanningCatalogPageModel(Base):
    __tablename__ = 'planning_catalog_page'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'page_number',
            name='pl_cata_page_planning_catalog_id_page_number_uq'
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    planning_catalog_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog.id', ondelete='CASCADE'), nullable=False)
    page_number: Mapped[Optional[int]] = mapped_column(
        Integer, nullable=False, comment="ページ番号")
