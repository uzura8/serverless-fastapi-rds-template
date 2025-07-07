from typing import Optional
from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class PlanningCatalogModel(Base):
    __tablename__ = 'planning_catalog'
    __table_args__ = (
        UniqueConstraint(
            'planning_code',
            'catalog_code',
            name='uq_planning_catalog_pair'
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    planning_code: Mapped[Optional[str]] = mapped_column(
        String(8),
        ForeignKey('planning.code', ondelete="CASCADE", onupdate='CASCADE'),
        nullable=True
    )
    catalog_code: Mapped[Optional[str]] = mapped_column(
        String(3),
        ForeignKey('catalog.code', ondelete="CASCADE", onupdate='CASCADE'),
        nullable=True
    )
