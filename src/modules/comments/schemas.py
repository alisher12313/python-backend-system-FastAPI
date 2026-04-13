from typing import Annotated, Optional

from pydantic import Field, BaseModel

class CommentCreate(BaseModel):
    content: str

class CommentUpdate(BaseModel):
    content: Optional[str] = None

class CommentResponse(BaseModel):
    content: str
    username: str