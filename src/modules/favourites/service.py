from http import HTTPStatus
from uuid import UUID

from fastapi import HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import selectinload

from src.modules.favourites.models import Favourite
from src.modules.news.models import News


class FavouriteService:
    async def add_to_favourites(self, session: AsyncSession, news_id: UUID, user_id: UUID):
        news = (await session.exec(select(News).where(News.id == news_id))).first()
        if not news:
            raise HTTPException(HTTPStatus.NOT_FOUND, "News not found")

        existing = (
            await session.exec(
                select(Favourite).where(
                    Favourite.news_id == news_id,
                    Favourite.user_id == user_id,
                )
            )
        ).first()

        if existing:
            raise HTTPException(HTTPStatus.BAD_REQUEST, "Already in favourites")

        favourite = Favourite(news_id=news_id, user_id=user_id)
        session.add(favourite)
        await session.commit()
        await session.refresh(favourite)
        return favourite

    async def remove_from_favourites(self, session: AsyncSession, news_id: UUID, user_id: UUID):
        favourite = (
            await session.exec(
                select(Favourite).where(
                    Favourite.news_id == news_id,
                    Favourite.user_id == user_id,
                )
            )
        ).first()
        if not favourite:
            raise HTTPException(HTTPStatus.NOT_FOUND, "Favourite not found")

        await session.delete(favourite)
        await session.commit()

    async def list_my_favourites(self, session: AsyncSession, user_id: UUID):
        stmt = (
            select(Favourite)
            .where(Favourite.user_id == user_id)
            .options(selectinload(Favourite.news))
        )
        return (await session.exec(stmt)).all()