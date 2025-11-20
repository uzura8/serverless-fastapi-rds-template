from typing import Optional, TYPE_CHECKING
from sqlalchemy import String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.mixins.timestamps import CreatedAtMixin
from app.db.types import CHAR_BIN


if TYPE_CHECKING:
    from . import PlanningCatalogModel


class CatalogModel(CreatedAtMixin, Base):
    __tablename__ = 'catalog'
    __table_args__ = (
        CheckConstraint("code REGEXP '^[0-9]{3}$'", name="catalog_code_ck"),
    )

    code: Mapped[str] = mapped_column(
        CHAR_BIN(3), primary_key=True)
    label: Mapped[Optional[str]] = mapped_column(
        String(128), nullable=True, comment="カタログ名")

    planning_catalogs: Mapped[list["PlanningCatalogModel"]] = relationship(
        "PlanningCatalogModel",
        back_populates="catalog",
        cascade="all, delete-orphan",  # 親→子の管理をORM側でも
        passive_deletes=True,          # 子FKに ondelete='CASCADE' を付けている前提でDBに任せる
    )
