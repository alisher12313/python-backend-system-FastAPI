from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field


class TagPublic(BaseModel):
    id: UUID
    name: str

class TagRequest(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=50)]