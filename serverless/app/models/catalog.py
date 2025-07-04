from typing import Optional, TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base

if TYPE_CHECKING:
    from . import PlanningCatalogModel


class CatalogModel(Base):
    __tablename__ = 'catalog'

    code: Mapped[int] = mapped_column(String(3), primary_key=True)
    label: Mapped[Optional[str]] = mapped_column(String(128), nullable=False)

    planning_catalogs: Mapped[list["PlanningCatalogModel"]] = relationship(
        back_populates="catalog", cascade="all, delete-orphan"
    )
