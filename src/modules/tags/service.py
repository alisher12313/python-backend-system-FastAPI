from http import HTTPStatus
from uuid import UUID

from fastapi import HTTPException
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy import delete

from src.modules.tags.models import Tag


class TagService:

    async def create_tag(self, session: AsyncSession, name: str) -> Tag:
        name = (name or "").strip()
        if not name:
            raise HTTPException(HTTPStatus.BAD_REQUEST, "Empty tag name")

        exists = (await session.exec(select(Tag).where(Tag.name == name))).first()
        if exists:
            return exists

        tag = Tag(name=name)
        session.add(tag)
        await session.commit()
        await session.refresh(tag)
        return tag

    async def rename_tag(self, session: AsyncSession, tag_id: UUID, name: str) -> Tag:
        name = (name or "").strip()
        if not name:
            raise HTTPException(HTTPStatus.BAD_REQUEST, "Empty tag name")

        tag = (await session.exec(select(Tag).where(Tag.id == tag_id))).first()
        if not tag:
            raise HTTPException(HTTPStatus.NOT_FOUND, "Tag not found")

        # optional: prevent duplicates
        same = (await session.exec(select(Tag).where(Tag.name == name))).first()
        if same and same.id != tag_id:
            raise HTTPException(HTTPStatus.CONFLICT, "Tag name already exists")

        tag.name = name
        session.add(tag)
        await session.commit()
        await session.refresh(tag)
        return tag

    async def delete_tag(self, session: AsyncSession, tag_id: UUID) -> None:
        tag = (await session.exec(select(Tag).where(Tag.id == tag_id))).first()
        if not tag:
            raise HTTPException(HTTPStatus.NOT_FOUND, "Tag not found")

        # if DB cascade is set on NewsTag.tag_id, this is enough
        await session.delete(tag)
        await session.commit()