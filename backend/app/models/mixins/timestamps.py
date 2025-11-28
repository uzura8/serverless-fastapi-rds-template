from sqlalchemy.orm import Mapped, mapped_column
from app.db.types import TS6, now6


class CreatedAtMixin:
    created_at: Mapped[str] = mapped_column(
        TS6(),
        nullable=False,
        server_default=now6(),
    )


class UpdatedAtMixin:
    updated_at: Mapped[str] = mapped_column(
        TS6(),
        nullable=False,
        server_default=now6(),
        server_onupdate=now6(),
    )


class TimestampMixin(CreatedAtMixin, UpdatedAtMixin):
    pass
