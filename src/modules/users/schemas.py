from typing import Annotated, List
from uuid import UUID

from pydantic import BaseModel, Field, EmailStr, ConfigDict, field_validator

from src.modules.news.schemas import NewsCardPublic


class UserBase(BaseModel):
    username: Annotated[str, Field(min_length=1, max_length=30)]

class UserCreate(UserBase):
    email: Annotated[EmailStr, Field()]

class UserUpdate(UserBase):
    pass

class UserPublic(UserBase):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: str

class UserWithNews(BaseModel):
    user: UserPublic
    news: List[NewsCardPublic] = []

class UserWithNewsCountPublic(UserBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    email: EmailStr
    news_count: int
