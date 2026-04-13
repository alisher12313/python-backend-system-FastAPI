import uuid
from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import UniqueConstraint, Column
from sqlmodel import SQLModel, Field, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.sql import func

if TYPE_CHECKING:
    from modules.news.models import News
    from modules.users.models import User


class Favourite(SQLModel, table=True):
    __tablename__ = "favourites"
    __table_args__ = (UniqueConstraint("user_id", "news_id"),)

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            primary_key=True,
            default=uuid.uuid4,
            nullable=False,
            name="favorite_id"
        )
    )

    created_at: datetime = Field(
            sa_column=Column(
                pg.TIMESTAMP(timezone=True),
                server_default=func.now(),
                nullable=False
            )
        )

    user_id: uuid.UUID = Field(
        foreign_key="users.user_id",
        nullable=False,
        ondelete="CASCADE"
    )
    user: Optional["User"] = Relationship(back_populates="favorites")

    news_id: uuid.UUID = Field(
        foreign_key="news.news_id",
        nullable=False,
        ondelete="CASCADE"
    )
    news: Optional["News"] = Relationship(back_populates="favorites")