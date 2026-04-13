from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, EmailStr, field_validator
import re

class UserRegisterModel(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("username")
    @classmethod
    def validate_username(cls, value: str) -> str:
        value = value.strip()

        if not re.fullmatch(r"^[a-zA-Z0-9_]+$", value):
            raise ValueError("username must contain only letters, numbers, and underscore")

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if value != value.strip():
            raise ValueError("password must not start or end with spaces")

        if not re.search(r"[A-Z]", value):
            raise ValueError("password must contain at least one uppercase letter")

        if not re.search(r"[a-z]", value):
            raise ValueError("password must contain at least one lowercase letter")

        if not re.search(r"\d", value):
            raise ValueError("password must contain at least one digit")

        return value

class UserRegisterResponse(BaseModel):
    id: UUID
    username: str
    email: EmailStr
    role: str
    created_at: datetime

class UserLoginModel(BaseModel):
    email: EmailStr
    password: str