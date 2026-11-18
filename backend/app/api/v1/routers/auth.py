from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserLogin, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token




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

    try:
        db.commit()
    except IntegrityError:
        db.rollback()

        existing_user = db.scalars(statement).first()

        if existing_user is not None:
            raise HTTPException(status_code=409, detail="Email is already registered.")
        
        raise

    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=TokenResponse)
def login_user(body: UserLogin, db: Session = Depends(get_db)):
    email = str(body.email).lower()

    statement = select(User).where(User.email == email)

    user = db.scalars(statement).first()

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    password_match = verify_password(body.password, user.password_hash)

    if not password_match:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
        )

    access_token = create_access_token(user.id)

    return TokenResponse(access_token=access_token)

