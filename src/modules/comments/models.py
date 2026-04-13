from datetime import datetime
import uuid
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Column, func
from sqlmodel import SQLModel, Field, Text, Relationship
import sqlalchemy.dialects.postgresql as pg

if TYPE_CHECKING:
    from modules.users.models import User
    from modules.news.models import News

class Comment(SQLModel, table=True):

    __tablename__ = "comments"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            nullable=False,
            primary_key=True,
            name="comment_id",
            default=uuid.uuid4
        )
    )

    content: str = Field(
        sa_column=Column(
            Text,
            nullable=False,
        ),
        max_length=150,
        min_length=1
    )

    created_at: datetime = Field(sa_column=
    Column(
        pg.TIMESTAMP(timezone=True),
        server_default=func.now(),
        nullable=False
    ))

    news_id: uuid.UUID = Field(foreign_key="news.news_id", nullable=False, ondelete="CASCADE")
    news: Optional["News"] = Relationship(back_populates="comments")

    user_id: uuid.UUID = Field(foreign_key="users.user_id", nullable=False, ondelete="CASCADE")
    user: Optional["User"] = Relationship(back_populates="comments")