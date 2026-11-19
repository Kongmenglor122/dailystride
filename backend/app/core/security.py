from pwdlib import PasswordHash
from datetime import datetime, timedelta, timezone
from uuid import UUID
import jwt
import secrets
import hashlib
import hmac


from app.core.config import settings

password_hasher = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hasher.hash(password)
def verify_password(password: str, hashed_password: str) -> bool:
    return password_hasher.verify(password, hashed_password)
def create_access_token(user_id: UUID) -> str:
    now = datetime.now(timezone.utc)

    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=30)
    }

    return jwt.encode(payload, settings.jwt_secret_key, algorithm="HS256")

def generate_verification_code() -> str:
    random_code = secrets.randbelow(1000000)

    return f"{random_code:06d}"

def digest_verification_code(challenge_id: UUID, code: str) -> str:
    message = f"{challenge_id}: {code}".encode("utf-8")

    key = settings.email_verification_secret.encode("utf-8")

    return hmac.new(key, message, digestmod=hashlib.sha256).hexdigest()

def verify_verification_code(
    challenge_id: UUID,
    code: str,
    stored_digest: str,
) -> bool:
    submitted_digest = digest_verification_code(challenge_id, code)
    return hmac.compare_digest(submitted_digest, stored_digest)