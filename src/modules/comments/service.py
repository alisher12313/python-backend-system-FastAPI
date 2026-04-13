from http import HTTPStatus
from uuid import UUID

from fastapi import HTTPException
from sqlmodel import select
from sqlalchemy.orm import selectinload
from sqlmodel.ext.asyncio.session import AsyncSession

from src.modules.news.models import News, Status
from src.modules.comments.models import Comment
from src.modules.users.models import User
from src.modules.comments.schemas import CommentCreate, CommentUpdate, CommentResponse


class CommentService:

    async def create_comment(self, session: AsyncSession, news_id: UUID, user_id: UUID, payload: CommentCreate) -> CommentResponse:
        news = (await session.exec(select(News).where(News.id == news_id))).first()
        if not news:
            raise HTTPException(HTTPStatus.NOT_FOUND, "News not found")

        if news.status != Status.PUBLISHED and news.author_id != user_id:
            raise HTTPException(HTTPStatus.FORBIDDEN, "You can't comment on an unpublished post")

        comment = Comment(content=payload.content, news_id=news_id, user_id=user_id)
        session.add(comment)
        await session.commit()
        await session.refresh(comment)

        user = (await session.exec(select(User).where(User.id == user_id))).first()
        username = user.username if user else "unknown"

        return CommentResponse(content=comment.content, username=username)

    async def update_comment(self, session: AsyncSession, comment_id: UUID, user_id: UUID, payload: CommentUpdate) -> CommentResponse:
        stmt = (
            select(Comment)
            .where(Comment.id == comment_id)
            .options(selectinload(Comment.user))
        )
        comment = (await session.exec(stmt)).first()
        if not comment:
            raise HTTPException(HTTPStatus.NOT_FOUND, "Comment not found")

        if comment.user_id != user_id:
            raise HTTPException(HTTPStatus.FORBIDDEN, "Not allowed")

        data = payload.model_dump(exclude_unset=True)
        if not data:
            raise HTTPException(HTTPStatus.BAD_REQUEST, "Nothing to update")

        if "content" in data and data["content"] is not None:
            comment.content = data["content"]

        session.add(comment)
        await session.commit()
        await session.refresh(comment)

        return CommentResponse(
            content=comment.content,
            username=(comment.user.username if comment.user else "unknown"),
        )

    async def delete_comment(self, session: AsyncSession, comment_id: UUID, user_id: UUID) -> None:
        comment = (await session.exec(select(Comment).where(Comment.id == comment_id))).first()
        if not comment:
            raise HTTPException(HTTPStatus.NOT_FOUND, "Comment not found")

        if comment.user_id != user_id:
            raise HTTPException(HTTPStatus.FORBIDDEN, "Not allowed")

        await session.delete(comment)
        await session.commit()

    async def list_comments_for_news(self, session: AsyncSession, news_id: UUID) -> list[CommentResponse]:
        news = (await session.exec(select(News).where(News.id == news_id))).first()
        if not news:
            raise HTTPException(HTTPStatus.NOT_FOUND, "News not found")
        if news.status != Status.PUBLISHED:
            raise HTTPException(HTTPStatus.FORBIDDEN, "Comments are hidden for unpublished posts")

        stmt = (
            select(Comment)
            .where(Comment.news_id == news_id)
            .options(selectinload(Comment.user))
        )
        comments = (await session.exec(stmt)).all()

        return [
            CommentResponse(
                content=c.content,
                username=(c.user.username if c.user else "unknown"),
            )
            for c in comments
        ]
