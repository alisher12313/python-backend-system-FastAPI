from datetime import datetime
from enum import Enum
from typing import List, Annotated, Literal, Optional
from uuid import UUID

from pydantic import BaseModel, Field

from src.modules.comments.schemas import CommentResponse
from src.modules.tags.schemas import TagPublic
from src.modules.tags.schemas import TagRequest

class NewsPublic(BaseModel):
    title: str
    content: str
    status: str
    comments: List[CommentResponse]
    tags: List[TagPublic]
    likes_count: int
    dislikes_count: int

class NewsPublicWithCommentList(BaseModel):
    author: str
    title: str
    content: str
    comments: List[CommentResponse]
    likes_count: int
    dislikes_count: int

class NewsCardPublic(BaseModel):
    id: UUID
    title: str
    content: str
    status: str
    comments_count: int
    likes_count: int
    dislikes_count: int
    tags: List[TagPublic]

class CreateNewsModel(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=200)]
    content: Annotated[str, Field(min_length=10, max_length=5000)]
    category_name: Annotated[str, Field(min_length=1, max_length=100)]
    tags: list[TagRequest] = Field(default_factory=list)

class UpdateNewsModel(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    category_name: Optional[str] = None
    tags: list[TagRequest] | None = None

class PublishToggleResponse(BaseModel):
    success: bool = True
    news_id: UUID
    status: Literal["PUBLISHED", "DRAFT"]
    message: str


