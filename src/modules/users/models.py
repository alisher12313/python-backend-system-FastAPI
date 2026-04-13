from datetime import datetime
import uuid
from typing import List, TYPE_CHECKING

from sqlalchemy import Column, String
from sqlmodel import SQLModel, Field, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import func

if TYPE_CHECKING:
    from modules.news.models import News
    from modules.comments.models import Comment
    from modules.reactions.models import Reaction
    from modules.favourites.models import Favourite


class User(SQLModel, table=True):

    __tablename__ = "users"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            primary_key=True,
            default=uuid.uuid4,
            nullable=False,
            name="user_id"
        ),
    )

    username: str = Field(
        sa_column=Column(
            String,
            nullable=False,
            unique=True
        )
    )

    email: str = Field(
        sa_column=Column(
            String,
            nullable=False,
            unique=True
        )
    )

    password_hash: str = Field(exclude=True)

    is_verified: bool = Field(default=False, nullable=False)
    role: str = Field(
        sa_column=Column(
            pg.VARCHAR,
            nullable=False,
            server_default="user"
        )
    )

    created_at: datetime = Field(sa_column=
                                 Column(
                                    pg.TIMESTAMP(timezone=True),
                                    server_default=func.now(),
                                     nullable=False
                                 ))

    news: List["News"] = Relationship(back_populates="author", passive_deletes=True, cascade_delete=True)
    comments: List["Comment"] = Relationship(back_populates="user", passive_deletes=True, cascade_delete=True)
    reactions: List["Reaction"] = Relationship(back_populates="user", passive_deletes=True, cascade_delete=True)
    favorites: List["Favourite"] = Relationship(
        back_populates="user",
        passive_deletes=True,
        cascade_delete=True
    )