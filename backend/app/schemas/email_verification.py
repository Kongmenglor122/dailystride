from uuid import UUID
from pydantic import BaseModel, Field


class EmailVerificationRequest(BaseModel):
    challenge_id: UUID
    code: str = Field(pattern=r"^[0-9]{6}$")