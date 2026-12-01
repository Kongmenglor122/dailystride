from datetime import date
from decimal import Decimal
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

class DailyActivitySync(BaseModel):
    activity_date: date
    timezone: str = Field(max_length=64)
    steps: int | None = Field(default=None, ge=0)

    active_calories_kcal: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=3,
    )

    observed_at: AwareDatetime
    model_config = ConfigDict(extra="forbid")

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value: str) -> str:
        try: 
            ZoneInfo(value)
        except ZoneInfoNotFoundError:
            raise ValueError("Invalid timezone")

        return value

class DailyActivityResponse(BaseModel):
    activity_date: date
    timezone: str
    steps: int | None = None
    active_calories_kcal: Decimal | None = None
    observed_at: AwareDatetime

    model_config = ConfigDict(
        from_attributes=True,
        extra="forbid",
    )

class HourlyStepsEntry(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hour_start: AwareDatetime
    steps: int = Field(ge=0)


class HourlyStepsSync(BaseModel):
    model_config = ConfigDict(extra="forbid")

    hours: list[HourlyStepsEntry] = Field(min_length=1)