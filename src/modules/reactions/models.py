import uuid
from enum import Enum
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Column, Enum as SAEnum, UniqueConstraint
from sqlmodel import SQLModel, Field, Relationship
import sqlalchemy.dialects.postgresql as pg

if TYPE_CHECKING:
    from modules.news.models import News
    from modules.users.models import User


class ReactionType(Enum):
    LIKE = "LIKE"
    DISLIKE = "DISLIKE"
    DEFAULT = "DEFAULT"

class Reaction(SQLModel, table=True):
    __tablename__ = "reactions"
    __table_args__ = (UniqueConstraint("news_id", "user_id"),)

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            primary_key=True,
            default=uuid.uuid4,
            nullable=False,
            name="reaction_id"
        )
    )

    type: ReactionType = Field(
        sa_column=Column(
            SAEnum(ReactionType, name="reaction_type"),
            nullable=False
        )
    )

    news_id: uuid.UUID = Field(foreign_key="news.news_id", nullable=False, ondelete="CASCADE")
    news: Optional["News"] = Relationship(back_populates="reactions")

    user_id: uuid.UUID = Field(foreign_key="users.user_id", nullable=False, ondelete="CASCADE")
    user: Optional["User"] = Relationship(back_populates="reactions")