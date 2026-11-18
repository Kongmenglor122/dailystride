from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from uuid import UUID
from jwt.exceptions import InvalidTokenError
from app.core.config import settings
from app.db.session import get_db
from app.models.user import User
import jwt

bearer = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
    db: Session = Depends(get_db),
) -> User:

    if credentials is None:
        raise HTTPException(status_code=401, detail="Invalid or missing access token.", headers={"WWW-Authenticate": "Bearer"})


    try:
       payload = jwt.decode(credentials.credentials, settings.jwt_secret_key, algorithms=["HS256"], options={"require": ["exp", "sub"]})

       user_id = UUID(payload["sub"])

    except (InvalidTokenError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    

    user = db.get(User, user_id)

    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing access token.",
            headers={"WWW-Authenticate": "Bearer"},
        )   
    return user