from typing import TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.db.base import Base

if TYPE_CHECKING:
    from . import PlanningCatalogModel


class PlanningModel(Base):
    __tablename__ = 'planning'

    code: Mapped[int] = mapped_column(String(8), primary_key=True)
    label: Mapped[str] = mapped_column(String(24), nullable=False)
    label_short: Mapped[str] = mapped_column(
        String(5), nullable=False, comment="企画回（短縮）")

    planning_catalogs: Mapped[list['PlanningCatalogModel']] = relationship(
        back_populates='planning',
        cascade='all, delete-orphan'
    )
