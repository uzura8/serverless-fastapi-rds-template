from typing import Optional, TYPE_CHECKING
from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from app.db.base import Base

if TYPE_CHECKING:
    from . import PlanningModel, CatalogModel, PlanningCatalogItemModel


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
        String(8), ForeignKey('planning.code'), nullable=True)
    catalog_code: Mapped[Optional[str]] = mapped_column(
        String(3), ForeignKey('catalog.code'), nullable=True)

    # 双方向リレーション
    planning: Mapped['PlanningModel'] = relationship(
        'PlanningModel',
        back_populates='planning_catalogs')
    catalog: Mapped['CatalogModel'] = relationship(
        back_populates='planning_catalogs')

    items: Mapped[list['PlanningCatalogItemModel']] = relationship(
        'PlanningCatalogItemModel',
        back_populates='planning_catalog',
        cascade='all, delete-orphan'
    )

    # # PlanningCatalogItem との 1:N
    # items: Mapped[list['PlanningCatalogItemModel']] = relationship(
    #     'PlanningCatalogItemModel',
    #     back_populates='planning_catalog',
    #     cascade='all, delete-orphan'
    # )
