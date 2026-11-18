from app.db.base import RecordMixin, Base
from sqlalchemy.orm import Mapped, mapped_column
from uuid import UUID
from sqlalchemy import Uuid,ForeignKey,String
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
    # expires_at: Mapped[datetime]