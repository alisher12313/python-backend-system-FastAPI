from datetime import datetime
import uuid
from typing import List, TYPE_CHECKING

from sqlalchemy import Column, String
from sqlmodel import SQLModel, Field, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.sql import func

from src.modules.tags.link import NewsTag

if TYPE_CHECKING:
    from src.modules.news.models import News


class Tag(SQLModel, table=True):
    __tablename__ = "tags"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID(as_uuid=True),
            primary_key=True,
            default=uuid.uuid4,
            nullable=False,
            name="tag_id"
        )
    )

    name: str = Field(
        sa_column=Column(String, nullable=False, unique=True)
    )

    created_at: datetime = Field(
        sa_column=Column(pg.TIMESTAMP(timezone=True), server_default=func.now(), nullable=False)
    )

    news: List["News"] = Relationship(back_populates="tags", link_model=NewsTag, sa_relationship_kwargs={"lazy": "selectin"})