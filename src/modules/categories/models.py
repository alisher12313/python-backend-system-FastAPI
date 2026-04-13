import uuid
from datetime import datetime
from typing import List, TYPE_CHECKING

from sqlalchemy import Column
from sqlmodel import SQLModel, Field, Relationship
import sqlalchemy.dialects.postgresql as pg
from sqlalchemy.sql import func

if TYPE_CHECKING:
    from modules.news.models import News

class Category(SQLModel, table=True):
    __tablename__ = "categories"

    id: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            default=uuid.uuid4,
            primary_key=True,
            name="category_id"
        )
    )

    name: str = Field(
        sa_column=Column(
            pg.VARCHAR,
            nullable=False,
            unique=True
        )
    )

    created_at: datetime = Field(
        sa_column=Column(
            pg.TIMESTAMP(timezone=True),
            server_default=func.now(),
            nullable=False
        )
    )

    news: List["News"] = Relationship(back_populates="category")