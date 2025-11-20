from sqlalchemy.orm import Mapped, mapped_column
from app.db.types import DT6, now6


class CreatedAtMixin:
    created_at: Mapped[str] = mapped_column(
        DT6(),
        nullable=False,
        server_default=now6(),   # MySQL: CURRENT_TIMESTAMP(6) / その他: CURRENT_TIMESTAMP
    )


class UpdatedAtMixin:
    updated_at: Mapped[str] = mapped_column(
        DT6(),
        nullable=False,
        server_default=now6(),
        server_onupdate=now6(),  # MySQL では ON UPDATE CURRENT_TIMESTAMP(6) が付く

    )


class TimestampMixin(CreatedAtMixin, UpdatedAtMixin):
    pass
