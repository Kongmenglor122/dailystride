from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.db.session import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, UserLogin, TokenResponse
from app.core.security import hash_password, verify_password, create_access_token
from app.services.email_verification import create_verification_challenge

from app.models.email_verification import EmailVerification
from app.schemas.email_verification import EmailVerificationRequest
from datetime import datetime, timezone
from app.core.security import verify_verification_code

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
        db.flush()
        challenge, code = create_verification_challenge(db, new_user)
        db.commit()
    except IntegrityError:
        db.rollback()

        existing_user = db.scalars(statement).first()

        if existing_user is not None:
            raise HTTPException(status_code=409, detail="Email is already registered.")
        
        raise

    db.refresh(new_user)

    print(f"Verification challenge ID: {challenge.id}")
    print(f"Verification code: {code}")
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

    if user.email_verified_at is None:
        raise HTTPException(
            status_code=403,
            detail="Please verify your email before logging in.",
        )
    
    access_token = create_access_token(user.id)

    return TokenResponse(access_token=access_token)

# @router.post("/verify-email")
# def verify_email(
#     body: EmailVerificationRequest,
#     db: Session = Depends(get_db),
# ):
#     challenge = db.get(
#         EmailVerification,
#         body.challenge_id,
#         with_for_update=True,
#     )

#     if challenge is None:
#         raise HTTPException(
#             status_code=400,
#             detail="Invalid verification challenge.",
#         )
    
#     now = datetime.now(timezone.utc)

#     if challenge.consumed_at is not None:
#         raise HTTPException(
#             status_code=400,
#             detail="Verification code has already been used.",
#         )

#     if challenge.expires_at <= now:
#         raise HTTPException(
#             status_code=400,
#             detail="Verification code has expired.",
#         )

#     if challenge.attempt_count >= 5:
#         raise HTTPException(
#             status_code=429,
#             detail="Too many verification attempts. Request a new code.",
#         )

#     code_matches = verify_verification_code(
#         challenge.id,
#         body.code,
#         challenge.code_digest,
#     )

#     if not code_matches:
#         challenge.attempt_count += 1
#         db.commit()

#         raise HTTPException(
#             status_code=400,
#             detail="Invalid verification code.",
#         )

#     user = db.get(User, challenge.user_id)

#     if user is None:
#         raise HTTPException(
#             status_code=400,
#             detail="Invalid verification challenge.",
#         )

#     if user.email_verified_at is None:
#         user.email_verified_at = now

#     challenge.consumed_at = now
#     db.commit()

#     return {"message": "Email verified successfully."}

@router.post("/verify-email")
def verify_email(
    body: EmailVerificationRequest,
    db: Session = Depends(get_db),
):
    email = str(body.email).lower()

    # Find the user by email.
    statement = select(User).where(User.email == email)
    user = db.scalars(statement).first()

    if user is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid email or verification code.",
        )

    # Find and lock the user's latest challenge.
    statement = (
        select(EmailVerification)
        .where(EmailVerification.user_id == user.id)
        .order_by(
            EmailVerification.created_at.desc(),
            EmailVerification.id.desc(),
        )
        .limit(1)
        .with_for_update()
    )

    challenge = db.scalars(statement).first()

    if challenge is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid email or verification code.",
        )

    now = datetime.now(timezone.utc)

    if challenge.consumed_at is not None:
        raise HTTPException(
            status_code=400,
            detail="Verification code has already been used.",
        )

    if challenge.expires_at <= now:
        raise HTTPException(
            status_code=400,
            detail="Verification code has expired.",
        )

    if challenge.attempt_count >= 5:
        raise HTTPException(
            status_code=429,
            detail="Too many verification attempts. Request a new code.",
        )

    code_matches = verify_verification_code(
        challenge.id,
        body.code,
        challenge.code_digest,
    )

    if not code_matches:
        challenge.attempt_count += 1
        db.commit()

        raise HTTPException(
            status_code=400,
            detail="Invalid email or verification code.",
        )

    if user.email_verified_at is None:
        user.email_verified_at = now

    challenge.consumed_at = now
    db.commit()

    return {"message": "Email verified successfully."}