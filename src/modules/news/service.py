from enum import Enum
from http import HTTPStatus
from optparse import Option
from typing import List, Optional
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import selectinload
from sqlalchemy import func, case, delete
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.modules.categories.models import Category
from src.modules.comments.schemas import CommentResponse
from src.modules.news.models import News, Status
from src.modules.news.schemas import CreateNewsModel, NewsPublicWithCommentList, UpdateNewsModel
from src.modules.users.models import User
from src.modules.users.service import UserService

from src.modules.tags.models import Tag

from src.modules.comments.models import Comment
from src.modules.news.schemas import NewsCardPublic, PublishToggleResponse
from src.modules.reactions.models import Reaction
from src.modules.tags.link import NewsTag
from src.modules.tags.schemas import TagPublic

user_service = UserService()

class NewsService:

    async def get_news(self, session: AsyncSession, id: Optional[UUID] = None, status: Optional[str] = None, tag: Optional[str] = None, limit: int = 50, offset: int = 0):
        comment_statement_count = (select(Comment.news_id, func.count(Comment.id).label("comments_count"))
                                   .group_by(Comment.news_id)
                                   .subquery()
                                   )

        reactions_statement_count = (select(
            Reaction.news_id,
            func.sum(case((Reaction.type == "LIKE", 1), else_=0)).label("likes_count"),
            func.sum(case((Reaction.type == "DISLIKE", 1), else_=0)).label("dislikes_count"))
                                     .group_by(Reaction.news_id)
                                     .subquery()
                                     )

        main_statement = (
            select(
                News.id,
                News.title,
                News.content,
                News.status,
                User.username.label("post_author"),
                func.coalesce(comment_statement_count.c.comments_count, 0).label("comments_count"),
                func.coalesce(reactions_statement_count.c.likes_count, 0).label("likes_count"),
                func.coalesce(reactions_statement_count.c.dislikes_count, 0).label("dislikes_count"),
            )
            .join(User, User.id == News.author_id)
            .outerjoin(comment_statement_count, comment_statement_count.c.news_id == News.id)
            .outerjoin(reactions_statement_count, reactions_statement_count.c.news_id == News.id)
            .limit(limit)
            .offset(offset)
        )

        if not status and not id:
            main_statement = main_statement.where(News.status == Status.PUBLISHED)
        elif not status and id:
            main_statement = main_statement.where(News.author_id == id)
        else:
            main_statement = main_statement.where((News.status == Status(status)) & (News.author_id == id))

        if tag:
            main_statement = (
                main_statement
                .join(NewsTag, NewsTag.news_id == News.id)
                .join(Tag, Tag.id == NewsTag.tag_id)
                .where(Tag.name == tag)
            )

        result = (await session.exec(main_statement)).all()

        news_ids = [r.id for r in result]
        tags_map: dict[UUID, list[TagPublic]] = {nid: [] for nid in news_ids}

        if news_ids:
            tags_stmt = (
                select(NewsTag.news_id, Tag)
                .join(Tag, Tag.id == NewsTag.tag_id)
                .where(NewsTag.news_id.in_(news_ids))
            )
            tag_rows = (await session.exec(tags_stmt)).all()

            for news_id, tag in tag_rows:
                tags_map[news_id].append(TagPublic(id=tag.id, name=tag.name))

        return [
            NewsCardPublic(
                id=r.id,
                title=r.title,
                content=r.content,
                status=r.status.value if hasattr(r.status, "value") else str(r.status),
                comments_count=r.comments_count,
                likes_count=r.likes_count,
                dislikes_count=r.dislikes_count,
                tags=tags_map.get(r.id, []),
            )
            for r in result
        ]

    async def get_news_by_id(self, news_id: UUID, session: AsyncSession, id: Optional[UUID] = None, limit: int = 50, offset: int = 0):

        news_stmt = (
            select(News)
            .where(News.id == news_id)
            .limit(limit)
            .offset(offset)
            .options(
                selectinload(News.author),
                selectinload(News.comments).selectinload(Comment.user)
            )
        )

        if id is None:
            news_stmt = news_stmt.where(News.status == Status.PUBLISHED)
        else:
            news_stmt = news_stmt.where(
                (News.status == Status.PUBLISHED) | (News.author_id == id)
            )

        news = (await session.exec(news_stmt)).first()
        if not news:
            raise HTTPException(status_code=HTTPStatus.NOT_FOUND, detail="News not found")

        react_stmt = select(
            func.coalesce(func.sum(case((Reaction.type == "LIKE", 1), else_=0)), 0).label("likes_count"),
            func.coalesce(func.sum(case((Reaction.type == "DISLIKE", 1), else_=0)), 0).label("dislikes_count"),
        ).where(Reaction.news_id == news_id)

        likes_count, dislikes_count = (await session.exec(react_stmt)).one()

        tags_stmt = (
            select(Tag)
            .join(NewsTag, NewsTag.tag_id == Tag.id)
            .where(NewsTag.news_id == news_id)
        )

        tags = (await session.exec(tags_stmt)).all()

        return {
            "title": news.title,
            "content": news.content,
            "status": news.status.value if hasattr(news.status, "value") else str(news.status),
            "comments": [
                CommentResponse(
                    content=c.content,
                    username=c.user.username,
                )
                for c in news.comments
            ],
            "tags": [
                TagPublic(id=t.id, name=t.name)
                for t in tags
            ],
            "likes_count": likes_count,
            "dislikes_count": dislikes_count,
        }

    async def create_news(
            self,
            create_model: CreateNewsModel,
            session: AsyncSession,
            author_id: UUID,
    ):
        user: User = await user_service.get_entity_by_id(author_id, session)

        category = await self.attach_or_create_category(
            session=session,
            category_name=create_model.category_name if hasattr(create_model, "category_name") else None,
        )

        news: News = News(
            title=create_model.title,
            content=create_model.content,
            status=Status.DRAFT,
            author_id=user.id,
            category_id=category.id if category else None,
        )
        session.add(news)
        await session.flush()

        tags = await self.attach_tags(session, [t.name for t in create_model.tags])

        if tags:
            stmt = insert(NewsTag).values(
                [{"news_id": news.id, "tag_id": t.id} for t in tags]
            ).on_conflict_do_nothing(index_elements=["news_id", "tag_id"])
            await session.exec(stmt)

        await session.commit()
        await session.refresh(news)
        return news, tags


    async def attach_tags(self, session: AsyncSession, tag_names: list[str]):
        names = {(n or "").strip() for n in tag_names}
        names = {n for n in names if n}

        if not names:
            return []

        stmt = insert(Tag).values([{"name": n} for n in names])
        stmt = stmt.on_conflict_do_nothing(index_elements=["name"])
        await session.exec(stmt)

        tags = (await session.exec(select(Tag).where(Tag.name.in_(list(names))))).all()

        return tags

    async def toggle_publish(
            self,
            news_id: UUID,
            current_user: User,
            session: AsyncSession,
    ):
        news: News = (
            await session.exec(select(News).where(News.id == news_id))
        ).first()

        if not news:
            raise HTTPException(HTTPStatus.NOT_FOUND, "News not found")

        if news.author_id != current_user.id and current_user.role != "admin":
            raise HTTPException(HTTPStatus.FORBIDDEN, "Not allowed")

        if news.status == Status.PUBLISHED:
            news.status = Status.DRAFT
        else:
            news.status = Status.PUBLISHED

        session.add(news)
        await session.commit()
        await session.refresh(news)

        return PublishToggleResponse(
            success=True if news.status == Status.PUBLISHED else False,
            news_id=news.id,
            status=news.status.value,
            message="News published" if news.status == Status.PUBLISHED else "News unpublished",
        )

    async def update_news(
            self,
            news_id: UUID,
            current_user: User,
            update: UpdateNewsModel,
            session: AsyncSession,
    ):
        news: News = (
            await session.exec(select(News).where(News.id == news_id))
        ).first()

        if not news:
            raise HTTPException(HTTPStatus.NOT_FOUND, "News not found")

        if news.author_id != current_user.id and current_user.role != "admin":
            raise HTTPException(HTTPStatus.FORBIDDEN, "Not allowed")

        data = update.model_dump(exclude_unset=True)

        if not data:
            raise HTTPException(HTTPStatus.BAD_REQUEST, "Nothing to update")

        if "title" in data:
            news.title = data["title"]

        if "content" in data:
            news.content = data["content"]

        if "category_name" in data:
            category = await self.attach_or_create_category(
                session=session,
                category_name=data["category_name"],
            )
            news.category_id = category.id if category else None

        if "tags" in data and data["tags"] is not None:
            tag_names = [t.name for t in data["tags"]]
            tags = await self.attach_tags(session, tag_names)

            await session.exec(delete(NewsTag).where(NewsTag.news_id == news_id))

            if tags:
                stmt = insert(NewsTag).values(
                    [{"news_id": news_id, "tag_id": t.id} for t in tags]
                ).on_conflict_do_nothing(index_elements=["news_id", "tag_id"])
                await session.exec(stmt)

        session.add(news)
        await session.commit()
        await session.refresh(news)

        return news

    async def delete_news(
            self,
            news_id: UUID,
            current_user: User,
            session: AsyncSession,
    ) -> None:
        news: News = (
            await session.exec(select(News).where(News.id == news_id))
        ).first()

        if not news:
            raise HTTPException(HTTPStatus.NOT_FOUND, "News not found")

        if news.author_id != current_user.id and current_user.role != "admin":
            raise HTTPException(HTTPStatus.FORBIDDEN, "Not allowed")

        await session.delete(news)
        await session.commit()

    async def attach_or_create_category(
            self,
            session: AsyncSession,
            category_name: str | None,
    ) -> Category | None:
        if not category_name:
            return None

        clean_name = category_name.strip()
        if not clean_name:
            return None

        category = (
            await session.exec(
                select(Category).where(Category.name == clean_name)
            )
        ).first()

        if category:
            return category

        category = Category(name=clean_name)
        session.add(category)
        await session.flush()
        return category