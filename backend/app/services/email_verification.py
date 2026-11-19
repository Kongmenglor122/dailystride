from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException
from sqlalchemy import select

from app.core.security import generate_verification_code, digest_verification_code
from app.models.email_verification import EmailVerification
from app.models.user import User


def create_verification_challenge(
    db: Session,
    user: User,
) -> tuple[EmailVerification, str]:
    challenge_id = uuid4()
    code = generate_verification_code()

    challenge = EmailVerification(
        id=challenge_id,
        user_id=user.id,
        code_digest=digest_verification_code(challenge_id, code),
        expires_at=datetime.now(timezone.utc) + timedelta(minutes=10),
    )

    db.add(challenge)

    return challenge, code

