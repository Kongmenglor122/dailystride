from app.db.base import RecordMixin, Base
from sqlalchemy.orm import Mapped, mapped_column
from uuid import UUID
from sqlalchemy import Uuid,ForeignKey,String, DateTime, Integer
from datetime import datetime

class EmailVerification(RecordMixin, Base):
    __tablename__ = "email_verifications"

    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )
    code_digest: Mapped[str] = mapped_column(String(64), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    consumed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    attempt_count: Mapped[int] = mapped_column(Integer, nullable=False, server_default="0")