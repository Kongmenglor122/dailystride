from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse
from app.core.security import hash_password
router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register", status_code=201, response_model=UserResponse)
def register_user(body: UserCreate, db: Session = Depends(get_db)):
    email = str(body.email).lower()

    statement = select(User).where(User.email == email)
    existing_user = db.scalars(statement).first()

    if existing_user is not None:
        raise HTTPException(status_code=409, detail="Email is already registered.")

    new_user = User(email = email, password_hash = hash_password(body.password), display_name = body.display_name)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user