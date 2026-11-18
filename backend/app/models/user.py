from app.db.base import RecordMixin, Base
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime
from datetime import datetime

class User(RecordMixin, Base):
    __tablename__ = "users"

    display_name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True),nullable=True,)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False, server_default="UTC")

