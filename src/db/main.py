import ssl
from http import HTTPStatus
from typing import Annotated, Optional
from uuid import UUID

from fastapi import HTTPException
from fastapi.params import Header
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from src.config import Settings

ssl_ctx = ssl.create_default_context()

engine = create_async_engine(
    url=Settings.DATABASE_URL,
    echo=False,
    connect_args={"ssl": ssl_ctx}
)

async def init_db():
    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)


Session = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

async def get_session():
    async with Session() as session:
        yield session


def get_user_id(id: Annotated[Optional[str], Header(alias="X-User-Id")] = None) -> UUID:
    if not id:
        raise HTTPException(status_code=HTTPStatus.UNAUTHORIZED, detail="X-User-Id header required")
    try:
        return UUID(id)
    except ValueError:
        raise HTTPException(status_code=HTTPStatus.BAD_REQUEST, detail="Invalid UUID")
