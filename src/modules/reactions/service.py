from http import HTTPStatus
from uuid import UUID

from fastapi import HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy import delete

from src.modules.news.models import News
from src.modules.reactions.models import Reaction, ReactionType


class ReactionService:

    async def react_to_news(self, session: AsyncSession, news_id: UUID, user_id: UUID, reaction_type: ReactionType) -> Reaction:
        news = (await session.exec(select(News).where(News.id == news_id))).first()
        if not news:
            raise HTTPException(HTTPStatus.NOT_FOUND, "News not found")

        stmt = select(Reaction).where((Reaction.news_id == news_id) & (Reaction.user_id == user_id))
        existing = (await session.exec(stmt)).first()

        if existing:
            existing.type = reaction_type
            session.add(existing)
            await session.commit()
            await session.refresh(existing)
            return existing

        new_reaction = Reaction(news_id=news_id, user_id=user_id, type=reaction_type)
        session.add(new_reaction)
        await session.commit()
        await session.refresh(new_reaction)
        return new_reaction

    async def remove_reaction(self, session: AsyncSession, news_id: UUID, user_id: UUID) -> None:
        await session.exec(delete(Reaction).where((Reaction.news_id == news_id) & (Reaction.user_id == user_id)))
        await session.commit()