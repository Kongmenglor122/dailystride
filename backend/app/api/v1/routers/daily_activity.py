from fastapi import APIRouter, Depends, Response
from app.schemas.daily_activity import DailyActivitySync, DailyActivityResponse, HourlyStepsEntry, HourlyStepsSync
from app.api.dependencies import get_current_user
from app.db.session import get_db
from sqlalchemy import select
from app.models.daily_activity import DailyActivity, HourlySteps
from datetime import datetime, timezone


from sqlalchemy.orm import Session

router = APIRouter(
    prefix="/daily_activity",
    tags=["Daily Activity"]
)

@router.post("/sync", response_model=DailyActivityResponse)
def sync_daily_activity(body: DailyActivitySync, user=Depends(get_current_user),db: Session = Depends(get_db),):

    statement =  select(DailyActivity).where(DailyActivity.user_id == user.id, DailyActivity.activity_date == body.activity_date)

    existing_data = db.scalars(statement).one_or_none()

    if existing_data is None:
        new_data = DailyActivity(user_id = user.id, activity_date = body.activity_date, timezone = body.timezone, steps = body.steps, active_calories_kcal = body.active_calories_kcal, observed_at = body.observed_at, last_synced_at = datetime.now(timezone.utc))
        db.add(new_data)
        db.commit()
        db.refresh(new_data)

        return new_data



    existing_data.timezone = body.timezone

    if "steps" in body.model_fields_set:
        existing_data.steps = body.steps

    existing_data.active_calories_kcal = body.active_calories_kcal
    existing_data.observed_at = body.observed_at
    existing_data.last_synced_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(existing_data)
    return existing_data

@router.post("/steps/sync", status_code=204, response_class=Response)
def sync_hourly_steps(
        body: HourlyStepsSync,
        user=Depends(get_current_user),
        db: Session = Depends(get_db),
    ):
        for entry in body.hours:
            statement = select(HourlySteps).where(
                HourlySteps.user_id == user.id,
                HourlySteps.hour_start == entry.hour_start,
            )
            existing_hour = db.scalars(statement).one_or_none()

            if existing_hour is None:
                new_hour = HourlySteps(
                    user_id=user.id,
                    hour_start=entry.hour_start,
                    steps=entry.steps,
                )
                db.add(new_hour)
            else:
                existing_hour.steps = entry.steps

        db.commit()