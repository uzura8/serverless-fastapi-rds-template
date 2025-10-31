from typing import Optional
from sqlalchemy import String, Integer, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class CatalogContentModel(Base):
    __tablename__ = 'catalog_content'
    __table_args__ = (
        UniqueConstraint(
            'planning_catalog_id',
            'name',
            name='catalog_content_planning_catalog_id_name_uq'
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer, primary_key=True, autoincrement=True)
    planning_catalog_id: Mapped[int] = mapped_column(
        ForeignKey('planning_catalog.id', ondelete='CASCADE'), nullable=False)
    name: Mapped[Optional[str]] = mapped_column(
        String(128), nullable=False, comment="カタログ見出し")
