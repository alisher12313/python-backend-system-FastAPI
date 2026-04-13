from http import HTTPStatus
from typing import Optional
from uuid import UUID

from fastapi import HTTPException
from pydantic import EmailStr
from sqlalchemy.orm import selectinload
from sqlmodel import desc, and_, or_
from sqlmodel.ext.asyncio.session import AsyncSession

from src.modules.news.models import News
from src.modules.users.models import User
from src.modules.users.schemas import UserCreate, UserPublic, UserUpdate
from sqlalchemy.sql import func
from sqlmodel import select
from src.modules.news.schemas import NewsCardPublic
from src.modules.tags.schemas import TagPublic

from src.modules.users.schemas import UserWithNewsCountPublic

from src.modules.users.schemas import UserWithNews


class UserService:

    async def get_entity_by_id(self, id: UUID, session: AsyncSession) -> User:
        stmt = select(User).where(User.id == id)
        res = await session.exec(stmt)
        user = res.first()
        if not user:
            raise HTTPException(HTTPStatus.NOT_FOUND, "User does not exist")
        return user

    async def get_profile_by_id(self, id: UUID, session: AsyncSession) -> UserPublic:
        stmt = (
            select(User)
            .where(User.id == id)
            .options(
                selectinload(User.news).selectinload(News.comments),
                selectinload(User.news).selectinload(News.reactions),
                selectinload(User.news).selectinload(News.tags),
            )
        )
        user = (await session.exec(stmt)).first()
        if not user:
            raise HTTPException(HTTPStatus.NOT_FOUND, "User does not exist")

        return self.to_profile_schema(user)

    async def find_by_email(self, email: EmailStr, session: AsyncSession) -> User:
        statement = select(User).where(User.email == str(email))
        result = await session.exec(statement)

        return result.first()

    async def find_by_username(self, username: str, session: AsyncSession) -> User:
        statement = select(User).where(User.username == username)
        result = await session.exec(statement)

        return result.first()

    async def search(self, session: AsyncSession, username: Optional[str] = None, email: Optional[EmailStr] = None, mode: str = "and") -> User:
        spec = self._build_lookup_spec(username, email, mode=mode)

        stmt = select(User).where(spec)
        res = await session.exec(stmt)
        user = res.first()

        if not user:
            raise HTTPException(HTTPStatus.NOT_FOUND, "User not found")

        return user

    async def search_profile(
            self,
            session: AsyncSession,
            username: Optional[str] = None,
            email: Optional[EmailStr] = None,
            mode: str = "and",
    ) -> UserPublic:
        spec = self._build_lookup_spec(username, email, mode=mode)

        stmt = (
            select(User)
            .where(spec)
            .options(
                selectinload(User.news).selectinload(News.comments),
                selectinload(User.news).selectinload(News.reactions),
                selectinload(User.news).selectinload(News.tags),
            )
        )

        user = (await session.exec(stmt)).first()
        if not user:
            raise HTTPException(HTTPStatus.NOT_FOUND, "User not found")

        return self.to_profile_schema(user)

    async def find_all(self, session: AsyncSession, limit: int = 50, offset: int = 0):
        stmt: User = (select(User, func.count(News.id).label("posts_count"))
                .outerjoin(News, News.author_id == User.id)
                .group_by(User.id)
                .order_by(desc(User.created_at))
                .offset(offset)
                .limit(limit))

        res = await session.exec(stmt)
        rows = res.all()
        return [
            UserWithNewsCountPublic(
                id=u.id,
                username=u.username,
                email=u.email,
                news_count=count,
            )
            for (u, count) in rows
        ]

    async def create_user(self, session: AsyncSession, user_model: UserCreate) -> User:

        if await self.find_by_email(user_model.email, session):
            raise HTTPException(HTTPStatus.CONFLICT, "Email already exists")

        if await self.find_by_username(user_model.username, session):
            raise HTTPException(HTTPStatus.CONFLICT, "Username already exists")

        new_user = User(**user_model.model_dump())

        session.add(new_user)

        await session.commit()
        await session.refresh(new_user)

        return new_user

    async def update_user(self, user_id: UUID, update: UserUpdate, session: AsyncSession) -> User:
        user = await self.get_entity_by_id(user_id, session)

        if not user:
            raise HTTPException(HTTPStatus.NOT_FOUND, "User does not exist")

        data = update.model_dump(exclude_unset=True)

        if not data:
            raise HTTPException(HTTPStatus.BAD_REQUEST, "Nothing to update")

        if "username" in data:
            existing = await self.find_by_username(data["username"], session)
            if existing and existing.id != user.id:
                raise HTTPException(HTTPStatus.CONFLICT, "Username already exists")

        if "email" in data:
            existing = await self.find_by_email(data["email"], session)
            if existing and existing.id != user.id:
                raise HTTPException(HTTPStatus.CONFLICT, "Email already exists")

        for k, v in data.items():
            setattr(user, k, v)

        await session.commit()
        await session.refresh(user)

        return user

    async def delete_user(self, user_id: UUID, session: AsyncSession) -> None:
        user = await self.get_entity_by_id(user_id, session)
        if not user:
            raise HTTPException(HTTPStatus.NOT_FOUND, "User does not exist")

        await session.delete(user)
        await session.commit()


    def _build_lookup_spec(
            self,
            username: Optional[str],
            email: Optional[EmailStr],
            mode: str = "and",  # "and" | "or"
    ):
        conds = []

        if username:
            conds.append(User.username == username)

        if email:
            conds.append(User.email == str(email))

        if not conds:
            raise HTTPException(
                status_code=HTTPStatus.BAD_REQUEST,
                detail="Provide username or email",
            )

        op = and_ if mode == "and" else or_
        return op(*conds)

    def to_profile_schema(self, user: User) -> UserWithNews:
        news_cards: list[NewsCardPublic] = []

        for n in user.news:
            likes = sum(1 for r in n.reactions if r.type.value == "LIKE")
            dislikes = sum(1 for r in n.reactions if r.type.value == "DISLIKE")

            news_cards.append(
                NewsCardPublic(
                    id=n.id,
                    title=n.title,
                    content=n.content,
                    status=n.status,
                    comments_count=len(n.comments),
                    likes_count=likes,
                    dislikes_count=dislikes,
                    tags=[TagPublic(id=t.id, name=t.name) for t in n.tags],
                )
            )

        return UserWithNews(
            user=UserPublic(
                id=user.id,
                username=user.username,
                email=user.email,
            ),
            news=news_cards,
        )