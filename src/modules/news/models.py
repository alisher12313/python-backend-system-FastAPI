import uuid
from typing import Optional, List

from sqlalchemy import Enum as SAEnum
from sqlmodel import Field, String, Text, SQLModel, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy import Column
from enum import Enum

from typing import TYPE_CHECKING
from src.modules.tags.link import NewsTag

if TYPE_CHECKING:
    from src.modules.users.models import User
    from src.modules.comments.models import Comment
    from src.modules.tags.models import Tag
    from src.modules.reactions.models import Reaction
    from src.modules.categories.models import Category
    from src.modules.favourites.models import Favourite

class Status(Enum):
    PUBLISHED = "PUBLISHED"
    DRAFT = "DRAFT"

class News(SQLModel, table=True):

    __tablename__ = "news"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            primary_key=True,
            nullable=False,
            default=uuid.uuid4,
            name="news_id"
        )
    )

    title: str = Field(sa_column=Column(
        String,
        nullable=False
        ),
        max_length=200,
        min_length=1
    )

    content: str = Field(sa_column=Column(
        Text,
        nullable=False
        ),
        max_length=5000,
        min_length=10
    )

    status: Status = Field(sa_column=Column(
        SAEnum(Status, name="news_status"),
        nullable=False,
        default=Status.DRAFT
        )
    )

    author_id: uuid.UUID = Field(foreign_key="users.user_id", ondelete="CASCADE", nullable=False)
    author: Optional["User"] = Relationship(back_populates="news")

    comments: List["Comment"] = Relationship(back_populates="news", passive_deletes=True, cascade_delete=True, sa_relationship_kwargs={"lazy": "selectin"})
    reactions: List["Reaction"] = Relationship(back_populates="news", passive_deletes=True, cascade_delete=True, sa_relationship_kwargs={"lazy": "selectin"})

    tags: List["Tag"] = Relationship(back_populates="news", link_model=NewsTag, sa_relationship_kwargs={"lazy": "selectin"})

    category_id: uuid.UUID = Field(
        foreign_key="categories.category_id", nullable=False, ondelete="RESTRICT"
    )

    category: Optional["Category"] = Relationship(
        back_populates="news"
    )

    favorites: List["Favourite"] = Relationship(
        back_populates="news",
        passive_deletes=True,
        cascade_delete=True
    )