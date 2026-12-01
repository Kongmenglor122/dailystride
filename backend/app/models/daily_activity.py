from app.db.base import Base, RecordMixin
from datetime import datetime, date
from uuid import UUID
from sqlalchemy.orm import Mapped, mapped_column
from decimal import Decimal

from sqlalchemy import Uuid,ForeignKey,String, DateTime, Integer, Date, Numeric, func, UniqueConstraint, CheckConstraint

class DailyActivity(RecordMixin, Base):
    __tablename__="daily_activities"

    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), 
        ForeignKey("users.id"), 
        nullable=False, 
        index=True
        )

    activity_date: Mapped[date] = mapped_column(Date, nullable=False)
    timezone: Mapped[str] = mapped_column(String(64), nullable=False)    
    steps: Mapped[int | None] = mapped_column(Integer, nullable=True)
    active_calories_kcal: Mapped[Decimal | None] = mapped_column(Numeric(10,3), nullable=True)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_synced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),nullable=False,server_default=func.now(),)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "activity_date",
            name="uq_daily_activities_user_date",
        ),
        CheckConstraint(
            "steps >= 0",
            name="ck_daily_activities_steps_nonnegative",
        ),
        CheckConstraint(
            "active_calories_kcal >= 0",
            name="ck_daily_activities_calories_nonnegative",
        ),
    )

class HourlySteps(RecordMixin, Base):
    __tablename__ = "hourly_steps"

    user_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id"),
        nullable=False,
    )
    hour_start: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    steps: Mapped[int] = mapped_column(Integer, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "hour_start",
            name="uq_hourly_steps_user_hour",
        ),
        CheckConstraint(
            "steps >= 0",
            name="ck_hourly_steps_steps_nonnegative",
        ),
    )