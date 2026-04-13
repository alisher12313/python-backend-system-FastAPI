from http import HTTPStatus
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Path, HTTPException
from rich import status
from sqlmodel.ext.asyncio.session import AsyncSession

from src.db.main import get_session
from src.modules.auth.dependency import get_user_id
from src.modules.tags.schemas import TagPublic, TagRequest
from src.modules.tags.service import TagService
from src.modules.users.models import User

router = APIRouter(tags=["tags"])
service = TagService()
@router.post("/", response_model=TagPublic, status_code=HTTPStatus.CREATED)
async def create_tag(
    payload: Annotated[TagRequest, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can create tags",
        )

    tag = await service.create_tag(session=session, name=payload.name)
    return TagPublic(id=tag.id, name=tag.name)


@router.patch("/{tag_id}", response_model=TagPublic, status_code=HTTPStatus.OK)
async def rename_tag(
    tag_id: Annotated[UUID, Path()],
    payload: Annotated[TagRequest, Body()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can rename tags",
        )

    tag = await service.rename_tag(session=session, tag_id=tag_id, name=payload.name)
    return TagPublic(id=tag.id, name=tag.name)


@router.delete("/{tag_id}", status_code=HTTPStatus.NO_CONTENT)
async def delete_tag(
    tag_id: Annotated[UUID, Path()],
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_user_id)],
):
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admin can delete tags",
        )

    await service.delete_tag(session=session, tag_id=tag_id)
    return None