from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator
from datetime import datetime
from uuid import UUID 
from pydantic.alias_generators import to_camel




class UserCreate(BaseModel):
    display_name: str 
    email: EmailStr = Field(max_length=320)
    password: str = Field(min_length=8, max_length=128)

    @field_validator("display_name")
    @classmethod
    def validate_display_name(cls, value: str) -> str:
        validated_value = value.strip()

        if not validated_value:
            raise ValueError("Display name cannot be blank")
        
        return validated_value
        
class UserResponse(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: datetime | None

    display_name: str
    email: EmailStr
    timezone: str

    model_config = ConfigDict(
        from_attributes=True,
        alias_generator=to_camel,
        populate_by_name=True,
    )

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    token_type: str = "bearer"
    access_token: str

class UserUpdate(BaseModel):
    display_name: str | None = Field(default=None, max_length=100)
    timezone: str | None = None

    model_config = ConfigDict(extra="forbid")