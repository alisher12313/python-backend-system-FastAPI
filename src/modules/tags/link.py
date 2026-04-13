import uuid

from sqlmodel import SQLModel, Field

class NewsTag(SQLModel, table=True):
    __tablename__ = "news_tags"
    news_id: uuid.UUID = Field(foreign_key="news.news_id", primary_key=True, ondelete="CASCADE")
    tag_id: uuid.UUID = Field(foreign_key="tags.tag_id", primary_key=True, ondelete="CASCADE")