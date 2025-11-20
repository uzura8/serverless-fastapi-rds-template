from typing import TYPE_CHECKING
from sqlalchemy import String, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.db.base import Base
from app.models.mixins.timestamps import CreatedAtMixin
from app.db.types import CHAR_BIN


if TYPE_CHECKING:
    from . import PlanningCatalogModel


class PlanningModel(CreatedAtMixin, Base):
    __tablename__ = 'planning'
    __table_args__ = (
        CheckConstraint("code REGEXP '^[0-9]{8}$'", name="planning_code_ck"),
    )

    code: Mapped[str] = mapped_column(
        CHAR_BIN(8), primary_key=True)
    label: Mapped[str] = mapped_column(String(24), nullable=False)
    label_short: Mapped[str] = mapped_column(
        String(5), nullable=False, comment="企画回（短縮）")

    planning_catalogs: Mapped[list["PlanningCatalogModel"]] = relationship(
        "PlanningCatalogModel",
        back_populates="planning",
        cascade="all, delete-orphan",  # 親→子の管理をORM側でも
        passive_deletes=True,          # 子FKに ondelete='CASCADE' を付けている前提でDBに任せる
    )
