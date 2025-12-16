from sqlalchemy import (
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    Boolean,
    false,
)
from sqlalchemy.orm import Mapped, mapped_column, validates
from app.db.base import Base
from app.models.mixins.timestamps import TimestampMixin
from app.db.types import CHAR_BIN, BIGINT_UNSIGNED


class PlanningItemModel(TimestampMixin, Base):
    __tablename__ = 'planning_item'
    __table_args__ = (
        UniqueConstraint(
            'planning_code',
            'item_code',
            name='planning_item_planning_code_item_code_uq'
        ),
        CheckConstraint(
            "planning_code REGEXP '^[0-9]{8}$'",
            name="planning_item_planning_code_ck",
        ),
        CheckConstraint(
            "item_code REGEXP '^[0-9]{8}$'",
            name="planning_item_item_code_ck"
        ),
        {"sqlite_autoincrement": True},  # test 向けの指定(ID 再利用防止)
    )

    id: Mapped[int] = mapped_column(
        BIGINT_UNSIGNED(),  # unsigned: 正の整数のみ
        primary_key=True,
        autoincrement=True
    )

    planning_code: Mapped[str] = mapped_column(
        CHAR_BIN(8),  # ascii_bin: ASCIIのみ, 大文字小文字区別
        ForeignKey('planning.code', ondelete='CASCADE'),
        nullable=False,
        comment="企画回コード"
    )

    item_code: Mapped[str] = mapped_column(
        CHAR_BIN(8),
        ForeignKey('item.code', ondelete='CASCADE'),
        nullable=False,
        comment="商品コード"
    )

    is_new_item: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=false(),
        comment="新規登録商品フラグ（当該企画回で初めてマスタ登録された商品）",
    )

    source_catalog_code: Mapped[int | None] = mapped_column(
        CHAR_BIN(3),
        nullable=True,
        comment="元の catalog_code"
    )

    source_catalog_item_code: Mapped[int | None] = mapped_column(
        CHAR_BIN(6),
        nullable=True,
        comment="元の catalog_item_code"
    )

    @validates("source_catalog_code")
    def _v_src_cat_code(self, key, v):
        if v is None:
            return v
        if not (len(v) == 3 and v.isdigit()):
            raise ValueError("source_catalog_code must be 3-digit numeric")
        return v

    @validates("source_catalog_item_code")
    def _v_src_cat_item_code(self, key, v):
        if v is None:
            return v
        if not (len(v) == 6 and v.isdigit()):
            raise ValueError(
                "source_catalog_item_code must be 6-digit numeric")
        return v
