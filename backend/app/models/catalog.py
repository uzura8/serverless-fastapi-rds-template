from typing import Optional
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column
from app.db.base import Base


class CatalogModel(Base):
    __tablename__ = 'catalog'

    code: Mapped[int] = mapped_column(String(3), primary_key=True)
    label: Mapped[Optional[str]] = mapped_column(
        String(128), nullable=True, comment="カタログ名")
