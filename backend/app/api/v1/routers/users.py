from fastapi import APIRouter, Depends, HTTPException
from app.schemas.user import UserResponse, UserUpdate
from app.api.dependencies import get_current_user
from sqlalchemy.orm import Session

from app.models.user import User
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from app.db.session import get_db

router = APIRouter(
    prefix="/users",
    tags=["Users"],
)

@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    print(current_user.display_name)
    return current_user

@router.patch("/me", response_model=UserResponse)
def update_me(body: UserUpdate, user = Depends(get_current_user), db: Session = Depends(get_db)):

    update_values = body.model_dump(exclude_unset=True)

    if "display_name" in update_values:
        name = update_values["display_name"]

        if name is None:
            raise HTTPException(
                status_code=422,
                detail="Display name cannot be null",
            )

        name = name.strip()

        if not name:
            raise HTTPException(
                status_code=422,
                detail="Display name cannot be empty",
            )

        update_values["display_name"] = name

    if "timezone" in update_values:
            timezone = update_values["timezone"]

            if not timezone:
                raise HTTPException(
                    status_code=422,
                    detail="Timezone cannot be null or empty",
                )

            try:
                update_values["timezone"] = ZoneInfo(timezone).key
            except (ZoneInfoNotFoundError, ValueError):
                raise HTTPException(
                    status_code=422,
                    detail="Invalid timezone",
                )
            
    for field, value in update_values.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return user
